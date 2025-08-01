from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import time
import logging
import uvicorn

from app.models import GrammarCorrector, Paraphraser
from fastapi.middleware.cors import CORSMiddleware


# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize models
grammar_corrector = None
paraphraser = None

def load_models():
    global grammar_corrector, paraphraser
    try:
        grammar_corrector = GrammarCorrector()
    except Exception as e:
        logger.error(f"Error loading grammar correction model: {e}")
        grammar_corrector = None
    
    try:
        paraphraser = Paraphraser()
    except Exception as e:
        logger.error(f"Error loading paraphrasing models: {e}")
        paraphraser = None

# Define API models
class GrammarRequest(BaseModel):
    text: str

class GrammarResponse(BaseModel):
    original: str
    corrected: str
    processing_time: float

class ParaphraseRequest(BaseModel):
    text: str
    model_type: str = "short"  # "short" or "long"
    num_return_sequences: int = 1

class ParaphraseResponse(BaseModel):
    original: str
    paraphrased: List[str]
    processing_time: float

# Create FastAPI app
app = FastAPI(
    title="Grammar & Paraphrasing API",
    description="API for grammar correction and text paraphrasing using open-source models",
    version="1.0.0"
)

# Allow CORS for Chrome Extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Temporarily allow any origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    load_models()

@app.get("/")
async def root():
    return {"message": "Grammar & Paraphrasing API. Use /docs for API documentation."}

@app.post("/grammar/correct", response_model=GrammarResponse)
async def correct_grammar(request: GrammarRequest):
    if grammar_corrector is None:
        raise HTTPException(status_code=503, detail="Grammar correction model not available")
    
    start_time = time.time()
    
    try:
        corrected_text = grammar_corrector.correct(request.text)
        processing_time = time.time() - start_time
        
        return GrammarResponse(
            original=request.text,
            corrected=corrected_text,
            processing_time=processing_time
        )
    except Exception as e:
        logger.error(f"Error in grammar correction: {e}")
        raise HTTPException(status_code=500, detail=f"Error during grammar correction: {str(e)}")

@app.post("/paraphrase", response_model=ParaphraseResponse)
async def paraphrase_text(request: ParaphraseRequest):
    if paraphraser is None:
        raise HTTPException(status_code=503, detail="Paraphrasing model not available")
    
    start_time = time.time()
    
    try:
        paraphrased_texts = paraphraser.paraphrase(
            request.text, 
            model_type=request.model_type,
            num_return_sequences=request.num_return_sequences
        )
        processing_time = time.time() - start_time
        
        return ParaphraseResponse(
            original=request.text,
            paraphrased=paraphrased_texts,
            processing_time=processing_time
        )
    except Exception as e:
        logger.error(f"Error in paraphrasing: {e}")
        raise HTTPException(status_code=500, detail=f"Error during paraphrasing: {str(e)}")

@app.get("/status")
async def status():
    return {
        "grammar_model": "loaded" if grammar_corrector is not None else "not loaded",
        "paraphraser_model": "loaded" if paraphraser is not None else "not loaded"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 