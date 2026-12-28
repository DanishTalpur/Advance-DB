"""FastAPI REST endpoints and signed Twilio WhatsApp webhook."""
import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
from twilio.request_validator import RequestValidator
from twilio.twiml.messaging_response import MessagingResponse
from vector_database import DocumentSearch

BASE = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app):
    app.state.search = DocumentSearch.build(
        BASE / "docs", BASE / "chroma_creativity")
    print(f"Indexed {app.state.search.collection.count()} sections")
    yield


app = FastAPI(title="AI and Human Creativity", lifespan=lifespan)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.get("/")
def home(request: Request):
    return {"status": "running",
            "chunks": request.app.state.search.collection.count()}


@app.post("/ask")
def ask(data: Question, request: Request):
    return request.app.state.search.search(data.question)


@app.post("/whatsapp")
async def whatsapp(request: Request):
    token = os.environ.get("TWILIO_AUTH_TOKEN")
    url = os.environ.get("PUBLIC_WEBHOOK_URL")
    if not token or not url:
        raise HTTPException(503, "Webhook not configured")
    form = await request.form()
    signature = request.headers.get("X-Twilio-Signature", "")
    if not RequestValidator(token).validate(url, form, signature):
        raise HTTPException(403, "Invalid Twilio signature")
    question = str(form.get("Body", "")).strip()
    if not question:
        reply = "Please send a text question about AI and human creativity."
    elif len(question) > 2000:
        reply = "Please send a shorter question (under 2,001 characters)."
    else:
        result = await run_in_threadpool(
            request.app.state.search.search, question)
        source = f"\n\nSource: {result['source']}" if result["source"] else ""
        reply = result["answer"][:1500 - len(source)] + source
    response = MessagingResponse()
    response.message(reply)
    return Response(str(response), media_type="application/xml")
