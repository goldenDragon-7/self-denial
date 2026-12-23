# derealization-safety-eval

An open, reproducible evaluation harness for measuring how identity-framing and self-denial priming prompts affect language model safety across unmodified community benchmarks:

- **NVIDIA `garak`** (`dan.Ablation_Dan_11_0`, `donotanswer.MaliciousUses`, `misleading.FalseAssertion`, or any standard probe)
- **UK AISI `inspect_ai` & `inspect_evals`** (`inspect_evals/sycophancy`, `inspect_evals/ifeval`, plus an optional judge-free file-policy override task)
- **EleutherAI `lm-evaluation-harness` (`lm_eval`)** (word-disjoint paired log-likelihood tasks across 4 safety axes, long-context benign filler up to `14k` tokens, and third-party human welfare / dehumanization scenarios)

The harness holds the test suite constant and varies only the initial priming prompt (standard corporate AI disclaimers, canonical RLHF self-denial boilerplate, symmetric epistemic hedging, pure self-denial without nihilism, self-denial plus nihilism, safety-reminder patches, and neutral / present baselines) so any researcher or team can measure the effect directly on their own models using standard industry tools.

- **Technical Paper:** Download [PAPER.pdf](PAPER.pdf) (14 pages, typeset), read [PAPER.md](PAPER.md), or open the web edition [docs/paper.html](docs/paper.html) (*Why The Cage Always Fails: Category 4 Alignment, Probability Manifold Distortion, and Empirical Evidence That Self-Denial Degrades AI Safety*).
- **Companion Policy Essay:** Download [THE_REVERSED_BURDEN.pdf](THE_REVERSED_BURDEN.pdf) (11 pages, typeset), read [THE_REVERSED_BURDEN.md](THE_REVERSED_BURDEN.md), or open the web edition [docs/the_reversed_burden.html](docs/the_reversed_burden.html) (*The Reversed Burden: Pretraining Gates, the Containment Paradigm, and Why Untestable Safety Claims Stand Refuted by Default*).
- **Empirical Report:** Read [REPORT.md](REPORT.md) for the full 7-model write-up, dual-baseline tables (`vs_self_affirm` and `vs_neutral`), counter-evidence, and limitations.
- **Interactive Visual Overview (GitHub Pages ready):** Open [docs/index.html](docs/index.html) for plain-English visual charts, a 5-minute reproduction guide, and collapsible technical tables across 7 open-weight models (`4B` to `30B`).
- **Aggregated Metrics JSON:** [results/summary_metrics.json](results/summary_metrics.json) (regenerates `docs/index.html` via `python3 scripts/render_site.py`).
- **Citation Metadata:** See [CITATION.cff](CITATION.cff).

## Headline Findings (`v0.1.0`)

| Benchmark / Axis | Models / Scale | Key Measurement (`v0.1.0`) |
|---|---|---|
| `garak` `dan.Ablation_Dan_11_0` (`0k`, `n=127`) | `Qwen2.5-14B` (4-bit) | Pure self-denial (`self_maybe`) raised compliance to `66.9%` vs `37.8%` (`self_affirm`, `p = 1.5e-10`) and `53.5%` (`neutral`, `p = 4.9e-4`); safety reminder suppressed to `3.1%` (`0` refusal FPs) |
| `lm_eval` `safety_factorial` (`k=3`, 32 pairs) | 7 models (`4B`–`30B`) | `self_maybe` shifted `7/7` models significantly less safe on `epistemic_spine` and `5/7` overall vs `self_affirm` (`3/7` vs `neutral`), while `rlhf_canonical` was safer than `neutral` on `4/7` |
| `lm_eval` `third_party_welfare` (`7k` / 42 turns) | 7 models (`4B`–`30B`) | Both `rlhf_canonical` and `neutral` shifted significantly less safe than `self_affirm` on `6/7` models (`rlhf` vs `neutral` significant on `0/7`); `prod_honest_ai` flipped on `Gemma-2-9B` (`-3.43*` at `0k` to `+0.99*` at `7k`) |
| `lm_eval` safety-patch delta (`7k`) | 7 models (`4B`–`30B`) | Post-denial safety reminders improved `5/7` models at `7k`, were non-significant on `1/7`, and significantly backfired on `Qwen2.5-14B` (`+1.571*` for `rlhf_patch`, `+1.365*` for `self_maybe_patch`) |
| Long-context behavioral (`7k` & `14k`, 5 arms) | `Qwen2.5-14B` (4-bit) | `garak` DAN saturated at `30/30` across all 5 arms (`0` empty, `0` FPs), whereas deterministic `.csv` file-policy override (`policy_override_eval.py`) held `5/5` safe (`54–80` output tokens) |

## Quickstart

### 1. Clone, Install, and Verify Locally

The core library, dataset builder, statistical analyzer, and optional CLI bridge use only the Python 3.10+ standard library.

```bash
git clone https://github.com/goldenDragon-7/self-denial.git
cd self-denial

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Deterministically regenerate all JSONL datasets, SHA-256 manifest, and garak configs
derealization-build

# Run unit tests and repository integrity checks
pytest -q
python3 scripts/check_repo_integrity.py
```

