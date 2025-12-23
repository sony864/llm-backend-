from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import google.generativeai as genai
from typing import Optional

# === CONFIG ===
API_KEY = "AIzaSyAl_0_-klgeisoVQ_S3zzIsN2s0j6I2Ke4"  # Replace with your real Gemini key
genai.configure(api_key=API_KEY)
MODEL_NAME = "gemini-1.5-flash"

model = genai.GenerativeModel(
    MODEL_NAME,
    system_instruction="""
    You are an expert backend engineer. When given code or a description, explain it clearly in this JSON format:
    {
      "summary": "One-sentence overview",
      "what_it_does": "Step-by-step explanation",
      "inputs": "List expected inputs/parameters",
      "outputs": "What it returns",
      "edge_cases": ["List 2-3 potential issues or corner cases"],
      "improvements": "Optional suggestions"
    }
    Always respond ONLY in valid JSON. No extra text.
    """
)

app = FastAPI(
    title="LLM Backend Helper API",
    description="AI-powered code explainer for backend projects",
    version="1.0"
)

# Request body model
class ExplainRequest(BaseModel):
    code: str
    language: Optional[str] = "python"  # default to python
    description: Optional[str] = None  # optional natural language description

# Response model (for docs)
class ExplainResponse(BaseModel):
    summary: str
    what_it_does: str
    inputs: str
    outputs: str
    edge_cases: list[str]
    improvements: Optional[str]

@app.post("/ai/explain", response_model=ExplainResponse)
async def explain_code(request: ExplainRequest):
    """
    Send code or description → Get structured LLM explanation
    """
    if not request.code and not request.description:
        raise HTTPException(status_code=400, detail="Either 'code' or 'description' is required")
    
    try:
        if request.description:
            prompt = f"Explain this backend feature:\n{request.description}"
        else:
            prompt = f"""Explain this {request.language} code clearly:
```{request.language}
{request.code}
```"""

        response = model.generate_content(prompt)
        explanation_text = response.text.strip()

        # Try to parse JSON (because we forced JSON in system prompt)
        import json
        try:
            explanation = json.loads(explanation_text)
        except:
            # Fallback: return raw text if not JSON
            explanation = {"raw_explanation": explanation_text}

        return explanation

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM Error: {str(e)}")

@app.get("/")
def home():
    return {"message": "LLM Backend Helper API is running! Go to /docs for interactive UI"}

@app.get("/{path:path}")
def catch_all(path: str):
    return {"error": "Endpoint not found", "available_endpoints": ["/", "/ai/explain", "/docs"]}