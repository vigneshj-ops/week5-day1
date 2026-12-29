
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, FileResponse
from pydantic import BaseModel
import asyncio
import os

app = FastAPI(title="Week 5 Day 1 - Streaming Endpoint")


# Request model
class ChatRequest(BaseModel):
    message: str


# Home page
@app.get("/")
async def home():
    return FileResponse("index.html")


# Health check
@app.get("/health")
async def health():
    return {"status": "healthy"}


# POST streaming endpoint
@app.post("/chat/stream")
async def chat_stream(data: ChatRequest, request: Request):

    async def generate():

        try:
            # Mock AI response (no API credits required)
            answer = (
                "Artificial Intelligence is a technology that helps "
                "computers learn, solve problems and perform tasks "
                "that normally require human intelligence. "
                "It is used in chatbots, healthcare, education and many "
                "other real-world applications."
            )

            # Split response into chunks
            words = answer.split()

            for word in words:

                # Check whether browser disconnected
                if await request.is_disconnected():
                    print("Client disconnected.")
                    return

                # Send one chunk as Server-Sent Event
                yield f"data: {word} \n\n"

                # Delay to demonstrate gradual streaming
                await asyncio.sleep(0.25)

            # Send final event
            if not await request.is_disconnected():
                yield "data: [DONE]\n\n"

        except asyncio.CancelledError:
            print("Streaming cancelled because client disconnected.")
            raise

        except Exception as error:
            print("Streaming error:", error)

            # Send error event if connection is still available
            if not await request.is_disconnected():
                yield f"event: error\ndata: Streaming failed\n\n"

        finally:
            print("Streaming connection closed.")

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )