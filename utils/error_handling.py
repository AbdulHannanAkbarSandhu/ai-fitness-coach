import logging
import traceback
from datetime import datetime
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
import os

def setup_logging(log_level: str = "INFO", log_file: str = "app.log"):
    os.makedirs("logs", exist_ok=True)
    log_path = f"logs/{log_file}"
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    file_handler = logging.FileHandler(log_path)
    file_handler.setFormatter(formatter)
    file_handler.setLevel(getattr(logging, log_level.upper()))
    
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(getattr(logging, log_level.upper()))
    
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    return root_logger

class AppError(Exception):
    def __init__(self, message: str, status_code: int = 500, error_code: str = None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or "GENERIC_ERROR"
        super().__init__(self.message)

class ErrorHandler:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    async def handle_app_error(self, request: Request, exc: AppError):
        self.logger.error(f"Application error: {exc.message} - Code: {exc.error_code}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.error_code,
                    "message": exc.message,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        )
    
    async def handle_http_exception(self, request: Request, exc: HTTPException):
        self.logger.warning(f"HTTP exception: {exc.status_code} - {exc.detail}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": f"HTTP_{exc.status_code}",
                    "message": exc.detail,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        )
    
    async def handle_generic_exception(self, request: Request, exc: Exception):
        error_id = datetime.utcnow().isoformat()
        self.logger.error(f"Unexpected error [{error_id}]: {str(exc)}\n{traceback.format_exc()}")
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "An unexpected error occurred. Please try again.",
                    "error_id": error_id,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        )

def validate_user_input(text: str, max_length: int = 5000) -> str:
    if not text or not text.strip():
        raise AppError("Message cannot be empty", 400, "EMPTY_MESSAGE")
    text = text.strip()
    if len(text) > max_length:
        raise AppError(f"Message too long (max {max_length} characters)", 400, "MESSAGE_TOO_LONG")
    text = text.replace('\x00', '')
    return text

def validate_user_id(user_id: str) -> str:
    if not user_id or not user_id.strip():
        raise AppError("User ID is required", 400, "MISSING_USER_ID")
    user_id = user_id.strip()
    if len(user_id) > 100:
        raise AppError("User ID too long", 400, "INVALID_USER_ID")
    if not user_id.replace('_', '').replace('-', '').isalnum():
        raise AppError("Invalid user ID format", 400, "INVALID_USER_ID")
    return user_id

async def log_requests(request: Request, call_next):
    logger = logging.getLogger("request_logger")
    start_time = datetime.utcnow()
    logger.info(f"Request: {request.method} {request.url} - Client: {request.client.host if request.client else 'unknown'}")
    response = await call_next(request)
    duration = (datetime.utcnow() - start_time).total_seconds()
    logger.info(f"Response: {response.status_code} - Duration: {duration:.3f}s")
    return response

error_handler = ErrorHandler()
