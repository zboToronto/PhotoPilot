# Known limitations

The frozen C1 criteria require supported live evidence for LLM-dependent improvements. A controlled model fixture can show that a bad response is blocked. It cannot establish that Gemini reliably extracts or follows all details.

- Clarification merge preserves omissions and detects a complete no-op. A reply that captures only some supplied details can still require user review. Explicit edits can replace named constraints and scalar values. The shared manual form handles deleting or replacing whole free-text lists. A legitimate redundant answer can invoke the no-change guard.
- Calculation request recognition uses recognizable terms and locally retained text. It supports explicit English and some Chinese terminology. Ambiguous prose, contradictory instructions, multiple numeric alternatives and revision requests require separate verification. An F08 result is typed evidence. Arbitrary model prose about the result is not independently verified.
- The quoted-action regression covers supported standalone commands followed by a payload. Quote attribution in ordinary prose remains model-assisted. Ownership is determined by inventory-backed candidates and deterministic approval rules.
- The history filter uses overlapping subject tokens. It has no synonym, cross-language or unsegmented Chinese semantic matching.
- Explicit unverified light categories now block approval. Free-form daylight language can still require review if the model labels the same window mixed. The prompt makes the missing-evidence requirement explicit.
- BT-025 still needs a controlled event retrieval seam or a documented product-side execution independent of external outages. KUMA covers a subset of the product.
- Gemini 429, 503 and timeouts, KUMA service busy, and gaps in trace capture can require an ERROR outcome. The logs have no complete billing or token ledger.
