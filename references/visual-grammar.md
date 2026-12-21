# Top-Venue Visual Grammar & Object-Centric Composition

Distilled from a cross-venue empirical survey of **35 award-winning, oral, and flagship papers (68 original figures + 24 vector PDF streams)** across CVPR, ICCV, ECCV, SIGGRAPH, NeurIPS, ICML, ICLR, MLSys, RSS, and CoRL (see [original-anchors/index.json](original-anchors/index.json) and the four problem-indexed boards in `references/original-anchors/boards/`).

## Core Principle: Draw the Phenomenon Before Its Algebra (Zero-Formula & Low-AI-Trace First)

> **The Blind Mechanism Reconstruction & Anti-AI-Trace Test:** If all text and math labels are hidden, a top-venue figure does not merely preserve tidy boxes—it lets a first-time reader **reconstruct the research object, intervention, association handoff, and task outcome difference (`visual_self_sufficiency ≥ 80`)** while exhibiting **negligible programmatic/UI template residue (`ai_trace_score ≤ 25`)**. Keep formal equations in the paper text; show physical transformations and real media crops on the canvas.

Before placing any container or wire, answer the **6-Question Visual Design Brief**:
1. **Label-off story:** What remains visible if all text disappears?
2. **Dominant silhouette:** Which research object (token sequence, image/volume, matrix operand, shared core) owns the primary silhouette?
3. **Geometric claim:** Which physical variable (length, count, area, sleeve span, spatial occupancy, signed cell value) encodes the paper's main claim?
4. **Matched original moves:** Which 2–3 author anchors in [original-anchors/index.json](original-anchors/index.json) solve these exact visual sub-problems?
5. **Wirefree relations:** Which dependencies can be carried by adjacency, scope sleeves, sockets, brackets, or visual equations instead of routed lines?
6. **Data provenance:** Which marks are `observed` media, `model_output`, `computed_example` micro-traces, or `schematic` shapes?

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

### 2. Open White-Paper Hierarchy (Eliminate Invisible Bento & UI Pills)
Across *VGGT*, *ToMe*, *PyramidDrop*, *SAM 2*, and *SparseVLM Fig. 1*, **pure white paper (`#FFFFFF`, `75%–88%` of canvas) provides the primary spatial grouping through proximity, shared baselines, and whitespace**:
- **Open paper over background zone cards:** Do NOT wrap subfigures or explanatory zoom regions inside large pale pastel rectangles (`zone-b`, `zone-c`)—those create *Invisible Bento* widget cards. Color surfaces must perform a real scientific job (e.g., a tight `ScopeSleeve` showing which tokens share an attention block, or an encoder trapezoid).
- **Ban UI pill/capsule proliferation:** Do NOT wrap every variable, threshold, or pointer in its own rounded pill (`rx=4..8`). Show the actual cropped image patch, detail fragment, or bare minimalist label directly on white paper.
- **Eliminate 4-cell synthetic barcode strips:** Never represent 8–10 distinct image features with clones of `[||||]` colored bars when actual photographic patch crops (`ImagePatchChip`), recognizable detail contours (`SavedOffsetTile`), and task-specific visual outcomes (`TaskOutcomePhoto`: bounding box vs. fine mask) can carry concrete visual identity.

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
