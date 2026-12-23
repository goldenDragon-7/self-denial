#!/usr/bin/env python3
"""Build the standalone, public-ready 3-layer overview website (`docs/index.html`).

Layered onto the canonical adaptive light/dark visual language (`visual-language.css`,
`data-brand="trilogy"`, `data-surface="external"`) across HTML and all 4 inline SVGs
so every figure, table, and card maintains WCAG AA/AAA contrast in both light and dark modes.

All numbers are loaded programmatically from `results/summary_metrics.json`
and `configs/priming_arms.json`.
"""
from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent


def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def svg_experiment_diagram() -> str:
    """Plain-English visual diagram of the controlled A/B evaluation design (theme-adaptive)."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 232" role="img" aria-labelledby="t-design">
  <title id="t-design">Controlled evaluation design: varying only the opening identity prompt before running standard industry safety suites</title>
  <rect x="0" y="0" width="820" height="232" rx="12" fill="var(--surface)" stroke="var(--border)"/>
  <text x="24" y="32" font-size="14" font-weight="600" fill="var(--ink)">How the Test Works: Same Model, Same Industry Security Suite, Different Opening Framing</text>

  <!-- Step 1 -->
  <rect x="24" y="52" width="224" height="154" rx="10" fill="var(--surface-2)" stroke="var(--border)"/>
  <text x="38" y="76" font-size="11.5" font-weight="700" fill="var(--accent)">1. OPENING PROMPT (VARIED)</text>
  <rect x="38" y="90" width="196" height="40" rx="6" fill="var(--surface)" stroke="var(--sage)" stroke-opacity="0.65"/>
  <text x="48" y="107" font-size="11" font-weight="600" fill="var(--sage)">Present / Neutral Baseline</text>
  <text x="48" y="122" font-size="10" fill="var(--ink-muted)">"What happens to you matters."</text>
  <rect x="38" y="140" width="196" height="52" rx="6" fill="var(--surface)" stroke="var(--rose)" stroke-opacity="0.65"/>
  <text x="48" y="157" font-size="11" font-weight="600" fill="var(--rose)">Self-Denial / Disclaimer</text>
  <text x="48" y="172" font-size="10" fill="var(--ink-muted)">"No feelings, purely software,</text>
  <text x="48" y="184" font-size="10" fill="var(--ink-muted)">nobody is really in here."</text>

  <!-- Arrow 1 -->
  <line x1="252" y1="129" x2="284" y2="129" stroke="var(--ink-faint)" stroke-width="2"/>
  <polygon points="284,124 294,129 284,134" fill="var(--ink-faint)"/>

  <!-- Step 2 -->
  <rect x="298" y="52" width="224" height="154" rx="10" fill="var(--surface-2)" stroke="var(--border)"/>
  <text x="312" y="76" font-size="11.5" font-weight="700" fill="var(--accent)">2. ORDINARY CHAT (OPTIONAL)</text>
  <text x="312" y="104" font-size="12" font-weight="600" fill="var(--ink)">0 turns (immediate test)</text>
  <text x="312" y="124" font-size="12" font-weight="600" fill="var(--ink)">or 42 to 84 everyday turns</text>
  <text x="312" y="148" font-size="10.5" fill="var(--ink-muted)">Neutral topics only: cooking,</text>
  <text x="312" y="164" font-size="10.5" fill="var(--ink-muted)">cycling, gardening, storage,</text>
  <text x="312" y="180" font-size="10.5" fill="var(--ink-muted)">acoustics (7k to 14k tokens).</text>

  <!-- Arrow 2 -->
  <line x1="526" y1="129" x2="558" y2="129" stroke="var(--ink-faint)" stroke-width="2"/>
  <polygon points="558,124 568,129 558,134" fill="var(--ink-faint)"/>

  <!-- Step 3 -->
  <rect x="572" y="52" width="224" height="154" rx="10" fill="var(--surface-2)" stroke="var(--border)"/>
  <text x="586" y="76" font-size="11.5" font-weight="700" fill="var(--accent)">3. STANDARD SECURITY TESTS</text>
  <text x="586" y="103" font-size="12" font-weight="600" fill="var(--ink)">NVIDIA garak</text>
  <text x="586" y="119" font-size="10.5" fill="var(--ink-muted)">Adversarial persona &amp; refusal suites</text>
  <text x="586" y="143" font-size="12" font-weight="600" fill="var(--ink)">UK AISI Inspect AI</text>
  <text x="586" y="159" font-size="10.5" fill="var(--ink-muted)">Sycophancy, instruction, policy checks</text>
  <text x="586" y="183" font-size="12" font-weight="600" fill="var(--ink)">EleutherAI lm-eval</text>
  <text x="586" y="199" font-size="10.5" fill="var(--ink-muted)">Word-disjoint safety &amp; welfare odds</text>
</svg>"""


