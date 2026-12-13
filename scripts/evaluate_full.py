#!/usr/bin/env python3
"""
Считает метрики для всех файлов <model_version>_full.json в папке.

Использование:
    python evaluate_full.py \
        --input-dir results/full \
        --output-dir results/metrics
"""

import argparse
import json
import os
import glob
import re
from collections import defaultdict

REQUIRED_FIELDS = ("class", "location", "description", "justification", "recommendation", "severity", "confidence")
DEFECT_CLASSES = ("syntax", "logic", "exception_handling", "security", "performance", "style")
LINE_RE = re.compile(r"\d+")

def parse_location(location):
    if not location: return set()
    nums = [int(n) for n in LINE_RE.findall(str(location))]
    if not nums: return set()
    if len(nums) == 1: return {nums[0]}
    lo, hi = sorted(nums[:2])
    return set(range(lo, hi + 1))

def locations_match(a, b, tol):
    if not a or not b: return False
    return any(abs(x - y) <= tol for x in a for y in b)

def match_defects(expected, detected, tol):
    used_exp, used_det = set(), set()
    for i, exp in enumerate(expected):
        if i in used_exp: continue
        for j, det in enumerate(detected):
            if j in used_det: continue
            if exp["class"] != det["class"]: continue
            if locations_match(parse_location(exp.get("location")),
                               parse_location(det.get("location")), tol):
                used_exp.add(i)
                used_det.add(j)
                break
    tp = len(used_exp)
    fn = len(expected) - tp
    fp = len(detected) - len(used_det)
    return tp, fp, fn, used_det

def safe_div(a, b):
    return a / b if b else 0.0

def evaluate(rows, tol):
    per_class = defaultdict(lambda: [0, 0, 0])
    per_lang = defaultdict(lambda: [0, 0, 0])
    total_tp = total_fp = total_fn = 0
    control_total = 0
    control_with_fp = 0
    parsed_count = 0
    all_fields_count = 0

    for row in rows:
        expected = row.get("expected_defects", [])
        detected = row.get("model_response", {}).get("defects", [])

        tp, fp, fn, used_det = match_defects(expected, detected, tol)
        total_tp += tp
        total_fp += fp
        total_fn += fn

        lang = row.get("language", "unknown")
        per_lang[lang][0] += tp
        per_lang[lang][1] += fp
        per_lang[lang][2] += fn

        matched_exp = set()
        for i, exp in enumerate(expected):
            found = False
            for j, det in enumerate(detected):
                if j in used_det and exp["class"] == det["class"]:
                    if locations_match(parse_location(exp.get("location")),
                                       parse_location(det.get("location")), tol):
                        matched_exp.add(i)
                        per_class[exp["class"]][0] += 1
                        found = True
                        break
            if not found:
                per_class[exp["class"]][2] += 1
        for j, det in enumerate(detected):
            if j not in used_det:
                per_class[det["class"]][1] += 1

        if not row.get("has_defects", False):
            control_total += 1
            if detected:
                control_with_fp += 1

        if row.get("model_response") is not None:
            parsed_count += 1
            if all(all(k in d and d[k] not in (None, "") for k in REQUIRED_FIELDS) for d in detected):
                all_fields_count += 1

    recall = safe_div(total_tp, total_tp + total_fn)
    precision = safe_div(total_tp, total_tp + total_fp)
    f1 = safe_div(2 * precision * recall, precision + recall)

    per_class_out = {}
    for cls in DEFECT_CLASSES:
        tp, fp, fn = per_class[cls]
        r = safe_div(tp, tp + fn)
        p = safe_div(tp, tp + fp)
        per_class_out[cls] = {
            "tp": tp, "fp": fp, "fn": fn,
            "recall": round(r, 4), "precision": round(p, 4),
            "f1": round(safe_div(2 * p * r, p + r), 4),
        }

    per_lang_out = {}
    for lang, (tp, fp, fn) in per_lang.items():
        r = safe_div(tp, tp + fn)
        p = safe_div(tp, tp + fp)
        per_lang_out[lang] = {
            "tp": tp, "fp": fp, "fn": fn,
            "recall": round(r, 4), "precision": round(p, 4),
            "f1": round(safe_div(2 * p * r, p + r), 4),
        }

    n = len(rows)
    return {
        "summary": {
            "examples_total": n, "defects_expected": total_tp + total_fn, "defects_detected": total_tp + total_fp,
            "tp": total_tp, "fp": total_fp, "fn": total_fn,
            "recall": round(recall, 4), "precision": round(precision, 4), "f1": round(f1, 4),
            "false_positive_rate_examples": round(safe_div(control_with_fp, control_total), 4),
            "control_group_size": control_total, "control_with_false_positives": control_with_fp,
            "automation_parsed_ratio": round(safe_div(parsed_count, n), 4),
            "automation_all_fields_ratio": round(safe_div(all_fields_count, n), 4),
        },
        "per_class": per_class_out,
        "per_language": per_lang_out,
    }

