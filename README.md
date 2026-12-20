# Service Usage Dashboard

A lightweight full-stack dashboard for monitoring service usage and operational performance across eight services over 30 days.

## Features

- FastAPI backend serving service usage data.
- Dashboard displaying total requests, error rate and total cost.
- Service-level filtering.
- Daily request activity visualization.
- Usage records table.
- Data-quality information.
- Responsive layout for desktop and smaller screens.

## Technology Stack

**Backend**
- Python 3.8+
- FastAPI
- Uvicorn

**Frontend**
- HTML
- CSS
- JavaScript

**Data**
- JSON dataset


## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/bsanyukta26-dot/service-usage-dashboard.git
cd service-usage-dashboard
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

For Windows Git Bash:

```bash
source .venv/Scripts/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
uvicorn backend.main:app --reload
```

Open the dashboard at:

http://127.0.0.1:8000/

API documentation:

http://127.0.0.1:8000/docs


## Data Quality and Handling

The supplied dataset contained 241 records.

The following issues were identified and handled:

1. **Duplicate record:** One exact duplicate was removed.
2. **Missing latency:** Two missing `p95_ms` values were preserved as null rather than inventing measurements.
3. **Negative cost:** One negative cost value was excluded from cost calculations and represented as null.
4. **Inconsistent service name:** `Payments-API` was normalized to `payments-api`.

The original JSON dataset was not modified.

After cleaning, 240 records remained across eight services.

## Metrics

- **Total Requests:** Sum of requests across the selected records.
- **Error Rate:** Total errors divided by total requests, expressed as a percentage.
- **Total Cost:** Sum of valid, non-negative recorded costs in USD.

## Running Tests

Execute:

```bash
python -m unittest discover -s tests -v
```

## Project Goal

The dashboard is designed to help an operations lead quickly understand service activity, error rates and spending, and identify information that may require attention.