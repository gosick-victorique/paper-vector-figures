"""Step-0 Domain Peer Teaser Discovery, Filtering & Local Anchor Archival (`v0.31.0`).

Before designing Figure 1 (Teaser), survey 4-6 authentic Figure 1 Teasers from the target
paper's exact research sub-domain (prioritizing peer papers cited in the manuscript's own
Introduction / Related Work + arXiv HTML retrieval, with automatic archival into
`references/domain-anchors/<domain>/` and seamless offline fallback).

Outputs in `--out <survey_dir>`:
  - `domain_peer_teasers.png`: 2-column study board (venue, arXiv ID, Figure 1, caption)
    for design calibration and `blind_visual_reader`.
  - `turing_domain_peers.png`: Zero-rubric, unannotated pure human Figure 1 reference board
    for `adversarial_turing_critic`.
  - `domain_survey.json`: Detected domain, recommended Teaser profile, peer summaries,
    required external context actors, black-box boundary guidance, and candidate Section-3/4
    internal method terms for `teaser_quarantine.forbidden_terms`.
"""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor, as_completed
import io
import json
import mimetypes
from pathlib import Path
import re
import subprocess
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
DOMAIN_ANCHORS_ROOT = REPO_ROOT / "references" / "domain-anchors"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
STRICT_FIG1_RE = re.compile(r"^\s*(?:Figure|Fig\.?)\s*1(?![0-9])\b", re.I)

# Reject multi-baseline qualitative table walls (e.g. >=5 named baseline columns in Fig. 1)
QUALITATIVE_TABLE_WALL_RE = re.compile(
    r"(?i)\b(?:table\s*1|qualitative\s+comparison\s+across\s+\d+\s+baselines)\b"
)

