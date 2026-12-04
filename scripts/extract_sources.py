#!/usr/bin/env python3
"""Extract a searchable, read-only corpus from the Lead Well source materials."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path
from typing import Any

from docx import Document
from openpyxl import load_workbook
from PIL import Image
from pptx import Presentation
from pypdf import PdfReader


TEXT_EXTENSIONS = {".md", ".txt", ".jsx", ".js", ".html", ".json", ".xml"}
SUPPORTED_EXTENSIONS = TEXT_EXTENSIONS | {".csv", ".xlsx", ".docx", ".pdf", ".pptx", ".png", ".jpg", ".jpeg", ".zip"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def decode_text(data: bytes) -> str:
    for encoding in ("utf-8-sig", "utf-8", "utf-16", "cp1252"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def rows_to_records(text: str) -> dict[str, Any]:
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        return {"headers": [], "rows": []}
    headers = [cell.strip() for cell in rows[0]]
    body = []
    for row in rows[1:]:
        padded = row + [""] * max(0, len(headers) - len(row))
        body.append({headers[i] if headers[i] else f"column_{i + 1}": padded[i] for i in range(min(len(headers), len(padded)))})
    return {"headers": headers, "rows": body}


def extract_docx(data: bytes) -> dict[str, Any]:
    document = Document(io.BytesIO(data))
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    tables = []
    for table in document.tables:
        tables.append([[cell.text.strip() for cell in row.cells] for row in table.rows])
    return {"paragraphs": paragraphs, "tables": tables}


def extract_pptx(data: bytes) -> dict[str, Any]:
    deck = Presentation(io.BytesIO(data))
    slides = []
    for index, slide in enumerate(deck.slides, start=1):
        text = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                text.append(shape.text.strip())
        notes = []
        if slide.has_notes_slide:
            for shape in slide.notes_slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    notes.append(shape.text.strip())
        slides.append({"slide": index, "text": text, "notes": notes, "shape_count": len(slide.shapes)})
    return {"slide_count": len(slides), "slides": slides}


def extract_pdf(data: bytes) -> dict[str, Any]:
    reader = PdfReader(io.BytesIO(data))
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        pages.append({"page": index, "text": (page.extract_text() or "").strip()})
    return {"page_count": len(pages), "pages": pages}


def extract_xlsx(data: bytes) -> dict[str, Any]:
    workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=False)
    sheets = []
    for worksheet in workbook.worksheets:
        values = []
        for row in worksheet.iter_rows():
            row_values = [cell.value for cell in row]
            while row_values and row_values[-1] is None:
                row_values.pop()
            if any(value is not None for value in row_values):
                values.append(row_values)
        sheets.append({"name": worksheet.title, "rows": values})
    return {"sheets": sheets}


def extract_image(data: bytes) -> dict[str, Any]:
    image = Image.open(io.BytesIO(data))
    return {"width": image.width, "height": image.height, "mode": image.mode, "format": image.format}


def extract_zip(data: bytes, source_name: str) -> dict[str, Any]:
    entries = []
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            ext = Path(info.filename).suffix.lower()
            if ext not in SUPPORTED_EXTENSIONS or ext == ".zip":
                continue
            payload = archive.read(info)
            try:
                content = extract_bytes(payload, ext, f"{source_name}::{info.filename}")
                entries.append({"path": info.filename, "size": info.file_size, "sha256": digest(payload), "content": content})
            except Exception as error:  # keep the rest of the archive available
                entries.append({"path": info.filename, "size": info.file_size, "sha256": digest(payload), "error": str(error)})
    return {"entries": entries}


def extract_bytes(data: bytes, ext: str, source_name: str) -> dict[str, Any]:
    if ext in TEXT_EXTENSIONS:
        return {"text": decode_text(data)}
    if ext == ".csv":
        text = decode_text(data)
        return {"text": text, **rows_to_records(text)}
    if ext == ".docx":
        return extract_docx(data)
    if ext == ".pptx":
        return extract_pptx(data)
    if ext == ".pdf":
        return extract_pdf(data)
    if ext == ".xlsx":
        return extract_xlsx(data)
    if ext in {".png", ".jpg", ".jpeg"}:
        return extract_image(data)
    if ext == ".zip":
        return extract_zip(data, source_name)
    raise ValueError(f"Unsupported extension: {ext}")


def flatten_text(value: Any) -> str:
    chunks: list[str] = []
    if isinstance(value, str):
        chunks.append(value)
    elif isinstance(value, list):
        for item in value:
            chunks.append(flatten_text(item))
    elif isinstance(value, dict):
        for key, item in value.items():
            if key not in {"sha256", "width", "height", "size", "shape_count"}:
                chunks.append(flatten_text(item))
    return "\n".join(chunk for chunk in chunks if chunk).strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source_root", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--attachment", type=Path, action="append", default=[])
    args = parser.parse_args()

    records = []
    candidates = [path for path in args.source_root.rglob("*") if path.is_file() and "LeadWell" not in path.parts]
    candidates.extend(args.attachment)
    for path in sorted(set(candidates), key=lambda item: str(item).lower()):
        ext = path.suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            continue
        data = path.read_bytes()
        try:
            content = extract_bytes(data, ext, str(path))
            records.append({
                "path": str(path),
                "relative_path": str(path.relative_to(args.source_root)) if path.is_relative_to(args.source_root) else path.name,
                "extension": ext,
                "size": len(data),
                "sha256": digest(data),
                "content": content,
                "search_text": flatten_text(content),
            })
        except Exception as error:
            records.append({
                "path": str(path),
                "relative_path": str(path.relative_to(args.source_root)) if path.is_relative_to(args.source_root) else path.name,
                "extension": ext,
                "size": len(data),
                "sha256": digest(data),
                "error": str(error),
            })

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "source-corpus.json").write_text(json.dumps(records, indent=2, ensure_ascii=False, default=str), encoding="utf-8")

    unique_hashes = len({record["sha256"] for record in records})
    by_extension: dict[str, int] = {}
    for record in records:
        by_extension[record["extension"]] = by_extension.get(record["extension"], 0) + 1
    summary = {
        "record_count": len(records),
        "unique_file_hashes": unique_hashes,
        "by_extension": dict(sorted(by_extension.items())),
        "errors": [{"path": record["path"], "error": record["error"]} for record in records if "error" in record],
        "files": [{key: record[key] for key in ("relative_path", "extension", "size", "sha256") if key in record} for record in records],
    }
    (args.output_dir / "source-inventory.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = ["# Lead Well source inventory", "", f"Files extracted: {summary['record_count']}", f"Unique file hashes: {summary['unique_file_hashes']}", "", "## File types", ""]
    for ext, count in summary["by_extension"].items():
        lines.append(f"- {ext}: {count}")
    lines.extend(["", "## Extraction errors", ""])
    if summary["errors"]:
        for item in summary["errors"]:
            lines.append(f"- {item['path']}: {item['error']}")
    else:
        lines.append("- None")
    (args.output_dir / "source-summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
