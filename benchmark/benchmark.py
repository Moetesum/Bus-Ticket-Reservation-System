"""Sequential vs parallel filtering of trip records (Python multiprocessing)."""
import csv
import os
import random
import statistics
import time
from multiprocessing import Pool
from pathlib import Path

CITIES = ["Karachi", "Hyderabad", "Sukkur", "Larkana", "Multan", "Lahore"]
SIZES = [1_000, 10_000, 100_000, 1_000_000]
RUNS = 5

_records = []  # each worker keeps its own copy, loaded once when it starts


def generate(count):
    rng = random.Random(42)  # fixed seed: same data on every run
    return [
        (i, rng.choice(CITIES), rng.choice(CITIES), rng.randint(500, 5000), rng.randint(0, 32))
        for i in range(count)
    ]


def filter_range(bounds):
    start, end = bounds
    return [
        r for r in _records[start:end]
        if r[1] == "Karachi" and r[2] == "Hyderabad" and r[3] <= 3000 and r[4] > 0
    ]


def load(records):
    global _records
    _records = records


def by_fare(record):
    return record[3], record[0]


def sequential():
    return sorted(filter_range((0, len(_records))), key=by_fare)


def parallel(pool, workers):
    size = len(_records)
    chunks = [(i * size // workers, (i + 1) * size // workers) for i in range(workers)]
    parts = pool.map(filter_range, chunks)
    return sorted((r for part in parts for r in part), key=by_fare)


def measure(function):
    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        result = function()
        times.append(time.perf_counter() - start)
    return statistics.median(times), result


def main():
    cores = os.cpu_count() or 1
    rows = []
    print(f"CPU cores (logical): {cores}")
    print(f"{'records':>9} {'workers':>7} {'time (ms)':>10} {'speedup':>8} {'efficiency':>10}")

    for size in SIZES:
        records = generate(size)
        load(records)
        base, expected = measure(sequential)
        rows.append([size, 1, base * 1000, 1.0, 1.0])

        for workers in sorted({2, 4, cores} - {1}):
            # Pool start-up is not timed; a running server would keep it open
            with Pool(workers, initializer=load, initargs=(records,)) as pool:
                pool.map(filter_range, [(0, 0)] * workers)  # warm up
                elapsed, result = measure(lambda: parallel(pool, workers))
            assert result == expected, "parallel and sequential results differ"
            rows.append([size, workers, elapsed * 1000, base / elapsed, base / elapsed / workers])

        for row in (r for r in rows if r[0] == size):
            print(f"{row[0]:>9} {row[1]:>7} {row[2]:>10.3f} {row[3]:>8.2f} {row[4]:>10.2f}")

    output = Path(__file__).with_name("results.csv")
    with output.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["records", "workers", "time_ms", "speedup", "efficiency"])
        writer.writerows(rows)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
