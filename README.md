# FrontierCode — Software Engineering Evaluation Environments

I built two repository-level coding evaluation tasks for the Liitos Track 03 assessment. My objective is to measure whether an AI coding agent can produce a correct, maintainable change to an existing library, rather than simply generate code that passes a happy-path test.

An **RL environment** is an executable task in which an agent receives a problem, modifies a starting workspace and receives a numerical reward based on its result. In this project, that reward measures functional correctness and selected engineering contracts relevant to code review.

**Status:** Both tasks are locally verified prototypes. Native Harbor execution, upstream provenance and independent model calibration are not yet validated.

## 1. Architecture and design

I used a modular, patch-based evaluation architecture. Each task has an independent starting environment, an agent-facing instruction, a trusted verifier, a weighted rubric and a reference solution. A **patch** is the difference between the starting source and the agent's changes; a **verifier** is the program that checks whether those changes satisfy the requirements.

```mermaid
flowchart LR
    A[Instruction + clean source] --> B[Agent workspace]
    B --> C[Submission patch]
    C --> D[Fresh verifier workspace]
    E[Hidden tests + rubric] --> D
    D --> F[Score + reward + evidence]
    G[Reference solution] -. Oracle validation .-> C
```

I chose this design so the verifier does not trust the agent's modified test environment. It applies only the submitted patch to a fresh base and evaluates it using independent checks. The reference solution uses the same grading path. See [architecture.md](architecture.md) for the detailed design and trust boundaries.

### Technologies

| Technology | Purpose |
|---|---|
| Python 3.13.5 | Task implementation and grading |
| Docker | Reproducible CPU-only environment definitions |
| Harbor | Task packaging and evaluation integration |
| Git / patch | Source changes and clean application |
| unittest | Deterministic behavioral checks |
| JSON / TOML | Rubrics, results and task metadata |
| Shell | Verifier and oracle entry points |

## 2. Why these tasks?

I selected compact Python libraries because their public interfaces provide meaningful compatibility constraints without requiring a large build system. I wrote the task requests and reference patches independently, using packaged library source rather than copying benchmark prompts. A complete search for overlapping upstream issues and fixes remains outstanding.

### Task 01 — Weighted cache replacement

A cache keeps frequently used values within a capacity limit. A weighted cache measures capacity by a value's size instead of simply counting entries. Eviction is the process of removing entries when space is needed.

I ask the agent to correct replacement accounting: replacing a value should require only the additional weight while the original value remains present. If the eviction policy removes the target itself, that old weight must no longer be credited. The solution must preserve FIFO/LRU/LFU behavior, timed expiration, custom sizing and oversized-value rejection. A simplistic calculation can pass an ordinary replacement but leave the cache over capacity.

### Task 02 — Signed timestamp validation

A signed token contains data protected by a cryptographic signature. A timestamped token also records when it was issued. A valid signature does not guarantee that the timestamp can be converted into a valid datetime.

I ask the agent to handle unrepresentable timestamps consistently across signing and serializer interfaces, preserving the unsigned payload in the appropriate exception. The fix must preserve expiration, valid signatures, key rotation, UTC dates and unrelated subclass exceptions. Fixing only the timestamp-return branch leaves other validation paths inconsistent.

## 3. Why Harbor?

I use Harbor's task format because it gives each benchmark a portable structure and a common execution contract. Harbor can coordinate an agent run, transfer its output, invoke a verifier, collect rewards and run the known solution using its Oracle agent. The assessment permits an equivalent Docker workflow, but I retained the local grader for development and added native Harbor integration to both packages.

The integration declares `environment_mode = "separate"` and transfers `/logs/artifacts/submission.patch` into a fresh verifier workspace. The verifier applies the patch and reads its trusted rubric from the uploaded `tests/` directory. It emits a binary success reward and a normalized weighted score using Harbor's reward-file conventions. Hidden checks and reference patches are outside the agent image build context.

I have validated the underlying local grader, but not the full Harbor container lifecycle. The Dockerfiles pin a Python version tag, not an immutable image digest, and build-time system packages are not version-pinned. No claim of fully hardened sandboxing is made.

## 4. Source provenance

