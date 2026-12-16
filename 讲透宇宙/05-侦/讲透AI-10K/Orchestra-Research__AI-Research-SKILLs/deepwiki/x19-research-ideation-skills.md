<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Research Ideation Skills · fetched 2026-11-19 -->

# Research Ideation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0-autoresearch-skill/SKILL.md](0-autoresearch-skill/SKILL.md)
- [0-autoresearch-skill/references/agent-continuity.md](0-autoresearch-skill/references/agent-continuity.md)
- [0-autoresearch-skill/references/progress-reporting.md](0-autoresearch-skill/references/progress-reporting.md)
- [0-autoresearch-skill/references/skill-routing.md](0-autoresearch-skill/references/skill-routing.md)
- [0-autoresearch-skill/templates/findings.md](0-autoresearch-skill/templates/findings.md)
- [0-autoresearch-skill/templates/progress-presentation.html](0-autoresearch-skill/templates/progress-presentation.html)
- [0-autoresearch-skill/templates/research-log.md](0-autoresearch-skill/templates/research-log.md)
- [0-autoresearch-skill/templates/research-state.yaml](0-autoresearch-skill/templates/research-state.yaml)
- [21-research-ideation/brainstorming-research-ideas/SKILL.md](21-research-ideation/brainstorming-research-ideas/SKILL.md)
- [21-research-ideation/creative-thinking-for-research/SKILL.md](21-research-ideation/creative-thinking-for-research/SKILL.md)

</details>



This page details the "Research Ideation Skills," specifically `brainstorming-research-ideas` and `creative-thinking-for-research`. These skills are crucial for generating novel research directions and feeding the autonomous research loop by providing new hypotheses and problem reformulations. They enable AI agents to move beyond incremental improvements and explore genuinely new avenues, ensuring the autoresearch process remains dynamic and innovative.

## Purpose and Scope

The `brainstorming-research-ideas` and `creative-thinking-for-research` skills are designed to equip AI agents with advanced ideation capabilities. While `brainstorming-research-ideas` focuses on structured frameworks for discovering high-impact research directions, `creative-thinking-for-research` delves into cognitive science frameworks to foster genuinely novel ideas. Both skills are integral to the `0-autoresearch-skill`'s outer loop, where synthesized results lead to new hypotheses and research directions [0-autoresearch-skill/SKILL.md:61-70](). By leveraging these ideation skills, the autoresearch system can continuously generate fresh perspectives, reformulate problems, and identify new areas for experimentation, thus sustaining the research process.

Sources:
- [0-autoresearch-skill/SKILL.md:61-70]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:1-8]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:1-8]()

## `brainstorming-research-ideas` Skill

The `brainstorming-research-ideas` skill provides structured frameworks for discovering high-impact research directions [21-research-ideation/brainstorming-research-ideas/SKILL.md:10-13](). It is intended for exploring new problem spaces, pivoting between projects, or seeking novel angles on existing work.

### When to Use

This skill is particularly useful when:
*   Starting a new research direction and needing structured exploration.
*   Feeling stuck on a current project and wanting fresh angles.
*   Evaluating whether a half-formed idea has real potential.
*   Preparing for a brainstorming session with collaborators.
*   Transitioning between research areas and seeking high-leverage entry points.
*   Reviewing a field and looking for underexplored gaps.

It should **not** be used when a well-defined research question already exists, or when experimental design/methodology or a literature review is needed [21-research-ideation/brainstorming-research-ideas/SKILL.md:16-28]().

### Core Ideation Frameworks

The skill outlines several core ideation frameworks:

#### 1. Problem-First vs. Solution-First Thinking
This framework distinguishes between starting with a pain point (problem-first) and starting with a new capability (solution-first) [21-research-ideation/brainstorming-research-ideas/SKILL.md:33-45]().
*   **Problem-First**: Begins with a concrete failure or unmet need, leading to impactful work but potentially incremental fixes.
*   **Solution-First**: Starts with a new tool or technique, driving breakthroughs but risking solutions without genuine problems.

