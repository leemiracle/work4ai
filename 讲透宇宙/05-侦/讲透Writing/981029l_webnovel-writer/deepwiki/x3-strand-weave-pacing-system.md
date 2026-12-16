<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · extra page Strand Weave Pacing System · fetched 2026-11-12 -->

# Strand Weave Pacing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/pacing-checker.md
- .claude/settings.local.json
- .claude/skills/webnovel-review/references/strand-weave-pattern.md

</details>



The **Strand Weave Pacing System** is a tri-linear narrative balancing framework designed to prevent reader fatigue and maintain structural variety in long-form webnovels. It categorizes every chapter into one of three functional "strands"—**Quest**, **Fire**, or **Constellation**—and enforces hard constraints on their distribution and frequency using the `pacing-checker` agent and the `strand_tracker` state object.

## 1. The Tri-Linear Strand Model

The system classifies narrative content based on its dominant function. While a chapter may contain elements of multiple strands, it is assigned a single **Dominant Strand** (occupying $\ge 60\%$ of content) for tracking purposes [.claude/agents/pacing-checker.md:57-59]().

| Strand | Type | Ideal Ratio | Definition | Typical Plot Elements |
| :--- | :--- | :--- | :--- | :--- |
| **Quest** | Main Line | 55-65% | Core tasks, leveling, combat, and progression. | Sect competitions, secret realms, breakthroughs, revenge. |
| **Fire** | Emotional | 20-30% | Relationship development (romance, friendship, mentorship). | First encounters, ambiguous tension, hero saving the beauty. |
| **Constellation** | Worldbuilding | 10-20% | Setting expansion, factions, social networks, and lore. | Revealing hidden powers, new continents, protagonist's origins. |

Sources: [.claude/skills/webnovel-review/references/strand-weave-pattern.md:12-18](), [.claude/agents/pacing-checker.md:51-55]()

## 2. Pacing Constraints and Enforcement

The system imposes "Low Freedom" rules that must be executed to ensure the narrative does not become monotonous. These are enforced by the `pacing-checker` during the review phase [.claude/skills/webnovel-review/references/strand-weave-pattern.md:20-27]().

### 2.1 Hard Constraints (Warning Thresholds)

| Rule | Violation Condition | Severity | Impact of Violation |
| :--- | :--- | :--- | :--- |
| **Quest Overload** | Continuous Quest $\ge$ 5 chapters | High | Combat fatigue; lack of emotional depth. |
| **Fire Drought** | Gap since last Fire > 10 chapters | Medium | Stagnant character relationships; reduced empathy. |
| **Constellation Absence** | Gap since last Constellation > 15 chapters | Low | Thin worldbuilding; lack of scale/stakes. |

Sources: [.claude/agents/pacing-checker.md:87-94](), [.claude/skills/webnovel-review/references/strand-weave-pattern.md:20-27]()

### 2.2 System Flow: Natural Language to Code Entities

The following diagram illustrates how the abstract pacing concepts are mapped to specific files and data structures within the codebase.

**Strand Enforcement Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Narrative Pacing Rules"]
        B["Quest/Fire/Constellation Concepts"]
    end

    subgraph "Code Entity Space"
        C[".claude/agents/pacing-checker.md"]
        D[".claude/skills/webnovel-review/references/strand-weave-pattern.md"]
        E["state.json (strand_tracker)"]
        F["scripts/status_reporter.py"]
    end

    A -->|Defined in| D
    B -->|Classified by| C
    C -->|Reads/Writes| E
    F -->|Analyzes| E
    F -->|Reports to| C
```
Sources: [.claude/agents/pacing-checker.md:31-45](), [.claude/skills/webnovel-review/references/strand-weave-pattern.md:1-8]()

## 3. Technical Implementation

### 3.1 The Strand Tracker (`state.json`)
The `strand_tracker` is a persistent object within `state.json` that maintains the narrative's historical distribution. It is updated by the `Data Agent` after every chapter generation [.claude/skills/webnovel-review/references/strand-weave-pattern.md:105-106]().

```json
{
  "strand_tracker": {
    "last_quest_chapter": 45,
    "last_fire_chapter": 43,
    "last_constellation_chapter": 40,
    "current_dominant": "quest",
    "chapters_since_switch": 3,
    "history": [
      {"chapter": 45, "strand": "quest"},
      {"chapter": 46, "strand": "quest"}
    ]
  }
}
```
Sources: [.claude/skills/webnovel-review/references/strand-weave-pattern.md:30-41](), [.claude/agents/pacing-checker.md:72-85]()

### 3.2 Automated Analysis via `status_reporter`
The `pacing-checker` utilizes the `status_reporter.py` script to perform automated trend analysis across the entire project history.

**Execution Command:**
`python -m scripts.status_reporter --focus strand --project-root "${PROJECT_ROOT}"` [.claude/agents/pacing-checker.md:37-39]()

The script calculates:
1. **Distribution Statistics**: Percentage of each strand over the last 20 chapters [.claude/agents/pacing-checker.md:121-131]().
2. **Violation Detection**: Flags gaps that exceed the defined thresholds [.claude/agents/pacing-checker.md:41-45]().

### 3.3 The Pacing Review Workflow
The `pacing-checker` follows a structured protocol to evaluate the narrative flow of a specific chapter range [.claude/agents/pacing-checker.md:17-18]().

**Pacing Check Sequence**
```mermaid
sequenceDiagram
    participant PC as pacing-checker (Agent)
    participant SR as status_reporter.py
    participant SJ as state.json
    participant CH as Chapter Content (.md)

    PC->>SJ: Read strand_tracker history
    PC->>CH: Analyze dominant strand (60% rule)
    PC->>SR: Invoke --focus strand
    SR->>SJ: Calculate historical trends
    SR-->>PC: Return distribution & violations
    PC->>PC: Apply Warning Thresholds
    Note over PC: Generate Pacing Review Report
```
Sources: [.claude/agents/pacing-checker.md:19-47](), [.claude/agents/pacing-checker.md:144-147]()

## 4. Anti-Patterns
The system explicitly forbids the following patterns to ensure quality:
*   **Approval of 5+ consecutive Quest chapters** without a high-severity warning [.claude/agents/pacing-checker.md:207]().
*   **Ignoring Fire droughts** exceeding 10 chapters [.claude/agents/pacing-checker.md:208]().
*   **Static Pacing**: Accepting identical patterns (e.g., exactly 4 Quest, 1 Fire) across 20+ chapters, which creates predictable and robotic narrative rhythms [.claude/agents/pacing-checker.md:209]().

Sources: [.claude/agents/pacing-checker.md:205-210](), [.claude/skills/webnovel-review/references/strand-weave-pattern.md:101-106]()

---

