<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/paper-orchestra · page 8 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoraters/agent_review.py](autoraters/agent_review.py)
- [autoraters/citation_f1.py](autoraters/citation_f1.py)
- [autoraters/lit_review_quality.py](autoraters/lit_review_quality.py)
- [methods/agents/content_refinement_agent.py](methods/agents/content_refinement_agent.py)
- [methods/agents/literature_review_agent.py](methods/agents/literature_review_agent.py)
- [methods/agents/outline_agent.py](methods/agents/outline_agent.py)
- [methods/agents/plotting_agent.py](methods/agents/plotting_agent.py)
- [methods/agents/section_writing_agent.py](methods/agents/section_writing_agent.py)
- [methods/paper_writer.py](methods/paper_writer.py)
- [utils/llm_backend_utils.py](utils/llm_backend_utils.py)
- [utils/paper_banana_utils.py](utils/paper_banana_utils.py)
- [utils/prompt_utils.py](utils/prompt_utils.py)
- [utils/scholar_utils.py](utils/scholar_utils.py)

</details>



This page provides definitions for codebase-specific terms, agent roles, and domain concepts used throughout the PaperOrchestra framework.

## Core System Concepts

### 1. Multi-Agent Orchestration
PaperOrchestra operates as a sequence of specialized agents that transform raw research materials into a final PDF. The orchestration logic is primarily housed in `paper_writer.py` and `paper_writer_with_plotting.py`.

*   **Raw Materials**: The input directory containing `idea.md` (methodology) and `experimental_log.md` (results). [methods/paper_writer.py:50-51]().
*   **Latex Writeup Directory**: A temporary workspace where the LaTeX template is populated and compiled. [methods/paper_writer.py:42-42]().
*   **Reflection Loop**: An iterative process where the `ContentRefinementAgent` generates a draft, receives "peer reviews" from an internal rater, and revises the LaTeX source to improve the score. [methods/agents/content_refinement_agent.py:45-50]().

### 2. Literature Synthesis
The process of discovering, retrieving, and citing external research automatically.

*   **S2 (Semantic Scholar)**: The primary data source for paper metadata, abstracts, and citation counts. [utils/scholar_utils.py:1-20]().
*   **Cutoff Date**: A configuration parameter (e.g., "2024-11") used to ensure the agents do not "leak" future knowledge by only citing papers published before this date. [methods/agents/outline_agent.py:25-25]().
*   **Citation Map**: A JSON file (`citation_map.json`) mapping unique citation keys to paper metadata (title, authors, abstract). [methods/agents/section_writing_agent.py:108-126]().

---

## Agent Definitions

| Agent Name | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Outline Agent** | `OutlineAgent` | Analyzes raw materials to create a structured `outline.json` including search queries for literature. [methods/agents/outline_agent.py:23-23]() |
| **Literature Agent** | `HybridLiteratureAgent` | Executes search tasks, fetches metadata from Semantic Scholar, and generates `references.bib`. [methods/agents/literature_review_agent.py:64-64]() |
| **Section Writing Agent**| `SectionWritingAgent` | Fills the LaTeX template using the outline, methodology, and experimental logs. [methods/agents/section_writing_agent.py:43-43]() |
| **Refinement Agent** | `ContentRefinementAgent` | Performs iterative self-correction based on simulated peer reviews and VLM formatting checks. [methods/agents/content_refinement_agent.py:35-35]() |
| **Plotting Agent** | `PlottingAgent` | Generates conceptual diagrams and data plots using the "PaperBanana" pipeline. [methods/agents/plotting_agent.py:31-31]() |

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how high-level research concepts (Natural Language Space) map to specific code implementations and data structures (Code Entity Space).

