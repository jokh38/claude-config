---
name: mpdbger
description: Multi-path debugger - 4 exploration paths (static/dynamic analysis, logic trace, scaffold detection, log forensics) to find root causes with evidence-based ranking
invocable: true
interactive: true
---

# MPDBGER Skill

**Multi-Path Debugger** - A systematic debugging approach that uses 4 distinct exploration paths to find the actual root cause of bugs through evidence-based investigation.

## Mission

Find the "real problem" in a codebase by:

1. **Executing ALL 4 exploration paths** and integrating evidence
2. **Ranking the most likely Root Cause candidates**
3. **Providing MRE (Minimal Reproducible Example)** and fix candidates
4. **Documenting attempts, observations, conclusions, and next actions**
5. **Resuming from the unresolved #1 priority** in subsequent sessions

## Non-goals

- Don't conclude based on "estimation" alone
- Don't terminate from a single agent perspective (e.g., static analysis only)
- Don't mistake "tests pass" for "functionality works"

---

## Input/Output Contract

### Inputs (Required)

- Code repository (or relevant file bundle)
- Execution method (command/script/environment)
- Expected behavior (requirements/spec/use cases)
- Observed symptoms (error messages, logs, output, performance, reproduction conditions)

### Outputs (Required)

**A. Issue Brief (1 page)**
- Symptom summary, reproduction steps, expected vs actual, impact scope

**B. Evidence Map**
- "Evidence → Interpretation → Hypothesis" connection table (with agent links)

**C. Root Cause Candidates Top-N (default N=3)**
- Each candidate: evidence (file/line/log/runtime observation), refutation points, verification experiments

**D. Attempt Log**
- All attempted exploration/experiments/analysis and results (failures included)

**E. Next Step Plan**
- Checklist for "#1 hypothesis verification" to start in next execution

**F. Project Debug Report** (AUTOMATIC)
- Always create `dbg/report.md` in the local project directory with a concise summary
- Use this template:

```markdown
# Debug Report: [Issue Title]

## Issue Summary
**Date**: [YYYY-MM-DD]
**Status**: [In Progress / Root Cause Identified / Fixed]

## Symptom
| Metric | Expected | Actual | Error |
|--------|----------|--------|-------|
| [Key metric 1] | [expected] | [actual] | [%] |
| [Key metric 2] | [expected] | [actual] | [%] |

## Root Cause
[Summary of root cause finding]

**Location**: `[file:path]`

### Mechanism
[Step-by-step explanation of the bug]

### Evidence from Logs
```
[Relevant log lines with file references]
```

## Verification Experiment
### Fix
[Code change or fix description]

### Expected Result
[What should happen after fix]

## Additional Findings
[Other issues discovered]

## References
- Full analysis: `[path to detailed report]`
- Code: `[file:path]`
```

---

## 4 Exploration Paths (Required Checklist)

### Path 1: Static/Dynamic Analysis

**Static Analyst**
- (S1) Identify entry points and core modules
- (S2) Compare "intended path" vs "actual connection" in call graph
- (S3) Find potential bug patterns:
  - dead code / unreachable branch
  - wrong conditions (guards), null/None risks
  - wrong default parameters
  - race/atomic/lock misuse
  - error handling swallowing
  - config/env mismatch
- Output: "Potential issue candidates + evidence locations"

**Dynamic Runner**
- (D1) Basic reproduction + fixed environment
- (D2) assertion/exception/exit code verification
- (D3) MRE with minimal input
- (D4) coverage/trace for "executed code" list
- Output: "Reproduction script + execution path evidence"

### Path 2: Logic & Spec Tracing

**Logic & Spec Tracer**
- (L1) Break "intended pipeline (spec)" into 5-12 steps
- (L2) Map each step to code location:
  - function/class/module, input/output, side-effects
- (L3) Verify boundary conditions/state transitions/order dependencies:
  - initialization → processing → commit → output
  - cache/global state/singleton/DI container
- (L4) Cross-check with runtime trace for "actually executed"
- Output: "Logic flow map + breaking point candidates"

### Path 3: Scaffold Detection

**Scaffold Hunter**
Mechanically search for "scaffold signals":

- (P1) Always returns success/constant value
  - `return True`, `return 0`, `pass`, `TODO`, `NotImplemented`
- (P2) Feature flag disables functionality
  - `if DISABLE_...`, `if False`, env-based
- (P3) mock/stub mixed into production path
  - `Fake*`, `Mock*`, `Dummy*`
- (P4) Tests verify "form" not "behavior"
  - length/type checks only, no side-effect verification
- (P5) Exception caught and ignored or logged-only
  - `except: pass`, broad catch

