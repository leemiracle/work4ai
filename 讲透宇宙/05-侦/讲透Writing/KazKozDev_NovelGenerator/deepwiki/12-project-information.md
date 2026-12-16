<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 12 Project Information · fetched 2026-11-12 -->

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/FUNDING.yml
- LICENSE
- README.md

</details>



This page provides project metadata, licensing terms, contribution guidelines, and sponsorship information for NovelGenerator. For technical architecture and development details, see [Development](#10). For installation and configuration, see [Getting Started](#2).

---

## Project Overview

NovelGenerator is an LLM-powered autonomous novel generation system that transforms brief story premises into complete, publication-quality manuscripts without human intervention during the generation process. The system orchestrates multiple specialized AI agents through a coordinated sequential architecture to produce coherent, multi-threaded narratives.

### System Architecture Overview

```mermaid
graph TB
    User["User"] -->|"Premise + Settings"| Frontend["React Frontend<br/>App.tsx"]
    Frontend --> BookGen["useBookGenerator Hook<br/>Generation Coordinator"]
    BookGen --> Pipeline["12-Phase State Machine<br/>GenerationStep enum"]
    
    Pipeline --> Planning["Planning Phase<br/>- Outline generation<br/>- Chapter planning"]
    Pipeline --> Generation["Generation Phase<br/>- Multi-agent coordination<br/>- Chapter writing"]
    Pipeline --> Refinement["Refinement Phase<br/>- editingAgent<br/>- finalEditingPass<br/>- professionalPolishAgent"]
    
    Generation --> AgentCoord["agentCoordinator<br/>Specialist orchestration"]
    AgentCoord --> Specialists["Sequential Agents<br/>Structure → Character → Scene → Synthesis"]
    
    Specialists --> GeminiSvc["geminiService<br/>API Gateway"]
    Refinement --> GeminiSvc
    GeminiSvc --> API["Google Gemini API"]
    
    BookGen --> Storage["localStorage<br/>State persistence"]
    BookGen --> Output["Final Output<br/>- EPUB/TXT export<br/>- Metadata JSON"]
```

Sources: [README.md:1-23]()

### Key Capabilities

| Feature | Implementation |
|---------|---------------|
| **Autonomous Generation** | 12-phase state machine ([src/hooks/useBookGenerator.ts]()) manages end-to-end process |
| **Multi-Agent Coordination** | Sequential specialist agents ([src/services/agents/agentCoordinator.ts]()) build on each other's outputs |
| **Narrative Coherence** | [src/services/coherenceManager.ts]() and [src/services/storyContextDB.ts]() track character states, plot threads, timelines |
| **Quality Refinement** | Multi-pass editing system ([editingAgent](), [finalEditingPass](), [professionalPolishAgent]()) |
| **Resumability** | Tri-modal state persistence (React state, useRef, localStorage) enables pause/resume |
| **Style Control** | [src/config/styleConfig.ts]() defines forbidden words, narrative voices, writing rules |

Sources: [README.md:11-18](), high-level diagrams

---

## License

NovelGenerator is distributed under the **Business Source License 1.1** (BSL 1.1), a source-available license that restricts production use until a change date, after which it converts to Apache License 2.0.

### License Timeline

```mermaid
gantt
    title NovelGenerator License Transition Timeline
    dateFormat YYYY-MM-DD
    section License Phases
    BSL 1.1 (Non-Production Only)    :active, bsl, 2024-01-01, 2029-01-01
    Apache 2.0 (Full Commercial)     :apache, 2029-01-01, 2034-01-01
    
    section Key Dates
    Initial Release                   :milestone, m1, 2024-01-01, 0d
    Change Date                       :milestone, m2, 2029-01-01, 0d
```

Sources: [LICENSE:1-62]()

### License Parameters

The following parameters define the licensing terms:

| Parameter | Value |
|-----------|-------|
| **Licensor** | Artem Kazakov Kozlov (KazKozDev) |
| **Licensed Work** | NovelGenerator — AI-powered Novel Generation System |
| **License Version** | Business Source License 1.1 |
| **Change Date** | January 1, 2029 |
| **Change License** | Apache License, Version 2.0 |

Sources: [LICENSE:6-15]()

### Usage Rights

```mermaid
graph LR
    subgraph "Non-Production Use (Until 2029-01-01)"
        NP1["Personal Projects"]
        NP2["Research"]
        NP3["Testing"]
        NP4["Education"]
        NP5["Internal Evaluation"]
    end
    
    subgraph "Permitted Actions"
        A1["Copy"]
        A2["Modify"]
        A3["Create Derivatives"]
        A4["Redistribute"]
    end
    
    subgraph "Restrictions"
        R1["❌ Revenue Generation"]
        R2["❌ Commercial Distribution"]
        R3["❌ External Service Offerings"]
    end
    
    NP1 --> A1
    NP2 --> A2
    NP3 --> A3
    NP4 --> A4
    
    A1 -.->|"Prohibited"| R1
    A2 -.->|"Prohibited"| R2
    A4 -.->|"Prohibited"| R3
```

Sources: [LICENSE:20-30]()

### Non-Production Use Definition

Per the license terms ([LICENSE:23-26]()):

**Non-production** means use that is **not** intended for or directed toward:
- Generating revenue
- Commercial distribution
- Offering services to external third parties

Permitted non-production uses include:
- Personal creative writing projects
- Academic research and experimentation
- Educational demonstrations
- Internal corporate evaluation (non-customer-facing)
- Testing and development of derivative systems

Sources: [LICENSE:20-26]()

### Production Use Requirements

To use NovelGenerator in production (revenue-generating, commercial, or service contexts), you must:

1. Obtain a separate commercial license from the Licensor (Artem Kazakov Kozlov)
2. Contact via GitHub: [@KazKozDev](https://github.com/KazKozDev)
3. Negotiate terms for production deployment

**After January 1, 2029**, the work automatically transitions to Apache License 2.0, granting unrestricted commercial use rights to all users.

Sources: [LICENSE:28-35]()

### Derivative Works

If you create derivative works of NovelGenerator for non-production purposes, you must include this notice ([LICENSE:37-42]()):

```
Derived from NovelGenerator under the Business Source License 1.1,
© Artem Kazakov Kozlov.
```

Derivative works inherit the same BSL 1.1 restrictions until the Change Date, unless you negotiate alternative terms with the Licensor.

Sources: [LICENSE:37-42]()

### Warranty and Liability

The license includes standard disclaimer clauses:

**No Warranty** ([LICENSE:44-48]()):
- Licensed Work provided "AS IS"
- No warranties of merchantability, fitness for purpose, or non-infringement

**Limitation of Liability** ([LICENSE:49-52]()):
- Licensor not liable for damages arising from use or inability to use the work

**Termination** ([LICENSE:54-56]()):
- Rights terminate immediately upon violation of license terms

Sources: [LICENSE:44-56]()

---

## Contributing

NovelGenerator welcomes contributions from the community. The project follows a standard open-source contribution model with specific considerations for the BSL 1.1 license.

### Contribution Workflow

```mermaid
graph TD
    Start["Contributor"] --> Fork["Fork Repository"]
    Fork --> Branch["Create Feature Branch"]
    Branch --> Develop["Develop Changes"]
    
    Develop --> Test["Test Locally"]
    Test --> Commit["Commit Changes"]
    Commit --> Push["Push to Fork"]
    
    Push --> PR["Open Pull Request"]
    PR --> Review["Code Review"]
    
    Review -->|"Changes Requested"| Develop
    Review -->|"Approved"| Merge["Merge to Main"]
    
    Merge --> Release["Included in Next Release"]
```

Sources: General open-source best practices

### Contribution Types

| Type | Description | Examples |
|------|-------------|----------|
| **Bug Fixes** | Resolve defects in existing functionality | Fix API retry logic, repair localStorage corruption |
| **Feature Enhancements** | Improve or extend current features | Add new narrative voice, improve coherence checks |
| **Documentation** | Improve code comments, README, or wiki | Add JSDoc comments, clarify architecture diagrams |
| **Testing** | Add or improve test coverage | Unit tests for agents, integration tests for pipeline |
| **Performance** | Optimize generation speed or memory usage | Reduce API calls, optimize context management |
| **New Agents** | Develop new specialist agents | Pacing agent, historical accuracy agent |

### Code Standards

All contributions should follow the existing codebase patterns:

**TypeScript Standards:**
- Strict type checking enabled ([tsconfig.json]())
- Define interfaces in [src/types/types.ts]() for shared data structures
- Use explicit return types for all functions
- Avoid `any` types; use proper type definitions

**React Patterns:**
- Functional components with hooks ([src/components/App.tsx]())
- Custom hooks in [src/hooks/]() directory
- State management via `useState` and `useRef`
- localStorage for persistence

**Service Layer:**
- All AI interactions through [src/services/geminiService.ts]()
- Agent implementations in [src/services/agents/]()
- Error handling with retry logic and fallbacks
- Logging for debugging and transparency

**Configuration:**
- Style rules in [src/config/styleConfig.ts]()
- Generation parameters in [src/config/generationParams.ts]()
- Constants in [src/utils/constants.ts]()

Sources: Codebase structure analysis

### Submission Guidelines

Before submitting a pull request:

1. **Test thoroughly** - Ensure changes don't break existing functionality
2. **Document changes** - Update relevant comments and README sections
3. **Follow style** - Match existing code formatting and structure
4. **Explain rationale** - Clearly describe why the change improves the system
5. **Consider license** - Ensure contribution is compatible with BSL 1.1

### Contact for Contributions

- **GitHub Issues**: Report bugs or request features at the [repository issues page](https://github.com/KazKozDev/NovelGenerator/issues)
- **Pull Requests**: Submit changes via GitHub pull requests
- **Discussions**: For architectural questions or major changes, open a discussion first

Sources: Standard open-source practices, [README.md:1-10]()

---

## Funding and Sponsorship

NovelGenerator is maintained by Artem Kazakov Kozlov (KazKozDev). The project accepts sponsorships through GitHub Sponsors to support continued development and maintenance.

### Sponsorship Tiers

```mermaid
graph TB
    subgraph "GitHub Sponsors"
        User["Individual Sponsors"]
        Corp["Corporate Sponsors"]
    end
    
    User --> Support["Project Support"]
    Corp --> Support
    
    Support --> Development["Continued Development<br/>- New features<br/>- Bug fixes<br/>- Documentation"]
    Support --> Maintenance["Infrastructure<br/>- API costs<br/>- Testing<br/>- Hosting"]
    Support --> Community["Community Support<br/>- Issue responses<br/>- PR reviews<br/>- Educational content"]
    
    Development --> Releases["Regular Releases"]
    Maintenance --> Releases
    Community --> Releases
```

Sources: [.github/FUNDING.yml:1-3]()

### How to Sponsor

To support NovelGenerator development:

1. Visit the [GitHub Sponsors page](https://github.com/sponsors/KazKozDev)
2. Select a sponsorship tier
3. Receive recognition in project documentation (optional)

All contributions help sustain the project and accelerate feature development.

Sources: [.github/FUNDING.yml:2]()

### Use of Funds

Sponsorship funds are allocated to:

- **Development time** - Core feature development and architectural improvements
- **API costs** - Google Gemini API usage for testing and validation
- **Infrastructure** - Repository hosting, CI/CD pipelines
- **Documentation** - Wiki maintenance, tutorial creation, example generation
- **Community support** - Responding to issues, reviewing pull requests

---

## Project Governance

### Maintainership

**Primary Maintainer**: Artem Kazakov Kozlov ([@KazKozDev](https://github.com/KazKozDev))

Responsibilities:
- Reviewing and merging pull requests
- Defining project roadmap and priorities
- Making architectural decisions
- Enforcing code quality standards
- Managing releases and versioning

Sources: [LICENSE:4](), [.github/FUNDING.yml:2]()

### Decision-Making Process

```mermaid
graph TD
    Proposal["Feature/Change Proposal"] --> Discussion["Community Discussion"]
    Discussion --> Evaluation["Maintainer Evaluation"]
    
    Evaluation --> Criteria{"Evaluation Criteria"}
    Criteria -->|"Alignment"| C1["Aligns with vision?"]
    Criteria -->|"Quality"| C2["Meets code standards?"]
    Criteria -->|"Impact"| C3["Benefits > Complexity?"]
    Criteria -->|"Compatibility"| C4["BSL 1.1 compatible?"]
    
    C1 --> Decision["Decision"]
    C2 --> Decision
    C3 --> Decision
    C4 --> Decision
    
    Decision -->|"Approved"| Implementation["Implementation/Merge"]
    Decision -->|"Rejected"| Feedback["Feedback & Explanation"]
    
    Feedback --> Proposal
```

Sources: Standard open-source governance patterns

### Release Cycle

NovelGenerator follows semantic versioning (MAJOR.MINOR.PATCH):

- **MAJOR**: Breaking changes to API or architecture
- **MINOR**: New features, agents, or capabilities
- **PATCH**: Bug fixes, performance improvements

Current version: **4.1** ([README.md:5]())

Releases are published when:
- Significant new functionality is ready
- Critical bugs are fixed
- Community contributions are merged and tested

Sources: [README.md:5]()

### Contact Information

For different types of inquiries:

| Purpose | Contact Method |
|---------|----------------|
| **Bug Reports** | [GitHub Issues](https://github.com/KazKozDev/NovelGenerator/issues) |
| **Feature Requests** | [GitHub Issues](https://github.com/KazKozDev/NovelGenerator/issues) |
| **Commercial Licensing** | Contact [@KazKozDev](https://github.com/KazKozDev) directly |
| **General Questions** | GitHub Discussions or Issues |
| **Sponsorship** | [GitHub Sponsors](https://github.com/sponsors/KazKozDev) |

Sources: [LICENSE:8](), [.github/FUNDING.yml:2]()

---

## Project Metadata

### Repository Information

- **Repository**: [https://github.com/KazKozDev/NovelGenerator](https://github.com/KazKozDev/NovelGenerator)
- **Primary Language**: TypeScript
- **Framework**: React 19.1
- **AI Provider**: Google Gemini API
- **Build Tool**: Vite 6.3

For detailed technology stack information, see [Technology Stack](#10.1).

Sources: [README.md:1-10](), package.json

### Version History

```mermaid
timeline
    title NovelGenerator Version Evolution
    section Major Releases
        v1.0 : Initial release
             : Basic generation pipeline
        v2.0 : Multi-agent system
             : Coordinated sequential agents
        v3.0 : Quality refinement layers
             : editingAgent + finalEditingPass
        v4.0 : Professional polish
             : professionalPolishAgent
        v4.1 : Current version
             : Stability improvements
```

Sources: [README.md:5]()

### Third-Party Dependencies

NovelGenerator relies on several external services and libraries:

**Required Services:**
- Google Gemini API - AI text generation backend
- Browser localStorage - State persistence

**Key Dependencies:**
- React 19.1 - UI framework
- @google/generative-ai - Gemini API client
- TypeScript 5.8 - Type system
- Vite 6.3 - Build tooling

For complete dependency list and version requirements, see [Technology Stack](#10.1).

Sources: Package.json analysis

---

## Legal Notices

### Copyright

```
Copyright © 2024 Artem Kazakov Kozlov
All rights reserved.
```

Sources: [LICENSE:4]()

### Full License Text

The complete Business Source License 1.1 text is available at:
- Repository: [LICENSE](https://github.com/KazKozDev/NovelGenerator/blob/main/LICENSE)
- Official BSL 1.1: [https://mariadb.com/bsl11/](https://mariadb.com/bsl11/)

Sources: [LICENSE:60-61]()

### Acknowledgments

NovelGenerator is powered by:
- **Google Gemini API** - AI text generation
- **MariaDB Corporation** - Business Source License framework
- **Open Source Community** - React, TypeScript, and ecosystem tools

---

## Summary

NovelGenerator is a source-available, AI-powered novel generation system licensed under Business Source License 1.1. The project:

- **Permits** non-production use (personal, research, education) freely
- **Requires** commercial licensing for production/revenue-generating use until 2029
- **Transitions** to Apache 2.0 on January 1, 2029, granting full commercial rights
- **Welcomes** community contributions following standard open-source practices
- **Accepts** sponsorships to sustain development and infrastructure

For technical implementation details, see [Core Architecture](#3). For usage instructions, see [Getting Started](#2).

Sources: [LICENSE:1-62](), [README.md:1-23](), [.github/FUNDING.yml:1-3]()

---

