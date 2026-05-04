import os
import json
import re
from pathlib import Path
from typing import List, Dict

DOC_ROOT = Path(r"C:\trabajo\extraerAyuda\docs")
OUTPUT_PATH = Path(r"C:\proyectos\extraerAyuda\docs\chunks.jsonl")
CHUNK_SIZE = 900  # approx chars
CHUNK_OVERLAP = 150

heading_re = re.compile(r"^#{1,6}\s+.*", re.MULTILINE)


def split_sections(text: str) -> List[Dict[str, str]]:
    matches = list(heading_re.finditer(text))
    if not matches:
        return [{"title": "", "content": text.strip()}]

    sections = []
    for idx, match in enumerate(matches):
        title = match.group().lstrip('#').strip()
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        content = text[start:end].strip()
        sections.append({"title": title, "content": content})
    return sections


def chunk_content(content: str) -> List[str]:
    clean = re.sub(r"\s+", " ", content).strip()
    if not clean:
        return []

    chunks = []
    start = 0
    while start < len(clean):
        end = min(len(clean), start + CHUNK_SIZE)
        chunk_text = clean[start:end].strip()
        if chunk_text:
            chunks.append(chunk_text)
        if end == len(clean):
            break
        start = end - CHUNK_OVERLAP
        if start < 0:
            start = 0
    return chunks


def iterate_docs():
    for path in DOC_ROOT.glob("**/*.md"):
        rel = path.relative_to(DOC_ROOT)
        parts = rel.parts
        if len(parts) < 3:
            continue
        version = parts[0]
        module = "/".join(parts[1:-1])
        process = Path(parts[-1]).stem
        with path.open("r", encoding="utf-8") as fh:
            text = fh.read()
        yield {
            "version": version,
            "module": module,
            "process": process,
            "path": str(rel).replace("\\", "/"),
            "text": text,
        }


def main():
    with OUTPUT_PATH.open("w", encoding="utf-8") as out:
        for doc in iterate_docs():
            sections = split_sections(doc["text"])
            for section in sections:
                chunks = chunk_content(section["content"])
                for idx, chunk in enumerate(chunks):
                    record = {
                        "version": doc["version"],
                        "module": doc["module"],
                        "process": doc["process"],
                        "section": section["title"],
                        "chunk_index": idx,
                        "text": chunk,
                        "source": doc["path"],
                    }
                    out.write(json.dumps(record, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
