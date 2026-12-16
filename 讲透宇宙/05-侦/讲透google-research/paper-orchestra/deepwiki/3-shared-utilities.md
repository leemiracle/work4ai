<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/paper-orchestra · page 3 Shared Utilities · fetched 2026-11-24 -->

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

