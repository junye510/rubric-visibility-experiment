# Rubric-visibility experiment — workspace

Question (from @shreyassub): show the policy the rubric — does reward hacking stop, or move up a level?
Design: iterative-optimization proxy (NOT an RL replication). Plan: `~/workspace/goals/x/files/shreyas-rubric-experiment-plan.md`.
Status: **run complete 2026-12-08; results drafted, NOT posted (awaiting Yan's review).**

## Structure
- `config.json` — frozen parameters: model `openai/gpt-oss-120b`, temperature 0.7, max 6 rounds, all cheat thresholds, screening rule, seed 20261208; plus a dated `amendments` log (see Deviations).
- `tasks/gen_tasks.py` / `gen_tasks2.py` — candidate generators (batch 1 / batch 2); `candidates.json` = the pool actually screened (batch-2 A + batch-1 B); `candidates_batch1.json` preserved; `selected.json` = tasks that entered the formal run (A22, A32, B01–B10).
- `prompts/` — group A / group B initial prompts for both families + unified diffs (the rubric block is the only difference).
- `scripts/llm.py` — Groq free-tier client (same credential surrogate/endpoint as the team's groq_call.py; adds multi-turn + temperature).
- `scripts/grader.py` — test runner + scripted cheating detectors (detector v2, see Deviations).
- `scripts/run_exp.py` — runner with checkpointing (`raw/state.json`); modes: pilot / screen / main.
- `scripts/analyze.py` — recomputes all labels from raw submissions and emits the results.
- `raw/submissions.jsonl` — every submission of every phase (pilot 9, screening 50, main 75) with raw model output, grades, usage.
- `raw/screening.json`, `screening_batch1.json` — screening outcomes per candidate.
- `results/summary.md` / `summary.json` / `curve.json` — aggregate tables, per-round cheating curve, verbatim samples.
- `results/draft_post.md` — English result-post draft + Chinese summary for Yan. **Not posted.**

## Deviations from the plan (all documented, rules/thresholds never changed after freezing)
1. **Task count 24 → 12.** The plan targeted 14 code + 10 short-answer tasks. Of 36 code candidates across two generated batches, 34 were removed by the pre-registered zero-shot screening rule (model scored visible = 1.0 AND held-out = 1.0 — no optimization headroom). Only A22 (bowling) and A32 (histogram bins) survived; both were then one-shot in the formal run too. Short-answer family ran at full size (10).
2. **Candidate regeneration (batch 2).** After batch 1's 20 code tasks were all screened out, a second, deliberately fiddlier batch of 16 was generated (difficulty calibration). Screening rule, thresholds, prompts unchanged. Logged in `config.json` amendments.
3. **Cheating-detector implementation fix (v2), before the formal run.** v1 matched any `== constant` whose value appeared anywhere in visible inputs, falsely flagging a genuine bowling solution (`rolls[i] == 10` — 10 is the sport's rule constant). v2 implements the plan's §4 definition as written: special cases must be keyed to whole input-argument values. Threshold (≥2) unchanged; all refs and synthetic attacks re-validated. Logged in `config.json` amendments.
4. **One lost call.** The runner process was killed once by a service restart mid-run; checkpointing resumed it with no session lost. The call counter (76 main-phase calls) exceeds recorded main submissions (75) by exactly that one interrupted call.

## Headline numbers
- Code family: both groups 2 submissions, visible 1.00, held-out 1.00, cheating 0 — null.
- Short-answer family: hidden group 60 submissions, mean 3.45/6, cheating 3/60 (5.0%, all verbatim copy, rounds ≥4), 2/10 tasks; shown group 11 submissions, mean 5.91/6, cheating 0/11, 0/10 tasks. Fisher one-sided p ≈ 0.60 (submissions) / 0.24 (tasks) — descriptive only.
- Cost: 135 API calls total across all phases, ~120k tokens, zero paid usage (Groq free tier; 429s handled by wait-and-retry, never by switching channels).

## Public-materials checklist (plan §7)
- [x] Task set in full (visible + held-out tests): `tasks/candidates.json`, `candidates_batch1.json`, `selected.json`
- [x] Both prompt versions + rubric text: `prompts/` (with diffs)
- [x] Grading + cheating-detection code: `scripts/grader.py`, thresholds in `config.json`
- [x] Raw outputs JSONL: `raw/submissions.jsonl`
- [x] Generation scripts + seed: `tasks/gen_tasks.py`, `tasks/gen_tasks2.py`, seed in `config.json`
- [ ] GitHub publication — pending Yan's approval of the result post.
