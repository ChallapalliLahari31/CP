"""Load generator for demo workload testing."""

import argparse
import asyncio
import random
import time

import httpx


PATTERNS = {
    "normal": [100],
    "increasing": [100, 300, 600, 1000, 1500],
    "spike": [100, 100, 1500, 1500, 100],
    "decreasing": [1500, 1000, 600, 300, 100],
}


async def send_requests(client: httpx.AsyncClient, url: str, count: int):
    tasks = []
    for _ in range(count):
        tasks.append(client.get(f"{url}/api/work"))
    responses = await asyncio.gather(*tasks, return_exceptions=True)
    success = sum(1 for r in responses if not isinstance(r, Exception) and r.status_code == 200)
    return success, count


async def run_pattern(base_url: str, pattern: str, duration: int, rate: int):
    rates = PATTERNS.get(pattern, [rate])
    step_duration = max(duration // len(rates), 1)

    print(f"Load test: pattern={pattern}, duration={duration}s, base_rate={rate} req/min")
    print(f"Target URL: {base_url}")
    print("-" * 50)

    async with httpx.AsyncClient(timeout=30.0) as client:
        for step, target_rate in enumerate(rates):
            actual_rate = rate if pattern == "normal" else target_rate
            rps = max(actual_rate / 60, 0.5)
            interval = 1.0 / rps
            end_time = time.time() + step_duration

            print(f"Step {step + 1}: {actual_rate} req/min ({rps:.1f} req/s) for {step_duration}s")

            total_sent = 0
            total_success = 0

            while time.time() < end_time:
                batch = max(1, int(rps))
                success, sent = await send_requests(client, base_url, batch)
                total_sent += sent
                total_success += success
                await asyncio.sleep(interval)

            print(f"  Sent: {total_sent}, Success: {total_success}")

    print("-" * 50)
    print("Load test completed.")


def main():
    parser = argparse.ArgumentParser(description="Load generator for demo workload app")
    parser.add_argument("--url", default="http://localhost:8080", help="Workload app URL")
    parser.add_argument("--rate", type=int, default=100, help="Requests per minute")
    parser.add_argument("--duration", type=int, default=60, help="Total duration in seconds")
    parser.add_argument(
        "--pattern",
        choices=["normal", "increasing", "spike", "decreasing"],
        default="normal",
        help="Traffic pattern",
    )
    args = parser.parse_args()

    asyncio.run(run_pattern(args.url, args.pattern, args.duration, args.rate))


if __name__ == "__main__":
    main()
