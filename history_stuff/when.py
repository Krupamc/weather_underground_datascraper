import csv
from datetime import datetime, timedelta
from pathlib import Path

data_dir = Path("data")

for f in data_dir.iterdir():
    print(f)

def parse_day(row):
    for key, fmt in (("observed_at_local", "%Y-%m-%dT%H:%M:%S"), ("date", "%Y-%m-%d")):
        value = (row.get(key) or "").strip()
        if value:
            try:
                return datetime.strptime(value, fmt).date()
            except ValueError:
                continue
    return None

def load_days(path):
    days = set()
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            d = parse_day(row)
            if d:
                days.add(d)

    return sorted(days)

def group_ranges(days):
    ranges = []
    start = prev = days[0]
    for d in days[1:]:
        if d - prev == timedelta(days=1):
            prev = d
            continue
        ranges.append((start, prev))
        start = prev = d
    ranges.append((start, prev))
    return ranges

# List every range and single days
def report(path):
    station = path.name.replace("_scraped_data.csv", "")
    days = load_days(path)


    print(f"Station: {station}")

    if not days:
        print("No data found.")
        return

    ranges = group_ranges(days)
    multi = [(s, e) for s, e in ranges if s != e]
    single = [s for s, e in ranges if s == e]

    print(f"Total days with data: {len(days)}")
    print(f"First date: {days[0]}")
    print(f"Last date (ended): {days[-1]}")

    print(f"\nRanges (l{len(multi)}):")
    for s, e in multi:
        print(f"{s} -> {e}  ({(e - s).days + 1} days)")
    if not multi:
        print("none")

    print(f"\nSeperate dates ({len(single)}):")
    for s in single:
        print(f"{s}")
    if not single:
        print("None")

    gaps = []
    for (_, e1), (s2, _) in zip(ranges, ranges[1:]):
        gaps.append((e1 + timedelta(days=1), s2 - timedelta(days=1)))
    print(f"\nGaps between ranges ({len(gaps)}):")
    for g_start, g_end in gaps:
        print(f"{g_start} -> {g_end}  ({(g_end - g_start).days + 1} days missing)")
    if not gaps:
        print("none")


def main():
    files = sorted(data_dir.glob("*_scraped_data.csv"))
    if not files:
        print(f"No CSV files found in {data_dir.resolve()}")
        return
    for path in files:
        report(path)
        print()

if __name__ == "__main__":
    main()