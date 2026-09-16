# Publication metadata audit — 2026-09-16

## Scope and results

- The shared local publication list contains **17 records**: 5 selected publications,
  8 other publications, and 4 preprints. Every record now has a full sourced abstract
  and a Paper link. The previous list contained 16 manually written summaries and
  one empty abstract (REG).
- Replaced the summaries with the abstracts from ACL Anthology, arXiv, NeurIPS
  proceedings, and publisher-deposited Crossref metadata. Each entry records
  `abstract_source`, `abstract_verified`, and `abstract_status`.
- QueryAligner's AAAI page could not be fetched reliably. Used the publisher's
  Crossref deposit for DOI `10.1609/aaai.v40i38.40520` instead; the original Paper
  link remains unchanged.
- REG: added its ACL 2026 paper link and abstract, and restored Dongming Zhao,
  Zifei Yu, and Yuexian Hou to the author list. The Anthology HTML spells one author
  “Yuzifei”; the actual paper PDF identifies this author as **Zifei Yu**, so the
  display follows the PDF. The PDF source and discrepancy are recorded in the entry.
- Corrected *Exploiting Prompt-Induced Confidence for Black-Box Attacks on LLMs*
  from EMNLP main conference to **EMNLP 2025 (Findings)**, matching its Anthology
  record (`2025.findings-emnlp.692`). Other venue/acceptance labels are retained
  from the owner's list, not inferred from an arXiv abstract.

## Discovery and author disambiguation

Checked the ACL author pages linked from the actual RoleBreak and ORPP papers:

- `https://aclanthology.org/people/yihong-tang/unverified/`
- `https://aclanthology.org/people/yihong-tang-1163/`

Also searched OpenAlex by author name and by the missing paper's exact title;
then checked candidate metadata against the original paper pages. The general
author-name search contains homonyms and papers merely citing the author.
ItiNera and Sparkle belong to a different Yihong Tang with a different coauthor
network and were **not** added. No additional publication was confidently
attributed to this homepage owner in this search. This is a reconciliation of
the available records, not a guarantee of exhaustive coverage of all indexes.

## Word-cloud policy

Both languages use the same original-language corpus, read directly from
`site.data.publications`. Every title and abstract is counted once. Curated
keywords were removed and no longer influence frequencies. The implementation
lowercases words, merges explicitly listed common plurals, removes stopwords,
URLs and markup, and packs up to 60 terms into a measured, collision-free SVG.
Size is a monotonic square-root transform of frequency. Color is decorative,
not an inferred topic classification. The expandable table reports exact counts
for every retained term. Missing abstracts are disclosed in the coverage line
instead of silently fabricating content or dropping the paper's title.

## Validation

- Offline publication/contribution schema checks and word-frequency/layout tests.
- Rendered the three changed Liquid components in English and Chinese using
  a temporary Liquid-compatible preview; verified all 17 abstracts are embedded.
- Browser checks of English and Chinese/narrow-width previews: cloud renders,
  coverage reads 17/17, contribution entries agree, and publication headings
  are localized. Word placement has no visible overlap or clipping.
- Full Jekyll build was not run: Ruby/Bundler is not installed in this environment.
  The temporary component preview is not a substitute for a full theme build.
