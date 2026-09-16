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

## Corrected rendering policy — 2026-09-16

The initial client-side cloud was replaced after a real-theme layout regression:
its figure inherited the theme's flex layout, allowing the empty SVG stage to
collapse. The isolated component preview had failed to catch this conflict.

The final version keeps the original `research_map.yml` copy, header, central
summary card, legend, and stage layout, replacing only the visualization with
pre-generated transparent PNGs. These load through `picture` / `img`, without
JavaScript or network metadata fetching. Desktop and mobile images reserve the
center for the original summary. No added keyword heading, methodology panel,
frequency table, or coverage count is displayed. Unrequested page/publication
heading changes were reverted; contribution text now preserves the original
wording separately for each language rather than unifying the reviewer lists.

Both images count every local publication title and abstract once, excluding
curated keywords. Counts are lowercased, common plurals merged, stopwords removed.
The script packs the top 60 terms without overlap or collision with the center.
Topic colors follow the original legend; font size reflects frequency. A corpus
hash detects stale generated images. `refresh_publications.py --write` also
regenerates the images; manual data edits use `build_wordcloud.py`.

Validation includes tokenizer tests, PNG dimensions/transparency and corpus-hash
checks, preservation of research copy, and browser previews using the actual
complete homepage theme at desktop and phone widths in both languages.


## Simplified word cloud — user-requested refinement, 2026-09-16

The subsequent design revision removes the central summary card, source note,
and legend, while retaining the existing upper-left title. The images now use a
normal compact layout with no central exclusion region. Expanded common and
academic stopwords, a minimum frequency of 8, and a maximum of 28 displayed terms
currently retain 24 terms. Font sizes span approximately 5.5:1 using a normalized
power mapping. Colors are seeded random choices from a fixed muted palette,
independent of topic categories.

Desktop 1200×650 indexed PNG is 34,030 bytes (previously 139,221); mobile 720×680
is 19,861 bytes (previously 99,098). Indexed PNG was smaller than lossless WebP
in the same-image comparison, so only the smaller PNG variants are shipped.
The image-content hash now invalidates cached images even when the publication
corpus is unchanged. No publication or contribution content is changed.
