<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M3 · page 3 Community & Feedback · fetched 2026-12-14 -->

# Community & Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)

</details>



The MiniMax-M3 project prioritizes structured feedback to iterate on its large-scale MoE architecture and native multimodal capabilities. This page serves as a high-level guide for engaging with the MiniMax team, reporting technical issues, and contributing to the model's roadmap. 

Engagement is categorized into formal GitHub issue tracking for technical regressions and community-led discussions for general support. To maintain high-quality signal for the engineering team, blank issues are disabled in the repository [.github/ISSUE_TEMPLATE/config.yml:1-1](), requiring all reports to follow predefined schemas.

### Feedback Ecosystem Overview

The following diagram illustrates how user feedback flows from the "Natural Language Space" (Community Channels) into the "Code Entity Space" (GitHub Workflows and Labels).

**Feedback Flow Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (Community)"
        WC["WeChat Community"]
        DC["Discord Community"]
        EM["model@minimax.io"]
    end

    subgraph "Code Entity Space (GitHub Infrastructure)"
        direction TB
        CFG[".github/ISSUE_TEMPLATE/config.yml"]
        T1["01-bug-report.yml"]
        T2["02-capability-request.yml"]
        T3["03-benchmark-gap.yml"]
        T4["04-deployment.yml"]
        
        L1["label: m2.7-feedback"]
        L2["label: m3-wishlist"]
        L3["label: deployment-issue"]
    end

    WC -.-> CFG
    DC -.-> CFG
    EM -.-> CFG
    
    CFG --> T1
    CFG --> T2
    CFG --> T3
    CFG --> T4

    T1 --> L1
    T2 --> L2
    T3 --> L2
    T4 --> L3
```
**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-12]()

---

### Bug Reporting & Deployment Issues
Technical issues are split between model regressions and environment-specific deployment failures. If you encounter a performance drop compared to previous versions (M2.7) or unexpected model behavior, use the `01-bug-report.yml` template. For issues specifically related to running the model on local hardware or within specific inference frameworks (SGLang, vLLM, etc.), use the `04-deployment.yml` workflow.

These reports are triaged using specific labels like `m2.7-feedback` to ensure the core model team can distinguish between software bugs and architectural regressions.

For details, see [Bug Reporting & Deployment Issues](#3.1).

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-1]()

---

### Capability Requests & Benchmark Gaps
MiniMax-M3 is continuously evolving. Users can influence the development roadmap by submitting:
*   **Capability Requests**: Suggestions for new model features or domain-specific improvements using `02-capability-request.yml`.
*   **Benchmark Gaps**: Reports identifying areas where M3 performance does not align with expected benchmarks or where evaluation datasets are missing, using `03-benchmark-gap.yml`.

These submissions are categorized under the `m3-wishlist` label to help the engineering team prioritize future training runs and fine-tuning stages.

For details, see [Capability Requests & Benchmark Gaps](#3.2).

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-1]()

---

### Community Channels & Contact
For discussions that do not fit into a structured bug report or feature request, MiniMax maintains several community-facing channels. These are the primary venues for general questions, troubleshooting, and networking with other developers.

**Community Channel Mapping**
| Channel | Purpose | Primary Language |
| :--- | :--- | :--- |
| **WeChat Community** | General discussion and FAQ | Chinese |
| **Discord Community** | Technical support and community projects | English |
| **Model Team Email** | Private feedback, partnerships, and evaluation requests | Any |

The repository configuration explicitly points users to these resources via `contact_links` to prevent the issue tracker from becoming a general discussion forum.

**Community-to-Code Interaction**
```mermaid
graph LR
    subgraph "External Channels"
        "WeChat"
        "Discord"
        "Email"
    end

    subgraph "Repository Policy"
        P1["blank_issues_enabled: false"]
        P2["contact_links"]
    end

    "WeChat" --> P2
    "Discord" --> P2
    "Email" --> P2
    P2 -- "Redirects Users" --> P1
```

For details, see [Community Channels & Contact](#3.3).

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-12]()

---

