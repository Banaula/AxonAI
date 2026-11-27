from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, create_access_token, get_password_hash
from app.api.deps import get_current_user
from app.models.user import Student
from app.schemas.user import StudentCreate, StudentUpdate, StudentResponse, Token

router = APIRouter()

@router.post("/register", response_model=StudentResponse)
def register(student_in: StudentCreate, db: Session = Depends(get_db)):
    clean_email = student_in.email.strip().lower()
    student = db.query(Student).filter(Student.email.ilike(clean_email)).first()
    if student:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    new_student = Student(
        email=clean_email,
        name=student_in.name.strip(),
        hashed_password=get_password_hash(student_in.password)
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student

@router.api_route("/login", methods=["GET", "POST"], response_model=Token)
@router.api_route("/login/", methods=["GET", "POST"], response_model=Token, include_in_schema=False)
async def login(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Unified, robust login endpoint:
    - Accepts both application/x-www-form-urlencoded and application/json payloads
    - Supports both username and email fields
    - Performs case-insensitive email matching
    - Protects against trailing-slash 307 redirect method downgrades
    """
    if request.method == "GET":
        raise HTTPException(
            status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
            detail="Authentication requires a POST request with credentials."
        )

    username = None
    password = None

    # 1. Try JSON body parsing
    content_type = request.headers.get("content-type", "").lower()
    if "application/json" in content_type:
        try:
            body = await request.json()
            if isinstance(body, dict):
                username = body.get("username") or body.get("email")
                password = body.get("password")
        except Exception:
            pass

    # 2. Try Form / URL-encoded parsing if not found in JSON
    if not username or not password:
        try:
            form = await request.form()
            username = form.get("username") or form.get("email") or username
            password = form.get("password") or password
        except Exception:
            pass

    if not username or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide both email/username and password."
        )

    clean_email = str(username).strip().lower()
    student = db.query(Student).filter(Student.email.ilike(clean_email)).first()
    if not student or not verify_password(str(password), student.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password"
        )
    
    access_token = create_access_token(subject=student.id)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": student
    }

@router.get("/me", response_model=StudentResponse)
def get_current_student(current_user: Student = Depends(get_current_user)):
    """Validates session token and returns active student profile."""
    return current_user

@router.put("/profile", response_model=StudentResponse)
def update_profile(
    update_in: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """Updates student profile information (name, password)."""
    if update_in.name and update_in.name.strip():
        current_user.name = update_in.name.strip()
    if update_in.password and len(update_in.password) >= 6:
        current_user.hashed_password = get_password_hash(update_in.password)
    db.commit()
    db.refresh(current_user)
    return current_user
