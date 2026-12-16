<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3.8-Flash-Next · page 5 Citation, License, and Community · fetched 2026-11-18 -->

# Citation, License, and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides the necessary information for referencing the Qwen3.8-Flash-Next project in academic work, understanding the legal framework governing its use, and engaging with the official community channels. Qwen3.8-Flash-Next is released as a community preview of the Qwen4 architecture, featuring a multimodal Mixture-of-Experts (MoE) design with 125B main parameters [README.md:17-19](), [README.md:33-33]().

## How to Cite

When referencing Qwen3.8-Flash-Next in research or technical publications, two primary citations are provided. These cover both the architectural design principles and the specific release of the Flash-Next model.

*   **Architectural Design**: Use the `qwen2026design` entry for work discussing the Hybrid Gated DeltaNet (GDN) and Qwen Sparse Attention (QSA) architecture [README.md:28-28]().
*   **Model Release**: Use the `qwen3.8flashnext` entry when referring specifically to the 125B/6B MoE weights and their performance on coding and office tasks [README.md:33-34]().

For the full BibTeX entries and specific guidance on which citation to use for your work, see [How to Cite](#5.1).

**Sources:** [README.md:17-34]()

## License and Model Distribution

The Qwen3.8-Flash-Next weights and code are released under a specific license agreement designed to facilitate community examination of the new architectural pillars: Attention (GDN+QSA), Residual (Gated Residual), Embedding (N-gram), and Optimization (Muon) [README.md:21-26]().

### Distribution Channels
The model is officially distributed through two primary hubs:
1.  **Hugging Face Hub**: The standard repository for LLM frameworks [README.md:43-45]().
2.  **ModelScope**: Recommended for users with restricted access to Hugging Face, supporting direct environment variable integration for frameworks like SGLang and vLLM [README.md:46-49]().

For detailed usage terms and instructions on downloading weights via framework-specific variables (e.g., `VLLM_USE_MODELSCOPE=true`), see [License and Model Distribution](#5.2).

**Sources:** [README.md:41-50]()

## Community and Support

The Qwen team maintains active channels for real-time discussion, troubleshooting, and project updates. These platforms bridge the gap between the natural language requirements of the community and the technical implementation found in the repository.

### Contact Channels
*   **Discord**: For global community discussion and technical support [README.md:9-9]().
*   **WeChat (微信)**: Dedicated group for the Chinese developer community [README.md:8-8]().
*   **Official Sites**: Native experiences and hosted services are available via Qwen Studio and QwenCloud [README.md:5-7](), [README.md:65-67]().

### Information Mapping
The following diagrams illustrate the relationship between community-facing services and the underlying codebase entities.

**Service to Code Interface Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Community)"
        User["User / Developer"]
        QWork["QwenWork (Standard Mode)"]
        QCode["Qwen Code (Terminal Agent)"]
        QCloud["QwenCloud API"]
    end

    subgraph "Code Entity Space (System)"
        SGL["sglang serve"]
        VLLM["vllm serve"]
        RP["--reasoning-parser qwen3"]
        TCP["--tool-call-parser qwen3_coder"]
    end

    User -->|Accesses| QWork
    User -->|Interacts| QCode
    QCloud -->|OpenAI/Anthropic Compatible| SGL
    QCloud -->|OpenAI/Anthropic Compatible| VLLM
    SGL --> RP
    SGL --> TCP
    VLLM --> RP
    VLLM --> TCP
```
**Sources:** [README.md:5-11](), [README.md:61-72](), [README.md:109-122]()

**Model Access and Environment Configuration**
```mermaid
graph LR
    subgraph "External Hubs"
        HF["Hugging Face Hub"]
        MS["ModelScope"]
    end

    subgraph "Codebase Logic"
        ENV_MS_SGL["SGLANG_USE_MODELSCOPE"]
        ENV_MS_VLLM["VLLM_USE_MODELSCOPE"]
        HF_ID["Qwen/Qwen3.8-Flash-Next"]
    end

    MS -.->|Enabled by| ENV_MS_SGL
    MS -.->|Enabled by| ENV_MS_VLLM
    HF -.->|Referenced by| HF_ID
```
**Sources:** [README.md:43-49]()

---

