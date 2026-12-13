# Top-Venue Teaser Figure Grammar (`Figure 1` — Discovery & Paradigm Hook)

Distilled from a cross-venue empirical survey of **27 caption-verified `Figure 1` Teasers + 10 original author Teaser vector PDFs** across CVPR, ICCV, ECCV, SIGGRAPH, NeurIPS, ICML, ICLR, RSS, and CoRL (see [original-anchors/index.json](original-anchors/index.json) and the four problem-indexed Teaser boards `teaser-board-a..d.png` in `references/original-anchors/boards/`).

> **Governing Principle (`v0.26.0`):** *Figure 1 shows the phenomenon; the experiments establish its magnitude; the method figure explains its mechanism. By default (`pure_visual_teaser`), Figure 1 contains ZERO coordinate plots, ZERO scatter plots, and ZERO bar charts—pairing controlled visual diversity across real media (`≥ 68%` pure phenomenon area) with unmistakable modality separation and an optional `≤ 3`-surface sharp-cornered paradigm locus.*
> **Anti-Poster, Anti-Dashboard & Anti-Monotony Rule:** *Removing a card's border does not remove its web-UI grammar, and stripping charts must never reduce Figure 1 to monotonous repetitions of a single photograph: never draw rounded app thumbnails, repeated KPI stat headers, wire-mesh grids caging kept pixels, fake straight-line object polygons, rebus icon puzzles, axis-less floating progress bars, or `≥ 6` near-identical clones of one single-object photo.*

---

## 1. The Teaser Responsibility Contract (Why a Teaser Is Never a Miniature Pipeline)

A Page-1 or Introduction-opening Teaser (`figure_role: "teaser"`) and a Method Overview (`figure_role: "method_overview"`) share zero-formula rigor, pure-white `#FFFFFF` open composition, and low AI-trace standards (`ai_trace_score ≤ 25`), but serve **orthogonal cognitive jobs**:

| Dimension | `Figure 1` — Teaser (`teaser` / `pictorial_teaser`) | `Figure 2/3` — Method Overview (`method_overview` / `pictorial_method_overview`) |
|---|---|---|
| **Reader's primary question** | *Why should I care? What discovery, failure conflict, or capability win makes this paper worth reading?* | *How does the method actually transform inputs into outputs step by step?* |
| **Target comprehension time** | **3–5 seconds** (`three_second_proxy` hook) | **15–45 seconds** (full causal trace) |
| **Primary cognitive verb** | **Compare / Notice / Discover** | **Follow / Trace / Reconstruct** |
| **Visual protagonist** | Concrete phenomenon on registered media + decisive empirical contrast or capability | Evolving research objects, structural scopes, and operator/state handoffs |
| **Spatial organization** | Side-by-side controlled contrast, shared baseline, preference reversal, or capability fan-out | Progressive state contraction, scope sleeves, socketed backbones, or visual algebra |
| **Numbers on canvas** | Prove **research value or scientific conflict** (e.g., `50% kept`, `−0.1` vs `−1.6`, `1.32×`, `+2.3K`) | Quantify **internal execution** (e.g., `16 → 14 → 11 → 7`, `.96`, `0.06` vs `0.92`) |
| **Visible routing wires** | **Default `0` (`≤ 3` micro-arrows; `all_wire_ratio ≤ 0.30–0.40`)** | Bounded by Six-Level Connector Economy (`all_wire_ratio ≤ 0.85–1.40`) |
| **Canvas equations** | **`0` (strictly forbidden in both `teaser` and `pictorial_teaser`)** | `0` preferred (`pictorial_method_overview`), atomic symbols only if indispensable |
| **Must omit** | Internal layer schedules, pointer chains, intermediate blocks, loss terms, training loops | Marketing badges (`❌/✅`), decoupled hero slogans, unverified claims |

