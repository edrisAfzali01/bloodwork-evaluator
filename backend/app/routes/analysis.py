from fastapi import APIRouter
from app.schemas import AnalyzeRequest, AnalyzeResponse
from app.analyzer.engine import analyze_results, build_summary

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_bloodwork(request: AnalyzeRequest):
    markers = analyze_results(request.results)
    summary = build_summary(markers)

    return AnalyzeResponse(
        summary=summary,
        markers=markers,
        disclaimer=(
            "This tool is for educational and informational purposes only."
            "It does not provide medical advice, diagnosis, or treatment."
            "Always consult a licensed healthcare professional about lab results."
        )
    )