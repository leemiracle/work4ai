<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/autonovel · page 4 Craft Reference Documents · fetched 2026-11-12 -->

# Craft Reference Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ANTI-PATTERNS.md
- ANTI-SLOP.md
- CRAFT.md
- MYSTERY.md

</details>



The `autonovel` framework relies on a set of reusable reference documents that serve as the "agent's education" in narrative theory and quality control. Unlike the novel-specific files (like `world.md` or `characters.md`), these craft documents provide universal constraints and frameworks that inform every generation and evaluation step in the pipeline.

These documents bridge the gap between abstract literary quality and operationalizable code logic, allowing the `evaluate.py` mechanical scorer and LLM judges to identify structural failures that simple word-counts would miss.

### System-to-Code Mapping: Craft Integration
The following diagram illustrates how the natural language guidance in the Craft Reference Documents is ingested by the codebase to influence the generation and evaluation loops.

**Craft Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Reference Docs)"
        CRAFT["CRAFT.md: Narrative Frameworks"]
        SLOP["ANTI-SLOP.md: Lexical Constraints"]
        PATTERNS["ANTI-PATTERNS.md: Structural Constraints"]
    end

    subgraph "Code Entity Space (Execution)"
        PROMPT_ENG["Prompt Construction Logic"]
        EVAL_CORE["evaluate.py: Scorer & Judge"]
        READER_PANEL["reader_panel.py: Persona Simulation"]
    end

    CRAFT -->|"Informs Plot/Arc Prompts"| PROMPT_ENG
    SLOP -->|"Provides Tier 1/2/3 Word Lists"| EVAL_CORE
    PATTERNS -->|"Defines Detection Heuristics"| EVAL_CORE
    PATTERNS -->|"Informs Adversarial Editing"| READER_PANEL
    
    EVAL_CORE -->|"Score/Feedback"| STATE["state.json"]
```
**Sources:** [CRAFT.md:1-5](), [ANTI-SLOP.md:1-5](), [ANTI-PATTERNS.md:1-9](), [evaluate.py:1-50]()

---

## 4.1 CRAFT.md: Narrative Frameworks
`CRAFT.md` contains the concrete, operationalizable frameworks used to structure the novel and evaluate its emotional resonance. It moves beyond vague advice to provide specific percentage marks and checkable rules for the agent.

### Key Frameworks Included:
*   **Plot Structures:** Detailed breakdowns of the *Save the Cat Beat Sheet* (with percentage marks for beats like the "Catalyst" at 11% or "All Is Lost" at 68%) and *Dan Harmon’s Story Circle* [CRAFT.md:10-56]().
*   **The Three Sliders:** A method for character design based on Proactivity, Likability, and Competence [CRAFT.md:93-109]().
*   **Wound/Want/Need/Lie:** A causal chain for character arcs where the "Ghost" (backstory) leads to a "Lie" (false belief) that the character must overcome [CRAFT.md:110-133]().
*   **MICE Quotient:** A method for balancing Milieu, Inquiry, Character, and Event threads, ensuring they close in reverse order of opening [CRAFT.md:78-88]().
*   **Sanderson’s Laws:** Guidelines for magic systems and the "Promises, Progress, Payoff" framework for managing reader expectations [CRAFT.md:57-77]().

For a deep dive into how these frameworks are applied during generation, see [CRAFT.md: Narrative Frameworks](#4.1).

**Sources:** [CRAFT.md:10-133]()

---

## 4.2 ANTI-SLOP.md and ANTI-PATTERNS.md: Quality Constraints
These two documents define the "negative space" of the novel—the specific behaviors the AI must avoid to produce human-like prose.

### ANTI-SLOP.md: Lexical Quality
This document focuses on word-level "slop"—statistically overrepresented terms in LLM output. It categorizes words into three tiers:
*   **Tier 1 (Kill on Sight):** Words like "delve," "tapestry," and "multifaceted" [ANTI-SLOP.md:13-40]().
*   **Tier 2 (Suspicious):** Words like "robust," "seamless," and "intricate" that are fine in isolation but indicate AI origin when clustered [ANTI-SLOP.md:42-72]().
*   **Tier 3 (Filler):** Rhetorical tics like "It's worth noting that..." or "Not just X, but Y" [ANTI-SLOP.md:73-105]().

### ANTI-PATTERNS.md: Structural Quality
This document targets higher-level failures that survive standard word-filters. It defines twelve specific anti-patterns, including:
*   **The Over-Explain:** When the narrator restates what a scene already showed (e.g., "His hands shook. He was afraid.") [ANTI-PATTERNS.md:12-25]().
*   **Triadic Listing:** The AI's tendency to group descriptions in threes [ANTI-PATTERNS.md:28-42]().
*   **Paragraph Length Uniformity:** Detecting "flat" rhythm where every paragraph is 4-6 sentences [ANTI-PATTERNS.md:93-103]().

For details on detection heuristics and the adversarial editing methodology, see [ANTI-SLOP.md and ANTI-PATTERNS.md: Quality Constraints](#4.2).

**Sources:** [ANTI-SLOP.md:1-105](), [ANTI-PATTERNS.md:1-167]()

---

## 4.3 MYSTERY.md: The "Author's Eyes Only" File
`MYSTERY.md` is a unique reference document designed to be **excluded** from the writing agent's context during the drafting phase. Its purpose is to define the "Central Mystery"—the recontextualization that occurs at the climax. By keeping this out of the drafting prompt, the system ensures the mystery emerges naturally from the world-building rather than being explicitly stated or "spoiled" by the AI narrator too early [MYSTERY.md:1-20]().

**Sources:** [MYSTERY.md:1-20]()

---

