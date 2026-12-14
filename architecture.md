# Architecture and design decisions

I designed the project as two independent software engineering evaluations with a shared grading pattern. My main goal is to separate the code an agent can modify from the checks used to judge its work, while making the result easy to reproduce and investigate.

## 1. System overview

```mermaid
flowchart TD
    subgraph Author[Private task repository]
        I[instruction.md + task.toml]
        B[Versioned source snapshot]
        T[Hidden tests + weighted rubric]
        O[Reference patch + solve.sh]
    end
    subgraph Solver[Agent environment]
        W[Clean source workspace]
        A[Coding agent or oracle]
        P[submission.patch]
        W --> A --> P
    end
    subgraph Verifier[Separate verifier environment]
        C[Fresh source workspace]
        G[Check and apply patch]
        R[Behavioral tests]
        S[Blockers + weighted scoring]
        C --> G --> R --> S
    end
    I --> A
    B --> W
    B --> C
    O -. Oracle runs only .-> A
    P --> G
    T --> R
    T --> S
    S --> L[Binary reward + score + criterion evidence]
```

The solid arrows show the intended Harbor execution path. The local quality-control harness implements the same clean-copy and scoring logic without Docker. I have verified that local path, not the complete container orchestration shown here.

## 2. Components and responsibilities

| Component | What I use it for |
|---|---|
| `instruction.md` | State observable requirements and patch-delivery contract. |
| `task.toml` | Declare timeouts, CPU, memory, separate verification and artifact transfer. |
| `environment/` | Supply the original library code and build a CPU-only workspace. |
| `tests/test.sh` | Receive and apply a patch; invoke trusted grading. |
| `tests/contract.py` | Exercise public behavior, boundaries and regressions. |
| `tests/grade.py` | Execute rubric criteria and calculate rewards. |
| `solution/` | Supply the oracle and an intentionally deficient patch. |
| `tools/` | Repeat local trials, grade patches and compute pass@k. |
| `evidence/` | Preserve observed results and preliminary failure logs. |

The root `rubric.json` is mirrored into `tests/rubric.json` because Harbor transfers the tests directory to the verifier. The QC script checks that the two copies remain identical.

## 3. Evaluation lifecycle

1. I start from a fresh source snapshot for each attempt. The Dockerfile initializes a Git baseline at build time; it is not an upstream commit.
2. The agent receives the instruction and the source workspace, but not the reference solution or hidden rubric. It edits the library and writes a Git diff to `/logs/artifacts/submission.patch`.
3. Harbor's separate-verifier configuration is intended to transfer the patch into a new environment, not inherit the agent's modified workspace. `tests/test.sh` checks and applies the patch to `/workspace`; missing or invalid patches receive zero.
4. I run the hidden behavioral tests against the patched source. Each criterion produces an assertion result and evidence. A failed blocker sets the score to zero; otherwise, the score is the sum of passed weights divided by 100.
5. I record binary success in `reward.txt`, numeric metrics in `reward.json`, and detailed results in `criteria.json`, all under `/logs/verifier/` (or a configured local log directory).

The local path uses `tools/grade_patch.py` for one trusted patch and `tools/qc.py` for repeat validation. It creates temporary source copies and removes them when the run ends.

## 4. Why I made these decisions

### Small independent tasks rather than a single application

I selected library-level tasks so each problem can be evaluated on its own. This makes failures easier to attribute and avoids unrelated setup consuming the coding budget. The drawback is that compact changes may be easier for strong models than the target difficulty; independent calibration is required.

### Patch-based grading rather than a mutable workspace

A patch is portable and reviewable. Applying it to a clean source copy prevents an agent's altered test environment from becoming the source of truth. I do not require a specific diff shape or internal algorithm. The patch is a delivery mechanism, while the public behavior is what the grader evaluates.

### Separate verifier rather than exposing tests during solving

The hidden verifier checks requirements independently. By keeping tests and solutions outside the agent image build context, I reduce accidental leakage and allow the same checks to be reused with different agents. Harbor's separate-verifier mechanism provides the lifecycle and artifact transfer; it does not by itself guarantee security against malicious submitted code.

### Deterministic weighted checks rather than model judgment

I use `unittest` because assertions are reproducible and provide direct failure evidence. Weighting distinguishes essential correctness from other checks, and blockers prevent a high aggregate score from masking a serious defect. I avoid using a language model as the sole judge. The current implementation does not automate all aspects of maintainer review, especially whether the candidate added meaningful tests or avoided unrelated refactoring.

### Reference and shortcut patches rather than trusting one successful run

I test the known solution to establish solvability and test the untouched source to establish that work is required. I also test a plausible incomplete fix to detect weak grading. Repeated fresh runs reduce the chance that a passing result depends on prior state. The recorded final local results are two baseline failures, two full-credit oracle-equivalent passes and one shortcut failure per task.

## 5. Task-level design

```mermaid
flowchart LR
    A[Replace existing cache entry] --> B[Account for net weight]
    B --> C[Evict using existing policy]
    C --> D[Recheck target residency]
    D --> E[Update capacity and value]
```

For cache replacement, I test both the case where the old entry remains resident and the case where eviction removes it. I preserve the existing policy instead of treating every replacement as a new insertion. Tests also cover timed caches and invalid oversized values.

```mermaid
flowchart LR
    A[Signed token] --> B[Verify signature]
    B --> C[Decode timestamp]
    C --> D{Datetime conversion valid?}
    D -->|Yes| E[Normal age and return behavior]
    D -->|No| F[BadTimeSignature with payload]
```

For timestamp validation, I test a correctly signed token with an unrepresentable date and check consistent behavior through serializer interfaces. I preserve existing behavior for ordinary tokens and require unrelated exceptions to propagate. This is a conceptual contract diagram, not a mandatory internal implementation sequence.

## 6. Trust boundaries and remaining validation

I do not treat the local grader as a security sandbox. Candidate Python code runs in the grader process and could interfere with it if deliberately malicious. Before evaluating untrusted agents, I would run candidate code with least privilege, isolate trusted tests and reward-writing, restrict filesystem/network access, validate transferred artifacts and enforce resource limits. The current Docker definitions and separate-verifier configuration are a starting point; their runtime isolation has not been tested.

I would also replace distribution snapshots with verified upstream commits, run original regression suites, validate contributing conventions and check for existing fixes. I would pin immutable image digests and build dependencies, then execute native Harbor oracle and model trials. These steps are necessary before claiming a fully reproducible, mergeability-grade benchmark.

For commands, evidence and calibration status, see [README.md](README.md). For the integration contract, see [Harbor separate verifier](https://docs.harborframework.com/tasks/separate-verifier) and [reward format](https://docs.harborframework.com/tasks/verifier).
