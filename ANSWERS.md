# Benchmark answers (2026-12-09)

Computed from the live BIL API by `build_answers.py` from the definitions in `questions.yaml`.
No bil-mcp code is used. For each question: the method, the count at each step, and every
dataset the exact checks excluded, with the reason. Open decisions are listed with the
alternative answers, so curators can judge them.

BIL holds 16386 datasets. Species strings in BIL (from `/stats`) that no species set uses: ['rat', 'saimiri sciureus', 'spiny mouse']

## q01-bican-patchseq-human

**Question:** Find all BICAN Patch-seq datasets from humans at BIL.

**Answer:** 588 datasets (ids in `answers/q01-bican-patchseq-human.json`)

**Definition:** `{"species": "human", "technique": "Patch-seq", "consortium": "BICAN"}`

**Traps:** Patch-seq is also stored as "PATCH-Seq"; human is stored as "human" and "homo sapiens".

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=human -> 1273
1. GET https://api.brainimagelibrary.org/query/specimen?species=homo+sapiens -> 574
1. GET https://api.brainimagelibrary.org/query/dataset?technique=Patch-seq -> 3993 (substring, case-insensitive)
1. GET https://api.brainimagelibrary.org/query/submission?consortium=BICAN -> 1695
1. intersection of the above -> 588 candidates
1. exact record checks: kept 588, excluded 0

## q02-male-macaque

**Question:** Find all datasets from male macaques.

**Answer:** 292 datasets (ids in `answers/q02-male-macaque.json`)

**Definition:** `{"species": "macaque", "sex": "Male"}`

**Traps:** sex=Male also matches Female in BIL; macaques have 7 spellings across 3 species.

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=macaque -> 163
1. GET https://api.brainimagelibrary.org/query/specimen?species=rhesus+macaque -> 86
1. GET https://api.brainimagelibrary.org/query/specimen?species=macaca+mulatta -> 209
1. GET https://api.brainimagelibrary.org/query/specimen?species=m.+mulatta+%28rhesus+macaque%29 -> 0
1. GET https://api.brainimagelibrary.org/query/specimen?species=macaca+nemestrina -> 479
1. GET https://api.brainimagelibrary.org/query/specimen?species=pig-tailed+macaque -> 43
1. GET https://api.brainimagelibrary.org/query/specimen?species=crab-eating+macaque -> 12
1. GET https://api.brainimagelibrary.org/query/specimen?sex=Male -> 11569 (substring: also Female for Male)
1. intersection of the above -> 816 candidates
1. exact record checks: kept 292, excluded 524

**Excluded by the exact checks:**
- 524 × no specimen with sex exactly 'Male' (has ['female']) (e.g. ace-cut-bet, ace-cut-bid, ace-cut-big)

**Decision needed:** A dataset can hold several specimens. Count it if ANY specimen is male, or only if ALL are?
- alternative `all_specimens_male`: 292 datasets (+0 / -0 vs. main answer)

## q03-human-merfish

**Question:** Find all datasets of human tissue acquired with MERFISH.

**Answer:** 40 datasets (ids in `answers/q03-human-merfish.json`)

**Definition:** `{"species": "human", "technique": "MERFISH"}`

**Traps:** human is stored as "human" and "homo sapiens".

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=human -> 1273
1. GET https://api.brainimagelibrary.org/query/specimen?species=homo+sapiens -> 574
1. GET https://api.brainimagelibrary.org/query/dataset?technique=MERFISH -> 280 (substring, case-insensitive)
1. intersection of the above -> 40 candidates
1. exact record checks: kept 40, excluded 0

## q04-female-human-merfish

**Question:** Find all MERFISH datasets from female human donors.

**Answer:** 34 datasets (ids in `answers/q04-female-human-merfish.json`)

**Definition:** `{"species": "human", "technique": "MERFISH", "sex": "Female"}`

**Traps:** sex substring; species spellings.

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=human -> 1273
1. GET https://api.brainimagelibrary.org/query/specimen?species=homo+sapiens -> 574
1. GET https://api.brainimagelibrary.org/query/dataset?technique=MERFISH -> 280 (substring, case-insensitive)
1. GET https://api.brainimagelibrary.org/query/specimen?sex=Female -> 4281 (substring: also Female for Male)
1. intersection of the above -> 34 candidates
1. exact record checks: kept 34, excluded 0

## q05-macaque-merfish

**Question:** Find all MERFISH datasets of macaque tissue.

**Answer:** 5 datasets (ids in `answers/q05-macaque-merfish.json`)

**Definition:** `{"species": "macaque", "technique": "MERFISH"}`

**Traps:** macaque spellings.

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=macaque -> 163
1. GET https://api.brainimagelibrary.org/query/specimen?species=rhesus+macaque -> 86
1. GET https://api.brainimagelibrary.org/query/specimen?species=macaca+mulatta -> 209
1. GET https://api.brainimagelibrary.org/query/specimen?species=m.+mulatta+%28rhesus+macaque%29 -> 0
1. GET https://api.brainimagelibrary.org/query/specimen?species=macaca+nemestrina -> 479
1. GET https://api.brainimagelibrary.org/query/specimen?species=pig-tailed+macaque -> 43
1. GET https://api.brainimagelibrary.org/query/specimen?species=crab-eating+macaque -> 12
1. GET https://api.brainimagelibrary.org/query/dataset?technique=MERFISH -> 280 (substring, case-insensitive)
1. intersection of the above -> 5 candidates
1. exact record checks: kept 5, excluded 0