The workflow involves classifying an idea, verifying the problem's importance for problem-first, or identifying genuine applications for solution-first, and articulating the gap it addresses [21-research-ideation/brainstorming-research-ideas/SKILL.md:47-52]().

#### 2. The Abstraction Ladder
This framework encourages moving up (generalize), down (instantiate), or sideways (analogize) the abstraction ladder to reveal new ideas [21-research-ideation/brainstorming-research-ideas/SKILL.md:61-69]().
*   **Move Up**: Turns specific results into broader principles (e.g., framework papers).
*   **Move Down**: Tests general paradigms under concrete constraints (e.g., empirical papers).
*   **Move Sideways**: Applies the same abstraction level to an adjacent domain (e.g., cross-pollination).

The workflow involves stating the current focus and then exploring generalizations, specific instances, and analogous applications in other fields [21-research-ideation/brainstorming-research-ideas/SKILL.md:71-76]().

#### 3. Tension and Contradiction Hunting
This framework identifies research opportunities by resolving tensions between seemingly conflicting goals [21-research-ideation/brainstorming-research-ideas/SKILL.md:86-88](). Common tensions include Performance ↔ Efficiency, Privacy ↔ Utility, and Safety ↔ Capability [21-research-ideation/brainstorming-research-ideas/SKILL.md:90-99](). The workflow involves listing desiderata, identifying trade-offs, and determining if the trade-off is fundamental or an artifact of current methods [21-research-ideation/brainstorming-research-ideas/SKILL.md:101-107]().

#### 4. Cross-Pollination (Analogy Transfer)
This framework involves borrowing structural ideas from other disciplines, requiring structural fidelity, non-obvious connections, and testable predictions [21-research-ideation/brainstorming-research-ideas/SKILL.md:117-123](). High-yield source fields for ML research include Neuroscience, Physics, Economics, Ecology, and Control Theory [21-research-ideation/brainstorming-research-ideas/SKILL.md:125-135](). The workflow involves describing the problem in domain-agnostic language and identifying fields that solve structurally similar problems [21-research-ideation/brainstorming-research-ideas/SKILL.md:137-138]().

### `brainstorming-research-ideas` Workflow
The following diagram illustrates the high-level workflow for the `brainstorming-research-ideas` skill.

```mermaid
graph TD
    A[Start Brainstorming] --> B{Identify Research Need};
    B -- "New Direction" --> C[Problem-First Thinking];
    B -- "New Capability" --> D[Solution-First Thinking];
    C --> E[Define Problem/Gap];
    D --> E;
    E --> F[Apply Abstraction Ladder];
    F -- "Generalize" --> F1[Move Up];
    F -- "Instantiate" --> F2[Move Down];
    F -- "Analogize" --> F3[Move Sideways];
    F1 --> G[Identify Tensions];
    F2 --> G;
    F3 --> G;
    G --> H[Cross-Pollination];
    H --> I[Generate Hypotheses];
    I --> J[Refine & Evaluate Ideas];
    J --> K[Feed into Autoresearch Loop];
```
**Diagram: `brainstorming-research-ideas` Workflow**

Sources:
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:10-13]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:16-28]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:33-45]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:47-52]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:61-69]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:71-76]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:86-88]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:90-99]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:101-107]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:117-123]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:125-135]()
- [21-research-ideation/brainstorming-research-ideas/SKILL.md:137-138]()

## `creative-thinking-for-research` Skill

The `creative-thinking-for-research` skill applies cognitive science frameworks to AI research ideation, focusing on generating genuinely novel research directions [21-research-ideation/creative-thinking-for-research/SKILL.md:1-5](). It leverages empirically grounded creative strategies like combinatorial creativity, analogical reasoning, and constraint manipulation.

### When to Use

