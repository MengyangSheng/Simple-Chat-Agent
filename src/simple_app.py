"""
Simple FastAPI app to test OpenAI integration without Teams SDK
"""
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI

# Load environment variables
load_dotenv()

# Initialize OpenAI client
api_key = os.getenv("OPENAI_API_KEY")
model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

if not api_key:
    raise ValueError("OPENAI_API_KEY not found in environment variables")

client = OpenAI(api_key=api_key)

# Create FastAPI app
app = FastAPI(title="Simple Chat Agent")

# Request/Response models
class MessageRequest(BaseModel):
    message: str

class MessageResponse(BaseModel):
    reply: str
    model: str
    tokens_used: int

# System prompt
SYSTEM_PROMPT = "You are a helpful AI assistant."

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model": model,
        "api_key": api_key[:20] + "..." if api_key else "Not set"
    }

@app.post("/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    """
    Chat with the AI agent
    """
    if not request.message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        # Call OpenAI API
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": request.message}
            ],
            max_tokens=500
        )
        
        # Extract reply
        reply = response.choices[0].message.content
        tokens_used = response.usage.total_tokens
        
        return MessageResponse(
            reply=reply,
            model=model,
            tokens_used=tokens_used
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Root endpoint with usage instructions"""
    return {
        "name": "Simple Chat Agent",
        "endpoints": {
            "GET /health": "Check API health",
            "POST /chat": "Send a message and get a response",
            "GET /docs": "Interactive API documentation"
        },
        "example": {
            "url": "POST http://localhost:3978/chat",
            "body": {"message": "Hello! How are you?"}
        }
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 3978))
    print(f"Starting server on http://localhost:{port}")
    print(f"API docs: http://localhost:{port}/docs")
    uvicorn.run(app, host="0.0.0.0", port=port)
