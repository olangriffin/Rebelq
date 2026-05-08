from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.backend.database import get_db
from app.backend.models import Question, User
from app.backend.security import (
    check_admin_password,
    create_admin_token,
    get_user_id_from_token,
    verify_admin_token,
)

router = APIRouter(prefix="/admin", tags=["admin"])

templates = Jinja2Templates(directory="app/frontend/templates")


def admin_required(request: Request, db: Session):
    token = request.cookies.get("admin_session")

    if verify_admin_token(token):
        return True

    user_id = get_user_id_from_token(request.cookies.get("user_session"))

    if user_id is None:
        return False

    user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()

    return bool(user and user.is_admin)


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin/login.html",
        context={"error": None},
    )


@router.post("/login", response_class=HTMLResponse)
def login(request: Request, password: str = Form(...)):
    if not check_admin_password(password):
        return templates.TemplateResponse(
            request=request,
            name="admin/login.html",
            context={"error": "Incorrect admin password."},
        )

    response = RedirectResponse(url="/admin", status_code=303)
    response.set_cookie(
        key="admin_session",
        value=create_admin_token(),
        httponly=True,
        samesite="lax",
    )

    return response


@router.get("/logout")
def logout():
    response = RedirectResponse(url="/admin/login", status_code=303)
    response.delete_cookie("admin_session")
    return response


@router.get("", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    if not admin_required(request, db):
        return RedirectResponse(url="/admin/login", status_code=303)

    questions = (
        db.query(Question)
        .order_by(Question.created_at.desc())
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="admin/dashboard.html",
        context={"questions": questions},
    )


@router.get("/questions/new", response_class=HTMLResponse)
def new_question_page(request: Request, db: Session = Depends(get_db)):
    if not admin_required(request, db):
        return RedirectResponse(url="/admin/login", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="admin/new_question.html",
        context={"error": None},
    )


@router.post("/questions/new")
def create_question(
    request: Request,
    topic: str = Form(...),
    subject: str | None = Form(None),
    specialty: str | None = Form(None),
    difficulty: str = Form("medium"),
    question_text: str = Form(...),
    option_a: str = Form(...),
    option_b: str = Form(...),
    option_c: str = Form(...),
    option_d: str = Form(...),
    correct_option: str = Form(...),
    explanation: str = Form(...),
    db: Session = Depends(get_db),
):
    if not admin_required(request, db):
        return RedirectResponse(url="/admin/login", status_code=303)

    subject_value = (subject or specialty or "").strip()

    if not subject_value:
        return templates.TemplateResponse(
            request=request,
            name="admin/new_question.html",
            context={"error": "Subject is required."},
        )

    correct_option = correct_option.upper().strip()

    if correct_option not in ["A", "B", "C", "D"]:
        return templates.TemplateResponse(
            request=request,
            name="admin/new_question.html",
            context={"error": "Correct option must be A, B, C, or D."},
        )

    question = Question(
        subject=subject_value,
        topic=topic.strip(),
        difficulty=difficulty.strip(),
        question_text=question_text.strip(),
        option_a=option_a.strip(),
        option_b=option_b.strip(),
        option_c=option_c.strip(),
        option_d=option_d.strip(),
        correct_option=correct_option,
        explanation=explanation.strip(),
    )

    db.add(question)
    db.commit()

    return RedirectResponse(url="/admin", status_code=303)
