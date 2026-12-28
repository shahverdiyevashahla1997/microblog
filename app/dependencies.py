from fastapi import Header, HTTPException, status, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User


def get_current_user(
    api_key: str = Header(..., alias="api-key"),
    db: Session = Depends(get_db),
) -> User:
    user = db.query(User).filter(User.api_key == api_key).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "result": False,
                "error_type": "UnauthorizedError",
                "error_message": "Invalid or missing api-key",
            },
        )
    return user

