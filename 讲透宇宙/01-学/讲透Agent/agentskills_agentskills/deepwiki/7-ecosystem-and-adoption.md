<!-- source: DeepWiki mcp.deepwiki.com · repo agentskills/agentskills · page 7 Ecosystem and Adoption · fetched 2026-11-13 -->

# Ecosystem and Adoption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/home.mdx](docs/home.mdx)
- [docs/images/logos/zeroclaw/zeroclaw-logo-dark.png](docs/images/logos/zeroclaw/zeroclaw-logo-dark.png)
- [docs/images/logos/zeroclaw/zeroclaw-logo-light.png](docs/images/logos/zeroclaw/zeroclaw-logo-light.png)
- [docs/snippets/LogoCarousel.jsx](docs/snippets/LogoCarousel.jsx)
- [docs/snippets/clients.jsx](docs/snippets/clients.jsx)
- [docs/style.css](docs/style.css)

</details>



## Purpose and Scope

This document provides an overview of the Agent Skills ecosystem, showcasing adoption across 27+ platforms including IDEs, CLIs, and AI agents. It details the value proposition of the open standard and the technical implementation of the ecosystem showcase. For a full catalog of integrated tools, see [Compatible Platforms and Tools](#7.1). For stakeholder benefits, see [Value Propositions](#7.2). For governance and contribution models, see [Open Standard and Governance](#7.3).

## Ecosystem Overview

Agent Skills has achieved broad adoption across the AI development landscape. The ecosystem is categorized into primary segments: IDEs (e.g., VS Code, Cursor), CLI tools (e.g., Claude Code, Gemini CLI), AI Platforms (e.g., OpenHands, Letta), and Development Tools (e.g., GitHub Copilot). 

The ecosystem is technically represented in the codebase through a shared data structure in `docs/snippets/clients.jsx` [docs/snippets/clients.jsx:8-143](), which powers both the animated `LogoCarousel` [docs/snippets/LogoCarousel.jsx:5-49]() on the homepage and the interactive `ClientShowcase` component.

**Sources:** [docs/snippets/clients.jsx:8-143](), [docs/home.mdx:7-49](), [docs/snippets/LogoCarousel.jsx:5-49]()

## Ecosystem Architecture: From Spec to Implementation

The following diagram illustrates how the `SKILL.md` specification bridges the gap between the "Natural Language Space" (instructions) and the "Code Entity Space" (tools and scripts) across various platforms.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        SKILL_MD["SKILL.md Specification"]
        PROMPT["System Prompt Injection"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (Agent Skills Core)"]
        REF_LIB["skills-ref Library"]
        VALIDATOR["validate() function"]
        PARSER["read_properties() function"]
        PROPERTIES["SkillProperties Class"]
    end

    subgraph "CompatiblePlatforms"["Compatible Platforms (Adoption)"]
        CLAUDE_CODE["'Claude Code'"]
        VS_CODE["'VS Code'"]
        OPEN_HANDS["'OpenHands'"]
        GEMINI_CLI["'Gemini CLI'"]
    end

    SKILL_MD --> PARSER
    PARSER --> PROPERTIES
    PROPERTIES --> VALIDATOR
    VALIDATOR --> REF_LIB
    
    REF_LIB --> PROMPT
    PROMPT --> CLAUDE_CODE
    PROMPT --> VS_CODE
    PROMPT --> OPEN_HANDS
    PROMPT --> GEMINI_CLI
```

**Sources:** [docs/snippets/clients.jsx:18-132](), [docs/home.mdx:10-25]()

## Client Showcase Implementation

The ecosystem is visualized using the `ClientShowcase` and `LogoCarousel` React components. These components manage a list of compatible partners and provide a UI for discovery.

### Technical Data Structure
Each client in the ecosystem is defined by a standard schema in the `clients` array [docs/snippets/clients.jsx:8-143]():
- `name`: Display name of the tool (e.g., "Junie", "ZeroClaw") [docs/snippets/clients.jsx:10-18]().
- `description`: High-level value proposition [docs/snippets/clients.jsx:11-19]().
- `lightSrc` / `darkSrc`: Theme-aware logo paths [docs/snippets/clients.jsx:13-14]().
- `instructionsUrl`: Link to platform-specific setup [docs/snippets/clients.jsx:15-23]().
- `sourceCodeUrl`: Link to open-source implementations (optional) [docs/snippets/clients.jsx:24-33]().

### Component Logic
The `LogoCarousel` component [docs/snippets/LogoCarousel.jsx:5-49]() manages display states, including a "fairness" shuffle using the Fisher-Yates algorithm [docs/snippets/LogoCarousel.jsx:10-17]() to ensure all partners get equal visibility. It uses a CSS animation `logo-scroll` defined in the site's styling [docs/style.css:100-103]() to create a continuous loop.

```mermaid
sequenceDiagram
    participant UI as "LogoCarousel.jsx"
    participant Effect as "useEffect"
    participant Data as "clients.jsx"
    participant Algo as "Fisher-Yates Shuffle"

    UI->>Data: "Import clients array"
    UI->>Effect: "Mount component"
    Effect->>Algo: "Execute shuffle(clients)"
    Algo-->>Effect: "Return randomized array"
    Effect->>UI: "setShuffled(copy)"
    UI->>UI: "Render doubled track for infinite loop"
```

**Sources:** [docs/snippets/clients.jsx:8-143](), [docs/snippets/LogoCarousel.jsx:5-49](), [docs/style.css:87-108]()

## Platform Distribution

The ecosystem currently tracks over 27 integrations. Key highlights include:

| Category | Key Code Entities / Platforms | Primary Integration Path |
| :--- | :--- | :--- |
| **IDEs** | `VS Code`, `Cursor`, `Junie`, `Trae` | Filesystem-based discovery |
| **CLIs** | `Claude Code`, `Gemini CLI`, `Goose`, `Autohand` | Terminal environment / Bash |
| **Platforms** | `OpenHands`, `Letta`, `Mux`, `ZeroClaw` | Tool-based / API integration |
| **Enterprise** | `GitHub Copilot`, `Databricks` | System prompt injection |

**Sources:** [docs/snippets/clients.jsx:8-143](), [docs/home.mdx:10-25]()

## Open Standard and Contribution

Agent Skills is maintained by Anthropic as an open standard [docs/home.mdx:53](). The ecosystem grows through community contributions, specifically via:

1.  **Ecosystem Listings**: Partners can submit PRs to `docs/snippets/clients.jsx` to be featured in the showcase [CONTRIBUTING.md:26-36]().
2.  **AI Disclosure Policy**: All contributions assisted by AI (e.g., `Claude Code`, `ChatGPT`) must be disclosed in the PR [CONTRIBUTING.md:78-86]().
3.  **Governance**: Proposals for spec changes are handled via GitHub Discussions to ensure community alignment before implementation [CONTRIBUTING.md:15-21]().

**Sources:** [CONTRIBUTING.md:1-115](), [docs/snippets/clients.jsx:1-7](), [docs/home.mdx:51-56]()

## Value Proposition Summary

The Agent Skills ecosystem provides a "build once, run anywhere" model for agentic capabilities [docs/home.mdx:31]().
- **For Authors**: Portability across 27+ platforms.
- **For Developers**: Access to a library of pre-validated expert knowledge [docs/home.mdx:29]().
- **For Platforms**: A standardized way to allow users to extend agent capabilities without custom tool development [docs/home.mdx:12]().

For more details, see [Value Propositions](#7.2).

**Sources:** [docs/home.mdx:10-32](), [CONTRIBUTING.md:44-49]()

---