## q06-axolotl

**Question:** Find all axolotl datasets.

**Answer:** 0 datasets (ids in `answers/q06-axolotl.json`)

**Definition:** `{"species": "axolotl"}`

**Traps:** BIL answers "no hits" with HTTP 404; the correct answer is an empty list.

**How it was found:**
1. species set 'axolotl' holds no BIL species string -> 0 (no query sent)
1. intersection of the above -> 0 candidates
1. exact record checks: kept 0, excluded 0

## q07-gradinaru-lab-mouse

**Question:** Find all lab mouse datasets from Viviana Gradinaru's lab.

**Answer:** 676 datasets (ids in `answers/q07-gradinaru-lab-mouse.json`)

**Definition:** `{"species": "lab_mouse", "contributors": ["Gradinaru, Viviana", "Viviana Gradinaru", "Gradinaru Lab"]}`

**Traps:** species=mouse also matches "Spiny Mouse" (155 Gradinaru datasets); the name has 3 spellings.

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=mouse -> 12773
1. GET https://api.brainimagelibrary.org/query/specimen?species=mus+musculus -> 26
1. GET https://api.brainimagelibrary.org/query/specimen?species=mus+musculus+%28house+mouse%29 -> 0
1. GET https://api.brainimagelibrary.org/query/contributors?contributorname=Gradinaru%2C+Viviana -> 893
1. GET https://api.brainimagelibrary.org/query/contributors?contributorname=Viviana+Gradinaru -> 3
1. GET https://api.brainimagelibrary.org/query/contributors?contributorname=Gradinaru+Lab -> 958
1. intersection of the above -> 831 candidates
1. exact record checks: kept 676, excluded 155

**Excluded by the exact checks:**
- 155 × species ['spiny mouse'] not in set 'lab_mouse' (e.g. ace-rig-new, ace-rig-nil, ace-rig-nip)

## q08-cynomolgus

**Question:** Find all datasets from cynomolgus monkeys (Macaca fascicularis).

**Answer:** 12 datasets (ids in `answers/q08-cynomolgus.json`)

**Definition:** `{"species": "cynomolgus"}`

**Traps:** BIL stores this species only as "crab-eating macaque"; "cynomolgus" and "fascicularis" find nothing.

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=crab-eating+macaque -> 12
1. intersection of the above -> 12 candidates
1. exact record checks: kept 12, excluded 0

## q09-hippocampus-and-cortex

**Question:** Find datasets whose description mentions both hippocampus and cortex.

**Answer:** 32 datasets (ids in `answers/q09-hippocampus-and-cortex.json`)

**Definition:** `{"record_regex_all": ["hippocamp", "cort(?:ex|ices|ical)"]}`

**Traps:** Multi-word fulltext is OR in BIL ("hippocampus cortex" returns ~1800). Fulltext is also not a plain substring search ("neocortex" returns more datasets than "cortex"), so it cannot be trusted to find every word form; the answer is computed by reading every BIL record.

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/submission?bildate=- -> 16386 (every dataset; all records are read)
1. intersection of the above -> 16386 candidates
1. exact record checks: kept 32, excluded 16354
1. for curators: word forms matching 'hippocamp' in the answer, datasets per form: {'hippocampal': 31, 'hippocampus': 25, 'parahippocampal': 1}
1. for curators: word forms matching 'cort(?:ex|ices|ical)' in the answer, datasets per form: {'cortex': 27, 'cortical': 25, 'subcortex': 5, 'subcortical': 5}

**Excluded by the exact checks:**
- 8653 × no match for ['hippocamp'] (e.g. ace-ace, ace-act, ace-act-vat)
- 7599 × no match for ['hippocamp', 'cort(?:ex|ices|ical)'] (e.g. ace-ace-ace, ace-ace-act, ace-ace-air)
- 102 × no match for ['cort(?:ex|ices|ical)'] (e.g. ace-ace-tap, ace-ace-tar, ace-ace-tax)

**Decided:** 2026-12-09 (Kasia): any word form of hippocampus or cortex, anywhere in the dataset's metadata, counts; the two words may be in different fields (e.g. cortex in the title, hippocampal in the abstract).

**Decision needed:** Does "subcortical" count as a mention of cortex? The alternative leaves out datasets whose only cortex form is "subcortical".
- alternative `subcortical_not_counted`: 27 datasets (+0 / -5 vs. main answer)

## q10-marmoset-2025

**Question:** Find all marmoset datasets added to BIL in 2025.

**Answer:** 169 datasets (ids in `answers/q10-marmoset-2025.json`)

**Definition:** `{"species": "marmoset", "bildate_year": "2025"}`

