from pathlib import Path
import csv
import json

folder = Path("data/raw")

for file in sorted(folder.iterdir()):
    print("\n" + "=" * 60)
    print("FILE:", file.name)

    if file.suffix == ".csv":
        with open(file, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            header = next(reader, [])
            count = sum(1 for row in reader)

        print("Rows:", count)
        print("Columns:", header)

    elif file.suffix == ".json":
        print(json.dumps(json.loads(file.read_text()), indent=2))

    elif file.suffix == ".md":
        print(file.read_text(encoding="utf-8"))
