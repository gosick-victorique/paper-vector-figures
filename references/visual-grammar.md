# Top-Venue Visual Grammar & Object-Centric Composition

Distilled from a cross-venue empirical survey of **35 award-winning, oral, and flagship papers (68 original figures + 24 vector PDF streams)** across CVPR, ICCV, ECCV, SIGGRAPH, NeurIPS, ICML, ICLR, MLSys, RSS, and CoRL (see [original-anchors/index.json](original-anchors/index.json) and the four problem-indexed boards in `references/original-anchors/boards/`).

## Core Principle (`v0.33.0`): Calm Algorithmic Spine + 1–2 Core Geometric Spotlights + Atomic Symbol Anchors (Zero Pictionary!)

> **Governing Method Overview Rule (`v0.33.0`):** A great `Figure 2/3` does **NOT** play wordless Pictionary (`Label-Off Silhouette` blind-guessing is retired!) by inventing 17 cryptic geometric doodles for every secondary scalar weight, hyperparameter, or clipping bound. Instead:
> 1. **Organize into 2–4 Calm Stage Containers (`(a)–(d)`):** Use subtle low-saturation stage backgrounds or crisp hairlines so stages read at a glance rather than scattering 17 loose widgets across white space with circuit-board wires.
> 2. **Spotlight ONLY the 1–2 True Core Geometric / Architectural Innovations:** Give generous visual stage area to the paper's central mathematical/structural insight (e.g., *The Grid* stride-phase anchoring and *The Sphere* tangential angular deflection vs. radial norm cancellation), while keeping secondary weights/schedules (`0.35/0.65`, candidate scale counts, step annealing) as clean compact labels or caption text.
> 3. **Anchor Directly to Manuscript Equations via Atomic Symbols:** Include exact atomic variable anchors from the paper's equations and pseudocode ($x, \delta_t, u_t, E_m, A_m, \theta_j, \mathcal{L}_{m,t}, g_{m,t}, \Pi_x, x^{\mathrm p}$) alongside visual diagrams—banning multi-line derivation walls while eliminating cryptic unlabeled shapes.
> 4. **Explicitly Separate Forward Loss Flow from Backward Gradient ($\nabla_\delta$) / Update Loops (`T32`):** Never let a forward feature arrow march straight from a scalar loss into an output RGB image! Distinguish **forward feature/loss evaluation** (solid arrows), **backward pixel-gradient ($\nabla_\delta \mathcal{L}$) & iterative perturbation update loops** (distinct accent/dashed feedback loop returning to $\delta_t \to \delta_{t+1}$), and **offline precomputation** (e.g., calibration matrix $A_m$ injected cleanly from an offline badge). Keep shared pipeline steps unified rather than splitting them asymmetrically across parallel branches.
> 5. **Present 2–3 Distinct Macro-Skeletons Upfront for User Selection:** Render 2–3 distinct structural layouts (`10 pt` page previews) for human selection first, then polish with `scientific_topology_auditor` + `adversarial_turing_critic` (`turing_ai_score ≤ 25`).

Before placing any container or wire, answer the **6-Question Method Topology & Spotlight Brief**:
1. **1–2 Core Spotlights vs. Secondary Details:** Which 1–2 geometric/architectural insights deserve enlarged visual diagrams, and which secondary hyperparameters should stay compact labels or move to the caption?
2. **Algorithmic Flow Types (`T32`):** Where does forward feature/loss evaluation end, where does backward gradient ($\nabla_\delta$) / parameter update begin, and which inputs are offline precomputations?
3. **Branch Symmetry:** Which pipeline steps are shared by *every* branch $m \in \mathcal{M}$, and where do branches genuinely differ (e.g., $A_m = I$ vs. $A_m = \Gamma^{1/2}$) or fuse (e.g., gradient RMS fusion)?
4. **Atomic Symbol Anchors:** Which exact manuscript variables ($x, \delta_t, u_t, \theta_j, A_m, g_t, x^{\mathrm p}$) anchor each stage to Section 3/4 and `Algorithm 1`?
5. **Macro-Skeleton Candidates (2–3 variants):** Which 2–3 macro-topologies best organize the method (e.g., *Skeleton A*: 4-stage horizontal zoned pipeline + bottom backward gradient loop; *Skeleton B*: compact top end-to-end optimization loop + bottom side-by-side zoomed core-mechanism spotlight cards; *Skeleton C*: unified single-branch mechanism + side multi-encoder fusion module)?
6. **Data Provenance:** Which marks are `observed` media, `computed_example` traces, or `schematic` geometry?

