from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.schemas import ChatRoundRequest, ChatRoundResponse
from app.services.chat_simulator import ChatSimulator


app = FastAPI(title="Language CrewAI Prototype", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "Language CrewAI Prototype",
        "frontend_dev_url": "http://127.0.0.1:5173",
        "docs_url": "http://127.0.0.1:8000/docs",
    }


@app.post("/api/chat/round", response_model=ChatRoundResponse)
def run_chat_round(payload: ChatRoundRequest) -> ChatRoundResponse:
    simulator = ChatSimulator(get_settings())
    return simulator.run_round(payload.message)
