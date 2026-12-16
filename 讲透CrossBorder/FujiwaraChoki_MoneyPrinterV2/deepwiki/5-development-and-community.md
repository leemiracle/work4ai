<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinterV2 · page 5 Development and Community · fetched 2026-11-17 -->

# Development and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive information for developers and contributors interested in participating in the MoneyPrinter V2 project. It covers the contribution workflow, community standards, development roadmap, and technical guidelines for extending the platform's automation capabilities.

For installation and setup instructions, see [Installation and Setup](#1.1). For detailed technical implementation guidance, see [Technical Reference](#4).

## Project Structure and Contribution Workflow

MoneyPrinter V2 follows a structured development process that emphasizes quality, collaboration, and maintainability. The project maintains clear separation between core orchestration logic and individual automation modules.

### Codebase Organization for Contributors

```mermaid
graph TD
    subgraph "Entry_Points"
        Main["src/main.py<br/>CLI Menu Loop"]
        Cron["src/cron.py<br/>Headless Runner"]
    end

    subgraph "Automation_Classes"
        YT["src/classes/YouTube.py"]
        TW["src/classes/Twitter.py"]
        AFM["src/classes/AFM.py"]
        OUT["src/classes/Outreach.py"]
        TTS["src/classes/Tts.py"]
    end

    subgraph "Shared_Logic"
        LLM["src/llm_provider.py<br/>generate_text()"]
        CONF["src/config.py<br/>Getter Functions"]
        CACHE["src/cache.py<br/>JSON Persistence"]
        UTIL["src/utils.py<br/>File/Process Helpers"]
    end

    Main --> YT & TW & AFM & OUT
    Cron --> Main
    YT & TW & AFM & OUT --> LLM
    YT & TW & AFM & OUT --> CACHE
    YT & TW & AFM & OUT --> CONF
    YT & TTS --> UTIL
```

**Sources:** [AGENTS.md:3-8](), [src/main.py:1-20]()

### Contribution Process Flow

```mermaid
flowchart TD
    subgraph "Issue_Management"
        CreateIssue["Create GitHub Issue<br/>label: enhancement/bug"]
        IssueReview["Issue Review<br/>by Maintainers"]
    end
    
    subgraph "Development_Workflow"
        CreateBranch["Create Feature Branch<br/>from main"]
        CodeDevelopment["Implement Logic<br/>in src/classes/"]
        Preflight["Run scripts/preflight_local.py"]
        SmokeTest["Smoke Test via src/main.py"]
    end
    
    subgraph "Pull_Request_Process"
        CreatePR["Create PR against main"]
        WIPLabel["Apply 'WIP' label if<br/>not ready for merge"]
        PRReview["Code Review & Merge"]
    end
    
    CreateIssue --> IssueReview
    IssueReview --> CreateBranch
    CreateBranch --> CodeDevelopment
    CodeDevelopment --> Preflight
    Preflight --> SmokeTest
    SmokeTest --> CreatePR
    CreatePR --> WIPLabel
    WIPLabel --> PRReview
```

**Sources:** [CONTRIBUTING.md:1-11](), [AGENTS.md:26-38]()

## Community Standards and Guidelines

The MoneyPrinter V2 community operates under a comprehensive set of standards designed to foster collaboration and maintain project quality. For full details, see [Contributing Guidelines](#5.1).

### Contribution Requirements

| Requirement | Description | Reference |
|-------------|-------------|-----------|
| **Target Branch** | All PRs must target the `main` branch | [CONTRIBUTING.md:5]() |
| **Issue Linkage** | Every PR must be associated with an existing issue | [CONTRIBUTING.md:6]() |
| **Documentation** | Clear title and detailed description required | [CONTRIBUTING.md:7]() |
| **Scope Limitation** | Only one feature or bug fix per PR | [CONTRIBUTING.md:8]() |
| **Work-in-Progress** | Use `WIP` label for incomplete submissions | [CONTRIBUTING.md:9]() |
| **AI Agent Guidelines** | Specific instructions for AI/LLM contributors (e.g., `CLAUDE.md`) | [AGENTS.md:1-41]() |

### Code of Conduct Framework

The project adheres to the Contributor Covenant v1.4 with specific adaptations for the automation context.

**Core Values:**
- **Trust & Respect:** Recognition of diverse perspectives and inclusive language [CODE_OF_CONDUCT.md:3-7]().
- **Collaboration:** Attempting collaboration before conflict and focusing on community benefit [CODE_OF_CONDUCT.md:14-17]().
- **Transparency:** Open decision-making and clear documentation of automated workflows [CODE_OF_CONDUCT.md:3]().

**Enforcement Mechanism:**
- Anonymous reporting through Discord community: `https://dsc.gg/fuji-community` [CODE_OF_CONDUCT.md:39]().
- Project maintainers have the right to remove non-aligned comments, commits, or contributions [CODE_OF_CONDUCT.md:34-36]().

**Sources:** [CODE_OF_CONDUCT.md:1-47](), [CONTRIBUTING.md:13-15]()

## Development Roadmap and Planned Features

The project maintains an active development roadmap focused on expanding automation capabilities across multiple monetization channels. For a detailed list of upcoming tasks, see [Development Roadmap](#5.2).

### Feature Implementation Standards

When implementing new features, contributors should follow the established module architecture:
1. **Target Python 3.12** as the project requirement [AGENTS.md:18]().
2. **Modular Logic:** Keep provider-specific code in `src/classes/` [AGENTS.md:23]().
3. **Coding Style:** Use `snake_case` for functions/variables and `PascalCase` for classes [AGENTS.md:20-21]().
4. **Configuration Support:** Utilize `src/config.py` for reading parameters from `config.json` [AGENTS.md:6]().
5. **Caching:** Persist state using `src/cache.py` [AGENTS.md:6]().

**Sources:** [AGENTS.md:18-25]()

## Getting Involved as a Contributor

### Technical Prerequisites

Contributors should be comfortable with:
- **Python 3.12** syntax and standard libraries [AGENTS.md:18]().
- **Selenium** for browser automation and profile management [AGENTS.md:23]().
- **Go** (Golang) for maintaining the Google Maps scraper in the Outreach module [AGENTS.md:8]().

### Development Environment Setup

1. **Bootstrap:** Run `bash scripts/setup_local.sh` to create the virtual environment and install dependencies [AGENTS.md:11]().
2. **Validation:** Run `python3 scripts/preflight_local.py` to ensure all services and configurations are ready [AGENTS.md:13]().
3. **Interactive Testing:** Launch the app via `python3 src/main.py` to test impacted flows [AGENTS.md:14]().

For more details on specific guidelines, see [Contributing Guidelines](#5.1), [Development Roadmap](#5.2), and [License and Legal](#5.3).

**Sources:** [AGENTS.md:10-15](), [CODE_OF_CONDUCT.md:39]()

---

