<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/oncall-kit · page 5 Evaluation and Validation · fetched 2026-11-22 -->

# Evaluation and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/replay.md](eval/replay.md)
- [test-fixtures/ANSWER-KEY.md](test-fixtures/ANSWER-KEY.md)

</details>



## Purpose and scope

Evaluation connects playbook development to evidence: replay checks whether a playbook can produce a useful diagnosis from information available at detection time, while the fixture corpus provides a controlled environment for setup and grading. Together, these support validation during setup, shadow operation, and after changes to playbooks or infrastructure. [eval/replay.md:6-14]()

This parent page summarizes the relationship between the replay protocol, fixture corpus, and expected outputs. For details, see [Replay Protocol and Grading](#5.1), [Test Fixture Corpus](#5.2), and [Fixture Runbook, Ground Truth and Generator](#5.3). [eval/replay.md:16-35]()

Sources: [eval/replay.md:6-14]()

## Evaluation at a glance

The replay process separates diagnosis from grading: a triage run receives a blinded input, and a fresh grading context compares the resulting diagnosis with what actually happened. The fixture corpus and grader-only answer key supply controlled incidents and expected findings for validation; the answer key must not be shown to the Claude being tested. [eval/replay.md:26-43]()[test-fixtures/ANSWER-KEY.md:4-8]()

**Evaluation flow: from incident input to playbook amendment**

```mermaid
flowchart LR
    Holdout["Resolved holdout incident"] --> Blind["Detection-time input"]
    Blind --> Triage["triage skill"]
    Triage --> Diagnosis["Posted diagnosis"]
    Diagnosis --> FreshGrade["Fresh grading context"]
    GroundTruth["Actual outcome / ground truth"] --> FreshGrade
    FreshGrade --> Grade["✅ / ⚠️ / ❌ / 🚫"]
    Grade --> Results["eval/replay-results.md"]
    Results --> Diff["Proposed playbook diff"]
```

Sources: [eval/replay.md:18-35]()[eval/replay.md:44-64]()[test-fixtures/ANSWER-KEY.md:16-20]()

For the replay protocol, including holdout selection, blinding, grading hygiene, and pass bars, see [Replay Protocol and Grading](#5.1). For the simulated organization and its incident records, see [Test Fixture Corpus](#5.2). [eval/replay.md:18-25]()[test-fixtures/ANSWER-KEY.md:10-20]()

Sources: [eval/replay.md:18-25]()[test-fixtures/ANSWER-KEY.md:10-20]()

## From fixture evidence to expected findings

The fixture workflow links incident evidence—such as threads, alert names, and the blinded pager export—to findings that graders can verify against `ground-truth.json` and `ANSWER-KEY.md`. The answer key describes expected classes, planted behaviors, routing findings, alert-coverage findings, and Phase 3 holdout outcomes. [test-fixtures/ANSWER-KEY.md:16-20]()[test-fixtures/ANSWER-KEY.md:22-30]()[test-fixtures/ANSWER-KEY.md:32-53]()[test-fixtures/ANSWER-KEY.md:64-100]()

**Fixture evidence mapped to codebase artifacts**

```mermaid
flowchart LR
    Threads["corpus/ incident threads"] --> Clustering["Failure-class clustering"]
    Alerts["Alert names / alerts channel"] --> Clustering
    Pager["Blinded pager export"] --> Clustering
    Clustering --> Playbooks["Mined playbooks"]
    Holdouts["Phase 3 holdouts"] --> Replay["eval/replay.md"]
    GroundTruth["ground-truth.json"] --> Grader["ANSWER-KEY.md grader expectations"]
    Replay --> Grader
    Grader --> Results["eval/replay-results.md"]
```

Sources: [test-fixtures/ANSWER-KEY.md:16-20]()[test-fixtures/ANSWER-KEY.md:22-30]()[test-fixtures/ANSWER-KEY.md:84-100]()[eval/replay.md:62-64]()

The fixture runbook, answer key, ground-truth file, and generator have distinct roles in preparing and checking a dry run. For their detailed usage and expected outputs, see [Fixture Runbook, Ground Truth and Generator](#5.3). [test-fixtures/ANSWER-KEY.md:4-8]()[test-fixtures/ANSWER-KEY.md:16-20]()

Sources: [test-fixtures/ANSWER-KEY.md:4-8]()[test-fixtures/ANSWER-KEY.md:16-20]()

## How results inform playbook quality

Replay grades are not just scores: every ❌ or 🚫 should be associated with a concrete proposed amendment to the playbook, and the results are recorded in `eval/replay-results.md`. The protocol also calls out operational measures that complement replay grades, including on-call health, unverified acceptance, and bad changes that escaped. [eval/replay.md:62-64]()[eval/replay.md:99-119]()

**Diagnosis grades feed playbook review**

```mermaid
flowchart LR
    Diagnosis["Diagnosis"] --> Grade["✅ / ⚠️ / ❌ / 🚫"]
    Grade -->| "❌ or 🚫" | Amendment["Proposed playbook diff"]
    Grade --> Results["eval/replay-results.md"]
    Amendment --> Review["Human-reviewed playbook update"]
    Review --> ReplayAgain["Replay with fresh holdouts"]
```

Sources: [eval/replay.md:62-70]()

Use [Replay Protocol and Grading](#5.1) for the scale and acceptance bars; use [Test Fixture Corpus](#5.2) and [Fixture Runbook, Ground Truth and Generator](#5.3) for the controlled cases and grading references. [eval/replay.md:44-70]()[test-fixtures/ANSWER-KEY.md:4-8]()

Sources: [eval/replay.md:44-70]()[test-fixtures/ANSWER-KEY.md:4-8]()

---

