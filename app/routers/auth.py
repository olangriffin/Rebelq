from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.backend.database import get_db
from app.backend.models import User
from app.backend.security import (
    create_user_token,
    get_user_id_from_token,
    hash_password,
    verify_password,
)

router = APIRouter(tags=["auth"])

templates = Jinja2Templates(directory="app/frontend/templates")


def get_current_user(request: Request, db: Session) -> User | None:
    user_id = get_user_id_from_token(request.cookies.get("user_session"))

    if user_id is None:
        return None

    return (
        db.query(User)
        .filter(User.id == user_id, User.is_active.is_(True))
        .first()
    )


@router.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth/signup.html",
        context={"error": None, "email": ""},
    )


@router.post("/signup", response_class=HTMLResponse)
def signup(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
):
    email = email.strip().lower()

    if len(password) < 8:
        return templates.TemplateResponse(
            request=request,
            name="auth/signup.html",
            context={"error": "Password must be at least 8 characters.", "email": email},
        )

    if password != confirm_password:
        return templates.TemplateResponse(
            request=request,
            name="auth/signup.html",
            context={"error": "Passwords do not match.", "email": email},
        )

    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        return templates.TemplateResponse(
            request=request,
            name="auth/signup.html",
            context={"error": "An account with that email already exists.", "email": email},
        )

    user = User(
        email=email,
        password_hash=hash_password(password),
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    response = RedirectResponse(url="/account", status_code=303)
    response.set_cookie(
        key="user_session",
        value=create_user_token(user.id),
        httponly=True,
        samesite="lax",
    )

    return response


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth/login.html",
        context={"error": None, "email": ""},
    )


@router.post("/login", response_class=HTMLResponse)
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    email = email.strip().lower()
    user = db.query(User).filter(User.email == email).first()

    if not user or not user.is_active or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request=request,
            name="auth/login.html",
            context={"error": "Invalid email or password.", "email": email},
        )

    response = RedirectResponse(url="/account", status_code=303)
    response.set_cookie(
        key="user_session",
        value=create_user_token(user.id),
        httponly=True,
        samesite="lax",
    )

    return response


@router.get("/logout")
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("user_session")
    return response


@router.get("/account", response_class=HTMLResponse)
def account(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)

    if not user:
        return RedirectResponse(url="/login", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="auth/account.html",
        context={"user": user},
    )
