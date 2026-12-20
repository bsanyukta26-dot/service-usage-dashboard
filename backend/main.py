
import json
from pathlib import Path

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException, Query


# Locate the supplied dataset
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "service-usage.json"

app = FastAPI(title="Service Usage Dashboard API")

FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)


def load_usage_data():
    """Load and clean the original service usage dataset."""

    with open(DATA_FILE, "r") as file:
        records = json.load(file)

    cleaned_records = []
    seen_records = set()

    quality = {
        "original_records": len(records),
        "duplicates_removed": 0,
        "missing_latency_values": 0,
        "negative_cost_values": 0,
        "normalized_service_names": 0
    }

    for record in records:
        cleaned = record.copy()

        # Normalize service names
        original_service = cleaned["service"]
        cleaned["service"] = original_service.strip().lower()

        if cleaned["service"] != original_service:
            quality["normalized_service_names"] += 1

        # Count missing latency values
        if cleaned.get("p95_ms") is None:
            quality["missing_latency_values"] += 1

        # Exclude negative costs from calculations
        if cleaned.get("cost_usd") is not None:
            if cleaned["cost_usd"] < 0:
                quality["negative_cost_values"] += 1
                cleaned["cost_usd"] = None

        # Remove exact duplicates after normalization
        record_key = tuple(sorted(cleaned.items()))

        if record_key in seen_records:
            quality["duplicates_removed"] += 1
            continue

        seen_records.add(record_key)
        cleaned_records.append(cleaned)

    quality["cleaned_records"] = len(cleaned_records)

    return cleaned_records, quality


# Load data when the application starts
usage_data, data_quality = load_usage_data()


@app.get("/")
def home():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/api/services")
def get_services():
    services = sorted(set(record["service"] for record in usage_data))
    return {"services": services}


@app.get("/api/usage")
def get_usage(
    service: str = Query(default=None)
):
    records = usage_data

    if service:
        service_name = service.strip().lower()
        records = [
            record for record in records
            if record["service"] == service_name
        ]

    return {
        "count": len(records),
        "records": records
    }


@app.get("/api/summary")
def get_summary(
    service: str = Query(default=None)
):
    records = usage_data

    if service:
        service_name = service.strip().lower()
        records = [
            record for record in records
            if record["service"] == service_name
        ]

        if not records:
            raise HTTPException(
                status_code=404,
                detail="Service not found"
            )

    total_requests = sum(r["requests"] for r in records)
    total_errors = sum(r["errors"] for r in records)

    error_rate = (
        total_errors / total_requests * 100
        if total_requests > 0 else 0
    )

    total_cost = sum(
        r["cost_usd"] for r in records
        if r["cost_usd"] is not None
    )

    return {
        "total_requests": total_requests,
        "error_rate_percent": round(error_rate, 2),
        "total_cost_usd": round(total_cost, 2),
        "data_quality": data_quality
    }