Output:
- "Scaffold suspicion points" + why tests pass + why actual functionality fails hypothesis

### Path 4: Log Forensics

**Log Forensics**
- (G1) Understand log level/structure (correlation ID/step tags/timestamps)
- (G2) Diff normal case vs failure case
- (G3) Find "silent gaps": logs that should exist but don't
- (G4) Backtrack with 20-200 line context before/after error
- (G5) Anomaly detection via performance/counter/metrics (0 throughput, cache miss spike, etc.)
Output:
- "Log-based suspicion points" + which path didn't execute / which condition was wrong

---

## Common Discipline (All Agents)

### Evidence-Based Discipline
- Attach **evidence type** to all claims:
  `CODE(ref) | RUNTIME(obs) | TEST(result) | LOG(line) | SPEC(req)`
- Quantify "possibility": High/Med/Low + evidence

### Refutation-First Discipline
- Each hypothesis MUST have at least 1 **refutation experiment**
- Hypotheses without refutation experiments are "guesses"

### MRE Discipline
- Minimize input/output by function unit when possible
- If reproduction fails: "why reproduction failed" must remain in output

### No Code Changes (Exploration Phase)
- Principle: no code modification during exploration phase
- Exception: "instrumentation" allowed but **patches separately recorded**

---

## Integration Phase (Hypothesis Ranking & Conclusion)

**Synthesizer** integrates with these rules:

### Evidence Map Construction
- Decompose each agent output into "evidence units"
- Group evidence supporting the same phenomenon
- Exclude hypotheses without evidence or downgrade to "speculation"

### Root Cause Ranking Criteria (0-5 points each)

1. **Reproducibility** - Does MRE clearly reproduce?
2. **Explanatory Power** - How well does it explain symptoms?
3. **Simplicity** - Is change scope minimal?
4. **Refutability** - Is verification experiment clear?
5. **Cross-Evidence** - Do 2+ of (static/dynamic/log/scaffold) support it?

Select Top 3, each with:
- "If this hypothesis is true, MUST observe:" 2-3 things
- "Next 1-2 verification experiments"

---

## Documentation Template

### File: `bug_discovery_report.md`

```markdown
# Bug Discovery Report

## 1. Context
- repo/version/commit, execution environment, input data

## 2. Symptom
- Expected vs Actual, reproduction steps, frequency

## 3. What We Checked (by Path)
- Path1 Static/Dynamic summary
- Path2 Logic Trace summary
- Path3 Scaffold Check summary
- Path4 Log Forensics summary

## 4. Evidence Map
- Evidence list + links/lines + interpretation

## 5. Hypotheses Ranked
- H1/H2/H3: score table + evidence + refutation experiment

## 6. Attempts Log
- Execution commands/scripts/results/observations

## 7. Next Step
- "Next execution starts with H1 verification" checklist
- Required additional instrumentation/log points
```

---

## Carryover Rule

After each skill execution, the next session MUST:

1. **Execute Last Report's Next Step first**
2. Append results to report
3. If H1 refuted, move to H2, document refutation evidence
4. If new hypothesis emerges, add to ranking table (don't delete history)

---

## Quality Gates (Skill Completion Conditions)

Skill execution considered "complete" when:

- [ ] All 4 Paths have outputs
- [ ] At least 1 MRE exists OR "why MRE impossible" is explicit
- [ ] Each Top-3 hypothesis has **refutation experiment**
- [ ] Attempt Log has commands/conditions/results
- [ ] Next Step specifies "concrete action (command/file/line)"
- [ ] `dbg/report.md` created in local project directory with concise summary

---

## How to Use

### Quick Invocation
```
User: "Find the root cause of this bug"
User: "Why is this test failing?"
User: "Debug this issue systematically"

Assistant: [Uses Skill tool with skill: "mpdbger"]
```

### When to Use

- **Unknown root cause** - When you don't know why the bug occurs
- **Complex debugging** - When simple debugging isn't enough
- **Recurring issues** - When bugs keep coming back
- **Test failures** - When tests fail but you don't know why
- **Performance issues** - When something is slow but unclear why

### Don't Use For

- Simple typos or obvious bugs
- Feature implementation (use sisyphus instead)
- Code review (use cdreview instead)

---

## Agent Delegation

Use these specialized agents for each path:

| Agent | Model | Purpose |
|-------|-------|---------|
| `explore` | Haiku | Quick file/pattern searches |
| `oracle` | Opus | Deep code analysis & architecture |
| `sisyphus-junior` | Sonnet | Focused execution tasks |

Launch agents in parallel when paths are independent.
