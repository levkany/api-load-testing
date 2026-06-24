#!/usr/bin/env python3
"""Simple constant-rate load tester.

Sends a fixed number of HTTP requests per second to a target URL using the
``X-API-KEY`` header. The URL and the request rate can be changed via
command-line options.

Examples:
    python test-rate-limit-ai-agent.py
    python test-rate-limit-ai-agent.py --rps 50 --duration 30
    python test-rate-limit-ai-agent.py --url https://example.com/ --api-key MY_KEY
"""

import argparse
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import requests


def parse_args():
    """Parse command-line arguments for the load tester.

    Returns:
        argparse.Namespace: Parsed command-line arguments containing:
            - url: Target URL to send requests to
            - api_key: API key for X-API-KEY header
            - rps: Requests per second rate (default: 100)
            - duration: Test duration in seconds (default: 10)
            - method: HTTP method to use (default: GET)
            - timeout: Per-request timeout in seconds (default: 10)
            - workers: Thread pool size (default: 200)
    """
    parser = argparse.ArgumentParser(description="Constant requests-per-second load tester.")
    parser.add_argument("--url", help="Target URL.")
    parser.add_argument("--api-key", help="Value for the X-API-KEY header.")
    parser.add_argument("--rps", type=int, default=100, help="Requests per second (default: 100).")
    parser.add_argument("--duration", type=float, default=10, help="How many seconds to run (default: 10).")
    parser.add_argument("--method", default="GET", help="HTTP method (default: GET).")
    parser.add_argument("--timeout", type=float, default=10, help="Per-request timeout in seconds (default: 10).")
    parser.add_argument("--workers", type=int, default=200, help="Thread pool size (default: 200).")
    return parser.parse_args()


def main():
    """Execute the constant-rate load test.

    Sends HTTP requests at a constant rate to the specified URL and collects
    response statistics. Results are printed to stdout after completion.

    Raises:
        ValueError: If the URL argument is not provided.
    """
    args = parse_args()

    if not args.url:
        raise ValueError("URL is required")

    headers = {}

    if args.api_key:
        headers["X-API-KEY"] = args.api_key

    session = requests.Session()

    results = Counter()
    lock = threading.Lock()
    sent = 0

    def fire():
        """Send a single HTTP request and record the result.

        Executes an HTTP request using the configured method, URL, headers,
        and timeout. Records the HTTP status code or error type in the
        shared results counter.
        """
        try:
            resp = session.request(
                args.method,
                args.url,
                headers=headers,
                timeout=args.timeout,
            )
            key = str(resp.status_code)
        except requests.RequestException as exc:
            key = f"ERROR:{type(exc).__name__}"
        with lock:
            results[key] += 1

    total = int(args.rps * args.duration)
    print(
        f"Sending {args.rps} req/s for {args.duration}s "
        f"(~{total} requests) to {args.url}"
    )

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        for second in range(int(args.duration)):
            batch_start = time.perf_counter()
            for _ in range(args.rps):
                executor.submit(fire)
                sent += 1
            # Keep each batch aligned to a 1-second window.
            elapsed = time.perf_counter() - batch_start
            if elapsed < 1:
                time.sleep(1 - elapsed)
        print("All requests submitted, waiting for in-flight responses...")

    wall = time.perf_counter() - start
    completed = sum(results.values())

    print("\n--- Results ---")
    print(f"Submitted:        {sent}")
    print(f"Completed:        {completed}")
    print(f"Wall clock:       {wall:.2f}s")
    print(f"Effective rate:   {completed / wall:.1f} req/s")
    print("Status breakdown:")
    for key, count in sorted(results.items()):
        print(f"  {key}: {count}")


if __name__ == "__main__":
    main()
