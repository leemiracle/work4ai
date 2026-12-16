<!-- source: DeepWiki mcp.deepwiki.com · repo K-Dense-AI/scientific-agent-skills · page 6 Scientific Thinking & Research Intelligence · fetched 2026-11-19 -->

# Scientific Thinking & Research Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/parallel-web/SKILL.md](skills/parallel-web/SKILL.md)
- [skills/parallel-web/references/data-enrichment.md](skills/parallel-web/references/data-enrichment.md)
- [skills/parallel-web/references/deep-research.md](skills/parallel-web/references/deep-research.md)
- [skills/parallel-web/references/findall.md](skills/parallel-web/references/findall.md)
- [skills/parallel-web/references/monitor.md](skills/parallel-web/references/monitor.md)
- [skills/parallel-web/references/web-extract.md](skills/parallel-web/references/web-extract.md)
- [skills/parallel-web/references/web-search.md](skills/parallel-web/references/web-search.md)
- [skills/scientific-brainstorming/SKILL.md](skills/scientific-brainstorming/SKILL.md)
- [skills/scientific-brainstorming/references/brainstorming_methods.md](skills/scientific-brainstorming/references/brainstorming_methods.md)
- [skills/scientific-brainstorming/references/facilitation_workflows.md](skills/scientific-brainstorming/references/facilitation_workflows.md)
- [skills/scientific-brainstorming/references/idea_evaluation.md](skills/scientific-brainstorming/references/idea_evaluation.md)
- [skills/scientific-brainstorming/references/responsible_ai.md](skills/scientific-brainstorming/references/responsible_ai.md)
- [skills/scientific-brainstorming/references/sources.md](skills/scientific-brainstorming/references/sources.md)
- [skills/scientific-brainstorming/scripts/_common.py](skills/scientific-brainstorming/scripts/_common.py)
- [skills/scientific-brainstorming/scripts/evaluate_matrix.py](skills/scientific-brainstorming/scripts/evaluate_matrix.py)
- [skills/scientific-brainstorming/scripts/session_scaffold.py](skills/scientific-brainstorming/scripts/session_scaffold.py)
- [skills/scientific-brainstorming/scripts/validate_register.py](skills/scientific-brainstorming/scripts/validate_register.py)

</details>



This section covers the core cognitive and analytical skills that transform an AI agent from a simple data processor into a sophisticated scientific collaborator. These skills enable structured hypothesis generation, rigorous critical evaluation of research, and advanced information retrieval from the global web and academic literature.

The architecture bridges the gap between raw experimental data and high-level theoretical reasoning by providing tools for multi-perspective deliberation, automated scenario analysis, and systematic evidence grading.

## Research Intelligence Architecture

The following diagram illustrates how the various intelligence skills interact to form a complete research workflow, mapping high-level cognitive tasks to specific system entities.

**Research Workflow & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Problem Formulation)"
        User_Query["User Query"]
        Research_Question["Research Question"]
        Initial_Hypothesis["Initial Hypothesis"]
        User_Query --> Research_Question
        Research_Question --> Initial_Hypothesis
    end

    subgraph "Cognitive Layer (Thinking Skills)"
        Consciousness_Council["consciousness-council"]
        What_If_Oracle["what-if-oracle"]
        Scientific_Critical_Thinking["scientific-critical-thinking"]

        Initial_Hypothesis --> Consciousness_Council
        Consciousness_Council --> What_If_Oracle
        What_If_Oracle --> Scientific_Critical_Thinking
    end

    subgraph "Code Entity Space (Execution)"
        CC_Skill["scientific-skills/consciousness-council/SKILL.md"]
        WIO_Skill["scientific-skills/what-if-oracle/SKILL.md"]
        SCT_Skill["scientific-skills/scientific-critical-thinking/SKILL.md"]
        Hypogenic_Skill["scientific-skills/hypogenic/SKILL.md"]
        Scientific_Visualization["scientific-skills/scientific-visualization/SKILL.md"]

        Consciousness_Council -.-> |"multi-perspective deliberation"| CC_Skill
        What_If_Oracle -.-> |"scenario analysis 0-IF-1"| WIO_Skill
        Scientific_Critical_Thinking -.-> |"GRADE / Cochrane ROB"| SCT_Skill
        Hypogenic_Skill -.-> |"LLM-driven testing"| Hypogenic_Skill
        Scientific_Visualization -.-> |"publication-ready figures"| Scientific_Visualization
    end

    subgraph "Data & Validation Space"
        Tabular_Data[".json / .csv Datasets"]
        Figures["PDF/PNG/TIFF"]

        Hypogenic_Skill --> |"Iterative Refinement"| Tabular_Data
        Scientific_Visualization --> |"matplotlib / seaborn"| Figures
    end

    Scientific_Critical_Thinking --> |"Validated Evidence"| Final_Report["Final Report"]
