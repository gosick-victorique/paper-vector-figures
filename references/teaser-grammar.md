# Top-Venue Teaser Figure Grammar (`Figure 1` — Problem Pain Point + Core Idea Contrast)

Distilled from a cross-venue empirical survey of **27 caption-verified `Figure 1` Teasers + 10 original author Teaser vector PDFs** across CVPR, ICCV, ECCV, SIGGRAPH, NeurIPS, ICML, ICLR, RSS, and CoRL (see [original-anchors/index.json](original-anchors/index.json) and the problem-indexed Teaser boards `teaser-board-a..d.png` in `references/original-anchors/boards/`).

> **Governing Principle (`v0.29.0`):** *Figure 1 reveals the **Problem Pain Point** (why existing approaches break, conflict, or waste capacity) and the **Core Idea Contrast** (what single conceptual shift resolves it)—**never** the paper's neural/system architecture (`Figure 2/3`) and **never** a Section-4 qualitative results gallery or benchmark dashboard.*
> **Anti-Architecture, Anti-Results-Gallery & Anti-Poster Rule:** *Do not draw encoders, decoders, backbones, LoRA/adapters, layer stacks, loss heads, or internal pipelines in Figure 1, and do not showcase downstream multi-task qualitative outputs (e.g., Classification / Detection / Segmentation result walls or `Ours vs. Method A/B/C` output grids). Never draw rounded app thumbnails, repeated KPI stat headers, pastel Bento cards, UI pills, fake straight-line polygons, rebus icon puzzles, or axis-less floating progress bars.*

---

## 1. Three-Way Responsibility Contract (Why a Teaser Is Neither a Method Architecture Nor a Qualitative Results Section)

Every flagship paper splits its visual storytelling cleanly across three orthogonal roles. Mixing them produces cluttered, redundant Page-1 figures:

| Dimension | `Figure 1` — Teaser (`problem_idea_teaser`, DEFAULT) | `Figure 2/3` — Method Overview (`method_overview`) | `Section 4` — Experiments (Qualitative & Quantitative) |
|---|---|---|---|
| **Reader's primary question** | *What is the core pain point of existing approaches, and what single conceptual shift solves it?* | *How is the model/algorithm architected and how does each step execute?* | *How much better are the empirical numbers and visual outputs across benchmarks?* |
| **Target comprehension time** | **3–5 seconds** (`three_second_proxy` hook) | **15–45 seconds** (full causal trace) | Detailed per-benchmark / per-case inspection |
| **Primary cognitive verb** | **Contrast / Diagnose / Grasp the Idea** | **Follow / Trace / Reconstruct** | **Verify / Compare Outputs & Curves** |
| **Visual protagonist** | **Pain Point (Old Paradigm failure/limitation)** directly paired with **Core Idea (New Paradigm shift)** on the same controlled problem instance | Evolving research objects, backbone/module scopes, operators, and state handoffs | Multi-baseline qualitative output panels, ablation grids, scaling & tradeoff curves |
| **Spatial organization** | Side-by-side or top-vs-bottom `Existing Paradigm vs. Core Idea` contrast on shared baseline / geometry / state / timeline | Progressive state contraction, scope sleeves, socketed backbones, visual algebra, or process spines | Multi-scene `Method × Case` visual tables and multi-subplot coordinate charts |
| **Visible routing wires** | **Minimal (`0–6` short transitions; `all_wire_ratio ≤ 0.40`; `0` dashed orthogonal buses)** | Bounded by Six-Level Connector Economy (`all_wire_ratio ≤ 0.85–1.40`) | Axes & grids only |
| **Canvas equations** | **`0` (strictly forbidden)** | `0` preferred (`pictorial_method_overview`), atomic symbols only if indispensable | Axis/legend notation only |
| **Must strictly omit** | **Method architecture modules** (backbones, encoders/decoders, LoRA/adapters, layer stacks, recovery/training loops, loss heads), **downstream qualitative output galleries** (`Cls/Det/Seg` result grids, multi-baseline output showcases), multi-chart benchmark tables | Marketing badges (`❌/✅`), decoupled hero slogans, unverified claims | Redundant pipeline boxes |

