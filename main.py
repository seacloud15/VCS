import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "app.api.app:app",
        host=settings.vcs_host,
        port=settings.vcs_port,
        reload=False,
        log_config=None,  # structlog이 로깅을 담당
    )
