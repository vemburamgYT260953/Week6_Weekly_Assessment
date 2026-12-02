
import os
import secrets

from fastapi import Header, HTTPException, status


def verify_api_key(
    x_api_key: str = Header(default=None, alias="X-API-Key")
):
    expected_api_key = os.getenv("API_KEY")

    if not expected_api_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API key is not configured on the server."
        )

    if not x_api_key or not secrets.compare_digest(
        x_api_key,
        expected_api_key
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key."
        )

    return True
