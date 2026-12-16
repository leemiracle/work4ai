<!-- source: DeepWiki mcp.deepwiki.com · repo revfactory/harness · page 5 Quality Assurance & Testing · fetched 2026-11-13 -->

# Quality Assurance & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)

</details>



The Quality Assurance (QA) and Testing phase in Harness is the final stage of the skill and agent generation lifecycle, occurring in Phase 6 of the `harness` meta-skill workflow [skills/harness/SKILL.md:188-193](). It ensures that the generated artifacts—whether they are individual skills or complex multi-agent teams—meet functional requirements and maintain "Integration Coherence" across component boundaries.

Harness moves beyond simple static analysis by employing dynamic validation strategies, including parallel "With-skill vs. Without-skill" benchmarking and specialized QA agents designed to detect runtime defects that escape standard TypeScript compilers [skills/harness/references/qa-agent-guide.md:32-37]().

## Validation Framework Overview

The testing subsystem is divided into two primary methodologies: automated skill benchmarking and agent-based integration testing.

### 1. Skill Benchmarking (With vs. Without)
This methodology focuses on quantifying the value-add of a specific skill. By spawning two parallel subagents—one equipped with the new skill and a "baseline" agent without it—Harness measures improvements in accuracy, token efficiency, and execution time [skills/harness/references/skill-testing-guide.md:75-93]().

*   **Assertion-Based Scoring**: Objective criteria (e.g., "File X was created with valid JSON") are used to calculate a pass rate [skills/harness/references/skill-testing-guide.md:116-162]().
*   **Trigger Verification**: A suite of "should-trigger" and "should-NOT-trigger" (near-miss) queries ensures the skill's YAML description correctly invokes the model only when appropriate [skills/harness/references/skill-testing-guide.md:233-274]().

For details, see [Skill Testing & Iterative Improvement](#5.1).

### 2. Integration Coherence Verification (ICV)
When building multi-agent teams, the primary source of failure is the "Boundary Mismatch"—where two agents work correctly in isolation but fail at the connection point (e.g., an API returning camelCase while the Frontend expects snake_case) [skills/harness/references/qa-agent-guide.md:19-31]().

*   **QA Agent Role**: A specialized `qa-inspector` agent is defined in `.claude/agents/` to perform "Cross-Comparison" (reading both sides of a boundary simultaneously) [skills/harness/references/qa-agent-guide.md:178-212]().
*   **Incremental QA**: Validation is performed immediately after each module is completed, rather than waiting for the entire system build to finish [skills/harness/references/qa-agent-guide.md:131-138]().

For details, see [QA Agent Integration](#5.2).

## Testing Architecture: Code to Concept Map

The following diagram illustrates how the testing concepts map to the physical workspace structure and agent roles.

**Harness Testing Infrastructure**
```mermaid
graph TD
    subgraph "Workspace Space (_workspace/)"
        WS["_workspace/"]
        IT["iteration-N/"]
        EV["eval-descriptive-name/"]
        OUT_W["with_skill/outputs/"]
        OUT_B["without_skill/outputs/"]
        META["eval_metadata.json"]
    end

    subgraph "Agent Space (Code Entities)"
        GRADER["Grader Agent (5-1)"]
        COMP["Comparator Agent (5-2)"]
        QA_A["qa-inspector (.claude/agents/qa-inspector.md)"]
    end

    WS --> IT
    IT --> EV
    EV --> OUT_W
    EV --> OUT_B
    EV --> META

    OUT_W -- "Assertion Check" --> GRADER
    OUT_B -- "Baseline Comparison" --> GRADER
    OUT_W -- "Blind A/B Test" --> COMP
    
    QA_A -- "Cross-reads" --> OUT_W
```
**Sources:** [skills/harness/references/skill-testing-guide.md:278-308](), [skills/harness/references/skill-testing-guide.md:166-196](), [skills/harness/references/qa-agent-guide.md:174-212]()

---

## 5.1 Skill Testing & Iterative Improvement
The skill testing framework is designed to eliminate "vague" quality assessments. It relies on a rigorous iterative loop: **Write → Execute → Evaluate → Improve → Re-test** [skills/harness/references/skill-testing-guide.md:29-30]().

### Key Components
| Component | Description |
| :--- | :--- |
| **Baseline Selection** | Comparing a new skill against "No Skill" or an older version of the same skill [skills/harness/references/skill-testing-guide.md:95-101](). |
| **Assertion Scoring** | Programmatic or agent-led checks that return boolean pass/fail results [skills/harness/references/skill-testing-guide.md:116-130](). |
| **Trigger Eval** | 20+ queries to test the sensitivity of the skill's trigger description [skills/harness/references/skill-testing-guide.md:235-255](). |
| **Iterative Refinement** | Generalizing feedback to prevent "overfitting" to a single test case [skills/harness/references/skill-testing-guide.md:205-211](). |

For a deep dive into writing test prompts and managing the iteration workspace, see the [Skill Testing & Iterative Improvement](#5.1) child page.

**Sources:** [skills/harness/references/skill-testing-guide.md:1-308]()

---

## 5.2 QA Agent Integration
QA in Harness is not just "testing"; it is "Integration Coherence Verification." This methodology addresses the fact that `npm run build` or TypeScript's strict mode often fails to catch runtime contract mismatches [skills/harness/references/qa-agent-guide.md:32-37]().

### Boundary Mismatch Patterns
Harness identifies specific "Boundary Mismatches" that the QA agent is trained to find:
*   **API vs. Hook**: Shape mismatches (e.g., `{projects: []}` vs `[]`) [skills/harness/references/qa-agent-guide.md:23-25]().
*   **Path vs. Link**: File system routes not matching `href` attributes [skills/harness/references/qa-agent-guide.md:27-27]().
*   **State vs. Code**: Defined state transitions in `STATE_TRANSITIONS` missing their implementation in the logic [skills/harness/references/qa-agent-guide.md:75-86]().

**QA "Both Sides" Methodology**
```mermaid
sequenceDiagram
    participant QA as qa-inspector (Agent)
    participant P as Producer (e.g. API Route)
    participant C as Consumer (e.g. Frontend Hook)

    Note over QA: Principle: "Read Both Sides Simultaneously"
    QA->>P: Extract NextResponse.json() shape
    QA->>C: Extract fetchJson<T> generic type
    rect gray
        Note right of QA: Comparison Logic
        QA->>QA: Compare shape vs T
        QA->>QA: Check for snake_case/camelCase mismatch
    end
    QA->>C: Request fix (Line: X)
```
**Sources:** [skills/harness/references/qa-agent-guide.md:196-206](), [skills/harness/references/qa-agent-guide.md:44-54]()

For the full QA agent template and a list of the 7 real-world bug case studies, see the [QA Agent Integration](#5.2) child page.

**Sources:** [skills/harness/references/qa-agent-guide.md:1-229]()

---