---

## Six Empirical Laws of Top-Conference Figures

### 1. Functional Silhouettes (Shape as a Verb)
Modules are not uniform text boxes; their outer contour signals what they *do* to data ([board-b-silhouettes-and-surfaces.png](original-anchors/boards/board-b-silhouettes-and-surfaces.png)):
- **Compression / Encoding / Projection:** Tapered trapezoid narrowing toward the latent side (*SAM 2* Fig. 3 `image encoder`; *pi0* Fig. 3 `ViT`; *MegaSaM* Fig. 9 bottleneck).
- **Decoding / Spatial Expansion:** Tapered trapezoid widening toward output (*TRELLIS* Fig. 2 `Dec.`).
- **Shared Multi-Stream Backbone:** One continuous wide bar spanning across multiple socketed input/output token groups (*pi0* Fig. 3 `pre-trained VLM`; *OpenVLA* Fig. 2 `Llama 2 7B`).
- **Operating Scope (Global vs. Local):** Continuous vs. segmented translucent sleeves wrapping the actual data tokens (*VGGT* CVPR'25 Best Paper Fig. 2: one tall soft-blue sleeve for `Global Attention` vs. three segmented amber sleeves for `Frame Attention`).
- **Restraint rule:** Reserve non-rectangular silhouettes for operations whose dimensionality or scope change matters; keep ordinary layers as clean borderless bars (*REPA* Fig. 1, *DUSt3R* Fig. 2).

#### Visual Verb Vocabulary (Consistent Shape-to-Operation Mapping)
Keep one consistent graphic idiom per semantic operation across the whole figure; let only the core innovation expose internal execution while secondary operations stay compact:

| Operation / Verb | Canonical Visual Form | `figurekit` Primitive |
|---|---|---|
| Multiple samples / long sequence | 2–3 slightly offset equal-ratio thumbnails; long sequences keep head + `…` + tail | `add_stacked_thumbnails(mode='stack' \| 'sequence')` |
| Encode / compress vs. decode / expand | Wide-to-narrow pale trapezoid into compact feature strip; mirror for decoding | `add_tapered_block` |
| Conditional control / gating | Inline switch contact along the path with dotted control signal entering from the side | `add_switch_gate` |
| Weighted sum vs. concatenation | **Weighted sum**: short source vectors → weight dots → `Σ` ring. **Concat**: color-coded segments joined end-to-end into one contiguous strip (must be unmistakable at a glance) | `add_weighted_sum` vs. `add_concat_vector` |
| Ranking vs. candidate selection | **Ranking**: monotonically varying short bars. **Filtering**: row of candidates with only selected item(s) highlighted in accent gold/orange | `add_ranked_selection(mode='ranked_bars' \| 'candidate_row')` |
| Local extraction / magnification | Fine frame on the source location with straight fine leaders directly to the enlarged detail | `add_zoom_inset` / `add_callout_frustum` |
| 1D signal / time-series continuity | Upper and lower curves sharing one time axis: framed input window on top, color-matched result segment on bottom | `add_paired_timeseries` |
| Temporal scope / step context | Optional narrow top strip: past/future pale gray, active window sky blue, focused step deep blue (omit when timeless) | `add_timeline_bar` |

### 2. Clear Luminous Pastel Blocks, Collinear Computation Semantics, & Micro-AI Ban-List (`v0.35.0`)
Across *SAM 2*, *ToMe*, *pi0*, *TRELLIS*, *VGGT*, *SAM-V*, and *REPA*, authentic human Illustrator figures achieve effortless clarity and zero programmatic "AI diagram" flavor through six craft rules:
- **Allow ordinary operators to look calm and ordinary — every geometry change must match a real computation change (*REPA / π0* law):** Never force every secondary operator into a bespoke decorative silhouette or UI feature card (`title on top + icon on left + misaligned formulas on right`). Reserve tapered trapezoids strictly for operations that genuinely contract/expand spatial or channel dimensions (never for dimension-preserving `RMS` normalization!). When a bottom panel `(b)` already expands a full 3D manifold, represent it in the top overview row via **strictly collinear per-branch strips with a minimal 2D geometric summary** (e.g., `[∠  ℒ₁,t]` / `[∠  ℒ₂,t]`), never a shrunken low-res glass marble duplicate.
- **Encode physical before-and-after state transitions across normalization & projection:** Show scale equalization (`Ψ`) by letting unequal-thickness gradient beams (`1.5–2.0 pt` vs. `0.5 pt`) pass through per-branch `Ψ` chips and **physically become equal-thickness beams (`0.8–0.95 pt`)** before straight-line convergence into `Σ → Ψ` (avoiding S-curve Beziers that show merging without equalization). Represent feasible-set / $L_\infty$ budget projection (`Π_x`) as an out-of-bounds hollow candidate `○` pulled perpendicularly onto a boundary solid dot `●` on a compact 2D feasible square (`[● ← ○]`) or 1D interval (`[−ε |──●| +ε ← ○]`), rather than a `HardTanh`-like coordinate crosshair plot.
- **Clear Luminous Pastels + Crisp Dark Charcoal Ink (`#1E242B`) + De-Overloaded Focal Red:** Pair high-luminance clear pastel surfaces (`#D7EBFC` Grid, `#D5F2E6` Sphere, `#FCE3D8` Update) with sharp dark charcoal ink (`#1E242B`) inside blocks. **Never overload red across 7 unrelated meanings**: use deep cool accents (`#235FA3`, `#177258`) for grid sampling, adaptive scaling, and patch selection, reserving warm coral-red (`#D44E34`) strictly for perturbation $\delta_t$, angular deflection $\theta_j$, focus hotspot $\chi_j$, and backward gradient/update flow.
- **Low-profile academic zoom pointers over PPT chat bubbles:** Draw parent-child spotlight panels `(a)/(b)` as single closed paths with **low, wide upward pointers** (`~3 mm` tall, `~9 mm` base, tight `1.0–1.2 mm` outer corner radius, `0.4–0.45 pt` subtle border, and bare bold colored `(a)/(b)` labels without colored pill backplates), routing top-row iterative feedback compactly along the top perimeter (*SAM 2*).
- **Six Human-Illustrator Mini-Component Laws (Eliminating AI Micro-Widget Tells):**
  1. **One pipeline node = one unified visual object (zero `[A → B]` micro-flowcharts inside a block):** Never wire 2–3 tiny thumbnails together with `2 mm` micro-arrows inside a `25 mm` overview block; fuse them into a single cohesive visual state (e.g., an overlapped Raw/JPEG image pair carrying the grid overlay directly).
  2. **Borderless editorial sparklines directly on pastel (zero box-in-box white inner sub-cards):** Inside a pastel operator block, never wrap mini-charts or bars inside bordered white sub-cards with 3-color dashed ghost extensions; draw clean duotone sparklines (e.g., scale-alignment bars or a `_/‾` piecewise-linear saturation curve) directly on the pastel surface separated at most by a whisper hairline.
  3. **Segmented borderless silhouettes over loose `45°` cabinet-projection boxes:** Represent neural encoders/projectors as **segmented borderless trapezoids sliced by crisp white knockout gaps with progressive tonal fills** (*SAM 2 / pi0 / VGGT*) + a subtle corner badge, never loose `45°` oblique wireframe boxes (`[田]—[目]`) rattling inside wrapper pills.
  4. **True `30°` 3-tone isometric cubes over flat-front `45°` oblique ears:** When a 3D tensor cube is earned, draw three isometric rhombus faces (`±28°–30°`) shaded in three clean tones rather than a flat 2D square with `45°` sheared top/right ears.
  5. **Asymmetric 3D vector geometry (break bilateral "Pokéball / cartoon-face" symmetry) & ban synthetic `3×3` `+`-cross heatmaps:** Tilt 3D sphere equators (`-12°..18°`) and place vector arrows asymmetrically (e.g., `11:30` vs. `2:30`) so upper dots + arc + equator never resemble eyes and a mouth at `10 pt` print scale; use real computed heatmaps instead of symmetric `3×3` Swiss-cross grids.
  6. **Cascaded multi-scale photo pyramids over concentric wire boxes:** Show multi-scale image operations as a 3-step overlapped stack of real domain crops stepping down in physical size (`1.25× → 1.0× → 0.75×`) with surface-matched borderless knockouts (`stroke="none"`), never concentric empty dashed squares around one image, and ban axisless staircase bars perched on T-stems over `90°` L-wires, backward Z-zigzag arrows under cubes, or 3-line narrow-margin word breaks (`Focus / map / χ_j`).
- **Ban UI pill/capsule proliferation & 4-cell synthetic barcode strips:** Never wrap bare weights (`0.35`, `0.65`) or operator labels on arrows in outlined colored pills, and never use cloned `[||||]` barcode strips in place of authentic photographic crops or 3D tensor blocks.

### 3. Six-Level Connector Economy (Eliminate Circuit-Board Routing)
Top-venue figures rarely look like EDA schematics because they reserve long routed lines strictly for true long-range architectural feedback/storage (*SAM 2* memory loop) and express local dependencies through layout ([board-a-quantity-and-scope.png](original-anchors/boards/board-a-quantity-and-scope.png), [board-c-visual-algebra-and-matrices.png](original-anchors/boards/board-c-visual-algebra-and-matrices.png)):
1. **In-place state change:** Show the same object contracting, frosting out, or acquiring a mask across aligned stages.
2. **Scope sleeve / socket contact:** Wrap interacting tokens inside one `ScopeSleeve` (*VGGT*) or socket token blocks directly into the backbone edge (*pi0*).
3. **Orthogonal axis alignment:** Place Query rows on the left edge and Key columns on the top edge of an interaction matrix (*Mamba-2* Fig. 3, *SparseVLM* Fig. 2) — zero wires needed between operands and matrix.
4. **Visual Algebra (`VisualEquation`):** Typeset `[Vector Strip A] − [Vector Strip B] = [Offset Strip C]` or `[Matrix QKᵀ] ∘ [Mask L] = [Matrix M]` along an optical centerline with unboxed math operators (`+`, `−`, `×`, `⊙`, `=`) instead of operator circles tethered by wires.
5. **Grouping brackets (`{` / `}`) & `1.5–3.5 mm` gutter micro-arrows (`→`):** Aggregate multi-branch fan-in/fan-out with one clean bracket (*pi0*, *SparseVLM*) and connect adjacent stages with short, straight muted-slate arrows (`#596573`).
6. **Explicit bus / closed port (last resort):** Only use a dedicated rail or port when an essential off-backbone record or memory feedback genuinely crosses non-adjacent stages.

#### Explicit Routing Craft (When Wires Are Earned)
When a figure genuinely needs explicit wires (shared-input branching, bidirectional exchange, or training/update loops), keep routing visually legible in both color and grayscale:
- **Prefer right-angle bends** (`scene.connect_orthogonal`) over arbitrary diagonal tangles; keep forward and return lines parallel and cleanly offset.
- **Shared inputs drawn once:** Branch from a **solid junction dot** (`scene.add_junction_dot` or `junction_start=True`); leave non-connecting wire crossings strictly **dot-free**.
- **Outer-perimeter feedback & grayscale redundancy:** Route training/update loops along the outer perimeter in long-dashed strokes (`feedback`), keep conditional control signals in short-dotted strokes (`control`), and terminate every arrowhead tip cleanly at the target boundary.

### 4. Quantity as Physical Geometry & Embedded Micro-Evidence
Never let five equal-sized boxes represent a shrinking or growing quantity ([board-a-quantity-and-scope.png](original-anchors/boards/board-a-quantity-and-scope.png)):
- **Physical sequence contraction:** When token count drops (`16 → 14 → 11 → 7` or `2144 → 160`), keep per-token pitch constant so the packed token column or composition bar **physically steps down in height/width** (*PyramidDrop* Fig. 2, *VisionZip* Fig. 3, *FastV* Fig. 5). Separate fixed spatial-address views (`4×4` image grid showing *where*) from packed compute sequences (showing *how many*).
- **In-cell numeric matrices (`AnnotatedMatrix`):** For small (`2×4` to `5×6`) selection/matching matrices, print rounded values (`.96`, `-.41`) directly inside cells with auto-contrasted text and outline the winning argmax cell (*SparseVLM* Fig. 2) so readers verify the mechanism by inspection instead of guessing heatmap shades.
- **Zero-baseline micro-charts:** Plot signed scores relative to a true zero baseline with an explicit cut line rather than min-max stretching negative scores into positive bars.

### 5. Authentic Media Identity & Frosted Interventions
Research objects should look like recognizable domain media across transformations ([board-d-media-identity-and-interventions.png](original-anchors/boards/board-d-media-identity-and-interventions.png)):
- **Natural photographic crops over clip-art cartoons:** Use a real natural image (with documented license/provenance) for vision inputs at legible physical size (`20–28 mm`), overlaid with crisp white hairline patch grids (*VGGT* Fig. 2). Disclose clearly in the caption whenever an `observed` photo provides spatial coordinates for a deterministic `computed_example` micro-trace rather than a live model forward pass.
- **Frosted-white translucent masks for pruning/masking:** Cover removed patches with a `75%–82%` translucent white veil while keeping surviving patches in vivid natural color (*SparseVLM* Fig. 1, *PyramidDrop* Fig. 2). Never use Gaussian blur or opaque black holes that destroy spatial context.

### 6. Intentional Spatial Rhythm (Nine Compositional Archetypes)
Do not force every paper into either a 3-column grid or a mandatory "top spine + giant bottom-left frustum". Select one primary archetype (and optionally one local secondary move):

| Archetype | Exemplar Anchors | Core Spatial Structure | Best For |
|---|---|---|---|
| **A1. Object Lifecycle** | *TRELLIS* Fig. 2, *ToMe* Fig. 4 | Recognizable subject reappears at each representation state; thin operator surfaces sit between states | Reconstruction, generation, representation learning |
| **A2. Progressive Contraction / Expansion** | *PyramidDrop* Fig. 2, *VisionZip* Fig. 3, *VAR* Fig. 2 | Physical height, length, or resolution steps down/up monotonically across stages | Token pruning, compression, multi-scale hierarchy |
| **A3. Scope as Geometry** | *VGGT* Fig. 2 | Enclosing pastel sleeves group subsets vs. full sets of aligned tokens | Global/local attention, grouped routing, MoE |
| **A4. Shared Core with Sockets** | *pi0* Fig. 3, *OpenVLA* Fig. 2 | Dominant central bar with multi-modal input/output sockets docking directly into top/bottom edges | Foundation VLMs, VLA, multi-task backbones |
| **A5. Visual Algebra** | *Mamba-2* Fig. 3, *SparseVLM* Fig. 2, *DeepSeek-V3* Fig. 7 | Aligned matrices, vector strips, and unboxed operators form a directly readable visual equation | Attention masks, stand-in matching, quantization, kernels |
| **A6. Recurrent Layered Spine** | *SAM 2* Fig. 3, *REPA* Fig. 1, *1000-Layer RL* | Calm stacked backbone or receding temporal echoes with one highlighted intervention loop/branch | Video memory, iterative refinement, deep residual scaling |
| **A7. Mechanism + Aligned Evidence** | *PyramidDrop* Fig. 2, *FastV* Fig. 5 | Compact mechanism paired directly beside data-driven quantitative bars or attention maps | Empirical motivation + method overview hybrids |
| **A8. Shared-Frame Spatial Correspondence** | *DUSt3R* Fig. 2, *MegaSaM* Fig. 9, *Shape Space Spectra* | Multiple views, frustums, or meshes registered into a shared geometric coordinate frame | 3D vision, SLAM, graphics, physical simulation |
| **A9. Continuous Process Spine + Auxiliary Rail** | Cross-disciplinary Nature / IEEE process diagrams | Left `~80%` continuous horizontal input→transform→output spine (parallel branches stacked and column-aligned; optional narrow top timeline `add_timeline_bar`); right `~20%` separated by a fine gray dashed divider (`add_auxiliary_divider`) for training, evaluation, or detail modules horizontally aligned with corresponding steps (omit rail when absent) | End-to-end engineering pipelines, control/signal systems, sensing-to-decision workflows |
