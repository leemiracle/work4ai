<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · extra page SDD Subagent Prompt Templates · fetched 2026-11-19 -->

# SDD Subagent Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md](docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md)
- [skills/subagent-driven-development/SKILL.md](skills/subagent-driven-development/SKILL.md)
- [skills/subagent-driven-development/implementer-prompt.md](skills/subagent-driven-development/implementer-prompt.md)
- [skills/subagent-driven-development/re-review-prompt.md](skills/subagent-driven-development/re-review-prompt.md)
- [skills/subagent-driven-development/references/final-review.md](skills/subagent-driven-development/references/final-review.md)
- [skills/subagent-driven-development/task-reviewer-prompt.md](skills/subagent-driven-development/task-reviewer-prompt.md)

</details>



This page details the prompt templates used by subagents in the Subagent-Driven Development (SDD) workflow. It covers `implementer-prompt.md`, `task-reviewer-prompt.md`, and `re-review-prompt.md`, explaining their purpose, structure, data contracts, and TDD evidence requirements. These templates enforce strict role isolation, model selection discipline, and structured reporting.

Sources:
- [skills/subagent-driven-development/implementer-prompt.md]()
- [skills/subagent-driven-development/task-reviewer-prompt.md]()
- [skills/subagent-driven-development/re-review-prompt.md]()

## Implementer Subagent Prompt Template

The `implementer-prompt.md` template [skills/subagent-driven-development/implementer-prompt.md:1-154]() governs the subagent tasked with implementing a specific task within an implementation plan. 

### Structure and Implementation Flow

The prompt guides the implementer through a sequential workflow:
1.  **Task Description and Context**: Instructs the subagent to read the task brief `[BRIEF_FILE]` and ingest architectural context [skills/subagent-driven-development/implementer-prompt.md:13-21]().
2.  **Pre-work Inquiries**: Encourages clarifying questions prior to writing code [skills/subagent-driven-development/implementer-prompt.md:23-31]().
3.  **Execution Loop**: Implements the task, writes tests (incorporating TDD where mandated), verifies behavior, commits changes, and performs self-review [skills/subagent-driven-development/implementer-prompt.md:33-40]().
4.  **No Subagent Dispatch Rule**: Explicitly forbids the implementer from spawning subagents for implementation or review [skills/subagent-driven-development/implementer-prompt.md:50-60]().
5.  **Code Organization**: Mandates adherence to plan file structures, single-responsibility files, and pattern alignment [skills/subagent-driven-development/implementer-prompt.md:62-73]().
6.  **Escalation Policy**: Defines triggers for `BLOCKED` or `NEEDS_CONTEXT` statuses (e.g., architectural ambiguities, excessive code exploration) [skills/subagent-driven-development/implementer-prompt.md:75-90]().
7.  **Self-Review**: Requires checking completeness, quality, YAGNI discipline, and test pristine status prior to reporting [skills/subagent-driven-development/implementer-prompt.md:92-117]().

```mermaid
graph TD
    "ControllerDispatch" --> "ReadTaskBrief"
    "ReadTaskBrief" --> "AskQuestionsYN"
    "AskQuestionsYN" -->|"Yes"| "ProvideContextAndAnswers"
    "AskQuestionsYN" -->|"No"| "ImplementCode"
    "ProvideContextAndAnswers" --> "ImplementCode"
    "ImplementCode" --> "WriteTests"
    "WriteTests" --> "VerifyWork"
    "VerifyWork" --> "CommitChanges"
    "CommitChanges" --> "SelfReview"
    "SelfReview" --> "WriteReportToReportFile"
    "WriteReportToReportFile" --> "ReturnStatusContract"

    subgraph "ImplementerSubagent"
        "ReadTaskBrief"
        "AskQuestionsYN"
        "ProvideContextAndAnswers"
        "ImplementCode"
        "WriteTests"
        "VerifyWork"
        "CommitChanges"
        "SelfReview"
    end

    subgraph "FilesAndArtifacts"
        "WriteReportToReportFile"
        "ReturnStatusContract"
    end
```
**Diagram: Implementer Execution Flow to Artifact Production**
Sources:
- [skills/subagent-driven-development/implementer-prompt.md:1-154]()

## Task Reviewer Prompt Template

The `task-reviewer-prompt.md` template [skills/subagent-driven-development/task-reviewer-prompt.md:1-209]() coordinates task-scoped reviews. Following SDD cost optimizations, per-task spec compliance and code quality checks are merged into a single review pass to reduce subagent spin-up overhead [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:31-59]().

### Structure and Review Checks