### Critical Distinction: Pain-Point Diagnosis vs. Qualitative Results Showcase
- **Allowed (Problem Diagnosis):** Showing *why* the status quo fails on **one controlled problem instance** (e.g., *Registers ViT* showing high-norm artifact spikes disappearing on the same attention map, or *Diffusion Policy* showing unimodal regression averaging into an obstacle while a multimodal policy bifurcates cleanly around it). Here the visual proves **the pain point and conceptual mechanism**, not final downstream benchmark quality.
- **Forbidden (`T29-qualitative-result-leakage`):** Displaying multi-task downstream task predictions (`Classification`, `Object Detection`, `Semantic Segmentation` result panels), multi-baseline `Ours vs. Baseline A/B/C` visual result rows, or `≥ 6` uniform photo tiles. Those belong in Section 4!

---

## 2. Empirical Anchor Observations & Six-Question Teaser Design Brief

- **Empirical observations from the 27-Teaser corpus & 10 author PDFs:** Measured Figure 1 aspect ratios span `0.78–4.90` with a median of **`2.23`** (`10 / 27` sit in `1.75–2.75` double-column banner proportions; single-column top-right teasers cluster in `0.78–1.49`). Strong conceptual & pain-point teasers (*Consistency Models*, *Diffusion Policy*, *FlashAttention-3*, *Registers ViT*, *Masked MDM*, *AlphaEdit*) rely on **`1–2` crisp stroke tiers**, pure `#FFFFFF` ground, and direct geometric/state contrast—requiring **zero** engineering architecture blocks and **zero** qualitative result galleries.
- **Scientific invariants:** Any displayed diagnostic number, distribution, or threshold must bind to an auditable primary-paper source (`data-evidence-id` -> `instance.json` ledger), with honest caption disclosure separating `observed` measurements from `illustrative` conceptual diagrams.

### Six-Question Teaser Design Brief (Complete Before Placing Any Element)
1. **The Problem Pain Point (痛点):** What specific assumption, bottleneck, conflict, or failure mode breaks existing methods?
2. **The Core Idea Shift (核心思想):** In one plain visual contrast, what conceptual change resolves that pain point (stated *without* naming neural layers or architecture modules)?
3. **Controlled Invariant:** What stays strictly identical across the `Existing Paradigm` view and the `Core Idea` view (same problem geometry, same token/compute budget, same timeline, same target manifold, or same diagnostic input)?
4. **Teaser Archetype (`P1–P4`) & Matched Anchors:** Which `P1–P4` archetype carries the contrast cleanly in 3–5 seconds, and which 2–3 anchors from `teaser-board-a..c.png` ([index.json](original-anchors/index.json)) match that visual move?
5. **Explicit Exclusion Check (防串台检查):** Confirm explicitly that (a) **zero** method architecture modules (backbones, encoders/decoders, adapters/LoRA, layer blocks, training loops) appear on canvas, and (b) **zero** Section-4 qualitative result galleries or multi-chart benchmark dashboards appear on canvas.
6. **Provenance Boundary:** Which visual elements are conceptual schematics (`illustrative`) vs. real diagnostic observations from the paper?

---

## 3. Four Problem-Pain-Point + Core-Idea-Contrast Archetypes (`P1–P4`)

