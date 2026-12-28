import threading
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

state = {"handler": None}
lock = threading.Lock()  # the local model handles one request at a time

def load():
    """Load the models in the background, so /health responds straight away."""
    # pylint: disable=import-outside-toplevel
    from logger.setup import setup_logger
    setup_logger()
    from config.base import HANDLER_CONFIG
    from core import ChatHandler
    state["handler"] = ChatHandler(config=HANDLER_CONFIG)

@asynccontextmanager
async def lifespan(_app):
    """Start loading the models when the server starts."""
    threading.Thread(target=load, daemon=True).start()
    yield

app = FastAPI(lifespan=lifespan)

class Question(BaseModel):
    """A question and the earlier turns of the conversation."""
    question: str = Field(min_length=1)
    history: list[dict] = []

def handler():
    """Return the chat handler, or respond with 503 while it is loading."""
    if state["handler"] is None:
        raise HTTPException(503, "Models are not ready")
    return state["handler"]

@app.get("/health")
def health():
    """The web process is running."""
    return {"status": "ok"}

@app.get("/ready")
def ready():
    """The models and index are loaded."""
    handler()
    return {"status": "ready"}

@app.post("/ingest")
def ingest():
    """Re-read the PDFs and rebuild the index."""
    h = handler()
    with lock:
        return {"chunks": h.ingest()}

@app.post("/ask")
def ask(body: Question):
    """Answer a question with citations."""
    h = handler()
    with lock:
        return h.answer(body.question, body.history)
