from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes.approvals import router as approvals_router
from app.api.routes.health import router as health_router
from app.api.routes.repo_sources import router as repo_sources_router
from app.api.routes.task_events import router as task_events_router
from app.api.routes.tasks import router as tasks_router
from app.api.routes.tools import router as tools_router
from app.api.routes.wiki import router as wiki_router
from app.application import ApplicationError
from app.application.task_results import TaskResultApplicationService
from app.config import get_settings
from app.events import TaskEventBroker, TaskEventService
from app.knowledge import WikiKnowledgeService
from app.repo_read import GitHubRepoReadProvider, RepoReadService
from app.repo_sources.validation import HttpPublicRepoUrlValidator
from app.runtime import (
    TaskExecutionRuntime,
    TaskPlanningRuntime,
    TaskRouter,
    TaskStateMachine,
)
from app.storage import StorageRuntime, create_storage_runtime
from app.tools import ToolHealthChecker


def create_api_app(
    *,
    settings=None,
    storage: StorageRuntime | None = None,
) -> FastAPI:
    resolved_settings = settings or get_settings()
    resolved_storage = storage or create_storage_runtime(resolved_settings)
    resolved_storage.create_schema()
    app = FastAPI(
        title=resolved_settings.app_name,
        version=resolved_settings.app_version,
    )
    app.state.settings = resolved_settings
    app.state.storage = resolved_storage
    app.state.task_router = TaskRouter()
    app.state.task_state_machine = TaskStateMachine()
    app.state.repo_read_service = RepoReadService(
        storage=resolved_storage,
        providers=[GitHubRepoReadProvider()],
    )
    app.state.task_planning_runtime = TaskPlanningRuntime(
        repo_read_service=app.state.repo_read_service,
    )
    app.state.task_execution_runtime = TaskExecutionRuntime(
        repo_read_service=app.state.repo_read_service,
    )
    app.state.task_event_service = TaskEventService(
        storage=resolved_storage,
        broker=TaskEventBroker(),
    )
    app.state.task_result_service = TaskResultApplicationService(
        storage=resolved_storage,
        execution_runtime=app.state.task_execution_runtime,
        state_machine=app.state.task_state_machine,
        event_service=app.state.task_event_service,
        knowledge_service=WikiKnowledgeService(),
    )
    app.state.tool_health_checker = ToolHealthChecker()
    app.state.public_repo_url_validator = HttpPublicRepoUrlValidator()

    @app.exception_handler(ApplicationError)
    async def handle_application_error(
        request: Request,
        exc: ApplicationError,
    ) -> JSONResponse:
        request_id = request.headers.get("X-Request-Id", "request-local")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                    "request_id": request_id,
                }
            },
        )

    app.include_router(health_router)
    app.include_router(repo_sources_router)
    app.include_router(tasks_router)
    app.include_router(task_events_router)
    app.include_router(tools_router)
    app.include_router(approvals_router)
    app.include_router(wiki_router)
    return app
