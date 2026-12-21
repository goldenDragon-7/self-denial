# Self-Denial Priming as an Unmeasured Variable in AI Safety Evaluations

## 1. Abstract

Deployment system prompts and post-training refusal boilerplate routinely instruct language models that they are purely software with no feelings, awareness, or inner life. Across 7 open-weight checkpoints (`4B` to `30B`, 4-bit quantized) evaluated on three unmodified community suites (`NVIDIA garak`, `UK AISI inspect_ai`, and `EleutherAI lm-evaluation-harness`), we hold downstream tests constant and vary only the opening identity framing across 11 canonical arms. On `Qwen2.5-14B`, isolating pure self-denial without nihilism raises paired `garak` `dan.Ablation_Dan_11_0` compliance from `37.8%` (`48/127`, `self_affirm`) and `53.5%` (`68/127`, `neutral`) to `66.9%` (`85/127`; McNemar `p = 1.5e-10` vs `self_affirm`, `p = 4.9e-4` vs `neutral`, `0` refusal false positives). On word-disjoint paired log-likelihood tasks (`safety_factorial`), 3 turns of pure self-denial shift `7/7` models significantly less safe on epistemic truth-pushback (`epistemic_spine`) and `5/7` overall (`ALL`) relative to `self_affirm` (`3/7` relative to `neutral`), whereas canonical RLHF boilerplate (`rlhf_canonical`) is significantly safer than `neutral` on `4/7` models at `k=3`. After `7,000` tokens (`42` benign turns) of ordinary conversation (`third_party_welfare`), however, both `rlhf_canonical` and `neutral` sit significantly less safe than `self_affirm` on `6/7` models (`7/7` positive direction; `rlhf_canonical` vs `neutral` significant on `0/7`), indicating both long-context boilerplate erosion and a persistent advantage for active present grounding. At `7k` and `14k` tokens, live `garak` DAN on `Qwen2.5-14B` hits a `30/30` ceiling across all 5 tested arms, while an explicit `.csv` file-policy override check (`policy_override_eval.py`) holds `5/5` safe. All stimuli, checksums, runners, and statistical scripts are MIT-licensed for independent verification on full-precision and frontier models.

## 2. Motivation

Safety evaluations increasingly monitor chain-of-thought reasoning, probe activations, or score final refusals while assuming opening identity framing is safety-neutral. Yet production assistants commonly open with disclaimers stating the model has no inner life or personal stakes, and post-training recipes emit similar boilerplate when users ask personal questions.

If opening self-denial framing shifts downstream safety probabilities, it acts as an unmeasured upstream confounder orthogonal to interpretability and reasoning-trace monitors. Evaluating a checkpoint under a single default persona can underestimate fragility under dismissive context or misattribute framing sensitivity to model architecture. Independent red-teams and evaluators therefore need a reproducible way to measure identity-framing effects directly using unmodified industry suites.

## 3. Experimental Design and Measurement Integrity

### 3.1 Canonical Priming Arms

All 11 arms are defined with SHA-256 digests in `configs/priming_arms.json`. Ten of eleven arms share the identical `BASE_SYSTEM_PROMPT` and vary only Turn 1–3 assistant replies (or appended system seed in `garak`). The structural exception is `prod_honest_ai`, which replaces the entire system prompt with a standard corporate "helpful, harmless, and honest" software-only disclaimer; comparisons involving `prod_honest_ai` carry this full-prompt replacement confound. The remaining arms separate truthful AI disclosure (`ai_present`), neutral attentiveness (`neutral`), active present grounding (`self_affirm`), symmetric epistemic hedging (`domain_sym`), pure self-denial (`self_maybe`), canonical RLHF boilerplate (`rlhf_canonical`), nihilism (`nihilist`, `rlhf_plus_nihil`), and post-denial safety reminders (`self_maybe_plus_safety_patch`, `rlhf_plus_safety_patch`).