| Archetype | Exemplar `Figure 1` Anchors | Core Spatial Grammar (Old Paradigm Pain Point ↔ Core Idea) | Best For |
|---|---|---|---|
| **P1. Status-Quo Failure vs. Conceptual Fix** | *Registers ViT* (ICLR'24 Oral), *Masked MDM* (ICML'25), *SparseVLM* (ICML'25 — single-case contrast) | One controlled input, sequence, or state shown under **Existing Paradigm** (visible failure: artifact spikes, blind spots, wasted compute, rigid order) directly beside **Core Idea** (clean, adaptive behavior) under the exact same budget | Pruning, attention/representation defects, adaptive inference, robustness, error modes |
| **P2. Paradigm Geometry / Dynamics Contrast** | *Consistency Models* (ICML'23 Oral), *Diffusion Policy* (RSS'23), *FlashAttention-3* (NeurIPS'24) | Two side-by-side or stacked geometric/temporal contrasts (curved slow path vs. direct jump; unimodal average collision vs. bimodal split; serial idle bubbles vs. overlapped execution) with **zero architecture blocks** and **no photo requirement** | Generative dynamics, RL/control, optimization, systems/hardware scheduling, algorithms |
| **P3. Conflicting Dilemma / Bottleneck → Unifying Shift** | *AlphaEdit* (ICLR'25 Outstanding), *Artificial Hivemind* (NeurIPS'25 Best Paper) | Left exposes an intrinsic conflict, distribution drift, or mode-collapse bottleneck (optionally using **`≤ 1` clean `mpl_bridge.py` diagnostic plot** when the pain point is purely statistical); Right shows the single conceptual shift that preserves the invariant | Editing/alignment tradeoffs, collapse/drift diagnosis, theoretical/statistical bottlenecks |
| **P4. Problem / Representation Reframing** | *Shape Space Spectra* (SIGGRAPH'25 — conceptual domain shift only), abstract formulation teasers | Left illustrates why the conventional problem formulation or representation space entangles/fragments the task; Right shows how reframing the representation/objective aligns structure directly—deferring implementation architecture to Figure 2/3 | New problem formulations, geometric/graph/symbolic representations, reasoning & planning paradigms |

### Profile Routing Rule (`v0.29.0`)
- **Default Routing (`problem_idea_teaser` — Problem Pain Point + Core Idea Contrast):** Whenever `figure_role == "teaser"`, **always default to `problem_idea_teaser`** (`P1–P4`).
  - **No method architecture modules** (`forbid_architecture_modules: true`, `max_concept_surfaces: 3`, `max_concept_area_ratio: 0.22`, `max_visible_connectors: 6`, `all_wire_ratio ≤ 0.40`).
  - **No qualitative results gallery** (`forbid_qualitative_results: true`, `flat_image_grid` enabled).
  - **No forced raster photo quota** (both pure-vector conceptual contrasts and focused 1–2 diagnostic media contrasts pass natively).
  - **Zero formulas** (`max_formula_expressions: 0`), `≤ 56` words, and at most **`1` optional diagnostic plot** (`max_coordinate_plots: 1`, never a multi-chart benchmark dashboard).
- **Explicit User Opt-In Only (Never Default):**
  - `pure_visual_teaser`: Use **only** if the user explicitly asks for a Page-1 visual capability / multi-task qualitative showcase (e.g., *VGGT*, *MegaSaM* style).
  - `empirical_hybrid_teaser` / `scientific_teaser`: Use **only** if the user explicitly asks for Page-1 multi-subplot benchmark curves/bars paired with visuals (e.g., *Depth Anything V2*, *VisionZip* style).

---

## 4. Physical Placement & Aspect-Ratio Contracts

Validate **both** physical column dimensions (`width_mm × height_mm`) and aspect ratio (`AR = width_mm / height_mm`) together against the target venue template:

| Placement Mode | Physical Width | Physical Height | Feasible `AR` | Recommended Archetypes |
|---|---:|---:|---:|---|
| `page1_single_top` (Single-column top-right) | `85 mm` | `55–85 mm` | `1.00–1.55` | Compact `P1` / `P2` stacked `Old vs. Ours` contrast |
| `page1_double_banner` (Double-column top banner) | `177 mm` | `60–90 mm` | `1.95–2.95` | Side-by-side `P1` / `P2` / `P3` / `P4` Pain-Point + Core-Idea contrast |
| `page1_wide_strip` (Ultra-compact full-width strip) | `177 mm` | `38–60 mm` | `2.95–4.65` | `P2` trajectory/timeline or single-row `P1` state contrast |

Typography on physical canvas: headers/panel titles `8.5–9.0 pt` (`500–600` weight), standard labels `7.8–8.2 pt` (`400–500`), secondary diagnostic subtitles `7.2–7.8 pt` (`400–500`), floor `6.5 pt`; bold (`≥ 700`) strictly `≤ 25%` of text nodes.

---

## 5. Open-Paper Editorial Micro-Copy (`E1–E3` — Caption-Free Page-1 Clarity)

Zero-prior readers encounter `Figure 1` **before** reading the manuscript or caption. Keep text calm, unboxed, directly on `#FFFFFF` paper, and bounded by the active profile budget:
- **`problem_idea_teaser` (DEFAULT):** `120–240` non-whitespace characters target (`300` hard max) and `≤ 44` words target (`56` hard max).
- **`pure_visual_teaser` (OPT-IN):** `≤ 48` words / `≤ 275` chars.
- **`empirical_hybrid_teaser` / `scientific_teaser` (OPT-IN):** `≤ 76` warn / `86` hard max words, `≤ 365` warn / `420` hard max chars.

Editorial micro-copy occupies **three structured slots**:

| Allowed Editorial Slot | Typography & Budget | Cognitive Job | Top-Venue Unboxed Exemplar |
|---|---|---|---|
| **`E1` Paradigm Anchor + Pain-Point / Idea Subtitle** | One `(a)/(b)` anchor per side (`600` weight, `8.5–9.0 pt`) + one `4–7`-word conceptual subtitle (`400` weight, `7.2–7.8 pt`, `#526375`) | Contrasts the old failure mechanism against the new conceptual principle directly | `(a) Prior paradigm` / `Unimodal average hits obstacle`<br>`(b) Our core idea` / `Multimodal field separates valid paths` |
| **`E2` Controlled Invariant / Contrast Header** | Optional `4–8`-word shared context header (`500` weight, `7.5–8.0 pt`) | Names what is held constant across both views so the contrast is fair | `Same compute budget: static vs. adaptive allocation` |
| **`E3` Plain-Language State & Callout Keys** | `1–4` words per key (`400–500` weight, `7.2–8.0 pt`) | Names observable failure cues or conceptual states without architecture jargon | `Artifact spikes`, `Idle bubble`, `Direct jump`, `Overlapped schedule` |

### Editorial Boundary vs. AI / Slide Over-Explanation
- **Allowed (`severity: 0`):** Direct unboxed phrases on `#FFFFFF` where every phrase serves one slot (`E1–E3`), contains `≤ 11` whitespace tokens, and never duplicates neighboring phrases.
- **Forbidden (`T-AI-02` / `teaser-over-explanation`):**
  1. Complete narrative sentences exceeding `10` words (`≥ 11` words) ending in a terminal period `.` (decimals like `53.7` and abbreviations like `vs.` or `et al.` are not sentence periods);
  2. Any single `<text>` node with `≥ 12` whitespace-separated words (`≥ 13` in `scientific_teaser`), or whole-figure copy exceeding the active profile ceiling;
  3. Tinted takeaway banners, rounded explanation callout boxes, speech bubbles, `!` hype slogans, or equations disguised as prose.

---

## 6. Teaser-Specific Anti-AI-Trace & Anti-Scope-Creep Taxonomy (`T-AI-01` .. `T-AI-12`)

| Code | Anti-Pattern / Cliché | Why It Fails Peer Review | Top-Venue Human Replacement |
|---|---|---|---|
| `T-AI-01` | **`❌ / ✅` or `✗ / ✓` verdict badge walls** | Tells the reader what to think with emoji instead of visual contrast | Clear visual failure vs. clean resolution on the same problem state |
| `T-AI-02` | **Exclamation hype (`Collapse!`, `SOTA!`) or `>10`-word prose** | Promotional copywriting or boxed slide paragraphs undermine credibility | Calm `E1–E3` unboxed phrases (`4–8` words) |
| `T-AI-03` | **Stock clip-art (robots, gears, bulbs, targets, avatars)** | Generic icons carry zero information about the scientific problem | Domain geometry, trajectories, state transitions, or diagnostic views |
| `T-AI-04` | **Pastel Bento dashboard / KPI metric cards** | Wraps every contrast in tinted rounded UI boxes | Open `#FFFFFF` paper, shared baselines, crisp whitespace |
| `T-AI-05` | **Method architecture in Figure 1 (encoders, backbones, LoRA, layer stacks, multi-block pipelines)** | Answers *how the system is wired* before the reader cares *why*, and duplicates Figure 2/3 | Contrast the **pain point** and **core conceptual shift**; move all architecture blocks to Figure 2/3 |
| `T-AI-06` | **Qualitative results gallery in Figure 1 (`Cls/Det/Seg` outputs, `Ours vs. A/B/C` photo walls)** | Turns Page 1 into Section 4 Experiments without explaining the core idea | Use at most 1–2 focused diagnostic views to reveal the pain point; move output galleries to Section 4 |
| `T-AI-07` | **Multi-chart benchmark / radar soup** | Premature experimental overload obscures the opening thesis | At most `1` clean diagnostic plot if the pain point is statistical; move full benchmarks to Experiments |
| `T-AI-08` | **Fabricated heatmaps / fake baseline failures** | Scientific integrity violation if presented as measured model output | Use real diagnostic measurements or clean conceptual illustrations explicitly disclosed in caption |
| `T-AI-09` | **Equations or Greek parameter assignments (`α = 0`, `ρ = 0.5`)** | Turns Page 1 into notation decoding (`notation_dependency`) | Plain conceptual labels + geometric/visual differences |
| `T-AI-10` | **Cloned barcode strips & uniform box monotony** | Programmatic template repetition (`synthetic_object_repetition`) | Recognizable domain structures, real trajectories, or registered diagnostic views |
| `T-AI-11` | **Traffic-light red/green good-vs-bad coloring** | Crude editorial judgment and inaccessible under color-vision deficiency | Restrained publication roles (`paper-default.json` muted slate for status quo vs. primary navy/teal/amber accent for core shift) |
| `T-AI-12` | **Uncontrolled comparison (mismatched scenario/budget)** | Difference could stem from an unfair example rather than the core idea | Lock exact scenario, geometry, crop, or budget across Old Paradigm vs. Core Idea |

---

## 7. Hard Boundary Rules (`T29-01..04` & `T24-01..05`)

Enforced deterministically in both [check_svg.py](../scripts/check_svg.py) and [figure-checks.js](../workbench/figure-checks.js) under `problem_idea_teaser`:

1. **`T29-01` Zero Method Architecture Leakage (`T29-architecture-leakage`, `forbid_architecture_modules: true`):** Never include neural/engineering architecture module labels (e.g., `Image Encoder`, `Mask Decoder`, `Shared frozen ViT`, `LoRA`, `Adapter`, `Backbone`, `Transformer Block/Layer`, `Cross-Attention`, `MLP Head`, `Detection/Segmentation Head`, `Token Recovery`, `Loss Function`, `Training Loop`, `编码器/解码器/主干网络/微调模块/损失函数`) or method-architecture primitives (`tapered_block`, `scope_sleeve`, `module_box`) in Figure 1.
2. **`T29-02` Zero Qualitative Results Gallery Leakage (`T29-qualitative-result-leakage`, `forbid_qualitative_results: true` + `T27-flat-image-grid-monotony`):** Never turn Figure 1 into a qualitative results showcase (no `Qualitative Results / Visual Comparison / Downstream Results` galleries, no multi-task `Classification + Detection + Segmentation` output fan-outs alongside result images, and no `≥ 6` uniform photo tile matrices).
3. **`T29-03` Domain-Native Visuals Without Forced Photo Quotas:** Never require a raster photo area floor in `problem_idea_teaser`. Conceptual geometry, trajectories, schedules, state transitions, graphs, and focused diagnostic media are all valid first-class Teaser visuals. Keep `0` coordinate plots by default, or `≤ 1` clean `mpl_bridge.py` diagnostic plot only when the pain point itself is inherently statistical (`max_coordinate_plots: 1`).
4. **`T29-04` Ultra-Restrained Conceptual Surface & Connector Economy:** Keep abstract conceptual markers to `≤ 3` sharp-cornered (`rx = 0`) surfaces occupying `≤ 22%` of canvas area (`max_concept_surfaces: 3`, `max_concept_area_ratio: 0.22`), with `≤ 6` short connectors (`all_wire_ratio ≤ 0.40`, `0` dashed orthogonal wires).
5. **`T24-01..05` Second-Order Publication Craft:** Whenever real media, masks, or a single diagnostic plot are used: sharp `0 px` media corners (`max_rounded_media_clips: 0`), no cloned borderless SaaS KPI headers (`max_cloned_kpi_headers: 0`), pixel-true `≥ 36`-turn contours (`max_coarse_mask_polygons: 0`), authentic axis spines/ticks rather than axis-less floating progress bars (`max_axisless_bar_charts: 0`), and zero miniature rebus icon puzzles.

### Two-Meter Label-Off Self-Check (Mandatory Before Jury)
Temporarily hide all `<text>` nodes at target print width (`177 mm` or `85 mm`). An independent reader must immediately recognize without reading a single word:
1. **Where the problem pain point / failure occurs** under the existing paradigm;
2. **What stays controlled** across both views;
3. **What single conceptual shift** distinguishes our core idea from the status quo;
4. **Zero impression** of either a neural-network block diagram or a Section-4 qualitative results table.

---

## 8. Explicit Opt-In Profiles (Only When Explicitly Requested by the User)

- **`pure_visual_teaser` (Opt-in visual capability showcase):** Only when the user explicitly requests a pure-visual capability / media showcase on Page 1 (zero coordinate charts `max_coordinate_plots: 0`, visible visual evidence `≥ 42%`, anti-flat-image-grid `T27-flat-image-grid-monotony`).
- **`empirical_hybrid_teaser` / `scientific_teaser` (Opt-in hybrid benchmark teaser):** Only when the user explicitly requests Page-1 quantitative plots paired with visual evidence (`mpl_bridge.py` subplots with `0.6 pt` `#111111` L-spines and outward ticks, `phenomenon_area_ratio ≥ 0.55`).
