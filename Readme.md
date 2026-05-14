# ML/MLOps Engineering Internship Task

## Project Overview

This project implements a minimal MLOps-style batch pipeline in Python.

The pipeline:

- Loads configuration from YAML
- Reads OHLCV CSV data
- Computes rolling mean on close prices
- Generates binary trading signals
- Writes structured metrics JSON
- Produces detailed logs
- Runs locally and inside Docker

---

## Project Structure

mlops-task/
│
├── run.py
├── config.yaml
├── data.csv
├── requirements.txt
├── Dockerfile
├── README.md
├── metrics.json
└── run.log

---

## Install Dependencies

pip install -r requirements.txt

---

## Local Run

python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

---

## Docker Build

docker build -t mlops-task .

---

## Docker Run

docker run --rm mlops-task

---

## Example metrics.json

{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.499,
    "latency_ms": 120,
    "seed": 42,
    "status": "success"
}
