<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 10 Skills and Prompt Engineering · fetched 2026-11-13 -->

# Skills and Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/prompt/prompt.go](agent/prompt/prompt.go)
- [agent/prompt/prompt_test.go](agent/prompt/prompt_test.go)
- [agent/skills/bundle_test.go](agent/skills/bundle_test.go)
- [agent/skills/embed.go](agent/skills/embed.go)
- [cmd/aiscan/modes.go](cmd/aiscan/modes.go)
- [cmd/aiscan/modes_test.go](cmd/aiscan/modes_test.go)
- [internal/architecture/architecture_test.go](internal/architecture/architecture_test.go)
- [pkg/exts/okf/extension.go](pkg/exts/okf/extension.go)
- [pkg/exts/prompt/defaults.go](pkg/exts/prompt/defaults.go)
- [pkg/exts/prompt/extension_test.go](pkg/exts/prompt/extension_test.go)
- [pkg/exts/scanner/prompt_cyber.go](pkg/exts/scanner/prompt_cyber.go)
- [pkg/exts/scanner/prompt_cyber_test.go](pkg/exts/scanner/prompt_cyber_test.go)
- [pkg/exts/skills/library.go](pkg/exts/skills/library.go)
- [pkg/web/service/endpoints_test.go](pkg/web/service/endpoints_test.go)
- [tools/scan/prompt.go](tools/scan/prompt.go)

</details>



The Cyber Harness leverages a sophisticated skills system to guide the behavior of its AI agents. This system uses embedded Markdown documentation to define tool usage strategies, verification standards, and overall agent conduct. These skills are crucial for translating natural language objectives into concrete actions within the codebase, ensuring agents operate effectively and adhere to predefined security testing methodologies.

This page provides a high-level overview of the skills system and its integration with prompt engineering. Detailed explanations of the architecture, specific skill documents, and their functionalities are covered in dedicated child pages.

## Skill Architecture and System Prompt Generation

The skill system is built around a structured directory of Markdown files, primarily located in the `skills/` directory [agent/skills/embed.go:22-22](). Each skill is defined in a `SKILL.md` file, which includes YAML frontmatter for metadata and detailed instructions for the AI agent. These instructions often follow an OKF-style (Open Knowledge Foundation) format for documenting tools and concepts, ensuring consistency and clarity.

The system dynamically generates the AI agent's system prompt by embedding relevant skill documentation. This process involves loading skills, extracting their content, and formatting it into a coherent prompt that guides the agent's decision-making and tool usage. The `agent/prompt.Registry` [agent/prompt/prompt.go:236-237]() and `pkg/exts/prompt.New` [pkg/exts/prompt/extension.go:17-20]() are central to this dynamic prompt generation. The system also handles constraints specific to scanner agent modes and injects loaded skills directly into the prompt body.