The task reviewer evaluates a single task against two main dimensions using a diff-first reading model:
1.  **Diff-First Reading**: Reads the `[DIFF_FILE]` generated via git redirection once, prohibiting broader codebase crawling unless a concrete cross-cutting risk (e.g., lock ordering, shared mutable state) is named [skills/subagent-driven-development/task-reviewer-prompt.md:34-51]().
2.  **Skepticism Toward Reports**: Treats the implementer's report as unverified claims, specifically evaluating design rationales ("left it per YAGNI") on code merits [skills/subagent-driven-development/task-reviewer-prompt.md:64-72]().
3.  **Part 1: Spec Compliance**: Verifies whether requirements are missing, extra, or misunderstood [skills/subagent-driven-development/task-reviewer-prompt.md:94-114]().
4.  **Part 2: Code Quality**: Assesses separation of concerns, error handling, DRY principles, test validity (behavior vs. mock), and structural boundaries [skills/subagent-driven-development/task-reviewer-prompt.md:115-134]().
5.  **Severity Calibration**: Categorizes findings into Critical, Important (merge-blocking maintainability damage like duplicated logic, swallowed errors, assertion-free tests), and Minor [skills/subagent-driven-development/task-reviewer-prompt.md:145-209]().

```mermaid
graph TD
    "DispatchTaskReviewer" --> "ReadTaskBriefAndConstraints"
    "ReadTaskBriefAndConstraints" --> "ReadImplementerReport"
    "ReadImplementerReport" --> "ReadDiffFile"
    "ReadDiffFile" --> "EvaluateSpecCompliance"
    "EvaluateSpecCompliance" --> "EvaluateCodeQuality"
    "EvaluateCodeQuality" --> "CalibrateSeverities"
    "CalibrateSeverities" --> "OutputTaskReviewReport"

    subgraph "TaskReviewerSubagent"
        "ReadTaskBriefAndConstraints"
        "ReadImplementerReport"
        "ReadDiffFile"
        "EvaluateSpecCompliance"
        "EvaluateCodeQuality"
        "CalibrateSeverities"
    end
```
**Diagram: Task Reviewer Evaluation Pipeline**
Sources:
- [skills/subagent-driven-development/task-reviewer-prompt.md:1-209]()
- [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:31-59]()

## Scoped Re-Review Prompt Template

The `re-review-prompt.md` template [skills/subagent-driven-development/re-review-prompt.md:1-116]() is invoked after an implementer completes a fix round addressing previous findings.

### Purpose and Scoped Constraints

Unlike a fresh review, the re-review is tightly bounded:
1.  **Verification of Findings**: Iterates through each prior Critical/Important finding, delivering an `ADDRESSED` or `NOT ADDRESSED` verdict backed by `file:line` evidence [skills/subagent-driven-development/re-review-prompt.md:16-27]().
2.  **Fix Diff Inspection**: Analyzes the fix diff (`[FIX_BASE_SHA]..[HEAD_SHA]`) strictly for new breakage introduced by the fix [skills/subagent-driven-development/re-review-prompt.md:28-44]().
3.  **Out-of-Scope Observations**: Notes pre-existing or unrelated issues found outside the fix diff as non-blocking items for the controller's ledger [skills/subagent-driven-development/re-review-prompt.md:55-63]().

```mermaid
graph TD
    "DispatchReReviewer" --> "ReadPreviousFindings"
    "ReadPreviousFindings" --> "ReadFixReportAndDiff"
    "ReadFixReportAndDiff" --> "VerdictEachFinding"
    "VerdictEachFinding" --> "CheckFixDiffForBreakage"
    "CheckFixDiffForBreakage" --> "CaptureOutofScopeObservations"
    "CaptureOutofScopeObservations" --> "ProduceRoundVerdict"

    subgraph "ReReviewerSubagent"
        "ReadPreviousFindings"
        "ReadFixReportAndDiff"
        "VerdictEachFinding"
        "CheckFixDiffForBreakage"
        "CaptureOutofScopeObservations"
    end
```
**Diagram: Scoped Re-Review Workflow**
Sources:
- [skills/subagent-driven-development/re-review-prompt.md:1-116]()

## Status Contract and TDD Evidence Requirements

Subagents communicate results back to the controller through rigorous data contracts.

### Implementer Status Contract
The implementer's final message must be concise (under 15 lines) and contain:
-   **Status**: `DONE`, `DONE_WITH_CONCERNS`, `BLOCKED`, or `NEEDS_CONTEXT` [skills/subagent-driven-development/implementer-prompt.md:142]().
-   **Commits created**: Short SHA and subject lines [skills/subagent-driven-development/implementer-prompt.md:143]().
-   **One-line test summary**: e.g., "14/14 passing, output pristine" [skills/subagent-driven-development/implementer-prompt.md:144]().
-   **Report file path**: Path pointing to the detailed breakdown in `[REPORT_FILE]` [skills/subagent-driven-development/implementer-prompt.md:146]().

### TDD Evidence Structure
When TDD is required by the task, the detailed report file must record explicit verification stages:
-   **RED**: The specific test command run, relevant failing output before implementation, and why the failure was expected [skills/subagent-driven-development/implementer-prompt.md:133-134]().
-   **GREEN**: The command run and relevant passing output following code implementation [skills/subagent-driven-development/implementer-prompt.md:135]().

Sources:
- [skills/subagent-driven-development/implementer-prompt.md:128-154]()

---

