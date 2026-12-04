from fastapi import FastAPI, Request
from pydantic import BaseModel
import uvicorn
from langchain_core.messages import HumanMessage
from app.health import health_check

from app.core.config import settings
from app.core.llm import get_llm

app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)


@app.get("/health")
def health_check_endpoint():
    return health_check()


@app.get("/")
def root():
    return {"message": "Hello, World!"}


class ChatRequest(BaseModel):
    messages: str


@app.post("/chat")
async def chat_endpoint(body: ChatRequest):

    llm = get_llm()
    response = await llm.ainvoke(body.messages)
    return {"messages": [{"role": "assistant", "content": response.content}]}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
