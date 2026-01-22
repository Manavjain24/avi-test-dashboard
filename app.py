from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import yaml

from test_framework.executor import run_test

app = FastAPI()

# Static + templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# In-memory logs
LOG_BUFFER: list[str] = []


def log(msg: str) -> None:
    LOG_BUFFER.append(msg)


@app.get("/", response_class=HTMLResponse)
def index():
    return HTMLResponse(open("static/index.html", encoding="utf-8").read())


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request}
    )


@app.post("/api/run-test")
async def api_run_test(
    yaml_file: UploadFile = File(...),
    token: str = ""
):
    LOG_BUFFER.clear()
    config = yaml.safe_load(await yaml_file.read())
    result = await run_test(config, token, log)
    return JSONResponse(result)


@app.get("/api/logs")
def api_logs():
    return {"logs": LOG_BUFFER}
