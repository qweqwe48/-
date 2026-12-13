#!/usr/bin/env python3
"""
Собирает единые файлы <model_version>_full.json из папки с ответами.

Использование:
    python build_full.py \
        --metadata data/dataset.jsonl \
        --responses-dir results/raw \
        --code-root data \
        --output-dir results/full
"""

import argparse
import json
import os
import glob

EXT = {"python": ".py", "cpp": ".cpp"}

def load_metadata(path):
    rows = []
    if path.endswith(".jsonl"):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    else:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        rows = data if isinstance(data, list) else [data]
    return {r["id"]: r for r in rows}

def load_responses(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read().strip()
    if path.endswith(".jsonl"):
        return {json.loads(l)["id"]: json.loads(l)
                for l in text.splitlines() if l.strip()}
    data = json.loads(text)
    if isinstance(data, dict):
        data = [data]
    return {r.get("id"): r for r in data}

def read_code(code_root, example):
    if example.get("code"):
        return example["code"]

    lang = example.get("language", "")
    ext = EXT.get(lang, "")
    sub = "correct" if not example.get("has_defects") else "defective"

    candidates = [
        os.path.join(code_root, lang, sub, example["id"] + ext),
        os.path.join(code_root, lang, example["id"] + ext),
    ]
    for path in candidates:
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
    return ""

def build_single_file(metadata, responses_path, code_root, output_path):
    responses = load_responses(responses_path)
    merged = []
    
    for ex_id, meta in metadata.items():
        resp = responses.get(ex_id)
        if resp is None:
            print(f"  [ПРЕДУПРЕЖДЕНИЕ] Нет ответа для {ex_id} в {os.path.basename(responses_path)}")
            continue

        merged.append({
            "id": ex_id,
            "language": meta.get("language", "unknown"),
            "context": meta.get("context", ""),
            "code": read_code(code_root, meta),
            "has_defects": bool(meta.get("has_defects", False)),
            "expected_defects": meta.get("expected_defects", []),
            "model_response": {
                "has_defects": bool(resp.get("has_defects", False)),
                "missing_context": resp.get("missing_context", []),
                "defects": resp.get("defects", []),
                "summary": resp.get("summary", ""),
            },
        })

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    print(f"  -> Сформирован {output_path} ({len(merged)} примеров)")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metadata", default="data/dataset.jsonl")
    ap.add_argument("--responses-dir", default="results/raw")
    ap.add_argument("--code-root", default="data")
    ap.add_argument("--output-dir", default="results/full")
    args = ap.parse_args()

    metadata = load_metadata(args.metadata)
    os.makedirs(args.output_dir, exist_ok=True)

    # Ищем все json файлы в папке с ответами
    search_pattern = os.path.join(args.responses_dir, "*.json")
    response_files = sorted(glob.glob(search_pattern))

    if not response_files:
        print(f"В папке {args.responses_dir} не найдено JSON-файлов.")
        return

    print(f"Найдено {len(response_files)} файлов с ответами. Начинаю сборку...")
    for resp_path in response_files:
        basename = os.path.basename(resp_path)
        name_without_ext = os.path.splitext(basename)[0]
        out_path = os.path.join(args.output_dir, f"{name_without_ext}_full.json")
        
        print(f"Обработка: {basename}")
        build_single_file(metadata, resp_path, args.code_root, out_path)

if __name__ == "__main__":
    main()
