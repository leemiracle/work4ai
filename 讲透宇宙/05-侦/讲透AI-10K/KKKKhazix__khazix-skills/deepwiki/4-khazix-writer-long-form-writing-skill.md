<!-- source: DeepWiki mcp.deepwiki.com · repo KKKKhazix/khazix-skills · page 4 khazix-writer: Long-Form Writing Skill · fetched 2026-11-19 -->

# khazix-writer: Long-Form Writing Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [khazix-writer/SKILL.md](khazix-writer/SKILL.md)

</details>



The `khazix-writer` skill is designed to transform raw inputs—such as PDFs, interview transcripts, news links, or product briefs—into long-form articles that embody the "Digital Life Khazix" (数字生命卡兹克) persona. It is a specialized content production engine optimized for the WeChat Official Account ecosystem, focusing on high-quality human-AI collaboration rather than simple automated generation.

## The Khazix Persona: "Digital Life Khazix"

The core of this skill is the Khazix persona, defined as a seasoned AI industry veteran who speaks as a "knowledgeable ordinary person" [khazix-writer/SKILL.md:14-16](). The writing style avoids corporate jargon and academic stiffness, opting instead for "living person" (活人感) authenticity [khazix-writer/SKILL.md:24-25]().

### Core Values
*   **Persistent Curiosity:** Approaching new technology with excitement rather than fear [khazix-writer/SKILL.md:22-22]().
*   **Radical Sincerity:** Admitting ignorance or product flaws openly to build reader trust [khazix-writer/SKILL.md:26-27]().
*   **First-Hand Experience:** Prioritizing personal anecdotes and "boots-on-the-ground" testing over abstract commentary [khazix-writer/SKILL.md:119-120]().

## Human-AI Collaboration Model

The skill operates on a specific division of labor. AI handles background research, structural suggestions, and drafting based on specific angles, while the human provides the "soul"—the core creative angle, emotional resonance, and unique personal experiences [khazix-writer/SKILL.md:47-71]().

### The Collaboration Pipeline

The following diagram illustrates the workflow between the User (Human) and the `khazix-writer` skill entities.

**Diagram: khazix-writer Collaborative Workflow**
```mermaid
graph TD
    subgraph "Human Space (Input & Intuition)"
        A["User Input (PDF/Link/Transcript)"] --> B["Core Creative Angle"]
        B --> C["Personal Experience/Emotion"]
    end

    subgraph "khazix-writer Entity Space"
        D["SKILL.md (Persona & Rules)"]
        E["HKR_Quality_Check (H/K/R)"]
        F["Article_Archetype_Selection"]
        G["Drafting_Engine"]
    end

    C --> E
    E --> F
    F --> G
    D -.-> G

    subgraph "Output & Refinement"
        G --> H["Self_Inspection_System (L1-L4)"]
        H --> I["Final Article Output"]
    end
```
Sources: [khazix-writer/SKILL.md:30-83]()

## Content Framework

### Input Processing & HKR Quality Check
Before writing, the skill evaluates the source material against the **HKR Matrix** [khazix-writer/SKILL.md:36-41]():
*   **H (Happy):** Is it interesting or suspenseful?
*   **K (Knowledge):** Does it provide actual information value?
*   **R (Resonance):** Does it trigger an emotional "me too" response?

### The Five Article Archetypes
The skill categorizes every long-form piece into one of five archetypes, each with a distinct narrative focus [khazix-writer/SKILL.md:87-99]():

| Archetype | Focus | Key Characteristic |
| :--- | :--- | :--- |
| **Investigation** | Process narrative | "I did this so you don't have to." |
| **Product Experience** | Scene demonstration | "Come play with this tool with me." |
| **Phenomenon Interpretation** | Observation to Philosophy | "Did you notice this? Here is why it matters." |
| **Tool Sharing** | Personal story + Utility | "I found something great; here is how I use it." |
| **Methodology** | Actionable advice | "I'm giving you my 'secret sauce' with humility." |

## Writing Methodology & Style

The `khazix-writer` skill utilizes a complex system of pacing, "pockets" of knowledge, and specific linguistic triggers to maintain the Khazix voice.

**Diagram: Mapping Natural Language Style to Code Constraints**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Style["Khazix Voice"]
        Pacing["Narrative Rhythm"]
        Rules["Style Taboos"]
    end

    subgraph "khazix-writer Implementation"
        SKILL_MD["SKILL.md"]
        L1_L4_Check["Self-Inspection Logic"]
        Forbidden_Terms["Forbidden Punctuation/Terms"]
    end

    Style --> SKILL_MD
    Pacing --> SKILL_MD
    Rules --> Forbidden_Terms
    Forbidden_Terms --> L1_L4_Check
```
Sources: [khazix-writer/SKILL.md:101-167]()

### Content Production Methodology
The production process involves a "Topic Intersection Model" and "Role Substitution" testing to ensure the content resonates with diverse reader personas. For a deep dive into the sourcing, pacing, and packaging frameworks, see **[khazix-writer Content Methodology](#4.1)**.

### Style Guide & Self-Inspection
The skill enforces strict rules on punctuation (e.g., no colons, no double quotes) and forbids common "AI-isms" like "In the era of rapid AI development" [khazix-writer/SKILL.md:151-167](). It uses a four-layer self-inspection system (L1-L4) to ensure the final output feels like a "living person." For details on voice patterns and the inspection checklist, see **[khazix-writer Style Guide & Self-Inspection](#4.2)**.

---
**Sources:**
* [khazix-writer/SKILL.md:1-191]()

---