DOMAIN_SPECS: dict[str, dict] = {
    "security_defense": {
        "title": "AI Security, Proactive Protection, Watermarking & Robustness",
        "recommended_profile": "domain_blackbox_contrast_teaser",
        "alternative_profile": "problem_motivation_teaser",
        "keywords": [
            "adversarial", "immunization", "protection", "malicious editing", "watermark",
            "poison", "backdoor", "attack", "defense", "purification", "dreambooth",
            "主动防御", "对抗扰动", "免疫保护", "恶意编辑", "篡改", "攻击者", "净化", "水印",
        ],
        "narrative_guidance": (
            "Choose ONE cohesive story: either (A) End-to-End Threat & Black-Box Defense Contrast "
            "(Original Image + Explicit Malicious Prompt -> Unprotected / Prior Defense broken after real-world "
            "channel transformations vs. Sealed Black-Box Defense disrupting malicious output), OR "
            "(B) Pure Phenomenon Collapse Diagnosis (1 crisp empirical degradation curve aligned with concrete "
            "failure outputs). NEVER open the defense black box to expose Section 3/4 internal math or feature spaces."
        ),
        "required_context_actors": [
            "Target asset / original input (e.g. user portrait or artwork)",
            "Explicit adversary goal / editing prompt or threat channel (e.g. social-media crop/shift + JPEG)",
            "Malicious generator/editor role (as external black box) + unmistakable attack-succeeded vs. disrupted outcomes",
        ],
        "black_box_boundary": (
            "Represent any defense/protection strictly as a sealed external black-box role (e.g. shield/lock label) "
            "or output row. Keep 100% of internal mathematical spaces (spheres, Jacobians, phase grids, surrogates, "
            "losses, EOT loops, encoders/UNets) in Figure 2/3."
        ),
    },
    "phenomenon_pathology": {
        "title": "Empirical Phenomenon Discovery, Shift Aliasing & Representation Pathology",
        "recommended_profile": "problem_motivation_teaser",
        "alternative_profile": "domain_blackbox_contrast_teaser",
        "keywords": [
            "phenomenon", "pathology", "massive activations", "attention sink", "collapse",
            "shortcut", "grokking", "shift-invariant", "aliasing", "anisotropy", "drift",
            "反直觉现象", "坍缩", "漂移", "混叠", "激活尖峰", "病理",
        ],
        "narrative_guidance": (
            "Commit 100% of the canvas to ONE undeniable empirical discovery (1 clean coordinate plot or "
            "controlled same-input state progression on open #FFFFFF paper). Omit all method boxes and pipelines."
        ),
        "required_context_actors": [
            "Controlled input / perturbation axis (e.g. pixel shift 0..8 px, token position, recursion step)",
            "Directly readable failure / anomaly curve or registered visual artifact strip",
        ],
        "black_box_boundary": (
            "Default to zero 'Ours' on Page 1 (pure phenomenon discovery), or at most one stabilized black-box "
            "reference curve (like Zhang ICML'19 Fig. 1) with zero internal operator diagrams."
        ),
    },
    "diffusion_editing_gen": {
        "title": "Diffusion Image Editing, Conditional Synthesis & Generative Modeling",
        "recommended_profile": "pure_visual_teaser",
        "alternative_profile": "domain_blackbox_contrast_teaser",
        "keywords": [
            "image editing", "text-to-image", "conditional generation", "inpainting",
            "autoregressive generation", "style transfer", "diffusion synthesis",
            "图像编辑", "文生图", "条件生成", "风格迁移",
        ],
        "narrative_guidance": (
            "Dedicate >=70% of the canvas to crisp Input Condition / Prompt -> Generated Visual Outcomes "
            "with clear hero hierarchy. Omit all UNet/DiT/cross-attention architecture blocks."
        ),
        "required_context_actors": [
            "Source image or structural control condition + concise text instruction/prompt",
            "High-impact visual outputs across diverse edits/controls without uniform MxN table monotony",
        ],
        "black_box_boundary": "Zero internal diffusion/attention blocks, zero losses, zero training pipelines in Figure 1.",
    },
    "vision_3d_multimodal": {
        "title": "Vision, 3D Reconstruction & Multimodal Foundation Models",
        "recommended_profile": "domain_blackbox_contrast_teaser",
        "alternative_profile": "pure_visual_teaser",
        "keywords": [
            "3d reconstruction", "radiance field", "point cloud", "pointmap", "camera pose",
            "multimodal", "vlm", "visual token", "token pruning", "depth estimation",
            "三维重建", "点云", "多模态", "视觉Token", "深度估计",
        ],
        "narrative_guidance": (
            "Either pair same-input visual quality/redundancy diagnosis with 1 decisive efficiency/accuracy "
            "trade-off curve, or show unconstrained inputs fanning out to rich 3D/visual task outputs."
        ),
        "required_context_actors": [
            "Concrete visual scene / multi-view input",
            "Aligned visual output comparison or token-redundancy observation + optional Pareto sweet-spot",
        ],
        "black_box_boundary": "Never draw internal ViT/LLM layer stacks, adapters, or attention heads in Figure 1.",
    },
    "systems_adaptation": {
        "title": "Systems, Kernels, Efficient Inference & Parameter Adaptation",
        "recommended_profile": "domain_blackbox_contrast_teaser",
        "alternative_profile": "problem_motivation_teaser",
        "keywords": [
            "throughput", "latency", "kv cache", "memory fragmentation", "quantization",
            "cuda", "kernel", "speculative decoding", "serving", "low-rank", "fine-tuning",
            "吞吐量", "显存碎片", "量化", "算子", "推理加速", "微调",
        ],
        "narrative_guidance": (
            "Expose the structural hardware/memory bottleneck (idle bubbles, KV waste, precision drop) "
            "on the left, paired with either the black-box throughput/memory win curve or minimal schedule alignment."
        ),
        "required_context_actors": [
            "Concrete resource/schedule bottleneck breakdown (memory share, timeline stalls)",
            "Aligned quantitative throughput/memory scaling contrast under identical workload",
        ],
        "black_box_boundary": "Save full page-table/kernel register/block-loop diagrams for Figure 2/3.",
    },
}