```
Sources:  
- `scientific-skills/hypogenic/SKILL.md:13-118`  
- `scientific-skills/what-if-oracle/SKILL.md:18-59`  
- `scientific-skills/scientific-visualization/SKILL.md:11-25`  

---

## 6.1 Hypothesis Generation & Research Planning

This area focuses on the ideation and planning phases of research. Tools support the structured creation, exploration, testing, and refinement of hypotheses and plans.

- **Hypogenic** provides automated LLM-powered hypothesis generation and testing on tabular datasets. It supports multiple methods including `HypoGeniC` for data-driven testing, `HypoRefine` for literature-integrated refinements, and a `Union` approach combining heuristics [scientific-skills/hypogenic/SKILL.md:13-118]().
- **What-If Oracle** employs the `0·IF·1` principle to explore the possibility space of outcomes, systematically generating scenario branches such as best case (Ω), likely case (α), and worst case (Δ) to examine scenario implications [scientific-skills/what-if-oracle/SKILL.md:18-59]().
- **Consciousness Council** orchestrates multi-perspective deliberation, enabling the agent to stress-test hypotheses and research plans by simulating diverse expert viewpoints.
- **Scientific Brainstorming** facilitates structured yet creative ideation sessions with explicit assumptions and transparent evaluation protocols to generate promising research directions while avoiding premature conclusions [scientific-skills/scientific-brainstorming/SKILL.md:11-153]().  

For technical details, see [Hypothesis Generation & Research Planning](#6.1).

---

## 6.2 Critical Thinking & Research Evaluation

This skills cluster ensures that research outputs undergo rigorous, standards-based evaluation to establish credibility and identify potential biases or limitations.

- **Scientific Critical Thinking** implements frameworks such as **GRADE** for evidence grading and the **Cochrane Risk of Bias (ROB)** tool for study quality assessment.
- **Scholar Evaluation** uses the `ScholarEval` framework to score research quality, impact, and methodological soundness.
- The **DHDNA Cognitive Profiler** analyzes cognitive depth and bias patterns in research outputs.
- Specialized tools for **Exploratory Data Analysis** handle a diverse collection of 200+ scientific file formats, helping find patterns prior to formal hypothesis testing.

These components complement hypothesis generation by providing skeptical scrutiny and structured evaluation. For implementation details, see [Critical Thinking & Research Evaluation](#6.2).

---

## 6.3 Web Search & Research Lookup

This category bridges the AI agent with real-time global and academic knowledge sources, enabling effective lookup, retrieval, and evidence gathering.

- **Perplexity Search** provides AI-enhanced real-time web search via OpenRouter to locate the latest news, datasets, and preprints.
- **Research Lookup** supports deep-dive literature synthesis across academic databases and repositories.
- **bgpt-paper-search** specializes in AI-assisted discovery and summarization of scientific papers in high-volume archives.
- **Open Notebook** offers a self-hosted environment to ingest, manage, and integrate multi-source research data and documents.
- **Parallel Web** skill is a CLI tool for exhaustive multi-source web extraction, entity discovery, and recurring monitoring with emphasis on authoritative and scientific sources [skills/parallel-web/SKILL.md:2-128]().

For practical usage and integration, see [Web Search & Research Lookup](#6.3).

---

## Bridging Natural Language to Code Entities

The following diagrams illustrate how the natural language concepts of scientific thinking map to the code entities in this repository, providing clear navigation for developers and users.

**Diagram 1: From Natural Language Research Tasks to Hypothesis Generation Code Entities**

```mermaid
flowchart TD
    NLP_Hypothesis["Natural Language Hypothesis Concept"]
    NLP_Brainstorm["Brainstorming and Idea Generation"]
    Code_ScientificBrainstorming["scientific-brainstorming/SKILL.md"]
    Code_Hypogenic["scientific-skills/hypogenic/SKILL.md"]

    NLP_Hypothesis --> NLP_Brainstorm
    NLP_Brainstorm --> Code_ScientificBrainstorming
    NLP_Hypothesis --> Code_Hypogenic
