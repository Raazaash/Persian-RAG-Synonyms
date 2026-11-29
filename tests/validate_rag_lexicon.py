#!/usr/bin/env python3
"""
Automated QA & Regression Test Suite for Persian RAG Synonyms/Antonyms Lexicon (Pass 2).
Strictly read-only validation — performs NO linguistic filtering.
"""
import argparse
import json
import os
import re
import sys

KNOWN_GOOD_CANARIES = {
    "آباء": {"اجداد", "پدران", "نیاکان"},
    "آبادانی": {"عمران", "رونق"},
    "آبادی": {"روستا", "دهکده"},
    "فراق": {"جدایی", "دوری", "هجران"},
    "مقایسه": {"تطبیق", "سنجش", "قیاس"},
    "لکنت": {"زبان‌گرفتگی"},
}

HOMOGRAPH_CANARIES = [
    "ملک",   # مَلَک / مِلک / مَلِک
    "شیر",   # نوشیدنی / حیوان / شیر آب
    "سیر",   # گیاه / گشت‌وگذار / واحد وزن / گرسنه نبودن
    "خرد",   # عقل (خِرَد) / ریز (خُرد)
    "پست",   # حقیر / جایگاه شغلی / اداره پست
]


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_tests(path, max_syn_per_sense=None, max_syn_per_entry=None, check_homographs=False, baseline_path=None):
    failures = []
    warnings = []

    if not os.path.exists(path):
        print(f"FAIL: File not found: {path}")
        return 1

    try:
        data = load_json(path)
    except Exception as e:
        print(f"FAIL: Invalid JSON: {e}")
        return 1

    if not isinstance(data, list) or len(data) == 0:
        print("FAIL: Root must be a non-empty JSON list.")
        return 1

    seen_words = {}
    dup_headwords = []
    schema_errors = []
    sense_key_errors = []
    arabic_char_errors = []
    whitespace_errors = []
    self_ref_errors = []
    intra_dup_errors = []
    syn_ant_overlap_errors = []
    sense_cap_violations = []
    entry_cap_violations = []
    empty_entries = []
    antonym_only_entries = []

    by_word = {}
    total_syns = 0
    total_ants = 0

    for idx, item in enumerate(data):
        if not isinstance(item, dict) or set(item.keys()) != {"word", "synonyms", "antonyms"}:
            schema_errors.append(f"idx {idx}: invalid keys")
            continue

        w = item["word"]
        syns = item["synonyms"]
        ants = item["antonyms"]

        if not isinstance(w, str) or not w.strip():
            schema_errors.append(f"idx {idx}: empty/non-str word")
            continue

        if w in seen_words:
            dup_headwords.append(w)
        seen_words[w] = idx
        by_word[w] = item

        if not isinstance(syns, dict) or not isinstance(ants, dict):
            schema_errors.append(f"idx {idx} ({w}): synonyms/antonyms must be dict")
            continue

        # Validate sense numbering is sequential "1", "2", ...
        for field_name, d in (("synonyms", syns), ("antonyms", ants)):
            if d:
                expected_keys = [str(k) for k in range(1, len(d) + 1)]
                if list(d.keys()) != expected_keys:
                    sense_key_errors.append(f"{w} ({field_name}): keys={list(d.keys())}")
                for k, vals in d.items():
                    if not isinstance(vals, list) or len(vals) == 0:
                        schema_errors.append(f"{w} ({field_name}[{k}]): empty or non-list")
                    else:
                        for t in vals:
                            if not isinstance(t, str) or not t.strip():
                                schema_errors.append(f"{w} ({field_name}[{k}]): empty term")

        all_syns = [t for v in syns.values() if isinstance(v, list) for t in v if isinstance(t, str)]
        all_ants = [t for v in ants.values() if isinstance(v, list) for t in v if isinstance(t, str)]
        total_syns += len(all_syns)
        total_ants += len(all_ants)

        if len(all_syns) == 0 and len(all_ants) == 0:
            empty_entries.append(w)
        elif len(all_syns) == 0:
            antonym_only_entries.append(w)

        if w in all_syns or w in all_ants:
            self_ref_errors.append(w)

        if len(all_syns) != len(set(all_syns)) or len(all_ants) != len(set(all_ants)):
            intra_dup_errors.append(w)

        if set(all_syns) & set(all_ants):
            syn_ant_overlap_errors.append(w)

        for t in [w] + all_syns + all_ants:
            if any(c in t for c in ("ي", "ك")):
                arabic_char_errors.append(f"{w} -> {t}")
                break
            if t != t.strip() or "  " in t:
                whitespace_errors.append(f"{w} -> {repr(t)}")
                break

        if max_syn_per_sense is not None:
            for k, vals in syns.items():
                if isinstance(vals, list) and len(vals) > max_syn_per_sense:
                    sense_cap_violations.append((w, k, len(vals)))

        if max_syn_per_entry is not None and len(all_syns) > max_syn_per_entry:
            entry_cap_violations.append((w, len(all_syns)))

    # Canary checks: known good modern words
    missing_canaries = []
    for cw, expected_any in KNOWN_GOOD_CANARIES.items():
        if cw not in by_word:
            missing_canaries.append(f"{cw}: entry missing")
        else:
            syns_set = {t for v in by_word[cw]["synonyms"].values() for t in v}
            if not (syns_set & expected_any):
                missing_canaries.append(f"{cw}: none of {expected_any} found in {syns_set}")

    # Homograph canary checks
    remaining_homographs = [hw for hw in HOMOGRAPH_CANARIES if hw in by_word]

    def record(name, items, is_fail=True):
        if items:
            msg = f"{name}: {len(items)} (sample: {items[:5]})"
            if is_fail:
                failures.append(msg)
            else:
                warnings.append(msg)

    record("Schema errors", schema_errors)
    record("Empty entries (0 syn & 0 ant)", empty_entries)
    record("Duplicate headwords", dup_headwords)
    record("Non-sequential sense keys", sense_key_errors)
    record("Arabic ي/ك chars", arabic_char_errors)
    record("Whitespace anomalies", whitespace_errors)
    record("Self-referencing entries", self_ref_errors)
    record("Intra-entry duplicate terms", intra_dup_errors)
    record("Synonym/antonym overlap", syn_ant_overlap_errors)
    record("Known-good canary regressions", missing_canaries)

    if max_syn_per_sense is not None:
        record(f"Sense cap > {max_syn_per_sense} synonyms", sense_cap_violations)
    if max_syn_per_entry is not None:
        record(f"Entry cap > {max_syn_per_entry} synonyms", entry_cap_violations)
    if check_homographs:
        record("Homograph canary still present", remaining_homographs)
    else:
        record("Homograph canaries present (pre-homograph stage)", remaining_homographs, is_fail=False)

    record("Antonym-only entries (0 synonyms)", antonym_only_entries, is_fail=False)

    print(f"=== RAG LEXICON QA REPORT: {os.path.basename(path)} ===")
    print(f"Entries: {len(data):,} | Synonyms: {total_syns:,} | Antonyms: {total_ants:,}")
    if baseline_path and os.path.exists(baseline_path):
        bdata = load_json(baseline_path)
        b_syns = sum(len(v) for x in bdata for v in x.get("synonyms", {}).values())
        b_ants = sum(len(v) for x in bdata for v in x.get("antonyms", {}).values())
        print(f"Delta vs {os.path.basename(baseline_path)}: entries {len(data)-len(bdata):+,} | syns {total_syns-b_syns:+,} | ants {total_ants-b_ants:+,}")

    print(f"FAILURES: {len(failures)} | WARNINGS: {len(warnings)}")
    for f_msg in failures:
        print(f"  [FAIL] {f_msg}")
    for w_msg in warnings:
        print(f"  [WARN] {w_msg}")

    return 1 if failures else 0


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", help="Path to lexicon JSON file")
    p.add_argument("--max-syn-per-sense", type=int, default=None)
    p.add_argument("--max-syn-per-entry", type=int, default=None)
    p.add_argument("--check-homographs", action="store_true")
    p.add_argument("--baseline", default=None)
    args = p.parse_args()
    sys.exit(
        run_tests(
            args.file,
            max_syn_per_sense=args.max_syn_per_sense,
            max_syn_per_entry=args.max_syn_per_entry,
            check_homographs=args.check_homographs,
            baseline_path=args.baseline,
        )
    )
