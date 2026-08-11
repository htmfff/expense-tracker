from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from .api.routes import router
from .database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    (Path(__file__).resolve().parents[1] / "data").mkdir(exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Expense Tracker",
    description="Учёт личных финансов: доходы, расходы, аналитика",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router)

app.mount(
    "/static",
    StaticFiles(directory=str(Path(__file__).resolve().parents[1] / "static")),
    name="static",
)


@app.get("/")
def index():
    return RedirectResponse(url="/static/index.html")