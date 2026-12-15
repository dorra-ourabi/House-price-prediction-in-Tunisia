import json
import pathlib


def save_raw_listings(records: list[dict], filename: str = "grand_tunis_raw.jsonl") -> dict:
    """Append raw scraped listing dictionaries to data/raw."""
    output_dir = pathlib.Path(__file__).resolve().parent.parent.parent / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / filename
    with output_path.open("a", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return {"saved_count": len(records), "file_path": str(output_path)}