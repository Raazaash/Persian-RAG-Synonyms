#!/usr/bin/env python3
"""
Lightweight, zero-dependency Persian RAG Query Expander & Format Converter.
Reads directly from the single canonical file: data/synonyms_antonyms_rag_v3.json
"""
import json
from pathlib import Path
from typing import Dict, List


class PersianQueryExpander:
    def __init__(self, lexicon_json_path: str | Path):
        with open(lexicon_json_path, "r", encoding="utf-8") as f:
            raw_entries = json.load(f)
        self.lexicon: Dict[str, List[str]] = {}
        for item in raw_entries:
            w = item["word"]
            seen = set()
            syns: List[str] = []
            for vals in item.get("synonyms", {}).values():
                for t in vals:
                    if t != w and t not in seen:
                        seen.add(t)
                        syns.append(t)
            if syns:
                self.lexicon[w] = syns

    def expand_term(self, term: str, max_expansions: int = 5) -> List[str]:
        """Return up to `max_expansions` contemporary Persian synonyms for a term."""
        return self.lexicon.get(term.strip(), [])[:max_expansions]

    def expand_query(self, query: str, max_per_term: int = 3) -> Dict[str, List[str]]:
        """Expand whitespace-tokenized Persian query terms without mutating original terms."""
        expansions: Dict[str, List[str]] = {}
        for token in query.strip().split():
            syns = self.expand_term(token, max_expansions=max_per_term)
            if syns:
                expansions[token] = syns
        return expansions

    def export_elasticsearch_txt(self, output_path: str | Path) -> int:
        """Export asymmetric Solr/Elasticsearch/OpenSearch synonym lines (`word => word, syn1, ...`)."""
        def esc(s: str) -> str:
            return s.replace("\\", "\\\\").replace(",", "\\,").replace("=>", "\\=>")

        lines = [f"{esc(w)} => " + ", ".join([esc(w)] + [esc(s) for s in syns]) for w, syns in self.lexicon.items()]
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        return len(lines)


if __name__ == "__main__":
    data_path = Path(__file__).resolve().parent.parent / "data" / "synonyms_antonyms_rag_v3.json"
    expander = PersianQueryExpander(data_path)

    assert expander.expand_term("ملک") == [], "Homograph 'ملک' must stay unexpanded!"
    assert expander.expand_term("مسکن") == [], "Homograph 'مسکن' must stay unexpanded!"
    assert "مسکن" not in expander.expand_term("آپارتمان"), "'آپارتمان' must not leak homograph 'مسکن'!"
    assert "تطبیق" in expander.expand_term("مقایسه")

    sample_query = "مقایسه آپارتمان و قرارداد"
    print("Query:", sample_query)
    print("Expansions:", json.dumps(expander.expand_query(sample_query), ensure_ascii=False))
    print("All smoke tests passed.")