**Traps:** 3 marmoset spellings; "added" = Submission.bildate.

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=marmoset -> 362
1. GET https://api.brainimagelibrary.org/query/specimen?species=common+marmoset -> 54
1. GET https://api.brainimagelibrary.org/query/specimen?species=callithrix+jacchus+%28common+marmoset%29 -> 0
1. GET https://api.brainimagelibrary.org/query/submission?bildate=2025 -> 2969
1. intersection of the above -> 169 candidates
1. exact record checks: kept 169, excluded 0

## q11-zeng-merfish

**Question:** Find all MERFISH datasets contributed by Hongkui Zeng.

**Answer:** 210 datasets (ids in `answers/q11-zeng-merfish.json`)

**Definition:** `{"technique": "MERFISH", "contributors": ["Zeng, Hongkui", "Hongkui Zeng"]}`

**Traps:** the name is stored as "Zeng, Hongkui", "Zeng, Hongkui " (trailing space) and "Hongkui Zeng".

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/dataset?technique=MERFISH -> 280 (substring, case-insensitive)
1. GET https://api.brainimagelibrary.org/query/contributors?contributorname=Zeng%2C+Hongkui -> 2755
1. GET https://api.brainimagelibrary.org/query/contributors?contributorname=Hongkui+Zeng -> 297
1. intersection of the above -> 210 candidates
1. exact record checks: kept 210, excluded 0

## q12-ncbi-taxon-7955

**Question:** Find all datasets from NCBI taxon 7955.

**Answer:** 32 datasets (ids in `answers/q12-ncbi-taxon-7955.json`)

**Definition:** `{"species": "zebrafish"}`

**Traps:** 7955 is zebrafish, but most zebrafish records hold "brain" in the ncbitaxonomy field.

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=zebrafish -> 32
1. intersection of the above -> 32 candidates
1. exact record checks: kept 32, excluded 0

**Decided:** 2026-12-09 (Kasia): answer by organism. The user cares about the organism, not how its taxon was encoded at submission. For curators: only 2 of the 32 records hold 7955 in the ncbitaxonomy field.

## q13-invertebrates

**Question:** Find all datasets from invertebrates.

**Answer:** 248 datasets (ids in `answers/q13-invertebrates.json`)

**Definition:** `{"species": "invertebrates"}`

**Traps:** "invertebrate" is not a stored value; the agent must pick the species. Ciona (sea squirt) is a chordate, so an agent working from the taxonomy tree may wrongly leave it out. Two spellings for the clonal raider ant. /stats counts specimens, not datasets.

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=fruit+fly -> 169
1. GET https://api.brainimagelibrary.org/query/specimen?species=clonal+raider+ant -> 51
1. GET https://api.brainimagelibrary.org/query/specimen?species=ooceraea+biroi -> 1
1. GET https://api.brainimagelibrary.org/query/specimen?species=spider -> 2
1. GET https://api.brainimagelibrary.org/query/specimen?species=ciona+robusta -> 25
1. intersection of the above -> 248 candidates
1. exact record checks: kept 248, excluded 0

**Decided:** 2026-12-09 (Kasia) - Ciona is an invertebrate and is included.

## q14-human-techniques

**Question:** Which techniques were used on human tissue, and how many datasets each?

**Answer:** 1847 datasets; Patch-seq: 1721, other: 43, MERFISH: 40, DARTFISH: 36, histology: 7

**Merged spellings:**
- 'Patch-seq' merges spellings {'PATCH-Seq': 187, 'Patch-seq': 1534}

**Definition:** `{"species": "human"}`

**Traps:** case variants (PATCH-Seq / Patch-seq); placeholders (NA, #N/A).

**How it was found:**
1. GET https://api.brainimagelibrary.org/query/specimen?species=human -> 1273
1. GET https://api.brainimagelibrary.org/query/specimen?species=homo+sapiens -> 574
1. intersection of the above -> 1847 candidates
1. exact record checks: kept 1847, excluded 0

**Decided:** 2026-12-09 (Kasia): case/whitespace variants are merged (PATCH-Seq into Patch-seq); "other" is kept as its own technique.

## q15-download-ace-bar-sky

**Question:** Where can I download dataset `ace-bar-sky`?

**Answer:** ['https://download.brainimagelibrary.org/36/b1/36b100524205d3bf/']

**Definition:** `{"bildid": "ace-bar-sky"}`

**Traps:** the record holds a storage path (/bil/data/...), not a URL.

**How it was found:**
1. POST https://api.brainimagelibrary.org/retrieve {'bildids': ['ace-bar-sky']} -> Dataset.bildirectory = ['/bil/data/36/b1/36b100524205d3bf']
1. rule: /bil/data/<path> -> https://download.brainimagelibrary.org/<path>/
1. GET https://api.brainimagelibrary.org/query/dataset?bildirectory=%2Fbil%2Fdata%2F36%2Fb1%2F36b100524205d3bf -> 1 datasets use a path containing this one
1. HEAD https://download.brainimagelibrary.org/36/b1/36b100524205d3bf/ -> failed (ConnectError); not reachable from where this script ran, so the URL is derived, not confirmed

