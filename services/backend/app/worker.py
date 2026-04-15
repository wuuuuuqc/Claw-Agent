from __future__ import annotations

import argparse
import logging
import time

from app.application.task_results import TaskResultApplicationService
from app.bootstrap import create_api_app
from app.config import get_settings
from app.storage import StorageRuntime


LOGGER = logging.getLogger("claw.backend.worker")


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def run_worker(
    once: bool,
    *,
    settings=None,
    storage: StorageRuntime | None = None,
    task_result_service: TaskResultApplicationService | None = None,
) -> int:
    resolved_settings = settings or get_settings()
    resolved_task_result_service = task_result_service
    if resolved_task_result_service is None:
        app = create_api_app(
            settings=resolved_settings,
            storage=storage,
        )
        resolved_task_result_service = app.state.task_result_service

    LOGGER.info(
        "Worker booted",
        extra={
            "worker_name": resolved_settings.worker_name,
            "environment": resolved_settings.app_env,
        },
    )
    print(
        f"Worker booted: name={resolved_settings.worker_name} env={resolved_settings.app_env} "
        f"version={resolved_settings.app_version}"
    )
    processed_count = resolved_task_result_service.execute_ready_tasks()
    LOGGER.info("Worker processed ready tasks", extra={"processed_count": processed_count})
    print(f"Worker processed ready tasks: count={processed_count}")
    if once:
        return processed_count

    LOGGER.info("Worker entering idle loop")
    try:
        while True:
            processed_count = resolved_task_result_service.execute_ready_tasks()
            if processed_count:
                LOGGER.info(
                    "Worker processed ready tasks",
                    extra={"processed_count": processed_count},
                )
            time.sleep(60)
    except KeyboardInterrupt:
        LOGGER.info("Worker stopped by keyboard interrupt")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the Claw Agent worker.")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Boot the worker and exit immediately after startup checks.",
    )
    args = parser.parse_args()

    configure_logging()
    run_worker(once=args.once)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