```

**Diagram 2: From Natural Language Research Tasks to Web Search and Critical Thinking Code Entities**

```mermaid
flowchart TD
    NLP_WebSearch["Natural Language Web/Research Lookup"]
    NLP_CriticalThinking["Scientific Evaluation & Critical Thinking"]
    Code_ParallelWeb["skills/parallel-web/SKILL.md"]
    Code_ScientificCritical["scientific-skills/scientific-critical-thinking/SKILL.md"]
    Code_ScholarEval["scientific-skills/scholar-evaluation/SKILL.md"]

    NLP_WebSearch --> Code_ParallelWeb
    NLP_CriticalThinking --> Code_ScientificCritical
    NLP_CriticalThinking --> Code_ScholarEval
```

---

## Technical Implementation: The Refinement Loop

A core feature in this research intelligence stack is the **Iterative Refinement Loop**. For example, the `hypogenic` skill generates hypotheses, reviews their quality, and refines them iteratively based on outcomes and evidential assessments.

| Stage | Component | Role | Code Reference |
|-------|-----------|------|----------------|
| Generation | `Nano Banana 2` | Creates initial hypothesis or schematic | [scientific-skills/clinical-reports/scripts/generate_schematic_ai.py:5-9]() |
| Review | `Gemini 3.1 Pro` | Critiques output quality | [scientific-skills/clinical-reports/scripts/generate_schematic_ai.py:60-72]() |
| Refinement | `BaseTask` | Replaces poor hypotheses via iterative renewal | [scientific-skills/hypogenic/SKILL.md:87-95]() |

**Refinement Logic Diagram**
```mermaid
flowchart LR
    Start["Start Task"] --> Gen["Generate (Nano Banana 2)"]
    Gen --> Review["Quality Review (Gemini 3.1 Pro)"]
    Review --> Score{"Score >= Threshold?"}
    Score -- "No" --> Refine["Refine / Regenerate"]
    Refine --> Gen
    Score -- "Yes" --> Finish["Final Output"]
```
Sources:  
- `scientific-skills/clinical-reports/scripts/generate_schematic_ai.py:5-72`  
- `scientific-skills/hypogenic/SKILL.md:87-95`  

---

## Usage Summary

The skills in this section are often used as the central **Controller** layer for orchestrating agent-led scientific workflows. For example, a scenario enumerated by the `what-if-oracle` may trigger downstream simulation with bioinformatics or cheminformatics packages, while `scientific-critical-thinking` validates and grades accumulated evidence before final reporting.

By integrating natural language reasoning, structured hypothesis generation, rigorous evaluation, and real-time knowledge retrieval, these skills empower AI agents to function as collaborative scientific partners.

---

Sources:
- `scientific-skills/hypogenic/SKILL.md`
- `scientific-skills/what-if-oracle/SKILL.md`
- `scientific-skills/scientific-visualization/SKILL.md`
- `scientific-skills/scientific-brainstorming/SKILL.md`
- `scientific-skills/scientific-brainstorming/scripts/*.py`
- `skills/parallel-web/SKILL.md`
- `scientific-skills/scientific-critical-thinking/SKILL.md`
- `scientific-skills/scholar-evaluation/SKILL.md`
- `scientific-skills/clinical-reports/scripts/generate_schematic_ai.py`

---

