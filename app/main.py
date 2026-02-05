"""FastAPI app: endpoints for streaming chat and PDF upload, robust they are."""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse, JSONResponse
import json
import asyncio
import uuid

from .schemas import ChatRequest, PDFUploadResponse, ErrorResponse
from .agent import run_agent
from .streaming import chunk_text
from .pdf_parser import parse_pdf_bytes, validate_pdf_file

app = FastAPI(title="RAG Chatbot - Minimal")

# Simple session storage for PDF knowledge (use Redis for production, hmmm)
pdf_knowledge_store: dict[str, str] = {}


@app.get("/health")
async def health():
    """Health check endpoint, simple it is."""
    return {"status": "ok"}


@app.post("/chat/stream")
async def chat_stream(payload: ChatRequest):
    """Stream agent response as SSE-like chunks, non-blocking we keep."""
    
    # Retrieve knowledge from uploaded PDF if session exists
    knowledge = None
    if payload.session_id:
        knowledge = pdf_knowledge_store.get(payload.session_id, None)

    async def event_generator():
        try:
            async for token in run_agent(payload.session_id, payload.question, knowledge):
                # ensure small chunks for tests
                async for c in chunk_text(token, size=32):
                    data = json.dumps({"text": c})
                    yield f"data: {data}\n\n"
            # final event
            yield f"data: {json.dumps({'done': True})}\n\n"
        except Exception as e:
            err = json.dumps({"error": str(e)})
            yield f"data: {err}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.post("/upload/pdf", response_model=PDFUploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """Accept PDF, parse and return metadata. Use this for agent knowledge."""
    content = await file.read()
    try:
        validate_pdf_file(file.filename, file.content_type, len(content))
        text, meta = parse_pdf_bytes(content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail="unable to parse pdf")

    if not text:
        raise HTTPException(status_code=400, detail="empty pdf")

    # Store knowledge in session store
    session_id = str(uuid.uuid4())
    pdf_knowledge_store[session_id] = text

    return JSONResponse({
        "filename": file.filename,
        "pages": meta.get("pages", 0),
        "text_length": len(text),
        "session_id": session_id
    })
