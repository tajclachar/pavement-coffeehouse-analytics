"""Concatenates the per-month synthetic exports into the three combined
CSVs the analysis package reads.

This mirrors the original team's actual workflow -- their own writeup
described refreshing the dataset with `cat NEW_WEEK.csv >> Combined_....csv`
-- so combining here just glues text files together (one header, then every
month's data rows in order), instead of loading them into a table and
writing them back out. That keeps the exact formatting the generator wrote
(like the fixed 2- and 8-decimal money/tax strings) identical between the
per-month files and the combined files.

Run as a script:  python -m pavement_synth.combine
"""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = REPO_ROOT / "data" / "raw"
COMBINED_DIR = REPO_ROOT / "data" / "combined"

# Maps each raw subfolder to the name of the combined file it should produce.
SOURCES = {
    "order_details": "Combined_OrderDetails.csv",
    "item_selection": "Combined_ItemSelection.csv",
    "item_modifiers": "Combined_ItemModifier.csv",
}


def list_csv_files(folder: Path) -> list[Path]:
    """Every .csv file in a folder, sorted so months combine in order."""
    csv_files = []
    for filename in os.listdir(folder):
        if filename.endswith(".csv"):
            csv_files.append(folder / filename)
    csv_files.sort()
    return csv_files


def combine_one_source(monthly_folder: Path, output_path: Path) -> int:
    """Glue every monthly file in `monthly_folder` into one file at `output_path`.

    Only the first file's header row is kept; every other file's header row
    is skipped since they're all identical. Returns the number of data rows written.
    """
    files = list_csv_files(monthly_folder)
    if not files:
        raise FileNotFoundError(f"No monthly files found in {monthly_folder}; run generate.py first.")

    total_rows_written = 0
    output_file = open(output_path, "w", encoding="utf-8", newline="")

    header_written = False
    for month_file in files:
        input_file = open(month_file, "r", encoding="utf-8", newline="")
        lines = input_file.read().splitlines()
        input_file.close()

        if not lines:
            continue

        if not header_written:
            output_file.write(lines[0] + "\n")
            header_written = True

        data_lines = lines[1:]  # every line except the header
        for line in data_lines:
            output_file.write(line + "\n")
        total_rows_written += len(data_lines)

    output_file.close()
    return total_rows_written


def combine_dataset(raw_dir: Path = RAW_DIR, combined_dir: Path = COMBINED_DIR) -> None:
    combined_dir.mkdir(parents=True, exist_ok=True)

    for subfolder_name, output_filename in SOURCES.items():
        monthly_folder = raw_dir / subfolder_name
        output_path = combined_dir / output_filename

        row_count = combine_one_source(monthly_folder, output_path)
        print(f"Wrote {output_path} ({row_count} rows)")


if __name__ == "__main__":
    combine_dataset()
