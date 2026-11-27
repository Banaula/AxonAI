from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError, ExpiredSignatureError
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.models.user import Student
from app.core.security import ALGORITHM

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

def get_current_user(
    db: Session = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme)
) -> Student:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials. Please log in.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in to access your session.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    sub_val = None
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        sub_val = payload.get("sub")
        if not sub_val:
            raise credentials_exception
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except JWTError:
        raise credentials_exception

    user = None
    # 1. Try finding by numeric student ID
    try:
        user = db.query(Student).filter(Student.id == int(sub_val)).first()
    except (ValueError, TypeError):
        pass

    # 2. Try finding by email
    if user is None:
        user = db.query(Student).filter(Student.email == str(sub_val)).first()

    if user is None:
        raise credentials_exception

    return user

def get_optional_current_user(
    db: Session = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme)
) -> Optional[Student]:
    """
    Returns the authenticated student if a valid token is present; otherwise returns None.
    Guarantees unauthenticated requests never impersonate other students.
    """
    if not token:
        return None

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        sub_val = payload.get("sub")
        if not sub_val:
            return None

        user = None
        try:
            user = db.query(Student).filter(Student.id == int(sub_val)).first()
        except (ValueError, TypeError):
            pass

        if user is None:
            user = db.query(Student).filter(Student.email == str(sub_val)).first()

        return user
    except Exception:
        return None