This skill is best used when:
*   Generating genuinely novel ideas, not incremental extensions.
*   Feeling trapped in a local optimum of thinking.
*   Systematically applying creativity heuristics.
*   Preparing for research ideation sessions.
*   Bridging between fields and seeking structural connections.

It should **not** be used for structured project-level brainstorming (use `brainstorming-research-ideas`), execution help for well-defined problems, or literature surveys [21-research-ideation/creative-thinking-for-research/SKILL.md:23-27](). This skill provides the deeper cognitive engines, while `brainstorming-research-ideas` offers operational workflows [21-research-ideation/creative-thinking-for-research/SKILL.md:28-29]().

### Frameworks for Creative Thinking

The skill details several frameworks:

#### 1. Combinatorial Creativity (Bisociation)
This framework posits that novel ideas arise from combining existing concepts in unexpected ways, a process called **bisociation** [21-research-ideation/creative-thinking-for-research/SKILL.md:32-35](). It emphasizes combining concepts from different domains to create new insights.
The workflow involves selecting two domains, listing core primitives, creating a cross-product matrix, and asking "What would it mean to apply A's concept to B's problem?" [21-research-ideation/creative-thinking-for-research/SKILL.md:45-50](). The key is to find structural, not merely metaphorical, connections [21-research-ideation/creative-thinking-for-research/SKILL.md:61-62]().

#### 2. Problem Reformulation (Representational Change)
Breakthroughs often come from re-representing the problem itself, changing the problem space, constraints, abstraction level, or formalism [21-research-ideation/creative-thinking-for-research/SKILL.md:70-74]().
Reformulation strategies include changing the objective, formalism, granularity, agent, or timescale, or inverting the direction [21-research-ideation/creative-thinking-for-research/SKILL.md:77-86](). The workflow involves stating the problem, identifying hidden assumptions, generating alternatives, and asking if the reformulation makes the problem easier or different in a useful way [21-research-ideation/creative-thinking-for-research/SKILL.md:88-97]().

#### 3. Analogical Reasoning (Structure-Mapping)
Analogy is a core engine of scientific creativity, particularly **structural or relational analogies** where deep causal structures map across domains [21-research-ideation/creative-thinking-for-research/SKILL.md:107-111](). Dunbar's research shows that distant analogies drive the most important discoveries [21-research-ideation/creative-thinking-for-research/SKILL.md:112-113]().

### `creative-thinking-for-research` Workflow
The following diagram illustrates the high-level workflow for the `creative-thinking-for-research` skill.

```mermaid
graph TD
    A[Start Creative Thinking] --> B{Identify Stagnation/Need for Novelty};
    B -- "Need Novelty" --> C[Combinatorial Creativity (Bisociation)];
    B -- "Stuck on Problem" --> D[Problem Reformulation];
    B -- "Seeking Deep Insights" --> E[Analogical Reasoning];
    C --> F[Combine Concepts Across Domains];
    D --> G[Re-represent Problem Space];
    E --> H[Map Structural Relations];
    F --> I[Generate Novel Research Questions];
    G --> I;
    H --> I;
    I --> J[Validate & Refine Ideas];
    J --> K[Feed into Autoresearch Loop];
```
**Diagram: `creative-thinking-for-research` Workflow**

Sources:
- [21-research-ideation/creative-thinking-for-research/SKILL.md:1-5]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:23-27]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:28-29]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:32-35]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:45-50]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:61-62]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:70-74]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:77-86]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:88-97]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:107-111]()
- [21-research-ideation/creative-thinking-for-research/SKILL.md:112-113]()

## Integration with the Autoresearch Loop

The research ideation skills (`brainstorming-research-ideas` and `creative-thinking-for-research`) are critical components of the `0-autoresearch-skill`'s two-loop architecture, particularly feeding into the "OUTER LOOP" [0-autoresearch-skill/SKILL.md:61-70]().

### The Two-Loop Architecture