For details on the `skills/` directory structure, `SKILL.md` format, OKF-style documentation, skill embedding (`skills.LoadFrom` [agent/skills/embed.go:95-139]()), dynamic system prompt generation (`agent/prompt.Registry` [agent/prompt/prompt.go:236-237](), `pkg/exts/prompt.New` [pkg/exts/prompt/extension.go:17-20]()), `PromptConfig`, loaded skills injection, scanner agent mode constraints, and the verification standard protocol, see [Skill Architecture and System Prompt Generation](#10.1).

### Skill Loading and Prompt Generation Flow

The following diagram illustrates the high-level flow of how skills are loaded and integrated into the system prompt.

```mermaid
graph TD
    A[Skill Markdown Files] --> B{agent/skills.LoadFrom};
    B -- "Parsed Skills (agent/skills.Skill)" --> C[agent/skills.Store];
    C -- "Selected Skills" --> D[agent/prompt.Context];
    D -- "Agent Configuration" --> E{agent/prompt.Registry.Build};
    E -- "Formatted Prompt Data" --> F[System Prompt Template];
    F -- "Final System Prompt" --> G[AI Agent (LLM)];
    G -- "Guides Behavior" --> H[Tool Execution & Task Completion];

    subgraph "Natural Language Space"
        A
        F
        G
        H
    end

    subgraph "Code Entity Space"
        B
        C
        D
        E
    end
```
Sources: [agent/skills/embed.go:71-72](), [agent/skills/embed.go:122-122](), [agent/prompt/prompt.go:46-55](), [agent/prompt/prompt.go:236-237]()

### System Prompt Structure

The system prompt is a critical component that defines the AI agent's identity, environment, available tools, and guiding principles. It is constructed using contributions to the `agent/prompt.Document` [agent/prompt/prompt.go:139-143]() via `agent/prompt.Contribution` [agent/prompt/prompt.go:110-114](). The default contributions are defined in `pkg/exts/prompt/defaults.go` [pkg/exts/prompt/defaults.go:12-54]().

```mermaid
graph TD
    A[pkg/exts/prompt.renderIdentity] --> B{agent/prompt.Document};
    C[pkg/exts/prompt.RenderEnvironment] --> B;
    D[pkg/exts/prompt.RenderTools] --> B;
    E[pkg/exts/prompt.RenderSkills] --> B;
    F[pkg/exts/prompt.RenderLoadedSkills] --> B;
    G[Other Contributions (e.g., OKF policy)] --> B;
    B --> H[Final System Prompt];

    subgraph "Natural Language Space"
        H
    end

    subgraph "Code Entity Space"
        A[agent/prompt.SectionIdentity]
        C[agent/prompt.SectionEnvironment]
        D[agent/prompt.SectionTools]
        E[agent/prompt.SectionSkills]
        F[agent/prompt.SectionLoadedSkills]
        G[pkg/exts/okf.SectionMarkdown]
    end
```
Sources: [agent/prompt/prompt.go:30-43](), [pkg/exts/prompt/defaults.go:57-76](), [pkg/exts/prompt/defaults.go:78-80](), [pkg/exts/prompt/defaults.go:82-106](), [pkg/exts/prompt/defaults.go:110-120](), [pkg/exts/prompt/defaults.go:123-135](), [pkg/exts/prompt/defaults.go:144-152](), [pkg/exts/okf/extension.go:30-31]()

## Scan and IOA Skills Reference

The Cyber Harness includes a comprehensive set of pre-defined skills that cover various aspects of security testing and multi-agent collaboration. These skills are categorized into scan pipeline skills, individual tool skills, IOA (Internet of Agents) skills, and runtime skills.

For example, the `aiscan` skill provides a broad overview of the platform's attack surface management and penetration testing capabilities, detailing general execution tools like `read`, `write`, `glob`, `bash`, `web_search`, `fetch`, and `record`. It also outlines scanner pseudo-commands such as `scan`, `gogo`, `spray`, `zombie`, `neutron`, and `proton`, along with full-build-only scanners like `passive`, `katana`, and `playwright`. Each of these scanners often has its own detailed OKF-style documentation, such as `aiscan://skills/aiscan/okf/easm/scan.md` for the `scan` pipeline and `aiscan://skills/aiscan/okf/easm/gogo.md` for the `gogo` host and service discovery tool.

The `aiscan` skill also defines user tool restrictions, scan output consumption guidelines, report generation standards, and execution environment details, including how `bash` handles pseudo-commands, pipes, and redirections. Specific prompt targets like `scan.ScannerSystemTarget` [tools/scan/prompt.go:7-8]() and `scan.VerifySystemTarget` [tools/scan/prompt.go:9-9]() are used to tailor prompts for scanner-specific agent modes.

For a detailed reference of specific skill documents, including scan pipeline skills (`verify`, `sniper`, `deep`, `fuzz`, `agent`), individual tool skills (`gogo`, `spray`, `neutron`, `zombie`, `proton`, `katana`, `playwright`, `passive`, `curl`), IOA skills, runtime skills, and the `arsenal`/`cyberhub` skill references, see [Scan and IOA Skills Reference](#10.2).

Sources: [tools/scan/prompt.go:7-8](), [tools/scan/prompt.go:9-9]()

---

