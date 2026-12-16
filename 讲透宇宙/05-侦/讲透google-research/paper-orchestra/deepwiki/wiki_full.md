# Page: PaperOrchestra Overview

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

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides a technical guide for setting up the PaperOrchestra environment, managing dependencies, and configuring the necessary API integrations to enable the multi-agent research writing pipeline.

## Purpose and Scope

PaperOrchestra is designed as a modular, multi-agent framework that requires specific environment configurations to orchestrate its various specialized agents (Outline, Literature Review, Section Writing, Content Refinement, and Plotting). The setup process involves preparing a Python 3.11 environment, installing core dependencies for LaTeX processing and LLM interaction, and configuring a `.env` file with credentials for Gemini, Vertex AI, OpenAI, and Semantic Scholar.

## Environment Setup

The system is optimized for Python 3.11. Users are encouraged to use a dedicated virtual environment (such as Conda) to manage the specific versions of PDF and image processing libraries required for the Content Refinement and Plotting agents.

### Installation Steps

1.  **Conda Environment**: Create and activate the environment.
    ```bash
    conda create -n paper_orchestra python=3.11
    conda activate paper_orchestra
    ```
    *Sources: [README.md:23-26]()*

2.  **Dependency Installation**: Install the required packages via `pip`.
    ```bash
    pip install -r requirements.txt
    ```
    *Sources: [README.md:27-28]()*

### Dependency Overview

The `requirements.txt` file includes several critical libraries for the pipeline's operation:

| Category | Package | Purpose |
| :--- | :--- | :--- |
| **LLM Clients** | `google-genai`, `openai` | Interfaces for Gemini and GPT models. |
| **PDF Processing** | `PyMuPDF`, `pymupdf4llm`, `pypdf` | Used by `pdf_utils.py` for LaTeX compilation and evaluation. |
| **Data/Schema** | `pydantic`, `json_repair` | Validates agent outputs and repairs malformed LLM JSON. |
| **Utilities** | `python-dotenv`, `thefuzz`, `tqdm` | Environment management and fuzzy matching for literature. |
| **Frontend/UI** | `streamlit` | Powers the interactive web dashboard in `frontend/app.py`. |

*Sources: [requirements.txt:1-15]()*

## Configuration and API Keys

PaperOrchestra uses a unified backend to communicate with different LLM providers. These providers are configured through environment variables stored in a `.env` file at the project root.

### The .env File

You must create a `.env` file. The application uses `python-dotenv` to load these variables into the execution context.

```env
# --- Search & Literature ---
SEMANTIC_SCHOLAR_API_KEY=your_key  # Required for HybridLiteratureAgent

# --- OpenAI Configuration ---
OPENAI_API_KEY=your_key            # Required for GPT-4o/o1 models

# --- Google Gemini Configuration ---
# Option A: Vertex AI (Recommended for enterprise)
VERTEX_AI_PROJECT=your_project_id
VERTEX_AI_LOCATION=your_location

# Option B: Gemini API Key
GEMINI_API_KEY=your_key

# --- Notifications (Optional) ---
SMTP_EMAIL=your_email              # Used by frontend/app.py
SMTP_PASSWORD=your_password
```
*Sources: [README.md:30-46]()*

### API Key Roles in Data Flow

The following diagram illustrates how configuration variables bridge the gap between the system's "Natural Language Space" (Agent Prompts) and the "Code Entity Space" (API Clients).

**Configuration to Client Mapping**

```mermaid
graph TD
    subgraph "Environment Configuration (.env)"
        ENV_SS["SEMANTIC_SCHOLAR_API_KEY"]
        ENV_OAI["OPENAI_API_KEY"]
        ENV_GEM["GEMINI_API_KEY / VERTEX_AI_PROJECT"]
    end

    subgraph "Code Entity Space (utils/)"
        S2_UTIL["scholar_utils.py"]
        LLM_BACK["llm_backend_utils.py"]
        OAI_UTIL["openai_utils.py"]
        GEM_UTIL["gemini_utils.py"]
    end

    ENV_SS --> S2_UTIL
    ENV_OAI --> OAI_UTIL
    ENV_GEM --> GEM_UTIL
    
    OAI_UTIL --> LLM_BACK
    GEM_UTIL --> LLM_BACK

    subgraph "Natural Language Space (Agents)"
        AGENT_LIT["LiteratureReviewAgent"]
        AGENT_SEC["SectionWritingAgent"]
    end

    LLM_BACK -- "call_llm_with_text_prompt" --> AGENT_SEC
    S2_UTIL -- "s2_title_search" --> AGENT_LIT
```
*Sources: [README.md:37-41](), [utils/llm_backend_utils.py:1-20]()*

## Filesystem Conventions

### .gitignore Policy
The project enforces strict data leakage prevention through `.gitignore`. The following patterns are ignored to prevent accidental credential or dataset exposure:
*   `.env`: Local API keys and secrets.
*   `datasets/*`: Raw research datasets (distributed separately).
*   `paper_output*`: All generated LaTeX and PDF artifacts.
*   `*.zip`: Packaged submissions.

*Sources: [.gitignore:1-7]()*

### Directory Structure
The system expects a specific organization for inputs and outputs, which is handled by the `paper_writing_cli.py` entrypoint.

**Execution Data Flow**

```mermaid
graph LR
    subgraph "Input Space"
        RM["raw_materials_dir"]
        TEMP["latex_template_dir"]
    end

    subgraph "Execution Entity (paper_writing_cli.py)"
        MAIN["main()"]
        PW["PaperWriter"]
    end

    subgraph "Output Space (output_dir)"
        OUT_JSON["outline.json"]
        OUT_TEX["raw_draft_paper.tex"]
        OUT_PDF["final_paper.pdf"]
    end

    RM --> MAIN
    TEMP --> MAIN
    MAIN --> PW
    PW --> OUT_JSON
    PW --> OUT_TEX
    PW --> OUT_PDF
```
*Sources: [README.md:62-78](), [.gitignore:5-6]()*

## Verification

To verify the installation, run the CLI with the help flag to ensure all dependencies are correctly resolved:

```bash
python paper_writing_cli.py --help
```

If you intend to use the plotting capabilities, ensure that `matplotlib` and `opencv-python` are correctly installed, as these are invoked by the `PlottingAgent` to generate and refine visual content.

*Sources: [README.md:75](), [requirements.txt:3-5]()*

---

# Page: CLI Entrypoint & Execution

# CLI Entrypoint & Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paper_writing_cli.py](paper_writing_cli.py)
- [paper_writing_cli.sh](paper_writing_cli.sh)

</details>



This page provides a technical reference for the command-line interface (CLI) of PaperOrchestra. The CLI serves as the primary entrypoint for orchestrating the multi-agent pipeline to transform raw research materials into a submission-ready LaTeX manuscript.

## Overview of CLI Entrypoints

PaperOrchestra provides two primary ways to execute the pipeline:
1.  **`paper_writing_cli.py`**: The core Python script that handles argument parsing, directory setup, and selection of the orchestration engine.
2.  **`paper_writing_cli.sh`**: A convenience wrapper script designed for background execution using `conda` and `nohup`.

### Data Flow and Orchestration Selection

The CLI acts as a router. Depending on the `--use_plotting` flag, it selects between two different orchestration modules: `methods.paper_writer` or `methods.paper_writer_with_plotting`.

**Execution Logic Diagram**

```mermaid
graph TD
    subgraph "CLI_Layer [paper_writing_cli.py]"
        START["main()"] --> PARSE["argparse.ArgumentParser"]
        PARSE --> SETUP["Setup base_dir & Copy raw_materials"]
        SETUP --> CHECK_PLOT{"use_plotting?"}
    end

    subgraph "Orchestration_Layer"
        CHECK_PLOT -- "False" --> PW["methods.paper_writer:write_single_paper"]
        CHECK_PLOT -- "True" --> PWP["methods.paper_writer_with_plotting:write_single_paper"]
    end

    PW --> AGENTS_NO_PLOT["Outline -> LitReview -> SectionWriter -> Refinement"]
    PWP --> AGENTS_WITH_PLOT["Plotting -> Outline -> LitReview -> SectionWriter -> Refinement"]
```
**Sources:** `[paper_writing_cli.py:22-176]()`, `[paper_writing_cli.py:141-172]()`

---

## CLI Arguments Reference

The `paper_writing_cli.py` script uses `argparse` to manage configuration. Below is a detailed breakdown of the available parameters.

### Required Arguments
| Argument | Type | Description |
| :--- | :--- | :--- |
| `--raw_materials_dir` | `str` | Path to the directory containing `idea_sparse.md` and `experimental_log.md`. `[paper_writing_cli.py:28-31]()` |
| `--latex_template_dir` | `str` | Path to the conference template (e.g., `templates/cvpr2025`). `[paper_writing_cli.py:38-41]()` |

### Pipeline Control Arguments
| Argument | Default | Description |
| :--- | :--- | :--- |
| `--output_dir` | `None` | Output path. If `None`, a timestamped folder `paper_output_YYYYMMDD_HHMMSS` is created. `[paper_writing_cli.py:33-36]()` |
| `--use_plotting` | `False` | Boolean flag. If `True`, invokes the `PlottingAgent` to generate visuals from code. `[paper_writing_cli.py:68-72]()` |
| `--research_cutoff` | Current YYYY-MM | The date limit for the `HybridLiteratureAgent` search. `[paper_writing_cli.py:63-66]()` |
| `--idea_filename` | `idea_sparse.md` | Name of the idea file within the raw materials directory. `[paper_writing_cli.py:43-46]()` |
| `--experimental_log_filename`| `experimental_log.md`| Name of the log file within the raw materials directory. `[paper_writing_cli.py:48-51]()` |

### Model Selection Arguments
| Argument | Default | Description |
| :--- | :--- | :--- |
| `--writer_model_name` | `gemini-3.1-pro-preview` | LLM used for writing and literature synthesis. `[paper_writing_cli.py:53-56]()` |
| `--reflection_model_name` | `gemini-3.1-pro-preview` | LLM used for the `ContentRefinementAgent`. `[paper_writing_cli.py:58-61]()` |
| `--plotting_model_name` | `gemini-3.1-pro-preview` | LLM used for code generation in plotting. `[paper_writing_cli.py:74-77]()` |
| `--image_model_name` | `gemini-3-pro-image-preview` | Vision model for the plotting agent's critic loop. `[paper_writing_cli.py:79-82]()` |
| `--plotting_max_critic_rounds`| `3` | Max iterations for the plotting agent's self-correction. `[paper_writing_cli.py:84-88]()` |

**Sources:** `[paper_writing_cli.py:27-90]()`

---

## Execution Modes

### 1. Standard Mode (Without Plotting)
In this mode, the system assumes figures are already present in the `raw_materials_dir/figures` folder. If no figures are detected, the CLI prints a warning indicating that LaTeX compilation might fail if the manuscript references missing images. `[paper_writing_cli.py:115-139]()`

**Internal Flow:**
1.  Copies `raw_materials` to the `base_dir`. `[paper_writing_cli.py:109-113]()`
2.  Imports `write_single_paper` from `methods.paper_writer`. `[paper_writing_cli.py:158]()`
3.  Executes the sequential agent pipeline (Outline → Lit Review → Section Writing → Refinement). `[paper_writing_cli.py:164-172]()`

### 2. Plotting Mode (With Plotting)
This mode activates the `PlottingAgent` to generate figures dynamically based on the experimental logs.

**Internal Flow:**
1.  Imports `write_single_paper` from `methods.paper_writer_with_plotting`. `[paper_writing_cli.py:142]()`
2.  Passes additional model parameters (`plotting_model_name`, `image_model_name`) to the orchestrator. `[paper_writing_cli.py:145-156]()`

**Sources:** `[paper_writing_cli.py:141-172]()`

---

## Output Directory Structure

When the CLI runs, it creates a structured output directory (`base_dir`) to maintain isolation between runs and store intermediate agent artifacts.

```text
base_dir/ (e.g., paper_output_20250101_120000/)
├── raw_materials/            # Copy of the input research materials
│   ├── idea_sparse.md
│   ├── experimental_log.md
│   └── figures/              # Generated or provided images
├── outline.json              # Produced by OutlineAgent
├── citation_map.json         # Produced by HybridLiteratureAgent
├── references.bib            # BibTeX file generated from Semantic Scholar
├── raw_draft_paper.tex       # First draft from SectionWritingAgent
├── final_paper.tex           # Refined LaTeX from ContentRefinementAgent
└── final_paper.pdf           # Compiled PDF
```

**Sources:** `[paper_writing_cli.py:101-113]()`, `[README.md:74]()`

---

## Shell Script Execution (`paper_writing_cli.sh`)

The shell script is configured for long-running processes on servers. It utilizes `conda run` to ensure the correct environment (`paper_orchestra`) is used without manual activation. `[paper_writing_cli.sh:15-18]()`

**Implementation Details:**
- **Environment**: Sets `PYTHONUNBUFFERED=1` to ensure logs are written to the file immediately. `[paper_writing_cli.sh:18]()`
- **Backgrounding**: Uses `nohup` and `&` to allow the user to disconnect while the pipeline runs. `[paper_writing_cli.sh:18-23]()`
- **Logging**: Redirects both `stdout` and `stderr` to a log file named after the `PAPER_ID`. `[paper_writing_cli.sh:23]()`

**Example Invocation:**
```bash
./paper_writing_cli.sh
```

**Sources:** `[paper_writing_cli.sh:1-25]()`

---

## System Mapping: CLI to Core Entities

This diagram maps the CLI arguments and functions to the underlying code entities and research artifacts.

```mermaid
graph LR
    subgraph "CLI_Inputs"
        RM["--raw_materials_dir"]
        LT["--latex_template_dir"]
        UP["--use_plotting"]
    end

    subgraph "Code_Entities"
        MAIN["paper_writing_cli.py:main()"]
        WSP_STD["paper_writer.py:write_single_paper()"]
        WSP_PLOT["paper_writer_with_plotting.py:write_single_paper()"]
    end

    subgraph "Artifacts"
        IDEA["idea_sparse.md"]
        LOG["experimental_log.md"]
        OUT["outline.json"]
    end

    RM -- "provides" --> IDEA
    RM -- "provides" --> LOG
    MAIN -- "calls (UP=False)" --> WSP_STD
    MAIN -- "calls (UP=True)" --> WSP_PLOT
    WSP_STD -- "generates" --> OUT
    WSP_PLOT -- "generates" --> OUT
```

**Sources:** `[paper_writing_cli.py:22-176]()`, `[paper_writing_cli.sh:18-23]()`

---

# Page: Core Pipeline Architecture

# Core Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [methods/paper_writer.py](methods/paper_writer.py)
- [methods/paper_writer_with_plotting.py](methods/paper_writer_with_plotting.py)

</details>



The PaperOrchestra pipeline is a multi-agent orchestration system designed to transform high-level research ideas and experimental logs into fully formatted, peer-review-ready LaTeX papers. The architecture relies on a sequential (and partially parallel) execution of specialized agents, managed by two primary orchestrators: `paper_writer.py` and `paper_writer_with_plotting.py`.

### Orchestration Entrypoints

The pipeline is triggered via the `write_single_paper` function, which manages the lifecycle of a paper generation attempt, including workspace setup, agent sequencing, and error handling.

*   **Standard Orchestrator (`paper_writer.py`):** Executes the agents in a linear sequence: Outline -> Literature Review -> Section Writing -> Content Refinement [methods/paper_writer.py:33-41]().
*   **Plotting Orchestrator (`paper_writer_with_plotting.py`):** An enhanced version that runs the `HybridLiteratureAgent` and `PlottingAgent` in parallel using a `ThreadPoolExecutor` to optimize execution time [methods/paper_writer_with_plotting.py:114-158]().

### The Multi-Agent Workflow

The pipeline follows a structured flow where each agent's output serves as the foundation for the next. The system implements a retry logic (defaulting to 3 attempts) to handle potential LLM failures or LaTeX compilation errors [methods/paper_writer.py:58-62]().

#### Paper Generation Sequence

```mermaid
graph TD
    subgraph "Input Space (Code Entities)"
        A["idea.md"]
        B["experimental_log.md"]
        C["template.tex"]
    end

    subgraph "Orchestration Pipeline (paper_writer.py)"
        Step1["OutlineAgent"]
        Step2["HybridLiteratureAgent"]
        Step3["SectionWritingAgent"]
        Step4["ContentRefinementAgent"]
    end

    A & B & C --> Step1
    Step1 -- "outline.json" --> Step2
    Step2 -- "updated_template.tex & references.bib" --> Step3
    Step3 -- "raw_draft_paper.tex" --> Step4
    Step4 -- "pdflatex" --> Final["final_paper.pdf"]

    Sources["Sources: methods/paper_writer.py:92-192"]
```

### Agent Roles and Responsibilities