Shrinking a Figure 3 architecture diagram onto Page 1 fails in three ways simultaneously: it answers *how* before the reader cares *why*, crushes real media/data under module boxes and arrows, and looks indistinguishable from a generic LLM flowchart.

---

## 2. Empirical Anchor Observations vs. House Design Policy

- **Empirical observations from the 27-Teaser corpus & 10 author PDFs:** Measured Figure 1 aspect ratios span `0.78–4.90` with a median of **`2.23`** (`10 / 27` sit in `1.75–2.75` double-column banner proportions; single-column top-right teasers cluster in `0.78–1.49`). Every author vector PDF with extractable stroke operators (`VGGT`, `VisionZip`, `PyramidDrop`) uses only **`1–2` distinct stroke widths**.
- **House design policy:** Default to pure `#FFFFFF` canvas, **zero canvas equations**, **`1–2` stroke tiers** (`internal_grid = 0.35 pt`, `object_outline = 0.75 pt`), **`0` routed flow wires** when spatial alignment carries comparison, and **`65%–85%` phenomenon + quantitative evidence union area** (`phenomenon_area_ratio`, diagnostic target rather than hard error so ultra-minimalist timing teasers like *FlashAttention-3* remain valid).
- **Scientific invariants:** Every displayed metric, delta, multiplier, parameter count, and budget must bind to an auditable primary-paper source (`data-evidence-id` -> `instance.json` ledger), with bar/marker geometry proportional to true numeric values and honest caption disclosure distinguishing `observed` / `illustrative` media overlays from actual `model_output` maps.

### Six-Question Teaser Design Brief (Complete Before Placing Any Element)
1. **3-second label-off discovery:** If all text disappears, what contrast, conflict, or capability jump does the eye notice immediately?
2. **Controlled invariant:** What stays strictly identical across compared views (same photograph crop, same `50%` token budget, same target manifold, same zero-reference scale)?
3. **Teaser archetype (`T1–T5`):** Which primary archetype (and optional secondary readout) carries the paper's opening argument without exposing internal pipeline mechanics?
4. **Matched original Teaser anchors:** Which 2–3 `Figure 1` anchors in `teaser-board-a..d.png` ([index.json](original-anchors/index.json)) solve these exact comparison/readout sub-problems?
5. **Evidence ledger & denominator honesty:** What exact paper table/ablation backs every displayed number, what is its reference baseline (`vs. unpruned baseline` vs. `vs. frozen-base ablation`), and what is its measurement scope (`encoder` vs. `full-model` throughput; `add-on` vs. `total` parameters)?
6. **Provenance boundary:** Which visual layers are real benchmark measurements vs. illustrative spatial masks/overlays requiring explicit caption disclosure?

---

## 3. Five Top-Conference Teaser Archetypes (`T1–T5`)

