from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader
from starlette.status import HTTP_403_FORBIDDEN
from config import settings
from utils.logger import logger

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)

def get_api_key(api_key: str = Security(api_key_header)):
    if api_key == settings.API_KEY:
        logger.info("API Key authenticated successfully.", user="system")
        return api_key
    logger.warning("Authentication failed: Invalid API Key.", user="anonymous")
    raise HTTPException(
        status_code=HTTP_403_FORBIDDEN, detail="Could not validate credentials"
    )
