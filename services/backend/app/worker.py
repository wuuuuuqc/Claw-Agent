from __future__ import annotations

import argparse
import logging
import time

from app.config import get_settings


LOGGER = logging.getLogger("claw.backend.worker")


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def run_worker(once: bool) -> None:
    settings = get_settings()
    LOGGER.info(
        "Worker booted",
        extra={
            "worker_name": settings.worker_name,
            "environment": settings.app_env,
        },
    )
    print(
        f"Worker booted: name={settings.worker_name} env={settings.app_env} "
        f"version={settings.app_version}"
    )
    if once:
        return

    LOGGER.info("Worker entering idle loop")
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        LOGGER.info("Worker stopped by keyboard interrupt")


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

