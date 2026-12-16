<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/paper-orchestra · page 1 PaperOrchestra Overview · fetched 2026-11-24 -->

# PaperOrchestra Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/overview.png](assets/overview.png)

</details>



PaperOrchestra is a multi-agent framework designed to automate the process of writing AI research papers. It transforms unstructured pre-writing materials—specifically research ideas and experimental logs—into submission-ready LaTeX manuscripts. The system orchestrates a team of specialized agents to handle complex tasks including literature synthesis, section drafting, content refinement, and automated visual generation (plots and diagrams) [README.md:6-8]().

### System Architecture

The framework operates as a sequential pipeline where each agent specializes in a specific phase of the scientific writing process. The orchestration is managed by `paper_writer.py` or `paper_writer_with_plotting.py`, which coordinate the flow of data between agents [README.md:16-19]().

#### Multi-Agent Pipeline Flow
The following diagram illustrates how the core subsystems interact, transitioning from high-level research concepts to structured code entities and LaTeX outputs.

**Pipeline Orchestration Logic**
```mermaid
graph TD
    subgraph "Input Space"
        A["idea.md"] --> P["paper_writer.py"]
        B["experimental_log.md"] --> P
    end

    subgraph "Agent Orchestra (methods/)"
        P --> OA["OutlineAgent"]
        OA --> LA["HybridLiteratureAgent"]
        LA --> SWA["SectionWritingAgent"]
        SWA --> PA["PlottingAgent"]
        PA --> CRA["ContentRefinementAgent"]
    end

    subgraph "Output Space (paper_output/)"
        CRA --> OUT["final_paper.pdf"]
        CRA --> TEX["main.tex"]
        PA --> FIG["figures/"]
    end

    P -.->|"Configures"| LB["llm_backend_utils.py"]
    LA -.->|"Queries"| SS["scholar_utils.py"]
```
Sources: [README.md:16-19](), [README.md:85-88]()

### Key Subsystems

#### 1. Planning & Literature Synthesis
The process begins with the `OutlineAgent`, which structures the manuscript based on conference-specific guidelines (e.g., CVPR or ICLR) [README.md:72-73](). This is followed by the `HybridLiteratureAgent`, which utilizes `scholar_utils.py` to perform automated searches via the Semantic Scholar API, retrieving and formatting citations into a `references.bib` file [README.md:17](), [README.md:37]().

#### 2. Drafting & Visuals
The `SectionWritingAgent` populates the LaTeX template with technical content derived from the experimental logs. If enabled via the `--use_plotting` flag, the `PlottingAgent` generates figures and conceptual diagrams using Gemini-based image models [README.md:68-75]().

#### 3. Refinement & Evaluation
The `ContentRefinementAgent` performs iterative review-and-revise loops to improve clarity and formatting. The system also includes an `autoraters/` suite to evaluate the generated paper's quality, literature coverage, and citation accuracy [README.md:85]().

### Entity Mapping: Natural Language to Code
This diagram maps conceptual stages to the specific Python classes and file structures defined in the codebase.

**Code Entity Relationship Map**
```mermaid
graph LR
    subgraph "Research Materials"
        RM["Raw Materials"] --- RM_DIR["--raw_materials_dir"]
    end

    subgraph "Logic & Agents (methods/)"
        RM_DIR --> OA["OutlineAgent"]
        OA --> HLA["HybridLiteratureAgent"]
        HLA --> SWA["SectionWritingAgent"]
        SWA --> CRA["ContentRefinementAgent"]
    end

    subgraph "Utilities (utils/)"
        HLA --- SU["scholar_utils.py"]
        SWA --- LU["llm_backend_utils.py"]
        CRA --- PU["pdf_utils.py"]
    end

    subgraph "Templates (templates/)"
        OA --- CVPR["cvpr2025/template.tex"]
        OA --- ICLR["iclr2025/template.tex"]
    end
```
Sources: [README.md:64-78](), [README.md:85-88]()

### Getting Started & Execution

To use PaperOrchestra, users must configure environment variables for LLM providers (Gemini/Vertex AI or OpenAI) and the Semantic Scholar API in a `.env` file [.gitignore:3](), [README.md:30-41]().

*   **Configuration**: Setup involves a Conda environment and installing dependencies from `requirements.txt` [README.md:23-28](). For a detailed guide, see **[Getting Started & Configuration](#1.1)**.
*   **Execution**: The pipeline is triggered via `paper_writing_cli.py` or a helper bash script `paper_writing_cli.sh` [README.md:55-60](). For CLI arguments and execution modes, see **[CLI Entrypoint & Execution](#1.2)**.

### Project Directory Structure
| Directory | Responsibility |
| :--- | :--- |
| `methods/` | Contains the implementation of specialized agents (Outline, Lit Review, etc.) [README.md:86]() |
| `utils/` | Shared logic for API calls, PDF processing, and Semantic Scholar integration [README.md:88]() |
| `templates/` | LaTeX source files for supported conferences (CVPR, ICLR) [README.md:87]() |
| `autoraters/` | Scripts for automated quality and citation evaluation [README.md:85]() |
| `frontend/` | Streamlit-based web interface for interactive paper generation [README.md:79-81]() |

Sources: [README.md:83-89]()

---

