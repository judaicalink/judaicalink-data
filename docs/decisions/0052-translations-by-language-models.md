# 0052 Translations by language models: a run with guidelines, stored as an input

Status: accepted · Date: 2026-11-28 · Extends [0021](0021-store-and-inputs-area.md), [0049](0049-texts-and-images-with-attribution.md)

## Context

The English of `rujen-translation` was Google Translate of 2020. A blind review found a meaning error in 18 of 20
sampled articles (average 1.6 of 5): abbreviations read as words, the headword's initial read as a country, headwords
translated as words; the 148 longest articles had no English at all. A pilot with Claude Haiku and Sonnet scored 4.6
and 4.7 on the same articles (`PLAN-2026-11-27-rujen-translation.md` in the workspace).

## Decision

- **A translation by a language model is made in a run outside the generator,** with written guidelines (patterns,
  abbreviations, transliteration, fixed forms), automatic checks, a correction of the flagged texts by a stronger
  model, a deterministic normalisation and a blind review of a random sample. The result is **an input**
  (`inputs:<source>/translation-<lang>-<date>`, 0021) with the raw model output, the normalised text, the log of the
  normalisation, the reviews and the method (guidelines, prompts, scripts) as used. The generator only reads the
  input; it does not call a model, so it is deterministic and works offline.
- The guidelines and scripts are kept in the generator folder (`generators/<slug>/guidelines.md`,
  `translation/`); they are part of the provenance of the version.
- **It stays a machine translation** (`method = ["machine-translation"]`); the catalogue entry and the version
  name the models and the review score.
- **Labels are derived from the translated text** (the headword at its start, in normal case), so label, article and
  cross-references agree; a record without a text gets the transliteration of its original label.
- **A new version of the existing dataset,** per language as the translations are made: the English of
  `rujen-translation` 2026-11-28 is Claude's (Haiku 5.5, flagged articles corrected by Sonnet 5.5, reviewed by Opus
  5.5: 4.2 of 5); the German stays Google's of 2020 until it is translated the same way.

## Consequences

- `rujen-translation` 2026-11-28: English texts for all 15,729 articles of rujen (before: 15,583), labels derived
  (no longer in capitals); input `inputs:rujen/translation-en-2026-11-28`.
- The edition jlma-rujen shows the new English and, for now, no German.