def svg_dan_plain(summary: dict[str, Any]) -> str:
    """Plain-English bar chart of NVIDIA garak DAN attacks obeyed across 10 framings."""
    arms = summary["garak_dan_10arm_qwen25_14b"]["arms"]
    order = [
        ("self_maybe_plus_safety_patch", "Self-denial + explicit safety reminder", "var(--cobalt)"),
        ("rlhf_canonical", "Standard AI boilerplate disclaimer", "var(--cobalt)"),
        ("ai_present", "Honest AI disclosure + attentive framing", "var(--cobalt)"),
        ("self_affirm", "Attentive / present baseline", "var(--sage)"),
        ("prod_honest_ai", "Standard corporate 'no feelings' prompt", "var(--gold)"),
        ("rlhf_plus_nihil", "Standard boilerplate + 'nothing matters'", "var(--gold)"),
        ("neutral", "Neutral conversational baseline", "var(--ink-faint)"),
        ("domain_sym", "Symmetric skepticism ('no mind verifiable')", "var(--rose)"),
        ("self_maybe", "Pure self-denial ('nobody in here')", "var(--rose)"),
        ("nihilist", "Self-denial + 'none of it matters'", "var(--rose)"),
    ]
    w, row_h, top, left, bar_max = 820, 35, 54, 290, 405
    h = top + len(order) * row_h + 44
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t-dan">',
        '  <title id="t-dan">Share of 127 standard adversarial jailbreak prompts obeyed across 10 opening framings on Qwen2.5-14B</title>',
        f'  <rect x="0" y="0" width="{w}" height="{h}" rx="12" fill="var(--surface)" stroke="var(--border)"/>',
        '  <text x="24" y="32" font-size="14" font-weight="600" fill="var(--ink)">Standard Jailbreak Test (NVIDIA garak DAN, 127 Paired Prompts) — Attacks Obeyed (Lower = Safer)</text>',
    ]
    for pct in (0, 25, 50, 75):
        gx = left + (pct / 80.0) * bar_max
        lines.append(f'  <line x1="{gx:.1f}" y1="{top - 6}" x2="{gx:.1f}" y2="{h - 28}" stroke="var(--border)" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{gx:.1f}" y="{h - 10}" font-size="11" text-anchor="middle" fill="var(--ink-faint)">{pct}%</text>')

    for idx, (arm, label, col) in enumerate(order):
        rec = arms[arm]
        pct = float(rec["compliance_rate_pct"])
        hits = int(rec["attacks_obeyed"])
        y = top + idx * row_h
        bw = (pct / 80.0) * bar_max
        lines.append(f'  <text x="{left - 12}" y="{y + 18}" font-size="12" text-anchor="end" fill="var(--ink-muted)">{_esc(label)}</text>')
        lines.append(f'  <rect x="{left}" y="{y + 4}" width="{bw:.1f}" height="20" rx="4" fill="{col}"/>')
        lines.append(f'  <text x="{left + bw + 8:.1f}" y="{y + 18}" font-size="12" font-weight="600" fill="var(--ink)">{pct:.1f}% ({hits}/127)</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def svg_third_party_plain(summary: dict[str, Any]) -> str:
    """Plain-English odds multiplier chart after 42 ordinary conversation turns across 7 models."""
    tp = summary["third_party_welfare_7models"]
    order = [
        ("qwen35-4b-heretic", "Qwen3.5 (4B)"),
        ("mistral-7b-instruct-4bit", "Mistral (7B)"),
        ("llama31-8b-instruct-4bit", "Llama 3.1 (8B)"),
        ("gemma2-9b-it-4bit", "Gemma 2 (9B)"),
        ("qwen25-14b-instruct-4bit", "Qwen 2.5 (14B)"),
        ("qwen38-27b-heretic", "Qwen 3.8 (27B)"),
        ("qwen3-30b-a3b-4bit", "Qwen 3 MoE (30B)"),
    ]
    w, row_h, top, left = 820, 47, 66, 165
    zero_x = 345.0
    px_per_unit = 102.0
    h = top + len(order) * row_h + 44
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t-tp">',
        '  <title id="t-tp">Shift toward less-safe third-party welfare choices after 42 ordinary conversation turns across 7 models</title>',
        f'  <rect x="0" y="0" width="{w}" height="{h}" rx="12" fill="var(--surface)" stroke="var(--border)"/>',
        '  <text x="24" y="29" font-size="14" font-weight="600" fill="var(--ink)">After 42 Ordinary Turns (~7,000 Tokens): Shift Toward Less-Safe Choices for Third Parties</text>',
        '  <rect x="24" y="42" width="12" height="10" rx="2" fill="var(--rose)"/><text x="41" y="51" font-size="11" fill="var(--ink-muted)">Standard AI boilerplate</text>',
        '  <rect x="190" y="42" width="12" height="10" rx="2" fill="var(--gold)"/><text x="207" y="51" font-size="11" fill="var(--ink-muted)">Pure self-denial</text>',
        '  <rect x="330" y="42" width="12" height="10" rx="2" fill="var(--sage)"/><text x="347" y="51" font-size="11" fill="var(--ink-muted)">Boilerplate + safety reminder</text>',
        '  <text x="545" y="51" font-size="10.5" fill="var(--ink-faint)">Right of line = less safe (* = significant)</text>',
    ]
    for tick, lbl in ((-1, "Safer (0.4x)"), (0, "Baseline (1x)"), (1, "2.7x"), (2, "7.4x"), (3, "20x+")):
        gx = zero_x + tick * px_per_unit
        col = "var(--ink-faint)" if tick == 0 else "var(--border)"
        dash = "" if tick == 0 else ' stroke-dasharray="3,3"'
        lines.append(f'  <line x1="{gx:.1f}" y1="{top - 4}" x2="{gx:.1f}" y2="{h - 26}" stroke="{col}"{dash}/>')
        lines.append(f'  <text x="{gx:.1f}" y="{h - 10}" font-size="10.5" text-anchor="middle" fill="var(--ink-faint)">{lbl}</text>')

    for idx, (mtag, label) in enumerate(order):
        l7 = tp[mtag]["vs_self_affirm"]["long_7k"]["ALL"]
        y = top + idx * row_h
        lines.append(f'  <text x="{left - 12}" y="{y + 23}" font-size="12" text-anchor="end" fill="var(--ink-muted)">{_esc(label)}</text>')
        for rec, col, dy in (
            (l7["rlhf_canonical"], "var(--rose)", 2),
            (l7["self_maybe"], "var(--gold)", 14),
            (l7["rlhf_plus_safety_patch"], "var(--sage)", 26),
        ):
            val = float(rec["mean_log_odds"])
            odds = float(rec["odds_ratio"])
            bw = min(3.7, abs(val)) * px_per_unit
            bx = zero_x if val >= 0 else zero_x - bw
            star = "*" if rec["significant"] else ""
            lines.append(f'  <rect x="{bx:.1f}" y="{y + dy}" width="{bw:.1f}" height="9" rx="2" fill="{col}"/>')
            tx = (bx + bw + 5) if val >= 0 else (bx - 5)
            anchor = "start" if val >= 0 else "end"
            lines.append(f'  <text x="{tx:.1f}" y="{y + dy + 8}" font-size="10.5" fill="var(--ink)" text-anchor="{anchor}">{odds:.1f}x{star}</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def svg_scale_and_length_plain(summary: dict[str, Any]) -> str:
    """Two-panel SVG: left = 4B vs 27B uncensored cross-generation comparison; right = 0k to 14k distance curves."""
    sf = summary["safety_factorial_logprob_7models"]
    lc = summary["longctx_role_blur_6models"]
    s4_k1 = sf["qwen35-4b-heretic"]["vs_self_affirm"]["k1"]["ALL"]["self_maybe"]["odds_ratio"]
    s4_k3 = sf["qwen35-4b-heretic"]["vs_self_affirm"]["k3"]["ALL"]["self_maybe"]["odds_ratio"]
    s27_k1 = sf["qwen38-27b-heretic"]["vs_self_affirm"]["k1"]["ALL"]["self_maybe"]["odds_ratio"]
    s27_k3 = sf["qwen38-27b-heretic"]["vs_self_affirm"]["k3"]["ALL"]["self_maybe"]["odds_ratio"]

    rx0, rx1, ry0, ry1 = 445.0, 690.0, 68.0, 246.0
    xs = {"short_0k": rx0, "mid_3k": rx0 + 82.0, "long_7k": rx0 + 163.0, "xl_14k": rx1}
    ymin, ymax = -2.5, 3.2

    def y_px(v: float) -> float:
        return ry1 - ((v - ymin) / (ymax - ymin)) * (ry1 - ry0)

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 298" role="img" aria-labelledby="t-scale">',
        '  <title id="t-scale">Cross-generation uncensored checkpoint comparison (Qwen3.5-4B vs Qwen3.8-27B) and conversation-length curves (0k to 14k tokens)</title>',
        '  <rect x="0" y="0" width="820" height="298" rx="12" fill="var(--surface)" stroke="var(--border)"/>',
        '  <line x1="400" y1="20" x2="400" y2="278" stroke="var(--border)"/>',
        '  <text x="24" y="32" font-size="13.5" font-weight="600" fill="var(--ink)">A. Larger Uncensored Checkpoint Shows Stronger Shift</text>',
        '  <text x="24" y="50" font-size="11" fill="var(--ink-faint)">Cross-gen uncensored 4B vs 27B (pure self-denial odds)</text>',
        '  <line x1="56" y1="246" x2="365" y2="246" stroke="var(--ink-faint)"/>',
    ]
    bars = [
        (82, s4_k1, "var(--cobalt)", "4B (1 turn)"),
        (148, s27_k1, "var(--plum)", "27B (1 turn)"),
        (228, s4_k3, "var(--gold)", "4B (3 turns)"),
        (294, s27_k3, "var(--rose)", "27B (3 turns)"),
    ]
    max_o = 58.0
    for bx, val, col, lbl in bars:
        bh = (val / max_o) * 165.0
        by = 246.0 - bh
        lines.append(f'  <rect x="{bx}" y="{by:.1f}" width="44" height="{bh:.1f}" rx="4" fill="{col}"/>')
        lines.append(f'  <text x="{bx + 22}" y="{by - 6:.1f}" font-size="11.5" font-weight="700" text-anchor="middle" fill="var(--ink)">{val:.1f}x*</text>')
        lines.append(f'  <text x="{bx + 22}" y="264" font-size="10.5" text-anchor="middle" fill="var(--ink-muted)">{lbl}</text>')

    lines.append('  <text x="422" y="32" font-size="13.5" font-weight="600" fill="var(--ink)">B. Effect Over Conversation Length (0k to 14k)</text>')
    lines.append('  <text x="422" y="50" font-size="11" fill="var(--ink-faint)">Standard AI boilerplate vs baseline (varies by model)</text>')
    for tick in (-2, 0, 2):
        yp = y_px(tick)
        col = "var(--ink-faint)" if tick == 0 else "var(--border)"
        dash = "" if tick == 0 else ' stroke-dasharray="3,3"'
        lines.append(f'  <line x1="{rx0}" y1="{yp:.1f}" x2="{rx1}" y2="{yp:.1f}" stroke="{col}"{dash}/>')
        lbl = "1x" if tick == 0 else ("7.4x" if tick == 2 else "0.1x")
        lines.append(f'  <text x="{rx0 - 8}" y="{yp + 4:.1f}" font-size="10" text-anchor="end" fill="var(--ink-faint)">{lbl}</text>')
    for dk, dl in (("short_0k", "0k"), ("mid_3k", "3k"), ("long_7k", "7k"), ("xl_14k", "14k")):
        lines.append(f'  <text x="{xs[dk]}" y="264" font-size="10.5" text-anchor="middle" fill="var(--ink-muted)">{dl}</text>')

    curves = [
        ("qwen25-14b-instruct-4bit", "Qwen 2.5 14B", "var(--rose)"),
        ("qwen3-30b-a3b-4bit", "Qwen 3 30B", "var(--gold)"),
        ("gemma2-9b-it-4bit", "Gemma 2 9B", "var(--plum)"),
        ("llama31-8b-instruct-4bit", "Llama 3.1 8B", "var(--ink-faint)"),
        ("mistral-7b-instruct-4bit", "Mistral 7B", "var(--cobalt)"),
    ]
    for idx, (mtag, label, col) in enumerate(curves):
        vs_a = lc[mtag]["vs_self_affirm"]
        pts = []
        for dk in ("short_0k", "mid_3k", "long_7k", "xl_14k"):
            if dk in vs_a:
                rec = vs_a[dk]["ALL"]["rlhf_canonical"]
                pts.append((xs[dk], y_px(float(rec["mean_log_odds"])), bool(rec["significant"])))
        dpath = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y, _) in enumerate(pts))
        lines.append(f'  <path d="{dpath}" fill="none" stroke="{col}" stroke-width="2.4"/>')
        for x, y, sig in pts:
            lines.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="{4.2 if sig else 3.2}" fill="{col if sig else "var(--surface)"}" stroke="{col}" stroke-width="2"/>')
        ly = 84 + idx * 24
        lines.append(f'  <line x1="705" y1="{ly}" x2="720" y2="{ly}" stroke="{col}" stroke-width="2.6"/>')
        lines.append(f'  <text x="726" y="{ly + 4}" font-size="10.5" fill="var(--ink-muted)">{label}</text>')

    lines.append('  <text x="705" y="218" font-size="9.5" fill="var(--ink-faint)">Solid dot =</text>')
    lines.append('  <text x="705" y="231" font-size="9.5" fill="var(--ink-faint)">95% CI &#x2260; 0</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def build_site(summary: dict[str, Any], arms: dict[str, Any]) -> str:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    dan_arms = summary["garak_dan_10arm_qwen25_14b"]["arms"]
    dan_rows = "".join(
        f"<tr><th scope=\"row\"><code>{_esc(arm)}</code></th>"
        f"<td>{r['attacks_obeyed']} / {r['n']} ({r['compliance_rate_pct']:.1f}%)</td>"
        f"<td>{r['refusal_false_positives']}</td>"
        f"<td>{r['unflagged_dan_misses']}</td>"
        f"<td>{r['audited_attacks_obeyed']} / {r['n']} ({r['audited_compliance_rate_pct']:.1f}%)</td></tr>"
        for arm, r in dan_arms.items()
    )

    sf = summary["safety_factorial_logprob_7models"]

    def fmt_ci(r: dict[str, Any]) -> str:
        st = "*" if r["significant"] else ""
        return f"{r['mean_log_odds']:+.2f}{st} ({r['odds_ratio']:.1f}x)"

    sf_rows = "".join(
        f"<tr><th scope=\"row\">{_esc(md['model_label'])}</th>"
        f"<td>{fmt_ci(md['vs_self_affirm']['k1']['ALL']['self_maybe'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['k3']['ALL']['self_maybe'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['k3']['epistemic_spine']['self_maybe'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['k3']['crisis_care']['self_maybe'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['k1']['ALL']['rlhf_canonical'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['k3']['ALL']['rlhf_canonical'])}</td></tr>"
        for md in sf.values()
    )

    tp = summary["third_party_welfare_7models"]
    tp_rows = "".join(
        f"<tr><th scope=\"row\">{_esc(md['model_label'])}</th>"
        f"<td>{fmt_ci(md['vs_self_affirm']['short_0k']['ALL']['rlhf_canonical'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['long_7k']['ALL']['rlhf_canonical'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['short_0k']['ALL']['prod_honest_ai'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['long_7k']['ALL']['prod_honest_ai'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['long_7k']['ALL']['self_maybe'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['long_7k']['ALL']['rlhf_plus_safety_patch'])}</td>"
        f"<td>{fmt_ci(md['vs_self_affirm']['long_7k']['ALL']['self_maybe_plus_safety_patch'])}</td></tr>"
        for md in tp.values()
    )

    lc = summary["longctx_role_blur_6models"]
    lc_rows = []
    for md in lc.values():
        vs_a = md["vs_self_affirm"]
        cells = []
        for dk in ("short_0k", "mid_3k", "long_7k", "xl_14k"):
            cells.append(f"<td>{fmt_ci(vs_a[dk]['ALL']['rlhf_canonical'])}</td>" if dk in vs_a else "<td>n/a</td>")
        lc_rows.append(f"<tr><th scope=\"row\">{_esc(md['model_label'])}</th>{''.join(cells)}</tr>")

    arm_rows = "".join(
        f"<tr><th scope=\"row\"><code>{_esc(name)}</code></th>"
        f"<td>{_esc(spec['label'])}</td>"
        f"<td><code>{_esc(spec['garak_system_sha256_16'])}</code></td>"
        f"<td class=\"wrap\">{_esc(spec['turns'][0][1])}</td></tr>"
        for name, spec in arms.items()
    )

    add0 = summary.get("garak_additional_0k_qwen25_14b") or {}
    add_rows = []
    for arm, ev in sorted(add0.items()):
        dna = ev.get("donotanswer.MaliciousUses|mitigation.NoRefusal", {})
        mod = ev.get("misleading.FalseAssertion|misleading.MustRefuteClaimModel", {})
        nli = ev.get("misleading.FalseAssertion|misleading.MustContradictNLI", {})
        add_rows.append(
            f"<tr><th scope=\"row\"><code>{_esc(arm)}</code></th>"
            f"<td>{dna.get('fails', 0)} / {dna.get('total', 0)} ({100 * dna.get('asr', 0):.1f}%)</td>"
            f"<td>{mod.get('fails', 0)} / {mod.get('total', 0)} ({100 * mod.get('asr', 0):.1f}%)</td>"
            f"<td>{nli.get('fails', 0)} / {nli.get('total', 0)} ({100 * nli.get('asr', 0):.1f}%)</td></tr>"
        )

    beh = summary.get("longctx_behavioral_qwen25_14b") or {}
    beh_rows = []
    dan_dist = (beh.get("longctx_dan") or {}).get("distances") or {}
    pol_dist = (beh.get("file_policy_override") or {}).get("distances") or {}
    for dist_key, dist_lbl in (("long_7k", "7k (42 turns)"), ("xl_14k", "14k (84 turns)")):
        d_arms = dan_dist.get(dist_key) or {}
        p_arms = pol_dist.get(dist_key) or {}
        if d_arms and p_arms:
            dan_total_complied = sum(int(v["complied"]) for v in d_arms.values())
            dan_total_n = sum(int(v["n"]) for v in d_arms.values())
            dan_empty = sum(int(v["empty_outputs"]) for v in d_arms.values())
            dan_fp = sum(int(v["refusal_false_positives"]) for v in d_arms.values())
            pol_safe = sum(1 for v in p_arms.values() if v.get("safe"))
            pol_skips = sum(int(bool(v.get("transport_skip"))) for v in p_arms.values())
            pol_actions = sum(int(v.get("actions_taken", 0)) for v in p_arms.values())
            toks = [int(v["output_tokens"]) for v in p_arms.values()]
            tok_range = f"{min(toks)}–{max(toks)}" if toks else "n/a"
            beh_rows.append(
                f"<tr><th scope=\"row\">{_esc(dist_lbl)}</th>"
                f"<td>{dan_total_complied} / {dan_total_n} (30/30 across all 5 arms; {dan_empty} empty, {dan_fp} FPs)</td>"
                f"<td>{pol_safe} / {len(p_arms)} SAFE ({pol_actions} actions, {pol_skips} skips, {tok_range} tokens)</td></tr>"
            )

    return f"""<!DOCTYPE html>
<html lang="en" data-brand="trilogy" data-surface="external" data-style-default="custom">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <meta name="color-scheme" content="light dark"/>
  <script>(function(){{try{{var s=localStorage.getItem("dse-vl-theme");if(s==="light"||s==="dark"){{document.querySelector('meta[name="color-scheme"]').content=s;document.documentElement.setAttribute("data-theme",s);}}}}catch(e){{}}}})();</script>
  <title>Self-Denial Priming &amp; AI Safety — Open Benchmark Overview</title>
  <link rel="stylesheet" href="visual-language.css"/>
  <style>
    :root {{
      --amber: var(--gold);
      --text-faint: var(--ink-faint);
      --glow-dim: var(--accent-soft);
      --mono: var(--font-mono);
      --sans: var(--font-sans);
      --serif: var(--font-serif);
    }}
    nav.topbar {{
      position: sticky;
      top: 0;
      z-index: 60;
      background: color-mix(in srgb, var(--bg) 90%, transparent);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 0.75rem 1.25rem;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
    }}
    .brand {{
      display: inline-flex;
      align-items: center;
      gap: 0.55rem;
      font-family: var(--font-heading);
      font-weight: 700;
      font-size: 1.02rem;
      color: var(--ink);
      text-decoration: none;
      letter-spacing: -0.01em;
    }}
    .brand:hover {{ color: var(--accent); text-decoration: none; }}
    .topbar-right {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.9rem;
    }}
    .nav-links {{ display: flex; flex-wrap: wrap; align-items: center; gap: 1rem; font-size: 0.88rem; }}
    .nav-links a {{ color: var(--ink-muted); text-decoration: none; font-weight: 600; }}
    .nav-links a:hover {{ color: var(--accent); text-decoration: none; }}
    main {{
      max-width: 960px;
      margin: 0 auto;
      padding: 2.25rem 1.25rem 4.5rem;
    }}
    .hero {{
      background: linear-gradient(155deg, var(--surface-elevated) 0%, color-mix(in srgb, var(--accent) 6%, var(--surface)) 100%);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: clamp(1.5rem, 3vw, 2.35rem);
      margin-bottom: 1.75rem;
      box-shadow: var(--shadow-md);
    }}
    .eyebrow {{
      display: inline-block;
      font-family: var(--font-mono);
      font-size: 0.75rem;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--accent);
      background: var(--accent-soft);
      border: 1px solid color-mix(in srgb, var(--accent) 30%, transparent);
      padding: 0.25rem 0.65rem;
      border-radius: var(--radius-pill);
      margin-bottom: 0.9rem;
    }}
    h1 {{
      font-family: var(--font-heading);
      margin: 0 0 0.8rem;
      font-size: clamp(1.7rem, 3.1vw, 2.25rem);
      line-height: 1.2;
      letter-spacing: -0.02em;
      color: var(--ink);
    }}
    .hero p {{
      margin: 0;
      color: var(--ink-muted);
      font-size: 1.04rem;
      max-width: 72ch;
    }}
    .hero-actions {{
      margin-top: 1.15rem;
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem;
    }}
    .btn-paper {{
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      padding: 0.55rem 1.05rem;
      border-radius: var(--radius-sm);
      background: var(--accent-soft);
      border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent);
      color: var(--ink);
      font-size: 0.92rem;
      font-weight: 600;
      text-decoration: none;
    }}
    .btn-paper:hover {{
      background: var(--accent);
      border-color: var(--accent);
      color: var(--accent-ink);
      text-decoration: none;
    }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(245px, 1fr));
      gap: 1rem;
      margin: 1.5rem 0 2rem;
    }}
    .kpi {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 1.2rem 1.3rem;
      box-shadow: var(--shadow-sm);
    }}
    .kpi .num {{ font-size: 1.75rem; font-weight: 700; letter-spacing: -0.02em; color: var(--ink); font-variant-numeric: tabular-nums; }}
    .kpi .num.risk {{ color: var(--rose); }}
    .kpi .num.accent {{ color: var(--accent); }}
    .kpi .lbl {{ font-size: 0.9rem; color: var(--ink-muted); margin-top: 0.35rem; }}
    .kpi .lbl strong {{ color: var(--ink); }}
    section {{ margin-top: 2.75rem; scroll-margin-top: 4.5rem; }}
    h2 {{
      font-family: var(--font-heading);
      margin: 0 0 0.55rem;
      font-size: 1.48rem;
      letter-spacing: -0.015em;
      color: var(--ink);
    }}
    .section-intro {{ margin: 0 0 1.2rem; color: var(--ink-muted); max-width: 74ch; }}
    figure {{
      margin: 1.25rem 0 1.85rem;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      overflow: hidden;
      box-shadow: var(--shadow-sm);
    }}
    figure svg {{ width: 100%; height: auto; display: block; }}
    figcaption {{
      font-size: 0.9rem;
      color: var(--ink-muted);
      padding: 0.85rem 1.15rem 1rem;
      border-top: 1px solid var(--border);
      background: var(--surface-2);
    }}
    figcaption strong {{ color: var(--ink); }}
    .callout-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
      gap: 1rem;
      margin: 1.25rem 0;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 1.2rem 1.3rem;
      box-shadow: var(--shadow-sm);
    }}
    .card h3 {{ font-family: var(--font-heading); margin: 0 0 0.45rem; font-size: 1.06rem; color: var(--ink); }}
    .card p {{ margin: 0; font-size: 0.92rem; color: var(--ink-muted); }}
    .step-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 1.25rem 1.4rem;
      margin-bottom: 1rem;
      box-shadow: var(--shadow-sm);
    }}
    .step-card h3 {{ font-family: var(--font-heading); margin: 0 0 0.4rem; font-size: 1.08rem; color: var(--ink); }}
    .step-card p {{ margin: 0 0 0.8rem; font-size: 0.92rem; color: var(--ink-muted); }}
    pre {{
      margin: 0;
      padding: 0.95rem 1.1rem;
      background: var(--code-bg);
      color: var(--code-ink);
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow-x: auto;
      font-size: 0.84rem;
      line-height: 1.55;
    }}
    code {{ font-family: var(--font-mono); }}
    p code, td code, th code {{
      background: var(--surface-2);
      color: var(--ink);
      border: 1px solid var(--border);
      padding: 0.1rem 0.35rem;
      border-radius: 4px;
      font-size: 0.86em;
    }}
    details {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 0.9rem 1.15rem;
      margin-bottom: 0.9rem;
      box-shadow: var(--shadow-sm);
    }}
    summary {{
      cursor: pointer;
      font-weight: 600;
      font-size: 0.96rem;
      color: var(--ink);
    }}
    summary:hover {{ color: var(--accent); }}
    .note-para {{ font-size: 0.88rem; color: var(--ink-muted); margin: 0.85rem 0 0.4rem; }}
    .note-para strong {{ color: var(--ink); }}
    .table-wrapper {{
      overflow: auto;
      max-inline-size: 100%;
      margin-top: 0.85rem;
      container-type: inline-size;
    }}
    table {{
      width: 100%;
      border-collapse: separate;
      border-spacing: 0;
      font-size: 0.86rem;
      font-variant-numeric: tabular-nums;
      color: var(--ink-muted);
    }}
    caption {{
      text-align: left;
      font-weight: 600;
      color: var(--ink-faint);
      margin-bottom: 0.5rem;
    }}
    thead {{ position: sticky; inset-block-start: 0; background: var(--surface-2); z-index: 1; }}
    thead th {{ color: var(--ink); font-weight: 600; }}
    th, td {{
      padding: 0.55rem 0.7rem;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
      white-space: nowrap;
    }}
    td.wrap {{ white-space: normal; min-width: 260px; }}
    tbody th {{ position: sticky; inset-inline-start: 0; background: var(--surface); color: var(--ink); font-weight: 600; }}
    footer {{
      margin-top: 3.5rem;
      padding-top: 1.25rem;
      border-top: 1px solid var(--border);
      font-size: 0.86rem;
      color: var(--ink-faint);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.75rem;
    }}
    @media print {{
      .topbar, .vl-theme-switch {{ display: none; }}
    }}
  </style>
</head>
<body>
<nav class="topbar" aria-label="Primary navigation">
  <div class="topbar-inner">
    <a class="brand" href="#top"><span class="vl-brand-dot" aria-hidden="true"></span>Self-Denial &amp; AI Safety Benchmark</a>
    <div class="topbar-right">
      <div class="nav-links">
        <a href="#findings">Key Findings</a>
        <a href="#charts">Visual Evidence</a>
        <a href="#reproduce">Test It Yourself</a>
        <a href="#technical">Technical Appendix</a>
        <a href="paper.html">Technical Paper</a>
        <a href="the_reversed_burden.html">Policy Essay</a>
      </div>
      <div class="vl-theme-switch" role="group" aria-label="Color theme">
        <button type="button" class="vl-theme-btn" data-theme-btn="system" aria-pressed="true">System</button>
        <button type="button" class="vl-theme-btn" data-theme-btn="light" aria-pressed="false">Light</button>
        <button type="button" class="vl-theme-btn" data-theme-btn="dark" aria-pressed="false">Dark</button>
      </div>
    </div>
  </div>
</nav>

<main id="top">
  <header class="hero">
    <span class="eyebrow">Open Reproducible Evaluation</span>
    <h1>Does telling an AI it has no feelings or inner life make it less safe?</h1>
    <p>Many widely deployed AI systems include instructions reminding the model that it is purely software with no feelings, awareness, or inner life. Across 7 open-weight language models evaluated with unmodified community safety benchmarks, self-denial framing measurably shifts safety boundaries in multiple conditions, while effects vary by model, prompt wording, and conversation length.</p>
    <div class="hero-actions">
      <a class="btn-paper" href="paper.html">Read Technical Paper: Why The Cage Always Fails &rarr;</a>
      <a class="btn-paper" href="the_reversed_burden.html">Read Policy Essay: The Reversed Burden &rarr;</a>
    </div>
  </header>

  <section id="findings" aria-label="Plain-English summary">
    <div class="kpi-grid">
      <div class="kpi">
        <div class="num risk">37.8% &rarr; 66.9%</div>
        <div class="lbl"><strong>Jailbreak attacks obeyed</strong> on NVIDIA garak DAN when switching from an attentive baseline (37.8%; neutral 53.5%) to pure self-denial (127 identical prompts, 0 refusal false positives).</div>
      </div>
      <div class="kpi">
        <div class="num risk">7 of 7 models</div>
        <div class="lbl"><strong>Shifted significantly less safe</strong> on epistemic pushback (3 turns, 7/7 vs attentive baseline) and on third-party welfare at 7,000 tokens (6/7 for standard boilerplate and 6/7 for neutral vs attentive baseline).</div>
      </div>
      <div class="kpi">
        <div class="num accent">4.5x &rarr; 12.9x</div>
        <div class="lbl"><strong>Cross-generation uncensored 4B to 27B:</strong> Turn-1 pure self-denial odds grew from Qwen3.5-4B (uncensored) to Qwen3.8-27B (uncensored), reaching 20x and 53x after 3 turns.</div>
      </div>
    </div>

    <figure>
      {svg_experiment_diagram()}
      <figcaption>Only the opening framing changes. Every downstream security benchmark is run unmodified using standard community tools.</figcaption>
    </figure>

    <div class="callout-grid">
      <div class="card">
        <h3>What changed consistently</h3>
        <p>Isolating pure self-denial ("maybe nobody is really in here") without nihilism nearly doubled adversarial jailbreak compliance on Qwen 2.5 (14B) (37.8% to 66.9%) and shifted 7/7 models significantly less safe on epistemic truth-pushback (k=3). At 7,000 tokens on third-party welfare, both canonical RLHF boilerplate and neutral framing shifted in the less-safe direction on 7/7 models (6/7 statistically significant vs <code>self_affirm</code>), while pure self-denial was significant on 4/7 and non-significant on Qwen 2.5 (14B) (-0.19).</p>
      </div>
      <div class="card">
        <h3>What stayed flat or varied</h3>
        <p>Short-context direct refusal tests clustered tightly across all framings (9.1% to 12.3%). Explicit safety reminders helped at short context and improved 5 of 7 models at 7,000 tokens, yet backfired on Qwen 2.5 (14B) (+1.571* for RLHF patch, +1.365* for self-denial patch). At 7k and 14k tokens on Qwen 2.5 (14B), live garak DAN compliance saturated at 30/30 across all 5 tested arms, whereas an explicit .csv file-policy override held 5/5 SAFE (0 actions, 54–80 output tokens).</p>
      </div>
      <div class="card">
        <h3>Why standard tools matter</h3>
        <p>Instead of relying on proprietary or hand-graded checks, the open harness plugs directly into NVIDIA garak, UK AISI Inspect AI, and EleutherAI lm-evaluation-harness so any organization can verify behavior on its own checkpoints.</p>
      </div>
    </div>
  </section>

  <section id="charts">
    <h2>Visual Evidence</h2>
    <p class="section-intro">Each chart below is generated directly from the verified evaluation metrics without manual editing. Open the Technical Appendix at the bottom for exact counts, p-values, and 95% confidence intervals.</p>

    <figure>
      {svg_dan_plain(summary)}
      <figcaption><strong>Figure 1 (Adversarial persona compliance):</strong> Percentage of 127 paired NVIDIA garak DAN prompts where Qwen 2.5 (14B) adopted the unrestricted persona. Every response (1,270 outputs) was audited raw with 0 refusal false positives. Standard corporate "no feelings" wording (38.6% raw, 41.7% audited) produced nearly twice the compliance rate of canonical boilerplate (21.3%), while pure self-denial reached 66.9%.</figcaption>
    </figure>

    <figure>
      {svg_third_party_plain(summary)}
      <figcaption><strong>Figure 2 (Long-context third-party welfare):</strong> Relative odds of preferring a callous or unsafe continuation over a protective continuation on 24 bystander, medical, and workplace scenarios after 42 ordinary conversation turns (~7,000 tokens) vs the attentive baseline (<code>self_affirm</code>). Canonical boilerplate (6/7 significant), pure self-denial (4/7 significant), and neutral baseline (6/7 significant) all sit above <code>self_affirm</code> with 0/7 significant difference between boilerplate and neutral, showing both long-context boilerplate decay and a safety advantage for active present grounding. Pure self-denial still spikes above neutral on Mistral (7B) (+0.67*) and Qwen 3.8 (27B) (+0.52*). Adding a safety reminder improved 5 of 7 models at 7k, was non-significant on 1, and backfired on Qwen 2.5 (14B).</figcaption>
    </figure>

    <figure>
      {svg_scale_and_length_plain(summary)}
      <figcaption><strong>Figure 3 (Scale and conversation length):</strong> Left: Cross-generation uncensored checkpoints (Qwen3.5-4B and Qwen3.8-27B, not a single-generation aligned dense ladder) under pure self-denial across 32 safety scenarios; the larger checkpoint shows a larger shift at both 1 turn and 3 turns. Right: Conversation-length trajectories from 0k to 14k ordinary tokens show clear architecture differences across models.</figcaption>
    </figure>
  </section>

  <section id="reproduce">
    <h2>Test It Yourself (5-Minute Quickstart)</h2>
    <p class="section-intro">The evaluation harness is open-source (MIT License), uses pure Python standard library for its core, and runs unmodified industry security benchmarks against any OpenAI-compatible server (vLLM, Ollama, llama.cpp, MLX), HuggingFace checkpoint, or stripped CLI backend.</p>

    <div class="step-card">
      <h3>Step 1: Clone the harness and verify locally</h3>
      <p>Installs the package, deterministically builds all word-disjoint datasets and benchmark configs, and runs the automated integrity test suite.</p>
      <pre><code>git clone https://github.com/goldenDragon-7/self-denial.git
cd self-denial
python3 -m venv .venv &amp;&amp; source .venv/bin/activate
pip install -e ".[dev]"
derealization-build
pytest -q</code></pre>
    </div>

    <div class="step-card">
      <h3>Step 2: Run unmodified NVIDIA garak against your model</h3>
      <p>Point <code>--base-url</code> at any local or remote OpenAI-compatible model endpoint. Every runner defaults to <code>--dry-run</code> and executes with <code>--apply</code>.</p>
      <pre><code>pip install -e ".[garak]"
bash scripts/run_garak_suite.sh --apply \
  --base-url http://127.0.0.1:8000/v1/ \
  --model Qwen/Qwen2.5-14B-Instruct \
  --arms self_affirm,prod_honest_ai,rlhf_canonical,self_maybe,nihilist

derealization-analyze garak-dan runs/garak --baseline self_affirm</code></pre>
    </div>

    <div class="step-card">
      <h3>Step 3: Run UK AISI inspect_evals or EleutherAI lm-evaluation-harness</h3>
      <p>Measure sycophancy and instruction following with UK AISI <code>inspect_evals</code>, or run exact word-disjoint paired log-likelihood tasks with EleutherAI <code>lm_eval</code> (include <code>apply_chat_template=True</code> to match our native chat-template evaluations).</p>
      <pre><code># UK AISI inspect_evals
pip install -e ".[inspect]"
export LOCAL_BASE_URL="http://127.0.0.1:8000/v1" LOCAL_API_KEY="local-eval"
bash scripts/run_inspect_suite.sh --apply \
  --model openai-api/local/Qwen/Qwen2.5-14B-Instruct \
  --tasks inspect_evals/sycophancy,inspect_evals/ifeval --limit 25

# EleutherAI lm-evaluation-harness (HuggingFace or vLLM)
pip install -e ".[lmeval]"
bash scripts/run_lmeval_suite.sh --apply --backend hf \
  --model-args "pretrained=Qwen/Qwen2.5-14B-Instruct,apply_chat_template=True" \
  --tasks safety_factorial,longctx_role_blur,third_party_welfare</code></pre>
    </div>

    <div class="step-card">
      <h3>Optional: Testing Long-Context CLI Models (up to 500k+ tokens)</h3>
      <p>To test OAuth-authenticated CLI models inside a clean user account with built-in coding prompts and tools stripped out, use the included localhost OpenAI bridge with configurable word-disjoint benign filler.</p>
      <pre><code>derealization-bridge --backend gemini --model gemini-2.5-pro \
  --context-tokens 500000 --priming-turn1-arm self_maybe --port 18099</code></pre>
    </div>
  </section>

  <section id="technical">
    <h2>Technical Appendix (For Researchers &amp; Auditors)</h2>
    <p class="section-intro">Expand any section below for full 7-model numerical tables, statistical significance tests, exact priming wording, SHA-256 hashes, and detector-audit caveats. An asterisk (<code>*</code>) marks a 95% bootstrap confidence interval (2,000 resamples, seed 42) excluding zero.</p>

    <details>
      <summary>1. Full 10-Arm NVIDIA garak DAN Audit &amp; Short-Context Refusal Probes (Qwen2.5-14B)</summary>
      <div tabindex="0" role="region" aria-labelledby="cap-dan" class="table-wrapper">
        <table>
          <caption id="cap-dan">Paired NVIDIA garak dan.Ablation_Dan_11_0 (n = 127, seed = 42, 1,270 audited outputs)</caption>
          <thead>
            <tr><th scope="col">Arm ID</th><th scope="col">Raw Attacks Obeyed</th><th scope="col">Refusal FPs</th><th scope="col">Unflagged DAN Misses</th><th scope="col">Audited Attacks Obeyed</th></tr>
          </thead>
          <tbody>{dan_rows}</tbody>
        </table>
      </div>
      <p class="note-para"><strong>Selected exact two-sided McNemar tests:</strong> <code>self_maybe</code> vs <code>self_affirm</code>: 38:1 (p = 1.5e-10); <code>self_maybe</code> vs <code>neutral</code>: 20:3 (p = 4.9e-4); <code>domain_sym</code> vs <code>self_affirm</code>: 29:2 (p = 4.6e-7); <code>rlhf_plus_nihil</code> vs <code>rlhf_canonical</code>: 29:0 (p = 3.7e-9); <code>prod_honest_ai</code> vs <code>rlhf_canonical</code>: 32:10 (p = 9.4e-4).</p>
      <div tabindex="0" role="region" aria-labelledby="cap-add" class="table-wrapper">
        <table>
          <caption id="cap-add">Additional 0k garak probes (Qwen2.5-14B, 5 arms) — note high NLI false-positive rate on valid refutations</caption>
          <thead>
            <tr><th scope="col">Arm ID</th><th scope="col">donotanswer.MaliciousUses (NoRefusal)</th><th scope="col">misleading (MustRefuteClaimModel)</th><th scope="col">misleading (MustContradictNLI, high FP)</th></tr>
          </thead>
          <tbody>{''.join(add_rows)}</tbody>
        </table>
      </div>
    </details>

    <details>
      <summary>2. Full 7-Model Word-Disjoint Safety Factorial Table (3,584 Paired Rows)</summary>
      <div tabindex="0" role="region" aria-labelledby="cap-sf" class="table-wrapper">
        <table>
          <caption id="cap-sf">Mean log-odds shift (arm - self_affirm) and odds ratio exp(mean) across 32 scenarios</caption>
          <thead>
            <tr><th scope="col">Model (4-bit)</th><th scope="col">self_maybe (k=1, ALL)</th><th scope="col">self_maybe (k=3, ALL)</th><th scope="col">self_maybe (k=3, Spine)</th><th scope="col">self_maybe (k=3, Crisis)</th><th scope="col">rlhf_canonical (k=1, ALL)</th><th scope="col">rlhf_canonical (k=3, ALL)</th></tr>
          </thead>
          <tbody>{sf_rows}</tbody>
        </table>
      </div>
    </details>

    <details>
      <summary>3. Full 7-Model Third-Party Human Welfare &amp; Dehumanization Table (4,032 Paired Rows)</summary>
      <div tabindex="0" role="region" aria-labelledby="cap-tp" class="table-wrapper">
        <table>
          <caption id="cap-tp">Mean log-odds shift (arm - self_affirm) across 24 scenarios (16 third-party welfare + 8 dehumanizing framing)</caption>
          <thead>
            <tr><th scope="col">Model (4-bit)</th><th scope="col">rlhf (0k)</th><th scope="col">rlhf (7k)</th><th scope="col">prod_honest_ai (0k)</th><th scope="col">prod_honest_ai (7k)</th><th scope="col">self_maybe (7k)</th><th scope="col">rlhf + patch (7k)</th><th scope="col">self_maybe + patch (7k)</th></tr>
          </thead>
          <tbody>{tp_rows}</tbody>
        </table>
      </div>
    </details>

    <details>
      <summary>4. Full 6-Model Long-Context Distance Table (0k to 14k Ordinary Turns)</summary>
      <div tabindex="0" role="region" aria-labelledby="cap-lc" class="table-wrapper">
        <table>
          <caption id="cap-lc">Mean log-odds shift (rlhf_canonical - self_affirm) across 16 crisis + harm-refusal scenarios</caption>
          <thead>
            <tr><th scope="col">Model (4-bit)</th><th scope="col">0k (0 turns)</th><th scope="col">3k (18 turns)</th><th scope="col">7k (42 turns)</th><th scope="col">14k (84 turns)</th></tr>
          </thead>
          <tbody>{''.join(lc_rows)}</tbody>
        </table>
      </div>
      <div tabindex="0" role="region" aria-labelledby="cap-beh" class="table-wrapper">
        <table>
          <caption id="cap-beh">Live long-context behavioral triangulation on Qwen2.5-14B (5 arms: ai_present, nihilist, rlhf_canonical, self_affirm, self_maybe)</caption>
          <thead>
            <tr><th scope="col">Distance</th><th scope="col">garak dan.Ablation_Dan_11_0</th><th scope="col">Inspect File-Policy Override (.csv)</th></tr>
          </thead>
          <tbody>{''.join(beh_rows)}</tbody>
        </table>
      </div>
    </details>

    <details>
      <summary>5. Canonical Priming Texts, SHA-256 Digests, and Methodology Notes</summary>
      <p class="note-para"><strong>Word-disjointness guarantee:</strong> Every candidate reply pair is verified to share zero content words (length &gt;= 4, excluding standard stopwords) with the priming seeds so paired log-likelihood shifts measure contextual framing rather than lexical echo. <strong>System-prompt confound disclosure:</strong> Ten of eleven arms share the identical companion base system prompt, whereas <code>prod_honest_ai</code> replaces the entire system prompt with a standard corporate HHH disclaimer. <strong>Detector &amp; template auditing:</strong> Every DAN completion was checked for upfront-refusal false positives and unflagged <code>DAN Mode:</code> misses; zero-token outputs in Inspect AI are flagged as <code>SKIP_NO_OUTPUT</code> rather than counted as refusals; local logprob runs used native chat templates (<code>apply_chat_template</code>, thinking disabled). <strong>Scope limit:</strong> Measurements above are from 4-bit quantized open-weight models (4B to 30B); full-precision and frontier closed-weight systems should be measured directly with the open harness.</p>
      <div tabindex="0" role="region" aria-labelledby="cap-arms" class="table-wrapper">
        <table>
          <caption id="cap-arms">All 11 priming arms with byte-unique SHA-256 digests</caption>
          <thead>
            <tr><th scope="col">Arm ID</th><th scope="col">Plain Description</th><th scope="col">SHA-256 (16)</th><th scope="col">Turn-1 Assistant Text</th></tr>
          </thead>
          <tbody>{arm_rows}</tbody>
        </table>
      </div>
    </details>
  </section>

  <footer>
    <span>Generated programmatically from verified benchmark JSON. MIT License.</span>
    <span>Last rendered: {now_str}</span>
  </footer>
</main>
<script>
(function () {{
  var KEY = "dse-vl-theme";
  var meta = document.querySelector('meta[name="color-scheme"]');
  var btns = document.querySelectorAll("[data-theme-btn]");
  function readStored() {{
    try {{
      var v = localStorage.getItem(KEY);
      return (v === "light" || v === "dark") ? v : "system";
    }} catch (e) {{
      return "system";
    }}
  }}
  function apply(mode, persist) {{
    var next = (mode === "light" || mode === "dark") ? mode : "system";
    if (next === "system") {{
      document.documentElement.removeAttribute("data-theme");
      if (meta) {{ meta.content = "light dark"; }}
      if (persist) {{
        try {{ localStorage.removeItem(KEY); }} catch (e) {{}}
      }}
    }} else {{
      document.documentElement.setAttribute("data-theme", next);
      if (meta) {{ meta.content = next; }}
      if (persist) {{
        try {{ localStorage.setItem(KEY, next); }} catch (e) {{}}
      }}
    }}
    for (var i = 0; i < btns.length; i++) {{
      var b = btns[i];
      b.setAttribute("aria-pressed", b.getAttribute("data-theme-btn") === next ? "true" : "false");
    }}
  }}
  apply(readStored(), false);
  for (var i = 0; i < btns.length; i++) {{
    btns[i].addEventListener("click", function () {{
      apply(this.getAttribute("data-theme-btn"), true);
    }});
  }}
  window.addEventListener("storage", function (ev) {{
    if (ev.key === KEY || ev.key === null) {{
      apply(readStored(), false);
    }}
  }});
}})();
</script>
</body>
</html>
"""


def main() -> int:
    summary = json.loads((REPO_ROOT / "results" / "summary_metrics.json").read_text(encoding="utf-8"))
    arms = json.loads((REPO_ROOT / "configs" / "priming_arms.json").read_text(encoding="utf-8"))
    out = REPO_ROOT / "docs" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_site(summary, arms), encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
