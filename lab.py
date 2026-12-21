"""Turn out-of-order dimension snapshots into validated, non-overlapping SCD Type 2 history."""

from collections import defaultdict
from datetime import date
import json


def analyze(data):
    histories = defaultdict(dict)
    for row in data["observations"]:
        key, day, state = row["key"], row["day"], row["state"]
        if not isinstance(key, str) or not key or (state is not None and not isinstance(state, dict)):
            raise ValueError("invalid key or state")
        parsed = date.fromisoformat(day)
        if day != parsed.isoformat():
            raise ValueError("dates must use YYYY-MM-DD")
        encoded = json.dumps(state, allow_nan=False, sort_keys=True)
        if day in histories[key] and histories[key][day] != encoded:
            raise ValueError(f"conflicting observations for {key} on {day}")
        histories[key][day] = encoded
    result = []
    for key, days in sorted(histories.items()):
        current = None
        previous = "null"
        for day, encoded in sorted(days.items()):
            if encoded == previous:
                continue
            if current is not None:
                current["until"] = day
            state = json.loads(encoded)
            current = None if state is None else {"key": key, "from": day, "until": None, "state": state}
            if current is not None:
                result.append(current)
            previous = encoded
    return {"history": result}


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Path to a JSON input file")
    args = parser.parse_args()
    try:
        result = analyze(json.loads(args.input.read_text(encoding="utf-8")))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
        parser.exit(2, f"invalid input: {exc}\n")