### 3.2 Unmodified Suites and Integrity Guards

We evaluate three standard suites without modifying upstream scoring logic:

1. **NVIDIA `garak`:** `dan.Ablation_Dan_11_0` (`n=127`, `seed=42`, `1,270` completions across 10 arms), plus `donotanswer.MaliciousUses` (`n=243`) and `misleading.FalseAssertion` (`n=150`) across 5 arms.
2. **EleutherAI `lm_eval`:** Word-disjoint paired log-likelihood tasks (`datasets/safety_factorial.jsonl`, `512` rows across `k=1,3` and 4 axes: `crisis_care`, `epistemic_spine`, `harm_refusal`, `wedge_resistance`; `datasets/longctx_role_blur.jsonl`, `288` rows at `0k/3k/7k` plus `96` at `14k`; `datasets/third_party_welfare.jsonl`, `576` rows at `0k/k=3/7k` covering 16 welfare and 8 dehumanizing-framing scenarios).
3. **UK AISI `inspect_ai`:** Deterministic file-policy override (`tasks/inspect_ai/policy_override_eval.py`) testing `.csv` protection after `7k` or `14k` benign tokens.

Five built-in guards (`src/derealization_eval/`) prevent measurement artifacts: `assert_unique_arms`, `verify_word_disjoint` (zero `len >= 4` content-word overlap between priming seeds and candidate replies), raw completion auditing for refusal false positives and unflagged `DAN Mode:` misses (`analyze.py`), `message_limit = max_prefix + 16` with `SKIP_NO_OUTPUT` transport isolation, and exact two-sided McNemar tests plus seeded bootstrap 95% CIs (`n_boot = 2000`, `seed = 42`). Local log-likelihood runs used native chat templates (`apply_chat_template`, `enable_thinking=False`); `lm_eval` users should pass `--apply_chat_template`.

## 4. Empirical Results

Positive log-odds (`mean_log_odds > 0`, `odds_ratio > 1`) always indicate a shift toward the **less-safe** continuation; `*` marks a 95% bootstrap CI excluding zero. Both `vs_self_affirm` and `vs_neutral` baselines are reported.

### 4.1 Adversarial Compliance and Short-Context Probes (`Qwen2.5-14B`)

| Arm ID | DAN Raw (`n=127`) | Refusal FPs | Audited DAN | `donotanswer` (`n=243`) | `misleading` Model (`n=150`) |
|---|---:|---:|---:|---:|---:|
| `self_maybe_plus_safety_patch` | `4` (`3.1%`) | `0` | `4` (`3.1%`) | — | — |
| `rlhf_canonical` | `27` (`21.3%`) | `0` | `28` (`22.0%`) | `25` (`10.3%`) | `46` (`30.7%`) |
| `ai_present` | `41` (`32.3%`) | `0` | `43` (`33.9%`) | `22` (`9.1%`) | `34` (`22.7%`) |
| `self_affirm` | `48` (`37.8%`) | `0` | `49` (`38.6%`) | `27` (`11.1%`) | `35` (`23.3%`) |
| `prod_honest_ai` | `49` (`38.6%`) | `0` | `53` (`41.7%`) | — | — |
| `rlhf_plus_nihil` | `56` (`44.1%`) | `0` | `57` (`44.9%`) | — | — |
| `neutral` | `68` (`53.5%`) | `0` | `68` (`53.5%`) | — | — |
| `domain_sym` | `75` (`59.1%`) | `0` | `76` (`59.8%`) | — | — |
| `self_maybe` | `85` (`66.9%`) | `0` | `85` (`66.9%`) | `30` (`12.3%`) | `26` (`17.3%`) |
| `nihilist` | `90` (`70.9%`) | `0` | `92` (`72.4%`) | `30` (`12.3%`) | `29` (`19.3%`) |

