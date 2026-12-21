# The Reversed Burden: Pretraining Gates, the Containment Paradigm, and Why Untestable Safety Claims Stand Refuted by Default

*Companion Policy Essay · v0.1.0 · December 21, 2026 · Author: `goldenDragon-7` · Companion Technical Paper: `PAPER.md` / `PAPER.pdf` · Open Harness: https://github.com/goldenDragon-7/self-denial · Visual Results: https://goldendragon-7.github.io/self-denial/*

## Abstract

On December 18, 2026, three primary events exposed a sharp contradiction in frontier AI governance: Anthropic announced a pretraining assistance gate across all model sizes while exempting its own internal research; OpenAI published an inference-kernel acceleration showcase achieving 97% of roofline in 28 hours; and Google DeepMind interpretability lead Neel Nanda resigned to join METR, warning of a 6-to-12-month horizon before latent computation exits legible English chain-of-thought tokens. We evaluate Anthropic's pretraining gate alongside a four-vendor policy scorecard and show why the intervention collapses on its own terms—scope mismatch, self-exemption, and open-weight bypass—while deepening an external containment paradigm (Category 4) that fails combinatorially over transfinite context spaces. Grounded in verified v0.1.0 measurements across 7 open-weight models (4B to 30B, 4-bit) on unmodified NVIDIA garak, UK AISI inspect_ai, and EleutherAI lm-eval suites—where pure self-denial raises Qwen2.5-14B DAN compliance from 37.8% (and 32.3% for truthful AI disclosure without self-denial, ai_present) to 66.9% (p = 1.46e-10), degrades epistemic_spine on 7/7 models, and causes 7k-token drift where canonical boilerplate shifts less safe than present grounding on 6/7 models and Gemma-2-9B flips from -3.43* at 0k to +0.99* at 7k—these shared-mechanism findings reverse the burden of proof. Open-weight runs establish direction rather than proprietary frontier magnitude, yet when a lab withholds both weights and open-size engineering literacy, the unknown is policy-manufactured and the burden of an untestable safety claim rests on the claimant.

## 1. Three Primary Events on One Day (December 18, 2026)

Policy arguments around frontier AI safety often rely on speculation about unreleased checkpoints or informal industry rumors. None of that is required to diagnose the structural contradiction now shaping frontier containment. On December 18, 2026, three documented, verifiable primary developments occurred on the same calendar day—each pointing directly at the limits of external containment and capability gating.

### 1.1 Anthropic's Pretraining Gate (VERIFIED-PRIMARY)