| Archetype | Exemplar `Figure 1` Anchors | Core Spatial Grammar | Best For |
|---|---|---|---|
| **T1. Controlled Same-Input Contrast** | *SparseVLM* (ICML'25), *Registers ViT* (ICLR'24 Oral), *Rectified Flow* (ICLR'23), *Masked MDM* (ICML'25) | One shared, pixel-registered input beside/above 2–3 condition-varied outcomes under an identical compute budget | Token pruning, attention grounding, editing, adaptive inference |
| **T2. Phenomenon + Quantitative Sweet Spot** | *Depth Anything V2* (NeurIPS'24), *VisionZip* (CVPR'25), *Artificial Hivemind* (NeurIPS'25 Best Paper) | Upper `65%–75%` undeniable visual phenomenon; lower `15%–25%` gridline-free horizontal bars or empirical scatter on `#FFFFFF` | Compression, acceleration, quality-vs-cost breakthroughs |
| **T3. Paradigm Geometry** | *Consistency Models* (ICML'23 Oral), *Diffusion Policy* (RSS'23), *ToMe* (ICLR'23), *FlashAttention-3* (NeurIPS'24) | One unforgettable geometric gesture (converging trajectory arcs, bimodal vector field, overlapped timeline) with `≤ 3` concept surfaces | New generative dynamics, policy representations, hardware scheduling |
| **T4. Input-to-Capability Fanout** | *VGGT* (CVPR'25 Best Paper), *Shape Space Spectra* (SIGGRAPH'25 Best Paper), *MegaSaM* (CVPR'25 HM), *SAM 2* (ICLR'25) | Clean input stack/manifold -> optional `≤ 3`-surface black-box summary -> rich multi-task visual outputs (`75%+` media area) | Foundation models, 3D reconstruction, generalist VLA/multi-task |
| **T5. Empirical Reversal / Preference Conflict** | Synthesized from *AlphaEdit* (ICLR'25 Outstanding), *SparseVLM*, & controlled ablation teasers | Fixed row order across 2+ tasks/regimes where bar lengths visibly **flip direction/magnitude** (`short/long` ↔ `long/short`) beneath matched task visuals | Multi-task conflicts, negative transfer, opposite design trade-offs |

### Archetype Selection & Profile Routing Rule (`v0.25.0`)
- **Default Routing (`pure_visual_teaser` — Zero Experimental Charts):** Whenever `figure_role == "teaser"`, default to **`pure_visual_teaser`** (`T1` controlled same-input contrast across conditions/tasks, `T3` paradigm geometry, or `T4` capability fan-out) with **`0` coordinate axes, `0` scatter plots, `0` bar charts (`max_coordinate_plots: 0`), `≥ 68%` pure visual phenomenon media area, and `≤ 48` total words**. Do NOT place experimental scatter plots or ablation bar charts into Figure 1 when controlled visual comparisons on shared media can demonstrate the phenomenon directly—leave quantitative curves and tables to Figure 2 / experimental figures!
- **Specialist Opt-In Routing (`empirical_hybrid_teaser` / `scientific_teaser`):** Include vector Matplotlib scientific coordinate subplots (`T2` / `T5` via `mpl_bridge.py`) **only** when (a) the user explicitly requests quantitative plots in Figure 1, or (b) the paper studies a purely tabular/statistical phenomenon with no visual, spatial, or trajectory domain object.

---

## 4. Physical Placement & Aspect-Ratio Contracts

Validate **both** physical column dimensions (`width_mm × height_mm`) and aspect ratio (`AR = width_mm / height_mm`) together against the target venue template:

| Placement Mode | Physical Width | Physical Height | Feasible `AR` | Recommended Archetypes |
|---|---:|---:|---:|---|
| `page1_single_top` (Single-column top-right) | `85 mm` | `59–85 mm` | `1.00–1.45` | Compact `T1`, `T5`, `2×2` phenomenon contrast |
| `page1_double_banner` (Double-column top banner) | `177 mm` | `65–95 mm` | `1.86–2.72` | `T1 + T5`, `T1 + T2`, `T4` capability fan-out |
| `page1_wide_strip` (Ultra-compact full-width strip) | `177 mm` | `38–62 mm` | `2.85–4.65` | `T3` trajectory/timeline, 1-row `T4` |

Typography on physical canvas: headers/primary claims `8.5–9.0 pt` (`500–600` weight), standard labels `7.8–8.2 pt` (`400–500`), secondary numeric readouts & phenomenon subtitles `7.2–7.8 pt` (`400–500`), floor `6.5 pt`; bold (`≥ 700`) strictly `≤ 25%` of text nodes.

---

## 5. Open-Paper Editorial Micro-Copy (`E1–E3` — Caption-Free Page-1 Clarity)

Zero-prior readers encounter `Figure 1` **before** reading the manuscript or caption. While Method Overviews (`Figure 2/3`) minimize words because structural flow carries execution, overly telegraphic `1–2 word` internal abbreviations in a Teaser (`Variant-J`, `Copy`, `vs Ref`) force readers into the caption to learn *why* spatial patterns differ or *what* an ablation bar chart measures. Authentic top-venue `Figure 1` Teasers (*SparseVLM* ICML'25 Fig. 1, *SAM 2* ICLR'25 Fig. 1, *Depth Anything V2* NeurIPS'24 Fig. 1, *ToMe* ICLR'23 Fig. 1) pair `65%–85%` visual evidence area with restrained unboxed typography directly on `#FFFFFF` paper:
- **`pure_visual_teaser` (DEFAULT for `figure_role: "teaser"` — zero coordinate/bar charts):** `120–230` non-whitespace characters target (`265` hard max) and `≤ 38` total whitespace tokens target (`48` hard max), paired with `≥ 68%` pure visual phenomenon media area.
- **`pictorial_teaser` (legacy diagrammatic / media-strip Teaser):** `180–280` non-whitespace characters target (`320` max) and `≤ 50` total whitespace tokens target (`58` hard max).
- **`empirical_hybrid_teaser` / `scientific_teaser` (OPT-IN ONLY hybrid media + genuine coordinate plots with numeric axis ticks & units per `T24-04`):** `≤ 50` **prose words** target (`58` max prose words), `≤ 76` warn / `86` hard max **total whitespace tokens**, and `≤ 365` warn / `420` hard max non-whitespace characters (matching `references/styles/visual-first-v2.json`).

Across both profiles, editorial micro-copy occupies **three structured slots**:

| Allowed Editorial Slot | Typography & Budget | Cognitive Job | Top-Venue Unboxed Exemplar |
|---|---|---|---|
| **`E1` Subfigure Role + Phenomenon Subtitle** | One `(a)/(b)/(c)` role anchor per panel (`600` weight, `8.5–9.0 pt`) + one `4–7`-word phenomenon phrase beneath (`400` weight, `7.2–7.8 pt`, `#526375`) | Names the task/condition and states *why* the visible spatial pattern looks the way it does | `(b) Detection` / `Box prediction: object focus`<br>`(c) Segmentation` / `Pixel labels: edges and context` |
| **`E2` Quantitative Conflict Header** | One `4–8`-word descriptive header per comparison band (`500` weight, `7.5–8.0 pt`) | States the intervention, measured quantity, and reference baseline in one uninterrupted line (eliminating detached baseline tags) | `Fixed recovery: accuracy change vs. adaptive baseline` |
| **`E3` Plain-Language Row & Metric Keys** | `1–4` words per key (`400–500` weight, `7.2–8.0 pt`; primary headline metrics `600` weight up to `9.0 pt`) | Replaces opaque internal code names with recognizable operations, scopes, and units | `Copy only`, `Full detail offset`, `Encoder 1.32×`, `ΔAP`, `ΔmIoU` |

### Editorial Boundary vs. AI / Slide Over-Explanation
- **Allowed (`severity: 0`):** Direct unboxed phrases on `#FFFFFF` where every phrase serves one distinct explanatory slot (`E1`, `E2`, or `E3`), contains `≤ 11` whitespace tokens, and never duplicates neighboring phrases.
- **Forbidden (`T-AI-02` / `teaser-over-explanation`):**
  1. Complete narrative sentences exceeding `10` words (`≥ 11` words) ending in a terminal period `.` (decimals like `53.7` and abbreviations like `vs.` or `et al.` are not sentence periods);
  2. Any single `<text>` node with `≥ 12` whitespace-separated words (`≥ 13` in `scientific_teaser`), or whole-figure copy exceeding the active profile ceiling (`pictorial_teaser`: `58` total whitespace tokens / `320` non-whitespace chars; `scientific_teaser`: `58` prose words excluding pure numeric ticks & readouts / `86` total whitespace tokens / `420` non-whitespace chars);
  3. Tinted takeaway banners, rounded explanation callout boxes, speech bubbles, `!` hype slogans, or equations disguised as prose;
  4. Padding extra words merely to consume the available text budget when existing visual + micro-copy is already clear.

---

## 6. Teaser-Specific Anti-AI-Trace Taxonomy (`T-AI-01` .. `T-AI-12`)

AI-generated Teasers routinely fail peer review aesthetics because LLMs treat Teasers as SaaS landing pages or shrunken flowcharts. Eliminate all twelve tells:

| Code | AI-Poster / Slide Cliché | Why It Screams AI / Weak Craft | Top-Venue Human Replacement |
|---|---|---|---|
| `T-AI-01` | **`❌ / ✅` or `✗ / ✓` verdict badge walls** | Tells the reader what to think using emoji icons instead of visual proof | Side-by-side registered media or proportional error bars |
| `T-AI-02` | **Exclamation hype (`Collapse!`, `SOTA!`) or `>10`-word narrative sentences** | Promotional copywriting or boxed slide paragraphs undermine scientific credibility | Calm `E1–E3` unboxed phrases (`4–8` words) + verifiable readouts (`−1.6`, `Encoder 1.32×`) |
| `T-AI-03` | **Stock clip-art (robots, gears, bulbs, targets, avatars)** | Generic vector icons carry zero information about the research object | Actual image crops, data scatters, trajectories, or geometric primitives |
| `T-AI-04` | **Pastel Bento dashboard / KPI metric cards** | Wraps every photo and number in tinted rounded UI boxes | Open `#FFFFFF` paper, shared baselines, and crisp whitespace |
| `T-AI-05` | **Miniature Figure 3 pipeline (`4+` chained blocks)** | Forces algorithmic decoding in 3 seconds and duplicates Figure 3 | Show the phenomenon & outcome difference; abstract model to `0–3` surfaces |
| `T-AI-06` | **Unanchored giant numbers (`2.4×` without scope/baseline)** | Ambiguous denominator (encoder vs. full model? vs. which baseline?) | Explicit compact scope + caption/ledger denominator (`Prefill 8×`, `vs Baseline`) |
| `T-AI-07` | **12-axis radar chart number soup** | Tiny overlapping numbers around a polygon obscure the main tradeoff | 2–4 gridline-free horizontal bars or dumbbell pairs on shared scale |
| `T-AI-08` | **Fabricated heatmaps / fake baseline failures** | Scientific integrity violation if presented as model output | Export real maps or use clean frosted masks explicitly disclosed as illustrative |
| `T-AI-09` | **Equations or Greek parameter assignments (`α = 0`, `ρ = 0.5`)** | Turns Page 1 into notation decoding (`notation_dependency`) | Plain quantitative words (`50% kept`, `Copy`, `Full offset`) + visual glyphs |
| `T-AI-10` | **Cloned barcode strips & uniform box monotony** | Programmatic template repetition (`synthetic_object_repetition`) | Registered `<defs>` photograph `<use>` crops + flat-ended proportional data bars |
| `T-AI-11` | **Traffic-light red/green good-vs-bad coloring** | Crude editorial judgment and inaccessible under color-vision deficiency | Semantic task/choice hues (`paper-default.json` navy, slate, amber, teal, plum) |
| `T-AI-12` | **Uncontrolled baseline comparison (mismatched crop/budget)** | Visual differences could stem from crop or budget rather than method | Lock crop coordinates, physical panel size, and token keep count (`assert`) |

---

## 7. Second-Order Anti-AI-Trace & Zero-Chart Default Rules (`T24-01..05` & `T25-01..04`)

Eliminating first-generation diagram tells (pastel Bento boxes, rounded pill tags, formula walls, `❌/✅` badges) is necessary but **not sufficient**: a script still looks synthetic if it mimics a Tailwind/SaaS dashboard, cages natural photographs in schematic wire-mesh grids, or splits Page 1 into premature experimental charts. Enforce all six publication-credibility rules:

1. **`T25-01..04` Zero Experimental Charts by Default (`pure_visual_teaser`, `max_coordinate_plots: 0`, `min_visual_evidence_area_ratio: 0.42`, target `≥ 0.48`):** A Page-1 Teaser is not Figure 2. Unless `empirical_hybrid_teaser` is explicitly opted into, reject all coordinate axes, scatter plots, bar charts, and metric strips—devoting `≥ 42%` (target `48%–65%`) of the canvas to visible visual evidence (the union of unobstructed/registered photographs, tangible source-bound extracted photo-patch fragments, and verified research-domain geometry) paired with clean whitespace and a restrained conceptual transformation locus (*MAE* Fig. 1, *ToMe* Fig. 1, *VGGT* Fig. 1).
2. **`T24-01` Sharp `0 px` Media Corners & Grid-Free Kept Pixels (`max_rounded_media_clips: 0`):** Photographs, token-retention maps, and qualitative crops must use razor-sharp `rx = 0, ry = 0` corners and fine patch granularity (`~1.0–1.3 mm` physical cells, e.g., `32×32` on `36.5 mm` panels). Leave kept patches as **100% unobstructed raw photograph pixels with ZERO wire-mesh grid strokes** (as in *SparseVLM* Fig. 1); darken removed patches with a single stroke-free compound `<path>` (`fill="#111111" fill-opacity="0.66"`). Rectangular patch transitions communicate granularity organically without graph-paper lines.
3. **`T24-02` No Cloned Borderless SaaS KPI Headers (`max_cloned_kpi_headers: 0`):** Never top columns with repeated `[icon] Colored title -> muted gray subtitle -> left/right justify-between KPI numbers`. Use asymmetric evidence-driven layouts, `#111111` serif typography, restrained column task headings, and **bottom-centered `(a)`, `(b)`, `(c)` academic subfigure captions**.
4. **`T24-03` Pixel-True Semantic Contours Placed Beneath Pruning Masks (`max_coarse_mask_polygons: 0`):** Never draw `<36`-vertex straight-line polygons pretending to be segmentation masks. Derive contours from verified pixel-aligned label maps (`trace_pixel_label_boundaries`, `≥ 36` non-collinear turn vertices) and render subtle class tints + boundaries **beneath** the pruning darkening across compared rows so retained visual evidence—not unequal annotation styling—creates the contrast. Disclose illustrative masks/overlays honestly in the caption.
5. **`T24-04` No Floating Axis-Less Progress Bars (`max_axisless_bar_charts: 0`):** Never draw headless floating web progress bars. In the default `pure_visual_teaser`, omit quantitative charts entirely; in opt-in `empirical_hybrid_teaser`, use authentic `mpl_bridge.py` (`svg.fonttype = 'none'`) coordinate plots with `0.6 pt` `#111111` L-spines and outward ticks.
6. **`T24-05` Zero Miniature Rebus Puzzles:** Never assemble tiny arithmetic icon puzzles (`[crop] + [triangle-in-box]`) to avoid equations. Let registered visual comparisons on real domain objects carry the insight directly.

---

## 8. Flagship Richness & Controlled-Diversity Rules (`T26-01..06` — Richness Without Dashboard Complexity)

A pure-visual Teaser can pass every zero-chart and anti-dashboard gate (`T24`/`T25`) and still feel **under-designed**—resembling a single qualitative ablation subfigure from Section 4 rather than a flagship Page-1 Teaser—if it repeats one single-subject photograph six or seven times with barely distinguishable task cues and zero indication of the paper's conceptual paradigm switch. Achieve flagship richness (*ToMe* ICLR'23 Fig. 1, *SAM 2* ICLR'25 Fig. 1, *Shape Space Spectra* SIGGRAPH'25 Best Paper Fig. 1) through **controlled informational diversity**, never decorative UI clutter:

| Rule | Requirement | Failure Pattern to Reject |
|---|---|---|
| **`T26-01` Anti-Clone Economy** | Reject `≥ 6` near-identical full-frame views of one single-object photograph when task differences are weak; collapse shared task-independent baselines into **one control column per scene** (`4 mm` asymmetric gutter to adaptive columns) instead of reprinting identical baseline masks across every task. | Seven squares of the same single sailboat where three baseline panels repeat the exact same mask. |
| **`T26-02` Evidence Diversity (`L1`)** | Supply `≥ 2` visually contrasting real scenes (e.g., cool coastal/outdoor multi-instance scene vs. warm urban multi-scale scene), rich multi-scale multi-instance compositions, or genuine progressive representation states. | Recoloring one single-subject photograph and treating it as sufficient evidence diversity. |
| **`T26-03` Modality Separation (`L2`)** | Task identity must survive **Two-Meter Label-Off Inspection** at `177 mm` print width: natural focal part retention for classification; `3–5` readable multi-scale object outlines (`short side ≥ 3.0 mm`, `0.60 pt` `#F28A00` or `#D94801` high-contrast publication orange/vermilion, `rx = 0`, zero fake confidence tags) for detection; and legible multi-class semantic region overlays (`18%–42%` class chroma over raw photo texture + `0.30–0.35 pt` pixel-derived boundaries placed **beneath** pruning darkening) for semantic segmentation. | Differentiating classification and semantic segmentation only by an almost invisible `5%–10%` single-hue tint or relying on a `1.5 mm` background speck. |
| **`T26-04` Sharp-Cornered Paradigm Locus (`L3`)** | Place **one** compact conceptual locus (`1–5` sharp-cornered `rx = 0` `0.7 pt` `#111111`/`#35434B` academic token/state/model surfaces + `≤ 8` short straight solid connectors `all_wire_ratio ≤ 0.45`, envelope `≤ 32%` of canvas area, zero pastel zone cards, zero rounded pills, zero boxed prose labels) that shows *what conceptual switch* drives the visual contrast without exposing Figure 3's internal layer-by-layer mechanics. | Shrinking Figure 3's multi-block pipeline into Page 1 or wrapping text labels in rounded UI pills. |
| **`T26-05` Controlled Correspondence** | Within every matched cutaway or comparison group, lock exact source crop coordinates, display lattice resolution, annotation provenance, and token/compute budget (`assert`-verified in `trace.py -> instance.json`). | Changing crops, budgets, or box-visibility rules selectively across compared conditions to exaggerate differences. |
| **`T26-06` Richness Quorum** | Internal-representation, compression, pruning, routing, and foundation-model Teasers must combine concrete visual evidence with observable transformation (`T27`), satisfying at least two of `L1` (Evidence/state diversity), `L2` (Heterogeneous modality readouts), and `L3` (Paradigm locus). | One repeated photo plus decorative geometric squares with no genuine modality or transformation story. |

### Two-Meter Perceptual Modality & Narrative Test (Mandatory Pre-Jury Self-Check)
Temporarily hide all `<text>` nodes at `177 mm` physical width (Label-Off Silhouette / blind preview). An independent reader must immediately distinguish at least **four of five** structural facts without reading a single word: (1) a dominant recognizable research protagonist (`≥ 1.6×` supporting panels), (2) a localized counterfactual contrast or progressive representation change, (3) tangible source-bound fragments/states entering a compact conceptual intervention, (4) heterogeneous downstream task/capability outputs (e.g., irregular focal fragment vs. unmasked multi-instance localization vs. complete dense semantic field), and (5) a clear left-to-right or old-vs-new visual reading path.

---

## 9. Narrative Teaser Composition & Anti-Image-Pile Rules (`T27-01..06` — Visual Story Over Tile Grids)

Maximizing raw photographic area by tiling `6–8` equal-sized masked photographs in an `M × N` matrix creates a **Section-4 Qualitative Comparison Table ("图片堆砌")**, not a Page-1 Teaser—even when multiple scenes are used. Conversely, replacing photographs with pastel boxes creates an AI flowchart. Follow *MAE* (`CVPR'22 Oral` Fig. 1), *ToMe* (`ICLR'23` Fig. 1), *Shape Space Spectra* (`SIGGRAPH'25 Best Paper` Fig. 1), *SAM 2* (`ICLR'25` Fig. 1), and *VGGT* (`CVPR'25 Best Paper` Fig. 1) by enforcing all six narrative composition rules:

| Rule | Requirement | Failure Pattern to Reject |
|---|---|---|
| **`T27-01` Visual Protagonist & Scale Hierarchy** | Establish an unmistakable first fixation through **asymmetric scale hierarchy**: anchor one large, unobstructed primary research object (`≥ 1.6×`—ideally `2.5×–3.5×`—the area of supporting outcome panels) so the reader sees the clean original phenomenon before inspecting selections or transformations. | Eight identically sized `42 × 36 mm` rectangles (`1.00×` scale ratio) competing equally for first fixation, with zero unmasked view of the original scene. |
| **`T27-02` Anti-Flat-Image-Grid Monotony (`T27-flat-image-grid-monotony`)** | Reject any Teaser dominated (`≥ 75%` of panel media) by `≥ 6` nearly uniform rectangular media tiles (`rows ≥ 2, cols ≥ 2`, `max/min area < 1.35`, size deviation `≤ 12%`, grid occupancy `≥ 80%`) lacking a `≥ 1.6×` visual protagonist or a connected transformational intervention locus. | A `2 × 4` or `2 × 3` brick wall of equal-sized darkened images across one or more scenes that belongs in Section 4 / Appendix rather than Page 1. |
| **`T27-03` Observable Narrative Transformation** | Organize the canvas along a clear causal story (`Original Object + Counterfactual Blind Spot` → `Core Paradigm Intervention` → `Heterogeneous Outcomes`), using material continuity—the reader should track specific visual details (a distant vehicle, a foreground part, a vegetation boundary) from input through patch tokens to task readouts. | Orthogonal `Scene × Task` comparison axes that show *what* masks look like without showing *why* or *how* the paper's core idea changes them. |
| **`T27-04` Tangible Source-Bound Fragments & Heterogeneous Readouts** | Credit genuine source-bound photo-patch strips and irregular transparent-background retained patch mosaics (`data-evidence-role="fragment"`) as first-class visual evidence alongside full panels (`min_visual_evidence_area_ratio ≥ 0.42`). Give each downstream capability a **distinct visual grammar** (e.g., paper-white-faded `#FFFFFF` `0.80` counterfactual zoom strips; irregular transparent-gap patch silhouettes; clean **unmasked** multi-instance detection views; clean **unmasked** complete semantic fields) rather than repeating heavy black `0.66` masks across every panel. | Repeating the exact same dark-gray blockwise overlay across `6–8` rectangular panels so the entire figure looks like dark gray patchwork from two meters away. |
| **`T27-05` Mechanical / Geometric Intervention Gesture** | Express the paper's core switch through **functional geometry** (`≤ 5` sharp `rx = 0` surfaces in `1` locus, `≤ 32%` area)—such as physically seating one active control token into a mechanical notch of a shared model surface while inactive alternatives remain raised and detached, or tapering a merging funnel—paired with `≤ 8` short straight solid arrows/correspondence leaders (zero elbows, zero dashed buses). | Either omitting the paper's core concept completely (`0` surfaces) OR drawing a `10`-box rounded pastel pipeline with dropdowns, `✓` badges, and circuit-board wires. |
| **`T27-06` Caption-Light Causal Ownership** | Distinguish active execution paths (solid directional arrows) from alternative conditional configurations (thin correspondence leaders without arrowheads) so a multi-task fan-out never falsely implies simultaneous multi-register execution in a single forward pass. | Fanning three identical bold arrows out of one active single-task forward pass as if one pass simultaneously ran all three task heads. |
