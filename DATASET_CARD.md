---
language:
- fa
license: cc-by-4.0
pretty_name: Persian RAG Synonyms & Antonyms Lexicon (v3)
size_categories:
- 10K<n<100K
task_categories:
- text-retrieval
tags:
- persian
- farsi
- rag
- synonyms
- antonyms
- query-expansion
- elasticsearch
- bm25
- nlp
---

# Persian RAG Synonyms & Antonyms Lexicon (v3)

A precision-cleaned Persian (Farsi) synonym and antonym dataset (17,385 entries, 51,874 synonyms, 6,794 antonyms) designed specifically for **RAG query expansion**, **BM25**, and **Elasticsearch/OpenSearch** hybrid retrieval.

- **Single Source of Truth**: `data/synonyms_antonyms_rag_v3.json`
- **Homograph Hygiene**: Ambiguous unvocalized Persian homographs removed from headwords and pruned from target synonyms (95.1% reduction in target-side leaks).
- **Hard Cap**: <= 5 contemporary synonyms per sense.
- **Orthography**: Standard Persian ZWNJ normalization applied across 633 conflicting occurrences.

## Source Attribution & Licensing

- **Original Work**: *فرهنگ جامع واژگان مترادف و متضاد زبان فارسی* (Comprehensive Dictionary of Persian Synonyms and Antonyms), by **Farajollah Khodaparasti** (1376 SH / 1997, Shiraz: Daneshnameh-ye Fars).
- **Upstream Digital Release**: Secretariat of the Supreme Council of Information and Communication Technology (SCICT) release on [Peykaregan (`D3911124a`)](https://www.peykaregan.ir/dataset/%D9%81%D8%B1%D9%87%D9%86%DA%AF-%D8%AC%D8%A7%D9%85%D8%B9-%D9%88%D8%A7%DA%98%DA%AF%D8%A7%D9%86-%D9%85%D8%AA%D8%B1%D8%A7%D8%AF%D9%81-%D9%88-%D9%85%D8%AA%D8%B6%D8%A7%D8%AF-%D9%81%D8%A7%D8%B1%D8%B3%DB%8C), listed under **Creative Commons Attribution**.
- **License**: Data file (`data/synonyms_antonyms_rag_v3.json`) under **CC BY 4.0**; helper code and QA tests under **MIT**.