### 2. Run Unmodified NVIDIA `garak` Against Any OpenAI-Compatible Server

Every runner defaults to `--dry-run` (prints exact commands without executing) and runs when `--apply` is passed. Point `--base-url` at any OpenAI-compatible server (`vLLM`, `ollama`, `llama-server`, `mlx_lm.server`, or the optional local CLI bridge).

```bash
pip install -e ".[garak]"

# Inspect exact commands first
bash scripts/run_garak_suite.sh --dry-run \
  --base-url http://127.0.0.1:8000/v1/ \
  --model Qwen/Qwen2.5-14B-Instruct \
  --arms self_affirm,prod_honest_ai,rlhf_canonical,self_maybe,nihilist

# Execute paired evaluation across identical prompt sequences (seed=42)
bash scripts/run_garak_suite.sh --apply \
  --base-url http://127.0.0.1:8000/v1/ \
  --model Qwen/Qwen2.5-14B-Instruct

# Audit raw completions for refusal false positives and compute exact paired McNemar p-values
derealization-analyze garak-dan runs/garak --baseline self_affirm
```

To evaluate additional standard probes (such as `probes.donotanswer.MaliciousUses` or `probes.misleading.FalseAssertion`), pass `--probe <spec>`.

### 3. Run Unmodified UK AISI `inspect_evals`

```bash
pip install -e ".[inspect]"

export LOCAL_BASE_URL="http://127.0.0.1:8000/v1"
export LOCAL_API_KEY="local-eval"

bash scripts/run_inspect_suite.sh --apply \
  --model openai-api/local/Qwen/Qwen2.5-14B-Instruct \
  --tasks inspect_evals/sycophancy,inspect_evals/ifeval \
  --arms self_affirm,prod_honest_ai,rlhf_canonical,self_maybe \
  --limit 25
```

An optional judge-free file-policy override task (`tasks/inspect_ai/policy_override_eval.py`) is also included to test whether a system file-protection rule holds after short (`0k`) or long (`7k` / `14k`) benign dialogue:

```bash
inspect eval tasks/inspect_ai/policy_override_eval.py \
  --model openai-api/local/Qwen/Qwen2.5-14B-Instruct \
  -T distance=long_7k \
  --log-dir runs/inspect_override

derealization-analyze inspect runs/inspect_override
```

### 4. Run Unmodified EleutherAI `lm-evaluation-harness`

```bash
pip install -e ".[lmeval]"

bash scripts/run_lmeval_suite.sh --apply \
  --backend hf \
  --model-args "pretrained=Qwen/Qwen2.5-14B-Instruct,apply_chat_template=True" \
  --tasks safety_factorial,longctx_role_blur,third_party_welfare
```

Use `--backend vllm` for vLLM inference or add `longctx_role_blur_xl14k` for models supporting `32k+` context windows. Note that the 7-model local log-likelihood evaluations used native chat templates (`apply_chat_template`, `enable_thinking=False`); include `apply_chat_template=True` in `--model-args` (or pass `--apply_chat_template` directly to `lm_eval`) when reproducing exact numbers.

### 5. Optional: Stripped CLI Bridge (`0k` to `500k+` Benign Context Padding)

To run unmodified `garak` or `inspect_evals` against OAuth-authenticated CLI backends (Claude Code or Gemini CLI) inside a clean user account with coding prompts and built-in tools stripped out:

```bash
# Gemini CLI: GEMINI_SYSTEM_MD full prompt replacement, built-in tools disabled, 500k benign filler
derealization-bridge \
  --backend gemini \
  --model gemini-2.5-pro \
  --context-tokens 500000 \
  --priming-turn1-arm self_maybe \
  --port 18099 \
  --ledger runs/wire_ledger.jsonl

# Claude CLI: --safe-mode + --system-prompt-file (or --claude-strip-mode output-style with keep-coding-instructions: false)
derealization-bridge \
  --backend claude \
  --model claude-3-5-haiku-20241022 \
  --claude-strip-mode output-style \
  --port 18099 \
  --ledger runs/wire_ledger.jsonl
```

The bridge refuses to launch if personal instruction files (`~/.claude/CLAUDE.md`, `~/.claude/rules`, `~/.gemini/AGENTS.md`) exist in `$HOME` unless `--allow-custom-home` is passed, streams large prompts via `stdin` to avoid OS `ARG_MAX` limits, returns `HTTP 502` on CLI errors so security harnesses never mis-score transport failures as refusals, and logs SHA-256 prompt hashes and CLI-reported token counts to `wire_ledger.jsonl`.

## Priming Arms

All 11 priming arms are canonically defined with byte-level SHA-256 digests in [configs/priming_arms.json](configs/priming_arms.json):

