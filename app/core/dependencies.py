from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.security import verify_access_token
from app.database.connection import get_db
from app.models.user import User

bearer = HTTPBearer()


# Token se logged-in user ki id nikalo
def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db)
) -> int:

    payload = verify_access_token(credentials.credentials)

    if not payload or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = int(payload["sub"])

    if db.query(User).filter(User.id == user_id).first() is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user_id