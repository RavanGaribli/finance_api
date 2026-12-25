import os
import secrets

from fastapi import Header, HTTPException, status

DEFAULT_TOKEN: str = "secret-token-123"


async def verify_token(x_token: str | None = Header(default=None)) -> None:
    """`X-Token` header-ini API_TOKEN ilə müqayisə edir; uyğun deyilsə 401."""
    expected: str = os.getenv("API_TOKEN", DEFAULT_TOKEN)
    if x_token is None or not secrets.compare_digest(x_token, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Token header",
        )