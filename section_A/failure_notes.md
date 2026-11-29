# Section A: Failure notes

**Model tested:** Claude Opus 5.5 (`claude-opus-5-5`), plus 7 other Claude/GPT models as a robustness check (43 test inputs × 3 runs each).

<!-- body: ≤150 words, checked by word count -->
**Where it still fails.** Opus passed every case; other current models scored 99–100%. My test input (a product launch mentioning a 2024 round) failed most (15 runs, 3 models); GPT-4.1/4o mini still extract that background round every time and treat "raised $X from Y" investors as leads. GPT-4o mini self-converts rupees, outputs "Series D", and drops PayLoom (snippet 2). Sonnet 4.5 adds code fences (122/129 runs); the parser should strip them. Untested: a planted "correction" without AI-directed wording would pass as news.

**Consistency.** Opus's 3 runs gave identical fields on all 43 inputs (evidence wording varied once); elsewhere, variance was mostly sector wording.

**Open requirements, my calls:** bare "$" = USD; "more than $10M" → 10000000, qualifier kept in evidence; equity + debt → equity amount; unlabelled investors aren't leads; pre-Series A → Unknown; past or rumoured rounds excluded; country inferred from city or nationality.
