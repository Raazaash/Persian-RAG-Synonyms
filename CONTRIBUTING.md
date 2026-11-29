# Contributing

1. **Reporting False Drops or Noisy Synonyms**: Open an issue with the Persian word, the proposed change, and a short RAG search example.
2. **Attribution / Rights Inquiries**: If the original author or publisher has any request regarding attribution or licensing terms, please open an issue for immediate attention.
3. **Pull Requests**: Before submitting any edit to `data/synonyms_antonyms_rag_v3.json`, run:
   ```bash
   python3 tests/validate_rag_lexicon.py data/synonyms_antonyms_rag_v3.json --max-syn-per-sense 5 --check-homographs
   python3 examples/rag_query_expander.py
   ```
