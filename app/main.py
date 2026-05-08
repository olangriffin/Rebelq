from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.backend.database import get_db
from app.routers import admin, auth

app = FastAPI()

app.mount("/styles", StaticFiles(directory="app/frontend/styles"), name="styles")

templates = Jinja2Templates(directory="app/frontend/templates")

app.include_router(admin.router)
app.include_router(auth.router)


@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    user = auth.get_current_user(request, db)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"user": user},
    )