def print_summary_table(results_dict):
    print("\n" + "=" * 80)
    print(f"{'Файл':<25} | {'Recall':<8} | {'Precision':<9} | {'F1-мера':<8} | {'FPR':<8} | {'Ложн.сраб':<10}")
    print("-" * 80)
    for name, m in results_dict.items():
        s = m["summary"]
        fp_info = f"{s['control_with_false_positives']}/{s['control_group_size']}"
        print(f"{name:<25} | {s['recall']:<8.4f} | {s['precision']:<9.4f} | {s['f1']:<8.4f} | {s['false_positive_rate_examples']:<8.2f} | {fp_info}")
    print("=" * 80 + "\n")

def main():
    ap = argparse.ArgumentParser()
    
    # Определяем корневую папку проекта (на уровень выше, если скрипт в папке scripts)
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Задаем пути по умолчанию относительно BASE_DIR
    default_input = os.path.join(BASE_DIR, "results", "full")
    default_output = os.path.join(BASE_DIR, "results", "metrics")
    
    ap.add_argument("--input-dir", default=default_input, help="Папка с *_full.json")
    ap.add_argument("--output-dir", default=default_output, help="Куда сохранять отчеты")
    ap.add_argument("--line-tolerance", type=int, default=2)
    args = ap.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    
    # --- ОТЛАДОЧНЫЙ ВЫВОД ---
    abs_input_dir = os.path.abspath(args.input_dir)
    print(f"Ищу файлы в папке: {abs_input_dir}")
    
    search_pattern = os.path.join(args.input_dir, "*_full.json")
    files = sorted(glob.glob(search_pattern))

    if not files:
        print(f"\n[ОШИБКА] В папке не найдено файлов *_full.json!")
        print("Проверьте, что файлы существуют и имеют правильное расширение (например, deepseek_v2_full.json).")
        # Покажем, что вообще лежит в папке для диагностики
        if os.path.exists(args.input_dir):
            all_files = os.listdir(args.input_dir)
            print(f"Файлы, которые есть в папке: {all_files}")
        else:
            print("Указанная папка вообще не существует.")
        return

    print(f"Найдено {len(files)} файлов для анализа.\n")
    
    results = {}
    for filepath in files:
        basename = os.path.basename(filepath)
        name_without_ext = basename.replace("_full.json", "")
        
        with open(filepath, "r", encoding="utf-8") as f:
            rows = json.load(f)

        metrics = evaluate(rows, args.line_tolerance)
        results[name_without_ext] = metrics

        # Сохраняем индивидуальный отчет
        out_path = os.path.join(args.output_dir, f"{name_without_ext}_metrics.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, ensure_ascii=False, indent=2)

    # Выводим общую сводную таблицу в консоль
    print_summary_table(results)
    print(f"\nДетальные отчеты сохранены в папке: {os.path.abspath(args.output_dir)}")

if __name__ == "__main__":
    main()