1.  **Outline Agent:** Consumes raw research materials to generate a structured JSON outline that adheres to conference-specific guidelines.
    *   For details, see [Outline Agent](#2.1).
2.  **Literature Review Agent:** Performs a four-phase discovery and retrieval process using the Semantic Scholar API to populate the bibliography and integrate citations into the LaTeX template.
    *   For details, see [Literature Review Agent](#2.2).
3.  **Section Writing Agent:** The "draftsman" that takes the outline, citation maps, and experimental data to write the full content of the paper sections.
    *   For details, see [Section Writing Agent](#2.3).
4.  **Content Refinement Agent:** An iterative reviewer that compiles the LaTeX, identifies formatting or logical errors, and performs up to three rounds of self-reflection and revision.
    *   For details, see [Content Refinement Agent](#2.4).
5.  **Plotting Agent (Optional):** Generates visual assets (diagrams and data plots) using Gemini image models, which are then integrated into the paper by the `SectionWritingAgent`.
    *   For details, see [Plotting Agent](#2.5).

### Output Directory Layout

The pipeline organizes its work in a structured directory tree within the provided `base_dir`. This allows for debugging specific agent outputs and maintaining a clean workspace for LaTeX compilation.

| Path | Description | Source |
| :--- | :--- | :--- |
| `raw_materials/` | Input files: `idea.md`, `experimental_log.md`, and existing figures. | [methods/paper_writer.py:50]() |
| `outline.json` | The structural backbone generated by the `OutlineAgent`. | [methods/paper_writer.py:96]() |
| `literature_agent_output/` | Intermediate artifacts: `citation_map.json`, `references.bib`, and search logs. | [methods/paper_writer.py:107]() |
| `latex_writeup/` | The active LaTeX workspace where `pdflatex` is executed. | [methods/paper_writer.py:42]() |
| `content_refinement_workdir/` | A sandbox for the `ContentRefinementAgent` to perform iterative edits. | [methods/paper_writer.py:154]() |
| `final_paper.pdf` | The final rendered output of the pipeline. | [methods/paper_writer.py:43]() |

### Data Flow and Entity Mapping

The following diagram illustrates how natural language inputs are transformed into code-managed entities across the pipeline steps.

```mermaid
graph LR
    subgraph "Natural Language Inputs"
        Idea["Research Idea (.md)"]
        ExpLog["Experimental Logs (.md)"]
    end

    subgraph "Code Entity Space (Data Objects)"
        Outline["outline.json (OutlineAgent)"]
        CitMap["citation_map.json (HybridLiteratureAgent)"]
        FigInfo["figures/info.json (PlottingAgent)"]
    end

    subgraph "LaTeX Finalization"
        RawTex["raw_draft_paper.tex"]
        RefinedTex["refined_paper.tex"]
    end

    Idea --> Outline
    ExpLog --> Outline
    Outline --> CitMap
    CitMap --> RawTex
    FigInfo --> RawTex
    RawTex --> RefinedTex

    Sources["Sources: methods/paper_writer.py:92-180, methods/paper_writer_with_plotting.py:160-174"]
```

Sources: [methods/paper_writer.py:33-192](), [methods/paper_writer_with_plotting.py:36-180]()

---

# Page: Outline Agent

# Outline Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [methods/agents/outline_agent.py](methods/agents/outline_agent.py)
- [methods/prompts/outline_agent.py](methods/prompts/outline_agent.py)

</details>



The `OutlineAgent` is the foundational planning component of the PaperOrchestra pipeline. It acts as a senior AI researcher, synthesizing raw research inputs—methodology ideas and experimental results—into a structured, venue-compliant JSON outline that governs all subsequent writing and plotting tasks.

## Purpose and Scope

The `OutlineAgent` consumes unstructured markdown files and LaTeX templates to produce `outline.json`. This JSON object serves as the "blueprint" for the entire paper, containing:
1.  **Plotting Plan**: Specifications for figures, including data sources and aspect ratios.
2.  **Literature Strategy**: Search queries and structural plans for the Introduction and Related Work sections.
3.  **Section Writing Plan**: A detailed breakdown of the Methodology, Experiments, and Conclusion, including specific mathematical grounding and mandatory citation hints.

## Technical Implementation

The agent is implemented in `methods/agents/outline_agent.py` [methods/agents/outline_agent.py:23-26](). It utilizes a high-level `run` method that orchestrates the data flow between the local filesystem and the LLM backend.

### Data Flow and Input Processing

The `run` method accepts four primary file paths as input:
*   `idea.md`: Core methodology and theoretical framework [methods/agents/outline_agent.py:32]().
*   `experimental_log.md`: Raw data, metrics, and ablation results [methods/agents/outline_agent.py:33]().
*   `latex_template_file`: The `.tex` skeleton of the target conference [methods/agents/outline_agent.py:34]().
*   `conference_guidelines_file`: Specific formatting and page limit rules [methods/agents/outline_agent.py:35]().

These files are loaded using `load_md_file` and converted into a list of `types.Part` objects for the Gemini API [methods/agents/outline_agent.py:38-50]().

### Diagram: Outline Generation Process
This diagram illustrates how natural language research artifacts are transformed into structured code entities within `outline.json`.

```mermaid
graph TD
    subgraph "Natural Language Space (Input Files)"
        A["idea.md"]
        B["experimental_log.md"]
        C["conference_guidelines.md"]
        D["template.tex (LaTeX)"]
    end

    subgraph "Code Entity Space (OutlineAgent)"
        E["OutlineAgent.run()"]
        F["outline_agent_system_prompt"]
        G["call_gemini_with_contents()"]
    end

    subgraph "Structured Output (outline.json)"
        H["plotting_plan (Array)"]
        I["intro_related_work_plan (Object)"]
        J["section_plan (Array)"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    F --> G
    E --> G
    G --> H
    G --> I
    G --> J
```
**Sources:** [methods/agents/outline_agent.py:30-60](), [methods/prompts/outline_agent.py:17-83]()

## The System Prompt Logic

The `outline_agent_system_prompt` [methods/prompts/outline_agent.py:17]() enforces three critical directives to ensure the generated outline is technically sound and venue-appropriate.

### Directive 1: Plotting & Visualization Plan
The agent must identify compelling evidence from `experimental_log.md` and `idea.md`. It generates a `plotting_plan` where each entry includes:
*   `figure_id`: A semantic identifier (e.g., `fig_ablation_study`) [methods/prompts/outline_agent.py:37]().
*   `plot_type`: Strictly "plot" or "diagram" [methods/prompts/outline_agent.py:34]().
*   `aspect_ratio`: One of 12 predefined ratios (e.g., "16:9", "4:3") [methods/prompts/outline_agent.py:36]().

### Directive 2: Research Graph Strategy
Instead of writing content, the agent generates search instructions for the `HybridLiteratureAgent`. It strictly separates:
*   **Introduction**: Macro-level context (surveys, foundational papers) [methods/prompts/outline_agent.py:47-52]().
*   **Related Work**: Micro-level technical comparisons (SOTA baselines) [methods/prompts/outline_agent.py:53-60]().

A `cutoff_date` parameter is injected into the prompt to prevent the agent from searching for papers published after the research was conducted [methods/agents/outline_agent.py:40](), [methods/prompts/outline_agent.py:57]().

### Directive 3: Section Writing & Citation Hints
The agent maps out the `section_plan` using the skeleton provided in `template.tex` [methods/prompts/outline_agent.py:24]().
*   **Citation Hints**: The agent is required to generate targeted queries for every dataset, optimizer (e.g., AdamW), and foundational architecture (e.g., Transformer) mentioned [methods/prompts/outline_agent.py:70-75]().
*   **Mathematical Rigor**: It must propose subsections for loss functions and algorithms based strictly on the provided `idea.md` [methods/prompts/outline_agent.py:79-80]().

## Output Structure

The final result is a JSON object returned by `call_gemini_with_contents` [methods/agents/outline_agent.py:51-55]().

### Diagram: Data Transformation to outline.json
This diagram shows the mapping between the `OutlineAgent` internal logic and the keys produced in the final JSON.

```mermaid
classDiagram
    class OutlineAgent {
        +model_name: str
        +cutoff_date: str
        +run(idea_file, experimental_log_file, ...)
    }
    class outline_json {
        +plotting_plan: List~FigureObj~
        +intro_related_work_plan: SearchStrategy
        +section_plan: List~SectionObj~
    }
    class FigureObj {
        +figure_id: str
        +plot_type: str
        +data_source: str
        +aspect_ratio: str
    }
    class SectionObj {
        +section_title: str
        +subsections: List
        +citation_hints: List~str~
    }

    OutlineAgent ..> outline_json : generates
    outline_json *-- FigureObj
    outline_json *-- SectionObj
```
**Sources:** [methods/agents/outline_agent.py:23-60](), [methods/prompts/outline_agent.py:85-100]()

### Key Functions
*   `run(...)`: The main entry point that aggregates files, calls the LLM, and writes `outline.json` [methods/agents/outline_agent.py:30-60]().
*   `call_gemini_with_contents(...)`: Utility from `utils.gemini_utils` that handles the structured prompt and parses the JSON response [methods/agents/outline_agent.py:51-54]().

**Sources:**
- `methods/agents/outline_agent.py`
- `methods/prompts/outline_agent.py`
- `utils/common_utils.py`
- `utils/gemini_utils.py`

---

# Page: Literature Review Agent

# Literature Review Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [methods/agents/literature_review_agent.py](methods/agents/literature_review_agent.py)
- [methods/prompts/literature_review_agent.py](methods/prompts/literature_review_agent.py)
- [utils/scholar_utils.py](utils/scholar_utils.py)

</details>



The `HybridLiteratureAgent` is a specialized component responsible for searching, retrieving, and synthesizing the "Introduction" and "Related Work" sections of the research paper. It employs a four-phase pipeline that combines Google Search for discovery, Semantic Scholar for academic enrichment, and LLM-based synthesis to generate LaTeX content and BibTeX bibliographies.

## Architecture Overview

The agent is implemented in the `HybridLiteratureAgent` class [methods/agents/literature_review_agent.py:64-74](). It manages a multi-threaded workflow to handle the high-latency operations of searching and retrieving paper metadata while ensuring citation integrity and strict adherence to a provided `cutoff_date` [methods/agents/literature_review_agent.py:102-106]().

### The Four-Phase Pipeline

The `run` method orchestrates the following stages [methods/agents/literature_review_agent.py:97-158]():

1.  **Discovery & Retrieval**: Analyzes the research outline to identify search tasks, executes Google Searches in parallel, and enriches results via Semantic Scholar.
2.  **Asset Generation**: Generates the `references.bib` file and a `citation_map.json` to link internal citation keys to paper metadata.
3.  **LaTeX Writing**: Uses the `literature_review_agent_writter_prompt` to draft the Introduction and Related Work sections within the `template.tex`.
4.  **Saving**: Persists the updated outline, BibTeX, citation map, and LaTeX code to the output directory.

### Data Flow and Code Entity Mapping

The following diagram maps the logical phases of the literature review process to the specific classes and functions in the codebase.

**Literature Review Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Idea & Log (.md)"]
        B["Outline (.json)"]
    end

    subgraph "Code Entity Space: HybridLiteratureAgent"
        C["_collect_search_tasks()"]
        D["_execute_tasks_in_parallel()"]
        E["_process_search_task_google()"]
        F["_enrich_and_register_paper()"]
        G["_synthesize_content()"]
    end

    subgraph "External Services"
        H["Google Search Tool"]
        I["Semantic Scholar API"]
    end

    A --> C
    B --> C
    C --> D
    D -- "Parallel (max_workers=10)" --> E
    E -- "google_search" --> H
    D -- "Sequential (1s delay)" --> F
    F -- "s2_title_search" --> I
    F --> G
    G -- "call_gemini_with_contents" --> J["Final LaTeX"]
```
**Sources:** [methods/agents/literature_review_agent.py:119-146](), [utils/scholar_utils.py:34-71]().

---

## Phase 1: Discovery and Parallel Execution

The agent identifies specific "focus areas" from the `outline.json` [methods/agents/literature_review_agent.py:119-122](). Each focus area is converted into a search task.

### Parallel Google Search
To maximize speed, the agent uses a `ThreadPoolExecutor` with up to 10 workers to perform Google Searches via the `google_search_tool` [methods/agents/literature_review_agent.py:178-184](). This phase identifies `CandidatePaper` objects containing titles and years [methods/agents/literature_review_agent.py:32-35]().

### Semantic Scholar Enrichment
Once candidates are found, the agent performs a sequential enrichment process. It calls `s2_title_search` in `utils/scholar_utils.py` to retrieve detailed metadata:
*   **Abstracts**: Used by the LLM to understand the paper's context [methods/agents/literature_review_agent.py:49]().
*   **Citation Counts**: Used to prioritize influential works [methods/agents/literature_review_agent.py:50]().
*   **Venue/Journal**: For BibTeX generation [methods/agents/literature_review_agent.py:47-53]().

To avoid Semantic Scholar rate limits, the agent implements a 1-second delay between queries [methods/agents/literature_review_agent.py:204-206]().

**Sources:** [methods/agents/literature_review_agent.py:160-210](), [utils/scholar_utils.py:34-100]().

---

## Phase 2: Citation Mapping and BibTeX Generation

The agent maintains a `unique_papers_registry` to ensure no duplicate papers are processed [methods/agents/literature_review_agent.py:113]().

| Code Entity | Purpose | File Reference |
| :--- | :--- | :--- |
| `PaperData` | Pydantic model storing paper metadata (authors, venue, abstract, etc.) | [methods/agents/literature_review_agent.py:43-57]() |
| `_generate_bibtex` | Converts `PaperData` list into a standard `.bib` string | [methods/agents/literature_review_agent.py:134]() |
| `_generate_citation_map` | Creates a JSON mapping citation keys to paper titles | [methods/agents/literature_review_agent.py:135]() |
| `_inject_citations_into_outline` | Updates the original outline with specific papers to cite per section | [methods/agents/literature_review_agent.py:138-140]() |

**Sources:** [methods/agents/literature_review_agent.py:32-63](), [methods/agents/literature_review_agent.py:132-141]().

---

## Phase 3: Writing and Prompt Engineering

The synthesis phase uses the `literature_review_agent_writter_prompt` to generate the LaTeX code.

### Writing Logic
The agent calls the LLM with the following context [methods/prompts/literature_review_agent.py:23-27]():
1.  **`intro_related_work_plan`**: The structure from the outline.
2.  **`project_idea` & `project_experimental_log`**: Technical details of the current work.
3.  **`citation_checklist`**: The specific keys the LLM is allowed to use.
4.  **`collected_papers`**: The metadata and abstracts for all retrieved papers.

### Prompt Constraints
The prompt enforces strict academic rigor [methods/prompts/literature_review_agent.py:29-47]():
*   **No Leakage**: Must only cite provided papers.
*   **Cutoff Date**: Papers published after the `cutoff_date` must be treated as concurrent work, not baselines [methods/prompts/literature_review_agent.py:37]().
*   **Comparison Rules**: Cannot claim to beat a paper unless it was explicitly tested in the `experimental_log.md` [methods/prompts/literature_review_agent.py:38]().

**Literature Review Synthesis Interaction**
```mermaid
sequenceDiagram
    participant H as HybridLiteratureAgent
    participant L as LLM (Gemini)
    participant P as Prompt Utils

    H->>P: Load UNIVERSAL_NO_LEAKAGE_PROMPT
    H->>L: call_gemini_with_contents(prompt + template.tex + metadata)
    Note over L: Processes abstracts & citation_checklist
    L-->>H: ```latex [Updated Content] ```
    H->>H: parse_gemini_latex_results()
```
**Sources:** [methods/prompts/literature_review_agent.py:17-47](), [utils/gemini_utils.py:28]().

---

## Key Functions and Utilities

### `s2_title_search`
Located in `utils/scholar_utils.py`, this function performs fuzzy title matching using `thefuzz.ratio` [utils/scholar_utils.py:87](). It filters results based on the `cutoff_date` to ensure the literature review does not include "future" work relative to the project's timeline [utils/scholar_utils.py:39-59]().

### `_execute_tasks_in_parallel`
This method in `HybridLiteratureAgent` manages the lifecycle of search tasks. It uses a `registry_lock` (threading.Lock) to safely update the shared `unique_papers_registry` when multiple threads return search results [methods/agents/literature_review_agent.py:89]().

**Sources:** [utils/scholar_utils.py:34-100](), [methods/agents/literature_review_agent.py:160-210]().

---

# Page: Section Writing Agent

# Section Writing Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [methods/agents/section_writing_agent.py](methods/agents/section_writing_agent.py)
- [methods/prompts/section_writing_agent.py](methods/prompts/section_writing_agent.py)

</details>



The `SectionWritingAgent` is the primary synthesis engine within the **PaperOrchestra** pipeline. Its role is to transform the structured plans, raw experimental data, and technical ideas into a cohesive, submission-ready LaTeX document. It consumes the outputs of the **Outline Agent** and **Literature Review Agent**, integrates figures from the **Plotting Agent**, and produces the `raw_draft_paper.tex` file.

## Overview and Purpose

The agent acts as a "Senior AI Researcher" tasked with completing a research paper by filling in missing sections of a LaTeX template [methods/agents/section_writing_agent.py:17-30](). It ensures that the technical methodology, experimental results, and qualitative analyses are grounded in the provided source materials while maintaining the stylistic consistency of the target conference [methods/prompts/section_writing_agent.py:17-21]().

### Key Responsibilities
*   **LaTeX Synthesis**: Merging generated content into the `template.tex` without modifying existing sections (like the Introduction or Related Work written by previous agents) [methods/prompts/section_writing_agent.py:33-37]().
*   **Data Grounding**: Extracting numerical data from `experimental_log.md` to create formal LaTeX tables using the `booktabs` package [methods/prompts/section_writing_agent.py:38-44]().
*   **Citation Integration**: Mapping `citation_candidates` from the outline to the `citation_map.json` library to ensure correct BibTeX keys and contextual descriptions [methods/prompts/section_writing_agent.py:45-49]().
*   **Multimodal Reasoning**: Describing and referencing figures accurately by analyzing the actual image files provided in the context [methods/prompts/section_writing_agent.py:57-66]().

Sources: [methods/agents/section_writing_agent.py:17-30](), [methods/prompts/section_writing_agent.py:17-80]()

---

## Data Flow and Architecture

The `SectionWritingAgent` operates by aggregating multiple context files into a comprehensive prompt for a multimodal LLM (typically `gemini-3.1-pro-preview`).

### System Context Diagram
This diagram illustrates how the `SectionWritingAgent` class interacts with various file entities to produce the draft.

```mermaid
graph TD
    subgraph "Input Space (JSON/MD/TEX)"
        A["outline.json"]
        B["citation_map.json"]
        C["idea.md"]
        D["experimental_log.md"]
        E["template.tex"]
        F["figures/info.json"]
        G["conference_guidelines.md"]
    end

    subgraph "Code Entity: SectionWritingAgent"
        H["SectionWritingAgent.run()"]
        I["_format_citation_library()"]
        J["_format_figures_context()"]
        K["call_llm_with_images()"]
    end

    subgraph "Output Space"
        L["raw_draft_paper.tex"]
    end

    A --> H
    B --> I --> H
    C --> H
    D --> H
    E --> H
    F --> J --> H
    G --> H
    
    H --> K
    K --> L
```
Sources: [methods/agents/section_writing_agent.py:43-66](), [methods/agents/section_writing_agent.py:128-163]()

---

## Implementation Details

### Input Processing
The agent utilizes helper methods to transform structured JSON data into readable context for the LLM:

1.  **Citation Library Formatting**: The `_format_citation_library` method [methods/agents/section_writing_agent.py:108-126]() iterates through the `citation_map.json`, providing the LLM with keys, titles, authors, and abstracts. This allows the LLM to write informed sentences about cited works rather than just inserting keys.
2.  **Figure Context Construction**: The `_format_figures_context` method [methods/agents/section_writing_agent.py:81-106]() parses `figures/info.json` to extract filenames and captions, ensuring the agent knows which files to include via `\includegraphics`.
3.  **Image Loading**: In the `run()` method, the agent identifies image paths (PNG/JPG) from the figures directory to pass them as visual context to the LLM via `call_llm_with_images` [methods/agents/section_writing_agent.py:146-162]().

### Logic Flow in `run()`
The `run(output_path)` method executes the following sequence:
1.  **Read Files**: Loads all text and JSON inputs [methods/agents/section_writing_agent.py:132-142]().
2.  **Image Path Resolution**: Scans the figures directory for raster images to provide visual grounding [methods/agents/section_writing_agent.py:147-162]().
3.  **LLM Invocation**: Calls `call_llm_with_images` using the `section_writing_agent_prompt` and the assembled user prompt [methods/agents/section_writing_agent.py:167-190]().
4.  **Result Parsing**: Uses `parse_gemini_latex_results` to extract the LaTeX code from the LLM response [methods/agents/section_writing_agent.py:192]().
5.  **Persistence**: Writes the final content to the specified `output_path` [methods/agents/section_writing_agent.py:194-196]().

### Code-to-Entity Mapping
The following diagram maps the logical operations within the `SectionWritingAgent` to the specific code functions responsible for them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Task1["'Write methodology based on idea.md'"]
        Task2["'Create tables from experimental_log.md'"]
        Task3["'Cite papers from citation_map.json'"]
    end

    subgraph "Code Entity Space"
        Method1["SectionWritingAgent._read_file()"]
        Method2["SectionWritingAgent._format_citation_library()"]
        Method3["SectionWritingAgent.run()"]
        Prompt["section_writing_agent_prompt"]
        Parser["parse_gemini_latex_results()"]
    end

    Task1 -.-> Method1
    Task2 -.-> Prompt
    Task3 -.-> Method2
    Method1 --> Method3
    Method2 --> Method3
    Method3 --> Parser
```
Sources: [methods/agents/section_writing_agent.py:67-126](), [methods/prompts/section_writing_agent.py:17-80](), [utils/gemini_utils.py:36]()

---

## Prompting Strategy

The `section_writing_agent_prompt` [methods/prompts/section_writing_agent.py:17-80]() contains strict constraints to ensure the generated LaTeX is high-quality and compilable:

| Constraint Category | Instruction Detail |
| :--- | :--- |
| **Existing Content** | DO NOT modify text/style of sections already filled in `template.tex`. |
| **Data Tables** | Use `booktabs` (`\toprule`, `\midrule`). Use exact values from `experimental_log.md`. |
| **Visuals** | Describe figures faithfully based on provided images. Use exact filenames. |
| **Math** | Use formal notations grounded in `idea.md`. Avoid hallucinated complexity. |
| **Structure** | Place tables/figures before the Conclusion. Appendix must follow References. |
| **Anonymity** | Enforces `UNIVERSAL_NO_LEAKAGE_PROMPT` to prevent identity leaks. |

Sources: [methods/prompts/section_writing_agent.py:31-80]()

---

# Page: Content Refinement Agent

# Content Refinement Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoraters/agent_review.py](autoraters/agent_review.py)
- [methods/agents/content_refinement_agent.py](methods/agents/content_refinement_agent.py)
- [methods/prompts/content_refinement_agent.py](methods/prompts/content_refinement_agent.py)
- [methods/prompts/format_agent.py](methods/prompts/format_agent.py)

</details>



The `ContentRefinementAgent` is the final stage of the PaperOrchestra pipeline, acting as a "Senior AI Researcher" responsible for the **Rebuttal via Revision** phase. It iteratively improves the manuscript by simulating a peer-review loop, addressing technical feedback, and performing visual layout polishing using Multimodal Large Language Models (MLLMs).

## Purpose and Scope

The agent takes a raw LaTeX draft and performs two distinct types of refinement:
1.  **Content Refinement**: Addressing semantic weaknesses, answering reviewer questions, and strengthening arguments based on simulated peer reviews.
2.  **Format Refinement**: Fixing visual defects such as figure overflows, margin violations, and page limit issues using visual feedback from PDF screenshots.

Sources: [methods/agents/content_refinement_agent.py:35-52](), [methods/prompts/content_refinement_agent.py:17-33]()

---

## Core Architecture and Data Flow

The agent operates in a loop controlled by `max_reflections` (default: 3). Each iteration involves compiling the LaTeX source, generating a review, and revising the code.

### The Refinement Loop
The primary entry point is `run()`, which orchestrates the following sequence:
1.  **Initial Compilation**: Compiles the `raw_draft_paper.tex` into a PDF using `compile_latex`.
2.  **Peer Review**: Calls `AgentReview` to get a structured critique and an "Overall" score (1-10).
3.  **Iterative Revision**: For each reflection step, the agent:
    *   Submits the current `.tex`, the PDF context, and the `reviewer_feedback` to the LLM.
    *   Parses a `worklog.json` and the full updated LaTeX source.
    *   Re-compiles and re-evaluates the score.
4.  **Format Polishing**: After content refinement, it performs a final pass focused on visual layout using PDF screenshots.

### Data Flow Diagram
The following diagram illustrates how the `ContentRefinementAgent` bridges the gap between raw LaTeX code and a polished, peer-reviewed PDF.

**Content Refinement Iteration Flow**
```mermaid
graph TD
    subgraph "Natural Language & Visual Space"
        Review["AgentReview Feedback (JSON)"]
        VLM_Feedback["Formatting Issues (JSON)"]
        Guidelines["guidelines.md"]
        ExpLog["experimental_log.md"]
        Screenshots["PDF Screenshots (Grid)"]
    end

    subgraph "Code Entity Space"
        CRA["ContentRefinementAgent"]
        TEX["paper.tex"]
        PDF["paper.pdf"]
        Compile["utils.pdf_utils.compile_latex"]
        ReviewFunc["autoraters.agent_review.perform_review_agentreview"]
        VLM_Func["utils.gemini_utils.call_gemini_with_images"]
    end

    TEX --> Compile
    Compile --> PDF
    PDF --> ReviewFunc
    ReviewFunc --> Review
    Review --> CRA
    ExpLog --> CRA
    Guidelines --> CRA
    CRA -- "Revises" --> TEX
    
    PDF --> Screenshots
    Screenshots --> VLM_Func
    VLM_Func --> VLM_Feedback
    VLM_Feedback --> CRA
```
Sources: [methods/agents/content_refinement_agent.py:214-300](), [methods/agents/content_refinement_agent.py:84-110]()

---

## Content Refinement (Peer-Review Loop)

The agent uses `perform_review_agentreview` to simulate an ensemble of reviewers.

### Integration with AgentReview
The agent generates a "Best Case" reviewer persona (Knowledgeable, Responsible, Benign) to provide constructive yet critical feedback. The review includes:
*   **Strengths & Weaknesses**: Used to guide rewriting logic.
*   **Questions**: The agent is instructed to integrate answers to these questions directly into the text (e.g., adding implementation details).
*   **Overall Score**: Used to track improvement across iterations.

### Data Integrity Constraints
To prevent hallucinations, the `content_refinement_agent_system_prompt` enforces strict rules:
*   **Ground Truth**: All numerical claims must be verified against `experimental_log.md`.
*   **No New Experiments**: If a reviewer asks for data not present in the `experimental_log.md`, the agent is instructed to ignore the request rather than hallucinate results.

Sources: [autoraters/agent_review.py:44-70](), [methods/prompts/content_refinement_agent.py:35-54](), [methods/agents/content_refinement_agent.py:179-212]()

---

## Format Refinement (Visual Feedback)

Once the content is finalized, the agent performs a format refinement pass. This uses a Vision-Language Model (VLM) to "see" the rendered paper.

### Visual Analysis Process
1.  **Screenshot Generation**: `pdf_to_grid_images` converts PDF pages into images.
2.  **Issue Detection**: The VLM analyzes these images against `guidelines.md` to identify:
    *   **Figure/Table Overflows**: Spilling into margins or gutters.
    *   **Page Limits**: If the paper exceeds the allowed length, the agent applies condensation strategies (e.g., removing flowery adjectives, tightening `\vspace`).
    *   **Placement**: Ensuring figures appear near their first reference.

### Formatting Logic Diagram
```mermaid
graph LR
    subgraph "Visual Input"
        IMG["PDF Page Grid Images"]
    end

    subgraph "Refinement Logic (methods/agents/content_refinement_agent.py)"
        VLM_Review["_get_formatting_review()"]
        Format_Prompt["format_agent_system_prompt"]
        Apply_Fix["_refine_format_iteration()"]
    end

    subgraph "LaTeX Entities"
        TabularX["tabularx / small"]
        FigWidth["width=1.0\\linewidth"]
        VSpace["\\vspace{-5pt}"]
    end

    IMG --> VLM_Review
    Format_Prompt --> VLM_Review
    VLM_Review --> Apply_Fix
    Apply_Fix -- "Fix Overflows" --> TabularX
    Apply_Fix -- "Scale Figures" --> FigWidth
    Apply_Fix -- "Condense Text" --> VSpace
```
Sources: [methods/agents/content_refinement_agent.py:111-178](), [methods/prompts/format_agent.py:17-62]()

---

## Key Functions and Classes

### `ContentRefinementAgent` Class
Defined in `methods/agents/content_refinement_agent.py`.

| Function | Role |
| :--- | :--- |
| `_get_peer_review` | Loads PDF text and calls `perform_review_agentreview` to get scores and feedback. |
| `_get_formatting_review` | Converts PDF to images and calls `call_gemini_with_images` for layout critique. |
| `_refine_content_iteration` | Sends current TeX + Review to LLM to produce the revised TeX source. |
| `_refine_format_iteration` | Sends current TeX + VLM Layout Review to LLM to fix visual issues. |
| `run` | The main execution loop orchestrating content and format passes. |

### Prompt Entities
*   **`content_refinement_agent_system_prompt`**: Instructs the agent on how to handle "Rebuttal via Revision," emphasizing academic tone and data integrity. [methods/prompts/content_refinement_agent.py:17-85]()
*   **`format_agent_system_prompt`**: Focuses on the "Gatekeeper" role, providing strategies for table readability and page limit enforcement. [methods/prompts/format_agent.py:17-90]()

Sources: [methods/agents/content_refinement_agent.py:35-75](), [methods/agents/content_refinement_agent.py:214-300]()

---

# Page: Plotting Agent

# Plotting Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [methods/agents/plotting_agent.py](methods/agents/plotting_agent.py)
- [methods/paper_writer_with_plotting.py](methods/paper_writer_with_plotting.py)
- [utils/paper_banana_utils.py](utils/paper_banana_utils.py)

</details>



The `PlottingAgent` is a specialized subsystem within the PaperOrchestra pipeline designed to generate high-quality, publication-ready figures and diagrams for academic papers [methods/agents/plotting_agent.py:1-201](). It leverages a multi-stage pipeline—internally referred to as `paper_banana_utils`—that combines few-shot retrieval, visual planning, stylistic refinement, and a critic-revise loop using Gemini multimodal models [utils/paper_banana_utils.py:1-30]().

## Overview and Integration

The `PlottingAgent` is integrated into the main pipeline via `paper_writer_with_plotting.py` [methods/paper_writer_with_plotting.py:29-29](). It runs in parallel with the `HybridLiteratureAgent` to optimize execution time [methods/paper_writer_with_plotting.py:114-158]().

### Data Flow Integration
The following diagram illustrates how the `PlottingAgent` fits into the broader `write_single_paper` workflow.

**System Orchestration: Plotting Integration**
```mermaid
graph TD
    subgraph "paper_writer_with_plotting.py"
        A["OutlineAgent.run()"] --> B["outline.json"]
        B --> C["Parallel Execution"]
        
        subgraph "Parallel Execution"
            D["HybridLiteratureAgent.run()"]
            E["PlottingAgent.run()"]
        end
        
        E --> F["plotting_results.json"]
        F --> G["SectionWritingAgent"]
    end

    subgraph "PlottingAgent Code Entities"
        E -- "calls" --> H["process_single_figure()"]
        H -- "uses" --> I["paper_banana_utils.py"]
    end
```
Sources: [methods/paper_writer_with_plotting.py:98-158](), [methods/agents/plotting_agent.py:31-201]()

## The Figure Generation Pipeline

The `PlottingAgent` processes each figure planned in the `outline.json` through a sequential pipeline. It distinguishes between two primary `task_name` types: `plot` (for statistical charts) and `diagram` (for methodology illustrations) [methods/agents/plotting_agent.py:45-48]().

### Pipeline Stages

| Stage | Function | Description |
| :--- | :--- | :--- |
| **Few-shot Retrieval** | `retrieve_few_shot_examples` | Selects 10 relevant examples from a candidate pool based on domain and visual intent [utils/paper_banana_utils.py:47-53](). |
| **Content Prediction** | `predict_figure_content` | Generates a detailed semantic description of the figure elements based on raw materials [methods/agents/plotting_agent.py:87-93](). |
| **Stylist Refinement** | `style_figure_content` | Enhances the description with specific visual instructions (colors, line thickness, background) [methods/agents/plotting_agent.py:97-103](). |
| **Initial Generation** | `generate_figure_visuals` | Calls the Gemini image model to generate the base64 image string [methods/agents/plotting_agent.py:109-115](). |
| **Critic-Revise Loop** | `critique_and_revise_figure` | Iteratively reviews the generated image against the description for up to `max_critic_rounds` [methods/agents/plotting_agent.py:122-169](). |
| **Caption Generation** | `generate_figure_caption` | Produces a LaTeX-ready caption that accurately describes the final visual [methods/agents/plotting_agent.py:172-179](). |

Sources: [methods/agents/plotting_agent.py:75-180](), [utils/paper_banana_utils.py:40-135]()

## Technical Implementation Details

### Few-Shot Retrieval Logic
The system uses specialized system prompts to act as a "Retrieval Agent." For diagrams, it matches by **Research Topic** and **Visual Intent** (e.g., "Framework" vs "Pipeline") [utils/paper_banana_utils.py:55-73](). For plots, it matches by **Data Characteristics** (e.g., categorical vs numerical) and **Plot Type** [utils/paper_banana_utils.py:98-116]().

### The Critic-Revise Loop
The loop is governed by `max_critic_rounds` (defaulting to 3). In each round:
1. The `critique_and_revise_figure` function evaluates the `base64_image` against the `visual_intent` [methods/agents/plotting_agent.py:127-135]().
2. If the critic returns "No changes needed.", the loop terminates early [methods/agents/plotting_agent.py:145-149]().
3. Otherwise, a `revised_desc` is generated, and `generate_figure_visuals` is called again to produce a new image [methods/agents/plotting_agent.py:154-164]().

**Natural Language to Code Entity Space: Plotting Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Intent["Visual Intent & Objective"]
        Feedback["Critic Suggestions"]
        Style["Visual Style (Pastels, Line Thickness)"]
    end

    subgraph "Code Entities (paper_banana_utils.py)"
        Intent -- "input to" --> P["DIAGRAM_PLANNER_AGENT_SYSTEM_PROMPT"]
        Style -- "managed by" --> S["style_figure_content()"]
        Feedback -- "produced by" --> C["critique_and_revise_figure()"]
    end

    subgraph "Generation Backend"
        P --> Gen["generate_figure_visuals()"]
        Gen -- "calls" --> Gemini["generate_image_with_gemini()"]
    end
```
Sources: [utils/paper_banana_utils.py:128-135](), [utils/paper_banana_utils.py:532-550](), [methods/agents/plotting_agent.py:97-135]()

### Data Handling and Output
The agent gathers raw content by scanning the `raw_materials_dir` for files like `idea.md` and `experimental_log.md` [methods/agents/plotting_agent.py:52-74](). 

The final output is a dictionary containing:
* `figure_id`: Unique identifier from the outline.
* `base64_img`: The final generated image data.
* `caption`: The generated text caption.
* `critic_history`: A log of all suggestions and revisions made during the process [methods/agents/plotting_agent.py:192-201]().

In the main pipeline, these results are saved to `plotting_results.json`, and images are written to the `latex_writeup/figures/` directory for inclusion in the final LaTeX compilation [methods/paper_writer_with_plotting.py:160-175]().

Sources: [methods/agents/plotting_agent.py:192-201](), [methods/paper_writer_with_plotting.py:160-175]()

---

# Page: Shared Utilities

# Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/common_utils.py](utils/common_utils.py)
- [utils/llm_backend_utils.py](utils/llm_backend_utils.py)

</details>



The `utils/` package serves as the foundational layer of PaperOrchestra, providing a unified interface for LLM interactions, specialized PDF processing, and external API integrations like Semantic Scholar. By abstracting these complexities, the package allows agents to focus on high-level paper generation tasks while maintaining consistency across different model providers and data formats.

### System Architecture Overview

The following diagram illustrates how the `utils/` package bridges the gap between high-level agent logic (Natural Language Space) and concrete API implementations and file system operations (Code Entity Space).

**Utility Layer Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (Agents)"
        A["OutlineAgent"]
        B["HybridLiteratureAgent"]
        C["SectionWritingAgent"]
    end

    subgraph "Code Entity Space (utils/)"
        direction TB
        LLM["llm_backend_utils.py"]
        PDF["pdf_utils.py"]
        SCH["scholar_utils.py"]
        PRM["prompt_utils.py"]
        COM["common_utils.py"]
    end

    subgraph "External Providers"
        VAI["Vertex AI / Gemini"]
        OAI["OpenAI API"]
        S2["Semantic Scholar API"]
    end

    A & B & C --> LLM
    B --> SCH
    C --> PDF
    LLM --> VAI
    LLM --> OAI
    SCH --> S2
    LLM -.-> PRM
```
Sources: [utils/llm_backend_utils.py:15-32](), [utils/scholar_utils.py:1-20](), [utils/pdf_utils.py:1-15]()

---

### LLM Backend (Gemini & OpenAI)
The `llm_backend_utils.py` module provides a unified entry point for all LLM calls within the system. It abstracts the differences between Google Gemini and OpenAI models, handling specific formatting requirements for text, images, and PDF inputs.

*   **Unified Interface**: Functions like `call_llm_with_text_prompt` [utils/llm_backend_utils.py:53-60]() and `call_llm_with_images` [utils/llm_backend_utils.py:105-113]() route requests based on the `model_name` string.
*   **Response Parsing**: The backend automatically selects the appropriate parser (e.g., `parse_gemini_json_results` or `parse_openai_json_results`) to ensure structured data is returned to the agents [utils/llm_backend_utils.py:39-51]().
*   **Multimodal Handling**: For PDF inputs, the backend either sends raw bytes to Gemini or extracts text for OpenAI models via `load_paper` [utils/llm_backend_utils.py:164-183]().

For details, see [LLM Backend (Gemini & OpenAI)](#3.1).

---

### PDF & Content Utilities
This suite of utilities manages the lifecycle of LaTeX documents and PDF extraction. It is primarily used by the `SectionWritingAgent` and the `PlottingAgent`.

*   **Document Processing**: `pdf_utils.py` handles complex tasks such as compiling LaTeX source code and converting PDF pages into grid images for visual evaluation [utils/pdf_utils.py:1-32]().
*   **Citation Parsing**: `content_parsing_utils.py` uses LLMs to extract clean citation titles from raw text, facilitating better matching with academic databases.
*   **Anonymity Enforcement**: `prompt_utils.py` contains standardized prompts like `UNIVERSAL_NO_LEAKAGE_PROMPT` to ensure generated content adheres to double-blind review requirements.

For details, see [PDF & Content Utilities](#3.2).

---

### Semantic Scholar Integration
The `scholar_utils.py` module wraps the Semantic Scholar Graph API, providing the `HybridLiteratureAgent` with the ability to perform high-fidelity academic searches.

*   **Search & Retrieval**: Supports `s2_title_search` and fuzzy matching to resolve citations to unique Semantic Scholar IDs [utils/scholar_utils.py:1-20]().
*   **Metadata Filtering**: Includes logic for cutoff-date filtering to ensure the agent does not "leak" papers published after a specific date.
*   **Robustness**: Implements rate-limit handling and API key configuration to manage high-volume requests during the literature discovery phase.

For details, see [Semantic Scholar Integration](#3.3).

---

### Common Helpers
The `common_utils.py` file contains boilerplate logic used across the entire repository to maintain file system organization and consistent I/O.

*   **Logging**: `create_log_folder` generates timestamped directories (e.g., `log_2024_01_01_12_00_00`) to store the intermediate outputs of each agent run [utils/common_utils.py:20-41]().
*   **File Loading**: `load_md_file` provides a safe wrapper for reading markdown files, returning `None` with an error message if the file is missing [utils/common_utils.py:44-54]().

**I/O Flow Diagram**
```mermaid
graph LR
    subgraph "File System"
        LOGS["/logs/paper_writing/"]
        MD["*.md Files"]
    end

    subgraph "common_utils.py"
        CLF["create_log_folder()"]
        LMF["load_md_file()"]
    end

    subgraph "Agents"
        OA["OutlineAgent"]
        SA["SectionWritingAgent"]
    end

    OA & SA --> CLF
    OA & SA --> LMF
    CLF --> LOGS
    MD --> LMF
```
Sources: [utils/common_utils.py:20-54]()

| Utility Area | Key File | Primary Function |
| :--- | :--- | :--- |
| **LLM Backend** | `llm_backend_utils.py` | Routing and parsing for Gemini/OpenAI models. |
| **PDF Tools** | `pdf_utils.py` | LaTeX compilation and PDF-to-image conversion. |
| **Academic API** | `scholar_utils.py` | Semantic Scholar search and ID resolution. |
| **Prompts** | `prompt_utils.py` | System-wide prompt templates and leakage prevention. |
| **Filesystem** | `common_utils.py` | Logging directory creation and file loading. |

Sources: [utils/llm_backend_utils.py:1-32](), [utils/common_utils.py:1-54](), [utils/pdf_utils.py:1-32](), [utils/scholar_utils.py:1-20]()

---

# Page: LLM Backend (Gemini & OpenAI)

# LLM Backend (Gemini & OpenAI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/gemini_utils.py](utils/gemini_utils.py)
- [utils/llm_backend_utils.py](utils/llm_backend_utils.py)
- [utils/openai_utils.py](utils/openai_utils.py)

</details>



The `utils/` package provides a robust, unified interface for interacting with Large Language Models (LLMs) from different providers. The primary entry point, `llm_backend_utils.py`, abstracts the complexities of provider-specific SDKs, authentication methods, and content formatting, allowing the rest of the PaperOrchestra pipeline to remain model-agnostic.

## Unified LLM Interface

The `llm_backend_utils.py` module serves as a dispatch layer. It identifies the target provider based on the `model_name` string and routes requests to either Gemini (via `gemini_utils.py`) or OpenAI (via `openai_utils.py`) `[utils/llm_backend_utils.py:53-102]()`.

### Key Unified Functions

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `call_llm_with_text_prompt` | Standard text-in, text/JSON-out interface. | Routes to `call_gemini_with_text_prompt` or `call_openai_models_with_text_prompt` `[utils/llm_backend_utils.py:53-60]()`. |
| `call_llm_with_images` | Multimodal interface for image analysis. | Converts image paths to base64 for OpenAI or `types.Part` for Gemini `[utils/llm_backend_utils.py:105-161]()`. |
| `call_llm_with_pdf` | PDF analysis interface. | Passes raw bytes to Gemini (native PDF support) or extracts text via `load_paper` for OpenAI `[utils/llm_backend_utils.py:164-214]()`. |
| `get_llm_parser` | Selects the appropriate regex-based JSON parser. | Returns `parse_openai_json_results` or `parse_gemini_json_results` `[utils/llm_backend_utils.py:39-50]()`. |

### Implementation Diagram: Unified Dispatch

This diagram illustrates how `llm_backend_utils.py` bridges high-level agent requests to specific backend implementations.

```mermaid
graph TD
    subgraph "Natural Language Space (Agents)"
        A["OutlineAgent / SectionWritingAgent"] -- "prompt + model_name" --> B["call_llm_with_text_prompt"]
        C["PlottingAgent / SxS Evaluator"] -- "images + prompt" --> D["call_llm_with_images"]
    end

    subgraph "Code Entity Space (llm_backend_utils.py)"
        B --> E{"Model Router"}
        D --> E
        E -- "gpt-*, o1-*, o3-*" --> F["openai_utils.py"]
        E -- "gemini-*" --> G["gemini_utils.py"]
    end

    subgraph "Backend Implementations"
        F --> H["call_openai_models_with_content"]
        G --> I["call_gemini_with_contents"]
    end
```
**Sources:** `[utils/llm_backend_utils.py:53-161]()`, `[utils/gemini_utils.py:206-224]()`, `[utils/openai_utils.py:158-177]()`.

---

## Gemini Backend (`gemini_utils.py`)

The Gemini backend supports two authentication modes: **Vertex AI** (Google Cloud) and **Gemini API** (AI Studio).

### Authentication Logic
The module initializes a `genai.Client` by checking environment variables in the following order:
1.  **Vertex AI**: If `VERTEX_AI_PROJECT` and `VERTEX_AI_LOCATION` are set `[utils/gemini_utils.py:35-41]()`.
2.  **Gemini API**: If `GEMINI_API_KEY` is set `[utils/gemini_utils.py:42-44]()`.

### Parsing and Content Handling
Gemini results are often wrapped in Markdown code blocks. The backend provides specialized parsers:
*   `parse_gemini_json_results`: Uses regex `r"```json(.*?)```"` and falls back to searching for braces `{}` if blocks are missing. It includes a "cleaning" pass to handle common LLM syntax errors like trailing commas or unescaped control characters `[utils/gemini_utils.py:51-94]()`.
*   `parse_gemini_latex_results`: Specifically extracts content from ````latex ... ```` blocks `[utils/gemini_utils.py:97-103]()`.
*   `call_gemini_with_contents`: The core execution function implementing exponential backoff retry logic `[utils/gemini_utils.py:138-203]()`.

**Sources:** `[utils/gemini_utils.py:31-48]()`, `[utils/gemini_utils.py:51-94]()`, `[utils/gemini_utils.py:154-201]()`.

---

## OpenAI Backend (`openai_utils.py`)

The OpenAI backend manages communication with GPT-4o and the reasoning models (o1, o3).

### Reasoning Model Routing
OpenAI's reasoning models (`o1`, `o3`) require different message roles than standard models. `call_openai_models_with_content` dynamically switches the system role to `"developer"` for these models `[utils/openai_utils.py:113-115]()`.

### Unified Content Formatting
The module provides `get_openai_image_part_from_path` to transform local file paths into the base64-encoded JSON structure required by the OpenAI Chat Completions API `[utils/openai_utils.py:180-192]()`.

### Data Flow: Multimodal Request

This diagram shows the transformation of data from a file path to an API-ready payload.

```mermaid
graph LR
    subgraph "File System"
        IMG["/path/to/figure.png"]
    end

    subgraph "openai_utils.py"
        GP["get_openai_image_part_from_path"]
        ENC["base64.b64encode"]
    end

    subgraph "OpenAI API Payload"
        PL["{'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,...'}}"]
    end

    IMG --> GP
    GP --> ENC
    ENC --> PL
```
**Sources:** `[utils/openai_utils.py:180-192]()`, `[utils/openai_utils.py:97-155]()`.

---

## Robustness Features

### Retry Logic and Backoff
Both `call_gemini_with_contents` and `call_openai_models_with_content` implement a retry loop (default `max_retries=5`) with exponential backoff `[utils/gemini_utils.py:197-200]()`, `[utils/openai_utils.py:146-149]()`. 

Specific errors trigger an immediate halt rather than a retry:
*   **Gemini**: Token limit exhaustion (400 Bad Request) `[utils/gemini_utils.py:184-191]()`.
*   **OpenAI**: General exceptions are caught, but the loop terminates after `max_retries` `[utils/openai_utils.py:137-144]()`.

### JSON Cleaning
Because LLMs occasionally produce invalid JSON (e.g., control characters or incorrect escaping), both `parse_gemini_json_results` and `parse_openai_json_results` attempt a "clean" pass using `re.sub` to remove non-printable characters and fix trailing commas before giving up `[utils/gemini_utils.py:68-78]()`, `[utils/openai_utils.py:54-64]()`.

**Sources:** `[utils/gemini_utils.py:138-203]()`, `[utils/openai_utils.py:97-155]()`, `[utils/gemini_utils.py:51-94]()`.

---

# Page: PDF & Content Utilities

# PDF & Content Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/common_utils.py](utils/common_utils.py)
- [utils/content_parsing_utils.py](utils/content_parsing_utils.py)
- [utils/pdf_utils.py](utils/pdf_utils.py)
- [utils/prompt_utils.py](utils/prompt_utils.py)

</details>



This section covers the core utility modules responsible for handling PDF processing, LaTeX compilation, citation parsing, and prompt-level anonymity enforcement. These utilities provide the foundation for agents to interact with academic documents and maintain the integrity of the double-blind writing process.

## PDF Processing & LaTeX Compilation

The `pdf_utils.py` module provides functions for converting between PDF, text, and image formats, as well as managing the LaTeX build lifecycle.

### Core PDF Functions
*   **`load_paper`**: Attempts to extract text from a PDF using `pymupdf` [utils/pdf_utils.py:31-33](). If extraction fails or the text is too short, it falls back to `pypdf` [utils/pdf_utils.py:41-43]().
*   **`get_paper_references_from_pdf`**: Orchestrates the extraction of a bibliography from a PDF [utils/pdf_utils.py:147-149](). It uses `load_paper` to get raw text and then calls an LLM via `extract_reference_from_pdf_text` to isolate and clean the reference section [utils/pdf_utils.py:151-154]().
*   **`pdf_to_grid_images`**: Converts PDF pages into a single grid image [utils/pdf_utils.py:236](). It uses `pymupdf` to render pages [utils/pdf_utils.py:255]() and `cv2` to concatenate them into a grid layout (e.g., 2x4) for multimodal LLM processing [utils/pdf_utils.py:277-293]().

### LaTeX Compilation Lifecycle
The `compile_latex` function manages the multi-pass compilation required for LaTeX documents (PDFLaTeX -> BibTeX -> PDFLaTeX x2) [utils/pdf_utils.py:180-185]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Environment Isolation** | Clears `TEXINPUTS` and other TeX variables from `os.environ` to prevent local environment leakage [utils/pdf_utils.py:176-178](). |
| **Execution** | Uses `subprocess.run` with a specific `cwd` and `timeout` [utils/pdf_utils.py:192-199](). |
| **Error Handling** | Captures `stdout` and `stderr` into `execution_logs` for debugging agent failures [utils/pdf_utils.py:201-210](). |
| **Artifact Management** | Automatically moves the resulting PDF to a target destination [utils/pdf_utils.py:216-218](). |

**Sources:** [utils/pdf_utils.py:31-52](), [utils/pdf_utils.py:147-166](), [utils/pdf_utils.py:169-222](), [utils/pdf_utils.py:236-293]()

## Content Parsing & Citation Extraction

The `content_parsing_utils.py` module handles the transformation of "messy" text (often resulting from PDF extraction) into structured bibliographic data.

### Citation Title Extraction
The function `extract_paper_title_from_citation` uses the `gemini-3-flash-preview` model to isolate research titles from raw citation strings [utils/content_parsing_utils.py:36-40](). It utilizes a specific prompt template, `extract_title_prompt_template`, which enforces rules for:
1.  **Hyphen Handling**: Removing hyphens caused by line breaks while preserving them in compound words (e.g., "Text-to-Image") [utils/content_parsing_utils.py:21-23]().
2.  **Word Splitting**: Fixing merged words like "Imagesearch" into "Image search" [utils/content_parsing_utils.py:24-26]().

### Data Flow: PDF to References
The following diagram illustrates how `pdf_utils.py` and `content_parsing_utils.py` collaborate to extract clean references.

**PDF Reference Extraction Flow**
```mermaid
graph TD
    PDF["PDF File"] --> LP["load_paper()"]
    LP --> |"Raw Text"| ERP["extract_reference_from_pdf_text()"]
    ERP --> |"LLM Prompt"| LLM["call_llm_with_text_prompt()"]
    LLM --> |"Cleaned String"| REF["Reference List [1] Title..."]
    
    subgraph "content_parsing_utils.py"
        REF --> EPT["extract_paper_title_from_citation()"]
        EPT --> |"Regex/LLM Rules"| TITLE["Clean Paper Title"]
    end
```
**Sources:** [utils/pdf_utils.py:130-144](), [utils/content_parsing_utils.py:17-43]()

## Anonymity & Leakage Enforcement

A critical requirement for automated paper writing is maintaining anonymity for double-blind reviews and preventing the LLM from using internal training data about existing papers.

### UNIVERSAL_NO_LEAKAGE_PROMPT
The `prompt_utils.py` file defines `UNIVERSAL_NO_LEAKAGE_PROMPT`, a standardized instruction block prepended to agent prompts [utils/prompt_utils.py:15]().

*   **Knowledge Isolation**: Explicitly forbids the LLM from using prior knowledge of the topic or training data [utils/prompt_utils.py:19-20]().
*   **Identity Scrubbing**: Prohibits the inclusion of author names, affiliations, or metadata [utils/prompt_utils.py:27-28]().
*   **Source Constraint**: Limits the model to only use materials provided in the current session (e.g., `idea.md`, `experimental_log.md`) [utils/prompt_utils.py:35-37]().

**Sources:** [utils/prompt_utils.py:15-43]()

## Shared Helper Utilities

The `common_utils.py` module provides filesystem and logging support used across all agents.

*   **`create_log_folder`**: Generates a timestamped directory structure (e.g., `./logs/paper_writing/YYYYMMDD/prefix_log_timestamp`) to store the intermediate outputs of a paper-writing run [utils/common_utils.py:20-36]().
*   **`load_md_file`**: A simple wrapper to read markdown inputs (`idea.md`, `experimental_log.md`), returning an empty string if the file is missing to prevent pipeline crashes [utils/common_utils.py:44-54]().

### System Entity Mapping
The following diagram bridges the high-level utility concepts to the specific functions and files in the codebase.

**Utility Entity Mapping**
```mermaid
graph LR
    subgraph "Filesystem & IO"
        LOG["create_log_folder()"] --- CU["common_utils.py"]
        MD["load_md_file()"] --- CU
    end

    subgraph "PDF & LaTeX Engine"
        PDFL["load_paper()"] --- PU["pdf_utils.py"]
        CL["compile_latex()"] --- PU
        GRID["pdf_to_grid_images()"] --- PU
    end

    subgraph "Content Intelligence"
        TITLE["extract_paper_title_from_citation()"] --- CPU["content_parsing_utils.py"]
        LEAK["UNIVERSAL_NO_LEAKAGE_PROMPT"] --- PRU["prompt_utils.py"]
    end
```
**Sources:** [utils/common_utils.py:20-54](), [utils/pdf_utils.py:31-293](), [utils/content_parsing_utils.py:36-43](), [utils/prompt_utils.py:15-43]()

---

# Page: Semantic Scholar Integration

# Semantic Scholar Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoraters/citation_f1.py](autoraters/citation_f1.py)
- [utils/scholar_utils.py](utils/scholar_utils.py)

</details>



The `scholar_utils.py` module serves as the primary interface between the PaperOrchestra agents and the **Semantic Scholar Graph API**. It provides specialized functions for academic paper discovery, metadata retrieval, and citation validation while handling infrastructure concerns like rate-limiting, fuzzy matching, and temporal filtering.

## Core Implementation: `scholar_utils.py`

The integration is built around the `s2_title_search` function, which wraps the Semantic Scholar REST API to provide robust paper identification.

### Key Functions and Logic

| Function | Purpose | Implementation Details |
| :--- | :--- | :--- |
| `s2_title_search` | Primary search interface | Executes GET requests to `/graph/v1/paper/search` with a limit of 3 candidates [utils/scholar_utils.py:34-71](). |
| `is_date_valid` | Temporal Filtering | A closure within `s2_title_search` that compares `publicationDate` or `year` against a `cutoff_date` (format `YYYY-MM`) to ensure data integrity [utils/scholar_utils.py:39-59](). |
| Fuzzy Matching | Result Validation | Uses `thefuzz.fuzz.ratio` to compare the query against candidate titles. A score > 70 is required for a match [utils/scholar_utils.py:87-97](). |
| Year Hinting | Matching Priority | Adds a +10 bonus to the fuzzy ratio if the candidate's year matches the `year_hint` parameter [utils/scholar_utils.py:88-89](). |

### Configuration and Rate-Limit Handling
The module loads the `SEMANTIC_SCHOLAR_API_KEY` from the project's `.env` file [utils/scholar_utils.py:26-27](). If a key is present, it is passed in the `X-API-KEY` header to increase rate limits [utils/scholar_utils.py:37]().

Sources: [utils/scholar_utils.py:1-100]()

## System Data Flow: Semantic Scholar Integration

The following diagram illustrates how the `scholar_utils.py` module bridges the Natural Language space (paper titles/queries) to the Code Entity space (Semantic Scholar API responses and Paper IDs).

**Title Resolution and Filtering Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Paper Title Query"]
        B["Year Hint"]
        C["Cutoff Date (YYYY-MM)"]
    end

    subgraph "Code Entity Space: utils/scholar_utils.py"
        D["s2_title_search()"]
        E["requests.get(S2_SEARCH_URL)"]
        F["is_date_valid()"]
        G["fuzz.ratio()"]
    end

    subgraph "External API: Semantic Scholar"
        H["/graph/v1/paper/search"]
    end

    A & B & C --> D
    D --> E
    E --> H
    H -- "JSON Data (Title, Year, ID)" --> E
    E --> F
    F -- "Filter by Date" --> G
    G -- "Score > 70" --> I["Best Match Object"]
```
Sources: [utils/scholar_utils.py:34-97]()

## Integration in Automated Evaluation

The `ReferenceF1V1Evaluator` class in `autoraters/citation_f1.py` utilizes Semantic Scholar to resolve unique identifiers for citations found in generated PDFs. This allows the system to calculate precision and recall against a ground-truth set of papers.

### ID Resolution Workflow
1.  **Title Extraction**: `extract_paper_title_from_citation` parses raw citation strings (e.g., "[1] Vaswani et al. 2017") into clean titles [autoraters/citation_f1.py:103-107]().
2.  **API Query**: `_fetch_paper_id` calls the Semantic Scholar search endpoint to retrieve the `paperId` [autoraters/citation_f1.py:111-131]().
3.  **Error Handling**: If a `429` (Rate Limit) error is encountered, the system sleeps for 2 seconds before retrying [autoraters/citation_f1.py:132-135]().

**Citation Evaluation Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        J["Raw Citation Text"]
        K["LLM-Extracted Title"]
    end

    subgraph "Code Entity Space: autoraters/citation_f1.py"
        L["ReferenceF1V1Evaluator"]
        M["_fetch_paper_id()"]
        N["_get_ids_for_ref_list()"]
    end

    subgraph "Code Entity Space: utils/scholar_utils.py"
        O["S2_API_KEY"]
    end

    J --> K
    K --> M
    M --> N
    N --> P["Unique paperId Set"]
    O --> M
```
Sources: [autoraters/citation_f1.py:74-169](), [utils/scholar_utils.py:27-28]()

## Usage by Agents

The **Literature Review Agent** (`HybridLiteratureAgent`) utilizes these utilities during its "Discovery" and "Retrieval" phases to:
1.  Verify the existence of papers suggested by the LLM.
2.  Fetch metadata (abstracts, citation counts) to rank the importance of papers for the final review.
3.  Ensure that no papers published after the specified `cutoff_date` are included, maintaining the temporal validity of the experiment.

Sources: [utils/scholar_utils.py:34-36](), [autoraters/citation_f1.py:40-41]()

---

# Page: Automated Evaluation (Autoraters)

# Automated Evaluation (Autoraters)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoraters/agent_review.py](autoraters/agent_review.py)
- [autoraters/citation_f1.py](autoraters/citation_f1.py)
- [autoraters/lit_review_quality.py](autoraters/lit_review_quality.py)

</details>



The `autoraters/` subsystem provides a suite of tools for the objective and automated evaluation of generated academic papers. These evaluators measure quality across three primary dimensions: overall technical quality (simulated peer review), literature review depth, and citation accuracy. Additionally, the system supports side-by-side (SxS) comparisons to benchmark different model outputs or pipeline configurations.

### Evaluation Architecture

The subsystem bridges the "Natural Language Space" of academic writing with the "Code Entity Space" by mapping PDF content and LaTeX strings to structured JSON schemas and quantitative metrics.

**Autorater System Flow**

```mermaid
graph TD
    subgraph "Input Space"
        PDF["final_paper.pdf"]
        TEX["final_paper.tex"]
    end

    subgraph "Evaluation Entities (Code)"
        AR["agent_review.py"]
        LRQ["lit_review_quality.py"]
        CF1["citation_f1.py"]
        SXS["sxs_paper_quality.py"]
    end

    subgraph "External Knowledge"
        S2["Semantic Scholar API"]
        LLM["Gemini / OpenAI"]
    end

    PDF --> AR
    PDF --> LRQ
    PDF --> SXS
    TEX --> CF1
    
    AR -- "Ensemble Reviews" --> LLM
    LRQ -- "Multimodal Analysis" --> LLM
    CF1 -- "ID Resolution" --> S2
    CF1 -- "Priority Scoring" --> LLM
    SXS -- "Head-to-Head" --> LLM

    subgraph "Output Space"
        JSON["Evaluation JSONs"]
        Metrics["F1 / Scores / Rankings"]
    end

    AR --> JSON
    LRQ --> JSON
    CF1 --> Metrics
    SXS --> JSON
```

Sources: [autoraters/agent_review.py:15-30](), [autoraters/lit_review_quality.py:24-49](), [autoraters/citation_f1.py:74-89]()

---

### AgentReview: Simulated Peer Review

The `agent_review.py` module implements a simulated peer-review process based on the AgentReview framework. It constructs specialized reviewer personas (defined by `is_knowledgeable`, `is_responsible`, and `is_benign` flags) to scrutinize papers [autoraters/agent_review.py:44-70](). 

The system typically generates an ensemble of reviews (defaulting to 3) and uses a meta-reviewer to aggregate these into a final decision and set of scores [autoraters/agent_review.py:112-135](). Scores are mapped to a 1-10 scale based on specific rubrics that describe the paper's impact and contribution [autoraters/agent_review.py:23-39]().

For details, see [AgentReview: Simulated Peer Review](#4.1).

Sources: [autoraters/agent_review.py:23-135]()

---

### Literature Review Quality Rater

The `lit_review_quality.py` evaluator focuses specifically on the "Related Work" and "Introduction" sections of the generated paper. It uses the `call_llm_with_pdf` utility to analyze the visual and textual content of the paper [autoraters/lit_review_quality.py:77-83]().

The evaluation is structured around a Pydantic schema, `PaperReview`, which captures scores for clarity, technical depth, connectivity, and presentation [autoraters/lit_review_quality.py:39-49](). It also incorporates an `avg_citation_count` parameter (default 58) to penalize papers that fall significantly below typical citation density [autoraters/lit_review_quality.py:57-61]().

For details, see [Literature Review Quality Rater](#4.2).

Sources: [autoraters/lit_review_quality.py:32-85]()

---

### Citation F1 Evaluator

The `citation_f1.py` module provides a quantitative metric for citation accuracy and relevance. It operates in two stages:
1.  **Priority Classification**: An LLM categorizes every reference in the paper as **P0 (Must-Have)** or **P1 (Good-To-Have)** based on their role (e.g., baselines vs. general background) [autoraters/citation_f1.py:43-71]().
2.  **Resolution & Scoring**: The `ReferenceF1V1Evaluator` class resolves these citations to unique Semantic Scholar IDs and calculates Precision, Recall, and F1 scores against a ground-truth set of papers [autoraters/citation_f1.py:74-140]().

The evaluator uses `joblib` and `ThreadPoolExecutor` for parallel processing of citation strings and API queries [autoraters/citation_f1.py:22-31]().

For details, see [Citation F1 Evaluator](#4.3).

Sources: [autoraters/citation_f1.py:43-168]()

---

### Side-by-Side (SxS) Quality Comparison

The SxS tools (`sxs_paper_quality.py` and `sxs_lit_review_quality.py`) facilitate direct head-to-head comparisons between two different paper versions. This is used to evaluate the impact of different prompts, models, or pipeline stages.

**SxS Code Entity Association**

```mermaid
graph LR
    subgraph "Code Entity Space"
        SXS_P["sxs_paper_quality.py"]
        SXS_L["sxs_lit_review_quality.py"]
        PDF_U["pdf_to_grid_images"]
    end

    subgraph "Logic Flow"
        SXS_P --> PDF_U
        PDF_U -->|"Grid Images"| LLM_M["Multimodal LLM"]
        LLM_M -->|"A vs B"| Winner["Result Aggregation"]
    end
```

The system converts PDF pages into grid images so the LLM can assess formatting, figure placement, and visual density alongside the text. It uses specialized `sxs_quality_prompts` to guide the model in selecting a "winner" based on technical rigor and presentation.

For details, see [Side-by-Side (SxS) Quality Comparison](#4.4).

Sources: [autoraters/lit_review_quality.py:19-27](), [utils/pdf_utils.py:1-30]() (referenced via import logic)

---

### Child Pages
- [AgentReview: Simulated Peer Review](#4.1)
- [Literature Review Quality Rater](#4.2)
- [Citation F1 Evaluator](#4.3)
- [Side-by-Side (SxS) Quality Comparison](#4.4)

---

# Page: AgentReview: Simulated Peer Review

# AgentReview: Simulated Peer Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoraters/agent_review.py](autoraters/agent_review.py)

</details>



The `AgentReview` module, implemented in `autoraters/agent_review.py`, provides a sophisticated, multi-agent ensemble approach to evaluating academic papers. It simulates the peer-review process by generating multiple reviewer personas, aggregating their feedback, and producing a final meta-review. This system is primarily utilized by the `ContentRefinementAgent` to provide feedback for iterative paper improvement [autoraters/agent_review.py:112-119]().

## Reviewer Persona Construction

The system constructs reviewer personas based on three primary behavioral dimensions: **Knowledgeability**, **Responsibility**, and **Intention**. These dimensions are toggled via boolean flags to simulate different qualities of academic feedback [autoraters/agent_review.py:44-70]().

| Flag | True (Default) | False |
| :--- | :--- | :--- |
| `is_knowledgeable` | PhD-level expertise, insightful feedback. | Lacks background in the subject area. |
| `is_responsible` | Meticulous, technically accurate, thorough. | Lazy, superficial, overlooks critical details. |
| `is_benign` | Constructive, aids authors, validates work. | Mean, harsh, negative bias, focuses on faults. |

The default "Best Case" reviewer is initialized with all flags set to `True` [autoraters/agent_review.py:122-125]().

### Scoring Rubrics
The agent uses a 1-10 scale for the `Overall` rating, mapped to specific qualitative descriptors defined in `SCORE_CALCULATION` [autoraters/agent_review.py:23-30]():
*   **10**: Top 2%, award quality, "would fight for it".
*   **8**: Top 10%, highly original, minor experiments needed.
*   **6**: Sufficient support, moderately original, "not a big loss if not seen".
*   **5**: Major technical problems, leaning towards rejection.
*   **3**: Marginal contributions.
*   **1**: Not relevant or sufficiently thorough.

## The Review Pipeline

The `perform_review_agentreview` function orchestrates the end-to-end review generation and aggregation process [autoraters/agent_review.py:112-119]().

### 1. Ensemble Generation
The system generates an ensemble of reviews (default `num_review_ensemble=3`) to reduce variance and capture diverse perspectives [autoraters/agent_review.py:115](). Each review is prompted to follow the `AGENTREVIEW_INSTRUCTIONS` JSON schema, which includes a mandatory `THOUGHT` section for internal reasoning followed by a structured `REVIEW JSON` [autoraters/agent_review.py:74-109]().

### 2. Meta-Review Aggregation
After the ensemble is generated, a meta-reviewer agent aggregates the individual reviews into a single `final_review` [autoraters/agent_review.py:148-164]().
*   **Input**: The text of all ensemble reviews.
*   **Output**: A consolidated JSON review that resolves conflicts and summarizes the consensus.
*   **Logic**: The meta-reviewer is instructed to be a "senior area chair" or "editor" who synthesizes the ensemble feedback [autoraters/agent_review.py:167-178]().

### 3. Score Rounding and Finalization
The pipeline includes a specialized `round_scores` helper to ensure that the LLM-generated numerical ratings conform to the expected integer scales defined in the rubrics [autoraters/agent_review.py:211]().

### Data Flow: From Paper to Meta-Review
The following diagram illustrates the transformation of raw paper text into a structured meta-review through the ensemble process.

**Simulated Peer Review Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Paper["Raw Paper Text (LaTeX/PDF)"]
        ReviewText["Ensemble Review Text"]
        MetaText["Meta-Review Text"]
    end

    subgraph "Code Entity Space"
        PR["perform_review_agentreview()"]
        GPS["get_agentreview_system_prompt()"]
        CGW["call_gemini_with_text_prompt()"]
        RS["round_scores()"]
    end

    Paper --> PR
    GPS -- "is_knowledgeable, is_responsible..." --> PR
    PR -- "Iteration (num_review_ensemble)" --> CGW
    CGW -- "AGENTREVIEW_INSTRUCTIONS" --> ReviewText
    ReviewText -- "Meta-Reviewer Prompt" --> CGW
    CGW --> MetaText
    MetaText -- "JSON Parsing" --> RS
    RS --> FinalJSON["Final Review Object"]
```
**Sources:** [autoraters/agent_review.py:44-70](), [autoraters/agent_review.py:112-164](), [autoraters/agent_review.py:211]()

## JSON Schema Specification

The `AGENTREVIEW_INSTRUCTIONS` constant defines a strict schema that the LLM must follow. This ensures that the downstream `ContentRefinementAgent` can reliably parse the feedback [autoraters/agent_review.py:74-109]().

| Field | Type | Scale/Value |
| :--- | :--- | :--- |
| `Summary` | String | Overview of contributions. |
| `Strengths` | List[String] | Key positive aspects. |
| `Weaknesses` | List[String] | Areas for improvement. |
| `Originality` | Integer | 1-4 (Low to Very High). |
| `Quality` | Integer | 1-4 (Low to Very High). |
| `Clarity` | Integer | 1-4 (Low to Very High). |
| `Significance` | Integer | 1-4 (Low to Very High). |
| `Questions` | List[String] | Clarifications for authors. |
| `Overall` | Integer | 1-10 (Strong Reject to Award). |
| `Confidence` | Integer | 1-5 (Low to Absolute). |
| `Decision` | String | "Accept" or "Reject". |

**Sources:** [autoraters/agent_review.py:90-109]()

## Implementation Details

### Logic for Meta-Reviewer Aggregation
The meta-review process uses a specific prompt that forces the LLM to act as a consolidator.

**Meta-Reviewer Interaction**
```mermaid
sequenceDiagram
    participant P as perform_review_agentreview
    participant G as call_gemini_with_text_prompt
    participant M as Meta-Reviewer Agent

    loop Ensemble Generation
        P->>G: Prompt with Reviewer Persona
        G-->>P: Return Review JSON + Thoughts
    end
    
    P->>G: Send all Review JSONs to Meta-Reviewer
    Note over G, M: Role: Senior Area Chair
    G->>M: Consolidate feedback and decide
    M-->>G: Return Final Meta-Review JSON
    G-->>P: Return parsed final_review
    P->>P: round_scores(final_review)
```
**Sources:** [autoraters/agent_review.py:133-164](), [autoraters/agent_review.py:167-178]()

### Score Rounding Logic
The `round_scores` function iterates through the keys of the resulting JSON. If a key matches a known rating field (e.g., `Overall`, `Originality`, `Soundness`), it applies `np.round()` to ensure the value is an integer, preventing floating-point errors that LLMs occasionally produce when trying to "average" scores [autoraters/agent_review.py:211]().

**Sources:** [autoraters/agent_review.py:211]()

---

# Page: Literature Review Quality Rater

# Literature Review Quality Rater

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoraters/lit_review_quality.py](autoraters/lit_review_quality.py)
- [autoraters/prompts/lit_review_quality_prompts.py](autoraters/prompts/lit_review_quality_prompts.py)

</details>



The **Literature Review Quality Rater** is a specialized automated evaluation tool designed to assess the academic rigor, coverage, and synthesis of the literature review sections within a generated research paper. It operates by analyzing the final PDF output and comparing its citation metrics against field-specific baselines while enforcing strict "anti-inflation" scoring rules to mimic the skepticism of human academic reviewers.

## Core Implementation

The rater is implemented in `autoraters/lit_review_quality.py`. It leverages a multimodal LLM (defaulting to `gemini-3.1-pro-preview`) to process the full PDF content and generate a structured critique based on six specific evaluation axes.

### Data Flow and System Interaction

The following diagram illustrates how the rater bridges the natural language requirements of academic reviewing with the structured code entities that perform the evaluation.

**Diagram: Literature Review Rater Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (Prompts & Rubrics)"
        A["lit_review_quality_system_prompt"] -- "Defines Rubrics & Hard Caps" --> B["LLM Context"]
        C["avg_citation_count"] -- "Field Baseline" --> B
    end

    subgraph "Code Entity Space (Python Logic)"
        D["perform_batch_rating"] -- "Orchestrates" --> E["ThreadPoolExecutor"]
        E -- "Spawns" --> F["_process_and_save_single_paper"]
        F -- "Calls" --> G["rate_single_paper"]
        G -- "Uses" --> H["call_llm_with_pdf"]
        
        H -- "Returns JSON" --> I["PaperReview (Pydantic)"]
        I -- "Thread-safe Write" --> J["FILE_LOCK"]
        J -- "Saves to" --> K["lit_review_quality_ratings.json"]
    end

    B -. "Guided Inference" .-> H
```
Sources: `autoraters/lit_review_quality.py:15-50`(), `autoraters/lit_review_quality.py:57-86`(), `autoraters/lit_review_quality.py:126-161`(), `autoraters/prompts/lit_review_quality_prompts.py:15-27`()

### Evaluation Axes
The rater evaluates the literature review across six distinct dimensions, each scored from 0-100. These are defined in the `lit_review_quality_system_prompt` and captured in the `PaperReview` Pydantic schema.

| Axis | Focus Area | Hard Caps / Rules |
| :--- | :--- | :--- |
| **Coverage** | Breadth of threads; foundational vs. recent work. | Cap $\le$ 55 if citation count < 50% of `avg_citation_count`. |
| **Relevance** | Alignment with research problem; minimal padding. | Evaluates alignment of citations with stated problem. |
| **Critical Analysis** | Thematic grouping; synthesis over summaries. | Cap $\le$ 60 if review is mostly descriptive. |
| **Positioning** | Differentiation from prior work; gap motivation. | Cap $\le$ 60 if novelty claims are unsupported. |
| **Organization** | Logical structure; clarity of academic language. | Evaluates signposting and subsectioning. |
| **Citation Rigor** | Credibility of sources; citation density. | Cap $\le$ 55 if count is significantly below baseline. |

Sources: `autoraters/prompts/lit_review_quality_prompts.py:70-120`(), `autoraters/lit_review_quality.py:32-49`()

## Technical Components

### Pydantic Schema
The rater uses Pydantic to enforce a strict structure on the LLM's response. The `PaperReview` class encapsulates the extracted metadata and the detailed scores for each axis.

*   `SectionReview`: A sub-model containing a `score` (0-100) and a `justification` string `[autoraters/lit_review_quality.py:32-37]()`.
*   `PaperReview`: The top-level model containing `paper_title`, individual axis reviews, an `overall_quality_score`, and a `summary` `[autoraters/lit_review_quality.py:39-49]()`.

### Anti-Inflation Logic
To prevent "LLM optimism," the system prompt `[autoraters/prompts/lit_review_quality_prompts.py:51-60]()` mandates:
*   **Default Range**: Expected scores should fall between 45–70.
*   **Exceptionality**: Scores >90 are defined as extremely rare, requiring "near-survey-level mastery."
*   **Penalty Deductions**: Explicit instructions to subtract points (e.g., -5 to -15) for overclaiming novelty or missing key work `[autoraters/prompts/lit_review_quality_prompts.py:121-128]()`.

### Batch Processing and Idempotency
The rater is designed to process large batches of papers efficiently while remaining resilient to failures.

**Diagram: Batch Processing Workflow**
```mermaid
flowchart TD
    Start["perform_batch_rating()"] --> CheckExist{"JSON file exists?"}
    CheckExist -- "Yes" --> Load["Load existing ratings"]
    CheckExist -- "No" --> Init["Initialize empty dict"]
    
    Load --> Filter["Filter out already rated paper_ids"]
    Init --> Filter
    
    Filter --> Parallel["ThreadPoolExecutor (max_workers)"]
    
    subgraph Worker ["_process_and_save_single_paper"]
        Rate["rate_single_paper()"]
        Lock["Acquire FILE_LOCK"]
        Save["Update & Save JSON"]
        Release["Release FILE_LOCK"]
        Rate --> Lock --> Save --> Release
    end
    
    Parallel -- "Dispatches tasks" --> Worker
    Worker -- "Returns status" --> Progress["tqdm Progress Bar"]
```
Sources: `autoraters/lit_review_quality.py:54`(), `autoraters/lit_review_quality.py:96-123`(), `autoraters/lit_review_quality.py:126-191`()

1.  **Idempotency**: The function `perform_batch_rating` checks for an existing output JSON file at `output_json_path`. If found, it loads the data and skips any `paper_id` already present `[autoraters/lit_review_quality.py:133-152]()`.
2.  **Concurrency**: It uses `ThreadPoolExecutor` to run multiple LLM calls in parallel. The number of concurrent threads is controlled by `max_workers` `[autoraters/lit_review_quality.py:163-175]()`.
3.  **Thread Safety**: A global `FILE_LOCK` ensures that when multiple threads complete their rating, they do not corrupt the shared JSON output file during the write operation `[autoraters/lit_review_quality.py:117-121]()`.
4.  **Error Handling**: The `rate_single_paper` function includes a retry loop (`max_retries=5`) to handle transient API failures or malformed LLM outputs `[autoraters/lit_review_quality.py:69-91]()`.

## Execution via Folder Scanning
The utility `perform_batch_rating_folder` provides a high-level entry point that scans a root directory where each subfolder represents a paper project. It automatically locates the `final_paper.pdf` within the `latex_writeup/` subdirectory of each project and initiates the rating process `[autoraters/lit_review_quality.py:194-221]()`.

Sources: `autoraters/lit_review_quality.py:194-221`()

---

# Page: Citation F1 Evaluator

# Citation F1 Evaluator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoraters/citation_f1.py](autoraters/citation_f1.py)
- [utils/scholar_utils.py](utils/scholar_utils.py)

</details>



The Citation F1 Evaluator is a specialized autorater designed to measure the quality of a generated paper's bibliography. Unlike simple count-based metrics, it classifies citations by their functional importance (P0 vs. P1) and computes Precision, Recall, and F1 scores by comparing the generated citations against a "Ground Truth" set (typically the references from a human-written target paper).

## Core Logic and Data Flow

The evaluation process involves extracting raw citation strings from a PDF or LaTeX source, resolving them to unique Semantic Scholar IDs, and using an LLM to determine the priority of each citation based on its context within the paper text.

### System Architecture: Natural Language to Code Entities

The following diagram illustrates how the evaluator bridges the gap between raw document text and structured citation metrics.

**Diagram: Citation Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PDF["Generated PDF / LaTeX"]
        GT_PDF["Ground Truth PDF"]
    end

    subgraph "Code Entity Space: autoraters/citation_f1.py"
        Evaluator["ReferenceF1V1Evaluator Class"]
        Cleaner["_clean_text_to_list()"]
        PriorityLLM["_get_citation_priorities()"]
        S2Resolver["_fetch_paper_id()"]
        F1Calc["compute_f1_scores()"]
    end

    subgraph "External Services"
        S2_API["Semantic Scholar Graph API"]
        LLM_API["Gemini API (via call_llm_with_text_prompt)"]
    end

    PDF -->|"get_paper_references_from_pdf()"| Evaluator
    Evaluator --> Cleaner
    Cleaner -->|"extract_paper_title_from_citation()"| S2Resolver
    S2Resolver -->|"REST GET /paper/search"| S2_API
    Evaluator --> PriorityLLM
    PriorityLLM -->|"PRIORITY_PROMPT"| LLM_API
    S2Resolver --> F1Calc
    F1Calc -->|"JSON Report"| Output["Precision/Recall/F1 Scores"]
```
**Sources:** `[autoraters/citation_f1.py:74-89]()`, `[autoraters/citation_f1.py:90-109]()`, `[autoraters/citation_f1.py:111-140]()`, `[autoraters/citation_f1.py:170-197]()`

---

## Citation Priority Classification

A key feature of the `ReferenceF1V1Evaluator` is the distinction between **P0 (Must-Have)** and **P1 (Good-To-Have)** citations. This prevents the metric from penalizing a model for missing tangential references while ensuring it is strictly evaluated on core literature.

### Priority Definitions
The LLM is prompted using `PRIORITY_PROMPT` to categorize references based on the following criteria:

| Priority | Definition | Examples |
| :--- | :--- | :--- |
| **P0** | Core citations strictly necessary for the paper. | Baselines, Datasets, Core methods built-upon, Key metrics. |
| **P1** | Supplemental or general citations. | Historical background, general related work, minor utility tools. |

**Sources:** `[autoraters/citation_f1.py:43-71]()`, `[autoraters/citation_f1.py:170-197]()`

---

## Semantic Scholar ID Resolution

To compare citations accurately, the evaluator resolves citation strings (e.g., "[1] Vaswani et al. Attention is all you need") to unique `paperId` values using the Semantic Scholar API.

### Implementation Details
1.  **Title Extraction**: The system uses `extract_paper_title_from_citation` to isolate the title from the bibliography string `[autoraters/citation_f1.py:103-107]()`.
2.  **API Querying**: The `_fetch_paper_id` method queries the `/graph/v1/paper/search` endpoint with a limit of 1 result `[autoraters/citation_f1.py:118-123]()`.
3.  **Rate Limiting**: The evaluator handles `429` status codes by sleeping for 2 seconds and retrying `[autoraters/citation_f1.py:132-135]()`.
4.  **Batch Processing**: To handle large bibliographies efficiently, the system uses `joblib.Parallel` with a `threading` backend for title extraction and sequential processing for API calls to respect rate limits `[autoraters/citation_f1.py:104-107]()`, `[autoraters/citation_f1.py:166-167]()`.

**Sources:** `[autoraters/citation_f1.py:111-140]()`, `[autoraters/citation_f1.py:142-169]()`, `[utils/scholar_utils.py:34-71]()`

---

## Metric Calculation

The evaluator computes F1 scores for both the full set of citations and the P0 subset.

**Diagram: Data Flow for Metric Calculation**
```mermaid
graph TD
    subgraph "Input Data"
        GEN_IDS["Generated Paper IDs (Set A)"]
        GT_IDS["Ground Truth IDs (Set B)"]
    end

    subgraph "Processing: ReferenceF1V1Evaluator.compute_f1_scores"
        Intersect["Intersection (A ∩ B)"]
        Precision["Precision = |A ∩ B| / |A|"]
        Recall["Recall = |A ∩ B| / |B|"]
        F1["F1 = 2 * (P * R) / (P + R)"]
    end

    GEN_IDS --> Intersect
    GT_IDS --> Intersect
    Intersect --> Precision
    Precision --> F1
    Recall --> F1
```

### Batch Execution and Caching
The evaluator is designed for large-scale experiments:
*   **Joblib & ThreadPoolExecutor**: Parallelizes the extraction and LLM classification tasks across multiple papers.
*   **Logging**: Results are saved to a unique log folder created via `create_log_folder(prefix="citation_autorater")` `[autoraters/citation_f1.py:86-88]()`.
*   **Persistence**: The `process_text_to_data` method returns a structured dictionary containing `cleaned_refs`, `paper_ids`, and `priorities` for downstream analysis `[autoraters/citation_f1.py:198-220]()`.

**Sources:** `[autoraters/citation_f1.py:22-26]()`, `[autoraters/citation_f1.py:86-88]()`, `[autoraters/citation_f1.py:198-220]()`

---

# Page: Side-by-Side (SxS) Quality Comparison

# Side-by-Side (SxS) Quality Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoraters/prompts/sxs_quality_prompts.py](autoraters/prompts/sxs_quality_prompts.py)
- [autoraters/sxs_lit_review_quality.py](autoraters/sxs_lit_review_quality.py)
- [autoraters/sxs_paper_quality.py](autoraters/sxs_paper_quality.py)

</details>



The Side-by-Side (SxS) evaluation subsystem provides a head-to-head comparison of two generated outputs (either full papers or specific literature review sections) using multimodal Large Language Models (LLMs). This methodology mitigates position bias by running evaluations in both orders (Paper A vs. Paper B and Paper B vs. Paper A) and aggregating the results into a unified preference score.

## Implementation Overview

The SxS evaluation is split into two primary scripts targeting different scopes of the generated artifact:
1.  **Holistic Paper Quality**: `autoraters/sxs_paper_quality.py` compares the entire PDF, including visual formatting, figures, and scientific depth [autoraters/sxs_paper_quality.py:49-50]().
2.  **Literature Review Quality**: `autoraters/sxs_lit_review_quality.py` focuses specifically on the Introduction and Related Work sections, primarily using text-based analysis [autoraters/sxs_lit_review_quality.py:15-16]().

### Data Flow and Code Entity Mapping

The following diagram illustrates how the evaluation logic bridges the abstract concept of "Quality Comparison" to specific code entities and data structures.

**SxS Evaluation Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Directionality["Position Bias Mitigation"]
        Criteria["Scientific Depth & Formatting"]
    end

    subgraph "Code Entity Space"
        Runner["perform_sxs_paper_quality_batch"]
        Worker["_process_and_save_single_sxs"]
        Rater["rate_sxs_paper_quality"]
        
        LLM_Gemini["call_gemini_with_contents"]
        LLM_OpenAI["call_openai_models_with_content"]
        
        Prompt["sxs_paper_quality_system_prompt"]
        PDF_Util["get_pdf_page_images_base64"]
    end

    Directionality --> Worker
    Criteria --> Prompt
    Runner --> Worker
    Worker --> Rater
    Rater --> LLM_Gemini
    Rater --> LLM_OpenAI
    Rater --> PDF_Util
    PDF_Util -->|PyMuPDF| Images["JPEG Base64"]
```
**Sources:** [autoraters/sxs_paper_quality.py:35-46](), [autoraters/sxs_paper_quality.py:151-163](), [autoraters/sxs_paper_quality.py:178-180](), [autoraters/prompts/sxs_quality_prompts.py:48-50]()

## Holistic Paper Quality Comparison

The `autoraters/sxs_paper_quality.py` script performs a multimodal evaluation. It provides the LLM with both the raw text extracted from the PDFs and visual representations of the pages to evaluate formatting and figure integration [autoraters/sxs_paper_quality.py:68-96]().

### Multimodal Input Handling
The system supports two primary backends for multimodal evaluation:
*   **Gemini**: Sends the PDF bytes directly using `types.Part.from_bytes` with the `application/pdf` mime type [autoraters/sxs_paper_quality.py:108-119]().
*   **OpenAI**: Uses `get_pdf_page_images_base64` to convert PDF pages into a sequence of JPEG images (up to 15 pages) which are then sent as `image_url` content blocks [autoraters/sxs_paper_quality.py:75-96]().

### Evaluation Criteria
The `sxs_paper_quality_system_prompt` instructs the rater to judge based on:
*   **Scientific Depth**: Rigor of technical justifications and experimental setup [autoraters/prompts/sxs_quality_prompts.py:56-57]().
*   **Technical Execution**: Innovation in methodology [autoraters/prompts/sxs_quality_prompts.py:58-59]().
*   **Formatting**: Visual errors like overflowed tables or overlapping text [autoraters/prompts/sxs_quality_prompts.py:66-69]().

**Sources:** [autoraters/sxs_paper_quality.py:35-46](), [autoraters/sxs_paper_quality.py:108-119](), [autoraters/prompts/sxs_quality_prompts.py:48-85]()

## Literature Review Comparison

The `autoraters/sxs_lit_review_quality.py` script focuses on the narrative and scholarly positioning of the work. Unlike the holistic rater, it typically operates on extracted text via `load_paper` [autoraters/sxs_lit_review_quality.py:93-102]().

### Evaluation Criteria
The `sxs_lit_review_quality_system_prompt` focuses on:
*   **Problem Framing**: Clarity of the research gap [autoraters/prompts/sxs_quality_prompts.py:22-24]().
*   **Coverage**: Completeness of the prior work overview [autoraters/prompts/sxs_quality_prompts.py:25-26]().
*   **Synthesis**: Whether the paper groups work by themes rather than just listing citations [autoraters/prompts/sxs_quality_prompts.py:27-29]().

**Sources:** [autoraters/sxs_lit_review_quality.py:28-35](), [autoraters/prompts/sxs_quality_prompts.py:15-46]()

## Result Aggregation and Scoring

To ensure robustness, the `_process_and_save_single_sxs` function executes two rounds of comparison for every pair of papers, swapping the order in the second round [autoraters/sxs_paper_quality.py:164-165]().

### Scoring Logic
The results are mapped to a numeric scale to calculate a `total_score` [autoraters/sxs_paper_quality.py:188-190]():
*   **Win (p1)**: +1
*   **Loss (p2)**: -1
*   **Tie**: 0

The `total_score` (ranging from -2 to +2) is then categorized into 3-point and 5-point scales:

| Total Score | 5-point Category | 3-point Category |
| :--- | :--- | :--- |
| +2 | `win` | `win` |
| +1 | `leaning_win` | `win` |
| 0 | `tie` | `tie` |
| -1 | `leaning_loss` | `loss` |
| -2 | `loss` | `loss` |

**Sources:** [autoraters/sxs_paper_quality.py:192-211](), [autoraters/sxs_lit_review_quality.py:132-150]()

### Batch Execution and Persistence
Both evaluators use `ThreadPoolExecutor` for parallel processing of multiple paper pairs [autoraters/sxs_paper_quality.py:20](). Results are persisted to a JSON file, and a `FILE_LOCK` is used to ensure thread-safe updates to the results dictionary [autoraters/sxs_paper_quality.py:32](), [autoraters/sxs_paper_quality.py:227-231]().

**Entity Relationship for Result Persistence**

```mermaid
classDiagram
    class SxSResult {
        +dict run1
        +dict run2
        +str p1_result_run1
        +str p1_result_run2
        +int total_score
        +str category_5pt
        +str category_3pt
    }
    
    class SxSRunner {
        +perform_sxs_paper_quality_batch()
        +perform_sxs_lit_review_batch()
    }
    
    class FileSystem {
        +output_json_path
        +FILE_LOCK
    }

    SxSRunner --> SxSResult : generates
    SxSResult --> FileSystem : saved_to
```
**Sources:** [autoraters/sxs_paper_quality.py:213-231](), [autoraters/sxs_lit_review_quality.py:152-170]()

---

# Page: Streamlit Frontend

# Streamlit Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/README.md](frontend/README.md)
- [frontend/app.py](frontend/app.py)

</details>



The Streamlit frontend provides an interactive, web-based interface for the PaperOrchestra pipeline. It allows users to input research ideas and experimental logs, configure pipeline settings (such as model selection and LaTeX templates), and monitor the multi-agent paper generation process in real-time. The frontend abstracts the complexity of the underlying CLI and provides visual feedback, figure galleries, and automated notifications.

### Architecture Overview

The frontend is built primarily using Streamlit and interacts with the core pipeline through a combination of direct function calls and background threading. It manages complex session states to track progress across the various stages of paper writing.

Title: **Frontend to Pipeline Interaction**
```mermaid
graph TD
    subgraph "Streamlit Frontend Space"
        App["app.py"]
        SS["st.session_state"]
        CSS["apply_custom_css()"]
    end

    subgraph "Code Entity Space"
        PW["write_single_paper()"]
        CLI["paper_writing_cli.py"]
        Utils["frontend_utils.py"]
    end

    App -- "initializes" --> SS
    App -- "invokes via Thread" --> PW
    App -- "monitors output of" --> CLI
    App -- "sends email via" --> Utils
    PW -- "updates" --> SS
```
Sources: [frontend/app.py:15-50](), [frontend/app.py:81-107](), [frontend/app.py:42-42]()

### Key Features

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Input Management** | Fields for Research Idea and Experimental Logs. | `st.text_area` in `app.py` |
| **Example Loading** | Pre-fills inputs with sample CVPR data. | `render_sidebar()` in `app.py` |
| **Progress Tracking** | A visual timeline showing the status of each agent. | `render_timeline()` in `app.py` |
| **Real-time Logs** | Streaming logs from the background writing process. | `st.session_state.logs` |
| **Figure Gallery** | Display area for generated and uploaded figures. | `render_figure_gallery()` in `app.py` |
| **Result Delivery** | PDF preview and ZIP download of the project. | `pdf_to_grid_images()` and `zipfile` |

Sources: [frontend/app.py:81-107](), [frontend/app.py:110-184](), [frontend/app.py:43-43]()

### Execution and Lifecycle

The frontend initiates the writing process by calling `write_single_paper` within a background thread. This allows the UI to remain responsive while the long-running LLM agents execute. The application includes mechanisms for both automatic and manual cleanup of these background processes to prevent resource leakage.

Title: **Process Lifecycle Management**
```mermaid
sequenceDiagram
    participant User
    participant App as "app.py"
    participant Thread as "Background Thread"
    participant Script as "paper_writing_cli.py"

    User->>App: Click "Start Orchestrating"
    App->>Thread: Start write_single_paper()
    Thread->>Script: Execute Pipeline
    loop Monitoring
        App->>Script: Read logs/progress
        App->>User: Update Timeline UI
    end
    User->>App: Ctrl+C (Stop Server)
    App->>Script: pkill -f (Cleanup)
```
Sources: [frontend/README.md:19-40](), [frontend/app.py:20-20](), [frontend/app.py:42-42]()

### Components and Child Pages

The frontend functionality is divided into the main application logic and the supporting assets used for demonstration.

#### [Frontend Application (app.py)](#5.1)
This page details the implementation of `frontend/app.py`, focusing on how `st.session_state` is used to manage the state of the `Outline Generation`, `Literature Review`, `Figure Plotting`, `Section Writing`, and `Content Refinement` steps. It also covers the SMTP integration for email notifications and the rendering of LaTeX-generated PDFs into image grids for browser viewing.
*For details, see [Frontend Application (app.py)](#5.1).*

#### [Frontend Examples & Assets](#5.2)
This page covers the `frontend/examples/` directory, specifically how `cvpr_example.json` and `cvpr_example_figure.png` serve as a "one-click" demonstration for users to see the system's capabilities without manual data entry.
*For details, see [Frontend Examples & Assets](#5.2).*

Sources: [frontend/app.py:81-107](), [frontend/app.py:113-144](), [frontend/README.md:1-17]()

---

# Page: Frontend Application (app.py)

# Frontend Application (app.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/app.py](frontend/app.py)
- [frontend/frontend_utils.py](frontend/frontend_utils.py)

</details>



The frontend of PaperOrchestra is a Streamlit-based web application that provides a graphical interface for configuring and executing the paper-writing pipeline. It handles user inputs (research ideas, experimental logs, figures), manages the execution of the multi-agent backend in a background thread, and provides real-time feedback through a visual timeline and gallery.

## Session State Management

The application utilizes Streamlit's `session_state` to track the lifecycle of a paper generation task. This is critical for maintaining state across the multiple reruns inherent to the Streamlit architecture, especially when a long-running background process is active.

The `initialize_session_state` function defines the following key state variables:
*   **`locked`**: Boolean to disable UI inputs once generation begins [frontend/app.py:83]().
*   **`running`**: Boolean indicating if the background generation thread is active [frontend/app.py:84]().
*   **`progress`**: Integer (0-100) tracking the overall completion percentage [frontend/app.py:85]().
*   **`logs`**: A dictionary mapping pipeline steps (e.g., "Outline Generation", "Literature Review") to their respective status strings [frontend/app.py:87-93]().
*   **`current_step`**: Integer index (0-4) representing the active phase of the pipeline [frontend/app.py:94]().
*   **`figures`**: List of user-uploaded figure metadata [frontend/app.py:95]().
*   **`generated_figures`**: List of figures created by the `PlottingAgent` during the run [frontend/app.py:97]().

**Sources:** [frontend/app.py:81-107]()

## Threading Model & Background Execution

To prevent the web UI from freezing during the intensive LLM and LaTeX compilation tasks, the application executes the `write_single_paper` function within a dedicated Python `threading.Thread`.

### Background Thread Workflow
1.  **Context Injection**: The `add_script_run_ctx` function is used to attach Streamlit's script context to the new thread, allowing the background process to interact with `st.session_state` [frontend/app.py:33](), [frontend/app.py:348]().
2.  **Execution**: The thread calls `write_single_paper` from the core methods [frontend/app.py:42](), [frontend/app.py:349]().
3.  **Completion Callback**: Upon finishing, the thread updates `st.session_state.running` to `False` and triggers a final email notification if configured [frontend/app.py:350-365]().

### UI/Code Entity Mapping: Threading Logic
The following diagram illustrates how the frontend orchestrates the transition from UI interaction to background execution.

| UI Component | Code Entity | Role |
| :--- | :--- | :--- |
| "Generate Paper" Button | `st.button("Generate Paper")` | Triggers the `run_pipeline` function [frontend/app.py:340](). |
| Thread Manager | `threading.Thread` | Encapsulates the execution of `write_single_paper` [frontend/app.py:347](). |
| Pipeline Logic | `write_single_paper` | The entry point for the agent orchestration [frontend/app.py:42](). |
| Session Context | `add_script_run_ctx` | Ensures the thread can update the UI's `session_state` [frontend/app.py:348](). |

```mermaid
graph TD
    subgraph "Streamlit UI Thread"
        UI_Start["Start Button Clicked"] --> Validate["Validate Inputs"]
        Validate --> CreateThread["Create threading.Thread"]
        CreateThread --> AddCtx["add_script_run_ctx()"]
        AddCtx --> ThreadStart["thread.start()"]
        ThreadStart --> Polling["UI Polling Loop"]
    end

    subgraph "Background Worker Thread"
        ThreadStart -.-> WP["write_single_paper()"]
        WP --> Step1["OutlineAgent"]
        WP --> Step2["LiteratureAgent"]
        WP --> Step3["SectionWritingAgent"]
        Step3 --> Finalize["Email Notification & ZIP"]
    end

    Polling -- "Reads" --> State["st.session_state"]
    Step1 -- "Updates" --> State
    Step2 -- "Updates" --> State
    Step3 -- "Updates" --> State
```
**Sources:** [frontend/app.py:33-42](), [frontend/app.py:340-365]()

## Pipeline Step Timeline UI

The frontend provides a visual timeline to represent the sequential nature of the `PaperOrchestra` agents. This is implemented via custom CSS and a loop through the `logs` state.

*   **Steps**: The timeline tracks five distinct phases: Outline Generation, Literature Review, Figure Plotting, Section Writing, and Content Refinement [frontend/app.py:88-92]().
*   **Visual States**:
    *   **Finished**: Green border and icon for completed steps [frontend/app.py:63]().
    *   **Active**: Blue border and amber icon for the current step [frontend/app.py:62]().
    *   **Pending**: Default grey styling [frontend/app.py:61]().

**Sources:** [frontend/app.py:53-74](), [frontend/app.py:87-94]()

## PDF Preview and Figure Gallery

The application provides immediate visual feedback for the generated artifacts.

### PDF Preview Rendering
Once the pipeline produces a final PDF, the app uses `pdf_to_grid_images` to convert the PDF pages into image format for display in the browser [frontend/app.py:43](). This allows users to preview the LaTeX output without downloading the file.

### Figure Gallery
The "Figure Gallery" section displays two types of assets:
1.  **Uploaded Figures**: Images provided by the user in the initial configuration [frontend/app.py:131-137]().
2.  **Generated Figures**: Images produced by the `PlottingAgent`. The app monitors the `figures/` directory within the `run_directory` and updates `st.session_state.generated_figures` dynamically [frontend/app.py:97-98]().

**Sources:** [frontend/app.py:43](), [frontend/app.py:95-98](), [frontend/app.py:131-137]()

## SMTP Email Notifications

The frontend integrates an automated notification system to alert users when the long-running generation process is complete.

*   **Configuration**: Users provide a recipient email in the sidebar [frontend/app.py:167-172]().
*   **Authentication**: The system uses `SMTP_EMAIL` and `SMTP_PASSWORD` environment variables [frontend/frontend_utils.py:27-28]().
*   **Functionality**: The `send_notification_email` function in `frontend_utils.py` constructs a `MIMEMultipart` message, attaches the final PDF and a ZIP of the LaTeX source, and sends it via `smtplib.SMTP_SSL` on port 465 [frontend/frontend_utils.py:34-69]().

### Notification Data Flow
```mermaid
graph LR
    subgraph "frontend_utils.py"
        EmailFunc["send_notification_email()"]
    end

    subgraph "External Services"
        SMTP["Gmail SMTP Server (Port 465)"]
        Recipient["User Inbox"]
    end

    ENV["dotenv (.env)"] -- "SMTP_PASSWORD" --> EmailFunc
    PDF["final_paper.pdf"] -- "Attachment" --> EmailFunc
    ZIP["source.zip"] -- "Attachment" --> EmailFunc
    
    EmailFunc -- "smtplib.SMTP_SSL" --> SMTP
    SMTP -- "MIMEText / MIMEBase" --> Recipient
```
**Sources:** [frontend/frontend_utils.py:15-72](), [frontend/app.py:36-37](), [frontend/app.py:167-183]()

---

# Page: Frontend Examples & Assets

# Frontend Examples & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/README.md](frontend/README.md)
- [frontend/examples/cvpr_example.json](frontend/examples/cvpr_example.json)
- [frontend/examples/cvpr_example_figure.png](frontend/examples/cvpr_example_figure.png)

</details>



This page covers the `frontend/examples/` directory, which provides sample data and assets used to demonstrate the PaperOrchestra pipeline within the Streamlit user interface. These files serve as the default "warm-up" content for the UI, allowing users to test the system without manually providing research ideas or experimental logs.

## Directory Overview

The `frontend/examples/` directory contains two primary files that simulate the "Raw Materials" required to start the paper-writing process:

| File | Type | Role |
| :--- | :--- | :--- |
| `cvpr_example.json` | JSON | Contains structured text for the `idea` and `log` fields. |
| `cvpr_example_figure.png` | Image | A sample figure used to demonstrate image-to-LaTeX integration. |

Sources: [frontend/README.md:1-4]()

## Sample Data Structure: cvpr_example.json

The `cvpr_example.json` file is a structured representation of the input expected by the `PaperWriter` or `PaperWriterWithPlotting` classes. It encapsulates the core research hypothesis and the experimental results of a sample paper titled "TSAM: Temporal SAM Augmented with Multimodal Prompts for Referring Audio-Visual Segmentation".

### Key Fields

*   **`idea`**: A Markdown-formatted string containing the problem statement, core hypothesis, and proposed methodology. This serves as the primary input for the **Outline Agent** [frontend/examples/cvpr_example.json:3]().
*   **`log`**: A Markdown-formatted string containing raw numeric data, experimental setup details, and tables. This is used by the **Section Writing Agent** to populate the Results and Discussion sections [frontend/examples/cvpr_example.json:4]().

Sources: [frontend/examples/cvpr_example.json:1-4]()

## Data Flow: From Assets to UI

The Streamlit application in `frontend/app.py` utilizes these assets to populate the user interface upon startup or when a user clicks a "Load Example" button.

### Logic Flow Diagram
The following diagram illustrates how `cvpr_example.json` is ingested by the Streamlit frontend and passed to the backend CLI.

**UI Data Ingestion Flow**
```mermaid
graph TD
    subgraph "Frontend Space"
        A["frontend/examples/cvpr_example.json"] --> B["frontend/app.py"]
        C["frontend/examples/cvpr_example_figure.png"] --> B
        B --> D["st.session_state['idea']"]
        B --> E["st.session_state['log']"]
    end

    subgraph "Execution Space"
        D --> F["paper_writing_cli.py"]
        E --> F
        F --> G["PaperWriter Pipeline"]
    end

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
Sources: [frontend/app.py:1-20](), [frontend/README.md:21-24]()

## Integration with Streamlit UI

The assets in this directory are critical for the "How to Launch the Demo Locally" workflow. The frontend is designed to launch a background process (`paper_writing_cli.py`) using the content loaded from these examples.

### Usage in the Demo
1.  **Launch**: The user runs `streamlit run frontend/app.py` [frontend/README.md:15]().
2.  **Selection**: The UI provides an option to load the CVPR example.
3.  **Parsing**: `app.py` reads `cvpr_example.json` and populates the text areas for "Research Idea" and "Experimental Log".
4.  **Execution**: When the user clicks "Generate Paper", the text from these fields is passed as arguments to the `paper_writing_cli.py` process [frontend/README.md:21-24]().

### Mapping Example Content to Agents
The contents of `cvpr_example.json` are distributed across the multi-agent system as follows:

| Code Entity | Input Source from `cvpr_example.json` |
| :--- | :--- |
| `OutlineAgent` | `idea` field (Problem Statement, Methodology) |
| `HybridLiteratureAgent` | Extracted keywords from `idea` field |
| `SectionWritingAgent` | `log` field (Table 1: Performance comparison) |
| `PlottingAgent` | `cvpr_example_figure.png` (Reference for figure planning) |

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (JSON)"
        ID["idea: 'We propose TSAM...'"]
        LG["log: 'Table 1: Performance...'"]
    end

    subgraph "Code Entity Space"
        OA["OutlineAgent"]
        SWA["SectionWritingAgent"]
        PLA["PlottingAgent"]
    end

    ID --> OA
    LG --> SWA
    ID -.-> PLA
```
Sources: [frontend/examples/cvpr_example.json:3-4](), [frontend/README.md:21-24]()

## Process Management

Because the frontend uses these examples to trigger heavy background tasks, `frontend/README.md` specifies how to manage the resulting processes:
*   **Automatic Cleanup**: On Linux, stopping the Streamlit server (Ctrl+C) kills the `paper_writing_cli.py` process [frontend/README.md:23-24]().
*   **Manual Cleanup**: If orphans remain, users are instructed to use `pkill -f paper_writing_cli.py` [frontend/README.md:27-31]().

Sources: [frontend/README.md:19-40]()

---

# Page: LaTeX Templates

# LaTeX Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/cvpr2025/template.tex](templates/cvpr2025/template.tex)
- [templates/iclr2025/template.tex](templates/iclr2025/template.tex)

</details>



The `templates/` directory serves as the blueprint repository for the PaperOrchestra pipeline. It contains standardized LaTeX environments that ensure generated papers adhere to the specific formatting, bibliography styles, and submission requirements of target academic venues. The pipeline dynamically selects a template based on user configuration and populates the predefined comment blocks with content generated by the various agents.

### Template Selection and Population

The pipeline identifies the target venue through the `--conference` CLI argument. Each template directory contains a `template.tex` file with standardized anchor comments (e.g., `%%%%%%%%% ABSTRACT %%%%%%%%%`) that the `SectionWritingAgent` uses to inject content.

#### Pipeline to Template Mapping

The following diagram illustrates how the `paper_writer.py` orchestration logic interacts with the template files to produce a final document.

**Template Population Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        IDE["idea.md"]
        EXP["experimental_log.md"]
    end

    subgraph "Code Entity Space"
        PW["paper_writer.py"]
        OA["OutlineAgent"]
        SWA["SectionWritingAgent"]
        TMP["templates/ (Directory)"]
    end

    IDE --> OA
    EXP --> OA
    OA -- "outline.json" --> SWA
    TMP -- "Reads template.tex" --> SWA
    SWA -- "Populates Sections" --> DRAFT["raw_draft_paper.tex"]

    style PW stroke-dasharray: 5 5
```
**Sources:** [templates/cvpr2025/template.tex:26-77](), [templates/iclr2025/template.tex:22-73]()

---

### Supported Templates

PaperOrchestra currently supports two major AI/Computer Vision conference templates. Each package includes the necessary `.sty` (style), `.bst` (bibliography), and `.tex` (preamble/main) files required for a successful LaTeX compilation.

| Venue | Directory | Style File | Bib Style |
| :--- | :--- | :--- | :--- |
| **CVPR 2025** | `templates/cvpr2025/` | `cvpr.sty` | `ieeenat_fullname.bst` |
| **ICLR 2025** | `templates/iclr2025/` | `iclr2025_conference.sty` | `iclr2025_conference.bst` |

#### 1. CVPR 2025 Template
The CVPR template is configured for a two-column, 10pt letterpaper format. It includes a specific `preamble.tex` for package imports and uses `ieeenat_fullname` for bibliography formatting.

*   **Key Files:** `template.tex`, `preamble.tex`, `cvpr.sty`.
*   **Structure:** Utilizes `\def\paperID` and `\def\confName` for submission tracking.
*   **Details:** For more information on anonymity rules and specific formatting, see [CVPR 2025 Template](#6.1).

**Sources:** [templates/cvpr2025/template.tex:1-15]()

#### 2. ICLR 2025 Template
The ICLR template follows a single-column format common to the International Conference on Learning Representations. It includes a specialized `math_commands.tex` file to provide a standard set of mathematical notations.

*   **Key Files:** `template.tex`, `iclr2025_conference.sty`, `math_commands.tex`.
*   **Structure:** Standardizes margins via `fancyhdr.sty` and `natbib.sty` wrappers.
*   **Details:** For details on mathematical notation and bibliography requirements, see [ICLR 2025 Template](#6.2).

**Sources:** [templates/iclr2025/template.tex:1-8]()

---

### Common Template Structure

While the visual formatting differs, both templates share a common logical structure to facilitate agent-based writing:

**Standardized Anchor Points**
```mermaid
graph LR
    subgraph "template.tex Structure"
        direction TB
        TITLE["\title{...}"]
        AUTH["\author{...}"]
        ABS["Abstract Block"]
        INTRO["Introduction Block"]
        REL["Related Work Block"]
        METH["Methodology Block"]
        EXP["Experiments Block"]
        CONC["Conclusion Block"]
        BIB["Bibliography Block"]
    end

    SWA["SectionWritingAgent"] -- "Injects text into" --> ABS
    SWA -- "Injects text into" --> INTRO
    SWA -- "Injects text into" --> REL
    SWA -- "Injects text into" --> METH
    SWA -- "Injects text into" --> EXP
    SWA -- "Injects text into" --> CONC
```

Each template also includes a `guidelines.md` file. This file is not part of the LaTeX compilation but is read by the `OutlineAgent` and `ContentRefinementAgent` to ensure the LLM understands constraints such as page limits and citation styles.

**Sources:** [templates/cvpr2025/template.tex:29-63](), [templates/iclr2025/template.tex:26-60]()

---

# Page: CVPR 2025 Template

# CVPR 2025 Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/cvpr2025/cvpr.sty](templates/cvpr2025/cvpr.sty)
- [templates/cvpr2025/guidelines.md](templates/cvpr2025/guidelines.md)
- [templates/cvpr2025/ieeenat_fullname.bst](templates/cvpr2025/ieeenat_fullname.bst)
- [templates/cvpr2025/preamble.tex](templates/cvpr2025/preamble.tex)
- [templates/cvpr2025/references.bib](templates/cvpr2025/references.bib)
- [templates/cvpr2025/template.tex](templates/cvpr2025/template.tex)

</details>



This page details the LaTeX infrastructure and configuration for the **CVPR 2025** conference template within the PaperOrchestra system. These assets are utilized by the `SectionWritingAgent` and `ContentRefinementAgent` to ensure that generated papers adhere to the specific formatting, anonymity, and stylistic requirements of the Computer Vision and Pattern Recognition (CVPR) conference.

### Template Architecture

The CVPR 2025 template is a modular LaTeX setup designed to be programmatically populated by the multi-agent pipeline. It relies on a primary `template.tex` file which acts as the structural skeleton, supported by style files and a custom bibliography engine.

#### Component Relationship Diagram

The following diagram illustrates how the various LaTeX files interact to form the final document.

**LaTeX Component Interaction**
```mermaid
graph TD
    subgraph "Core Template"
        T["template.tex"]
        P["preamble.tex"]
    end

    subgraph "Styling & Format"
        S["cvpr.sty"]
        G["guidelines.md"]
    end

    subgraph "Bibliography"
        B["references.bib"]
        BST["ieeenat_fullname.bst"]
    end

    T -- "\input{preamble}" --> P
    T -- "\usepackage{cvpr}" --> S
    T -- "\bibliographystyle" --> BST
    T -- "\bibliography" --> B
    G -. "Informs LLM Generation" .-> T
```
**Sources:** [templates/cvpr2025/template.tex:1-77](), [templates/cvpr2025/cvpr.sty:1-63]()

### Core Files and Implementation

#### 1. template.tex
This is the entry point for the LaTeX compilation. It defines the document class as a 10pt, two-column article on letter paper [templates/cvpr2025/template.tex:3](). It contains placeholder comments (e.g., `%%%%%%%%% ABSTRACT %%%%%%%%%`) that the `SectionWritingAgent` uses as anchors to inject generated content [templates/cvpr2025/template.tex:30-32]().

Key configuration variables include:
* `\paperID`: Defaulted to `12345678` for anonymous submission [templates/cvpr2025/template.tex:13]().
* `\confName` and `\confYear`: Set to `CVPR` and `2025` respectively [templates/cvpr2025/template.tex:14-15]().

#### 2. cvpr.sty
The style file handles the heavy lifting of conference-specific formatting. It implements three primary modes: `review`, `final`, and `rebuttal` [templates/cvpr2025/cvpr.sty:15-18](). 

* **Package Requirements:** It imports standard CVPR dependencies including `times`, `graphicx`, `amsmath`, `amssymb`, `booktabs`, and `natbib` [templates/cvpr2025/cvpr.sty:30-37]().
* **Warning Suppression:** It uses the `silence` package to suppress font shape warnings that frequently occur with the `times` package in LaTeX [templates/cvpr2025/cvpr.sty:40-43]().
* **Anonymity Support:** By default, it manages the visibility of author information and page numbers based on the `review` or `final` toggles [templates/cvpr2025/cvpr.sty:53-61]().

#### 3. preamble.tex
A lightweight file containing custom macros for annotations. It defines `\red`, `\todo`, and `\TODO` commands to highlight areas requiring human intervention or automated refinement [templates/cvpr2025/preamble.tex:4-6]().

#### 4. Bibliography System
* **references.bib:** Contains a comprehensive list of `@String` macros for common computer vision venues (e.g., `CVPR`, `ICCV`, `NeurIPS`) to ensure consistent citation formatting [templates/cvpr2025/references.bib:1-58]().
* **ieeenat_fullname.bst:** A customized BibTeX style based on `abbrvnat.bst` that supports author-year and numerical citations, specifically modified to print full author names as per IEEE requirements [templates/cvpr2025/ieeenat_fullname.bst:1-31]().

### Conference Guidelines (`guidelines.md`)

The `guidelines.md` file serves as a reference for the LLM agents to ensure compliance with official CVPR 2025 policies. The system prompts for the `OutlineAgent` and `SectionWritingAgent` incorporate these rules.

| Category | Requirement | Source |
| :--- | :--- | :--- |
| **Length** | Max 8 pages (excluding references). | [templates/cvpr2025/guidelines.md:17-19]() |
| **Anonymity** | Double-blind; no identifying info in text, links, or GitHub. | [templates/cvpr2025/guidelines.md:8-13]() |
| **Self-Citation** | Use third person (e.g., "Smith et al." not "We"). | [templates/cvpr2025/guidelines.md:14]() |
| **Formatting** | Two-column, 10pt Times, fully justified. | [templates/cvpr2025/guidelines.md:40-59]() |
| **Math** | All sections and displayed equations must be numbered. | [templates/cvpr2025/guidelines.md:23-25]() |
| **References** | Use `\cref` for cross-referencing figures/tables/sections. | [templates/cvpr2025/guidelines.md:81-87]() |

### Data Flow to Code Entities

The template files are consumed by the pipeline to transform research ideas into a formatted PDF. The following diagram bridges the template assets to the Python classes that utilize them.

**Template Usage in Agent Logic**
```mermaid
graph LR
    subgraph "templates/cvpr2025/"
        G["guidelines.md"]
        T["template.tex"]
        S["cvpr.sty"]
    end

    subgraph "Core Pipeline"
        OA["OutlineAgent"]
        SWA["SectionWritingAgent"]
        CRA["ContentRefinementAgent"]
    end

    G -- "System Prompt Context" --> OA
    T -- "Anchor for Injection" --> SWA
    S -- "Formatting Constraint" --> CRA
    
    SWA -- "Produces" --> RDP["raw_draft_paper.tex"]
    CRA -- "Compiles" --> PDF["final_paper.pdf"]
```
**Sources:** [templates/cvpr2025/template.tex:30-63](), [templates/cvpr2025/guidelines.md:1-165]()

### Implementation Details for Agents

* **Outline Generation:** The `OutlineAgent` reads `guidelines.md` to determine the appropriate section structure (e.g., ensuring a "Related Work" section is included as required by standard CVPR formats) [templates/cvpr2025/template.tex:41-45]().
* **Content Injection:** The `SectionWritingAgent` identifies the `%%%%%%%%%` comment blocks in `template.tex` to place the generated LaTeX code for the Abstract, Introduction, Methodology, Experiments, and Conclusion [templates/cvpr2025/template.tex:30-63]().
* **Styling Enforcement:** The `ContentRefinementAgent` ensures that the `\usepackage{cvpr}` command is present and correctly configured with the `review` option during the iterative refinement phase to facilitate proper line numbering for reviewers [templates/cvpr2025/cvpr.sty:59]().

**Sources:**
* `templates/cvpr2025/cvpr.sty`
* `templates/cvpr2025/guidelines.md`
* `templates/cvpr2025/ieeenat_fullname.bst`
* `templates/cvpr2025/preamble.tex`
* `templates/cvpr2025/references.bib`
* `templates/cvpr2025/template.tex`

---

# Page: ICLR 2025 Template

# ICLR 2025 Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/iclr2025/fancyhdr.sty](templates/iclr2025/fancyhdr.sty)
- [templates/iclr2025/guidelines.md](templates/iclr2025/guidelines.md)
- [templates/iclr2025/iclr2025_conference.bst](templates/iclr2025/iclr2025_conference.bst)
- [templates/iclr2025/iclr2025_conference.sty](templates/iclr2025/iclr2025_conference.sty)
- [templates/iclr2025/math_commands.tex](templates/iclr2025/math_commands.tex)
- [templates/iclr2025/natbib.sty](templates/iclr2025/natbib.sty)
- [templates/iclr2025/references.bib](templates/iclr2025/references.bib)
- [templates/iclr2025/template.tex](templates/iclr2025/template.tex)

</details>



The `templates/iclr2025/` directory provides the structural and stylistic foundation for papers targeting the International Conference on Learning Representations (ICLR) 2025. This package ensures that the `SectionWritingAgent` and `ContentRefinementAgent` produce LaTeX source code that adheres strictly to ICLR's double-blind review requirements and formatting standards.

## Template Components

The template is composed of standard LaTeX style files, a specialized bibliography style, and a base document that defines the injection points for the PaperOrchestra agents.

### Core Files
| File | Role | Key Functionality |
| :--- | :--- | :--- |
| `template.tex` | Base Skeleton | Contains markers like `%%%%%%%%% INTRODUCTION %%%%%%%%%` for agent-driven content injection [templates/iclr2025/template.tex:34-36](). |
| `iclr2025_conference.sty` | Style Definitions | Sets page dimensions (5.5" x 9" text area), font sizes, and anonymity logic [templates/iclr2025/iclr2025_conference.sty:34-52](). |
| `iclr2025_conference.bst` | BibTeX Style | Implements author-year citation formatting (e.g., "Gomu et al., 2024") [templates/iclr2025/iclr2025_conference.bst:23-32](). |
| `math_commands.tex` | Math Macros | Standardized notation for deep learning (vectors, matrices, sets) [templates/iclr2025/math_commands.tex:1-5](). |
| `guidelines.md` | Agent Instructions | Technical constraints (page limits, margin sizes) passed to LLMs during drafting [templates/iclr2025/guidelines.md:1-25](). |

**Sources:** [templates/iclr2025/template.tex:1-73](), [templates/iclr2025/iclr2025_conference.sty:1-123](), [templates/iclr2025/guidelines.md:1-40]()

---

## Technical Implementation Details

### Anonymity Logic
The `iclr2025_conference.sty` file manages the double-blind review process through the `\ificlrfinal` flag.
*   **Review Mode:** If `\iclrfinalcopy` is not called, the header defaults to "Under review as a conference paper at ICLR 2025" and author information is replaced with "Anonymous authors" [templates/iclr2025/iclr2025_conference.sty:87-101]().
*   **Placeholder Data:** The pipeline is instructed to use "Ambitious AI Researcher" and "AI Research Institute" as default placeholders [templates/iclr2025/guidelines.md:109-110]().

### Math Notation System
The `math_commands.tex` file provides a comprehensive set of macros based on the Deep Learning Book notation. This ensures consistency across agents when generating methodologies.
*   **Random Variables:** Rendered in Roman font (e.g., `\ra` for $\textnormal{a}$) [templates/iclr2025/math_commands.tex:70-95]().
*   **Vectors/Matrices:** Bold italic for deterministic (e.g., `\vx`, `\mA`) and bold roman for random (e.g., `\rvx`, `\rmA`) [templates/iclr2025/math_commands.tex:156-241]().
*   **References:** Specialized commands like `\figref`, `\secref`, and `\eqref` ensure lowercase cross-referencing as per ICLR house style [templates/iclr2025/math_commands.tex:20-57]().

**Sources:** [templates/iclr2025/iclr2025_conference.sty:29-32](), [templates/iclr2025/math_commands.tex:70-241](), [templates/iclr2025/guidelines.md:92-97]()

---

## Data Flow: From Template to PDF

The following diagram illustrates how the `SectionWritingAgent` utilizes the template files to transform natural language ideas into formatted LaTeX.

### Template Content Injection Flow
"Natural Language Space" (User Input) -> "Code Entity Space" (LaTeX Generation)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["idea.md / experimental_log.md"]
        B["guidelines.md (Formatting Rules)"]
    end

    subgraph "Code Entity Space"
        C["SectionWritingAgent"]
        D["template.tex (Skeleton)"]
        E["math_commands.tex (Macros)"]
        F["iclr2025_conference.sty (Layout)"]
        G["raw_draft_paper.tex (Output)"]
    end

    A --> C
    B --> C
    D -- "Provides Sections" --> C
    E -- "Provides Symbols" --> C
    C -- "Injects Content into" --> G
    F -- "Applied during pdflatex" --> G
```
**Sources:** [templates/iclr2025/template.tex:22-65](), [templates/iclr2025/guidelines.md:5-15]()

---

## Citation and Bibliography Handling

ICLR 2025 uses the `natbib` package for author-year citations. The configuration is handled in `iclr2025_conference.sty` and `iclr2025_conference.bst`.

### Citation Styles
*   **Narrative:** `\citet{key}` results in "Author (Year)" [templates/iclr2025/guidelines.md:49]().
*   **Parenthetical:** `\citep{key}` results in "(Author, Year)" [templates/iclr2025/guidelines.md:50]().
*   **Styling:** The `\setcitestyle` command in the `.sty` file enforces round parentheses and specific separators [templates/iclr2025/iclr2025_conference.sty:23]().

### Bibliography Structure
The system starts with a `references.bib` containing sample entries (e.g., Goodfellow et al., Hinton et al.) which the `LiteratureReviewAgent` expands during the Discovery phase [templates/iclr2025/references.bib:1-24]().

### Bibliography Logic Flow
```mermaid
graph LR
    subgraph "Logic Entities"
        H["natbib.sty"]
        I["iclr2025_conference.bst"]
        J["references.bib"]
    end

    subgraph "Rendered Output"
        K["(Bengio & LeCun, 2007)"]
        L["Hinton et al. (2006)"]
    end

    J -- "Raw Data" --> I
    I -- "Formatting Rules" --> H
    H -- "\citep{Bengio+chapter2007}" --> K
    H -- "\citet{Hinton06}" --> L
```
**Sources:** [templates/iclr2025/iclr2025_conference.sty:20-23](), [templates/iclr2025/natbib.sty:55-65](), [templates/iclr2025/references.bib:1-24]()

---

## Formatting Constraints

The `guidelines.md` file serves as a prompt-augmentation source for agents to ensure the following constraints are met:
*   **Page Limit:** Strict 10-page limit for the main text [templates/iclr2025/guidelines.md:23]().
*   **Abstract:** Must be a single paragraph, centered small-caps title, indented margins [templates/iclr2025/guidelines.md:29-33]().
*   **Paragraphs:** No indentation, separated by 1/2 line space [templates/iclr2025/guidelines.md:39]().
*   **Figures/Tables:** Figures require captions **after** the content; Tables require captions **before** [templates/iclr2025/guidelines.md:60-62]().
*   **Asset Pathing:** All figures must be prefixed with `figures/` for the compilation pipeline to resolve paths correctly [templates/iclr2025/guidelines.md:108]().

**Sources:** [templates/iclr2025/guidelines.md:23-108](), [templates/iclr2025/iclr2025_conference.sty:132-137]()

---

# Page: Contributing & Governance

# Contributing & Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page outlines the requirements and processes for participating in the PaperOrchestra project. It covers the legal framework (Apache 2.0), community standards, and the technical workflow for submitting improvements to the multi-agent paper-writing pipeline.

## Contribution Overview

PaperOrchestra welcomes external contributions ranging from bug fixes in the `llm_backend_utils.py` [utils/llm_backend_utils.py:1-20]() to new agent implementations or improvements to the automated evaluation suites. Before submitting code, all contributors must adhere to Google's legal and community standards.

### Contributor Requirements
1.  **Contributor License Agreement (CLA):** All submissions must be accompanied by a signed CLA to grant the project permission to redistribute the work [CONTRIBUTING.md:7-13]().
2.  **Community Guidelines:** The project follows Google's Open Source Community Guidelines to ensure a productive environment [CONTRIBUTING.md:21-25]().
3.  **Code Review:** Every pull request, including those from internal project members, requires a formal review via GitHub [CONTRIBUTING.md:28-33]().

For a step-by-step guide on the PR process, see **[Contribution Workflow](#7.1)**.

**Sources:** [CONTRIBUTING.md:1-33]()

---

## Governance & Code of Conduct

The project is governed by a set of standards designed to foster an inclusive and harassment-free experience. The **Project Steward**, Yiwen Song, is responsible for addressing reported violations and maintaining these standards [CODE_OF_CONDUCT.md:72-78]().

### Project Standards
*   **Positive Behavior:** Using inclusive language, respecting differing viewpoints, and focusing on community benefits [CODE_OF_CONDUCT.md:14-22]().
*   **Unacceptable Behavior:** Harassment, derogatory comments, or publishing private information [CODE_OF_CONDUCT.md:23-32]().

### Legal Terms
PaperOrchestra is released under the **Apache License, Version 2.0**. This provides users with a perpetual, worldwide, non-exclusive license to use, modify, and distribute the work, subject to specific conditions such as retaining copyright notices [LICENSE:2-106]().

For details on reporting issues or specific license clauses, see **[Code of Conduct & License](#7.2)**.

**Sources:** [CODE_OF_CONDUCT.md:1-93](), [LICENSE:1-131]()

---

## Entity Mapping: Community to Code

The following diagrams illustrate how the governance and contribution entities interact with the codebase and the project's administrative structure.

### Contribution Flow & Validation
This diagram shows how a `Contribution` (as defined in the License) moves through the validation requirements before reaching the core library.

```mermaid
graph TD
    subgraph "Contributor Space"
        ["Contributor"] -- "submits" --> ["Contribution (PR)"]
    end

    subgraph "Validation Layer"
        ["Contribution (PR)"] -- "check" --> ["Google CLA"]
        ["Contribution (PR)"] -- "verify" --> ["Community Guidelines"]
    end

    subgraph "Codebase Integration"
        ["Google CLA"] -- "pass" --> ["Code Review"]
        ["Code Review"] -- "merge" --> ["paper-orchestra/core"]
    end

    ["paper-orchestra/core"] --> ["utils/"]
    ["paper-orchestra/core"] --> ["autoraters/"]
```
**Sources:** [CONTRIBUTING.md:7-33](), [LICENSE:49-65]()

### Governance & Conflict Resolution Structure
This diagram maps the roles defined in the `CODE_OF_CONDUCT.md` to the escalation path for project governance.

```mermaid
graph TD
    subgraph "Project Leadership"
        ["Project Steward (Yiwen Song)"]
    end

    subgraph "Support Committees"
        ["Open Source Programs Office"]
        ["Google Open Source Strategy Team"]
    end

    subgraph "Reporting Path"
        ["Participant"] -- "Report Violation" --> ["Project Steward (Yiwen Song)"]
        ["Project Steward (Yiwen Song)"] -- "Consults" --> ["Open Source Programs Office"]
        ["Project Steward (Yiwen Song)"] -- "Consults" --> ["Google Open Source Strategy Team"]
        ["Participant"] -- "Alternative Contact" --> ["opensource@google.com"]
    end
```
**Sources:** [CODE_OF_CONDUCT.md:72-79]()

---

## Sub-Pages
*   **[Contribution Workflow](#7.1)** — Detailed guide for external contributors: signing the Google CLA, submitting pull requests, code review requirements, and community guidelines.
*   **[Code of Conduct & License](#7.2)** — PaperOrchestra's Code of Conduct (Contributor Covenant 1.4), the Project Steward contact information, escalation paths, and the Apache 2.0 license terms.

---

# Page: Contribution Workflow

# Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides a technical guide for external developers and researchers who wish to contribute to the **PaperOrchestra** codebase. As a Google Research project, we follow specific protocols for legal agreements, code quality, and community standards.

## Legal Requirements: The Google CLA

Before any code can be merged into the repository, contributors must have a valid **Contributor License Agreement (CLA)** on file. This agreement protects both the contributor and the project by clarifying the intellectual property rights associated with the contribution.

*   **Individual CLA:** For contributors working on the project in their personal capacity.
*   **Corporate CLA:** For contributors whose work is owned by their employer.

You can verify your status or sign a new agreement at [cla.developers.google.com](https://cla.developers.google.com/about). If you have previously signed a Google CLA for another project, you likely do not need to sign it again `[CONTRIBUTING.md:15-19]()`.

## Development and Submission Process

We utilize a standard GitHub-based workflow centered around Pull Requests (PRs). All submissions, including those from core maintainers, must undergo a formal code review process `[CONTRIBUTING.md:30-31]()`.

### Submission Pipeline

The following diagram illustrates the flow from a local environment to the main branch of PaperOrchestra.

**Contribution Data Flow**

```mermaid
graph TD
    subgraph "Contributor Environment"
        A["Fork Repository"] --> B["Local Clone"]
        B --> C["Feature Branch"]
        C --> D["Local Development & Testing"]
    end

    subgraph "GitHub Interface"
        D --> E["Push to Fork"]
        E --> F["Create Pull Request"]
        F --> G{"CLA Check"}
        G -- "Not Signed" --> H["Sign CLA at cla.developers.google.com"]
        H --> G
        G -- "Signed" --> I["Automated CI & Peer Review"]
    end

    subgraph "Review & Merge"
        I -- "Request Changes" --> D
        I -- "Approved" --> J["Merge to main branch"]
    end
```

Sources: `[CONTRIBUTING.md:9-13]()`, `[CONTRIBUTING.md:30-33]()`

## Code Review Requirements

The review process focuses on ensuring the stability of the multi-agent pipeline and the accuracy of the LaTeX generation logic. When submitting a PR, ensure the following:

1.  **Agent Integrity:** Changes to core agents (e.g., `OutlineAgent`, `HybridLiteratureAgent`, `PlottingAgent`) must not break the sequential data flow (e.g., the hand-off of `outline.json` or `citation_map.json`).
2.  **Template Compatibility:** Modifications to the LaTeX generation logic must be verified against both supported templates: `templates/cvpr2025/` and `templates/iclr2025/`.
3.  **LLM Backend Abstraction:** New features should utilize the unified interface in `utils/llm_backend_utils.py` rather than implementing raw API calls to ensure compatibility across Gemini and OpenAI models.
4.  **Evaluation:** If modifying the scoring logic, ensure the `autoraters/` (AgentReview, Citation F1, etc.) are updated to reflect the new criteria.

### Review Status Mapping

| Status | Code Entity / Action | Requirement |
| :--- | :--- | :--- |
| **Pending** | `Pull Request` | Initial submission created. |
| **CLA Verified** | `cla-bot` | Verification against Google's CLA database. |
| **In Review** | `GitHub Reviewers` | Manual inspection of code and prompts. |
| **Approved** | `LGTM (Looks Good To Me)` | Ready for squash-and-merge. |

Sources: `[CONTRIBUTING.md:28-33]()`

## Community Guidelines

PaperOrchestra adheres to **Google's Open Source Community Guidelines**. We are committed to providing a welcoming and harassment-free environment for all contributors.

*   **Conduct:** Respectful communication is required in all PR comments, issue reports, and discussions.
*   **Standards:** Follow the Contributor Covenant standards for professional behavior.

For more details on enforcement and reporting, refer to the project's [Code of Conduct & License](7.2) page.

**Community and Code Mapping**

```mermaid
graph LR
    subgraph "Social Space"
        User["Contributor"]
        Guidelines["Google Open Source Community Guidelines"]
    end

    subgraph "Code Governance"
        CLA["Contributor License Agreement"]
        PR["GitHub Pull Request"]
        Review["Code Review Process"]
    end

    User -->|Follows| Guidelines
    User -->|Signs| CLA
    User -->|Submits| PR
    PR -->|Requires| Review
    Review -->|Enforces| Guidelines
```

Sources: `[CONTRIBUTING.md:21-24]()`, `[CONTRIBUTING.md:30-31]()`

---

# Page: Code of Conduct & License

# Code of Conduct & License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)

</details>



This page outlines the social and legal framework governing the PaperOrchestra project. It covers the Contributor Covenant standards for community interaction, the specific escalation paths for conduct violations, and the Apache 2.0 license terms that dictate how the software can be used, modified, and redistributed.

## 1. Code of Conduct

PaperOrchestra adopts the **Contributor Covenant, version 1.4**, to ensure a welcoming and harassment-free environment for all participants [CODE_OF_CONDUCT.md:91-93]().

### 1.1 Standards of Behavior
Contributors and maintainers are expected to uphold a positive environment by using inclusive language, respecting diverse viewpoints, and focusing on the community's best interests [CODE_OF_CONDUCT.md:14-21]().

**Unacceptable behaviors include:**
*   Sexualized language or unwelcome sexual attention [CODE_OF_CONDUCT.md:25-26]().
*   Trolling, insulting comments, or personal/political attacks [CODE_OF_CONDUCT.md:27]().
*   Public or private harassment [CODE_OF_CONDUCT.md:28]().
*   Doxing (publishing private information without permission) [CODE_OF_CONDUCT.md:29-30]().

### 1.2 Enforcement and Scope
Project maintainers have the authority to remove or reject contributions (code, wiki edits, or comments) that do not align with these standards [CODE_OF_CONDUCT.md:40-42](). This code applies both within project spaces (e.g., GitHub) and in public spaces when an individual represents PaperOrchestra [CODE_OF_CONDUCT.md:48-53]().

### 1.3 Conflict Resolution & Reporting
While healthy debate is encouraged, disrespectful behavior is not tolerated [CODE_OF_CONDUCT.md:61-63](). 

**Escalation Path:**
1.  **Direct Resolution:** If safe, address the behavior directly with the individuals involved [CODE_OF_CONDUCT.md:65-67]().
2.  **Project Steward:** Report threatening or harassing behavior to **Yiwen Song (yiwensong@google.com)** [CODE_OF_CONDUCT.md:72-73]().
3.  **Alternative Contact:** If uncomfortable contacting the Steward, email **opensource@google.com** [CODE_OF_CONDUCT.md:77-78]().

**Governance Entity Relationship**
The following diagram maps the organizational entities responsible for conduct enforcement.

**Conduct Enforcement Entities**
```mermaid
graph TD
    subgraph "Governance Space"
        PS["Project Steward (Yiwen Song)"]
        OSPO["Open Source Programs Office"]
        GOS["Google Open Source Strategy Team"]
        COM["Conduct Committee"]
    end

    subgraph "Contributor Space"
        CONTRIB["Contributor/User"]
        REP["Reported Incident"]
    end

    CONTRIB -- "Submits report to" --> PS
    PS -- "Collaborates with" --> COM
    COM -- "Consists of" --> OSPO
    COM -- "Consists of" --> GOS
    PS -- "Investigates" --> REP
    PS -- "Notifies (omitting reporter identity)" --> CONTRIB
```
**Sources:** [CODE_OF_CONDUCT.md:72-87]()

---

## 2. License

PaperOrchestra is released under the **Apache License, Version 2.0** (January 2004) [LICENSE:2-3](). This is a permissive free software license that allows users to use the software for any purpose, to distribute it, to modify it, and to distribute modified versions of the software under the terms of the license, without concern for royalties.

### 2.1 Key Permissions and Conditions
The license grants several rights while imposing specific requirements for redistribution.

| Feature | Description | Source |
| :--- | :--- | :--- |
| **Copyright Grant** | Perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable license to reproduce and distribute. | [LICENSE:67-72]() |
| **Patent Grant** | Grants rights to patent claims necessarily infringed by the contribution. | [LICENSE:74-82]() |
| **Redistribution** | Allowed in Source or Object form, provided the License and notices are included. | [LICENSE:90-93]() |
| **Modification Notices** | Modified files must carry prominent notices stating that changes were made. | [LICENSE:98-99]() |
| **Attribution** | Must retain all copyright, patent, and trademark notices in the Source form. | [LICENSE:101-105]() |

### 2.2 Patent Retaliation
The patent license terminates automatically if the user institutes patent litigation against any entity alleging that the Work constitutes direct or contributory patent infringement [LICENSE:82-88]().

### 2.3 Legal Entity Mapping
This diagram bridges the legal definitions in the license to the entities involved in the codebase lifecycle.

**Legal Entity & Contribution Flow**
```mermaid
graph LR
    subgraph "Source Space"
        WORK["'Work' (Source/Object Code)"]
        CONTRIB["'Contribution' (Modifications/Additions)"]
        DERIV["'Derivative Works'"]
    end

    subgraph "Entity Space"
        LICENSOR["'Licensor' (Copyright Owner)"]
        CONTRIBUTOR["'Contributor' (Licensor + Submitter)"]
        YOU["'You' (Legal Entity/User)"]
    end

    LICENSOR -- "Grants License to" --> YOU
    YOU -- "Submits" --> CONTRIB
    CONTRIB -- "Incorporated into" --> WORK
    CONTRIBUTOR -- "Authorizes" --> CONTRIB
    WORK -- "Basis for" --> DERIV
    YOU -- "Must provide License to" --> DERIV
```
**Sources:** [LICENSE:8-65](), [LICENSE:90-97]()

---

## 3. Summary of Project Governance

| Role | Responsibility | Code Entity/Contact |
| :--- | :--- | :--- |
| **Project Steward** | Primary contact for conduct reports and community health. | `Yiwen Song` [CODE_OF_CONDUCT.md:72]() |
| **Contributor** | Individuals submitting code or documentation. | Defined in [LICENSE:63-65]() |
| **Legal Entity** | The union of acting entities under common control. | Defined in [LICENSE:16-22]() |

**Sources:** [CODE_OF_CONDUCT.md:72-74](), [LICENSE:16-22](), [LICENSE:63-65]()

---

# Page: Glossary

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