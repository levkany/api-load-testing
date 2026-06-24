# API Load Testing

Simple constant-rate HTTP load tester. Sends a fixed number of requests per second to a target URL and prints a status-code breakdown.

## Setup

```bash
pip install requests
```

## Quick usage

```bash
# 100 req/s for 10 seconds (defaults)
python main.py --url https://example.com/api

# Custom rate and duration
python main.py --url https://example.com/api --rps 50 --duration 30

# With API key header
python main.py --url https://example.com/api --api-key YOUR_KEY
```

## Options

| Option | Default | Description |
|--------|---------|-------------|
| `--url` | — | Target URL (required) |
| `--api-key` | — | Value for the `X-API-KEY` header |
| `--rps` | `100` | Requests per second |
| `--duration` | `10` | Test duration in seconds |
| `--method` | `GET` | HTTP method |
| `--timeout` | `10` | Per-request timeout in seconds |
| `--workers` | `200` | Thread pool size |