The `0-autoresearch-skill` operates on a two-loop architecture:
*   **Inner Loop**: Runs rapid experiment iterations with clear optimization targets [0-autoresearch-skill/SKILL.md:66-68]().
*   **Outer Loop**: Synthesizes results, identifies patterns, and steers research direction, leading to new hypotheses [0-autoresearch-skill/SKILL.md:69-72]().

The ideation skills primarily contribute to the **Outer Loop**. When the agent reviews results, finds patterns, and updates `findings.md` [0-autoresearch-skill/SKILL.md:69-70](), it then uses ideation skills to generate new hypotheses and decide the next research direction [0-autoresearch-skill/SKILL.md:71-72]().

### Data Flow and Key Files

The ideation process interacts with several key files managed by the `0-autoresearch-skill`:
*   **`research-state.yaml`**: This file tracks the central state of the project, including the research question, status, and a list of hypotheses [0-autoresearch-skill/templates/research-state.yaml:1-30](). New hypotheses generated by ideation skills are added here.
*   **`findings.md`**: This document contains the evolving narrative synthesis of research findings, current understanding, key results, patterns, and open questions [0-autoresearch-skill/templates/findings.md:1-43](). The insights gathered here are crucial input for the ideation skills.
*   **`research-log.md`**: A chronological record of research decisions and actions [0-autoresearch-skill/templates/research-log.md:1-4](). Ideation sessions and the resulting new directions are logged here.

### Agent Continuity and Ideation Triggers

The agent continuity mechanism, such as Claude Code's `/loop` or OpenClaw's cron job, periodically prompts the agent to "Continue autoresearch. Read `research-state.yaml` and `findings.md`. Check: is the current experiment done? Are there errors? Is progress stalling? If everything is on track, keep working. If something is wrong, step back and fix it. Never idle." [0-autoresearch-skill/references/agent-continuity.md:15-17]().

During these checks, if the agent determines that enough inner loop results have accumulated, or if progress stalls, it can trigger the ideation skills. The `0-autoresearch-skill` explicitly states: "Brainstorm new ideas using `21-research-ideation/` skills when you're stuck or when results open unexpected questions" [0-autoresearch-skill/SKILL.md:91-92]().

### Ideation in the Autoresearch Loop
The following diagram illustrates how the ideation skills integrate into the `0-autoresearch-skill`'s two-loop architecture.

```mermaid
graph TD
    A[Autoresearch Start] --> B(BOOTSTRAP);
    B --> C{Outer Loop Trigger?};
    C -- "No" --> D(INNER LOOP: Experiment, Measure, Record);
    D --> C;
    C -- "Yes" --> E(OUTER LOOP: Review Results, Find Patterns);
    E --> F{Need New Ideas?};
    F -- "Yes" --> G1["brainstorming-research-ideas" skill];
    F -- "Yes" --> G2["creative-thinking-for-research" skill];
    G1 --> H[Generate New Hypotheses];
    G2 --> H;
    H --> I[Update research-state.yaml];
    H --> J[Update findings.md];
    H --> K[Update research-log.md];
    I --> L[Decide New Direction];
    J --> L;
    K --> L;
    L --> D;
    E --> M{Finalize?};
    M -- "Yes" --> N(FINALIZE: Write Paper, Present);
    M -- "No" --> D;

    subgraph Autoresearch Loop
        B
        C
        D
        E
        M
        N
    end

    subgraph Ideation Skills
        G1
        G2
        H
        I
        J
        K
        L
    end

    style G1 fill:#f9f,stroke:#333,stroke-width:2px
    style G2 fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Research Ideation in the Autoresearch Loop**

Sources:
- [0-autoresearch-skill/SKILL.md:61-72]()
- [0-autoresearch-skill/SKILL.md:91-92]()
- [0-autoresearch-skill/references/agent-continuity.md:15-17]()
- [0-autoresearch-skill/templates/findings.md:1-43]()
- [0-autoresearch-skill/templates/research-log.md:1-4]()
- [0-autoresearch-skill/templates/research-state.yaml:1-30]()

---