**Research Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Research Concepts)"
        A["'The Research Idea'"]
        B["'Literature Review'"]
        C["'Visual Results'"]
        D["'Final Manuscript'"]
    end

    subgraph "Code Entity Space (Implementation)"
        A -->|"Parsed by"| OA["OutlineAgent (outline_agent.py)"]
        OA -->|"Generates"| OJ["outline.json"]
        
        B -->|"Handled by"| HLA["HybridLiteratureAgent (literature_review_agent.py)"]
        HLA -->|"Calls"| S2["scholar_utils.s2_title_search"]
        
        C -->|"Planned by"| PA["PlottingAgent (plotting_agent.py)"]
        PA -->|"Uses"| PBU["paper_banana_utils.py"]
        
        D -->|"Refined by"| CRA["ContentRefinementAgent (content_refinement_agent.py)"]
        CRA -->|"Compiles via"| PU["pdf_utils.compile_latex"]
    end
```
Sources: [methods/agents/outline_agent.py:23-37](), [methods/agents/literature_review_agent.py:64-158](), [methods/agents/plotting_agent.py:31-201](), [methods/agents/content_refinement_agent.py:35-110]().

---

## Technical Terms & Abbreviations

### LLM & Backend
*   **LLM Backend**: A unified interface in `llm_backend_utils.py` that routes requests to either `gemini_utils.py` or `openai_utils.py`. [utils/llm_backend_utils.py:53-60]().
*   **VLM (Vision Language Model)**: Used specifically for "Formatting Refinement" where the agent "looks" at PDF page screenshots to find layout issues. [methods/agents/content_refinement_agent.py:111-115]().
*   **System Instruction**: The high-level persona/rule-set passed to the LLM (e.g., `lit_review_quality_system_prompt`). [autoraters/lit_review_quality.py:74-81]().

### Evaluation (Autoraters)
*   **AgentReview**: A simulated peer-review framework that assigns scores (1-10) and qualitative feedback. [autoraters/agent_review.py:23-30]().
*   **Citation F1**: A metric evaluating if the generated paper cited the "Must-Have" (P0) references versus "Good-To-Have" (P1). [autoraters/citation_f1.py:43-54]().
*   **P0 / P1 Citations**: P0 are core baselines or datasets; P1 are general background. [autoraters/citation_f1.py:45-53]().
*   **SxS (Side-by-Side)**: A head-to-head comparison rater that uses an LLM to judge which of two papers is better. [autoraters/sxs_paper_quality.py]().

**Evaluation System Architecture**
```mermaid
graph LR
    subgraph "Input Documents"
        PDF["final_paper.pdf"]
        GT["Ground Truth (Optional)"]
    end

    subgraph "Autoraters (autoraters/)"
        AR["agent_review.py"]
        LRQ["lit_review_quality.py"]
        CF1["citation_f1.py"]
    end

    subgraph "Code Implementation Details"
        PDF -->|"load_paper()"| AR
        AR -->|"Overall Score (1-10)"| CRA["ContentRefinementAgent"]
        
        PDF -->|"get_paper_references_from_pdf()"| CF1
        CF1 -->|"S2 API Call"| S2["Semantic Scholar"]
        
        PDF -->|"call_llm_with_pdf()"| LRQ
        LRQ -->|"PaperReview Pydantic Schema"| RES["Evaluation JSON"]
    end
```
Sources: [autoraters/agent_review.py:112-132](), [autoraters/citation_f1.py:74-110](), [autoraters/lit_review_quality.py:39-49](), [utils/pdf_utils.py:21-32]().

---

## File Pointers for Onboarding

*   **`methods/paper_writer.py`**: Start here to understand the execution flow. [methods/paper_writer.py:33-175]().
*   **`utils/llm_backend_utils.py`**: The entry point for all model interactions. [utils/llm_backend_utils.py:53-102]().
*   **`methods/prompts/`**: Contains the complex system prompts that define agent behavior.
*   **`templates/`**: Contains the LaTeX environments (CVPR, ICLR) that the agents must adhere to. [README.md:87-87]().

Sources: [README.md:83-89](), [methods/paper_writer.py:33-175](), [utils/llm_backend_utils.py:1-102]().