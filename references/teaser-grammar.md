# Top-Venue Teaser Figure Grammar (`Figure 1` — Visual-Impact Multi-Candidate Workflow + Triple Quarantine)

Distilled from **51 caption-verified `Figure 1` Teasers** across USENIX Security, IEEE S&P, ICLR, ICML, NeurIPS, CVPR, ICCV, ECCV, SIGGRAPH, SOSP, MLSys, TACL, and Nature (see [domain-anchors/index.json](domain-anchors/index.json), [original-anchors/index.json](original-anchors/index.json), and `scripts/survey_domain_teasers.py`).

> **Governing Principle (`v0.32.0` — Visual Impact Over Flowcharts, Multi-Candidate User Choice, Single Post-Selection AI-Trace Polish):**
> 1. **Survey Domain Peers Before Drawing (`Step 0`):** Top-venue `Figure 1` conventions vary sharply by domain. Always run `scripts/survey_domain_teasers.py` first to retrieve 4–6 peer `Figure 1`s (prioritizing papers cited in the manuscript's Introduction / Related Work, auto-archived into `references/domain-anchors/<domain>/`).
> 2. **Visual Impact & Narrative Collage Over Both Flowcharts AND Flat Photo Tables:** `Figure 1` is **NOT** a dry box-and-arrow flowchart (`input -> arrow -> text box -> arrow -> output`)—**and equally, it must NOT over-correct into a flat `M×N` rectangular photo grid with table headers that looks like an Experiments-section qualitative comparison table**. Strong Page-1 Teasers hook the reader in **1–3 seconds** by combining **large, vivid, multi-subject domain imagery (`28%–70%+` canvas area)** with **expressive sealed black-box storytelling & organic collage rhythm**:
>    - **Materialize unobservable actions & channel transforms visually:** show authentic magnified perturbation/residual insets (`δ`), illustrated crop-shift brackets or compression overlays on real portraits, or diagnostic heatmaps instead of dry column-header strings;
>    - **Use sleek sealed black-box motifs & prompt callouts:** represent external generators/defenses with crisp Illustrator-grade shapes (e.g., sleek bottleneck trapezoids, clean magic-wand/sparkle or shield-check/cross motifs—never crude geometric clip-art—and tight subtly rounded prompt speech callouts), keeping our method's internal mechanism 100% sealed;
>    - **Prefer organic multi-scale photo collage rhythm:** use deliberately layered photo-album stacks, asymmetric `1-Large + 2-Compact` outcome showcases, or white-rimmed source reference corner insets rather than monotonous uniform spreadsheet cells.
> 3. **Universal Deterministic Triple Quarantine (`T31`, enforced in `check_svg.py`):**
>    - **`T31-01` Zero Internal Mechanism Spoilers (`forbidden_terms`):** **NEVER** open our method's black box or leak Section-3/4 mathematical spaces (unit spheres, Jacobians, phase grids, EOT loops, losses) or neural modules (`Encoder`, `Decoder`, `ViT`, `UNet`, `LoRA`) onto `Figure 1`.
>    - **`T31-02` Zero Benchmark Results Tables/Plots (`max_coordinate_plots: 0` in visual/black-box profiles):** **NEVER** attach Section-4/5 `Ours vs. Baselines` dataset benchmark charts or 8-method qualitative leaderboard grids (`AdvPaint`-style `M×N` baseline tables) to `Figure 1`.
>    - **`T31-03` Zero Competitor Name-Calling (`competitor_names`):** **NEVER** single out specific competing baseline papers by proper name on `Figure 1` (e.g., never write `PhotoGuard` or `LCSA` on canvas); always use generic paradigm labels (`Prior defenses`, `Previous works`, `Prior art`).
> 4. **Present 2–3 Rendered Candidates Upfront -> Single AI-Trace Polish After User Selection:** Render **2–3 genuinely distinct visual compositions** (with calibrated `10 pt` page previews) for **the user to choose from**. Once the user selects a version, run **ONLY ONE unprimed judge (`adversarial_turing_critic`)** focused strictly on whole-figure AI / scripted-template traces (`turing_ai_score ≤ 25`). Do **NOT** run rubric-bound `blind_visual_reader`, `scientific_mechanism_auditor`, or `Label-Off Silhouette` blind-reconstruction tests on Teasers.

---

## 0. Four-Step Page-1 Teaser Workflow

### Step 0 — Domain Peer Teaser Survey (`scripts/survey_domain_teasers.py`)
```powershell
python scripts/survey_domain_teasers.py --paper <manuscript.md|tex> --out <run_dir>/domain_survey
```
Inspect `domain_peer_teasers.png` and `domain_survey.json` to lock down the domain-matched profile (`problem_motivation_teaser`, `domain_blackbox_contrast_teaser`, or `pure_visual_teaser`) and study how top human figures achieve **immediate visual impact** (image scale, color richness, multi-case diversity, minimal diagram chrome).

### Step 1 — Visual-Impact Asset Curation & Triple Quarantine Ledger (`trace.py -> instance.json`)
Curate the paper's most visually dramatic, color-rich, high-contrast authentic examples (preferring **2 diverse subjects / scenes / editing prompts** when a single subject looks repetitive or monochrome), and compile both quarantine lists in `instance.json`:
```json
"teaser_quarantine": {
  "forbidden_terms": [
    "unit sphere", "angular shift", "radial push", "jacobian",
    "phase grid", "8x8 phases", "eot", "encoder", "decoder", "unet", "lora"
  ],
  "competitor_names": [
    "PhotoGuard", "EditShield", "FaceLOCK", "LCSA", "UniDef", "VCPro"
  ]
}
```
`check_svg.py --instance instance.json` deterministically blocks any leaked internal term (`T31-internal-mechanism-leakage`), named rival baseline (`T31-competitor-name-leakage`), or dataset benchmark plot (`T31-benchmark-results-leakage`).

### Step 2 — Author & Render 2–3 Distinct Candidate Layouts for Human Selection
Never gamble everything on one closed-loop layout direction. Build and render **2–3 genuinely distinct visual compositions** (`177 mm` double-column banner or `85 mm` single-column top), each validated with `scene.validate()` and `check_svg.py` (`0 errors`) and rendered as both high-res PNG and calibrated `10 pt` two-column page preview (`*-page.png`):
- *Example Candidate Mix for AI Security / Editing / Vision (avoid flat `M×N` Section-5 tables!):*
  - **Candidate A (`MetaCloak × Anti-DreamBooth` Dual-Arc Narrative & Asymmetric `1+2` Collage):** Layered multi-portrait album stack splitting into top (`Ours`) & bottom (`Prior defenses`) protected uploads (with corner perturbation residual `δ` insets) $\rightarrow$ illustrated channel transformation strip (crop-shift brackets / compression overlay) + sleek trapezoid generator black-box with prompt callouts $\rightarrow$ asymmetric `1-Large + 2-Compact` dashed outcome collages.
  - **Candidate B (`PhotoGuard × EditShield` Perturbation Equation + Parallel Story Tracks):** Commanding left Hero + authentic `Cloak noise ⊕ Protected` visual equation paired with 2–3 aligned story tracks linking actors, illustrated channel badges, and multi-prompt output pairs.
  - **Candidate C (`FaceLOCK` Top Pipeline + Dual Arenas with Reference Corner Insets):** Full-width top cloaking & channel-sharing bar branching into dual side-by-side multi-case arenas where each large output carries a white-rimmed source reference inset in the corner for instant eye-level comparison.

Present all 2–3 candidates side-by-side so **the user chooses the exact visual direction** (or combines elements).

### Step 3 — Post-Selection Single AI-Trace Judge (`adversarial_turing_critic`) & Final Delivery
After the user selects their preferred candidate:
1. Stage 4 neutral PNGs (`image_1.png` candidate, `image_2.png` `10 pt` page preview, `image_3.png` `turing_domain_peers.png`, `image_4.png` `turing-ref-board-*.png`).
2. Run **only** the unprimed `adversarial_turing_critic` (`turing_ai_score ≤ 25`) to inspect **whole-figure AI generation / scripted-SVG / web-UI template traces** (e.g., SaaS badges/cards, synthetic clip-art, robotic collision-avoidance text splitting). *Note: The AI-trace critic evaluates AI artificiality only—not whitespace sparsity—and never overrides the user's chosen composition.*
3. Refine any flagged AI traces, run `python scripts/aggregate_jury.py <jury_dir> --revision <rev> --image <final.png> --validation <val.json> --role teaser`, and deliver final editable SVG + previews + caption.

---

## 1. Three-Way Responsibility Contract Across `Figure 1`, `Figure 2/3`, and `Experiments`

| Dimension | `Figure 1` — Visual-Impact Teaser | `Figure 2/3` — Method Overview (`method_overview`) | `Section 4/5` — Experiments |
|---|---|---|---|
| **Primary mission** | **Instant visual hook (1–3 s):** *What concrete visual phenomenon, threat, or failure breaks prior paradigms—and (where domain-idiomatic) what dramatic external outcome contrast do we achieve?* | **Opening the black box (15–45 s):** *How does our method work internally—what is our core mathematical/architectural idea and step-by-step mechanism?* | **Comprehensive evaluation:** *How much better are we across named baselines, datasets, ablations, and `M×N` qualitative tables?* |
| **Visual protagonist** | **Large, vivid domain imagery / phenomenon curves (`38%–70%+` area)**, multi-case contrast, flush rectangular balance | Functional module silhouettes, sleeves, geometric spaces, token transformations | Quantitative plots, tables, 8-baseline qualitative grids |
| **How rivals & "Ours" appear** | **Rivals:** Generic paradigm labels ONLY (`Prior defenses` / `Previous works`, **zero named competitor papers `T31-03`**)<br>**Ours:** `0%` in `problem_motivation_teaser`; **sealed black-box label + output contrast ONLY** in `domain_blackbox_contrast_teaser` / `pure_visual_teaser` | **100% opened**: core geometric/algebraic reformulation, operators, training/inference spine | Named baseline comparisons (`PhotoGuard`, `LCSA`, `FaceLOCK`, etc.) |
| **Review mechanism** | **User selects from 2–3 candidates -> 1 unprimed AI-trace judge (`adversarial_turing_critic ≤ 25`)** (zero rubric judges, zero silhouette blind test) | **Isolated 2-judge blind + scientific audit** (`blind_visual_reader` + `scientific_mechanism_auditor`) + `Label-Off Silhouette` | Deterministic data ledger |
| **Canvas equations** | **`0` (strictly forbidden across all Teasers)** | `0` preferred (`pictorial_method_overview`), atomic symbols only if indispensable | Axis/legend notation only |

---

## 2. Five Empirically Grounded Top-Venue Teaser Archetypes (`D1–D5`)

| Archetype | Profile | Exemplar `Figure 1` Anchors | Visual-Impact Spatial Grammar (Zero Internal Mechanism Leakage) |
|---|---|---|---|
| **D1. Pure Empirical Phenomenon / Anomaly Curve** | `problem_motivation_teaser` | *Shallow Safety Alignment* (ICLR'25 Outstanding), *Lost in the Middle* (TACL'24), *Massive Activations* (COLM'24), *Artificial Hivemind* (NeurIPS'25 Best) | Dedicate the canvas to **1** undeniable empirical curve or distribution on `#FFFFFF` paper (optionally aligned with 2–3 concrete exemplars). Zero `"Ours"`, zero boxes. |
| **D2. Status-Quo Visual Defect / Conflict Diagnosis** | `problem_motivation_teaser` | *Glaze* (USENIX Sec'23), *Registers ViT* (ICLR'24 Oral), *Shortcut Learning* (NMI'20), *PyramidDrop* (CVPR'25) | Expose the visible artifact, mimicry threat, or redundancy directly through large, lush domain imagery without introducing any pipeline boxes. |
| **D3. Multi-Case / Controlled Threat & Black-Box Outcome Contrast** | `domain_blackbox_contrast_teaser` | *InstructPix2Pix*-density visual pairing + *PhotoGuard* (ICML'23), *MetaCloak* (CVPR'24), *EditShield* (ECCV'24), *Anti-DreamBooth* (ICCV'23), *FaceLOCK* (CVPR'25) | **High-density pure visual contrast (`38%–55%+` vivid photography, `0` benchmark charts, `0` named rival papers!)**: showcase 1–2 diverse, color-rich subjects/prompts in a flush top-to-bottom rectangular grid (`2.5–4.0 mm` tight gutters, zero empty corner voids, zero tall blank gray slabs), contrasting unprotected threat and generic `Prior defenses` failure after real-world channel transforms against our sealed black-box outcome. |
| **D4. Same-Input Bottleneck / Stability Contrast** | `domain_blackbox_contrast_teaser` | *Shift-Invariant CNNs* (ICML'19), *vLLM PagedAttention* (SOSP'23), *Depth Anything V2* (NeurIPS'24), *SparseVLM* (ICML'25) | Anchor large vivid domain visuals contrasting generic `Existing methods` collapse against our sealed black-box stability on the exact same input/workload. |
| **D5. Input-to-Capability Visual Fan-Out** | `pure_visual_teaser` | *ControlNet* (ICCV'23 Best), *InstructPix2Pix* (CVPR'23), *VAR* (NeurIPS'24 Best), *Marigold* (CVPR'24 Oral), *VGGT* (CVPR'25 Best), *DUSt3R* (CVPR'24) | `55%–75%+` of canvas devoted to rich input conditions/prompts and striking visual outputs; zero internal network blocks, zero plots. |

---

## 3. Anti-AI-Trace & Triple Quarantine Rules (`T31`, `T29`, `T27`, `T24`)

Enforced deterministically in [check_svg.py](../scripts/check_svg.py) and [figure-checks.js](../workbench/figure-checks.js):

1. **`T31-01` Zero Internal Mechanism Leakage (`T31-internal-mechanism-leakage`):** Any occurrence of a Section-3/4 internal mechanism term from `instance.json["teaser_quarantine"]["forbidden_terms"]` on Figure 1 is a hard `error`.
2. **`T31-02` Zero Dataset Benchmark Charts/Tables (`T31-benchmark-results-leakage` & `T25`):** Enforces `max_coordinate_plots: 0` in `domain_blackbox_contrast_teaser` / `pure_visual_teaser` and blocks `on CelebA-HQ / ImageNet / COCO...` benchmark comparison titles on Page 1.
3. **`T31-03` Zero Competitor Name-Calling (`T31-competitor-name-leakage`):** Any occurrence of a competing baseline paper name from `instance.json["teaser_quarantine"]["competitor_names"]` on Figure 1 is a hard `error`. Always refer to baselines generically (`Prior defenses`, `Previous works`).
4. **`T29-01` Zero Neural / System Architecture Blocks (`T29-architecture-leakage`):** Never draw `Encoder`, `Decoder`, `Frozen ViT`, `Backbone`, `UNet`, `LoRA`, `Adapter`, `Loss Function`, or `Training Loop` on Figure 1.
5. **`T24` Clean Editorial Craft:** Sharp `0 px` photographic corners (`max_rounded_media_clips: 0`; sharp photo borders are recognized as media frames, never penalized as Bento cards), zero `❌ / ✅` emoji stickers, zero `!` hype slogans, zero pastel Bento backdrop cards, and zero cloned SaaS KPI headers.
