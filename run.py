import pandas as pd
import numpy as np
import yaml
import json
import argparse
import logging
import time
import os

# -----------------------------
# Command Line Arguments
# -----------------------------

parser = argparse.ArgumentParser()

parser.add_argument("--input", required=True)
parser.add_argument("--config", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--log-file", required=True)

args = parser.parse_args()

# -----------------------------
# Logging Setup
# -----------------------------

logging.basicConfig(
    filename=args.log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# -----------------------------
# Start Timer
# -----------------------------

start_time = time.time()

try:

    logging.info("Job started")

    # -----------------------------
    # Validate Config File
    # -----------------------------

    if not os.path.exists(args.config):
        raise FileNotFoundError("Config file not found")

    # -----------------------------
    # Load Config YAML
    # -----------------------------

    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    # -----------------------------
    # Validate Config Keys
    # -----------------------------

    required_keys = ["seed", "window", "version"]

    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing config key: {key}")

    seed = config["seed"]
    window = config["window"]
    version = config["version"]

    logging.info(f"Config loaded: {config}")

    # -----------------------------
    # Reproducibility
    # -----------------------------

    np.random.seed(seed)

    # -----------------------------
    # Validate Input CSV
    # -----------------------------

    if not os.path.exists(args.input):
        raise FileNotFoundError("Input CSV file not found")

    # -----------------------------
    # Load Dataset
    # -----------------------------

    df = pd.read_csv(args.input, quotechar='"')    


    # -----------------------------
    # Dataset Validations
    # -----------------------------

    if df.empty:
        raise ValueError("CSV file is empty")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    logging.info(f"Rows loaded: {len(df)}")

    # -----------------------------
    # Rolling Mean
    # -----------------------------

    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    logging.info("Rolling mean calculated")

    # -----------------------------
    # Signal Generation
    # -----------------------------

    df["signal"] = np.where(
        df["close"] > df["rolling_mean"],
        1,
        0
    )

    logging.info("Signals generated")

    # -----------------------------
    # Metrics Calculation
    # -----------------------------

    rows_processed = len(df)

    signal_rate = float(df["signal"].mean())

    latency_ms = int((time.time() - start_time) * 1000)

    # -----------------------------
    # Success Metrics JSON
    # -----------------------------

    metrics = {
        "version": version,
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(signal_rate, 4),
        "latency_ms": latency_ms,
        "seed": seed,
        "status": "success"
    }

    # -----------------------------
    # Write metrics.json
    # -----------------------------

    with open(args.output, "w") as f:
        json.dump(metrics, f, indent=4)

    logging.info(f"Metrics: {metrics}")

    logging.info("Job completed successfully")

    # Print metrics to stdout
    print(json.dumps(metrics, indent=4))

except Exception as e:

    logging.exception("Error occurred")

    latency_ms = int((time.time() - start_time) * 1000)

    error_metrics = {
        "version": "v1",
        "status": "error",
        "error_message": str(e),
        "latency_ms": latency_ms
    }

    with open(args.output, "w") as f:
        json.dump(error_metrics, f, indent=4)

    print(json.dumps(error_metrics, indent=4))

    exit(1)