EXCLUDED_SLUGS = {
    "advpaint_iclr25",  # Excluded: 4x8 multi-baseline qualitative photo-table wall
}


def _load_font(size: int, bold: bool = False):
    candidates = (
        ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf"]
        if bold
        else ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf"]
    )
    for fp in candidates:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def _fetch_bytes(url: str, timeout: int = 18) -> tuple[bytes, str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(), resp.geturl(), resp.headers.get("Content-Type", "")


def _strip_tags(html_fragment: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", html_fragment)
    for k, v in (("&nbsp;", " "), ("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&#160;", " ")):
        txt = txt.replace(k, v)
    return " ".join(txt.split())


def _save_compact_rgb(im: Image.Image, dst: Path, max_w: int = 1280) -> tuple[int, int]:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if im.mode == "RGBA":
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im).convert("RGB")
    else:
        im = im.convert("RGB")
    if im.width > max_w:
        nh = max(1, int(round(im.height * (max_w / im.width))))
        im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
    im.save(dst, format="PNG", optimize=True)
    return im.width, im.height


def detect_domain_and_peers_from_paper(paper_text: str) -> tuple[str, list[str], list[str], list[str]]:
    """Return (detected_domain, cited_arxiv_ids, cited_peer_titles, quarantine_candidates)."""
    # Split paper into Intro/Related (front) vs Method (Section 3/4)
    lines = paper_text.splitlines()
    intro_buf: list[str] = []
    method_headings: list[str] = []
    in_method = False
    for ln in lines:
        s = ln.strip()
        if re.match(r"^#{1,3}\s*(?:3|4|Method|Methodology|Approach|Proposed|方法|核心机制|理论分析|算法设计)\b", s, re.I):
            in_method = True
        elif re.match(r"^#{1,2}\s*(?:5|6|Experiment|Evaluation|实验|结论|Conclusion)\b", s, re.I):
            in_method = False
        if in_method and s.startswith("#"):
            clean_h = re.sub(r"^#+\s*(?:\d+(?:\.\d+)*\s*)?", "", s).strip()
            if clean_h:
                method_headings.append(clean_h)
        if not in_method and len("\n".join(intro_buf)) < 18000:
            intro_buf.append(ln)

    front_txt = "\n".join(intro_buf) if intro_buf else paper_text[:15000]
    low_front = front_txt.lower()

    best_dom = "phenomenon_pathology"
    best_score = -1
    for dkey, spec in DOMAIN_SPECS.items():
        sc = sum(low_front.count(kw.lower()) for kw in spec["keywords"])
        if sc > best_score:
            best_score = sc
            best_dom = dkey

    arxiv_ids = list(dict.fromkeys(re.findall(r"\b(\d{4}\.\d{4,5})(?:v\d+)?\b", paper_text)))[:10]

    # Match well-known landmark peer names mentioned in manuscript citations
    known_Title_Map = {
        "photoguard": "Raising the Cost of Malicious AI-Powered Image Editing",
        "glaze": "Glaze: Protecting Artists from Style Mimicry",
        "nightshade": "Nightshade: Prompt-Specific Poisoning Attacks",
        "anti-dreambooth": "Anti-DreamBooth",
        "antidreambooth": "Anti-DreamBooth",
        "editshield": "EditShield",
        "metacloak": "MetaCloak",
        "diffusionguard": "DiffusionGuard",
        "facelock": "Edit Away and My Face Will not Stay",
        "mist": "AdvDM",
        "tree-ring": "Tree-Ring Watermarks",
        "shift-invariant": "Making Convolutional Networks Shift-Invariant Again",
        "blurpool": "Making Convolutional Networks Shift-Invariant Again",
        "instructpix2pix": "InstructPix2Pix",
        "controlnet": "Adding Conditional Control to Text-to-Image Diffusion Models",
        "sdedit": "SDEdit",
    }
    peer_queries: list[str] = []
    low_all = paper_text.lower()
    for alias, qtitle in known_Title_Map.items():
        if alias in low_all and qtitle not in peer_queries:
            peer_queries.append(qtitle)

    # Extract English parenthetical or technical phrases from Method headings as quarantine candidates
    quarantine_cands: list[str] = []
    for mh in method_headings:
        for paren in re.findall(r"\(([A-Za-z][A-Za-z0-9\-\s/]{3,40})\)", mh):
            quarantine_cands.append(paren.strip())
        en_words = re.findall(r"[A-Za-z][A-Za-z0-9\-]+(?:\s+[A-Za-z][A-Za-z0-9\-]+){1,4}", mh)
        for ew in en_words:
            if ew.lower() not in ("method", "overview", "analysis", "preliminaries", "problem formulation"):
                quarantine_cands.append(ew.strip())
    quarantine_cands = list(dict.fromkeys(quarantine_cands))[:18]

    return best_dom, arxiv_ids, peer_queries[:8], quarantine_cands


def _resolve_arxiv_queries(queries: list[str]) -> list[dict]:
    found: list[dict] = []
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for q in queries:
        try:
            url = "http://export.arxiv.org/api/query?search_query=" + urllib.parse.quote(f'ti:"{q}"') + "&max_results=1"
            raw, _, _ = _fetch_bytes(url, timeout=8)
            root = ET.fromstring(raw.decode("utf-8"))
            entries = root.findall("a:entry", ns)
            if entries:
                e0 = entries[0]
                aid = e0.find("a:id", ns).text.split("/abs/")[-1].split("v")[0]
                title = " ".join(e0.find("a:title", ns).text.split())
                slug = re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")[:28] + f"_{aid.replace('.', '')}"
                found.append({"slug": slug, "arxiv": aid, "venue": "arXiv Peer", "short": q[:26], "title": title})
        except Exception:
            continue
    return found


def _extract_fig1_from_html(html_text: str) -> tuple[str, str, list[tuple[str, str]], str] | None:
    t_m = re.search(r'<h1[^>]*class="[^"]*ltx_title_document[^"]*"[^>]*>(.*?)</h1>', html_text, re.S | re.I)
    paper_title = re.sub(r"^Title:\s*", "", _strip_tags(t_m.group(1)) if t_m else "").strip()

    pos = 0
    while True:
        m = re.search(r"<figure\b([^>]*)>", html_text[pos:], re.I)
        if not m:
            return None
        start = pos + m.start()
        if "ltx_figure_panel" in m.group(1) or "ltx_table" in m.group(1):
            pos = pos + m.end()
            continue
        depth = 1
        scan = pos + m.end()
        end_pos = len(html_text)
        while depth > 0:
            n_open = re.search(r"<figure\b", html_text[scan:], re.I)
            n_close = re.search(r"</figure>", html_text[scan:], re.I)
            if not n_close:
                return None
            if n_open and n_open.start() < n_close.start():
                depth += 1
                scan += n_open.end()
            else:
                depth -= 1
                end_pos = scan + n_close.end()
                scan = end_pos

        fig_block = html_text[start:end_pos]
        caps = list(re.finditer(r"<figcaption\b[^>]*>(.*?)</figcaption>", fig_block, re.S | re.I))
        main_cap_txt = ""
        main_cap_span = None
        for cm in reversed(caps):
            ct = _strip_tags(cm.group(1))
            if STRICT_FIG1_RE.search(ct):
                main_cap_txt = ct
                main_cap_span = cm.span()
                break
        if main_cap_txt and not QUALITATIVE_TABLE_WALL_RE.search(main_cap_txt):
            assets: list[tuple[str, str]] = []
            for am in re.finditer(r"<(img|object)\b([^>]*)>", fig_block, re.I):
                tag = am.group(1).lower()
                attrs = am.group(2)
                sm = re.search(r'\b(?:src|data)=["\']([^"\']+)["\']', attrs, re.I)
                if sm and not sm.group(1).startswith("data:") and "icon" not in sm.group(1).lower():
                    assets.append((tag, sm.group(1).strip()))
            if assets:
                vis_html = fig_block[: main_cap_span[0]] + fig_block[main_cap_span[1] :] if main_cap_span else fig_block
                return paper_title, vis_html, assets, main_cap_txt
        pos = end_pos


def _fetch_live_single_fig1(spec: dict, dst_png: Path) -> dict | None:
    aid = spec["arxiv"]
    for host in (f"https://arxiv.org/html/{aid}", f"https://ar5iv.labs.arxiv.org/html/{aid}"):
        try:
            raw_html, final_url, _ = _fetch_bytes(host, timeout=16)
            html_s = raw_html.decode("utf-8", "ignore")
            bm = re.search(r'<base\b[^>]*?\bhref=["\']([^"\']+)["\']', html_s, re.I)
            base_url = urllib.parse.urljoin(final_url, bm.group(1).strip()) if bm else final_url
            ext = _extract_fig1_from_html(html_s)
            if not ext:
                continue
            title, _, assets, caption = ext
            if len(assets) == 1 and assets[0][0] == "img" and not assets[0][1].lower().endswith(".svg"):
                ibytes, _, _ = _fetch_bytes(urllib.parse.urljoin(base_url, assets[0][1]), timeout=16)
                im = Image.open(io.BytesIO(ibytes)).convert("RGBA")
                w, h = _save_compact_rgb(im, dst_png)
                return {
                    "slug": spec["slug"],
                    "arxiv": aid,
                    "venue": spec.get("venue", "Top-Venue / arXiv"),
                    "short": spec.get("short") or (title.split(":")[0][:28] if title else aid),
                    "title": title or spec.get("title", aid),
                    "caption": caption,
                    "rel_png": dst_png.name,
                    "width_px": w,
                    "height_px": h,
                }
        except Exception:
            continue
    return None


def load_domain_index() -> dict:
    idx_path = DOMAIN_ANCHORS_ROOT / "index.json"
    if idx_path.exists():
        return json.loads(idx_path.read_text(encoding="utf-8"))
    return {"schema_version": 1, "domains": {}}


def save_domain_index(idx: dict) -> None:
    DOMAIN_ANCHORS_ROOT.mkdir(parents=True, exist_ok=True)
    (DOMAIN_ANCHORS_ROOT / "index.json").write_text(json.dumps(idx, indent=2, ensure_ascii=False), encoding="utf-8")


def seed_from_corpus(manifest_path: Path) -> None:
    """Populate `references/domain-anchors/<domain>/` from a verified corpus manifest (filtering out excluded walls)."""
    items = json.loads(manifest_path.read_text(encoding="utf-8"))
    idx = {"schema_version": 1, "domains": {}}
    total = 0
    for dkey, dspec in DOMAIN_SPECS.items():
        ddir = DOMAIN_ANCHORS_ROOT / dkey
        fdir = ddir / "figures"
        fdir.mkdir(parents=True, exist_ok=True)
        entries = []
        for it in items:
            if not it.get("ok") or it.get("category") != dkey or it["slug"] in EXCLUDED_SLUGS:
                continue
            if not STRICT_FIG1_RE.search(it.get("caption", "")):
                continue
            src_png = Path(it["png_path"])
            if not src_png.exists():
                continue
            dst_png = fdir / f"{it['slug']}.png"
            im = Image.open(src_png)
            w, h = _save_compact_rgb(im, dst_png, max_w=1280)
            entries.append({
                "slug": it["slug"],
                "arxiv": it["arxiv"],
                "venue": it["venue"],
                "short": it["short"],
                "title": it.get("title", it["short"]),
                "caption": it["caption"],
                "rel_png": f"figures/{dst_png.name}",
                "width_px": w,
                "height_px": h,
            })
            total += 1
        (ddir / "manifest.json").write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
        idx["domains"][dkey] = {
            "title": dspec["title"],
            "recommended_profile": dspec["recommended_profile"],
            "count": len(entries),
            "manifest": f"{dkey}/manifest.json",
        }
    save_domain_index(idx)
    print(f"Seeded {total} verified domain Figure 1 anchors across {len(DOMAIN_SPECS)} domains into {DOMAIN_ANCHORS_ROOT}")


def render_peer_boards(domain: str, peers: list[tuple[dict, Path]], out_dir: Path) -> tuple[Path, Path]:
    """Render both `domain_peer_teasers.png` (annotated) and `turing_domain_peers.png` (zero-rubric pure human board)."""
    import textwrap

    out_dir.mkdir(parents=True, exist_ok=True)
    f_title = _load_font(24, bold=True)
    f_hdr = _load_font(16, bold=True)
    f_cap = _load_font(13, bold=False)

    cols = 2
    rows = max(1, (len(peers) + cols - 1) // cols)

    # 1. Study board (for designer & blind_visual_reader)
    cw, ch = 840, 500
    pad, gap, top_h = 24, 20, 58
    bw = pad * 2 + cols * cw + (cols - 1) * gap
    bh = top_h + rows * ch + (rows - 1) * gap + pad
    study = Image.new("RGB", (bw, bh), (246, 248, 251))
    ds = ImageDraw.Draw(study)
    ds.text((pad, 16), f"Domain Peer Figure 1 Anchors — {DOMAIN_SPECS[domain]['title']}", fill=(22, 32, 46), font=f_title)

    # 2. Pure unannotated human reference board (for zero-rubric adversarial_turing_critic)
    tcw, tch = 820, 440
    tbw = pad * 2 + cols * tcw + (cols - 1) * gap
    tbh = pad * 2 + rows * tch + (rows - 1) * gap
    turing = Image.new("RGB", (tbw, tbh), (255, 255, 255))
    dt = ImageDraw.Draw(turing)

    for idx, (meta, png_p) in enumerate(peers):
        r, c = divmod(idx, cols)
        im = Image.open(png_p).convert("RGB")

        # Study card
        x0 = pad + c * (cw + gap)
        y0 = top_h + r * (ch + gap)
        ds.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(255, 255, 255), outline=(210, 218, 228), width=2)
        ds.text((x0 + 14, y0 + 10), f"[{meta.get('venue', 'Peer')}] {meta['short']} — Fig. 1 (arXiv:{meta['arxiv']})"[:86], fill=(24, 38, 56), font=f_hdr)
        bx_w, bx_h = cw - 28, ch - 106
        sc = min(bx_w / max(1, im.width), bx_h / max(1, im.height))
        nw, nh = max(1, int(round(im.width * sc))), max(1, int(round(im.height * sc)))
        im_s = im.resize((nw, nh), Image.Resampling.LANCZOS)
        study.paste(im_s, (x0 + 14 + (bx_w - nw) // 2, y0 + 40 + (bx_h - nh) // 2))
        for li, ln in enumerate(textwrap.wrap(meta.get("caption", ""), width=108)[:2]):
            ds.text((x0 + 14, y0 + ch - 52 + li * 18), ln, fill=(75, 88, 104), font=f_cap)

        # Turing card (zero instructional text, only venue + Fig. 1 image)
        tx0 = pad + c * (tcw + gap)
        ty0 = pad + r * (tch + gap)
        dt.rectangle([tx0, ty0, tx0 + tcw, ty0 + tch], fill=(255, 255, 255), outline=(232, 236, 242), width=1)
        dt.text((tx0 + 12, ty0 + 8), f"{meta['short']} ({meta.get('venue', '')}) — Figure 1"[:76], fill=(60, 70, 82), font=f_cap)
        tbx_w, tbx_h = tcw - 24, tch - 40
        tsc = min(tbx_w / max(1, im.width), tbx_h / max(1, im.height))
        tnw, tnh = max(1, int(round(im.width * tsc))), max(1, int(round(im.height * tsc)))
        turing.paste(im.resize((tnw, tnh), Image.Resampling.LANCZOS), (tx0 + 12 + (tbx_w - tnw) // 2, ty0 + 30 + (tbx_h - tnh) // 2))

    study_path = out_dir / "domain_peer_teasers.png"
    turing_path = out_dir / "turing_domain_peers.png"
    study.save(study_path, optimize=True)
    turing.save(turing_path, optimize=True)
    return study_path, turing_path


def run_survey(
    *,
    paper_path: Path | None,
    domain: str,
    arxiv_ids: list[str],
    queries: list[str],
    limit: int,
    offline: bool,
    out_dir: Path,
) -> dict:
    paper_txt = paper_path.read_text(encoding="utf-8", errors="ignore") if paper_path and paper_path.exists() else ""
    auto_dom, cited_aids, cited_queries, quarantine_cands = (
        detect_domain_and_peers_from_paper(paper_txt) if paper_txt else ("phenomenon_pathology", [], [], [])
    )
    resolved_dom = auto_dom if domain == "auto" else domain
    if resolved_dom not in DOMAIN_SPECS:
        raise ValueError(f"Unknown domain {resolved_dom!r}; choose from {sorted(DOMAIN_SPECS)}")

    ddir = DOMAIN_ANCHORS_ROOT / resolved_dom
    fdir = ddir / "figures"
    fdir.mkdir(parents=True, exist_ok=True)
    mpath = ddir / "manifest.json"
    local_entries: list[dict] = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else []
    by_arxiv = {e["arxiv"]: e for e in local_entries}

    # Prioritize peers actually cited in the manuscript!
    all_aids = list(dict.fromkeys(arxiv_ids + cited_aids))
    all_queries = list(dict.fromkeys(queries + cited_queries))

    newly_archived = 0
    if not offline and (all_aids or all_queries):
        live_specs: list[dict] = []
        for aid in all_aids:
            if aid not in by_arxiv:
                live_specs.append({"slug": f"peer_{aid.replace('.', '')}", "arxiv": aid, "venue": "Cited Peer"})
        if all_queries:
            for qspec in _resolve_arxiv_queries(all_queries):
                if qspec["arxiv"] not in by_arxiv and all(s["arxiv"] != qspec["arxiv"] for s in live_specs):
                    live_specs.append(qspec)
        for sp in live_specs[:6]:
            dst_p = fdir / f"{sp['slug']}.png"
            entry = _fetch_live_single_fig1(sp, dst_p)
            if entry:
                entry["rel_png"] = f"figures/{dst_p.name}"
                local_entries.append(entry)
                by_arxiv[entry["arxiv"]] = entry
                newly_archived += 1

        if newly_archived > 0:
            mpath.write_text(json.dumps(local_entries, indent=2, ensure_ascii=False), encoding="utf-8")
            idx = load_domain_index()
            idx.setdefault("domains", {})[resolved_dom] = {
                "title": DOMAIN_SPECS[resolved_dom]["title"],
                "recommended_profile": DOMAIN_SPECS[resolved_dom]["recommended_profile"],
                "count": len(local_entries),
                "manifest": f"{resolved_dom}/manifest.json",
            }
            save_domain_index(idx)

    # Rank local_entries: manuscript-mentioned peers first, then distinguished top-venue anchors
    low_paper = paper_txt.lower()

    def _peer_priority(e: dict) -> tuple[int, int]:
        mentioned = int(
            bool(low_paper)
            and (
                e["short"].lower() in low_paper
                or e["arxiv"] in low_paper
                or e["slug"].split("_")[0].lower() in low_paper
            )
        )
        award = int(any(k in e.get("venue", "").lower() for k in ("best", "outstanding", "distinguished", "oral")))
        return (-mentioned, -award)

    ranked = sorted(
        [e for e in local_entries if (ddir / e["rel_png"]).exists() and e["slug"] not in EXCLUDED_SLUGS],
        key=_peer_priority,
    )[:limit]

    peer_pairs = [(e, ddir / e["rel_png"]) for e in ranked]
    study_board, turing_board = render_peer_boards(resolved_dom, peer_pairs, out_dir)

    dspec = DOMAIN_SPECS[resolved_dom]
    report = {
        "schema_version": 1,
        "paper": str(paper_path) if paper_path else None,
        "detected_domain": resolved_dom,
        "domain_title": dspec["title"],
        "recommended_teaser_profile": dspec["recommended_profile"],
        "alternative_teaser_profile": dspec["alternative_profile"],
        "newly_archived_count": newly_archived,
        "selected_peer_count": len(ranked),
        "study_board_png": str(study_board),
        "turing_peer_board_png": str(turing_board),
        "narrative_guidance": dspec["narrative_guidance"],
        "required_context_actors": dspec["required_context_actors"],
        "black_box_boundary": dspec["black_box_boundary"],
        "quarantine_template": {
            "note": "Populate instance.json['teaser_quarantine']['forbidden_terms'] with ALL Section-3/4 internal algorithm, math-space, decomposition, and module names so check_svg.py enforces zero internal mechanism leakage on Figure 1.",
            "auto_extracted_method_heading_candidates": quarantine_cands,
        },
        "peers": [
            {
                "slug": e["slug"],
                "short": e["short"],
                "venue": e.get("venue", ""),
                "arxiv": e["arxiv"],
                "manuscript_cited": bool(low_paper and (e["short"].lower() in low_paper or e["slug"].split("_")[0].lower() in low_paper)),
                "png_path": str(ddir / e["rel_png"]),
                "caption": e.get("caption", ""),
            }
            for e in ranked
        ],
    }
    out_json = out_dir / "domain_survey.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed-from", type=Path, default=None, help="Seed local references/domain-anchors/ from a verified corpus manifest.json")
    ap.add_argument("--paper", type=Path, default=None, help="Target paper markdown/LaTeX file to survey peer Figure 1 Teasers for")
    ap.add_argument("--domain", type=str, default="auto", choices=["auto", *DOMAIN_SPECS.keys()])
    ap.add_argument("--arxiv", nargs="*", default=[], help="Explicit peer arXiv IDs to fetch & archive")
    ap.add_argument("--queries", nargs="*", default=[], help="Explicit peer paper titles to search on arXiv & archive")
    ap.add_argument("--limit", type=int, default=6, help="Number of top-ranked domain peers to place on the contact board (default 6)")
    ap.add_argument("--offline", action="store_true", help="Use local references/domain-anchors/ only without network requests")
    ap.add_argument("--out", type=Path, default=None, help="Output directory for domain_peer_teasers.png, turing_domain_peers.png, and domain_survey.json")
    args = ap.parse_args()

    if args.seed_from:
        seed_from_corpus(args.seed_from)
        if not args.out:
            return

    if not args.out:
        ap.error("--out <survey_dir> is required when running a domain survey")

    rep = run_survey(
        paper_path=args.paper,
        domain=args.domain,
        arxiv_ids=list(args.arxiv),
        queries=list(args.queries),
        limit=args.limit,
        offline=args.offline,
        out_dir=args.out,
    )
    print(json.dumps({
        "detected_domain": rep["detected_domain"],
        "recommended_teaser_profile": rep["recommended_teaser_profile"],
        "newly_archived_count": rep["newly_archived_count"],
        "selected_peers": [p["short"] for p in rep["peers"]],
        "study_board_png": rep["study_board_png"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
