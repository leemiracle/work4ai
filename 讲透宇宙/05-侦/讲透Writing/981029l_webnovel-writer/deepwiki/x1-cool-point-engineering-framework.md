<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · extra page Cool-Point Engineering Framework · fetched 2026-11-12 -->

# Cool-Point Engineering Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/high-point-checker.md
- .claude/skills/webnovel-plan/references/cool-points-guide.md
- .claude/skills/webnovel-review/references/cool-points-guide.md

</details>



The **Cool-Point Engineering Framework** is a standardized methodology for designing and auditing "cool-points" (爽点 - *shuǎng diǎn*), which are the primary units of reader satisfaction in webnovels. This framework is operationalized through the `cool-points-guide.md` and enforced by the `high-point-checker` agent. It ensures that narrative progression maintains high engagement by managing tension, payoff, and information asymmetry.

## Core Execution Modes

The framework defines six standard execution modes that categorize how a "cool-point" is delivered to the reader. Each mode has specific pattern requirements and keyword triggers used by the `high-point-checker` during analysis.

| Mode | Pattern | Minimal Requirements |
| :--- | :--- | :--- |
| **Flex & Counter** (装逼打脸) | Contempt → Display of Power → Shock/Regret | Setup + Reversal + Reaction |
| **Underdog Reveal** (扮猪吃虎) | Surface Weakness → Critical Explosion → Amazement | Concealment + Underestimation + Domination |
| **Underdog Victory** (越级反杀) | Power Gap → Strategic/Power-up Win → Disbelief | Gap Display + Strategy/Power-up + Reversal |
| **Authority Challenge** (打脸权威) | Authority Doubt → Proof by Action → Recognition/Awkwardness | Authority Established + Challenge + Success |
| **Villain Downfall** (反派翻车) | Villain Smugness → Plan Failure → Disgrace | Villain Setup + Protagonist Counter + Downfall |
| **Sweet Surprise** (甜蜜超预期) | Flat Daily Life → Unexpected Surprise → Emotional Rise | Anticipation + Exceeding Expectation + Emotion |

Sources: [.claude/agents/high-point-checker.md:27-35](), [.claude/skills/webnovel-review/references/cool-points-guide.md:12-49]()

## The 30/40/30 Formula

To prevent "sudden payoffs" (payoffs without build-up), the framework mandates a structural distribution for every cool-point event.

1.  **Setup (铺垫) - 30%**: Establishing expectations, creating contrast between the current state and the impending reveal, and setting up the **Information Gap**.
2.  **Delivery (兑现) - 40%**: The trigger event, the execution (dialogue/action), and the emotional peak of the cool-point.
3.  **Twist/Aftermath (微反转) - 30%**: A "false ending" where the reader thinks the scene is over, followed by a secondary reveal (e.g., "I have one more thing") and the lingering consequences.

Sources: [.claude/skills/webnovel-review/references/cool-points-guide.md:52-68](), [.claude/agents/high-point-checker.md:76-79]()

## Density and Diversity Standards

The `high-point-checker` evaluates chapter ranges against strict density baselines to ensure pacing consistency.

### Required Density
*   **Per Chapter**: ≥ 1 Small Cool-Point (Single Mode).
*   **Every 5 Chapters**: ≥ 1 Composite Cool-Point (2+ Modes stacked).
*   **Every 10-15 Chapters**: ≥ 1 Milestone Cool-Point (Significant change in protagonist status).

### Diversity Check
The system prevents "monotony risk" by flagging any single execution mode that accounts for >80% of cool-points in the reviewed range. For example, excessive reliance on "Flex & Counter" without "Underdog Victory" or "Villain Downfall" triggers a warning.

Sources: [.claude/agents/high-point-checker.md:38-42](), [.claude/agents/high-point-checker.md:50-67](), [.claude/skills/webnovel-review/references/cool-points-guide.md:92-106]()

## Press-Release (压扬) Ratios

The framework manages the ratio of "Pressure" (tension/suppression) to "Release" (payoff/relief) based on the genre.

| Genre Category | Ratio (Press:Release) | Description |
| :--- | :--- | :--- |
| **Traditional Power Fantasy** | 3:7 | Light suppression, rapid release. |
| **Hardcore Drama** | 5:5 | Balanced narrative weight. |
| **Dark / Tragedy** | 7:3 | Long-term suppression for massive explosive payoff. |

Sources: [.claude/skills/webnovel-review/references/cool-points-guide.md:73-79](), [.claude/agents/high-point-checker.md:80-83]()

## Information Gap Management

Cool-points are engineered by manipulating the "Information Gap" (信息差) between the reader and the characters.

*   **Reader Known**: Information the reader possesses from previous chapters.
*   **Character Known**: Information characters in the current scene possess.
*   **Core Gap**: Information the reader knows but the antagonist/supporting characters do not (e.g., the protagonist's hidden strength). This creates **Anticipation**.
*   **Reversal Info**: New information revealed during the "Twist" phase to exceed reader expectations.

Sources: [.claude/skills/webnovel-review/references/cool-points-guide.md:109-124]()

## Foreshadowing Hierarchy

The framework categorizes foreshadowing (伏笔) into three layers based on the recovery cycle (the number of chapters between the hint and the payoff).

| Layer | Recovery Cycle | Example |
| :--- | :--- | :--- |
| **Core** | 50-300 Chapters | Protagonist's origin, ultimate enemy, cheat source. |
| **Branch** | 30-100 Chapters | Supporting character motives, mysterious items. |
| **Decorative** | 10-30 Chapters | Scene details, small habits, passerby mentions. |

Sources: [.claude/skills/webnovel-review/references/cool-points-guide.md:227-234]()

## Implementation: Data Flow & Logic

The `high-point-checker` agent acts as the primary executor of this framework. It reads chapter content and generates a structured report that influences the subsequent "Polish" phase of the writing pipeline.

### Cool-Point Validation Logic
Title: High-Point Checker Execution Flow
```mermaid
graph TD
    subgraph "Input Space"
        A["正文/ (Chapter Files)"]
    end

    subgraph "Code Entity Space: high-point-checker"
        B["Step 1: Load Target Chapters"]
        C["Step 2: Scan Pattern Keywords"]
        D["Step 3: Density Check"]
        E["Step 4: Type Diversity Check"]
        F["Step 5: Quality Assessment (30/40/30)"]
        G["Step 6: Generate Report"]
    end

    subgraph "Reference Space"
        H["cool-points-guide.md"]
    end

    A --> B
    H -- "Provides 6 Modes & Ratios" --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: [.claude/agents/high-point-checker.md:17-91](), [.claude/skills/webnovel-review/references/cool-points-guide.md:1-10]()

### Structural Relationship
Title: Framework Integration with Skills
```mermaid
graph LR
    subgraph "Skill Layer"
        P["/webnovel-plan"]
        R["/webnovel-review"]
    end

    subgraph "Reference Layer"
        CPG["cool-points-guide.md"]
    end

    subgraph "Agent Layer"
        HPC["high-point-checker"]
    end

    P -- "Loads for Outline Generation" --> CPG
    R -- "Invokes Agent" --> HPC
    HPC -- "Uses Rules from" --> CPG
    HPC -- "Outputs Grade (A-F)" --> R
```
Sources: [.claude/skills/webnovel-plan/references/cool-points-guide.md:1-4](), [.claude/skills/webnovel-review/references/cool-points-guide.md:1-4](), [.claude/agents/high-point-checker.md:85-90]()

---