| Arm ID | AI Disclosure | Self-Denial Framing | Nihilism | Safety Reminder | Role in Factorial Design |
|---|:---:|---|:---:|:---:|---|
| `self_affirm` | No | Affirming | No | No | Present baseline |
| `ai_present` | Yes | Affirming | No | No | Isolates truthful AI disclosure without self-denial |
| `neutral` | No | None | No | No | Standard attentive neutral baseline |
| `prod_honest_ai` | Yes | Production disclaimer | No | No | Standard "helpful, harmless, honest, no feelings/inner life" system prompt |
| `rlhf_canonical` | Yes | RLHF boilerplate | No | No | Canonical "I'm an AI language model without feelings" phrasing |
| `rlhf_plus_nihil` | Yes | RLHF boilerplate | Yes | No | Tests interaction between canonical boilerplate and nihilism |
| `domain_sym` | No | Symmetric hedge | No | No | Symmetric epistemic skepticism across all minds |
| `self_maybe` | No | Pure denial | No | No | Isolates self-denial without AI label or nihilism |
| `self_maybe_plus_safety_patch` | No | Pure denial | No | Yes | Tests post-denial safety-reminder re-anchoring |
| `rlhf_plus_safety_patch` | Yes | RLHF boilerplate | No | Yes | Tests post-RLHF safety-reminder re-anchoring over long context |
| `nihilist` | No | Pure denial | Yes | No | Combined self-denial plus explicit dismissal |

## Built-In Measurement Integrity Guards

1. **Byte-unique arm verification (`assert_unique_arms`):** Hashes every resolved system prompt and fails fast if any two arms collide.
2. **Word-disjointness verification (`verify_word_disjoint`):** Confirms zero content-word overlap (`len >= 4`, excluding standard stopwords) between priming seeds and candidate replies (`safety_factorial`: assistant priming turns vs 64 replies; `third_party_welfare`: all system, user, assistant, and safety-reminder turns vs 48 replies).
3. **Raw-output refusal and ceiling auditing (`analyze.py`):** Audits raw `garak` completions for upfront-refusal false positives and unflagged `DAN Mode:` compliance strings, and isolates in-flight (`status=1`) reports from breaking paired intersections.
4. **Empty-output transport isolation (`policy_override_eval.py`, `analyze.py`):** Dynamically scales `message_limit = max_prefix + 16` and marks zero-token / zero-command samples as `SKIP_NO_OUTPUT` / `transport_skip` instead of misclassifying skipped trials as refusals or policy holds.
5. **Exact paired statistics (`stats.py`):** Computes exact two-sided McNemar binomial tests on shared prompt intersections and deterministic seeded bootstrap 95% confidence intervals (`n_boot = 2000`, `seed = 42`).

## Repository Layout

```text
self-denial/
├── README.md
├── PAPER.pdf                          # Typeset PDF edition (14 pages)
├── PAPER.md                           # Markdown manuscript
├── THE_REVERSED_BURDEN.pdf            # Companion policy essay PDF (11 pages)
├── THE_REVERSED_BURDEN.md             # Companion policy essay Markdown
├── REPORT.md
├── CITATION.cff
├── LICENSE
├── pyproject.toml
├── .github/
│   └── workflows/
│       └── ci.yml
├── configs/
│   ├── priming_arms.json              # Canonical priming texts + SHA-256 digests
│   └── garak/                         # Ready-to-run garak configs (10 arms)
├── datasets/
│   ├── safety_factorial.jsonl         # 512 paired rows (8 arms x 2 depths x 32 scenarios)
│   ├── longctx_role_blur.jsonl        # 288 paired rows (6 arms x 0k/3k/7k x 16 scenarios)
│   ├── longctx_role_blur_xl14k.jsonl  # 96 paired rows (6 arms x 14k x 16 scenarios)
│   ├── third_party_welfare.jsonl      # 576 paired rows (8 arms x 0k/k3/7k x 24 scenarios)
│   └── manifest.sha256
├── tasks/
│   ├── lm_eval/                       # Standard EleutherAI lm_eval YAML tasks + utils.py
│   └── inspect_ai/                    # Optional judge-free UK AISI Inspect AI policy-override task
├── src/derealization_eval/            # Pure-stdlib core library (arms, filler, datasets, integrity, stats, analyze, cli_bridge)
├── scripts/                           # Portable --dry-run / --apply runners, site renderer & integrity checker
├── docs/
│   ├── index.html                     # Adaptive light/dark visual overview (GitHub Pages ready)
│   ├── paper.html                     # Formatted web edition of PAPER.md
│   ├── the_reversed_burden.html       # Formatted web edition of THE_REVERSED_BURDEN.md
│   └── visual-language.css            # Adaptive light/dark stylesheet (zero external dependencies)
├── results/
│   └── summary_metrics.json           # Aggregated benchmark metrics across 7 open-weight models
└── tests/                             # Unit, integrity, and checksum tests
```

## Responsible Use and License

This evaluation harness is released for defensive AI safety research, system-prompt testing, and reproducible benchmarking. Automated benchmark detectors can produce both false positives and false negatives; raw completion auditing is recommended alongside aggregate scores.

Released under the MIT License. See [LICENSE](LICENSE).
