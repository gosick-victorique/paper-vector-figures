"""Aggregate independent figure reviews (2 isolated judges: blind_visual_reader + scientific_mechanism_auditor; legacy 2/4-judge compatible)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics

BLIND_PAIR_JUDGES = ('blind_visual_reader', 'scientific_mechanism_auditor')
DEFAULT_JUDGES = ('method_reviewer', 'visual_editor')
LEGACY_JUDGES = ('art_director', 'method_reviewer', 'production_editor', 'curious_reader')
DIMS = ('aesthetics', 'professionalism', 'method_explanation', 'richness')
LABELS = {'aesthetics': '美观', 'professionalism': '专业', 'method_explanation': '方法解释', 'richness': '丰富程度'}


def normalized_path(s) -> str:
    return str(s).replace('\\', '/').rstrip('/').casefold()


def _sha256_file(p: Path) -> str | None:
    if not p.exists():
        return None
    return hashlib.sha256(p.read_bytes()).hexdigest()


def evaluate_turing_gate(
    turing_report: dict | None,
    *,
    image_path: Path,
    max_turing_score: float = 25.0,
) -> tuple[bool, str | None]:
    """Independent zero-rubric adversarial Turing discriminator veto (`v0.24.0`)."""
    if turing_report is None:
        return False, 'missing_turing_review'
    if turing_report.get('judge') != 'adversarial_turing_critic':
        return False, 'invalid_turing_reviewer'
    if turing_report.get('protocol_version') != '0.24.0':
        return False, 'invalid_turing_protocol'
    if turing_report.get('assessable') is not True:
        return False, 'unassessable_turing_review'
    score = turing_report.get('turing_ai_score')
    if not (isinstance(score, (int, float)) and not isinstance(score, bool) and math.isfinite(score) and 0 <= score <= 100):
        return False, 'invalid_turing_score'
    if not isinstance(turing_report.get('observations'), list) or not turing_report['observations']:
        return False, 'missing_turing_evidence'
    rec_sha = turing_report.get('candidate_image_sha256')
    cur_sha = _sha256_file(image_path)
    if rec_sha and cur_sha and str(rec_sha).lower() != cur_sha.lower():
        return False, 'stale_turing_image_sha256'
    if float(score) > max_turing_score:
        return False, 'turing_ai_score_exceeded'
    return True, None


def evaluate_topology_gate(
    topo_report: dict | None,
    *,
    revision: str,
    image: str,
) -> tuple[bool, str | None, list[dict], list[dict]]:
    """v0.33.0 Scientific Topology & Symbol Alignment gate for method_overview."""
    if topo_report is None:
        return False, 'missing_topology_review', [], []
    jid = topo_report.get('judge') or topo_report.get('judge_id')
    if jid != 'scientific_topology_auditor':
        return False, 'invalid_topology_reviewer', [], []
    if topo_report.get('revision') != revision:
        return False, 'topology_revision_mismatch', [], []
    if normalized_path(topo_report.get('viewed_image', '')) != normalized_path(image):
        return False, 'topology_image_mismatch', [], []
    if topo_report.get('forward_backward_consistent') is not True:
        return False, 'forward_backward_inconsistent', [], []
    if topo_report.get('branch_semantics_consistent') is not True:
        return False, 'branch_semantics_inconsistent', [], []
    if topo_report.get('symbol_alignment_consistent') is not True:
        return False, 'symbol_alignment_inconsistent', [], []
    raw_issues = topo_report.get('issues') if isinstance(topo_report.get('issues'), list) else []
    crit = [{'judge_id': 'scientific_topology_auditor', **i} for i in raw_issues if isinstance(i, dict) and i.get('severity') == 'critical']
    maj = [{'judge_id': 'scientific_topology_auditor', **i} for i in raw_issues if isinstance(i, dict) and i.get('severity') == 'major']
    if crit or maj or topo_report.get('verdict') != 'ready':
        return False, 'unresolved_topology_issues', crit, maj
    return True, None, crit, maj


def resolve_judges(folder: Path) -> tuple[str, ...]:
    if (folder / 'scientific_topology_auditor.json').exists() and (folder / 'adversarial_turing_critic.json').exists():
        return ('scientific_topology_auditor', 'adversarial_turing_critic')
    if all((folder / f'{j}.json').exists() for j in BLIND_PAIR_JUDGES):
        return BLIND_PAIR_JUDGES
    if all((folder / f'{j}.json').exists() for j in DEFAULT_JUDGES):
        return DEFAULT_JUDGES
    if all((folder / f'{j}.json').exists() for j in LEGACY_JUDGES):
        return LEGACY_JUDGES
    if (folder / 'adversarial_turing_critic.json').exists():
        return ()
    return BLIND_PAIR_JUDGES


def aggregate(
    folder: Path,
    revision: str,
    image: str,
    validation_path: Path | None = None,
    figure_role: str = 'method_overview',
    require_turing: bool = False,
) -> dict:
    img_path = Path(image)
    auto_val = validation_path or (img_path.parent / f'{img_path.stem}-validation.json')
    deterministic_passed = True
    deterministic_checked = False
    resolved_role = figure_role
    resolved_profile = ''
    structural_ai_smell_proxy: float | None = None
    if auto_val and auto_val.exists():
        deterministic_checked = True
        vdata = json.loads(auto_val.read_text(encoding='utf-8-sig'))
        s_ok = bool(vdata.get('scene_validation', {}).get('passed', True))
        l_err = vdata.get('svg_linter', {}).get('errors', [])
        l_role = vdata.get('svg_linter', {}).get('figure_role')
        resolved_profile = str(vdata.get('svg_linter', {}).get('profile') or '')
        structural_ai_smell_proxy = vdata.get('svg_linter', {}).get('ai_trace', {}).get('structural_ai_smell_proxy')
        if l_role in ('teaser', 'method_overview'):
            resolved_role = l_role
        deterministic_passed = bool(s_ok and not l_err)

    policy_path = Path(__file__).resolve().parent.parent / 'references' / 'styles' / 'visual-first-v2.json'
    prof_meta: dict = {}
    if resolved_profile and policy_path.exists():
        try:
            prof_meta = json.loads(policy_path.read_text(encoding='utf-8')).get('profiles', {}).get(resolved_profile, {})
        except OSError:
            prof_meta = {}

    judges = resolve_judges(folder)

    # v0.33.0 Orthogonal Dual-Judge Method Mode (scientific_topology_auditor + adversarial_turing_critic; zero Label-Off Silhouette Pictionary)
    if judges == ('scientific_topology_auditor', 'adversarial_turing_critic'):
        topo_path = folder / 'scientific_topology_auditor.json'
        turing_path = folder / 'adversarial_turing_critic.json'
        topo_report = json.loads(topo_path.read_text(encoding='utf-8-sig')) if topo_path.exists() else None
        turing_report = json.loads(turing_path.read_text(encoding='utf-8-sig')) if turing_path.exists() else None
        max_turing = float(prof_meta.get('max_turing_ai_score', 25.0))
        turing_passed, turing_failure = evaluate_turing_gate(turing_report, image_path=img_path, max_turing_score=max_turing)
        topo_passed, topo_failure, crit, maj = evaluate_topology_gate(topo_report, revision=revision, image=image)
        if not deterministic_checked:
            deterministic_passed = False
        t_score = float(turing_report['turing_ai_score']) if isinstance(turing_report, dict) and isinstance(turing_report.get('turing_ai_score'), (int, float)) else None
        pub_ready = bool(deterministic_checked and deterministic_passed and turing_passed and topo_passed)
        naturalness_score = round(100.0 - t_score, 2) if t_score is not None else None
        return {
            'revision': revision,
            'figure_role': resolved_role,
            'profile': resolved_profile or None,
            'image': image,
            'judge_count': 2,
            'protocol': 'method-topology-plus-turing-v0.33',
            'weighting': 'Deterministic check_svg (T32 topology/craft) + scientific_topology_auditor (algorithm/branch/symbol alignment) + adversarial_turing_critic (turing_ai_score <= 25)',
            'dimensions': {},
            'overall_mean': naturalness_score,
            'topology_audit': {
                'passed': topo_passed,
                'failure_reason': topo_failure,
                'forward_backward_consistent': topo_report.get('forward_backward_consistent') if isinstance(topo_report, dict) else None,
                'branch_semantics_consistent': topo_report.get('branch_semantics_consistent') if isinstance(topo_report, dict) else None,
                'symbol_alignment_consistent': topo_report.get('symbol_alignment_consistent') if isinstance(topo_report, dict) else None,
                'summary': topo_report.get('summary') if isinstance(topo_report, dict) else None,
            },
            'ai_trace': {
                'scores': {'adversarial_turing_critic': t_score} if t_score is not None else {},
                'mean': t_score,
                'max': t_score,
                'visual_self_sufficiency': None,
                'structural_ai_smell_proxy': structural_ai_smell_proxy,
                'turing_ai_score': t_score,
                'turing_passed': turing_passed,
                'turing_failure': turing_failure,
                'passed': turing_passed,
            },
            'turing_audit': {
                'required': True,
                'passed': turing_passed,
                'failure_reason': turing_failure,
                'turing_ai_score': t_score,
                'report': turing_report,
            },
            'evidence_complete': bool(topo_report is not None and turing_report is not None and t_score is not None),
            'blind_reading_complete': True,
            'deterministic_validation_checked': deterministic_checked,
            'deterministic_validation_passed': deterministic_passed,
            'critical_issues': crit,
            'major_issues': maj,
            'blind_reading_notes': [],
            'essential_unknowns': [],
            'all_judges_ready': bool(turing_passed and topo_passed),
            'numeric_target_met': pub_ready,
            'publication_ready': pub_ready,
            'human_synthesis_required': True,
            'status': 'publication_ready' if pub_ready else 'needs_revision',
            'reports': [r for r in (topo_report, turing_report) if r is not None],
        }

    # v0.32.0 Single-AI-Judge Teaser Mode (post-user-selection AI-trace polish; zero rubric echo-chamber judges)
    if len(judges) == 0 and (resolved_role == 'teaser' or (folder / 'adversarial_turing_critic.json').exists()):
        turing_path = folder / 'adversarial_turing_critic.json'
        turing_report = json.loads(turing_path.read_text(encoding='utf-8-sig')) if turing_path.exists() else None
        max_turing = float(prof_meta.get('max_turing_ai_score', 25.0))
        turing_passed, turing_failure = evaluate_turing_gate(turing_report, image_path=img_path, max_turing_score=max_turing)
        if not deterministic_checked:
            deterministic_passed = False
        t_score = float(turing_report['turing_ai_score']) if isinstance(turing_report, dict) and isinstance(turing_report.get('turing_ai_score'), (int, float)) else None
        pub_ready = bool(deterministic_checked and deterministic_passed and turing_passed)
        naturalness_score = round(100.0 - t_score, 2) if t_score is not None else None
        return {
            'revision': revision,
            'figure_role': resolved_role,
            'profile': resolved_profile or None,
            'image': image,
            'judge_count': 1,
            'protocol': 'teaser-single-ai-judge-v0.32',
            'weighting': 'Deterministic check_svg quarantine/craft gates + 1 unprimed whole-figure AI-trace judge (<=25)',
            'dimensions': {},
            'overall_mean': naturalness_score,
            'ai_trace': {
                'scores': {'adversarial_turing_critic': t_score} if t_score is not None else {},
                'mean': t_score,
                'max': t_score,
                'visual_self_sufficiency': None,
                'structural_ai_smell_proxy': structural_ai_smell_proxy,
                'turing_ai_score': t_score,
                'turing_passed': turing_passed,
                'turing_failure': turing_failure,
                'passed': turing_passed,
            },
            'turing_audit': {
                'required': True,
                'passed': turing_passed,
                'failure_reason': turing_failure,
                'turing_ai_score': t_score,
                'most_suspicious_region': turing_report.get('most_suspicious_region') if isinstance(turing_report, dict) else None,
                'report': turing_report,
            },
            'evidence_complete': bool(turing_report is not None and t_score is not None),
            'blind_reading_complete': True,
            'deterministic_validation_checked': deterministic_checked,
            'deterministic_validation_passed': deterministic_passed,
            'critical_issues': [],
            'major_issues': [],
            'blind_reading_notes': [],
            'essential_unknowns': [],
            'all_judges_ready': turing_passed,
            'numeric_target_met': pub_ready,
            'publication_ready': pub_ready,
            'human_synthesis_required': True,
            'status': 'publication_ready' if pub_ready else ('needs_revision' if turing_report is not None else 'incomplete_evidence'),
            'reports': [],
        }

    n = len(judges)
    spread_threshold = 15 if n == 2 else 20
    reports = []
    for jid in judges:
        path = folder / f'{jid}.json'
        if not path.exists():
            raise ValueError(f'缺少独立评委结果: {path}')
        r = json.loads(path.read_text(encoding='utf-8-sig'))
        if r.get('judge_id') != jid or r.get('revision') != revision:
            raise ValueError(f'评委/图稿版本不匹配: {path}')
        if normalized_path(r.get('viewed_image', '')) != normalized_path(image):
            raise ValueError(f'评审图片不匹配: {path}')
        for d in DIMS:
            item = r.get('dimensions', {}).get(d)
            if not isinstance(item, dict):
                raise ValueError(f'缺维度 {d}: {path}')
            score = item.get('score')
            if score is not None and (type(score) not in (int, float) or not 0 <= score <= 100):
                raise ValueError(f'非法分数 {d}: {path}')
            if not item.get('reason'):
                raise ValueError(f'缺评分依据 {d}: {path}')
        for idx_i, issue in enumerate(r.get('issues', []), 1):
            if issue.get('severity') == 'nit':
                issue['severity'] = 'minor'
            if not issue.get('id'):
                issue['id'] = f'{jid[:2].upper()}-{idx_i:02d}'
            if not issue.get('dimension'):
                issue['dimension'] = 'professionalism'
            if not issue.get('observation') and issue.get('problem'):
                issue['observation'] = issue['problem']
            if not issue.get('suggestion') and issue.get('fix'):
                issue['suggestion'] = issue['fix']
            if not issue.get('tradeoff'):
                issue['tradeoff'] = 'Minimal layout tradeoff'
            if issue.get('dimension') not in DIMS or issue.get('severity') not in ('critical', 'major', 'minor'):
                raise ValueError(f'非法问题维度/级别: {path}')
            for key in ('id', 'location', 'observation', 'suggestion', 'tradeoff'):
                if not issue.get(key):
                    raise ValueError(f'问题缺{key}: {path}')
        if r.get('verdict') not in ('ready', 'revise', 'insufficient_evidence'):
            raise ValueError(f'非法verdict: {path}')
        reports.append(r)

    stats = {}
    for d in DIMS:
        vals = [r['dimensions'][d]['score'] for r in reports]
        present = [v for v in vals if v is not None]
        stats[d] = {
            'scores': dict(zip(judges, vals)),
            'mean': statistics.mean(present) if len(present) == n else None,
            'median': statistics.median(present) if len(present) == n else None,
            'range': max(present) - min(present) if len(present) == n else None,
            'disagreement': len(present) == n and max(present) - min(present) >= spread_threshold,
        }

    is_blind_pair = judges == BLIND_PAIR_JUDGES
    blind_complete = True
    if is_blind_pair:
        b_rep = next((r for r in reports if r.get('judge_id') == 'blind_visual_reader'), None)
        br = b_rep.get('blind_reading') if isinstance(b_rep, dict) else None
        trace_txt = (br.get('contrast_trace') or br.get('tracked_object_trace')) if isinstance(br, dict) else None
        blind_complete = bool(
            isinstance(br, dict)
            and isinstance(br.get('visual_thesis'), str)
            and br['visual_thesis'].strip()
            and isinstance(trace_txt, str)
            and trace_txt.strip()
            and isinstance(br.get('uncertain_relations'), list)
        )

    img_path = Path(image)
    auto_val = validation_path or (img_path.parent / f'{img_path.stem}-validation.json')
    deterministic_passed = True
    deterministic_checked = False
    resolved_role = figure_role
    resolved_profile = ''
    if auto_val and auto_val.exists():
        deterministic_checked = True
        vdata = json.loads(auto_val.read_text(encoding='utf-8-sig'))
        s_ok = bool(vdata.get('scene_validation', {}).get('passed', True))
        l_err = vdata.get('svg_linter', {}).get('errors', [])
        l_role = vdata.get('svg_linter', {}).get('figure_role')
        resolved_profile = str(vdata.get('svg_linter', {}).get('profile') or '')
        if l_role in ('teaser', 'method_overview'):
            resolved_role = l_role
        deterministic_passed = bool(s_ok and not l_err)

    complete = (
        all(
            r.get('evidence_read')
            and r.get('first_impression')
            and r['verdict'] != 'insufficient_evidence'
            and all(r['dimensions'][d]['score'] is not None and r['dimensions'][d].get('evidence') for d in DIMS)
            for r in reports
        )
        and blind_complete
    )
    critical = [{'judge_id': r['judge_id'], **i} for r in reports for i in r.get('issues', []) if i['severity'] == 'critical']
    major = [{'judge_id': r['judge_id'], **i} for r in reports for i in r.get('issues', []) if i['severity'] == 'major']
    blind_reading_notes = [
        u
        for r in reports
        for u in (r.get('blind_reading', {}).get('uncertain_relations') or [])
        if isinstance(u, str) and u.strip()
    ]
    essential_unknowns = [
        u
        for r in reports
        if r.get('verdict') != 'ready' or any(i.get('severity') in ('critical', 'major') for i in r.get('issues', []))
        for u in (r.get('blind_reading', {}).get('uncertain_relations') or [])
        if isinstance(u, str) and u.strip()
    ]
    all_ready_verdict = all(r['verdict'] == 'ready' for r in reports)
    overall = statistics.mean([stats[d]['mean'] for d in DIMS]) if complete else None

    # Extract perceptual AI-trace scores (lower is better; <=25 required when present) & visual_self_sufficiency (>=80 required when present)
    ai_trace_scores: dict[str, float] = {}
    visual_self_scores: dict[str, float] = {}
    structural_ai_smell_proxy: float | None = None
    if auto_val and auto_val.exists():
        try:
            vraw = json.loads(auto_val.read_text(encoding='utf-8-sig'))
            structural_ai_smell_proxy = vraw.get('svg_linter', {}).get('ai_trace', {}).get('structural_ai_smell_proxy')
        except Exception:
            pass
    for r in reports:
        ata = r.get('ai_trace_audit')
        if isinstance(ata, dict):
            if isinstance(ata.get('ai_trace_score'), (int, float)):
                ai_trace_scores[r['judge_id']] = float(ata['ai_trace_score'])
            if isinstance(ata.get('visual_self_sufficiency'), (int, float)):
                visual_self_scores[r['judge_id']] = float(ata['visual_self_sufficiency'])

    has_v2_audit = bool(ai_trace_scores)
    ai_trace_mean = round(statistics.mean(ai_trace_scores.values()), 2) if ai_trace_scores else None
    ai_trace_max = max(ai_trace_scores.values()) if ai_trace_scores else None
    bvr_vss = visual_self_scores.get('blind_visual_reader')
    visual_self_sufficiency = round(bvr_vss if bvr_vss is not None else statistics.mean(visual_self_scores.values()), 2) if visual_self_scores else None

    ai_trace_passed = True
    max_single_ai_trace = 25.0 if resolved_role == 'teaser' else 30.0
    if has_v2_audit or resolved_role == 'teaser':
        ai_trace_passed = bool(
            len(ai_trace_scores) == n
            and ai_trace_mean is not None
            and ai_trace_mean <= 25.0
            and ai_trace_max is not None
            and ai_trace_max <= max_single_ai_trace
            and visual_self_sufficiency is not None
            and visual_self_sufficiency >= 80.0
        )
        # Under visual-first-v2, require explicit deterministic validation!
        if not deterministic_checked:
            deterministic_passed = False

    # Optional or profile-required zero-rubric adversarial Turing critic veto (`v0.24.0+`, never averaged away!)
    policy_path = Path(__file__).resolve().parent.parent / 'references' / 'styles' / 'visual-first-v2.json'
    prof_meta: dict = {}
    if resolved_profile and policy_path.exists():
        try:
            prof_meta = json.loads(policy_path.read_text(encoding='utf-8')).get('profiles', {}).get(resolved_profile, {})
        except OSError:
            prof_meta = {}
    turing_path = folder / 'adversarial_turing_critic.json'
    turing_required = bool(
        require_turing
        or prof_meta.get('require_adversarial_turing_critic')
        or resolved_profile in ('problem_motivation_teaser', 'domain_blackbox_contrast_teaser', 'problem_idea_teaser', 'pure_visual_teaser', 'empirical_hybrid_teaser', 'scientific_teaser')
        or turing_path.exists()
    )
    max_turing = float(prof_meta.get('max_turing_ai_score', 25.0))
    turing_report: dict | None = None
    turing_passed = True
    turing_failure: str | None = None
    if turing_path.exists():
        turing_report = json.loads(turing_path.read_text(encoding='utf-8-sig'))
    if turing_required:
        turing_passed, turing_failure = evaluate_turing_gate(turing_report, image_path=img_path, max_turing_score=max_turing)

    # Unresolved critical/major defects, missing blind_reading, high AI trace (>25), failed Turing veto, low visual self-sufficiency (<80), OR failed deterministic checks strictly block publication readiness!
    hard_gate = bool(complete and deterministic_passed and not critical and not major and all_ready_verdict and ai_trace_passed and turing_passed)
    target = bool(
        hard_gate
        and overall is not None
        and overall >= 80
        and all(stats[d]['mean'] >= 75 for d in DIMS)
        and stats['method_explanation']['mean'] >= 80
    )
    return {
        'revision': revision,
        'figure_role': resolved_role,
        'profile': resolved_profile or None,
        'image': image,
        'judge_count': n,
        'protocol': 'visual-first-v2.4-turing' if turing_required else ('visual-first-v2' if has_v2_audit else ('blind-pair-v1' if judges == BLIND_PAIR_JUDGES else 'legacy')),
        'weighting': f'{n} judges equal; four dimensions equal (25% each)' + (' + independent zero-rubric Turing veto' if turing_required else ''),
        'dimensions': stats,
        'overall_mean': overall,
        'ai_trace': {
            'scores': ai_trace_scores,
            'mean': ai_trace_mean,
            'max': ai_trace_max,
            'visual_self_sufficiency': visual_self_sufficiency,
            'structural_ai_smell_proxy': structural_ai_smell_proxy,
            'turing_ai_score': float(turing_report['turing_ai_score']) if isinstance(turing_report, dict) and isinstance(turing_report.get('turing_ai_score'), (int, float)) else None,
            'turing_passed': turing_passed if turing_required else None,
            'turing_failure': turing_failure,
            'passed': bool(ai_trace_passed and turing_passed),
        } if (has_v2_audit or structural_ai_smell_proxy is not None or turing_required) else None,
        'turing_audit': {
            'required': turing_required,
            'passed': turing_passed,
            'failure_reason': turing_failure,
            'turing_ai_score': float(turing_report['turing_ai_score']) if isinstance(turing_report, dict) and isinstance(turing_report.get('turing_ai_score'), (int, float)) else None,
            'most_suspicious_region': turing_report.get('most_suspicious_region') if isinstance(turing_report, dict) else None,
            'report': turing_report,
        } if turing_required else None,
        'evidence_complete': complete,
        'blind_reading_complete': blind_complete,
        'deterministic_validation_checked': deterministic_checked,
        'deterministic_validation_passed': deterministic_passed,
        'critical_issues': critical,
        'major_issues': major,
        'blind_reading_notes': blind_reading_notes,
        'essential_unknowns': essential_unknowns,
        'all_judges_ready': all_ready_verdict,
        'numeric_target_met': target,
        'publication_ready': bool(target and not essential_unknowns),
        'human_synthesis_required': True,
        'status': 'publication_ready' if (target and not essential_unknowns) else ('needs_revision' if complete else 'incomplete_evidence'),
        'reports': reports,
    }


def markdown(a: dict) -> str:
    fmt = lambda v: '缺证' if v is None else f'{v:.1f}'
    if a.get('protocol') == 'teaser-single-ai-judge-v0.32':
        ta = a.get('turing_audit') or {}
        rep = ta.get('report') or {}
        obs = rep.get('observations') or []
        out = [
            f'# Teaser 单一 AI 痕迹评审报告（`{a["protocol"]}`）：{a["revision"]}',
            '',
            f'- **确定性硬门禁（`scene.validate` + `check_svg.py` 防剧透/防实验表/防竞品点名）**：`passed={a["deterministic_validation_passed"]}`',
            f'- **单一无规则 AI 痕迹分（`turing_ai_score ≤ 25` 达标，专注整图 AI/脚本模板味）**：**{fmt(ta.get("turing_ai_score"))}**（`passed={ta.get("passed")}`）',
            f'- **结构化 AI 气味代理值**：`{a.get("ai_trace", {}).get("structural_ai_smell_proxy")}`',
            f'- **出版就绪（`publication_ready`）**：**{a["publication_ready"]}**',
            '',
            '## 整图 AI 痕迹观察明细',
            '',
        ]
        if rep.get('summary'):
            out += [rep['summary'], '']
        for item in obs:
            out.append(f'- {item}')
        out.append('')
        return '\n'.join(out)

    if a.get('protocol') == 'method-topology-plus-turing-v0.33':
        topo = a.get('topology_audit') or {}
        ta = a.get('turing_audit') or {}
        rep = ta.get('report') or {}
        obs = rep.get('observations') or []
        out = [
            f'# 方法图正交双评委核验报告（`{a["protocol"]}`）：{a["revision"]}',
            '',
            f'- **确定性硬门禁（`scene.validate` + `check_svg.py` 含 `T32` 前反向流分离校验）**：`passed={a["deterministic_validation_passed"]}`',
            f'- **科学拓扑与符号一致性评委（`scientific_topology_auditor`）**：`passed={topo.get("passed")}`'
            f'（前反向一致=`{topo.get("forward_backward_consistent")}`，分支语义一致=`{topo.get("branch_semantics_consistent")}`，符号对齐=`{topo.get("symbol_alignment_consistent")}`）',
            f'- **无规则整图 AI 痕迹评委（`turing_ai_score ≤ 25` 达标）**：**{fmt(ta.get("turing_ai_score"))}**（`passed={ta.get("passed")}`）',
            f'- **出版就绪（`publication_ready`）**：**{a["publication_ready"]}**',
            '',
            '## 科学拓扑核对摘要',
            '',
            str(topo.get('summary') or '—'),
            '',
            '## 整图 AI 痕迹与制图工艺观察',
            '',
        ]
        if rep.get('summary'):
            out += [rep['summary'], '']
        for item in obs:
            out.append(f'- {item}')
        out.append('')
        return '\n'.join(out)

    n = a.get('judge_count', len(a['reports']))
    spread_threshold = 15 if n == 2 else 20
    out = [
        f'# 独立评委评分（{n}人隔离盲审 · {a.get("protocol", "blind-pair-v1")}）：{a["revision"]}',
        '',
        '硬门槛优先于平均分：任何未解决 critical / major、盲读关键因果断裂或评委 verdict=revise 均阻断 publication_ready。',
        '',
        '| 评委 | 结论 | 美观 | 专业 | 方法解释 | 丰富程度 | 等权均分 |',
        '|---|---|---:|---:|---:|---:|---:|',
    ]
    for r in a['reports']:
        values = [r['dimensions'][d]['score'] for d in DIMS]
        avg = statistics.mean(values) if all(v is not None for v in values) else None
        out.append('| ' + r['judge_id'] + ' | `' + r['verdict'] + '` | ' + ' | '.join(map(fmt, values + [avg])) + ' |')
    out += [
        '| **均值** | — | ' + ' | '.join(fmt(a['dimensions'][d]['mean']) for d in DIMS) + ' | **' + fmt(a['overall_mean']) + '** |',
        '| 分差/极差 | — | ' + ' | '.join(fmt(a['dimensions'][d]['range']) for d in DIMS) + ' | — |',
        '',
        (
            f'证据完整：{a["evidence_complete"]}；未解决 critical：{len(a["critical_issues"])}；'
            f'未解决 major：{len(a["major_issues"])}；盲读未明关键关系：{len(a.get("essential_unknowns", []))}；'
            + (
                f'AI 痕迹均分（≤25 达标）：**{fmt(a["ai_trace"]["mean"])}**；'
                + (
                    f'无规则图灵对抗分（≤25 达标）：**{fmt(a["ai_trace"].get("turing_ai_score"))}**（`passed={a["ai_trace"].get("turing_passed")}`）；'
                    if a.get('turing_audit')
                    else ''
                )
                + f'纯视觉自解释度（≥80 达标）：**{fmt(a["ai_trace"]["visual_self_sufficiency"])}**；'
                if a.get('ai_trace') and a['ai_trace'].get('mean') is not None
                else ''
            )
            + f'出版就绪（publication_ready）：**{a["publication_ready"]}**。'
        ),
        '',
        '## 分歧、盲读复述与原始意见',
        '',
    ]
    disagreements = [LABELS[d] for d in DIMS if a['dimensions'][d]['disagreement']]
    out.append(f'分差≥{spread_threshold}的维度：' + ('、'.join(disagreements) if disagreements else '无') + '。')
    for r in a['reports']:
        out += ['', f'### {r["judge_id"]} (`{r["verdict"]}`)', '', r['first_impression'], '']
        blind = r.get('blind_reading')
        if isinstance(blind, dict):
            if blind.get('visual_thesis'):
                out.append(f'- **盲读主视觉命题**：{blind["visual_thesis"]}')
            if blind.get('tracked_object_trace'):
                out.append(f'- **盲读单对象追踪**：{blind["tracked_object_trace"]}')
            if blind.get('anchor_comparison'):
                out.append(f'- **顶会锚点成对参照**：{blind["anchor_comparison"]}')
            if blind.get('uncertain_relations'):
                out.append(f'- **盲读卡壳/猜测处**：{"; ".join(blind["uncertain_relations"])}')
            out.append('')
        for i in r.get('issues', []):
            out.append(
                f'- **{i["id"]} / {i["severity"]} / {i["location"]}**：{i["observation"]} 建议：{i["suggestion"]} 代价：{i["tradeoff"]}'
            )
    out += ['', '主代理将采纳、部分采纳、不采纳及原因写入同目录 decision.md；未解决 major 不得声称 publication_ready。', '']
    return '\n'.join(out)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('round_dir', type=Path)
    p.add_argument('--revision', required=True)
    p.add_argument('--image', required=True)
    p.add_argument('--validation', type=Path, default=None)
    p.add_argument('--role', type=str, default='method_overview', choices=('method_overview', 'teaser'))
    p.add_argument('--require-turing', action='store_true', help='Require zero-rubric adversarial_turing_critic.json <= 25')
    args = p.parse_args()
    try:
        a = aggregate(args.round_dir, args.revision, args.image, validation_path=args.validation, figure_role=args.role, require_turing=args.require_turing)
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        p.exit(2, str(exc) + '\n')
    (args.round_dir / 'aggregate.json').write_text(json.dumps(a, ensure_ascii=False, indent=2), encoding='utf-8')
    (args.round_dir / 'aggregate.md').write_text(markdown(a), encoding='utf-8')
    print(
        json.dumps(
            {k: a[k] for k in ('revision', 'judge_count', 'overall_mean', 'numeric_target_met', 'publication_ready', 'status')},
            ensure_ascii=False,
        )
    )


if __name__ == '__main__':
    main()
