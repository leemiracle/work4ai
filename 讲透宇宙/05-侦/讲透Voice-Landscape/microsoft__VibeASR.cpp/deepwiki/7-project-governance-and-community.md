<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeASR.cpp · page 7 Project Governance and Community · fetched 2026-12-09 -->

# Project Governance and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)

</details>



The VibeASR.cpp project is managed as an open-source Microsoft project. This page provides a high-level overview of the policies governing community interaction, security reporting, and software licensing. It serves as a central hub for users and contributors to understand how to engage with the project and the legal frameworks protecting its distribution.

## Community and Support

The project relies on GitHub for all community interactions. Users are encouraged to utilize the standard issue tracking system for technical support, bug reports, and feature requests. As a Microsoft-sponsored project, it adheres to specific standards regarding professional conduct and community health.

For detailed information on how to engage with the developers and the expected standards of behavior, see [Contributing and Support](#7.1).

### Governance Workflow

The following diagram illustrates the relationship between the community and the project's governance documents:

**Community Interaction Flow**
```mermaid
graph TD
    User["Community User"]
    
    subgraph "Governance Framework"
        COC["CODE_OF_CONDUCT.md"]
        SEC["SECURITY.md"]
        SUP["SUPPORT.md"]
    end
    
    subgraph "Action Channels"
        GH_Issues["GitHub Issues"]
        MSRC["Microsoft Security Response Center"]
        Email["opencode@microsoft.com"]
    end

    User -->|General Help/Bugs| GH_Issues
    GH_Issues -.->|Guided by| SUP
    
    User -->|Vulnerability Report| MSRC
    MSRC -.->|Guided by| SEC
    
    User -->|Conduct Concerns| Email
    Email -.->|Guided by| COC
```

Sources: [SUPPORT.md:3-9](), [CODE_OF_CONDUCT.md:1-10](), [SECURITY.md:9-17]()

## Security Policy

Microsoft takes the security of VibeASR.cpp seriously. Security vulnerabilities should never be reported through public GitHub issues to prevent premature disclosure. Instead, the project follows the principle of Coordinated Vulnerability Disclosure (CVD) through established Microsoft channels.

For details on how to report a vulnerability and the information required for a report, see [Contributing and Support](#7.1).

Sources: [SECURITY.md:3-13](), [SECURITY.md:39-40]()

## Licensing

VibeASR.cpp is released under the **MIT License**, allowing for broad use, modification, and distribution. However, as the project integrates external components like `llama.cpp` and `dr_wav.h`, users must be aware of the collective licensing obligations.

For a full breakdown of the license text and third-party obligations, see [License](#7.2).

### Project Components and Licensing
| Component | Role | License |
| :--- | :--- | :--- |
| **VibeASR.cpp Core** | VAE Inference & Logic | MIT |
| **llama.cpp** | LM Backend Submodule | MIT |
| **dr_wav.h** | Audio Decoding | MIT / Public Domain |

**Legal and Attribution Mapping**
```mermaid
graph LR
    subgraph "Project Root"
        LICENSE["LICENSE (MIT)"]
    end

    subgraph "Third Party Dependencies"
        DRWAV["dr_wav.h (MIT/Unlicense)"]
        LLAMA["3rdparty/llama.cpp (MIT)"]
    end

    subgraph "Code Entities"
        VibeCore["src/vae.cpp"]
        VibeKernels["src/ggml-vae-i8_s-mad.cpp"]
    end

    LICENSE --> VibeCore
    LICENSE --> VibeKernels
    DRWAV --> VibeCore
    LLAMA --> VibeKernels
```

Sources: [LICENSE:1-21](), [SUPPORT.md:11-13]()

---

## Sub-pages

*   **[Contributing and Support](#7.1)**: Detailed procedures for GitHub Issues, the Microsoft Open Source Code of Conduct, and the MSRC security reporting process.
*   **[License](#7.2)**: The full MIT license text and information regarding third-party software included in the repository.

---

