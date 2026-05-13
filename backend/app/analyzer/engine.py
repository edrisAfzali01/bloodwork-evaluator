from app.analyzer.rules import REFERENCE_RANGES
from app.schemas import LabResultInput, AnalyzedMarker


def normalize_marker_name(name: str) -> str:
    return name.strip().lower().replace(" ", "_").replace("-", "_")


def format_reference_range(low, high, unit: str) -> str:
    if low is not None and high is not None:
        return f"{low} - {high} {unit}"
    if low is not None and high is None:
        return f">= {low} {unit}"
    if low is None and high is not None:
        return f"< {high} {unit}"
    return f"No standard range available"


def classify_marker(value: float, low, high) -> str:
    if low is not None and value < low:
        return "low"

    if high is not None and value > high:
        return "high"

    return "normal"


def build_message(display_name: str, status: str, description: str) -> str:
    if status == "low":
        return f"{display_name} is below the typical reference range. {description}"
    if status == "high":
        return f"{display_name} is above the typical reference range. {description}"
    if status == "normal":
        return f"{display_name} is within the typical reference range. {description}"

    return f"{display_name} could not be analyzed because this marker is not currently supported."


def analyze_marker(result: LabResultInput) -> AnalyzedMarker:
    normalized_name = normalize_marker_name(result.name)

    rule = REFERENCE_RANGES.get(normalized_name)

    if rule is None:
        return AnalyzedMarker(
            name=normalized_name,
            display_name=result.name,
            value=result.value,
            unit=result.unit,
            status="unknown",
            category="Unknown",
            message=f"{result.name} is not currently supported by the analyzer.",
            reference_range="Unknown"
        )

    expected_unit = rule["unit"]

    if result.unit != expected_unit:
        return AnalyzedMarker(
            name=normalized_name,
            display_name=rule["display_name"],
            value=result.value,
            unit=result.unit,
            status="unknown",
            category=rule["category"],
            message=(
                f"{rule['display_name']} uses {expected_unit} in this analyzer, "
                f"but you provided {result.unit}. Unit conversion is not supported yet."
            ),
            reference_range=format_reference_range(rule["low"], rule["high"], expected_unit)
        )

    status = classify_marker(
        value=result.value,
        low=rule["low"],
        high=rule["high"]
    )

    return AnalyzedMarker(
        name=normalized_name,
        display_name=rule["display_name"],
        value=result.value,
        unit=result.unit,
        status=status,
        category=rule["category"],
        message=build_message(
            display_name=rule["display_name"],
            status=status,
            description=rule["description"]
        ),
        reference_range=format_reference_range(rule["low"], rule["high"], expected_unit)
    )


def analyze_results(results: list[LabResultInput]) -> list[AnalyzedMarker]:
    return [analyze_marker(result) for result in results]


def build_summary(markers: list[AnalyzedMarker]) -> str:
    known_markers = [marker for marker in markers if marker.status != "unknown"]
    abnormal_markers = [
        marker for marker in known_markers
        if marker.status in ["low", "high"]
    ]

    if not known_markers:
        return "No supported biomarkers were provided."

    if not abnormal_markers:
        return f"All {len(known_markers)} supported biomarkers were within the typical reference range."

    abnormal_names = ", ".join(marker.display_name for marker in abnormal_markers)

    return (
        f"{len(abnormal_markers)} out of {len(known_markers)} supported biomarkers "
        f"were outside the typical reference range: {abnormal_names}."
    )