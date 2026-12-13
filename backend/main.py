
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from analyzer import analyze_billing_csv
from ai_recommender import generate_recommendations


app = FastAPI(
    title="CloudWise AI",
    description="AI-powered cloud cost analysis platform",
    version="1.0.0"
)



app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://cloudwise-ai-1.onrender.com"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)



class RecommendationRequest(BaseModel):
    analysis: dict


@app.get("/")
def home():
    return {
        "message": "Welcome to CloudWise AI",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file."
        )

    try:
        result = analyze_billing_csv(file.file)

        return {
            "success": True,
            "data": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to analyse the uploaded file."
        )

    finally:
        file.file.close()


@app.post("/recommendations")
def recommendations(request: RecommendationRequest):

    try:
        result = generate_recommendations(request.analysis)

        return {
            "success": True,
            "recommendations": result
        }

    except Exception as error:
        print(f"Gemini API error: {error}")

        raise HTTPException(
            status_code=502,
            detail="Unable to generate AI recommendations. Check the API key, model availability and API quota."
        )
