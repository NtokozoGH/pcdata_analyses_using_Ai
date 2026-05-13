import csv
import os
from pathlib import Path


def sanitize_filename(name: str) -> str:
    """Make a safe filename from a branch name."""
    valid = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_- "
    sanitized = "".join(ch if ch in valid else "_" for ch in name).strip()
    return sanitized.replace(" ", "_") or "unknown"


def split_laptop_branches(csv_path: Path, output_dir: Path, branch_field: str = "PC Make") -> None:
    """Split the CSV into one .txt file per laptop branch value."""
    output_dir.mkdir(parents=True, exist_ok=True)

    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        if branch_field not in reader.fieldnames:
            raise ValueError(f"Branch field '{branch_field}' not found in CSV columns: {reader.fieldnames}")

        groups = {}
        for row in rows:
            branch = row.get(branch_field, "Unknown") or "Unknown"
            groups.setdefault(branch, []).append(row)

        for branch, branch_rows in sorted(groups.items()):
            filename = sanitize_filename(branch) + ".txt"
            output_path = output_dir / filename
            with output_path.open("w", encoding="utf-8", newline="") as out_file:
                writer = csv.DictWriter(out_file, fieldnames=reader.fieldnames)
                writer.writeheader()
                writer.writerows(branch_rows)

    print(f"Wrote {len(groups)} branch files to: {output_dir}")


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    csv_path = root / "pc_data.csv"
    output_dir = Path(__file__).resolve().parent / "branches"
    split_laptop_branches(csv_path, output_dir)


if __name__ == "__main__":
    main()