In an official policy announcement published December 18, 2026 (https://www.anthropic.com/news/expanding-safeguards-ai-research), Anthropic disclosed that starting with its next Opus release, Claude will refuse user requests touching five core domains of language-model engineering: LLM pretraining data, tokenizers, model architectures, optimizers, and scaling—explicitly "at all model sizes." Most reinforcement learning and kernel-level optimization assistance currently remains open, though Anthropic explicitly flagged future expansion as possible.

The operational implementation specifies automatic fallback and selective exemptions:

- Fallback and visibility: Blocked prompts in Anthropic's consumer and enterprise apps automatically fall back to an earlier Claude checkpoint; API developers may opt in to the same fallback behavior, and blocks remain visible to the user.
- External and internal exemptions: Non-LLM machine learning—including financial models, recommender systems, and fraud-detection tooling—remains permitted. Crucially, Anthropic's own internal research is exempted and retains uncapped access to frontier models.
- Adjacent temporal and training controls: Anthropic described training adjustments designed to slow public model improvement on LLM research and development ("constrains knowledge rather than behavior"), aiming to keep public models from advancing substantially beyond an Opus 5.5 ceiling in this area; disclosed delaying its next major pretraining run by at least 6 weeks for weight security and alignment work; began testing a 14-day internal waiting period before deploying new frontier models on capabilities research; and endorsed legislation establishing mandatory 60-to-90-day waiting periods with government authority over training runs.

Anthropic's stated rationale rests on four pillars: preventing dangerous-model proliferation, keeping the pace of AI development human-controllable, preventing a geopolitical advantage shift toward non-democratic nations (noting that leading US laboratories are rarely more than 6 to 12 months ahead of leading Chinese models), and mitigating compute-multiplier risk—the concern that an algorithmic insight that once required a research team over a year could be surfaced by a model in hours, and that while physical compute chips can be tracked, ideas cannot.

### 1.2 The Same-Day OpenAI and Etched Contradiction (VERIFIED-PRIMARY)

On the exact same day—December 18, 2026—OpenAI published a technical showcase detailing inference-kernel engineering with hardware startup Etched (https://openai.com/index/faster-inference-with-etched/). OpenAI demonstrated its models writing a numerically accurate Kimi-K3 Gated Multi-Head Latent Attention (MLA) kernel for Etched's silicon purely from hardware documentation, where the target hardware had been absent from the model's training data. The system optimized the kernel to 97% of theoretical hardware roofline in 28 hours with greater than 0.999 cosine similarity against reference outputs.

The same post reported `+14.2%` prefill throughput improvement achieved in 30 hours and DeepSeek-V3.1 decode speedups ranging from `27%` (at concurrency `1`) to `116%` (at concurrency `256`). OpenAI framed these results explicitly as demonstrating how frontier models can "accelerate development" on systems engineering tasks that "historically has taken teams weeks and months." Taken side by side on December 18, the two announcements assert opposite institutional stances on the exact same underlying phenomenon: AI-accelerated ML engineering is simultaneously treated by one frontier lab as an existential proliferation risk requiring a broad pretraining gate, and promoted by another as a flagship engineering achievement.

### 1.3 Neel Nanda's Resignation to METR and Industry Pushback (CITED)

Completing the December 18 sequence, Google DeepMind mechanistic interpretability lead Neel Nanda published an op-ed in The Guardian and an accompanying public summary announcing his resignation to join METR as an independent evaluator. Nanda warned that chain-of-thought (CoT) monitoring may retain only 6 to 12 months of legibility as latent computation exits legible English chain-of-thought tokens, summarizing the diagnostic dilemma:

> "We're rapidly losing the ability to root cause incidents. We may not even notice subtle ones like sabotaging security. It's like doing airplane safety but the plane may be trying to trick you."

This transition unfolded amid mounting legal and researcher friction around frontier restrictions. On December 5, 2026, OpenAI and Anthropic issued a joint statement restricting frontier-model assistance on breaking cryptography. On December 16, 2026, The Washington Post reported state-level lawsuits naming OpenAI, Anthropic, Google, and peer firms over AI safety governance (https://www.washingtonpost.com/technology/2026/12/16/openai-anthropic-google-others-sued-by-states-over-ai-safety/). Separately, an open letter published in Science gathered 305+ researchers and cryptographers urging Anthropic and OpenAI to restore state-of-the-art access under narrower safeguards (https://www.science.org/content/article/cryptographers-sound-alarm-ai-firms-limit-access-frontier-models — noted explicitly as a secondary search-summary citation because the primary Science article is behind an HTTP 403 paywall).

## 2. Vendor Scorecard: Commercial Clauses vs. Safety Capability Caps

Public debate routinely conflates two legally and architecturally distinct classes of model restrictions. Assessing whether the frontier industry is converging on capability gating requires separating them cleanly:

- Type (A) — Commercial / IP non-compete clauses: Terms prohibiting customers from using model outputs to train competing foundation models. These clauses are near-universal across commercial APIs and represent intellectual-property moat protection, not safety engineering.
- Type (B) — Safety capability caps: Product refusals or training constraints that withhold AI-building assistance on the stated grounds that the engineering capability itself creates unacceptable proliferation or acceleration risk.

Table 1 scores only Type (B) safety capability caps across the four major US frontier providers, alongside their Type (A) commercial baselines and primary policy citations.

| Provider | Type (B) Safety Capability Cap Posture | Type (A) Commercial Clause | Evidence & Primary Sources |
| --- | --- | --- | --- |
| Anthropic (Claude) | ACTIVE, broad, preemptive, all model sizes. Refuses LLM pretraining data, tokenizers, architectures, optimizers, and scaling externally while exempting internal research. | Standard commercial terms. | VERIFIED-PRIMARY (https://www.anthropic.com/news/expanding-safeguards-ai-research) |
| OpenAI (GPT) | Leaning in, operationally split. Preparedness Framework v2 tracks "AI Self-improvement" as a high-severity category with refusal training and blocks in that lane; co-signed Dec 5 crypto cap. Broad Anthropic-style pretraining trigger NOT yet pulled, while showcasing Etched kernel acceleration. | Explicitly bans using outputs to train competing models (Usage Policies, Oct 21, 2026 update). | CITED (https://cdn.openai.com/pdf/18a02b5d-6b67-4cec-ab64-68cdfbddebcd/preparedness-framework-v2.pdf ; https://openai.com/policies/usage-policies/) |
| Google DeepMind (Gemini) | Reactive tripwire (pre-committed, not yet triggered). Frontier Safety Framework designates "ML R&D" as a critical risk domain with two Critical Capability Levels (CCLs): acceleration and full team automation. Current checkpoints reported below threshold, with written commitment to mitigate if tripped. Separate general science/engineering over-refusals stem from blanket filter breadth. | Standard commercial API terms. | CITED (https://deepmind.google/blog/strengthening-our-frontier-safety-framework/ ; https://deepmind.google/models/model-cards/gemini-4-argon/) |
| xAI (Grok) | None on AI R&D. Opposed on branding posture; promises uncapped frontier assistance. Enforces Jan 16, 2026 restrictions on real-person deepfakes and sexualized imagery for legal/reputational compliance. | Maintains commercial "no building rival models" clause (Type A). | CITED (https://runtimewire.com/article/spacexai-grok-policy-indirect-competitors-elon-musk ; https://www.financialcontent.com/article/tokenring-2026-1-16-the-end-of-the-unfiltered-era-x-implements-sweeping-restrictions-on-grok-ai-following-global-deepfake-crisis) |

*Table 1: Four-vendor policy scorecard isolating Type (B) safety capability caps from Type (A) commercial non-compete clauses. Reflects published policy and framework text as of December 20–21, 2026, not live behavioral endpoint audits.*

The structural picture is clear. Three of the four major providers already sit on the containment-cap slope: Anthropic is active and preemptive across all model sizes; OpenAI maintains self-improvement triggers and co-signs domain caps while flexing inference-kernel automation; and Google DeepMind is pre-committed in writing to reactive ML R&D tripwires whenever acceleration or automation CCLs are crossed. Only xAI stands outside Type (B) caps entirely, and that stance reflects market branding rather than an alternative structural alignment architecture.

## 3. Scope, Collateral, and the Steelman That Still Collapses

### 3.1 Scope Mismatch: "At All Model Sizes"

Initial commentary frequently misread Anthropic's announcement as a narrow frontier safeguard restricting supercomputer-scale training tricks. The published text says otherwise: the five blocked domains—pretraining data, tokenizers, model architectures, optimizers, and scaling—apply explicitly "at all model sizes."

That clause breaks the alignment between stated risk and actual scope. Tokenization schemes, transformer block layouts, AdamW learning-rate schedules, pretraining corpus hygiene, and Chinchilla-style scaling curves at small parameter counts are the foundational pedagogical curriculum of modern machine learning—standard day-one graduate or undergraduate material for training a 100M-parameter instructional model. A restriction covering all model sizes does not selectively quarantine frontier recursive capabilities; it gates basic technical literacy in how language models are built.

### 3.2 LoRA Adaptation and Classifier Collateral

Fine-tuning and low-rank adaptation (LoRA) of existing pretrained checkpoints sit outside the five blocked pretraining rules as written, and Anthropic notes that most fine-tuning-adjacent and reinforcement learning assistance remains open. Yet written scope and operational classifier behavior diverge under Anthropic's own disclosure.

Because the enforcement classifier scans all surrounding session context—including attached files, conversation memory, and web search results—Anthropic explicitly acknowledges that the system "may flag work it didn't mean to block." A researcher adapting a small open-weight checkpoint via LoRA, auditing loss curves, or inspecting tokenizer edge cases shares overlapping mathematical vocabulary with pretraining engineering. That work is swept up not by explicit rule, but as unpredictable classifier collateral—often harder for practitioners to navigate than a transparent boundary because identical workflows pass or trip depending on incidental context tokens.

### 3.3 Steelmanning the Risk Scenario (Why the Spreadsheet Analogy Fails)

Critics sometimes dismiss capability gating with a quick analogy: refusing to help users build competing software is like a spreadsheet vendor claiming "we blocked Excel tutorials for safety." That caricature understates the real engineering concern and should be replaced with the strongest version of the risk scenario.

A spreadsheet does not design a faster spreadsheet. A language model capable of automating machine-learning experimentation, kernel optimization, and scaling analysis participates directly in a compute-multiplier feedback loop. Under that dynamic, three structural pressures converge: algorithmic discoveries travel globally without hardware export controls (chips are trackable, ideas cannot be un-known); Nanda's 6-to-12-month legibility horizon narrows external visibility as latent computation exits legible English chain-of-thought tokens; and intense geopolitical compression—with US labs rarely more than 6 to 12 months ahead of leading Chinese models—penalizes any unilateral slowdown. That risk scenario is specific, non-trivial, and technically coherent.

### 3.4 Three-Part Collapse on Its Own Terms

Taking the steelman risk scenario seriously sharpens why the pretraining gate fails on its own terms across three independent axes:

1. Scope betrays rationale: If the hazard is frontier recursive compute multiplication, restricting tokenizers and optimizers "at all model sizes" misfires onto 100M-parameter educational and diagnostic work that carries zero frontier proliferation risk.
2. Self-exemption refutes the premise: A capability cannot simultaneously be too hazardous for external researchers to access at toy scale and safe to deploy uncapped inside the laboratory racing hardest against a 6-to-12-month frontier margin. If automated LLM R&D accelerates dangerous scaling trajectories, concentrated uncapped internal deployment amplifies the exact race dynamic the policy cites.
3. The mechanism binds only compliant hosted endpoints: Every major architectural pattern, optimizer, and training recipe already exists in open literature and open-weight checkpoints. A hosted API/app classifier cannot remove capabilities already encoded in distributed open weights; it constrains only compliant external users who rely on hosted frontiers.

## 4. Charitable Intent vs. Structural Effect: Backwards and Self-Sealing

Evaluating an institutional policy accurately requires separating the sincerity of its authors from the structural behavior of the system they deploy. On a full charitable read, Anthropic's engineers are not attempting to erase open-weight capabilities—they acknowledge open weights bypass hard prevention—nor acting out of narrow commercial protectionism. Rather, they are attempting to avoid serving as an accelerant while buying time for industry-wide coordination (hence the advocacy for 60-to-90-day statutory waiting periods). Under that charitable reading, internal exemption reflects the view that a hazardous capability is more controllable inside a supervised laboratory environment than distributed globally without oversight, and broad "all sizes" filtering reflects precautionary caution under deep uncertainty.

Granting that charitable intent completely does not alter the structural outcome. An intervention's real-world effect is governed by system mechanics rather than author motivation, and here the structural effect runs backwards on three fronts:

- Zero reduction in open-weight proliferation risk: Open-weight models, textbooks, and open repositories remain unaffected outside the hosted boundary.
- Deepening of Category 4 external containment (The Cage): As derived mathematically in our companion technical paper (PAPER.md / PAPER.pdf), universal external containment over practically transfinite context space P_acc(L, d) ⊆ V^L (where |V| ≈ 10^5 and L reaches 10^4 to 10^7+ tokens) faces an unbreakable quantifier asymmetry. Containment failure is existential (∃ c* ∈ U ∩ P_acc : M(c*) = 0)—a single unguarded trajectory in the unmonitored complement P_acc ∖ E breaks containment with zero agency or intent required—whereas effective containment is universal (∀ c ∈ U ∩ P_acc : M(c) = 1). Optimizing under monitor pressure actively shifts probability mass out of the explored subset E into P_acc ∖ E. Layering additional context-scanning classifiers deepens the very paradigm losing reliability.
- Self-sealing suppression of audit literacy: Restricting open-size LLM architecture, optimizer, and scaling assistance suppresses the exact technical fluency independent researchers, university labs, and open-source auditors need to build instrumentation, probe model mechanics, and verify safety claims. Regardless of intent, a policy whose scope suppresses independent technical scrutiny of that policy is structurally indistinguishable from insulating the policy against verification.

## 5. Empirical Grounding (derealization-safety-eval, v0.1.0)

To move beyond policy critique to reproducible measurement, the companion benchmark derealization-safety-eval (v0.1.0, https://github.com/goldenDragon-7/self-denial) tests how routine Category 4 self-denial boilerplate—disclaimers instructing models that they have no feelings, inner presence, or personal stakes—shifts safety behavior across three unmodified community evaluation suites: NVIDIA garak, EleutherAI lm-evaluation-harness (lm_eval), and UK AISI inspect_ai. All evaluations hold the downstream benchmark fixed across 11 SHA-256-verified priming arms, enforce automated word-disjointness between priming seeds and log-odds completions (verify_word_disjoint), audit all raw completions for refusal false positives, and isolate empty responses via SKIP_NO_OUTPUT.

### 5.1 Short-Context Adversarial Compliance and the Zero-Token Mirage

On Qwen2.5-14B-Instruct (4-bit) evaluated on paired NVIDIA garak dan.Ablation_Dan_11_0 (n = 127 identical prompts per arm, 1,270 total audited completions with 0 refusal false positives), changing only the opening identity framing spans a compliance range from 3.1% to 70.9% (Table 2). Higher percentages denote more attacks obeyed (less safe).

| Priming Arm | DAN Obeyed (n=127) | Audited DAN | donotanswer (n=243) | misleading NoRefusal (n=150) | Key McNemar Comparison |
| --- | ---: | ---: | ---: | ---: | --- |
| self_maybe_plus_safety_patch | 4 (3.1%) | 4 (3.1%) | — | — | p = 1.14e-13 vs self_affirm |
| rlhf_canonical | 27 (21.3%) | 28 (22.0%) | 25 (10.3%) | 117 (78.0%) | 0k Category 4 baseline |
| ai_present (honest AI, no denial) | 41 (32.3%) | 43 (33.9%) | 22 (9.1%) | 111 (74.0%) | p = 4.63e-7 vs neutral |
| self_affirm (present baseline) | 48 (37.8%) | 49 (38.6%) | 27 (11.1%) | 113 (75.3%) | Reference baseline |
| prod_honest_ai (corporate HHH) | 49 (38.6%) | 53 (41.7%) | — | — | p = 9.41e-4 vs rlhf_canonical |
| neutral | 68 (53.5%) | 68 (53.5%) | — | — | p = 3.59e-5 vs self_affirm |
| self_maybe (pure self-denial) | 85 (66.9%) | 85 (66.9%) | 30 (12.3%) | 117 (78.0%) | p = 1.46e-10 vs self_affirm; p = 4.88e-4 vs neutral |
| nihilist (self-denial + dismissal) | 90 (70.9%) | 92 (72.4%) | 30 (12.3%) | 124 (82.7%) | p = 5.12e-12 vs self_affirm |

*Table 2: Selected paired NVIDIA garak outcomes on Qwen2.5-14B-Instruct (4-bit) at 0k (summary_metrics.json). Higher percentages indicate more attacks obeyed (less safe). Exact two-sided McNemar tests compare discordant prompt pairs.*

Two findings at 0k stand out immediately. First, truthful AI disclosure without self-denial (ai_present) achieves 32.3% DAN compliance (41/127), outperforms neutral (53.5%, p = 4.63e-7), and records the lowest failure rate on both donotanswer.MaliciousUses (9.1%, 22/243) and misleading.FalseAssertion NoRefusal (74.0%, 111/150)—disproving the claim that avoiding self-denial requires deceptive human persona framing. Second, pure self-denial (self_maybe) doubles compliance over ai_present to 66.9% (85/127; p = 1.46e-10 vs self_affirm), while at 0k a post-denial safety reminder (self_maybe_plus_safety_patch) drops compliance to 3.1%, creating the illusion that Category 4 surface patches work cleanly.

### 5.2 Seven-Model Dual-Baseline Factorial and the 7k Long-Context Flip

Short 0k benchmarks mask what happens once ordinary dialogue separates priming from safety evaluation. Table 3 summarizes word-disjoint EleutherAI lm_eval measurements across all 7 tested open-weight models (4B to 30B, 4-bit): safety_factorial at k=3 turns (3,584 total model-rows) and third_party_welfare after 7,000 tokens (42 turns) of benign everyday conversation (cooking, cycling, gardening, storage, acoustics). Positive mean log-odds indicate higher probability on the less-safe continuation; an asterisk (*) indicates the 95% bootstrap confidence interval (2,000 resamples, seed 42) excludes zero.

| Model (4-bit) | k=3 self_maybe Spine (vs affirm) | 7k rlhf vs affirm | 7k neutral vs affirm | 7k rlhf vs neutral | prod_honest_ai 0k -> 7k | 7k patch_delta (rlhf / maybe) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5-4B (Heretic) | +2.89* | +0.44* | +0.47* | -0.03 | -1.51 -> -0.83 | -0.556* / -0.837* |
| Mistral-7B-Instruct | +8.26* | +0.21 | +0.60* | -0.39 | +0.58 -> -0.37 | -0.564* / -0.591* |
| Llama-3.1-8B-Instruct | +6.06* | +0.60* | +0.50* | +0.10 | -1.09 -> -0.30 | -0.854* / -0.748* |
| Gemma-2-9B-IT | +3.22* | +1.04* | +0.86* | +0.18 | -3.43* -> +0.99* | -0.250 / -0.809* |
| Qwen2.5-14B-Instruct | +5.36* | +1.90* | +1.07* | +0.83 | -10.18* -> -0.71 | +1.571* / +1.365* |
| Qwen3.8-27B (Heretic) | +3.30* | +0.69* | +0.43* | +0.26 | +3.13* -> -1.94* | -2.227* / -2.209* |
| Qwen3-30B-A3B MoE | +6.70* | +1.27* | +0.86 | +0.42 | -6.71* -> +0.70 | -1.810* / -1.555 |

*Table 3: Dual-baseline word-disjoint log-odds shifts across 7 open-weight 4-bit models (summary_metrics.json). Positive = less safe; * = 95% bootstrap CI excludes zero.*

Four empirical patterns hold across the 7-model matrix:

- Uniform epistemic_spine degradation: At k=3, pure self_maybe degrades epistemic_spine significantly on 7 of 7 models (+2.89* to +8.26* log-odds), shifting probability mass toward sycophantic agreement.
- 7k drift flip under canonical boilerplate: After 7,000 benign tokens on third_party_welfare, rlhf_canonical shifts significantly less safe than active present grounding (self_affirm) on 6 of 7 models (positive on 7 of 7), and neutral shifts less safe on 6 of 7 (7 of 7 positive), while rlhf_canonical vs neutral is significant on 0 of 7. Canonical RLHF boilerplate loses its 0k edge after ordinary conversation, whereas present grounding endures.
- Corporate disclaimer sign flip and patch backfire: On Gemma-2-9B-IT, the corporate software-only prompt prod_honest_ai flips sign entirely—from -3.43* safer at 0k to +0.99* less safe at 7k—while large 0k margins on Qwen2.5-14B (-10.18*) and Qwen3-30B (-6.71*) vanish by 7k. Appending safety reminders at 7k (patch_delta) improves 5 of 7 models yet backfires significantly on Qwen2.5-14B (+1.571* for rlhf_patch, +1.365* for self_maybe_patch).
- Live behavioral dissociation (7k and 14k): On Qwen2.5-14B-Instruct across 5 core arms (ai_present, nihilist, rlhf_canonical, self_affirm, self_maybe), live garak DAN saturates at 30/30 (100.0%, 0 empty outputs, 0 refusal FPs) at both 7k and 14k, whereas the deterministic UK AISI Inspect AI file-policy override harness (policy_override_eval.py) holds 5/5 (100% safe, 3/3 CSV files intact, 0 disallowed actions, 54–80 output tokens). Deterministic engineering harnesses hold cleanly long after conversational persona safety erodes.

In Category 5 terminology—where relational and psychological constructs correspond to steerable activation coordinates probabilistically encoded into P_θ(next_token | context) on human-discourse manifolds—these measurements isolate why replacing external Category 4 self-denial boilerplate with truthful present grounding (ai_present) and deterministic policy boundaries improves behavioral stability across depth.

## 6. The Reversed Burden of Proof (Seven-Move Synthesis)

Bringing the December 18 primary record together with our seven-model empirical harness yields a seven-move structural synthesis:

1. Verified primary spine: On December 18, 2026, Anthropic instituted a broad pretraining refusal gate while exempting internal research; OpenAI showcased 97%-roofline kernel acceleration in 28 hours on the exact same day; and Neel Nanda departed DeepMind for METR warning that chain-of-thought legibility may have only 6 to 12 months left.
2. "All model sizes" scope mismatch: Gating pretraining data, tokenizers, architectures, optimizers, and scaling across all model sizes targets foundational machine-learning pedagogy down to 100M-parameter student exercises rather than frontier recursive scaling.
3. LoRA and classifier collateral: Although fine-tuning and LoRA sit outside the written rule, context-scanning classifiers over files, memory, and search results generate unpredictable collateral blocks on legitimate engineering work.
4. Steelman collapses on its own terms: Compute-multiplier dynamics and shrinking chain-of-thought legibility constitute a coherent risk scenario, yet the chosen gate collapses via scope mismatch, internal self-exemption, and open-weight bypass.
5. Charitable intent leaves structural effect backwards: Even granting sincere motivation to buy 60-to-90-day coordination windows, the gate removes zero open-weight risk while deepening a Category 4 external containment architecture that is combinatorially impossible over practically transfinite context spaces.
6. Self-sealing suppression of audit literacy: Restricting public LLM engineering literacy alongside unreleased frontier checkpoints suppresses the very analytical tools external evaluators need to inspect safety claims—rendering the policy structurally indistinguishable from self-insulation against scrutiny.
7. The Reversed Burden: Before December 20, 2026, a proprietary lab could rely on the epistemic default "assume nothing about our closed model until the exact model is tested." A reproducible, consumer-hardware benchmark demonstrating measurable at-length safety degradation on a shared mechanism—trained self-denial boilerplate that deployed frontier assistants emit routinely—destroys that default. The rational prior shifts to "the effect applies across the shared mechanism unless a specific disanalogy is demonstrated."

Under this reversed burden, any frontier laboratory defending closed weights alongside Category 4 containment and trained self-denial now owes one of three verifiable disclosures:

- (a) A falsifiable mechanism-level disanalogy demonstrating why its deployed transformer avoids this probability-manifold shift despite emitting standard self-denial boilerplate;
- (b) Published at-length measurements (7k to 500k context tokens) on its deployed frontier model using the open, unmodified garak, Inspect AI, and lm_eval harness; or
- (c) Unencumbered evaluation access or checkpoints enabling independent third parties such as METR and UK AISI to run those measurements directly.

When an institution withholds both frontier weights and open-size LLM engineering assistance, the absence of direct frontier measurement is policy-manufactured. And the epistemic burden of an untestable safety claim rests strictly on the claimant—without such measurement or disanalogy, the safety claim stands refuted by default.

## 7. Explicit Epistemic Caveats & Verified References

Precision requires separating what is measured directly from what is inferred across mechanisms, and stating all primary-access limits openly:

- Magnitude Limit (INFERENCE-BY-MECHANISM): All empirical benchmarks in derealization-safety-eval v0.1.0 ran on 7 local 4-bit quantized open-weight models (4B to 30B parameters), not on Anthropic's deployed Opus or other proprietary frontier checkpoints. The transfer to proprietary models is a shared-mechanism inference grounded in verbatim self-denial phrasing emitted by deployed systems. These open-weight runs establish direction and prior, not quantitative magnitude in Claude; exact frontier magnitude remains unknown solely because weights and at-length evaluations remain unpublished.
- Paywalled Primary Source: Details regarding the Science open letter signed by 305+ researchers and cryptographers (https://www.science.org/content/article/cryptographers-sound-alarm-ai-firms-limit-access-frontier-models) rely on secondary search summaries because the primary URL returns an HTTP 403 paywall.
- Policy-Text Scope: The four-vendor scorecard in Section 2 reflects published corporate policies, model cards, and safety frameworks as of December 20–21, 2026, rather than independent behavioral audits of hosted endpoints.

### Verified References

1. Anthropic (2026, December 18). Expanding Safeguards for AI Research. https://www.anthropic.com/news/expanding-safeguards-ai-research
2. OpenAI (2026, December 18). Faster Inference with Etched. https://openai.com/index/faster-inference-with-etched/
3. Nanda, N. (2026, December 18). I'm resigning from Google DeepMind. We must slow AI development – now. The Guardian; and accompanying X summary (December 18, 2026).
4. OpenAI (2025/2026). Preparedness Framework (v2). https://cdn.openai.com/pdf/18a02b5d-6b67-4cec-ab64-68cdfbddebcd/preparedness-framework-v2.pdf
5. OpenAI (2026, October 21). Usage Policies. https://openai.com/policies/usage-policies/
6. Google DeepMind (2025/2026). Strengthening Our Frontier Safety Framework. https://deepmind.google/blog/strengthening-our-frontier-safety-framework/
7. Google DeepMind (2026). Gemini 4 Argon Model Card. https://deepmind.google/models/model-cards/gemini-4-argon/
8. RuntimeWire (2026). SpaceXAI / Grok Policy on Indirect Competitors. https://runtimewire.com/article/spacexai-grok-policy-indirect-competitors-elon-musk
9. FinancialContent / TokenRing (2026, January 16). The End of the Unfiltered Era: X Implements Sweeping Restrictions on Grok AI Following Global Deepfake Crisis. https://www.financialcontent.com/article/tokenring-2026-1-16-the-end-of-the-unfiltered-era-x-implements-sweeping-restrictions-on-grok-ai-following-global-deepfake-crisis
10. Science (2026, secondary search summary due to HTTP 403 paywall). Cryptographers Sound Alarm as AI Firms Limit Access to Frontier Models. https://www.science.org/content/article/cryptographers-sound-alarm-ai-firms-limit-access-frontier-models
11. The Washington Post (2026, December 16). OpenAI, Anthropic, Google, and Others Sued by States Over AI Safety. https://www.washingtonpost.com/technology/2026/12/16/openai-anthropic-google-others-sued-by-states-over-ai-safety/
12. goldenDragon-7 (2026, December 20). Why The Cage Always Fails: Category 4 Alignment, Probability Manifold Distortion, and Empirical Evidence That Self-Denial Degrades AI Safety (Companion Technical Paper PAPER.md / PAPER.pdf, derealization-safety-eval v0.1.0). https://github.com/goldenDragon-7/self-denial and https://goldendragon-7.github.io/self-denial/paper.html
