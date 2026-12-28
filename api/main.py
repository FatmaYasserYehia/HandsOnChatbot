import threading
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

state = {"handler": None}
lock = threading.Lock()  # the local model handles one request at a time

def load():
    from logger.setup import setup_logger
    setup_logger()
    from config.base import HANDLER_CONFIG
    from core import ChatHandler
    state["handler"] = ChatHandler(config=HANDLER_CONFIG)

@asynccontextmanager
async def lifespan(app):
    threading.Thread(target=load, daemon=True).start()
    yield

app = FastAPI(lifespan=lifespan)

class Question(BaseModel):
    question: str = Field(min_length=1)
    history: list[dict] = []

def handler():
    if state["handler"] is None:
        raise HTTPException(503, "Models are not ready")
    return state["handler"]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/ready")
def ready():
    handler()
    return {"status": "ready"}

@app.post("/ingest")
def ingest():
    h = handler()
    with lock:
        return {"chunks": h.ingest()}

@app.post("/ask")
def ask(body: Question):
    h = handler()
    with lock:
        return h.answer(body.question, body.history)