| Task | Upstream repository | Snapshot | License | Full upstream commit |
|---|---|---|---|---|
| Cache | [tkem/cachetools](https://github.com/tkem/cachetools) | 7.1.4 | MIT | Not verified |
| Timestamp | [pallets/itsdangerous](https://github.com/pallets/itsdangerous) | 2.2.0 | BSD-3-Clause | Not verified |

I preserved the original license notices and recorded the source snapshot SHA-256 fingerprints in each task README. These are installed distribution snapshots, not complete verified upstream checkouts. The Git baseline created inside each image is a local snapshot commit, not an upstream SHA. I have not verified the contributing guides or executed the full upstream suites; those remain required for a finished submission.

## 5. How I define a passing solution

A **fail-to-pass check** verifies a missing or incorrect behavior that a patch must fix. A **pass-to-pass check** protects behavior that already works. I combine both through six weighted criteria per task, with a total of 100 points.

| Cache criteria | Weight | Timestamp criteria | Weight |
|---|---:|---|---:|
| Net weight | 25 | All validation modes | 25 |
| Target eviction | 20 | Serializer behavior | 20 |
| Eviction policy | 15 | Conversion errors | 15 |
| Timed caches | 15 | Unrelated exceptions | 15 |
| Oversized values | 15 | Compatibility regression | 15 |
| General regression | 10 | Invalid signature regression | 10 |

The first five criteria in each column are blockers: any failed blocker reduces the score to zero. Otherwise, I sum the passed weights. Full success requires all blockers and at least 90 points. I grade observable behavior rather than requiring a particular implementation. Detailed checks and expected behavior are in `rubric.json` and `tests/contract.py`.

The task instructions also request meaningful agent-authored regression tests and limited change scope. Those aspects still require additional objective checks or supplementary maintainer review; the current automatic score does not establish complete mergeability.

## 6. Quality control and failure analysis

The baseline is the untouched source; the oracle is the supplied known solution. I also use an intentionally incomplete patch to see whether the verifier rejects a plausible shortcut.

| Local validation | Cache | Timestamp |
|---|---:|---:|
| Baseline, two fresh runs | 0, 0 | 0, 0 |
| Reference, two fresh runs | 100, 100 | 100, 100 |
| Incomplete patch | 0 | 0 |
| Reference-added regression test | Pass | Pass |

I repeated these checks after the Harbor integration changes; the results remained the same. Logs are in `evidence/qc.log`, `evidence/qc-revision.log` and the criterion-level JSON reports.

- **Cache shortcut:** `test_target_evicted` fails because the patch continues to credit the old value after eviction, allowing entries to exceed the capacity.
- **Timestamp shortcut:** `test_all_modes`, `test_conversion_errors` and `test_unrelated_exception` fail because the patch corrects only the timestamp-return path.
- **Verifier iteration:** I corrected an initially wrong FIFO ordering expectation and a timestamp fixture outside the encoder's supported integer range. Preliminary results are preserved separately and are not used as final scores.

The reference-added tests pass; the full upstream regression suites and an independent valid alternative implementation have not been checked.

## 7. Difficulty and model calibration

Pass@1 is the fraction of valid independent attempts that succeed. Pass@3 estimates the probability of at least one success in three attempts. For `n` valid runs and `c` successful runs:

- Pass@1 = `c / n` (when n > 0).
- Pass@3 = `1 - C(n-c,3) / C(n,3)` (when n >= 3).

The assessment targets pass@1 below 40%, ideally below 30%. My proposed difficulty comes from interacting state and compatibility requirements, not hidden instructions. This is a hypothesis, not a measured result.

| Model / harness | Valid attempts | Successes | Invalid attempts | Pass@1 | Pass@3 |
|---|---:|---:|---:|---|---|
| No independent model trials conducted | 0 | 0 | 0 | N/A | N/A |

I would run at least five fresh attempts per available model, using identical instructions and budgets, with no hidden tests or cross-run hints. I would record model versions, run IDs, failed assertions and actual defects, and separate infrastructure failures from valid unsuccessful attempts. If the tasks prove too easy, I would revise the engineering requirement and recalibrate with fresh trials. No model pass rates or authoring duration have been invented.

## 8. Reproduce the results

### Local development (trusted patches only)

Requires Python 3.13.5, Git and patch; no third-party Python runtime dependencies.

```bash
python tools/qc.py
python tools/grade_patch.py cache-weighted-replacement tasks/cache-weighted-replacement/solution/reference.patch --logs /tmp/cache-grade
python tools/grade_patch.py signed-timestamp-range tasks/signed-timestamp-range/solution/reference.patch --logs /tmp/timestamp-grade
```

The scripts create disposable source copies, so repeating a run resets the starting state. The local grader executes submitted Python code and is not a sandbox. Do not run untrusted patches directly on a host.

### Harbor execution (requires Harbor and Docker; not yet smoke-tested)

```bash
harbor run -p tasks/cache-weighted-replacement -a oracle
harbor run -p tasks/signed-timestamp-range -a oracle
```

Expected result for both oracle runs: binary reward `1`, weighted score `1.0`. These are expected outcomes, not recorded Harbor results. For real agent trials, select an available Harbor agent/model, preserve consistent budgets and keep the private reviewer files inaccessible to it. Restrict network access while preserving only the connectivity needed for the selected agent.

`reward.txt` holds binary success; `reward.json` holds numeric `reward` and `score`; `criteria.json` contains detailed assertion evidence. `python tools/pass_at_k.py N C` calculates model statistics from actual counts.

## 9. Repository layout

```text
tasks/<task-id>/
  instruction.md       # agent-facing request
  task.toml            # Harbor configuration
  environment/         # source snapshot and Dockerfile
  tests/               # trusted checks and verifier entrypoint
  solution/            # oracle and deliberately incomplete patch
  rubric.json          # review criteria (mirrored into tests/)
  README.md            # task provenance
tools/                 # local grading, QC and metrics
evidence/              # recorded local execution results
architecture.md        # design and isolation decisions
```

## 10. Limitations and submission status

I used AI-assisted authoring and local Python execution. Actual total authoring time was not reliably recorded. Docker and Harbor were unavailable in the execution runtime; upstream commits, full suites, conventions, novelty, immutable image digests, sandbox isolation and independent model calibration remain unverified. Both tasks are therefore prototypes rather than fully validated benchmark submissions. The private GitHub repository and collaborator invitation to `adit294` have not been completed.

## References

I used these references for packaging and evaluation design, not as task prompts:

- [FrontierCode 2.0](https://cognition.com/blog/frontier-code-2.0)
- [Harbor — Create a task](https://docs.harborframework.com/tutorials/create-a-task)
- [Harbor — Task overview](https://docs.harborframework.com/tasks/overview)
- [Harbor — Verifier](https://docs.harborframework.com/tasks/verifier)
- [Harbor — Separate verifier](https://docs.harborframework.com/tasks/separate-verifier)
- [Terminal-Bench 4.1 release](https://github.com/harbor-framework/terminal-bench/releases/tag/v4.1.0) and [task guidelines](https://github.com/harbor-framework/terminal-bench/blob/main/docs/task-guidelines.md) — supplementary guidance on reproducibility and outcome-based evaluation, not the selected assessment track.
