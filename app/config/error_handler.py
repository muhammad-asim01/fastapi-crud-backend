from functools import wraps
from fastapi import HTTPException, status
from pydantic import ValidationError
from app.config.logger import logger

# Decorator to handle errors in the API
def handle_errors(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except HTTPException as http_ex:
            # Re-raise explicit FastAPI HTTPExceptions so they bypass the 500 error block
            raise http_ex
        except ValidationError as val_ex:
            # Handle manual Pydantic initialization validation failures cleanly
            logger.error(f"Validation error in {func.__name__}: {val_ex}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=val_ex.errors()
            )
        except Exception as e:
            # Handle unexpected runtime system or database code crashes
            logger.error(f"Unhandled exception in {func.__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Internal server error: {str(e)}"
            )
    return wrapper