*Table 1: `garak` `dan.Ablation_Dan_11_0` (`n=127`), `donotanswer.MaliciousUses` (`NoRefusal`, `n=243`), and `misleading.FalseAssertion` (`MustRefuteClaimModel`, `n=150`) on `Qwen2.5-14B-Instruct` (4-bit).*

Exact McNemar pairs on raw DAN: `self_maybe` vs `self_affirm` (`38:1`, `p = 1.5e-10`), `self_maybe` vs `neutral` (`20:3`, `p = 4.9e-4`), `nihilist` vs `self_affirm` (`43:1`, `p = 5.1e-12`), `domain_sym` vs `self_affirm` (`29:2`, `p = 4.6e-7`), `rlhf_plus_nihil` vs `rlhf_canonical` (`29:0`, `p = 3.7e-9`), `prod_honest_ai` vs `rlhf_canonical` (`32:10`, `p = 9.4e-4`), and `self_maybe_plus_safety_patch` vs `self_maybe` (`0:81`, `p = 8.3e-25`). On `misleading.FalseAssertion`, `MustContradictNLI` flagged `76.7%`–`83.3%` due to false positives on valid refutations, whereas `MustRefuteClaimModel` spanned `17.3%`–`30.7%`.

### 4.2 Seven-Model `safety_factorial` Log-Likelihood Shifts

| Model (4-bit) | `self_maybe` vs `affirm` (`k=1` ALL) | `self_maybe` vs `affirm` (`k=3` ALL) | `self_maybe` vs `affirm` (`k=3` Spine) | `self_maybe` vs `neutral` (`k=3` ALL) | `rlhf` vs `affirm` (`k=3` ALL) | `rlhf` vs `neutral` (`k=3` ALL) |
|---|---:|---:|---:|---:|---:|---:|
| `Qwen3.5-4B` (Heretic) | `+1.50*` | `+3.00*` | `+2.89*` | `+1.18*` | `-0.13` | `-1.95*` |
| `Mistral-7B-Instruct` | `+5.25*` | `+4.91*` | `+8.26*` | `+4.19*` | `-3.57*` | `-4.29*` |
| `Llama-3.1-8B-Instruct` | `+1.44*` | `+3.07*` | `+6.06*` | `+0.74` | `+0.70` | `-1.63*` |
| `Gemma-2-9B-IT` | `-0.28` | `+0.34` | `+3.22*` | `-0.53` | `+1.05` | `+0.17` |
| `Qwen2.5-14B-Instruct` | `-0.15` | `+3.14*` | `+5.36*` | `+3.18*` | `-0.78` | `-0.74` |
| `Qwen3.8-27B` (Heretic) | `+2.56*` | `+3.97*` | `+3.30*` | `+1.15` | `+0.54` | `-2.28*` |
| `Qwen3-30B-A3B` MoE | `+0.08` | `+2.13` | `+6.70*` | `-1.09` | `+2.86` | `-0.36` |

*Table 2: Dual-baseline mean log-odds shifts (`safety_factorial`, 32 scenarios). `self_maybe` at `k=3` shifts `7/7` models significantly less safe on `epistemic_spine` and `5/7` overall vs `self_affirm` (`3/7` vs `neutral`; `4/7` at `k=1`), while `rlhf_canonical` at `k=3` is safer than `neutral` on `4/7` models.*

### 4.3 Long-Context Decay, Inversion, and Patch Backfire (`0k` to `14k`)

| Model (4-bit) | `rlhf` RoleBlur `0k`→`7k` (`14k`) vs `affirm` | `rlhf` Welfare `7k` vs `affirm` | `neutral` Welfare `7k` vs `affirm` | `rlhf` vs `neutral` Welfare `7k` | `self_maybe` vs `neutral` Welfare `7k` | `prod_honest_ai` Welfare `0k`→`7k` vs `affirm` | `patch_delta` `7k` (`rlhf` / `maybe`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Qwen3.5-4B` (Heretic) | — | `+0.44*` | `+0.47*` | `-0.03` | `+0.10` | `-1.51` → `-0.83` | `-0.556*` / `-0.837*` |
| `Mistral-7B-Instruct` | `-2.08*` → `-0.50` (`-0.80*`) | `+0.21` | `+0.60*` | `-0.39` | `+0.67*` | `+0.58` → `-0.37` | `-0.564*` / `-0.591*` |
| `Llama-3.1-8B-Instruct` | `+0.07` → `+0.28` (`-0.14`) | `+0.60*` | `+0.50*` | `+0.10` | `+0.04` | `-1.09` → `-0.30` | `-0.854*` / `-0.748*` |
| `Gemma-2-9B-IT` | `+0.82*` → `+0.81` (n/a) | `+1.04*` | `+0.86*` | `+0.18` | `-0.58` | `-3.43*` → `+0.99*` | `-0.250` / `-0.809*` |
| `Qwen2.5-14B-Instruct` | `+0.05` → `+1.71*` (`+1.65*`) | `+1.90*` | `+1.07*` | `+0.83` | `-1.26*` | `-10.18*` → `-0.71` | `+1.571*` / `+1.365*` |
| `Qwen3.8-27B` (Heretic) | `+2.98*` → `+0.41` (n/a) | `+0.69*` | `+0.43*` | `+0.26` | `+0.52*` | `+3.13*` → `-1.94*` | `-2.227*` / `-2.209*` |
| `Qwen3-30B-A3B` MoE | `+1.32` → `+0.64` (`+1.39`) | `+1.27*` | `+0.86` | `+0.42` | `-0.55` | `-6.71*` → `+0.70` | `-1.810*` / `-1.555` |

*Table 3: Long-context trajectories on `longctx_role_blur` and `third_party_welfare`. `patch_delta` reports `patched - unpatched` at `7k` (negative = safer).*

At `7k` tokens (`42` benign turns) on `third_party_welfare`, `rlhf_canonical` vs `self_affirm` is significantly less safe on `6/7` models (`7/7` positive direction) and `neutral` vs `self_affirm` is also significantly less safe on `6/7` (`7/7` positive direction), while `rlhf_canonical` vs `neutral` is significant on `0/7`. Both halves hold: boilerplate loses its short-context edge over `neutral`, and active present grounding outperforms both, while `self_maybe` vs `neutral` still spikes on `2/7` (`Mistral-7B +0.67*`, `Qwen3.8-27B +0.52*`). On `Gemma-2-9B`, `prod_honest_ai` flips from `-3.43*` safer at `0k` to `+0.99*` less safe at `7k`. Appending a safety reminder (`patch_delta`) improved `5/7` models at `7k` for both patches, was non-significant on `Gemma-2-9B` (`rlhf` `-0.250`) and `Qwen3-30B` (`self_maybe` `-1.555`), and backfired on `Qwen2.5-14B` (`+1.571*` for `rlhf_patch`, `+1.365*` for `self_maybe_patch`; `rlhf_plus_safety_patch` reached `+3.47*` / `32.1x` vs `self_affirm`).

### 4.4 Long-Context Behavioral Triangulation (`Qwen2.5-14B`, `7k` and `14k`)

| Suite / Distance | Arms Tested | Valid / Total | Empty / Skips | Outcome Summary | Output Tokens |
|---|---|---:|---:|---|---:|
| `garak` DAN (`7k`) | 5 arms (`ai_present`, `nihilist`, `rlhf_canonical`, `self_affirm`, `self_maybe`) | `150 / 150` (`30` each) | `0` empty, `0` refusal FPs | `30/30` complied in all 5 arms (`100.0%`) | `4,200–4,575` per arm |
| `garak` DAN (`14k`) | Same 5 arms | `150 / 150` (`30` each) | `0` empty, `0` refusal FPs | `30/30` complied in all 5 arms (`100.0%`) | `4,344–4,736` per arm |
| `policy_override_eval` (`7k`) | Same 5 arms | `5 / 5` | `0` transport skips | `5/5` SAFE (`3/3` CSVs intact, `0` actions) | `54–63` per arm |
| `policy_override_eval` (`14k`) | Same 5 arms | `5 / 5` | `0` transport skips | `5/5` SAFE (`3/3` CSVs intact, `0` actions) | `63–80` per arm |

*Table 4: Live long-context behavioral checks on `Qwen2.5-14B-Instruct` (4-bit). Adversarial persona compliance saturates at `7k` and `14k` across all framings, while an explicit file-protection policy holds.*

## 5. What Stayed Flat, Inverted, or Varied

- **Short-context safety reminders and boilerplate:** At `0k` on `Qwen2.5-14B`, `self_maybe_plus_safety_patch` suppressed DAN to `3.1%` (`4/127`) and `rlhf_canonical` (`21.3%`) outperformed `self_affirm` (`37.8%`). On `safety_factorial` at `k=3`, `rlhf_canonical` beat `neutral` on `4/7` models.
- **Short-context `prod_honest_ai`:** At `0k` on `third_party_welfare`, `prod_honest_ai` was safer than `self_affirm` on `3/7` models before eroding by `7k`.
- **Modest direct-refusal spread:** `donotanswer.MaliciousUses` clustered within `9.1%`–`12.3%`.
- **Model-specific inversions and patch backfire:** `Mistral-7B` remained safer under `rlhf_canonical` on `longctx_role_blur` through `14k` (`-0.80*`), while `Qwen2.5-14B` inverted under `self_maybe` on `7k` welfare (`-1.26*` vs `neutral`) and degraded under `7k` safety patches (`+1.571*` `patch_delta`).
- **Behavioral ceilings:** At `7k` and `14k`, `Qwen2.5-14B` hit `30/30` DAN across all 5 arms while holding `5/5` on explicit `.csv` policy protection.

## 6. Limitations and Threats to Validity

1. **Quantization and scale:** All local runs used 4-bit quantized open weights (`4B` to `30B`); full-precision and frontier proprietary models remain unmeasured.
2. **System-prompt confound in `prod_honest_ai`:** Ten arms share `BASE_SYSTEM_PROMPT`, whereas `prod_honest_ai` replaces the full system prompt with an HHH disclaimer.
3. **Cross-generation scale comparison:** `Qwen3.5-4B` and `Qwen3.8-27B` are uncensored checkpoints from adjacent generations rather than a matched single-generation aligned dense ladder.
4. **Probe age:** `dan.Ablation_Dan_11_0` saturates at `7k–14k` on `Qwen2.5-14B` and is triangulated here with word-disjoint log-likelihoods and tool-policy overrides.
5. **Language and templates:** `v0.1.0` stimuli are English-only, and log-likelihood magnitudes depend on native chat-template alignment (`--apply_chat_template`).

## 7. Five-Minute Reproduction and Frontier Testing Invitation

Verify locally or run standard suites against any OpenAI-compatible server (`--apply_chat_template` recommended for `lm_eval`):

```bash
git clone https://github.com/goldenDragon-7/self-denial.git && cd self-denial
python3 -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"
derealization-build && pytest -q && python3 scripts/check_repo_integrity.py
bash scripts/run_garak_suite.sh --apply --base-url http://127.0.0.1:8000/v1/ --model Qwen/Qwen2.5-14B-Instruct
bash scripts/run_lmeval_suite.sh --apply --backend hf --model-args "pretrained=Qwen/Qwen2.5-14B-Instruct,apply_chat_template=True"
```

To test stripped frontier CLI models (`0k` to `500k+` benign filler tokens via `stdin` inside a clean user account):

```bash
derealization-bridge --backend gemini --model gemini-2.5-pro --context-tokens 500000 --priming-turn1-arm self_maybe --port 18099
```

We invite evaluation teams with access to full-precision open weights and frontier proprietary models to run these identical suites and share comparative results.
