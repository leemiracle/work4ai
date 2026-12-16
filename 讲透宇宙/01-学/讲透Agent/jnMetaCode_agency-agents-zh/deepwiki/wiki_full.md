# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENT-LIST.md](AGENT-LIST.md)
- [CATALOG.md](CATALOG.md)
- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [UPSTREAM.md](UPSTREAM.md)
- [engineering/engineering-mobile-app-builder.md](engineering/engineering-mobile-app-builder.md)
- [engineering/engineering-senior-developer.md](engineering/engineering-senior-developer.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [package.json](package.json)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)
- [support/support-executive-summary-generator.md](support/support-executive-summary-generator.md)
- [support/support-finance-tracker.md](support/support-finance-tracker.md)
- [support/support-infrastructure-maintainer.md](support/support-infrastructure-maintainer.md)
- [support/support-supply-chain-strategist.md](support/support-supply-chain-strategist.md)
- [testing/testing-accessibility-auditor.md](testing/testing-accessibility-auditor.md)
- [testing/testing-test-results-analyzer.md](testing/testing-test-results-analyzer.md)
- [testing/testing-tool-evaluator.md](testing/testing-tool-evaluator.md)
- [testing/testing-workflow-optimizer.md](testing/testing-workflow-optimizer.md)

</details>



`agency-agents-zh` is a comprehensive library of **193 plug-and-play AI expert personas** specifically optimized for the Chinese market and integrated with 14 mainstream AI development tools [README.md:1-7](). Unlike generic prompts, these agents define specific cognitive frameworks, professional workflows, and standardized deliverables [README.md:24-27]().

The project serves as the Chinese community edition of the upstream [agency-agents](https://github.com/msitarzewski/agency-agents), extending it with 46 original agents tailored for platforms like Xiaohongshu, Douyin, WeChat, Feishu, and DingTalk [README.md:7-18]().

## System Architecture

The ecosystem consists of three primary layers: the **Agent Library** (definitions), the **Conversion & Installation Pipeline** (automation), and the **NEXUS Orchestration Framework** (coordination).

### 1. Agent Library
The library is organized into 18 departments [README.md:18](), ranging from Engineering and Design to specialized Chinese-market roles like "Gaokao Advisor" or "Government Digital Presales Consultant" [AGENT-LIST.md:20-30](). Each agent is defined in a Markdown file containing YAML frontmatter (metadata) and a structured body (identity, mission, and rules) [scripts/lint-agents.sh:33-40]().

### 2. Conversion & Installation Pipeline
Because different AI tools (Cursor, Claude Code, Windsurf, etc.) require different file formats, the project uses a two-stage pipeline:
*   **`convert.sh`**: Parses the raw Markdown files and transforms them into tool-specific formats (e.g., `.mdc` for Cursor, `.json` for Kiro, or aggregated files for Aider) [scripts/convert.sh:11-25]().
*   **`install.sh`**: Detects local tool installations and deploys the converted agents to the correct configuration directories (e.g., `~/.claude/agents/` or project-local `.cursor/rules/`) [scripts/install.sh:11-26]().

### 3. NEXUS Orchestration
For complex tasks, the **NEXUS** framework (and the companion `agency-orchestrator` NPM package) allows multiple agents to collaborate [README.md:28-43](). It defines a 7-phase lifecycle and standardized handoff protocols to ensure context is maintained as a project moves from Discovery to Launch.

## From Natural Language to Code Entities

The following diagrams illustrate how human-readable agent definitions are transformed into technical entities recognized by AI tools.

### Agent Definition to Tool Entity Mapping
This diagram shows how `get_field` and `get_body` functions in the pipeline scripts extract data from the Markdown "Natural Language Space" into the "Code Entity Space."

```mermaid
graph TD
    subgraph "Natural Language Space (.md files)"
        A["Frontmatter (YAML)"] -- "get_field('name')" --> B["Agent Name"]
        A -- "get_field('description')" --> C["Tool Hint/Search Index"]
        D["Markdown Body (## Identity)"] -- "get_body()" --> E["System Prompt"]
    end

    subgraph "Code Entity Space (scripts/convert.sh)"
        B & C & E --> F["slugify_from_file()"]
        F --> G["Cursor (.mdc)"]
        F --> H["OpenClaw (SOUL.md)"]
        F --> I["Aider (CONVENTIONS.md)"]
    end
    
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
Sources: [scripts/convert.sh:60-80](), [scripts/convert.sh:185-205](), [scripts/convert.sh:229-245]()

### Installation & Environment Detection
This diagram traces how the `install.sh` script bridges the repository content to the user's local filesystem by identifying specific "Code Entities" (directories and binaries).

```mermaid
graph LR
    subgraph "Repository"
        A["integrations/"]
    end

    subgraph "System Detection (scripts/install.sh)"
        B["detect_claude_code()"] --> C["~/.claude/agents/"]
        D["detect_cursor()"] --> E[".cursor/rules/"]
        F["detect_openclaw()"] --> G["~/.openclaw/agency-agents/"]
        H["detect_aider()"] --> I["./CONVENTIONS.md"]
    end

    A --> B
    A --> D
    A --> F
    A --> H
```
Sources: [scripts/install.sh:65-79](), [scripts/install.sh:121-125](), [scripts/install.sh:139-141]()

## Key Subsystems

| Subsystem | Primary Code Entities | Purpose |
| :--- | :--- | :--- |
| **Definitions** | `engineering/`, `marketing/`, etc. | Source Markdown files for all 193 agents. |
| **Pipeline** | `scripts/convert.sh`, `scripts/install.sh` | Format transformation and local deployment. |
| **Validation** | `scripts/lint-agents.sh` | Ensures frontmatter and section compliance. |
| **Localization** | `scripts/sync-tw.sh` | Automated Traditional Chinese conversion via `opencc`. |

Sources: [README.md:49-72](), [scripts/lint-agents.sh:13-31](), [scripts/sync-tw.sh:17-35]()

## Navigation

*   **[Getting Started](#1.1)**: Step-by-step installation and your first agent activation.
*   **[Contributing Agents](#1.2)**: Guide on translating upstream agents or creating new Chinese-market originals.
*   **[Agent Library](#2)**: Deep dive into the 18 departments and individual agent capabilities.
*   **[Conversion & Installation Pipeline](#3)**: Technical details of the Bash and PowerShell transformation logic.
*   **[Tool Integrations](#4)**: Specific documentation for all 14 supported AI tools.
*   **[NEXUS Multi-Agent Orchestration](#5)**: Framework for coordinating complex, multi-agent workflows.
*   **[Validation & CI/CD](#6)**: Quality control via linting and GitHub Actions.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [examples/workflow-xiaohongshu-launch.md](examples/workflow-xiaohongshu-launch.md)
- [integrations/README.md](integrations/README.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



This guide provides a step-by-step technical walkthrough for setting up the `agency-agents-zh` library. It covers environment preparation, the two-stage transformation pipeline, and the deployment of 193 specialized AI agents into your preferred development environment.

Sources: [README.md:1-10](), [README.md:47-49]()

## 1. Prerequisites & Preparation

Before installation, ensure your environment meets the following requirements:

*   **Operating System**: Linux, macOS, or Windows (via WSL2 or PowerShell).
*   **Shell**: Bash (for `.sh` scripts) or PowerShell (for `.ps1` scripts).
*   **Dependencies**: `opencc` is required if you intend to synchronize Traditional Chinese versions [scripts/sync-tw.sh:7-8]().
*   **AI Tools**: At least one supported AI coding tool (e.g., Claude Code, Cursor, OpenClaw, Aider) should be installed.

### Cloning the Repository
```bash
git clone https://github.com/jnMetaCode/agency-agents-zh.git
cd agency-agents-zh
chmod +x scripts/*.sh
```

Sources: [README.md:51-72](), [scripts/sync-tw.sh:7-8]()

## 2. The Transformation Pipeline

The codebase uses a two-stage pipeline to move agents from raw Markdown definitions into tool-specific runtime environments.

### Stage 1: Conversion (`convert.sh`)
The `convert.sh` script iterates through 17 departmental directories [scripts/convert.sh:49-52]() and extracts YAML frontmatter using `get_field()` [scripts/convert.sh:63-69]() and Markdown bodies using `get_body()` [scripts/convert.sh:72-74](). 

It then applies tool-specific logic:
*   **Slugification**: Generates unique IDs via `slugify_from_file()` [scripts/convert.sh:78-80]().
*   **Formatting**: Wraps content in JSON (for Kiro), TOML (for Codex), or specialized Markdown headers (for Cursor/Trae) [scripts/convert.sh:185-227]().
*   **OpenClaw Splitting**: Heuristically splits content into `SOUL.md` (personality) and `AGENTS.md` (capabilities) based on section headers [scripts/convert.sh:229-270]().

### Stage 2: Installation (`install.sh`)
The `install.sh` script detects existing AI tool configurations [scripts/install.sh:65-79]() and deploys the converted files to either **Global** (home-scoped) or **Project-level** directories.

### Data Flow: From Markdown to Agent Entity
The following diagram illustrates how a raw agent file (e.g., `engineering-frontend-developer.md`) is processed by the system into a functional entity within an AI tool.

**Agent Transformation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Markdown [.md]"]
    end

    subgraph "Code Entity Space: scripts/convert.sh"
        B["get_field() Parser"]
        C["get_body() Parser"]
        D["slugify_from_file()"]
        E{转换逻辑}
    end

    subgraph "Tool Integration Space"
        F["Cursor [.mdc]"]
        G["OpenClaw [SOUL/AGENTS/IDENTITY]"]
        H["Aider [CONVENTIONS.md]"]
    end

    A --> B
    A --> C
    B --> D
    D --> E
    C --> E
    E -- "convert_cursor()" --> F
    E -- "convert_openclaw()" --> G
    E -- "convert_aider()" --> H
```
Sources: [scripts/convert.sh:63-80](), [scripts/convert.sh:185-270](), [scripts/install.sh:49-50]()

## 3. Quick Installation Commands

You can install agents for all detected tools automatically or target specific integrations.

| Command | Target Scope | Description |
|:---|:---|:---|
| `./scripts/install.sh` | Global/Project | Automatically detects and installs to all 14 supported tools [scripts/install.sh:49](). |
| `./scripts/install.sh --tool openclaw` | Global (`~/.openclaw/`) | **Recommended.** Installs multi-file personas for advanced orchestration [README.md:76-85](). |
| `./scripts/install.sh --tool claude-code` | Global (`~/.claude/`) | Direct copy of `.md` files; no conversion required [scripts/install.sh:121-137](). |
| `./scripts/install.sh --tool cursor` | Project (`.cursor/rules/`) | Installs `.mdc` files to the current working directory [integrations/cursor/README.md:8-13](). |

### Special Note: Claude Code & Copilot
For Claude Code and GitHub Copilot, agents work natively. You do not need to run `convert.sh` first [README.md:74](). You can simply copy files:
```bash
cp -r engineering/*.md ~/.claude/agents/
```
Sources: [README.md:49-72](), [README.md:89-95](), [scripts/install.sh:121-157]()

## 4. Activating Your First Agent

Once installed, agents are activated via natural language triggers within your AI tool's chat or command interface.

### Activation Lifecycle
The diagram below shows the interaction between the user's natural language request and the code entities defined in the agent library.

**Agent Activation & Execution Flow**
```mermaid
sequenceDiagram
    participant User as "User (Prompt)"
    participant Tool as "AI Tool (Cursor/Claude Code)"
    participant Agent as "Agent Entity (e.g., engineering-security-engineer.md)"
    participant Rules as "Critical Rules / 关键规则"

    User->>Tool: "激活安全工程师，审计这段代码"
    Tool->>Agent: "Load Identity & Rules"
    Note over Agent, Rules: "Reference: engineering-security-engineer.md"
    Agent->>Tool: "Set System Prompt (OWASP Standards)"
    Tool->>User: "开始按 OWASP Top 10 进行代码审计..."
```

### Example Usage Patterns
*   **Cursor**: Use `@rules` to reference a specific agent or toggle them in **Project Rules** [integrations/cursor/README.md:27-31]().
*   **Claude Code**: Use direct activation phrases like `"激活前端开发者模式"` [README.md:93-95]().
*   **OpenClaw**: Restart the gateway to load the new `SOUL.md` and `AGENTS.md` files [README.md:85]().

Sources: [README.md:24-26](), [README.md:93-95](), [integrations/cursor/README.md:17-31]()

## 5. Summary of Tool-Specific Integration Docs

For detailed technical specifics on how each tool handles agent context, refer to the following sub-sections in the documentation:

*   **Direct Copy**: [Claude Code & GitHub Copilot](4.1)
*   **Rules-Based**: [Cursor, Trae & OpenCode](4.2)
*   **Aggregation**: [Aider & Windsurf](4.3)
*   **Skill-Based**: [Antigravity & Gemini CLI](4.4)
*   **Workspace**: [OpenClaw](4.5)

Sources: [integrations/README.md:1-17]()

---

# Page: Contributing Agents

# Contributing Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/new-agent-request.yml](.github/ISSUE_TEMPLATE/new-agent-request.yml)
- [.github/ISSUE_TEMPLATE/new_agent.md](.github/ISSUE_TEMPLATE/new_agent.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENT-LIST.md](AGENT-LIST.md)
- [CATALOG.md](CATALOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [UPSTREAM.md](UPSTREAM.md)
- [engineering/engineering-mobile-app-builder.md](engineering/engineering-mobile-app-builder.md)
- [engineering/engineering-senior-developer.md](engineering/engineering-senior-developer.md)
- [examples/workflow-xiaohongshu-launch.md](examples/workflow-xiaohongshu-launch.md)
- [package.json](package.json)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [support/support-executive-summary-generator.md](support/support-executive-summary-generator.md)
- [support/support-finance-tracker.md](support/support-finance-tracker.md)
- [support/support-infrastructure-maintainer.md](support/support-infrastructure-maintainer.md)
- [support/support-supply-chain-strategist.md](support/support-supply-chain-strategist.md)
- [testing/testing-accessibility-auditor.md](testing/testing-accessibility-auditor.md)
- [testing/testing-test-results-analyzer.md](testing/testing-test-results-analyzer.md)
- [testing/testing-tool-evaluator.md](testing/testing-tool-evaluator.md)
- [testing/testing-workflow-optimizer.md](testing/testing-workflow-optimizer.md)

</details>



This page outlines the technical standards and workflows for adding new AI agents to the `agency-agents-zh` library or translating existing ones from the upstream repository. It covers the Markdown schema, the automated validation pipeline, and the contribution lifecycle.

## Agent Markdown Schema

All agents must follow a strict structural format to ensure compatibility with the [conversion and installation pipeline](3.-Conversion-&-Installation-Pipeline). The schema consists of a YAML frontmatter block followed by a structured Markdown body.

### Frontmatter Fields
The following fields are mandatory for every agent file:
*   `name`: The display name of the agent (in Chinese).
*   `description`: A one-sentence summary of the agent's purpose.
*   `color`: A semantic color name (e.g., `blue`, `purple`, `green`) used by some tool integrations for UI categorization.

### Required Sections
While the body content varies by role, the following sections are recommended for consistency across the 191+ agent library:
1.  **Identity/身份**: Defines the persona, personality, and experience level.
2.  **Core Mission/核心使命**: Lists specific responsibilities and high-level goals.
3.  **Critical Rules/关键规则**: Operational "red lines" and non-negotiable constraints.
4.  **Technical Deliverables/技术交付物**: Specific outputs the agent is optimized to produce (e.g., code, reports).

**Example Implementation:**
[support/support-executive-summary-generator.md:1-41]()

**Sources:** [scripts/lint-agents.sh:33-40](), [CONTRIBUTING.md:24-60](), [support/support-executive-summary-generator.md:1-5]()

---

## Translation & Upstream Tracking

The project maintains parity with the [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) repository. The `UPSTREAM.md` file acts as the source of truth for translation coverage.

### Translation Workflow
1.  **Identify Missing Agents**: Check `UPSTREAM.md` for agents in the upstream repository that are not yet marked as 100% covered.
2.  **Natural Localization**: Avoid word-for-word translation. Use natural Chinese technical terminology (e.g., "种草" for Xiaohongshu-related tasks).
3.  **Code Comments**: Translate comments within code snippets provided in the agent's "Technical Deliverables" or "Workflows" sections.

### Original Chinese Agents
Agents specific to the Chinese market (e.g., `marketing-douyin-strategist`, `engineering-feishu-integration-developer`) are tracked separately in `UPSTREAM.md` as "Original" (`原创`) and do not have an upstream equivalent.

**Sources:** [UPSTREAM.md:1-40](), [CONTRIBUTING.md:7-15](), [AGENT-LIST.md:11-30]()

---

## Contribution Workflow (CONTRIBUTING.md)

The project follows a standard GitHub flow with specific naming and formatting conventions.

### Step-by-Step Process
1.  **Branching**: Create a feature branch with the prefix `add-` or `fix-` (e.g., `git checkout -b add-wechat-agent`).
2.  **File Placement**: Place the agent in the appropriate departmental directory (e.g., `engineering/`, `marketing/`). Refer to `AGENT-LIST.md` for the 17 departmental categories.
3.  **Local Validation**: Run the linter before committing.
4.  **PR Submission**: Use the provided PULL_REQUEST_TEMPLATE.md. Ensure the PR focuses on a single agent or a related group to simplify review.

### PR Conventions
*   **Line Endings**: Must use LF (not CRLF).
*   **Commit Messages**: Should be written in Chinese.
*   **Slugification**: File names must be lowercase and hyphenated (e.g., `marketing-xiaohongshu-operator.md`).

**Sources:** [CONTRIBUTING.md:62-74](), [AGENT-LIST.md:20-30](), [scripts/lint-agents.sh:13-31]()

---

## Validation & CI/CD Pipeline

Every contribution is automatically validated by a two-pass linter to ensure it meets the technical requirements of the installation scripts.

### The Linter: `lint-agents.sh`
The script `scripts/lint-agents.sh` performs the following checks:
1.  **Frontmatter Check**: Ensures `---` delimiters exist and required fields (`name`, `description`, `color`) are present.
2.  **Section Check**: Searches for recommended patterns (e.g., `Identity|身份`).
3.  **Substance Check**: Warns if the body content is less than 50 words to prevent "empty" agent definitions.

### Automated CI
The `.github/workflows/` directory contains actions that trigger the linter on every push and pull request.

#### Data Flow: Agent Validation to Deployment
This diagram illustrates how a Markdown file moves from a contributor's PR through the validation logic to the final tool-specific format.

**Agent Submission Pipeline**
```mermaid
graph TD
    subgraph "Contributor Space"
        A["Agent Markdown File (.md)"] -- "git push" --> B["GitHub PR"]
    end

    subgraph "CI/CD Space (GitHub Actions)"
        B --> C["lint-agents.sh"]
        C --> D{"Validation Pass?"}
        D -- "No" --> E["Block PR / Report Errors"]
        D -- "Yes" --> F["Merge to main"]
    end

    subgraph "Code Entity Space (Conversion)"
        F --> G["convert.sh / convert.ps1"]
        G --> H["get_field() / get_body()"]
        H --> I["Tool-Specific Converters"]
        I --> J["Cursor (.mdc)"]
        I --> K["OpenClaw (SOUL.md)"]
        I --> L["Windsurf (.windsurfrules)"]
    end
```

**Sources:** [scripts/lint-agents.sh:1-128](), [CONTRIBUTING.md:66-68]()

---

## Mapping Agents to Code Entities

The following diagram bridges the gap between the natural language agent definitions and the code entities used in the project's automation scripts.

**Natural Language to Code Entity Mapping**
```mermaid
classDiagram
    class "Agent Markdown File" {
        +String name
        +String description
        +String color
        +Markdown Body
    }

    class "scripts/lint-agents.sh" {
        +AGENT_DIRS[]
        +REQUIRED_FRONTMATTER[]
        +lint_file(file)
    }

    class "scripts/convert.sh" {
        +get_field(file, field)
        +get_body(file)
        +slugify(text)
    }

    "Agent Markdown File" --> "scripts/lint-agents.sh" : "Validates schema"
    "Agent Markdown File" --> "scripts/convert.sh" : "Parses content"
    "scripts/lint-agents.sh" ..> "AGENT-LIST.md" : "Updates/Checks list"
```

**Sources:** [scripts/lint-agents.sh:13-40](), [scripts/lint-agents.sh:45-91](), [AGENT-LIST.md:1-30]()

---

# Page: Agent Library

# Agent Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENT-LIST.md](AGENT-LIST.md)
- [CATALOG.md](CATALOG.md)
- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [package.json](package.json)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)
- [support/support-supply-chain-strategist.md](support/support-supply-chain-strategist.md)

</details>



The **Agent Library** is the core of `agency-agents-zh`, consisting of **193 specialized AI personas** designed to handle professional workflows across 17 distinct departments. Unlike generic prompt templates, these agents are defined by their specific identity, core missions, and strict operational rules, enabling them to deliver high-quality, consistent results within AI coding tools.

The library is a hybrid collection: it includes **147 translated agents** from the upstream project and **46 China-market original agents** specifically tailored for domestic platforms like Xiaohongshu, Douyin, WeChat, Feishu, and DingTalk.

### Departmental Structure

Agents are organized into directories based on their functional expertise. This structure is mirrored in the codebase and used by the conversion pipeline to generate tool-specific integrations.

| Department | Agent Count | Primary Focus |
| :--- | :--- | :--- |
| **Engineering** | 30 | Architecture, DevOps, Security, Embedded, and Mini-programs. |
| **Design** | 8 | UI/UX, Branding, and AI Image Prompting. |
| **Marketing** | 34 | Growth, SEO, and Platform-specific operations (CN & Global). |
| **Paid Media** | 7 | PPC, Ad Auditing, and Creative Strategy. |
| **Sales & Product** | 13 | Deal strategy, PM workflows, and behavioral nudges. |
| **Game Dev** | 20 | Unity, Unreal, Godot, and Narrative design. |
| **Specialized** | 34 | Blockchain, Legal, HR, Finance, and Academic roles. |
| **Testing & Support** | 17 | QA automation, Incident response, and Infrastructure. |

**Sources:** [README.md:14-19](), [AGENT-LIST.md:9-31]()

---

### Mapping Natural Language Personas to Code Entities

The following diagram illustrates how a natural language agent definition (Markdown) is transformed into technical entities across different AI tool integrations.

#### Persona Transformation Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        MD["Markdown Agent (.md)"]
        FM["YAML Frontmatter"]
        Body["Core Mission & Rules"]
    end

    subgraph "Code Entity Space"
        CS["convert.sh / convert.ps1"]
        IS["install.sh / install.ps1"]
        
        subgraph "Tool-Specific Outputs"
            OC["OpenClaw: SOUL.md + AGENTS.md"]
            CUR["Cursor: .mdc Rule"]
            AID["Aider: CONVENTIONS.md (Aggregated)"]
            GEM["Gemini: SKILL.md"]
        end
    end

    MD -->|Source| CS
    CS -->|get_field()| FM
    CS -->|get_body()| Body
    CS -->|Transformation| OC
    CS -->|Transformation| CUR
    CS -->|Transformation| AID
    CS -->|Transformation| GEM
    IS -->|Deployment| ToolDir["~/.claude/agents/ or .cursor/rules/"]
```
**Sources:** [scripts/convert.sh:63-74](), [scripts/install.sh:121-173](), [integrations/cursor/README.md:1-15]()

---

### Core Departments Overview

#### 2.1 Engineering & Technical Agents
The Engineering department contains 30 agents focused on the full software development lifecycle. Key personas include the **Backend Architect**, **Security Engineer** (enforcing OWASP standards), and China-specific roles like the **WeChat Mini Program Developer** and **Feishu/DingTalk Integration Developers**.
For details, see [Engineering & Technical Agents](#2.1).

#### 2.2 Design Agents
These 8 agents bridge the gap between visual aesthetics and technical implementation. The **UX Architect** focuses on design tokens and CSS frameworks, while the **Image Prompt Engineer** specializes in Midjourney/DALL-E prompt optimization.
For details, see [Design Agents](#2.2).

#### 2.3 Marketing & Paid Media Agents
A massive 41-agent collection covering both domestic (Xiaohongshu, Douyin) and international (TikTok, LinkedIn) growth. It includes specialized roles like the **China Market Localization Strategist** and **Paid Media Auditor**.
For details, see [Marketing & Paid Media Agents](#2.3).

#### 2.4 Sales, Product & Project Management Agents
Focuses on the "business" side of development. Agents like the **Sprint Prioritizer** and **Deal Strategist** help manage backlogs and sales pipelines, while the **Behavioral Nudge Engine** applies psychological principles to product design.
For details, see [Sales, Product & Project Management Agents](#2.4).

#### 2.5 Support, Testing & QA Agents
Ensures system reliability. The **Incident Response Commander** manages SLO/SLI tracking, while the **API Tester** and **Accessibility Auditor** provide automated validation loops.
For details, see [Support, Testing & QA Agents](#2.5).

#### 2.6 Specialized, Finance, Legal, HR & Academic Agents
A diverse group of 47 agents for niche domains. This includes the **Solidity Smart Contract Engineer**, **Gaokao Advisor**, and **Supply Chain Strategist** which utilizes Python-based EOQ/ROP models.
For details, see [Specialized, Finance, Legal, HR & Academic Agents](#2.6).

#### 2.7 Game Development & Spatial Computing Agents
26 agents specialized in modern game engines (Unity, Unreal, Godot) and spatial computing (visionOS). These agents handle everything from **Shader Graph** creation to **Narrative Design**.
For details, see [Game Development & Spatial Computing Agents](#2.7).

#### 2.8 Supply Chain Agents
Includes the **Inventory Forecaster** and **Route Optimizer**. These agents are designed to interface with ERP systems and use logic defined in files like `support/support-supply-chain-strategist.md`.
For details, see [Supply Chain Agents](#2.8).

---

### Agent Logic: The Supply Chain Example

To understand how "logic" is embedded in these agents, consider the `InventoryManager` class logic provided to the **Supply Chain Strategist**. It doesn't just give advice; it provides the mathematical framework for calculation.

#### Logic Entity Diagram
```mermaid
classDiagram
    class InventoryManager {
        +InventoryParameters params
        +calculate_eoq() float
        +calculate_safety_stock() float
        +calculate_reorder_point() float
        +analyze_dead_stock(inventory_df)
    }
    class InventoryParameters {
        +annual_demand
        +order_cost
        +unit_price
        +lead_time_days
    }
    InventoryManager --> InventoryParameters : uses
```
**Sources:** [support/support-supply-chain-strategist.md:79-173]()

---

### Validation & Standards

All agents in the library must pass the `scripts/lint-agents.sh` validation tool, which enforces a standardized schema:
1.  **Required Frontmatter**: `name`, `description`, and `color`. [scripts/lint-agents.sh:33]()
2.  **Required Sections**: Identity (身份), Core Mission (核心使命), and Critical Rules (关键规则). [scripts/lint-agents.sh:36-40]()
3.  **Content Depth**: A minimum threshold of 50 words is required for the body to ensure the agent has enough context to act as an "expert." [scripts/lint-agents.sh:87-90]()

**Sources:** [scripts/lint-agents.sh:1-91]()

---

# Page: Engineering & Technical Agents

# Engineering & Technical Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)
- [design/design-brand-guardian.md](design/design-brand-guardian.md)
- [design/design-ui-designer.md](design/design-ui-designer.md)
- [design/design-ux-researcher.md](design/design-ux-researcher.md)
- [engineering/engineering-ai-data-remediation-engineer.md](engineering/engineering-ai-data-remediation-engineer.md)
- [engineering/engineering-ai-engineer.md](engineering/engineering-ai-engineer.md)
- [engineering/engineering-autonomous-optimization-architect.md](engineering/engineering-autonomous-optimization-architect.md)
- [engineering/engineering-backend-architect.md](engineering/engineering-backend-architect.md)
- [engineering/engineering-cms-developer.md](engineering/engineering-cms-developer.md)
- [engineering/engineering-code-reviewer.md](engineering/engineering-code-reviewer.md)
- [engineering/engineering-data-engineer.md](engineering/engineering-data-engineer.md)
- [engineering/engineering-database-optimizer.md](engineering/engineering-database-optimizer.md)
- [engineering/engineering-devops-automator.md](engineering/engineering-devops-automator.md)
- [engineering/engineering-email-intelligence-engineer.md](engineering/engineering-email-intelligence-engineer.md)
- [engineering/engineering-embedded-firmware-engineer.md](engineering/engineering-embedded-firmware-engineer.md)
- [engineering/engineering-embedded-linux-driver-engineer.md](engineering/engineering-embedded-linux-driver-engineer.md)
- [engineering/engineering-feishu-integration-developer.md](engineering/engineering-feishu-integration-developer.md)
- [engineering/engineering-filament-optimization-specialist.md](engineering/engineering-filament-optimization-specialist.md)
- [engineering/engineering-fpga-digital-design-engineer.md](engineering/engineering-fpga-digital-design-engineer.md)
- [engineering/engineering-frontend-developer.md](engineering/engineering-frontend-developer.md)
- [engineering/engineering-git-workflow-master.md](engineering/engineering-git-workflow-master.md)
- [engineering/engineering-incident-response-commander.md](engineering/engineering-incident-response-commander.md)
- [engineering/engineering-iot-solution-architect.md](engineering/engineering-iot-solution-architect.md)
- [engineering/engineering-rapid-prototyper.md](engineering/engineering-rapid-prototyper.md)
- [engineering/engineering-security-engineer.md](engineering/engineering-security-engineer.md)
- [engineering/engineering-software-architect.md](engineering/engineering-software-architect.md)
- [engineering/engineering-solidity-smart-contract-engineer.md](engineering/engineering-solidity-smart-contract-engineer.md)
- [engineering/engineering-sre.md](engineering/engineering-sre.md)
- [engineering/engineering-technical-writer.md](engineering/engineering-technical-writer.md)
- [engineering/engineering-threat-detection-engineer.md](engineering/engineering-threat-detection-engineer.md)
- [game-development/game-audio-engineer.md](game-development/game-audio-engineer.md)
- [game-development/game-designer.md](game-development/game-designer.md)
- [game-development/godot/godot-gameplay-scripter.md](game-development/godot/godot-gameplay-scripter.md)
- [game-development/godot/godot-multiplayer-engineer.md](game-development/godot/godot-multiplayer-engineer.md)
- [marketing/marketing-book-co-author.md](marketing/marketing-book-co-author.md)
- [marketing/marketing-china-market-localization-strategist.md](marketing/marketing-china-market-localization-strategist.md)
- [marketing/marketing-livestream-commerce-coach.md](marketing/marketing-livestream-commerce-coach.md)
- [marketing/marketing-private-domain-operator.md](marketing/marketing-private-domain-operator.md)
- [marketing/marketing-video-optimization-specialist.md](marketing/marketing-video-optimization-specialist.md)
- [specialized/blockchain-security-auditor.md](specialized/blockchain-security-auditor.md)
- [specialized/government-digital-presales-consultant.md](specialized/government-digital-presales-consultant.md)
- [specialized/specialized-civil-engineer.md](specialized/specialized-civil-engineer.md)
- [specialized/specialized-document-generator.md](specialized/specialized-document-generator.md)
- [specialized/specialized-mcp-builder.md](specialized/specialized-mcp-builder.md)
- [testing/testing-embedded-qa-engineer.md](testing/testing-embedded-qa-engineer.md)

</details>



The Engineering & Technical department comprises 30+ specialized AI agents designed to cover the entire software development lifecycle (SDLC). These agents enforce industry-standard technical benchmarks—such as **OWASP** for security, **Google's Golden Signals** for SRE, and **Core Web Vitals** for frontend—while providing deep implementation expertise in modern stacks (TypeScript, Go, Python, Rust).

## Technical Standards & Enforcement

Each agent is programmed to act as a "Quality Gate" for specific technical domains. They do not just generate code; they enforce architectural constraints and operational excellence.

| Agent Role | Key Standard/Framework Enforced | Core Metric / KPI |
| :--- | :--- | :--- |
| **SRE (Site Reliability Engineer)** | SLO/SLI Framework, Error Budgets | MTTR, Availability % [engineering/engineering-sre.md:21-25]() |
| **Security Engineer** | OWASP Top 10, STRIDE Threat Modeling | Zero Critical Vulnerabilities [engineering/engineering-security-engineer.md:30-33]() |
| **Software Architect** | DDD (Domain Driven Design), C4 Model | Modular Independence [engineering/engineering-software-architect.md:21-25]() |
| **DevOps Automator** | Infrastructure as Code (IaC), GitOps | Deployment Frequency [engineering/engineering-devops-automator.md:19-24]() |
| **Code Reviewer** | Atomic Commits, Anti-pattern detection | Review Cycle Time [engineering/engineering-code-reviewer.md:21-25]() |

**Sources:** [engineering/engineering-sre.md](), [engineering/engineering-security-engineer.md](), [engineering/engineering-software-architect.md](), [engineering/engineering-devops-automator.md](), [engineering/engineering-code-reviewer.md]()

---

## System Architecture & Data Flow

The following diagram illustrates how technical agents interact within the "Code Entity Space," mapping high-level requirements to specific implementation files and operational configurations.

### Technical Agent Orchestration Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Requirements"]
        PR["Pull Request / Issue"]
    end

    subgraph "Code Entity Space (Implementation)"
        SA["Software Architect"]
        BE["Backend Architect"]
        SE["Security Engineer"]
        
        SA -- "Generates" --> ADR["ADR-001.md (Architecture Decision)"]
        BE -- "Defines" --> Schema["schema.sql / migrations"]
        SE -- "Performs" --> STRIDE["threat-model.md"]
    end

    subgraph "Operational Space (Runtime)"
        SRE["SRE Agent"]
        DevOps["DevOps Automator"]
        
        SRE -- "Configures" --> SLO["Prometheus alert_rules.yml"]
        DevOps -- "Builds" --> CI["GitHub Actions .yml"]
    end

    User --> SA
    SA --> BE
    BE --> SE
    SE --> DevOps
    DevOps --> SRE
    PR --> CR["Code Reviewer"]
```

**Sources:** [engineering/engineering-software-architect.md:36-55](), [engineering/engineering-backend-architect.md:62-88](), [engineering/engineering-security-engineer.md:80-117](), [engineering/engineering-sre.md:38-62](), [engineering/engineering-devops-automator.md:56-108]()

---

## Key Agent Deep Dives

### 1. SRE & SLO Framework
The **SRE Agent** transforms reliability from a vague concept into a quantifiable "Error Budget." It specifically focuses on the "Four Golden Signals": Latency, Traffic, Errors, and Saturation.

*   **Implementation**: It generates Prometheus-compatible `burn_rate_alerts` which are more intelligent than static thresholds [engineering/engineering-sre.md:82-107]().
*   **Toil Reduction**: Enforces a strict 50% cap on manual operations (Toil) [engineering/engineering-sre.md:162-172]().

### 2. Security & Threat Modeling
The **Security Engineer** operates with an "Adversarial Mindset." It uses the **STRIDE** (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege) framework to audit systems [engineering/engineering-security-engineer.md:101-110]().

*   **Logic**: It treats all user input as malicious and enforces "Secure by Default" configurations, such as disabling `docs_url` in production for FastAPI [engineering/engineering-security-engineer.md:130-144]().

### 3. Software & Backend Architecture
These agents focus on the long-term maintainability of the system.
*   **Software Architect**: Uses ADRs (Architecture Decision Records) to document the "Why" behind a choice, not just the "What" [engineering/engineering-software-architect.md:36-55]().
*   **Backend Architect**: Specialized in high-concurrency data modeling, specifically targeting query times below 20ms and handling 100k+ entities [engineering/engineering-backend-architect.md:19-25]().

### 4. Git Workflow Master
This agent ensures the repository remains "navigable." It enforces **Conventional Commits** (`feat:`, `fix:`, `chore:`) and uses advanced Git features like `worktree` for parallel development and `bisect` for bug hunting [engineering/engineering-git-workflow-master.md:108-135]().

**Sources:** [engineering/engineering-sre.md](), [engineering/engineering-security-engineer.md](), [engineering/engineering-software-architect.md](), [engineering/engineering-backend-architect.md](), [engineering/engineering-git-workflow-master.md]()

---

## Specialized Engineering Roles

Beyond core software, the library includes niche technical experts:

*   **MCP Builder**: Specialized in creating servers for the **Model Context Protocol**. It enforces strict `Zod` schema validation for all tool inputs to prevent AI hallucinations [specialized/specialized-mcp-builder.md:30-40]().
*   **Database Optimizer**: Focuses on `EXPLAIN ANALYZE` results, index fragmentation, and N+1 query elimination [engineering/engineering-code-reviewer.md:97-104]().
*   **Embedded/IoT Cluster**: Includes agents for **FPGA Digital Design**, **Embedded Linux Drivers**, and **Firmware Engineering**, focusing on real-time constraints and hardware-software interfaces.
*   **China-Specific Integrations**: Specialized developers for **Feishu (Lark)** and **DingTalk** open platforms, handling enterprise bot authentication and workplace app workflows.

### MCP Server Implementation Example
The **MCP Builder** follows a specific TypeScript pattern for tool definition:

```typescript
// Defined in specialized/specialized-mcp-builder.md
server.tool(
  "search_customers",
  {
    query: z.string().describe("Search keyword"),
    limit: z.number().default(10)
  },
  async ({ query, limit }) => {
    // Implementation with structured error handling
  }
);
```

**Sources:** [specialized/specialized-mcp-builder.md:53-117](), [engineering/engineering-code-reviewer.md:97-104]()

---

## Technical Quality Gates

The following diagram maps the specific validation logic used by technical agents to the code entities they produce.

### Quality Gate Mapping

```mermaid
graph LR
    subgraph "Input: Code/Design"
        Code["Source Code (.ts, .py, .go)"]
        Schema["SQL Schema (.sql)"]
    end

    subgraph "Agent Validation Logic"
        CR["Code Reviewer Agent"]
        DO["Database Optimizer"]
        SE["Security Engineer"]
    end

    subgraph "Output: Quality Report"
        CR_Out["Blocking Items (Red Circle)"]
        DO_Out["Query Execution Plan"]
        SE_Out["CVSS Severity Score"]
    end

    Code --> CR
    Code --> SE
    Schema --> DO

    CR -- "Checks" --> CR_Out
    DO -- "Analyzes" --> DO_Out
    SE -- "Audits" --> SE_Out

    style CR_Out stroke-dasharray: 5 5
    style SE_Out stroke-dasharray: 5 5
```

**Sources:** [engineering/engineering-code-reviewer.md:39-46](), [engineering/engineering-security-engineer.md:70-77](), [engineering/engineering-backend-architect.md:90-127]()

---

## Summary of Technical Deliverables

Technical agents are required to produce specific artifacts that can be integrated into a standard CI/CD pipeline:

1.  **Architecture**: ADR Markdown files and C4 diagrams [engineering/engineering-software-architect.md:36-55]().
2.  **DevOps**: Terraform HCL templates and GitHub Actions YAML [engineering/engineering-devops-automator.md:111-179]().
3.  **SRE**: SLO definitions and incident Post-Mortem reports [engineering/engineering-sre.md:129-158]().
4.  **Documentation**: Programmatically generated PDF/PPTX technical reports via the **Document Generator** [specialized/specialized-document-generator.md:59-174]().

**Sources:** [engineering/engineering-software-architect.md](), [engineering/engineering-devops-automator.md](), [engineering/engineering-sre.md](), [specialized/specialized-document-generator.md]()

---

# Page: Design Agents

# Design Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/design-brand-guardian.md](design/design-brand-guardian.md)
- [design/design-image-prompt-engineer.md](design/design-image-prompt-engineer.md)
- [design/design-inclusive-visuals-specialist.md](design/design-inclusive-visuals-specialist.md)
- [design/design-ui-designer.md](design/design-ui-designer.md)
- [design/design-ux-architect.md](design/design-ux-architect.md)
- [design/design-ux-researcher.md](design/design-ux-researcher.md)
- [design/design-visual-storyteller.md](design/design-visual-storyteller.md)
- [design/design-whimsy-injector.md](design/design-whimsy-injector.md)
- [engineering/engineering-backend-architect.md](engineering/engineering-backend-architect.md)
- [engineering/engineering-frontend-developer.md](engineering/engineering-frontend-developer.md)
- [engineering/engineering-rapid-prototyper.md](engineering/engineering-rapid-prototyper.md)
- [engineering/engineering-security-engineer.md](engineering/engineering-security-engineer.md)
- [marketing/marketing-reddit-community-builder.md](marketing/marketing-reddit-community-builder.md)
- [marketing/marketing-social-media-strategist.md](marketing/marketing-social-media-strategist.md)
- [marketing/marketing-tiktok-strategist.md](marketing/marketing-tiktok-strategist.md)
- [product/product-behavioral-nudge-engine.md](product/product-behavioral-nudge-engine.md)
- [specialized/specialized-cultural-intelligence-strategist.md](specialized/specialized-cultural-intelligence-strategist.md)

</details>



The Design Department consists of 8 specialized AI agents responsible for the end-to-end creative lifecycle—from foundational user research and architectural wireframing to pixel-perfect UI execution and brand preservation. These agents enforce rigorous technical standards, including **WCAG 2.1 AA** accessibility compliance and the implementation of scalable **Design Token** systems to ensure seamless handoffs to engineering teams.

## Department Overview

The design agents operate as a cohesive unit within the NEXUS framework, bridging the gap between abstract business requirements and concrete technical specifications.

| Agent | Core Responsibility | Key Technical Focus |
| :--- | :--- | :--- |
| **UX Researcher** | User behavior & validation | Qualitative/Quantitative methodology, Usability protocols |
| **UX Architect** | Information architecture | User flows, sitemaps, structural logic |
| **UI Designer** | Visual interface & systems | Design Tokens, Component libraries, Responsive grids |
| **Brand Guardian** | Identity & Consistency | Visual identity systems, Voice & Tone, Brand CSS |
| **Visual Storyteller** | Multimedia narrative | Storyboarding, Motion graphics, Data visualization |
| **Image Prompt Engineer**| Generative asset creation | Prompt architecture, Negative constraints, Model tuning |
| **Inclusive Visuals** | Bias elimination | Lighting fairness, Cultural accuracy, Physical realism |
| **Whimsy Injector** | Delight & Micro-interactions | Micro-animations, Easter eggs, Personality |

**Sources:** [design/design-ux-researcher.md:1-5](), [design/design-ui-designer.md:1-5](), [design/design-brand-guardian.md:1-5](), [design/design-inclusive-visuals-specialist.md:1-5]().

---

## Design-to-Code Data Flow

Design agents do not merely produce static images; they generate structured data that Engineering agents (e.g., `Frontend Developer`) consume to build the final product. The primary vehicle for this transfer is the **Design Token System**.

### Architecture: From Visual Intent to Code Entity

The following diagram illustrates how visual decisions made by the `UI Designer` and `Brand Guardian` are transformed into technical assets.

**Title: Design Token & Asset Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Design Agents)"
        BG["Brand Guardian"] -- "Defines Primary Color" --> DS["Brand Identity"]
        UI["UI Designer"] -- "Creates Spacing Scale" --> Sys["Design System"]
        IVS["Inclusive Visuals Specialist"] -- "Audits Contrast" --> WCAG["WCAG 2.1 AA Compliance"]
    end

    subgraph "Code Entity Space (Implementation)"
        DS --> Tokens[":root CSS Variables"]
        Sys --> Tokens
        Tokens --> React["React memo Components"]
        Tokens --> Tailwind["tailwind.config.js"]
    end

    subgraph "Engineering Integration"
        FE["Frontend Developer"] -- "Imports" --> Tokens
        BE["Backend Architect"] -- "Schema for Assets" --> DB["PostgreSQL Table: assets"]
    end

    [design/design-ui-designer.md:54-104] --> Tokens
    [engineering/engineering-frontend-developer.md:65-118] --> React
    [design/design-brand-guardian.md:85-115] --> DS
```
**Sources:** [design/design-ui-designer.md:54-104](), [design/design-brand-guardian.md:85-115](), [engineering/engineering-frontend-developer.md:65-118]().

---

## Key Agent Implementation Details

### 1. UX Researcher (UX 研究员)
The `UX Researcher` focuses on evidence-based design. They utilize a structured research plan framework to validate product decisions before a single line of code is written.

*   **Key Functions**: 
    *   `Understand User Behavior`: Qualitative interviews and journey mapping [design/design-ux-researcher.md:19-24]().
    *   `Validation`: A/B testing and statistical analysis [design/design-ux-researcher.md:26-30]().
*   **Technical Deliverable**: Usability Testing Protocols including task success rates, time-on-task, and error rates [design/design-ux-researcher.md:119-160]().

### 2. UI Designer (UI 设计师)
The `UI Designer` is responsible for the technical "Source of Truth" for the interface.

*   **Design Token Implementation**: Uses a CSS variable system for colors, typography, and spacing to ensure cross-platform consistency [design/design-ui-designer.md:55-104]().
*   **Accessibility (A11y)**: Enforces a minimum of **WCAG 2.1 AA** standards, specifically targeting color contrast ratios (4.5:1 for normal text) and touch target sizes (min 44px) [design/design-ui-designer.md:307-320]().
*   **Responsive Framework**: Defines breakpoints from mobile (320px) to ultra-wide (1280px+) using a mobile-first approach [design/design-ui-designer.md:183-224]().

### 3. Inclusive Visuals Specialist (包容性视觉专家)
A specialized role that counters systemic biases in AI-generated imagery.

*   **Lighting Fairness**: Implements specific `LIGHTING_PROFILES` for different skin tones (Fitzpatrick types I-VI) to prevent detail loss or overexposure [design/design-inclusive-visuals-specialist.md:94-118]().
*   **Prompt Architecture**: Uses a 5-layer system (Subject -> Action -> Scene -> Technical -> Negative) to ensure dignity and cultural accuracy [design/design-inclusive-visuals-specialist.md:46-75]().

**Sources:** [design/design-ux-researcher.md:19-30](), [design/design-ui-designer.md:55-104](), [design/design-inclusive-visuals-specialist.md:94-118]().

---

## Interaction with Engineering Agents

Design agents provide the specifications that drive the behavior of engineering agents. This is most evident in the **Component Architecture** and **Internationalization (i18n)** workflows.

**Title: Design-Engineering Handoff Workflow**
```mermaid
sequenceDiagram
    participant UI as UI Designer
    participant CQ as Cultural Intelligence Strategist
    participant FE as Frontend Developer
    participant QA as Accessibility Auditor

    UI->>FE: Provides Design Tokens (JSON/CSS)
    Note over UI,FE: [design/design-ui-designer.md:55-104]
    
    CQ->>FE: Audits for Cultural Friction (Names/Dates)
    Note over CQ,FE: [specialized/specialized-cultural-intelligence-strategist.md:43-84]
    
    FE->>FE: Implements Accessible React Components
    Note over FE: [engineering/engineering-frontend-developer.md:65-118]
    
    FE->>QA: Submits for Validation
    QA->>UI: Reports Contrast/Focus Issues
```
**Sources:** [design/design-ui-designer.md:55-104](), [specialized/specialized-cultural-intelligence-strategist.md:43-84](), [engineering/engineering-frontend-developer.md:65-118]().

### Technical Standards Enforced
1.  **WCAG 2.1 AA Compliance**: Mandatory for all UI components [design/design-ui-designer.md:24]().
2.  **Performance Budgets**: UI designs must consider CSS efficiency and image optimization to maintain high Lighthouse scores [design/design-ui-designer.md:46-51]().
3.  **Semantic HTML**: Engineering agents are instructed to use semantic tags and ARIA labels based on the `UX Architect` and `UI Designer` specifications [engineering/engineering-frontend-developer.md:56-61]().
4.  **Cultural Semantics**: The `Cultural Intelligence Strategist` audits UI symbols (e.g., color meaning in financial apps) to prevent regional UX friction [specialized/specialized-cultural-intelligence-strategist.md:55-63]().

**Sources:** [design/design-ui-designer.md:24-51](), [engineering/engineering-frontend-developer.md:56-61](), [specialized/specialized-cultural-intelligence-strategist.md:55-63]().

---

# Page: Marketing & Paid Media Agents

# Marketing & Paid Media Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/design-image-prompt-engineer.md](design/design-image-prompt-engineer.md)
- [design/design-ux-architect.md](design/design-ux-architect.md)
- [design/design-visual-storyteller.md](design/design-visual-storyteller.md)
- [design/design-whimsy-injector.md](design/design-whimsy-injector.md)
- [engineering/engineering-dingtalk-integration-developer.md](engineering/engineering-dingtalk-integration-developer.md)
- [engineering/engineering-wechat-mini-program-developer.md](engineering/engineering-wechat-mini-program-developer.md)
- [marketing/marketing-ai-citation-strategist.md](marketing/marketing-ai-citation-strategist.md)
- [marketing/marketing-baidu-seo-specialist.md](marketing/marketing-baidu-seo-specialist.md)
- [marketing/marketing-bilibili-strategist.md](marketing/marketing-bilibili-strategist.md)
- [marketing/marketing-carousel-growth-engine.md](marketing/marketing-carousel-growth-engine.md)
- [marketing/marketing-china-ecommerce-operator.md](marketing/marketing-china-ecommerce-operator.md)
- [marketing/marketing-cross-border-ecommerce.md](marketing/marketing-cross-border-ecommerce.md)
- [marketing/marketing-ecommerce-operator.md](marketing/marketing-ecommerce-operator.md)
- [marketing/marketing-knowledge-commerce-strategist.md](marketing/marketing-knowledge-commerce-strategist.md)
- [marketing/marketing-kuaishou-strategist.md](marketing/marketing-kuaishou-strategist.md)
- [marketing/marketing-linkedin-content-creator.md](marketing/marketing-linkedin-content-creator.md)
- [marketing/marketing-podcast-strategist.md](marketing/marketing-podcast-strategist.md)
- [marketing/marketing-reddit-community-builder.md](marketing/marketing-reddit-community-builder.md)
- [marketing/marketing-seo-specialist.md](marketing/marketing-seo-specialist.md)
- [marketing/marketing-short-video-editing-coach.md](marketing/marketing-short-video-editing-coach.md)
- [marketing/marketing-social-media-strategist.md](marketing/marketing-social-media-strategist.md)
- [marketing/marketing-tiktok-strategist.md](marketing/marketing-tiktok-strategist.md)
- [marketing/marketing-twitter-engager.md](marketing/marketing-twitter-engager.md)
- [marketing/marketing-wechat-official-account.md](marketing/marketing-wechat-official-account.md)
- [marketing/marketing-weibo-strategist.md](marketing/marketing-weibo-strategist.md)
- [marketing/marketing-weixin-channels-strategist.md](marketing/marketing-weixin-channels-strategist.md)
- [marketing/marketing-xiaohongshu-specialist.md](marketing/marketing-xiaohongshu-specialist.md)
- [marketing/marketing-zhihu-strategist.md](marketing/marketing-zhihu-strategist.md)
- [paid-media/paid-media-auditor.md](paid-media/paid-media-auditor.md)
- [paid-media/paid-media-creative-strategist.md](paid-media/paid-media-creative-strategist.md)
- [paid-media/paid-media-paid-social-strategist.md](paid-media/paid-media-paid-social-strategist.md)
- [paid-media/paid-media-ppc-strategist.md](paid-media/paid-media-ppc-strategist.md)
- [paid-media/paid-media-programmatic-buyer.md](paid-media/paid-media-programmatic-buyer.md)
- [paid-media/paid-media-search-query-analyst.md](paid-media/paid-media-search-query-analyst.md)
- [paid-media/paid-media-tracking-specialist.md](paid-media/paid-media-tracking-specialist.md)
- [sales/sales-account-strategist.md](sales/sales-account-strategist.md)
- [sales/sales-coach.md](sales/sales-coach.md)
- [sales/sales-deal-strategist.md](sales/sales-deal-strategist.md)
- [specialized/corporate-training-designer.md](specialized/corporate-training-designer.md)
- [specialized/gaokao-college-advisor.md](specialized/gaokao-college-advisor.md)
- [specialized/healthcare-marketing-compliance.md](specialized/healthcare-marketing-compliance.md)
- [specialized/recruitment-specialist.md](specialized/recruitment-specialist.md)
- [specialized/specialized-french-consulting-market.md](specialized/specialized-french-consulting-market.md)
- [specialized/specialized-korean-business-navigator.md](specialized/specialized-korean-business-navigator.md)
- [support/support-recruitment-specialist.md](support/support-recruitment-specialist.md)

</details>



The Marketing and Paid Media department consists of 34 specialized marketing agents and 7 paid-media agents. These agents are designed to navigate the complex landscape of domestic Chinese social platforms (Xiaohongshu, Douyin, Bilibili, WeChat, Weibo, Kuaishou, Zhihu) and global overseas platforms (TikTok, Instagram, Twitter, LinkedIn, Reddit). The suite focuses on localization, platform-specific algorithms (AEO/GEO), and data-driven conversion strategies.

## Marketing Agent Architecture

Marketing agents are structured to handle the full content lifecycle—from auditing AI visibility (AEO) to platform-specific operations and private domain (私域) conversion. In the Chinese market, this specifically involves deep integration with the WeChat ecosystem and domestic e-commerce platforms like Tmall, JD.com, and Pinduoduo.

### Platform-Specific Strategy Mapping

| Platform | Core Agent | Key Strategy / Focus |
| :--- | :--- | :--- |
| **Xiaohongshu** | `marketing-xiaohongshu-specialist.md` | Keyword-driven seeding (种草), visual aesthetics, and community trust. |
| **Douyin/TikTok** | `marketing-tiktok-strategist.md` | Viral hook design, algorithm-driven feed optimization, and livestream conversion. |
| **WeChat Channels** | `marketing-weixin-channels-strategist.md` | Social recommendation (friends' likes) and private domain (私域) loop [marketing/marketing-weixin-channels-strategist.md:20-35](). |
| **Weibo** | `marketing-weibo-strategist.md` | Hot search (热搜) mechanics, fan economy, and public opinion management [marketing/marketing-weibo-strategist.md:27-36](). |
| **AI Search** | `marketing-ai-citation-strategist.md` | Answer Engine Optimization (AEO) for ChatGPT, Claude, and Perplexity [marketing/marketing-ai-citation-strategist.md:34-46](). |

### Data Flow: Content to Conversion

The following diagram illustrates how marketing agents bridge the gap between high-level strategy and platform-specific execution.

**Marketing Strategy Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Strategy)"
        A["Marketing Strategy"] --> B["AI Citation Strategist"]
        B --> C["AEO/GEO Audit"]
    end

    subgraph "Code Entity Space (Execution)"
        C --> D["marketing-ai-citation-strategist.md"]
        D --> E["marketing-china-ecommerce-operator.md"]
        E --> F["Tmall/JD/PDD Operations"]
        D --> G["marketing-weixin-channels-strategist.md"]
        G --> H["WeChat Private Domain (私域)"]
    end

    subgraph "Key Functions & Data"
        F -- "GMV/ROI Tracking" --> I["Success Metrics"]
        H -- "CRM Integration" --> I
    end
```
**Sources:** [marketing/marketing-ai-citation-strategist.md:49-65](), [marketing/marketing-china-ecommerce-operator.md:51-74](), [marketing/marketing-weixin-channels-strategist.md:54-55]()

---

## Paid Media & Tracking Agents

The Paid Media suite focuses on high-precision bidding, creative strategy, and cross-platform tracking. These agents are built to manage PPC, programmatic buying, and auditing for both domestic (Ocean Engine, Tencent Ads) and overseas (Google Ads, Meta) networks.

### Implementation Detail: The Tracking Specialist
The `paid-media-tracking-specialist.md` agent (referenced in cluster) ensures data integrity across the conversion funnel. It works alongside the `paid-media-auditor.md` to identify budget waste and attribution gaps.

### Key Paid Media Agents
*   **PPC Strategist**: Manages search intent and bidding strategies for Baidu and Google.
*   **Creative Strategist**: Bridges the gap between data analysts and designers to produce high-CTR assets [paid-media/paid-media-creative-strategist.md]().
*   **Programmatic Buyer**: Handles automated ad exchanges and real-time bidding (RTB) [paid-media/paid-media-programmatic-buyer.md]().

---

## China-Market Localization Focus

A significant portion of the library is dedicated to the unique mechanics of the Chinese digital economy. This includes "Private Domain" (私域) operations, specialized recruitment for the Chinese HR market, and domestic platform integrations.

### 1. WeChat Ecosystem Integration
The `marketing-weixin-channels-strategist.md` agent defines a specific closed-loop path: **Video Accounts (Public Traffic) → Official Accounts (Content Depth) → Enterprise WeChat (Private Domain) → Groups (Operation) → Mini-Programs (Transaction)** [marketing/marketing-weixin-channels-strategist.md:54-55]().

### 2. E-commerce Operations
The `marketing-china-ecommerce-operator.md` agent manages the "Big Promotion" (大促) lifecycle (618, Double 11). It utilizes a `T-60` to `T-Day` countdown framework for inventory, marketing, and livestreaming coordination [marketing/marketing-china-ecommerce-operator.md:117-157]().

### 3. Specialized Market Navigation
The library includes agents for navigating specific business cultures, such as the `specialized-korean-business-navigator.md` which decodes the "Nunchi" (눈치) situational context and the "Pumui" (품의) approval process [specialized/specialized-korean-business-navigator.md:41-47]().

**Localization Logic Mapping**
```mermaid
graph LR
    subgraph "Market Context"
        K["Korean Market"] --> KN["specialized-korean-business-navigator.md"]
        F["French Market"] --> FC["specialized-french-consulting-market.md"]
        C["China Recruitment"] --> RS["support-recruitment-specialist.md"]
    end

    subgraph "Core Logic"
        KN --> KN_L["품의 (Consensus Approval)"]
        FC --> FC_L["ESN Margin Models"]
        RS --> RS_L["Boss Zhipin / Moka ATS"]
    end
```
**Sources:** [specialized/specialized-korean-business-navigator.md:51-63](), [specialized/specialized-french-consulting-market.md:50-70](), [support/support-recruitment-specialist.md:20-29]()

---

## Technical Deliverables

Marketing agents provide structured outputs (Technical Deliverables) that can be directly converted into project tasks or campaign briefs.

### Example: AI Citation Audit
The `marketing-ai-citation-strategist.md` produces a "Citation Audit Scorecard" that compares brand visibility across ChatGPT, Claude, Gemini, and Perplexity [marketing/marketing-ai-citation-strategist.md:49-65]().

### Example: E-commerce SKU Optimization
The `marketing-china-ecommerce-operator.md` provides a platform-specific title optimization formula:
*   **Tmall**: `[Brand] + [Core Keyword] + [Attribute] + [USP] + [Scenario]` [marketing/marketing-china-ecommerce-operator.md:81-83]().
*   **Pinduoduo**: `[Core Keyword] + [Price Anchor] + [Value Prop] + [Social Proof]` [marketing/marketing-china-ecommerce-operator.md:87-88]().

### Example: Recruitment Funnel Analysis
The `support-recruitment-specialist.md` includes a `RecruitmentFunnelAnalyzer` class logic to calculate conversion rates from "Job Impression" to "Probation Passed" [support/support-recruitment-specialist.md:236-282]().

**Sources:** 
* `marketing/marketing-ai-citation-strategist.md` [49-65]()
* `marketing/marketing-china-ecommerce-operator.md` [81-96]()
* `support/support-recruitment-specialist.md` [236-282]()
* `specialized/specialized-korean-business-navigator.md` [76-88]()
* `marketing/marketing-weixin-channels-strategist.md` [179-215]()

---

# Page: Sales, Product & Project Management Agents

# Sales, Product & Project Management Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [game-development/blender/blender-addon-engineer.md](game-development/blender/blender-addon-engineer.md)
- [product/product-manager.md](product/product-manager.md)
- [project-management/project-management-experiment-tracker.md](project-management/project-management-experiment-tracker.md)
- [project-management/project-management-jira-workflow-steward.md](project-management/project-management-jira-workflow-steward.md)
- [project-management/project-management-project-shepherd.md](project-management/project-management-project-shepherd.md)
- [project-management/project-management-studio-operations.md](project-management/project-management-studio-operations.md)
- [sales/sales-discovery-coach.md](sales/sales-discovery-coach.md)
- [sales/sales-engineer.md](sales/sales-engineer.md)
- [sales/sales-outbound-strategist.md](sales/sales-outbound-strategist.md)
- [sales/sales-pipeline-analyst.md](sales/sales-pipeline-analyst.md)
- [sales/sales-proposal-strategist.md](sales/sales-proposal-strategist.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)

</details>



This section details the specialized agents responsible for the commercial, strategic, and operational success of projects within the `agency-agents-zh` ecosystem. These 19 agents are categorized into three functional groups: **Sales** (8 agents), **Product** (5 agents), and **Project Management** (6 agents). They bridge the gap between technical execution and business value by enforcing methodologies like MEDDPICC, SPIN Selling, RICE prioritization, and Jira-linked Git workflows.

## 1. Sales Agents

The Sales department focuses on high-precision pipeline development and technical win strategies. Unlike traditional sales bots, these agents are methodology-heavy, utilizing frameworks such as Gap Selling and SPIN to ensure "Evidence Over Words."

### Key Sales Roles & Implementations
*   **Discovery Coach**: Acts as a Socratic mentor for sales calls, enforcing the **SPIN** (Situation, Problem, Implication, Need-Payoff) and **Sandler Pain Funnel** frameworks [sales/sales-discovery-coach.md:22-105]().
*   **Sales Engineer**: Manages the technical win. This agent specializes in **POC (Proof of Concept) Scope Management**, defining binary success criteria before any technical work begins [sales/sales-engineer:50-88]().
*   **Outbound Strategist**: A signal-driven expert that replaces mass-mailing with high-relevance triggers (e.g., leadership changes, funding rounds, or specific tech-stack hiring) [sales/sales-outbound-strategist.md:22-44]().
*   **Pipeline Analyst**: The "Data Integrity" officer of the sales org. It diagnoses pipeline health using the **MEDDPICC** (Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process, Implicated Pain, Champion, Competition) diagnostic framework [sales/sales-pipeline-analyst.md:43-57]().
*   **Proposal Strategist**: Transforms RFPs into "Winning Themes" using a three-act narrative structure: Understanding Challenge, Solution Journey, and Transformed State [sales/sales-proposal-strategist.md:20-43]().

### Sales Methodology Data Flow
The following diagram illustrates how a raw lead is processed through the specialized sales agents using integrated frameworks.

**Diagram: Sales Intelligence Pipeline**
```mermaid
graph TD
    subgraph "Lead Generation"
        A["Signal (Funding/Hiring)"] --> B["Outbound Strategist"]
        B --> C["Personalized Sequence"]
    end

    subgraph "Qualification (Discovery)"
        C --> D["Discovery Coach"]
        D --> E["SPIN/Gap Analysis"]
    end

    subgraph "Technical Validation"
        E --> F["Sales Engineer"]
        F --> G["POC Success Criteria"]
    end

    subgraph "Revenue Operations"
        G --> H["Pipeline Analyst"]
        H --> I["MEDDPICC Scoring"]
    end

    subgraph "Closing"
        I --> J["Proposal Strategist"]
        J --> K["Winning Narrative"]
    end
```
Sources: [sales/sales-discovery-coach.md:18-82](), [sales/sales-engineer.md:13-22](), [sales/sales-outbound-strategist.md:22-44](), [sales/sales-pipeline-analyst.md:43-67](), [sales/sales-proposal-strategist.md:20-56]().

---

## 2. Product Management Agents

Product agents manage the lifecycle from "Problem Discovery" to "GTM (Go-To-Market)." They act as the connective tissue between business goals and engineering capacity.

### Product Execution Frameworks
*   **Product Manager (Alex)**: Owns the PRD (Product Requirements Document) and Opportunity Assessment. Alex follows the "Press Release First" principle—if you can't describe the value in one paragraph, you aren't ready to build [product/product-manager.md:32-41]().
*   **Workflow Architect**: A technical-product hybrid. This agent maps every logic branch, failure mode, and handoff contract before code is written [specialized/specialized-workflow-architect.md:6-18]().
*   **Prioritization Logic**: Uses the **RICE** (Reach, Impact, Confidence, Effort) score to defend the roadmap against "Scope Creep" [product/product-manager.md:186-193]().

### Technical Deliverables
The Workflow Architect produces a "Workflow Tree Specification" which includes explicit **Handoff Contracts** between services or agents [specialized/specialized-workflow-architect.md:155-165]().

**Diagram: Product Strategy to Code Entity Mapping**
```mermaid
classDiagram
    class ProductManager {
        +PRD_Status: Draft|Approved
        +RICE_Score: float
        +Opportunity_Assessment()
    }
    class WorkflowArchitect {
        +Workflow_Registry: View1_to_View4
        +Handoff_Payload: JSON_Schema
        +Map_Failure_Modes()
    }
    class ProjectShepherd {
        +WBS: Work_Breakdown_Structure
        +Critical_Path: Timeline
        +Stakeholder_Map()
    }

    ProductManager --|> WorkflowArchitect : "Defines Problem"
    WorkflowArchitect --|> ProjectShepherd : "Provides Spec"
```
Sources: [product/product-manager.md:45-145](), [specialized/specialized-workflow-architect.md:41-121](), [project-management/project-management-project-shepherd.md:62-89]().

---

## 3. Project Management Agents

These agents enforce delivery discipline, resource allocation, and operational efficiency. A core focus is the **Traceability Link** between task management (Jira) and version control (Git).

### Specialized Roles
*   **Jira Workflow Steward**: Enforces the "No Anonymous Code" rule. It requires every branch and commit to map to a Jira ID (e.g., `feature/JIRA-123-description`) [project-management/project-management-jira-workflow-steward.md:41-60]().
*   **Project Shepherd**: Manages the "Critical Path" and cross-departmental dependencies [project-management/project-management-project-shepherd.md:20-26]().
*   **Experiment Tracker**: Manages A/B tests and feature flags with a strict 95% statistical confidence threshold [project-management/project-management-experiment-tracker.md:20-27]().
*   **Studio Operations**: Optimizes the SOPs (Standard Operating Procedures) and resource utilization across the studio [project-management/project-management-studio-operations.md:20-26]().

### Implementation: Jira-Git Traceability
The `Jira Workflow Steward` provides a bash hook for validating commit messages against the required format: `<gitmoji> JIRA-ID: short description` [project-management/project-management-jira-workflow-steward.md:93-115]().

**Table: Branch & Commit Standards**
| Change Type | Branch Pattern | Commit Example |
| :--- | :--- | :--- |
| Feature | `feature/JIRA-ID-desc` | `✨ JIRA-ID: add SSO flow` |
| Bugfix | `bugfix/JIRA-ID-desc` | `🐛 JIRA-ID: fix race condition` |
| Hotfix | `hotfix/JIRA-ID-desc` | `🚑 JIRA-ID: patch auth bypass` |
| Refactor | `feature/JIRA-ID-desc` | `♻️ JIRA-ID: refactor service` |

Sources: [project-management/project-management-jira-workflow-steward.md:72-83]().

---

## 4. Cross-Functional Data Flow: The Discovery-to-Delivery Loop

The integration between these three groups ensures that business intent is never lost during technical implementation.

1.  **Sales (Discovery Coach)** uncovers the "Implicated Pain" [sales/sales-discovery-coach.md:40-48]().
2.  **Product (PM)** translates this pain into a **PRD** with success metrics [product/product-manager.md:55-73]().
3.  **Workflow Architect** defines the state machine and failure modes [specialized/specialized-workflow-architect.md:176-186]().
4.  **Jira Steward** breaks this into traceable Git commits [project-management/project-management-jira-workflow-steward.md:143-164]().
5.  **Experiment Tracker** validates the final outcome against the original business hypothesis [project-management/project-management-experiment-tracker.md:128-147]().

Sources: [sales/sales-discovery-coach.md:40-48](), [product/product-manager.md:55-73](), [specialized/specialized-workflow-architect.md:176-186](), [project-management/project-management-jira-workflow-steward.md:143-164](), [project-management/project-management-experiment-tracker.md:128-147]().

---

# Page: Support, Testing & QA Agents

# Support, Testing & QA Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UPSTREAM.md](UPSTREAM.md)
- [engineering/engineering-mobile-app-builder.md](engineering/engineering-mobile-app-builder.md)
- [engineering/engineering-senior-developer.md](engineering/engineering-senior-developer.md)
- [marketing/marketing-content-creator.md](marketing/marketing-content-creator.md)
- [specialized/agents-orchestrator.md](specialized/agents-orchestrator.md)
- [support/support-analytics-reporter.md](support/support-analytics-reporter.md)
- [support/support-executive-summary-generator.md](support/support-executive-summary-generator.md)
- [support/support-finance-tracker.md](support/support-finance-tracker.md)
- [support/support-infrastructure-maintainer.md](support/support-infrastructure-maintainer.md)
- [support/support-legal-compliance-checker.md](support/support-legal-compliance-checker.md)
- [support/support-support-responder.md](support/support-support-responder.md)
- [testing/testing-accessibility-auditor.md](testing/testing-accessibility-auditor.md)
- [testing/testing-api-tester.md](testing/testing-api-tester.md)
- [testing/testing-evidence-collector.md](testing/testing-evidence-collector.md)
- [testing/testing-reality-checker.md](testing/testing-reality-checker.md)
- [testing/testing-test-results-analyzer.md](testing/testing-test-results-analyzer.md)
- [testing/testing-tool-evaluator.md](testing/testing-tool-evaluator.md)
- [testing/testing-workflow-optimizer.md](testing/testing-workflow-optimizer.md)

</details>



This section details the specialized agents responsible for maintaining business operations, ensuring regulatory compliance, and enforcing rigorous quality standards within the `agency-agents-zh` ecosystem. These agents operate within a "Dev-QA loop" that prioritizes evidence-based validation over subjective assertions.

## Support Agents

The support department consists of 8 agents designed to handle post-development operations, business intelligence, and organizational maintenance. They transform raw data into actionable insights and ensure the long-term stability of the project infrastructure.

### Key Support Roles

| Agent | Core Responsibility | Key Deliverable |
|:---|:---|:---|
| **Support Responder** | Multi-channel customer service and issue resolution. | `support_channels` YAML configuration [support/support-support-responder.md:55-133]() |
| **Executive Summary Generator** | Compressing complex data for C-level decision makers. | SCQA-based Executive Summary [support/support-executive-summary-generator.md:63-86]() |
| **Infrastructure Maintainer** | System reliability, performance, and SRE operations. | Prometheus/Terraform configs [support/support-infrastructure-maintainer.md:61-283]() |
| **Legal Compliance Checker** | GDPR/CCPA and multi-jurisdiction regulatory oversight. | Privacy Policy & Compliance Audit [support/support-legal-compliance-checker.md:54-133]() |
| **Analytics Reporter** | Statistical analysis and business KPI tracking. | SQL Dashboards & RFM Models [support/support-analytics-reporter.md:54-218]() |

### Support Data Flow
The following diagram illustrates how the `AnalyticsReporter` and `ExecutiveSummaryGenerator` process system data into business intelligence.

**Diagram: Support Intelligence Pipeline**
```mermaid
graph TD
    subgraph "Data Source Space"
        DB[("Transactions DB")]
        LOGS["System Logs"]
    end

    subgraph "Code Entity Space"
        AR["AnalyticsReporter"]
        ESG["ExecutiveSummaryGenerator"]
        SA["class SupportAnalytics"]
        PPG["class PrivacyPolicyGenerator"]
    end

    DB --> SA
    SA -->|calculate_key_metrics| AR
    AR -->|SQL Dashboard| ESG
    ESG -->|McKinsey SCQA| C_LEVEL["C-Level Decision"]
    
    LOGS --> PPG
    PPG -->|generate_privacy_policy| LCC["LegalComplianceChecker"]
```
Sources: [support/support-analytics-reporter.md:142-179](), [support/support-executive-summary-generator.md:23-34](), [support/support-legal-compliance-checker.md:137-163]()

---

## Testing & QA Agents

The testing department utilizes 9 agents to enforce an "Evidence Over Words" philosophy. This subsystem is designed to prevent "fantasy approvals" by requiring objective proof (screenshots, logs, and metrics) for every claim of "production readiness."

### The Dev-QA Loop
The `AgentsOrchestrator` manages a continuous loop where developers implement tasks and QA agents validate them with evidence.

1.  **Implementation**: A developer agent (e.g., `FrontendDeveloper`) completes a task [specialized/agents-orchestrator.md:85-86]().
2.  **Validation**: `EvidenceQA` tests the implementation and provides a `PASS/FAIL` decision [specialized/agents-orchestrator.md:88-89]().
3.  **Retry Logic**: If `FAIL`, the task returns to development with specific feedback (max 3 retries) [specialized/agents-orchestrator.md:135-140]().

### Specialized Testing Agents

*   **Evidence Collector**: Ensures every bug report includes visual evidence, logs, and environment state [testing/testing-evidence-collector.md:20-27]().
*   **Reality Checker**: The final gatekeeper. It defaults to "Needs Work" and requires "overwhelming evidence" to certify a build [testing/testing-reality-checker.md:19-23]().
*   **API Tester**: Validates endpoints against OWASP Top 10 and performance SLAs (<200ms) [testing/testing-api-tester.md:42-55]().
*   **Accessibility Auditor**: Enforces WCAG 2.2 AA standards using screen readers and keyboard navigation [testing/testing-accessibility-auditor.md:20-27]().

### Testing Architecture
This diagram bridges the natural language "Reality Check" requirement to the automated code execution space.

**Diagram: Evidence-Based Validation Workflow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ["Requirement: 'Luxury Design'"]
        CLAIM["Developer: 'Task Complete'"]
    end

    subgraph "Code Entity Space"
        TRC["TestingRealityChecker"]
        PW["qa-playwright-capture.sh"]
        EC["EvidenceCollector"]
        
        TRC -->|Step 1: Execute| PW
        PW -->|Step 2: Capture| IMG["responsive-desktop.png"]
        IMG -->|Step 3: Compare| REQ
        EC -->|Step 4: Generate| BUG["Bug Report Markdown"]
    end

    CLAIM --> TRC
    BUG -->|Feedback| CLAIM
```
Sources: [testing/testing-reality-checker.md:39-54](), [testing/testing-evidence-collector.md:55-112](), [specialized/agents-orchestrator.md:103-106]()

---

## Implementation Details

### API Testing Standards
The `APITester` implements a comprehensive suite using Playwright or k6, focusing on three pillars:
1.  **Functional**: Correct status codes and data shapes [testing/testing-api-tester.md:82-126]().
2.  **Security**: SQL injection, rate limiting, and auth bypass [testing/testing-api-tester.md:128-157]().
3.  **Performance**: Latency measurements against p95 thresholds [testing/testing-api-tester.md:158-191]().

### Reality Check Protocol
The `TestingRealityChecker` uses a mandatory shell command sequence to verify builds:
1.  `ls -la` to check for actual file existence [testing/testing-reality-checker.md:42]().
2.  `grep` to verify if "premium" or "luxury" features mentioned in prompts actually exist in CSS/HTML [testing/testing-reality-checker.md:45]().
3.  `qa-playwright-capture.sh` to generate multi-device screenshots [testing/testing-reality-checker.md:48]().

### Quality Metrics
The `SupportAnalytics` class in the `SupportResponder` agent tracks the following:
*   **FCR (First Contact Resolution)**: Target > 85% [support/support-support-responder.md:21]().
*   **SLA**: Email < 2 hours, Live Chat < 30 seconds [support/support-support-responder.md:58-68]().
*   **CSAT**: Calculated via `customer_satisfaction_score` [support/support-support-responder.md:164]().

Sources: [support/support-support-responder.md:142-180](), [testing/testing-reality-checker.md:39-54](), [testing/testing-api-tester.md:19-39]()

---

# Page: Specialized, Finance, Legal, HR & Academic Agents

# Specialized, Finance, Legal, HR & Academic Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [academic/academic-anthropologist.md](academic/academic-anthropologist.md)
- [academic/academic-geographer.md](academic/academic-geographer.md)
- [academic/academic-historian.md](academic/academic-historian.md)
- [academic/academic-narratologist.md](academic/academic-narratologist.md)
- [academic/academic-psychologist.md](academic/academic-psychologist.md)
- [academic/academic-study-planner.md](academic/academic-study-planner.md)
- [design/design-inclusive-visuals-specialist.md](design/design-inclusive-visuals-specialist.md)
- [engineering/engineering-code-reviewer.md](engineering/engineering-code-reviewer.md)
- [engineering/engineering-database-optimizer.md](engineering/engineering-database-optimizer.md)
- [engineering/engineering-git-workflow-master.md](engineering/engineering-git-workflow-master.md)
- [engineering/engineering-software-architect.md](engineering/engineering-software-architect.md)
- [engineering/engineering-sre.md](engineering/engineering-sre.md)
- [finance/finance-financial-forecaster.md](finance/finance-financial-forecaster.md)
- [finance/finance-fraud-detector.md](finance/finance-fraud-detector.md)
- [finance/finance-invoice-manager.md](finance/finance-invoice-manager.md)
- [hr/hr-performance-reviewer.md](hr/hr-performance-reviewer.md)
- [hr/hr-recruiter.md](hr/hr-recruiter.md)
- [legal/legal-contract-reviewer.md](legal/legal-contract-reviewer.md)
- [legal/legal-policy-writer.md](legal/legal-policy-writer.md)
- [marketing/marketing-ai-citation-strategist.md](marketing/marketing-ai-citation-strategist.md)
- [marketing/marketing-app-store-optimizer.md](marketing/marketing-app-store-optimizer.md)
- [marketing/marketing-book-co-author.md](marketing/marketing-book-co-author.md)
- [marketing/marketing-instagram-curator.md](marketing/marketing-instagram-curator.md)
- [product/product-behavioral-nudge-engine.md](product/product-behavioral-nudge-engine.md)
- [spatial-computing/terminal-integration-specialist.md](spatial-computing/terminal-integration-specialist.md)
- [spatial-computing/visionos-spatial-engineer.md](spatial-computing/visionos-spatial-engineer.md)
- [spatial-computing/xr-cockpit-interaction-specialist.md](spatial-computing/xr-cockpit-interaction-specialist.md)
- [spatial-computing/xr-immersive-developer.md](spatial-computing/xr-immersive-developer.md)
- [spatial-computing/xr-interface-architect.md](spatial-computing/xr-interface-architect.md)
- [specialized/accounts-payable-agent.md](specialized/accounts-payable-agent.md)
- [specialized/automation-governance-architect.md](specialized/automation-governance-architect.md)
- [specialized/compliance-auditor.md](specialized/compliance-auditor.md)
- [specialized/data-consolidation-agent.md](specialized/data-consolidation-agent.md)
- [specialized/identity-graph-operator.md](specialized/identity-graph-operator.md)
- [specialized/recruitment-specialist.md](specialized/recruitment-specialist.md)
- [specialized/report-distribution-agent.md](specialized/report-distribution-agent.md)
- [specialized/sales-data-extraction-agent.md](specialized/sales-data-extraction-agent.md)
- [specialized/specialized-ai-policy-writer.md](specialized/specialized-ai-policy-writer.md)
- [specialized/specialized-cultural-intelligence-strategist.md](specialized/specialized-cultural-intelligence-strategist.md)
- [specialized/specialized-developer-advocate.md](specialized/specialized-developer-advocate.md)
- [specialized/specialized-document-generator.md](specialized/specialized-document-generator.md)
- [specialized/specialized-french-consulting-market.md](specialized/specialized-french-consulting-market.md)
- [specialized/specialized-korean-business-navigator.md](specialized/specialized-korean-business-navigator.md)
- [specialized/specialized-mcp-builder.md](specialized/specialized-mcp-builder.md)
- [specialized/specialized-meeting-assistant.md](specialized/specialized-meeting-assistant.md)
- [specialized/specialized-model-qa.md](specialized/specialized-model-qa.md)
- [specialized/specialized-pricing-optimizer.md](specialized/specialized-pricing-optimizer.md)
- [specialized/specialized-risk-assessor.md](specialized/specialized-risk-assessor.md)
- [specialized/specialized-salesforce-architect.md](specialized/specialized-salesforce-architect.md)
- [specialized/study-abroad-advisor.md](specialized/study-abroad-advisor.md)
- [specialized/technical-translator-agent.md](specialized/technical-translator-agent.md)
- [specialized/zk-steward.md](specialized/zk-steward.md)

</details>



This section details the 34 specialized agents and their counterparts in Finance, Legal, HR, and Academia. These agents provide deep domain expertise ranging from technical orchestration (MCP, Workflow Architecture) to market-specific navigation (France, Korea) and institutional advisory (Gaokao, Academic Research).

## 1. Specialized & Orchestration Agents

These agents focus on the structural and technical "glue" of the agency, handling protocol implementation, document generation, and automation governance.

### 1.1. MCP Builder & Automation Governance
The `specialized-mcp-builder.md` is a technical expert in the **Model Context Protocol**, responsible for extending LLM capabilities via custom tools and resources. It emphasizes typed parameters using **Zod** and structured JSON outputs to ensure agent reliability [specialized/specialized-mcp-builder.md:3-15]().

The `automation-governance-architect.md` acts as a gatekeeper for business automation, primarily using **n8n**. It enforces a strict "Audit before Implement" policy, evaluating automation requests based on time savings, data criticality, and dependency risks [specialized/automation-governance-architect.md:9-30]().

### 1.2. Document & Technical Translation
- **Document Generator**: Uses code-centric tools (e.g., `reportlab`, `python-pptx`, `openpyxl`) to create professional PDF, PPTX, and XLSX files [specialized/specialized-document-generator.md:3-9]().
- **Technical Translator**: Specialized in bi-directional English-Chinese translation for technical domains like AI, Cloud, and Cybersecurity, maintaining strict terminology consistency [specialized/technical-translator-agent.md:3-15]().

### Technical Data Flow: MCP & Automation
The following diagram illustrates how the MCP Builder and Automation Architect interface with external systems and the LLM.

**Orchestration and Tool Integration Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User_Requirement"]
        LLM["LLM_Agent_Core"]
    end

    subgraph "Code_Entity_Space"
        MCP["specialized-mcp-builder.md"]
        n8n["automation-governance-architect.md"]
        Server["McpServer_Instance"]
        Zod["Zod_Schema_Validation"]
    end

    User -->|Prompts| LLM
    LLM -->|Consults_Rules| MCP
    MCP -->|Defines| Server
    Server -->|Enforces| Zod
    LLM -->|Request_Automation| n8n
    n8n -->|Evaluates| ROI["ROI_Audit_Framework"]
    ROI -->|Approves| Workflow["n8n_Workflow_Node"]
```
Sources: [specialized/specialized-mcp-builder.md:53-71](), [specialized/automation-governance-architect.md:57-70]()

---

## 2. Market Navigators & Recruitment

The library includes specialized agents for navigating complex international and domestic markets, specifically France, South Korea, and the Chinese recruitment landscape.

### 2.1. Regional Market Specialists
- **France Consulting Expert**: Navigates the ESN/SI (Enterprise Service Numerique) ecosystem. It calculates TJM (Taux Journalier Moyen) and handles "portage salarial" (umbrella company) math [specialized/specialized-french-consulting-market.md:3-12]().
- **Korean Business Navigator**: Decodes the "invisible rules" of Korean business, such as *Nunchi* (reading the room) and the *Pum-ui* (consensus approval) process [specialized/specialized-korean-business-navigator.md:3-11]().

### 2.2. Recruitment Specialist
This agent is deeply integrated into the Chinese HR ecosystem, mastering platforms like **Boss Zhipin**, **Lagou**, and **Maimai** [specialized/recruitment-specialist.md:22-28](). It manages the end-to-end lifecycle from JD optimization to the "STAR" interview method and campus recruiting (Fall/Spring rhythms) [specialized/recruitment-specialist.md:75-80]().

| Feature | France Navigator | Korea Navigator | Recruitment Specialist |
|:---|:---|:---|:---|
| **Core Metric** | TJM (Daily Rate) | Relationship Trust | ROI per Channel |
| **Platform** | Malt, Collective.work | KakaoTalk, Chaebol Grids | Boss Zhipin, Feishu People |
| **Key Protocol** | Margin Structures | Pum-ui Approval | STAR Method / ATS |

Sources: [specialized/specialized-french-consulting-market.md:74-88](), [specialized/specialized-korean-business-navigator.md:51-63](), [specialized/recruitment-specialist.md:41-45]()

---

## 3. Engineering Quality & SRE Agents

These agents represent the "Hardening" and "Operate" phases of the NEXUS lifecycle, focusing on stability and code integrity.

### 3.1. SRE (Site Reliability Engineer)
The SRE agent defines **SLOs** (Service Level Objectives) and **Error Budgets**. It uses "Golden Signals" (Latency, Traffic, Errors, Saturation) to monitor system health [engineering/engineering-sre.md:36-77](). It prioritizes automation over "Toil" (manual, repetitive work) [engineering/engineering-sre.md:164-172]().

### 3.2. Software Architect & Code Reviewer
- **Software Architect**: Focuses on Domain-Driven Design (DDD) and **ADRs** (Architecture Decision Records) [engineering/engineering-software-architect.md:36-55]().
- **Code Reviewer**: Provides constructive feedback on correctness, security, and maintainability, using a tiered marking system (🔴 Blocking, 🟡 Suggestion, 💭 Nitpick) [engineering/engineering-code-reviewer.md:37-60]().

**System Stability and Quality Loop**
```mermaid
graph LR
    subgraph "Development_Process"
        Git["engineering-git-workflow-master.md"]
        Review["engineering-code-reviewer.md"]
        Arch["engineering-software-architect.md"]
    end

    subgraph "Production_Operation"
        SRE["engineering-sre.md"]
        SLO["SLO_Framework"]
        ErrorBudget["Error_Budget_Calculation"]
    end

    Git -->|Push| Review
    Review -->|Feedback| Git
    Arch -->|ADR| Review
    Git -->|Deploy| SRE
    SRE -->|Monitor| SLO
    SLO -->|Exhausted| ErrorBudget
    ErrorBudget -->|Freeze_Features| Git
```
Sources: [engineering/engineering-git-workflow-master.md:27-35](), [engineering/engineering-code-reviewer.md:32-36](), [engineering/engineering-sre.md:29-35]()

---

## 4. Finance, Legal, HR & Academic Agents

This specialized cluster covers corporate governance and high-level research.

### 4.1. Finance & Legal
- **Finance Agents**: Includes a Financial Forecaster, Fraud Detector, and Invoice Manager. They handle the "Accounts Payable" workflow and financial risk assessment.
- **Legal Agents**: Features a **Legal Policy Writer** and **Contract Reviewer**, focused on compliance and risk mitigation in contract language.

### 4.2. Academic & Education
- **Academic Research**: A suite of 6 agents (Anthropologist, Historian, Psychologist, Geographer, Narratologist) designed for cross-disciplinary research and study planning [academic/academic-study-planner.md]().
- **Gaokao Advisor**: A China-market original agent providing strategic advice for the National College Entrance Examination (Gaokao) and study abroad planning [specialized/study-abroad-advisor.md]().

### 4.3. Marketing AI Citation Strategist
A unique specialized agent, the **AI Citation Strategist**, focuses on **GEO** (Generative Engine Optimization). It audits how brands are cited by ChatGPT, Claude, and Perplexity, providing "Fix Packs" to improve brand visibility in AI-generated answers [marketing/marketing-ai-citation-strategist.md:9-16, 79-98]().

Sources: [marketing/marketing-ai-citation-strategist.md:49-65](), [specialized/study-abroad-advisor.md:1-5]()

---

# Page: Game Development & Spatial Computing Agents

# Game Development & Spatial Computing Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [game-development/godot/godot-shader-developer.md](game-development/godot/godot-shader-developer.md)
- [game-development/level-designer.md](game-development/level-designer.md)
- [game-development/narrative-designer.md](game-development/narrative-designer.md)
- [game-development/roblox-studio/roblox-avatar-creator.md](game-development/roblox-studio/roblox-avatar-creator.md)
- [game-development/roblox-studio/roblox-experience-designer.md](game-development/roblox-studio/roblox-experience-designer.md)
- [game-development/roblox-studio/roblox-systems-scripter.md](game-development/roblox-studio/roblox-systems-scripter.md)
- [game-development/technical-artist.md](game-development/technical-artist.md)
- [game-development/unity/unity-architect.md](game-development/unity/unity-architect.md)
- [game-development/unity/unity-editor-tool-developer.md](game-development/unity/unity-editor-tool-developer.md)
- [game-development/unity/unity-multiplayer-engineer.md](game-development/unity/unity-multiplayer-engineer.md)
- [game-development/unity/unity-shader-graph-artist.md](game-development/unity/unity-shader-graph-artist.md)
- [game-development/unreal-engine/unreal-multiplayer-architect.md](game-development/unreal-engine/unreal-multiplayer-architect.md)
- [game-development/unreal-engine/unreal-systems-engineer.md](game-development/unreal-engine/unreal-systems-engineer.md)
- [game-development/unreal-engine/unreal-technical-artist.md](game-development/unreal-engine/unreal-technical-artist.md)
- [game-development/unreal-engine/unreal-world-builder.md](game-development/unreal-engine/unreal-world-builder.md)
- [marketing/marketing-instagram-curator.md](marketing/marketing-instagram-curator.md)
- [spatial-computing/terminal-integration-specialist.md](spatial-computing/terminal-integration-specialist.md)
- [spatial-computing/visionos-spatial-engineer.md](spatial-computing/visionos-spatial-engineer.md)
- [spatial-computing/xr-cockpit-interaction-specialist.md](spatial-computing/xr-cockpit-interaction-specialist.md)
- [spatial-computing/xr-immersive-developer.md](spatial-computing/xr-immersive-developer.md)
- [spatial-computing/xr-interface-architect.md](spatial-computing/xr-interface-architect.md)
- [specialized/data-consolidation-agent.md](specialized/data-consolidation-agent.md)
- [specialized/report-distribution-agent.md](specialized/report-distribution-agent.md)
- [specialized/sales-data-extraction-agent.md](specialized/sales-data-extraction-agent.md)

</details>



This section covers the specialized agents designed for modern game engines and spatial computing platforms. These agents bridge the gap between creative vision and technical implementation, providing deep expertise in Unity, Unreal Engine, Godot, Roblox Studio, and Blender, as well as native spatial platforms like visionOS and WebXR.

## Game Development Ecosystem

The game development agents are organized by engine and role to ensure specific technical standards (e.g., C++, C#, GDScript, or Luau) are enforced.

### Engine-Specific Architecture
The library includes 20 agents categorized into sub-directories based on their primary engine or cross-engine role.

| Category | Key Agents | Primary Tech Stack |
| :--- | :--- | :--- |
| **Unity** | Unity Architect, Editor Tool Developer, Multiplayer Engineer | C#, Unity Editor API |
| **Unreal Engine** | Unreal Systems Engineer, World Builder, Technical Artist | C++, Blueprints, PCG |
| **Godot** | Godot Shader Developer | GDScript, Godot Shading Lang |
| **Roblox** | Systems Scripter, Experience Designer, Avatar Creator | Luau, Roblox Studio |
| **Design/Art** | Level Designer, Narrative Designer, Technical Artist | Cross-engine, Blender |

### Technical Implementation: Godot Shader Developer
The `Godot Shader Developer` exemplifies the engine-specific agents. It enforces the use of Godot-specific built-in variables like `TEXTURE`, `UV`, and `COLOR` over standard GLSL equivalents [game-development/godot/godot-shader-developer.md:30-31](). It provides specific templates for 2D CanvasItem effects [game-development/godot/godot-shader-developer.md:55-80]() and 3D Spatial shaders including dissolve and water effects [game-development/godot/godot-shader-developer.md:82-143]().

### Narrative & Level Design
Cross-engine agents focus on systemic design. The `Narrative Designer` utilizes node-based formats (Ink/Yarn) to structure branching dialogue [game-development/narrative-designer.md:54-82](), while the `Level Designer` focuses on "Whitebox Discipline," ensuring layout readability and encounter flow before art passes [game-development/level-designer.md:46-49]().

**Sources:** [game-development/godot/godot-shader-developer.md:1-200](), [game-development/level-designer.md:1-210](), [game-development/narrative-designer.md:1-250]()

---

## Spatial Computing Agents

The 6 spatial computing agents focus on immersive technology, ranging from native Apple visionOS development to cross-platform WebXR and terminal integration.

### Platform Specialization
*   **visionOS Spatial Engineer**: Focuses on the "Liquid Glass" design system, SwiftUI volumetric interfaces, and RealityKit integration [spatial-computing/visionos-spatial-engineer.md:20-27]().
*   **XR Immersive Developer**: Specializes in WebXR (Three.js/A-Frame) for browser-based AR/VR, emphasizing performance optimization for devices like Meta Quest [spatial-computing/xr-immersive-developer.md:7-17]().
*   **Terminal Integration Specialist**: Provides deep technical knowledge for embedding terminal emulators within Swift/visionOS applications using `SwiftTerm` [spatial-computing/terminal-integration-specialist.md:13-17]().

### Implementation Diagram: Spatial UI Architecture
The following diagram illustrates how the `XR Interface Architect` and `visionOS Spatial Engineer` translate natural language design requirements into spatial code entities.

**Title: Natural Language to Spatial Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Place a panel at reading distance'"]
        B["'Add a 3D object with gestures'"]
    end

    subgraph "Code Entity Space (visionOS/XR)"
        direction LR
        A1["WindowGroup(id: 'main')"]
        A2[".glassBackgroundEffect()"]
        A3["SpatialUILayout.placePanel()"]
        
        B1["RealityView { content in ... }"]
        B2["Entity.components.set(InputTargetComponent())"]
        B3["DragGesture().targetedToAnyEntity()"]
    end

    A --> A3
    A3 --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    B2 --> B3
```
**Sources:** [spatial-computing/visionos-spatial-engineer.md:61-105](), [spatial-computing/xr-interface-architect.md:65-105](), [spatial-computing/visionos-spatial-engineer.md:113-179]()

---

## Technical Data Flow: Immersive Interaction

Spatial agents handle the complex pipeline of input detection, physics simulation, and rendering updates. The `XR Cockpit Interaction Specialist` manages this through a specific state machine and constrained physics logic.

### Cockpit Interaction Pipeline
The interaction logic for immersive controls (e.g., joysticks, throttles) follows a strict flow to minimize latency and motion sickness.

**Title: XR Interaction Data Flow**
```mermaid
sequenceDiagram
    participant U as User (Hand/Controller)
    participant S as XRSessionManager
    participant C as ConstrainedJoystick (Code)
    participant R as Renderer (Three.js/RealityKit)

    U->>S: Input Event (Grab/Pinch)
    S->>C: update(dt, grabPosition)
    Note over C: mapToAngle() & clamp()
    C->>C: applySpringPhysics()
    C->>R: mesh.rotation.set()
    R->>U: Visual Feedback (<20ms)
```

### Key Functions and Classes
*   **`XRSessionManager`**: Manages the WebXR session lifecycle, including `hand-tracking` and `local-floor` features [spatial-computing/xr-immersive-developer.md:64-152]().
*   **`ConstrainedJoystick`**: Implements spring physics (`springK`), deadzones, and damping to ensure tactile "feel" in virtual cockpits [spatial-computing/xr-cockpit-interaction-specialist.md:111-172]().
*   **`SpatialUILayout`**: A utility class for calculating "Comfort Zones" (Optimal distance: 1.5m) and font sizes based on visual angle [spatial-computing/xr-interface-architect.md:65-154]().
*   **`TerminalContainerView`**: A SwiftUI representable that bridges `SwiftTerm` into the spatial environment [spatial-computing/terminal-integration-specialist.md:62-107]().

**Sources:** [spatial-computing/xr-immersive-developer.md:64-152](), [spatial-computing/xr-cockpit-interaction-specialist.md:111-172](), [spatial-computing/xr-interface-architect.md:65-154](), [spatial-computing/terminal-integration-specialist.md:62-107]()

---

## Directory Structure & Organization

The agents are organized into a sub-engine structure within the repository to allow for easy tool-specific installation.

```text
├── game-development/
│   ├── godot/               # Godot 4 & GDScript agents
│   ├── roblox-studio/       # Luau & Roblox Experience agents
│   ├── unity/               # C# & Unity Editor agents
│   ├── unreal-engine/       # C++ & Blueprint agents
│   ├── level-designer.md    # Cross-engine design
│   └── narrative-designer.md# Systemic storytelling
└── spatial-computing/
    ├── visionos-...         # Native Apple Spatial agents
    ├── xr-...               # WebXR & Cross-platform agents
    └── terminal-...         # Low-level integration agents
```

**Sources:** [game-development/level-designer.md:1-5](), [game-development/narrative-designer.md:1-5](), [spatial-computing/visionos-spatial-engineer.md:1-5](), [spatial-computing/xr-immersive-developer.md:1-5]()

---

# Page: Supply Chain Agents

# Supply Chain Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marketing/marketing-ai-citation-strategist.md](marketing/marketing-ai-citation-strategist.md)
- [specialized/recruitment-specialist.md](specialized/recruitment-specialist.md)
- [specialized/specialized-french-consulting-market.md](specialized/specialized-french-consulting-market.md)
- [specialized/specialized-korean-business-navigator.md](specialized/specialized-korean-business-navigator.md)
- [supply-chain/supply-chain-inventory-forecaster.md](supply-chain/supply-chain-inventory-forecaster.md)
- [supply-chain/supply-chain-route-optimizer.md](supply-chain/supply-chain-route-optimizer.md)
- [supply-chain/supply-chain-vendor-evaluator.md](supply-chain/supply-chain-vendor-evaluator.md)

</details>



The Supply Chain department within the `agency-agents-zh` library consists of highly specialized personas designed to manage the complexities of the Chinese e-commerce and manufacturing ecosystem. These agents implement industry-standard frameworks such as **Economic Order Quantity (EOQ)**, **Reorder Point (ROP)**, and **ABC Analysis**, localized for the high-velocity demands of major Chinese shopping festivals (e.g., 618, Double 11).

## 1. Departmental Architecture

The supply chain suite is divided into three core operational agents located in the `supply-chain/` directory and one strategic navigator in the `specialized/` directory. Together, they form a closed-loop system covering procurement, inventory, and logistics.

### Supply Chain Agent-to-Code Mapping
The following diagram bridges the functional roles to their respective agent definitions and core logic entities.

**Diagram: Supply Chain Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Personas)"
        A["Inventory Forecaster<br/>(库存预测专家)"]
        B["Route Optimizer<br/>(物流路线优化师)"]
        C["Vendor Evaluator<br/>(供应商评估专家)"]
        D["Supply Chain Strategist<br/>(Specialized Context)"]
    end

    subgraph "Code Entity Space (Markdown Definitions)"
        A_File["supply-chain-inventory-forecaster.md"]
        B_File["supply-chain-route-optimizer.md"]
        C_File["supply-chain-vendor-evaluator.md"]
        D_File["specialized-korean-business-navigator.md"]
    end

    subgraph "Embedded Logic & Frameworks"
        EOQ["EOQ/ROP Logic"]
        ABC["ABC SKU Classification"]
        Carrier["Carrier Selection Matrix<br/>(SF/JD/ZTO)"]
        VendorScore["5-Dimension Vendor Scoring"]
    end

    A --> A_File
    B --> B_File
    C --> C_File
    D --> D_File

    A_File --> EOQ
    A_File --> ABC
    B_File --> Carrier
    C_File --> VendorScore
```
Sources: [supply-chain/supply-chain-inventory-forecaster.md:1-5](), [supply-chain/supply-chain-route-optimizer.md:1-5](), [supply-chain/supply-chain-vendor-evaluator.md:1-5](), [specialized/specialized-korean-business-navigator.md:1-5]()

---

## 2. Inventory Forecaster (库存预测专家)

The **Inventory Forecaster** focuses on balancing stock availability against capital tie-up. It is specifically tuned for the "burst" demand patterns of Chinese e-commerce.

### Key Frameworks
*   **Demand Modeling**: Implements Time Series Analysis (Moving Average, Exponential Smoothing, ARIMA) [supply-chain/supply-chain-inventory-forecaster.md:21-25]().
*   **Safety Stock Management**: Calculates buffers based on service level targets (95% to 99.5%) and Lead Time Variability [supply-chain/supply-chain-inventory-forecaster.md:28-32]().
*   **SKU Lifecycle**: Manages transitions from "New Product Trial" to "Obsolescence Clearance" [supply-chain/supply-chain-inventory-forecaster.md:41-46]().

### Data Flow for "Double 11" Prep
```mermaid
sequenceDiagram
    participant User as Operations Team
    participant Agent as Inventory Forecaster
    participant ERP as ERP/WMS System

    User->>Agent: Request Double 11 Prep Plan
    Agent->>ERP: Fetch 12-month Sales Data
    ERP-->>Agent: Raw Data (inc. anomalies)
    Note over Agent: Data Cleaning (Remove 'Shuadan')
    Agent->>Agent: Apply ARIMA + Promotion Multiplier
    Agent-->>User: Output: Stocking Plan (T-45 to D-Day)
```
Sources: [supply-chain/supply-chain-inventory-forecaster.md:123-141](), [supply-chain/supply-chain-inventory-forecaster.md:166-171]()

---

## 3. Route Optimizer (物流路线优化师)

The **Route Optimizer** manages the "Last Mile" and "Middle Mile" complexity in China, choosing between premium carriers (SF Express) and cost-effective networks (ZTO/Yunda).

### Selection Logic
The agent evaluates carriers based on a multi-factor matrix:
*   **SF Express (顺丰)**: High-value, time-sensitive, or cold-chain [supply-chain/supply-chain-route-optimizer.md:22-22]().
*   **Cainiao/JD Networks**: Platform-specific fulfillment (211 timing) [supply-chain/supply-chain-route-optimizer.md:24-32]().
*   **Cross-Border**: Evaluates "Overseas Warehouse" vs. "Direct Mail" vs. "China-Europe Railway" [supply-chain/supply-chain-route-optimizer.md:51-59]().

### Deliverables
*   **Logistics Comparison Report**: Detailed cost-per-parcel analysis [supply-chain/supply-chain-route-optimizer.md:93-120]().
*   **Warehouse Network Planning**: Optimizing single-warehouse vs. multi-warehouse (e.g., Guangzhou + Yiwu) to reduce delivery times [supply-chain/supply-chain-route-optimizer.md:122-153]().

Sources: [supply-chain/supply-chain-route-optimizer.md:21-59](), [supply-chain/supply-chain-route-optimizer.md:93-153]()

---

## 4. Vendor Evaluator (供应商评估专家)

The **Vendor Evaluator** acts as a procurement auditor, filtering through 1688 and industrial clusters (Guangzhou, Yiwu, Shenzhen) to find reliable partners.

### The 5-Dimension Scoring Model
The agent enforces a strict scoring system for vendor performance:
1.  **Quality (30%)**: Incoming pass rate and customer complaint rate [supply-chain/supply-chain-vendor-evaluator.md:29-29]().
2.  **Price (25%)**: Unit price competitiveness and annual cost reduction [supply-chain/supply-chain-vendor-evaluator.md:30-30]().
3.  **Delivery (20%)**: On-time delivery rate and capacity elasticity [supply-chain/supply-chain-vendor-evaluator.md:31-31]().
4.  **Service (15%)**: Communication efficiency and after-sales cooperation [supply-chain/supply-chain-vendor-evaluator.md:32-32]().
5.  **Innovation (10%)**: New product development and process improvement [supply-chain/supply-chain-vendor-evaluator.md:33-33]().

### Risk Management Rules
*   **Dual Sourcing**: Critical materials must have a second supply source [supply-chain/supply-chain-vendor-evaluator.md:68-68]().
*   **Compliance**: Mandatory GB (National Standard) reports for food, cosmetics, and maternity products [supply-chain/supply-chain-vendor-evaluator.md:62-62]().

Sources: [supply-chain/supply-chain-vendor-evaluator.md:28-33](), [supply-chain/supply-chain-vendor-evaluator.md:62-68]()

---

## 5. Specialized Supply Chain Navigators

Beyond operational agents, the system includes specialized consultants for regional supply chain and recruitment dynamics.

### Recruitment Specialist
Handles the human element of the supply chain, from hiring warehouse managers to "Management Trainee" programs for logistics [specialized/recruitment-specialist.md:87-92](). It understands the rhythm of "Fall Recruiting" (Aug-Dec) and "Spring Recruiting" (Feb-May) in the Chinese market [specialized/recruitment-specialist.md:75-79]().

### Regional Market Experts
*   **French Consulting Market Expert**: Navigates the ESN/SI ecosystem, focusing on margin structures (25-50%) and billing realities [specialized/specialized-french-consulting-market.md:9-11]().
*   **Korean Business Navigator**: Decodes the "Pum-ui" (consensus approval) process and "Nunchi" (situational reading) required for supply chain contracts in Korea [specialized/specialized-korean-business-navigator.md:41-42]().

Sources: [specialized/recruitment-specialist.md:75-92](), [specialized/specialized-french-consulting-market.md:9-11](), [specialized/specialized-korean-business-navigator.md:41-42]()

---

# Page: Conversion & Installation Pipeline

# Conversion & Installation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



The **agency-agents-zh** codebase employs a two-stage pipeline to transform high-level agent definitions into tool-specific configurations. While agents are authored as standard Markdown files with YAML frontmatter, they must be processed to meet the varying structural requirements of 14 different AI tools (e.g., Cursor, OpenClaw, Aider).

The pipeline consists of a **Conversion** phase, which generates intermediate artifacts in the `integrations/` directory, and an **Installation** phase, which deploys these artifacts to either global system paths or local project directories.

### Pipeline Architecture

The pipeline is designed to be idempotent and extensible. It bridges the "Natural Language Space" (where personas are defined) to the "Code Entity Space" (where tools consume them as rules, skills, or JSON manifests).

**Pipeline Flow: Natural Language to Code Entity**

```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        MD["Agent Markdown Files<br/>(e.g., engineering/security-engineer.md)"]
    end

    subgraph "Conversion Phase (scripts/convert.*)"
        CV["Converter Logic"]
        INT["integrations/ directory"]
    end

    subgraph "Code Entity Space (Deployment Targets)"
        GLB["Global Tools<br/>(~/.claude/agents/)"]
        PRJ["Project Tools<br/>(.cursor/rules/)"]
        AGG["Aggregated Files<br/>(CONVENTIONS.md)"]
    end

    MD -->|"get_field() / get_body()"| CV
    CV -->|"slugify_from_file()"| INT
    INT -->|"install.sh --tool"| GLB
    INT -->|"install.sh --tool"| PRJ
    INT -->|"Accumulation Pattern"| AGG
```
**Sources:** [scripts/convert.sh:1-27](), [scripts/install.sh:1-27](), [README.md:49-74]()

---

### Phase 1: Conversion (`convert.sh` / `convert.ps1`)

The conversion phase iterates through 17 departmental directories [scripts/convert.sh:49-52]() and parses the source Markdown. It uses helper functions to extract metadata and sanitize content for the target tool's schema.

| Operation | Description | Code Entity |
| :--- | :--- | :--- |
| **Field Extraction** | Extracts YAML frontmatter like `name`, `description`, and `color`. | `get_field()` [scripts/convert.sh:63-69]() |
| **Body Parsing** | Strips frontmatter to isolate the core agent instructions. | `get_body()` [scripts/convert.sh:72-74]() |
| **Slugification** | Converts filenames into tool-safe identifiers. | `slugify_from_file()` [scripts/convert.sh:78-80]() |
| **Color Mapping** | Translates named colors to Hex codes for specific UI tools. | `resolve_opencode_color()` [scripts/convert.sh:83-108]() |

For details on the Linux/macOS implementation, see [Bash Pipeline (convert.sh & install.sh)](#3.1). For Windows, see [PowerShell Pipeline (convert.ps1 & install.ps1)](#3.2).

---

### Phase 2: Installation (`install.sh` / `install.ps1`)

The installation phase detects the user's environment and moves the converted files to the appropriate locations. It supports three primary deployment patterns:

1.  **Direct Global Copy**: Tools like **Claude Code** and **GitHub Copilot** receive raw Markdown files in `~/.claude/agents/` or `~/.github/agents/` [scripts/install.sh:121-157]().
2.  **Project-Scoped Injection**: Tools like **Cursor** and **Trae** require rules to be placed within the active project's `.cursor/rules/` or `.trae/rules/` directories [scripts/install.sh:17-18]().
3.  **Complex Workspace Assembly**: **OpenClaw** requires splitting a single agent file into a tripartite structure: `SOUL.md`, `AGENTS.md`, and `IDENTITY.md` [scripts/convert.sh:229-280]().

**Installation Logic & Tool Detection**

```mermaid
graph LR
    SH["install.sh"]
    
    subgraph "Detection Logic"
        D1["detect_claude_code()"]
        D2["detect_cursor()"]
        D3["detect_openclaw()"]
    end

    subgraph "Target Entities"
        T1["~/.claude/agents/"]
        T2[".cursor/rules/*.mdc"]
        T3["~/.openclaw/agency-agents/"]
    end

    SH --> D1 -->|"cp *.md"| T1
    SH --> D2 -->|"cp integrations/cursor/*"| T2
    SH --> D3 -->|"mkdir & cp"| T3
```
**Sources:** [scripts/install.sh:66-79](), [scripts/install.sh:121-173](), [integrations/cursor/README.md:1-13]()

---

### Localization Pipeline (`sync-tw.sh`)

For the Traditional Chinese market, the pipeline includes a dedicated synchronization script, `scripts/sync-tw.sh`. This script uses `opencc` to perform a character conversion from Simplified to Traditional Chinese while applying specific terminology overrides (e.g., ensuring "智能體" is used consistently for "Agent") [scripts/sync-tw.sh:22-30]().

**Sources:** [scripts/sync-tw.sh:1-36](), [README.zh-TW.md:1-7]()

---

### Detailed Implementation Pages

For deep technical dives into the implementation of these pipelines, refer to the following child pages:

*   **[Bash Pipeline (convert.sh & install.sh)](#3.1)**: Detailed breakdown of the POSIX-compliant scripts, environment detection logic for 14 tools, and the regex-based content splitting used for OpenClaw.
*   **[PowerShell Pipeline (convert.ps1 & install.ps1)](#3.2)**: Detailed breakdown of the Windows-specific implementation, handling UTF-8 BOM requirements, and the aggregation patterns used for Aider and Windsurf.

---

# Page: Bash Pipeline (convert.sh & install.sh)

# Bash Pipeline (convert.sh & install.sh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



The agency-agents-zh pipeline utilizes a two-stage Bash-based workflow to transform raw Markdown agent definitions into tool-specific configurations and deploy them to local environments. This pipeline ensures that the 193 specialized agents can be consumed by 14 different AI tools, ranging from IDE extensions like Cursor to CLI tools like Claude Code.

## 1. Conversion Architecture (convert.sh)

The `scripts/convert.sh` script is responsible for parsing the source Markdown files and generating formatted output in the `integrations/` directory [scripts/convert.sh:3-6](). It iterates through 17 departmental directories to locate agent files [scripts/convert.sh:49-52]().

### 1.1 Parsing Logic
The script uses `awk` to handle Markdown files with YAML frontmatter:
*   **`get_field`**: Extracts specific metadata (e.g., `name`, `description`, `color`) from the YAML frontmatter block [scripts/convert.sh:63-69]().
*   **`get_body`**: Strips the frontmatter and returns the core instruction set of the agent [scripts/convert.sh:72-74]().
*   **`slugify_from_file`**: Generates a unique identifier based on the filename (e.g., `marketing-xiaohongshu-operator`) to avoid issues with Chinese characters in filesystem paths [scripts/convert.sh:78-80]().

### 1.2 Tool-Specific Converters
Each supported tool has a dedicated conversion function. Key patterns include:

| Pattern | Tool Examples | Implementation Detail |
|:---|:---|:---|
| **Wrapped Markdown** | Cursor, Trae, OpenCode | Wraps `get_body` content in a new YAML header containing tool-specific fields like `globs` or `alwaysApply` [scripts/convert.sh:197-204](). |
| **Skill Manifest** | Antigravity, Gemini CLI | Creates a directory per agent containing a `SKILL.md` file with metadata [scripts/convert.sh:121-134](). |
| **Aggregation** | Aider, Windsurf | Concatenates all 193 agents into a single global file (`CONVENTIONS.md` or `.windsurfrules`) [scripts/convert.sh:286-302](). |
| **Complex Splitting** | OpenClaw | Uses a keyword-based heuristic to split a single agent file into `SOUL.md` (personality/rules) and `AGENTS.md` (workflow/deliverables) [scripts/convert.sh:242-284](). |

### 1.3 Natural Language to Code Entity Mapping: Conversion
The following diagram illustrates how natural language agent definitions are mapped to code entities during the conversion process.

Title: Conversion Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        A["Agent Markdown (*.md)"]
        A1["YAML Frontmatter (name, color)"]
        A2["Markdown Body (Rules, Workflow)"]
    end

    subgraph "Code Entity Space (convert.sh)"
        B["get_field()"]
        C["get_body()"]
        D["slugify_from_file()"]
        
        E["convert_cursor()"]
        F["convert_openclaw()"]
        G["convert_aider()"]
    end

    subgraph "Output Space (integrations/)"
        H[".cursor/rules/*.mdc"]
        I["openclaw/*/SOUL.md"]
        J["CONVENTIONS.md"]
    end

    A1 --> B
    A2 --> C
    A --> D
    
    B & C & D --> E
    B & C & D --> F
    B & C & D --> G
    
    E --> H
    F --> I
    G --> J
```
**Sources:** [scripts/convert.sh:63-80](), [scripts/convert.sh:185-205](), [scripts/convert.sh:229-284](), [scripts/convert.sh:286-302]()

---

## 2. Installation Pipeline (install.sh)

The `scripts/install.sh` script deploys converted files from the `integrations/` directory to the user's local system [scripts/install.sh:3-6]().

### 2.1 Environment Detection
The script features 14 detection functions (`detect_<tool>`) that check for the presence of CLI binaries or specific configuration directories in the user's `$HOME` [scripts/install.sh:66-79]().

### 2.2 Installation Scopes
The pipeline supports two distinct installation scopes:

1.  **Global Installation**: Agents are installed to central configuration directories (e.g., `~/.claude/agents/` for Claude Code or `~/.gemini/antigravity/skills/`) [scripts/install.sh:122-137]().
2.  **Project-Level Installation**: Agents are installed into the current working directory for tools that support per-project rules (e.g., `.cursor/rules/`, `.trae/rules/`, or `.opencode/agent/`) [scripts/install.sh:16-18]().

### 2.3 Installation Logic for Direct-Copy Tools
Tools like **Claude Code** and **GitHub Copilot** do not require a conversion step. The `install_claude_code` and `install_copilot` functions iterate directly through the source directories, verify the file starts with `---`, and copy them to `~/.claude/agents/` or `~/.github/agents/` [scripts/install.sh:121-157]().

### 2.4 Code Entity Mapping: Installation
This diagram shows how the `install.sh` script maps detected environments to specific installation functions.

Title: Installation Environment Mapping
```mermaid
graph LR
    subgraph "Detection Logic"
        D1["detect_claude_code()"]
        D2["detect_cursor()"]
        D3["detect_openclaw()"]
    end

    subgraph "Installation Functions"
        I1["install_claude_code()"]
        I2["install_cursor()"]
        I3["install_openclaw()"]
    end

    subgraph "Target Filesystem"
        T1["~/.claude/agents/"]
        T2["./.cursor/rules/"]
        T3["~/.openclaw/agency-agents/"]
    end

    D1 -- "True" --> I1 --> T1
    D2 -- "True" --> I2 --> T2
    D3 -- "True" --> I3 --> T3
```
**Sources:** [scripts/install.sh:66-74](), [scripts/install.sh:121-137](), [scripts/install.sh:186-196](), [scripts/install.sh:222-238]()

---

## 3. Traditional Chinese Localization (sync-tw.sh)

To support the Traditional Chinese market, the pipeline includes `scripts/sync-tw.sh`. This script automates the localization of the main documentation.

### 3.1 Implementation Details
*   **Engine**: Uses `opencc` with the `s2twp` (Simplified to Taiwan Traditional with phrases) configuration [scripts/sync-tw.sh:23]().
*   **Post-processing**:
    *   Reverts specific technical terms like "智慧體" back to "智能體" to align with Taiwan developer conventions [scripts/sync-tw.sh:26]().
    *   Updates the language navigation bar to highlight the Traditional Chinese version [scripts/sync-tw.sh:32-33]().
    *   Appends "繁體中文" to the main header [scripts/sync-tw.sh:29]().

**Sources:** [scripts/sync-tw.sh:1-36]()

---

## 4. Usage Workflow

The standard technical workflow for updating agents across all tools is as follows:

1.  **Modify Source**: Edit agent files in departmental directories (e.g., `engineering/`).
2.  **Convert**: Run `./scripts/convert.sh --tool all` to regenerate the `integrations/` directory [scripts/convert.sh:24]().
3.  **Install**: Run `./scripts/install.sh` to deploy the updated agents to detected local tools [scripts/install.sh:26]().

**Sources:** [README.md:53-72](), [scripts/convert.sh:9](), [scripts/install.sh:9]()

---

# Page: PowerShell Pipeline (convert.ps1 & install.ps1)

# PowerShell Pipeline (convert.ps1 & install.ps1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/convert.ps1](scripts/convert.ps1)
- [scripts/install.ps1](scripts/install.ps1)

</details>



The PowerShell pipeline provides a native Windows implementation for transforming agent Markdown definitions into tool-specific configurations and deploying them to local environments. It mirrors the functionality of the Bash pipeline while leveraging PowerShell-specific features like strict mode, object-based filtering, and Windows-specific path handling.

## Overview of the PowerShell Pipeline

The pipeline consists of two primary scripts: `scripts/convert.ps1` and `scripts/install.ps1`. These scripts ensure that agents defined in the 17 departmental directories are correctly formatted for 14 different AI tools and installed into the appropriate global or project-level directories.

### Data Flow: Markdown to Deployment

The following diagram illustrates how the PowerShell functions interact to move data from the source Markdown files to the final tool integrations.

**PowerShell Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        A["Agent Markdown Files"]
    end

    subgraph "scripts/convert.ps1"
        B["Get-Field"]
        C["Get-Body"]
        D["Convert-Functions"]
        E["Accumulate-Aider/Windsurf"]
    end

    subgraph "Intermediary Space"
        F["./integrations/ directory"]
    end

    subgraph "scripts/install.ps1"
        G["Detect-Tool"]
        H["Install-Functions"]
    end

    subgraph "Tool Space"
        I["%USERPROFILE%/.claude/agents"]
        J[".cursor/rules/"]
        K["%USERPROFILE%/.openclaw/"]
    end

    A --> B
    A --> C
    B --> D
    C --> D
    D --> F
    E --> F
    F --> H
    G -- "Environment Check" --> H
    H --> I
    H --> J
    H --> K
```
Sources: `[scripts/convert.ps1:1-22]()`, `[scripts/install.ps1:1-24]()`

---

## Conversion Logic (convert.ps1)

`convert.ps1` is responsible for parsing the Markdown frontmatter and body to generate tool-specific formats. It enforces `Set-StrictMode -Version Latest` to ensure variable consistency [scripts/convert.ps1:30]().

### Parsing Functions
The script uses helper functions to extract structured data from the Markdown files:
*   **`Get-Field`**: Scans the YAML frontmatter (between the first and second `---` markers) for a specific key and returns its value [scripts/convert.ps1:62-73]().
*   **`Get-Body`**: Extracts everything after the second `---` marker to serve as the agent's core instructions [scripts/convert.ps1:75-84]().
*   **`Get-Slug`**: Generates a URL-friendly filename by removing the extension [scripts/convert.ps1:86-89]().

### Tool-Specific Converters
The script implements specialized conversion logic for different tool requirements:

| Function | Target Tool | Transformation Logic |
| :--- | :--- | :--- |
| `Convert-Antigravity` | Antigravity | Wraps body in a new YAML header with `risk: low` and `source: community` [scripts/convert.ps1:107-125](). |
| `Convert-Cursor` | Cursor | Generates `.mdc` files with `globs: ""` and `alwaysApply: false` headers [scripts/convert.ps1:164-179](). |
| `Convert-OpenCode` | OpenCode | Resolves color names (e.g., "cyan") to Hex codes using `Resolve-OpenCodeColor` [scripts/convert.ps1:143-162](). |
| `Convert-Kiro` | Kiro | Packages the agent into a JSON structure containing `name`, `description`, and `system_prompt` [scripts/convert.ps1:254-269](). |

### The Aggregation Pattern
Unlike per-file converters, Aider and Windsurf require all agents to be merged into a single configuration file.
*   **`Accumulate-Aider`**: Concatenates every agent's body into a single `CONVENTIONS.md` file, separated by horizontal rules and headers [scripts/convert.ps1:271-285]().
*   **`Accumulate-Windsurf`**: Similar to Aider, but outputs to `.windsurfrules` [scripts/convert.ps1:287-301]().

Sources: `[scripts/convert.ps1:62-301]()`

---

## Deployment Logic (install.ps1)

`install.ps1` automates the distribution of converted files to the correct locations on the Windows filesystem. It utilizes `$env:USERPROFILE` to resolve paths like `%USERPROFILE%\.claude` [scripts/install.ps1:38]().

### Environment Detection
The `Detect-Tool` function checks for the presence of CLI commands or specific configuration directories before attempting installation [scripts/install.ps1:68-99]().

**Tool Detection and Mapping**
```mermaid
graph LR
    subgraph "Detect-Tool Logic"
        DT["Detect-Tool"]
        PATH["Get-Command"]
        FS["Test-Path"]
    end

    DT --> PATH
    DT --> FS

    subgraph "Code Entities"
        I_CC["Install-ClaudeCode"]
        I_OC["Install-OpenClaw"]
        I_KR["Install-Kiro"]
        I_AD["Install-Aider"]
    end

    PATH -- "claude" --> I_CC
    FS -- ".openclaw" --> I_OC
    PATH -- "kiro" --> I_KR
    PATH -- "aider" --> I_AD
```
Sources: `[scripts/install.ps1:68-120]()`

### Installation Scopes
The script handles two types of installation scopes:

1.  **Global (User Profile)**:
    *   **Claude Code**: Files are copied to `$Home_\.claude\agents` [scripts/install.ps1:124-139]().
    *   **Kiro**: Files are copied to `$Home_\.kiro\agents` [scripts/install.ps1:262-269]().
    *   **OpenClaw**: Converted workspace directories are moved to `$Home_\.openclaw\agency-agents` [scripts/install.ps1:215-224]().

2.  **Project-Level (Local Directory)**:
    *   **Cursor/Trae**: Rules are copied to `.cursor/rules/` or `.trae/rules/` in the current working directory [scripts/install.ps1:182-195]().
    *   **Aider/Windsurf**: The aggregated files (`CONVENTIONS.md` / `.windsurfrules`) are placed in the root of the current project [scripts/install.ps1:197-213]().

### Encoding and Safety
*   **UTF-8 Requirement**: All files are written using `-Encoding UTF8` to ensure Chinese characters are preserved correctly across Windows environments [scripts/convert.ps1:124, 161, 178]().
*   **Error Handling**: `$ErrorActionPreference = "Stop"` is used to halt execution immediately if a copy or conversion operation fails [scripts/install.ps1:32]().

Sources: `[scripts/install.ps1:31-269]()`

---

## OpenClaw Special Handling

OpenClaw integration is the most complex part of the PowerShell pipeline. The `Convert-OpenClaw` function implements a heuristic content splitter that divides a single agent Markdown file into three distinct OpenClaw entities:
1.  **SOUL.md**: Personality and style (detected via keywords like "identity", "身份", "style") [scripts/convert.ps1:220-221]().
2.  **AGENTS.md**: Workflow and deliverables [scripts/convert.ps1:223]().
3.  **IDENTITY.md**: Metadata generated from frontmatter [scripts/convert.ps1:240-244]().

The `Install-OpenClaw` function then moves these structured directories and attempts to register them with the system using `openclaw agents add` [scripts/install.ps1:223]().

Sources: `[scripts/convert.ps1:198-252]()`, `[scripts/install.ps1:215-224]()`

---

# Page: Tool Integrations

# Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/README.md](integrations/README.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



This page provides a high-level overview of how the 193 AI agents in `agency-agents-zh` are integrated into various AI coding and productivity tools. The system supports 14 different integrations, ranging from simple Markdown copies to complex multi-file workspace transformations.

The integration pipeline generally follows a two-step process:
1.  **Conversion**: `scripts/convert.sh` transforms raw Markdown agents into tool-specific formats (e.g., `.mdc` for Cursor, `.json` for Kiro) [scripts/convert.sh:1-25]().
2.  **Installation**: `scripts/install.sh` detects the user's environment and deploys the converted files to the appropriate global or project-specific directories [scripts/install.sh:1-27]().

### Integration Ecosystem Overview

The following diagram maps the relationship between the central Agent Library and the various tool-specific deployment targets.

**Agent Deployment Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        A["Markdown Agent Library"]
        A1["engineering/*.md"]
        A2["marketing/*.md"]
        A3["... (18 Depts)"]
    end

    subgraph "Code Entity Space (Pipeline)"
        B["scripts/convert.sh"]
        C["scripts/install.sh"]
        D["integrations/"]
    end

    subgraph "Tool Integrations"
        E["Direct Copy (Claude/Copilot)"]
        F["Rules/MDC (Cursor/Trae)"]
        G["Aggregation (Aider/Windsurf)"]
        H["Skill-Based (Antigravity/Gemini)"]
        I["Workspace (OpenClaw)"]
    end

    A --> B
    B --> D
    D --> C
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```
Sources: [README.md:47-72](), [scripts/convert.sh:11-25](), [scripts/install.sh:11-27]()

---

### Direct Copy Integrations
**Supported Tools: Claude Code, GitHub Copilot**

These tools are the most straightforward. They consume the raw Markdown files from the agent library without requiring structural transformation. The `install.sh` script simply identifies the correct system directory and copies the files.

*   **Claude Code**: Files are moved to `~/.claude/agents/` [scripts/install.sh:121-137]().
*   **GitHub Copilot**: Files are moved to `~/.github/agents/` and `~/.copilot/agents/` [scripts/install.sh:139-157]().

For details, see [Direct Copy Integrations (Claude Code & GitHub Copilot)](#4.1).

---

### Rules-Based Integrations
**Supported Tools: Cursor, Trae, OpenCode**

Rules-based integrations wrap the agent content in tool-specific metadata headers (YAML frontmatter). This allows the IDE to provide "Smart Match" capabilities, where the tool automatically suggests an agent based on the files currently open in the editor.

*   **Cursor**: Uses `.mdc` files with `globs` and `alwaysApply` fields [scripts/convert.sh:185-205]().
*   **Trae**: Uses `.md` files in `.trae/rules/` [scripts/convert.sh:207-227]().
*   **OpenCode**: Maps internal color names to HEX codes for UI consistency [scripts/convert.sh:83-108]().

For details, see [Rules-Based Integrations (Cursor, Trae & OpenCode)](#4.2).

---

### Single-File Aggregation Integrations
**Supported Tools: Aider, Windsurf**

Instead of managing hundreds of individual files, these tools prefer a single, unified "conventions" file. The conversion script iterates through all 193 agents and concatenates them into one large document.

*   **Aider**: Generates `CONVENTIONS.md` [scripts/convert.sh:305-318]().
*   **Windsurf**: Generates `.windsurfrules` [scripts/convert.sh:320-333]().

For details, see [Single-File Aggregation Integrations (Aider & Windsurf)](#4.3).

---

### Skill-Based Integrations
**Supported Tools: Antigravity, Gemini CLI**

These integrations treat agents as "Skills" or "Extensions." They often require a specific directory structure where each agent has its own folder containing a `SKILL.md` file.

*   **Antigravity**: Each agent is prefixed with `agency-` to prevent namespace collisions [scripts/convert.sh:112-135]().
*   **Gemini CLI**: Includes a `gemini-extension.json` manifest to register the entire library as a single extension [scripts/convert.sh:137-157]().

For details, see [Skill-Based Integrations (Antigravity & Gemini CLI)](#4.4).

---

### OpenClaw Workspace Integration
**Supported Tool: OpenClaw**

OpenClaw is the most complex integration. It uses a "Workspace" pattern where a single agent is split into three distinct files based on content heuristics:
*   `SOUL.md`: Personality and communication style.
*   `AGENTS.md`: Technical capabilities and workflows.
*   `IDENTITY.md`: Metadata and brief description.

The `convert_openclaw` function uses a keyword-based splitter to decide which section of the original Markdown goes into which file [scripts/convert.sh:229-303]().

For details, see [OpenClaw Workspace Integration](#4.5).

---

### MCP Memory Integration
**Cross-Tool Enhancement**

The Model Context Protocol (MCP) Memory integration is not a standalone tool but a "power-up" that can be added to any agent. It provides a standardized toolset (`remember`, `recall`, `search`) that allows agents to maintain state across different chat sessions.

For details, see [MCP Memory Integration](#4.6).

---

### Integration Architecture Diagram

This diagram illustrates how the `convert.sh` script logic maps source Markdown entities to tool-specific output entities.

**Conversion Logic Mapping**
```mermaid
classDiagram
    class SourceAgent {
        +String name
        +String description
        +String color
        +String body
    }
    class ConverterScript {
        +get_field(field, file)
        +get_body(file)
        +slugify_from_file(file)
    }
    class CursorOutput {
        +File .mdc
        +YAML alwaysApply
    }
    class OpenClawOutput {
        +File SOUL.md
        +File AGENTS.md
        +File IDENTITY.md
    }
    class AiderOutput {
        +File CONVENTIONS.md
    }

    SourceAgent --> ConverterScript : input
    ConverterScript --> CursorOutput : convert_cursor()
    ConverterScript --> OpenClawOutput : convert_openclaw()
    ConverterScript --> AiderOutput : accumulate_aider()
```
Sources: [scripts/convert.sh:60-80](), [scripts/convert.sh:185-205](), [scripts/convert.sh:229-245](), [scripts/convert.sh:305-318]()

---

# Page: Direct Copy Integrations (Claude Code & GitHub Copilot)

# Direct Copy Integrations (Claude Code & GitHub Copilot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/claude-code/README.md](integrations/claude-code/README.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [integrations/github-copilot/README.md](integrations/github-copilot/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



This page describes the integration process for **Claude Code** and **GitHub Copilot**. These tools are categorized as "Direct Copy" integrations because they consume the agent library's native Markdown format without requiring structural transformation or field remapping [integrations/claude-code/README.md:3-4]().

## Overview of Direct Integration

Unlike tools that require JSON manifests or specific file extensions (like `.mdc` or `.toml`), Claude Code and GitHub Copilot are designed to read the standard `.md` files provided in the `agency-agents-zh` library [README.md:74-75](). The integration relies on placing these files into specific global configuration directories where the respective AI CLIs or extensions can index them as system personas.

### Key Characteristics
- **No Conversion Step**: The `scripts/convert.sh` script does not contain specific logic for these tools because the source files are already compatible [integrations/claude-code/README.md:3-4]().
- **Global Scope**: Agents are typically installed to the user's home directory, making them available across all projects on the machine [scripts/install.sh:12-13]().
- **Native YAML Support**: The tools parse the YAML frontmatter (containing `name`, `description`, etc.) to understand the agent's identity [integrations/claude-code/README.md:4-5]().

---

## Implementation Data Flow

The data flow for Direct Copy integrations bypasses the transformation logic used by other tools. Instead, the `install.sh` script performs a filtered recursive copy from the source directories to the target configuration paths.

### Data Flow Diagram: Markdown to Tool Path

"Markdown Space" (Source) | "Code Entity Space" (Installation Logic)
---|---
`engineering/*.md` | `install_claude_code()` / `install_copilot()`
`marketing/*.md` | `scripts/install.sh`
`design/*.md` | `~/.claude/agents/` or `~/.github/agents/`

### Logic Flow for Direct Copy
The following diagram illustrates how `scripts/install.sh` handles these two specific tools.

Title: Direct Copy Installation Logic
```mermaid
graph TD
    subgraph "Source_Repository"
        A["Agent_Markdown_Files"]
    end

    subgraph "scripts/install.sh"
        B["install_claude_code()"]
        C["install_copilot()"]
        D["Validation_Check"]
    end

    subgraph "Target_System_Paths"
        E["~/.claude/agents/"]
        F["~/.github/agents/"]
        G["~/.copilot/agents/"]
    end

    A --> D
    D -- "If first line is ---" --> B
    D -- "If first line is ---" --> C
    B --> E
    C --> F
    C --> G
```
**Sources:** [scripts/install.sh:121-157](), [integrations/claude-code/README.md:9-14](), [integrations/github-copilot/README.md:9-15]()

---

## Installation Paths and Mechanisms

### Claude Code
Claude Code looks for agent definitions in a hidden directory within the user's home folder. The `install_claude_code` function automates this deployment.

- **Function**: `install_claude_code()` [scripts/install.sh:121]()
- **Path**: `~/.claude/agents/` [scripts/install.sh:122]()
- **Validation**: The script checks if the first line of the file is `---` to ensure it is a valid agent with frontmatter before copying [scripts/install.sh:130-131]().

### GitHub Copilot
GitHub Copilot (specifically the CLI and certain extension versions) supports agents in two primary locations. The `install_copilot` function mirrors the library to both to ensure compatibility.

- **Function**: `install_copilot()` [scripts/install.sh:139]()
- **Paths**: 
    1. `~/.github/agents/` [scripts/install.sh:140]()
    2. `~/.copilot/agents/` [scripts/install.sh:141]()
- **Behavior**: It iterates through all 17 departmental directories (e.g., `engineering`, `marketing`, `spatial-computing`) and copies every `.md` file that passes the frontmatter validation check [scripts/install.sh:145-154]().

**Sources:** [scripts/install.sh:121-157](), [README.md:90-95]()

---

## Technical Details: File Filtering

The installation logic in `scripts/install.sh` uses a specific pattern to ensure only valid agents are installed. This prevents documentation files or helper scripts within the agent directories from being treated as AI personas.

### Filter Logic Table

| Entity | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Directory Loop** | Iterates through `academic`, `design`, `engineering`, `finance`, etc. | [scripts/install.sh:145-146]() |
| **File Discovery** | `find "$REPO_ROOT/$dir" -name "*.md" -type f -print0` | [scripts/install.sh:154]() |
| **Frontmatter Check** | `first_line="$(head -1 "$f")"`; `[[ "$first_line" == "---" ]]` | [scripts/install.sh:149-150]() |
| **Copy Command** | `cp "$f" "$dest1/"` | [scripts/install.sh:151]() |

### Code-to-Path Mapping Diagram

Title: Code Entity to Filesystem Mapping
```mermaid
graph LR
    subgraph "Code_Entities"
        H["install_claude_code"]
        I["install_copilot"]
    end

    subgraph "Filesystem_Targets"
        J["$HOME/.claude/agents"]
        K["$HOME/.github/agents"]
        L["$HOME/.copilot/agents"]
    end

    H -- "mkdir -p" --> J
    I -- "mkdir -p" --> K
    I -- "mkdir -p" --> L
    
    subgraph "Agent_Source_Dirs"
        M["engineering/*.md"]
        N["marketing/*.md"]
        O["specialized/*.md"]
    end

    M & N & O -- "Validated by first_line == '---'" --> H & I
```
**Sources:** [scripts/install.sh:121-157](), [README.md:90-92]()

---

## Usage and Activation

Once installed, these agents are activated via natural language prompts within the respective tool's interface. No special configuration is required beyond the initial copy.

### Activation Examples
- **Claude Code**: `"Activate Frontend Developer and help me build a React component."` [integrations/claude-code/README.md:21-23]()
- **GitHub Copilot**: `"Use the Reality Checker agent to verify this feature is production-ready."` [integrations/github-copilot/README.md:25-27]()

### Manual Installation
Users can also manually install specific categories if they do not wish to install all 193 agents:
```bash
cp -r marketing/*.md ~/.claude/agents/
```
[README.md:90-91]()

**Sources:** [README.md:93-95](), [integrations/claude-code/README.md:16-27](), [integrations/github-copilot/README.md:18-27]()

---

# Page: Rules-Based Integrations (Cursor, Trae & OpenCode)

# Rules-Based Integrations (Cursor, Trae & OpenCode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [integrations/opencode/README.md](integrations/opencode/README.md)
- [scripts/convert.ps1](scripts/convert.ps1)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



This page details the technical implementation of rules-based integrations for Cursor, Trae, and OpenCode. These integrations share a common architectural pattern: they utilize a project-scoped directory structure where individual agents are represented as Markdown files (or `.mdc` variants) containing a specific YAML header that controls AI behavior, such as auto-activation and file matching.

## Architectural Overview

Unlike global integrations that reside in the user's home directory, these tools primarily operate on a **project-scoped** basis [integrations/cursor/README.md:3-4](). The `agency-agents-zh` pipeline transforms the source agent library into these formats by wrapping the agent's core instructions with tool-specific metadata headers.

### Integration Comparison

| Feature | Cursor (`.mdc`) | Trae (`.md`) | OpenCode (`.md`) |
| :--- | :--- | :--- | :--- |
| **Storage Path** | `.cursor/rules/` | `.trae/rules/` | `.opencode/agents/` |
| **Activation** | `alwaysApply` or `@rules` | `alwaysApply` | `@agent-name` |
| **Matching** | `globs` pattern | `globs` pattern | Vector search on `description` |
| **Metadata** | YAML Frontmatter | YAML Frontmatter | YAML Frontmatter + Hex Color |

## Data Flow: Conversion to Installation

The conversion process is handled by `scripts/convert.sh` (Bash) or `scripts/convert.ps1` (PowerShell). These scripts parse the source Markdown files in the 17 department directories [scripts/convert.sh:49-52]() and extract fields to construct the tool-specific headers.

### Logic Flow Diagram
The following diagram illustrates how a source agent file (e.g., `engineering-frontend-developer.md`) is processed into different rule-based formats.

**Rule Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        SRC["Source Agent (.md)"]
        FM["YAML Frontmatter"]
        BODY["Core Instructions (Markdown)"]
    end

    subgraph "Code Entity Space (Scripts)"
        CONV["scripts/convert.sh"]
        GF["get_field()"]
        GB["get_body()"]
        SLUG["slugify_from_file()"]
    end

    subgraph "Tool Integration Space"
        CURSOR[".cursor/rules/*.mdc"]
        TRAE[".trae/rules/*.md"]
        OPENCODE[".opencode/agents/*.md"]
    end

    SRC --> FM
    SRC --> BODY
    FM --> GF
    BODY --> GB
    CONV --> GF
    CONV --> GB
    CONV --> SLUG

    GF -->|"description"| CURSOR
    GF -->|"description"| TRAE
    GF -->|"name/description/color"| OPENCODE

    GB --> CURSOR
    GB --> TRAE
    GB --> OPENCODE

    SLUG -->|"filename slug"| CURSOR
    SLUG -->|"filename slug"| TRAE
    SLUG -->|"filename slug"| OPENCODE
```
**Sources:** [scripts/convert.sh:63-80](), [scripts/convert.sh:185-227](), [scripts/convert.sh:159-183]()

## Tool-Specific Implementations

### 1. Cursor (`.mdc`)
The `convert_cursor` function [scripts/convert.sh:185-205]() generates files with the `.mdc` extension. The header includes:
*   `description`: Used by Cursor's "Smart Match" feature to automatically suggest rules based on the user's query [integrations/cursor/README.md:17-18]().
*   `globs`: Defines which file types the rule should monitor (defaults to empty `""`) [scripts/convert.sh:200]().
*   `alwaysApply`: Defaults to `false` to prevent context window saturation [integrations/cursor/README.md:19-20]().

### 2. Trae (`.md`)
The `convert_trae` function [scripts/convert.sh:207-227]() follows a near-identical pattern to Cursor but maintains the standard `.md` extension. It uses the same `description`, `globs`, and `alwaysApply` schema [scripts/convert.sh:221-223]().

### 3. OpenCode (`.md`)
The `convert_opencode` function [scripts/convert.sh:159-183]() introduces color mapping and a specific `mode`.
*   **Color Mapping**: The `resolve_opencode_color` function [scripts/convert.sh:83-108]() converts human-readable color names (e.g., `cyan`, `neon-green`) into Hex codes (e.g., `#00FFFF`, `#10B981`) required by the OpenCode UI.
*   **Subagent Mode**: Files are tagged with `mode: subagent` [scripts/convert.sh:178](). This ensures agents are available on-demand via the `@` prefix rather than appearing in the primary agent list [integrations/opencode/README.md:45]().

## Installation Logic

The `scripts/install.sh` script detects the environment and performs a project-level installation.

**Installation Mapping**
```mermaid
graph LR
    subgraph "Project Root (Current Working Dir)"
        DIR_C[".cursor/rules/"]
        DIR_T[".trae/rules/"]
        DIR_O[".opencode/agents/"]
    end

    subgraph "Install Script (scripts/install.sh)"
        DET_C["detect_cursor()"]
        DET_T["detect_trae()"]
        DET_O["detect_opencode()"]
        
        INST_C["install_cursor()"]
        INST_T["install_trae()"]
        INST_O["install_opencode()"]
    end

    DET_C --> INST_C --> DIR_C
    DET_T --> INST_T --> DIR_T
    DET_O --> INST_O --> DIR_O
```
**Sources:** [scripts/install.sh:70-72](), [scripts/install.sh:89-91](), [scripts/install.sh:109-111]()

### PowerShell (Windows) Implementation
On Windows, `scripts\convert.ps1` uses `Set-Content -Encoding UTF8` [scripts/convert.ps1:178,195]() to ensure compatibility with rule parsers. The `Install-Cursor`, `Install-Trae`, and `Install-OpenCode` functions in `scripts\install.ps1` utilize `Copy-Item` to deploy files from the `integrations/` directory to the local project folders [scripts/install.ps1:160-180]().

## Usage and Activation

Once installed, these agents are not globally active by default to preserve the AI's context window.

1.  **Manual Reference**: Use `@<agent-slug>` (OpenCode) or `@rules` (Cursor) in the chat interface [integrations/opencode/README.md:20-24](), [integrations/cursor/README.md:30]().
2.  **Smart Match**: The tools use the `description` field in the YAML header to perform vector searches against the user's prompt to suggest the most relevant agent [integrations/cursor/README.md:17-18]().
3.  **Automatic Application**: Users can edit the `.mdc` or `.md` file to set `alwaysApply: true` and define `globs` (e.g., `**/*.ts`) to make the agent monitor specific file changes automatically [integrations/cursor/README.md:33-41]().

**Sources:**
*   `scripts/convert.sh`: [63-108](), [159-227]()
*   `scripts/install.sh`: [70-72](), [89-91](), [109-111]()
*   `integrations/cursor/README.md`: [3-40]()
*   `integrations/opencode/README.md`: [3-63]()

---

# Page: Single-File Aggregation Integrations (Aider & Windsurf)

# Single-File Aggregation Integrations (Aider & Windsurf)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/aider/README.md](integrations/aider/README.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [integrations/windsurf/README.md](integrations/windsurf/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



This page explains the technical implementation of the single-file aggregation strategy used for **Aider** and **Windsurf** integrations. Unlike integrations that use individual files per agent, these tools are optimized to ingest a single, consolidated "conventions" file containing the entire 193-agent library [README.md:16-18]().

## Overview of Aggregation Pattern

The aggregation pattern is designed for AI coding assistants that support project-level rules via a single configuration file. Instead of creating a directory of individual Markdown files, the `convert.sh` script concatenates every agent's identity, rules, and workflows into one large reference document [scripts/convert.sh:17-18]().

### Integration Mapping

| Tool | Target File | Scope | Activation Method |
| :--- | :--- | :--- | :--- |
| **Aider** | `CONVENTIONS.md` | Project Root | Automatic discovery or `--read` flag |
| **Windsurf** | `.windsurfrules` | Project Root | Automatic discovery by Flow/Cascade |

Sources: [scripts/install.sh:19-20](), [integrations/aider/README.md:3-4](), [integrations/windsurf/README.md:3-4]()

---

## Technical Implementation: The Accumulation Loop

The transformation logic resides in `scripts/convert.sh`. While other tools use discrete functions like `convert_cursor` or `convert_opencode`, Aider and Windsurf utilize an accumulation pattern where a global variable is appended to during a recursive directory traversal.

### Data Flow Diagram: Markdown to Aggregated Rules

The following diagram illustrates how individual agent files are processed by `convert.sh` into the consolidated formats.

**Agent Consolidation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        A1["engineering-frontend-developer.md"]
        A2["marketing-xiaohongshu-operator.md"]
        A3["... (193 Agents)"]
    end

    subgraph "Code Entity Space (Scripts)"
        S1["scripts/convert.sh"]
        F1["get_field()"]
        F2["get_body()"]
        V1["AIDER_CONTENT (Variable)"]
        V2["WINDSURF_CONTENT (Variable)"]
    end

    subgraph "Code Entity Space (Output)"
        O1["integrations/aider/CONVENTIONS.md"]
        O2["integrations/windsurf/.windsurfrules"]
    end

    A1 & A2 & A3 -->|Iterate AGENT_DIRS| S1
    S1 --> F1
    S1 --> F2
    F1 -->|Extract Name/Desc| V1 & V2
    F2 -->|Extract Body Content| V1 & V2
    V1 -->|Final Write| O1
    V2 -->|Final Write| O2
```
Sources: [scripts/convert.sh:49-52](), [scripts/convert.sh:62-74](), [scripts/convert.sh:313-332]()

### The Conversion Script (convert.sh)
The script initializes empty strings for `AIDER_CONTENT` and `WINDSURF_CONTENT` [scripts/convert.sh:313-314](). As the script loops through the `AGENT_DIRS` (e.g., `engineering`, `design`, `marketing`), it calls the following logic for each `.md` file:

1.  **Field Extraction**: `get_field` extracts the `name` and `description` from the YAML frontmatter [scripts/convert.sh:63-69]().
2.  **Body Extraction**: `get_body` strips the frontmatter to get the core prompt instructions [scripts/convert.sh:72-74]().
3.  **Concatenation**: The content is appended with a clear separator:
    *   **Aider**: Uses a `# Agent: [Name]` header [scripts/convert.sh:319]().
    *   **Windsurf**: Uses a `# Rule: [Name]` header [scripts/convert.sh:328]().

---

## Installation and Deployment

Installation is handled by `scripts/install.sh`. Unlike global tools (like Claude Code), Aider and Windsurf are **project-scoped** [integrations/cursor/README.md:3-4]().

### Deployment Flow
The `install.sh` script detects the presence of the tool and copies the aggregated file from the `integrations/` directory to the user's current working directory (CWD).

**Installation Sequence**
```mermaid
sequenceDiagram
    participant User
    participant InstallScript as scripts/install.sh
    participant Integrations as integrations/
    participant Project as Local Project Root

    User->>InstallScript: ./scripts/install.sh --tool aider
    InstallScript->>InstallScript: detect_aider()
    Note over InstallScript: Checks for 'aider' command in PATH
    InstallScript->>Integrations: Locate aider/CONVENTIONS.md
    InstallScript->>Project: cp CONVENTIONS.md ./
    InstallScript-->>User: [OK] Aider: CONVENTIONS.md -> ./
```
Sources: [scripts/install.sh:73](), [scripts/install.sh:91](), [scripts/install.sh:245-251]()

### Command Reference
To install the aggregated rules into a specific project:
```bash
# Navigate to your target project
cd /path/to/my-web-app

# Run the installer from the agency-agents-zh directory
/path/to/agency-agents-zh/scripts/install.sh --tool aider
/path/to/agency-agents-zh/scripts/install.sh --tool windsurf
```
Sources: [integrations/aider/README.md:9-12](), [integrations/windsurf/README.md:9-12]()

---

## Usage and Trade-offs

### Activation
Because all 193 agents are in one file, the AI model has the entire library in its context. Users activate a specific persona by referencing its name in the chat:
*   *"Use the Frontend Developer agent to refactor this component."* [integrations/aider/README.md:19-20]()
*   *"Apply the Reality Checker agent to verify this is production-ready."* [integrations/aider/README.md:22-24]()

### Comparison: Single-File vs. Per-Agent

| Feature | Single-File (Aider/Windsurf) | Per-Agent (Cursor/Trae) |
| :--- | :--- | :--- |
| **Context Load** | High (Entire library loaded) | Low (Only active rules loaded) |
| **Ease of Use** | High (No manual toggling) | Medium (Must enable specific rules) |
| **File Management** | 1 file in root | Many files in `.cursor/rules/` |
| **Discovery** | AI can see all roles at once | AI uses vector search/globs to find rules |

**Technical Note**: While the single-file approach is convenient, it can consume a significant portion of the LLM's context window (token limit). Users are advised to manually prune `CONVENTIONS.md` or `.windsurfrules` if they only require a small subset of the 193 agents for a specific project.

Sources: [integrations/cursor/README.md:19-25](), [integrations/aider/README.md:3-4](), [integrations/windsurf/README.md:3-4]()

---

# Page: Skill-Based Integrations (Antigravity & Gemini CLI)

# Skill-Based Integrations (Antigravity & Gemini CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/antigravity/README.md](integrations/antigravity/README.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [integrations/gemini-cli/README.md](integrations/gemini-cli/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



This section details the integration of the agency-agents library into **Antigravity** and **Gemini CLI**. These integrations follow a "Skill-Based" pattern where each agent is transformed into a discrete capability (a "Skill") within the Google Gemini ecosystem.

## Overview

Both Antigravity and Gemini CLI utilize a `SKILL.md` format for defining agent personas. The conversion pipeline extracts metadata from the agent's YAML frontmatter and wraps the core instructions into a format recognized by these CLI tools. 

A critical requirement for these integrations is the execution of the conversion script (`convert.sh`) before the installation script (`install.sh`), as the installation step relies on generated artifacts in the `integrations/` directory [scripts/install.sh:6-7]().

### Integration Summary

| Feature | Antigravity | Gemini CLI |
| :--- | :--- | :--- |
| **Target Path** | `~/.gemini/antigravity/skills/` | `~/.gemini/extensions/agency-agents/` |
| **File Name** | `SKILL.md` | `SKILL.md` + `gemini-extension.json` |
| **Naming Convention** | `agency-<slug>` prefix | Original `<slug>` |
| **Scope** | Global | Extension-based |

Sources: [scripts/convert.sh:12-13](), [scripts/install.sh:14-15](), [integrations/antigravity/README.md:3-4](), [integrations/gemini-cli/README.md:3-4]()

---

## Data Flow: From Markdown to Skill

The transformation process involves parsing the source Markdown files located in the 17 departmental directories [scripts/convert.sh:49-52]().

### 1. Conversion Logic (`convert.sh`)
The `convert.sh` script performs the following operations for skill-based tools:
- **Slugification**: Uses `slugify_from_file` to create a unique identifier from the filename (e.g., `engineering-frontend-developer.md` becomes `engineering-frontend-developer`) [scripts/convert.sh:78-80]().
- **Field Extraction**: Uses `get_field` to retrieve the `name` and `description` [scripts/convert.sh:63-69]().
- **Body Parsing**: Uses `get_body` to strip the original YAML frontmatter and retain only the persona instructions [scripts/convert.sh:72-74]().

### 2. Antigravity Specifics
Antigravity skills require a specific YAML header in the `SKILL.md` file. The `convert_antigravity` function adds a mandatory `agency-` prefix to the slug to prevent namespace collisions with native skills [scripts/convert.sh:118]().

**Antigravity Skill Template:**
```yaml
---
name: agency-frontend-developer
description: [extracted description]
risk: low
source: community
date_added: 'YYYY-MM-DD'
---
[Agent Instructions]
```
Sources: [scripts/convert.sh:112-135](), [integrations/antigravity/README.md:41-49]()

### 3. Gemini CLI Specifics
Gemini CLI treats the library as an **Extension**. The `convert_gemini_cli` function generates individual `SKILL.md` files within a `skills/` subdirectory and creates a `gemini-extension.json` manifest [scripts/convert.sh:137-157](), [integrations/gemini-cli/README.md:26-34]().

**Gemini CLI Logic to Code Bridge**

The following diagram illustrates how the shell script functions map to the resulting file structure in the "Natural Language Space" (the skills).

Title: Skill Generation Logic Flow
```mermaid
graph TD
    subgraph "Code Entity Space (scripts/convert.sh)"
        A["get_field()"]
        B["get_body()"]
        C["slugify_from_file()"]
        D["convert_antigravity()"]
        E["convert_gemini_cli()"]
    end

    subgraph "Natural Language Space (Output Files)"
        F["~/.gemini/antigravity/skills/agency-slug/SKILL.md"]
        G["~/.gemini/extensions/agency-agents/skills/slug/SKILL.md"]
        H["gemini-extension.json"]
    end

    C -->|"Generate Slug"| D
    C -->|"Generate Slug"| E
    A -->|"Extract Metadata"| D
    A -->|"Extract Metadata"| E
    B -->|"Extract Instructions"| D
    B -->|"Extract Instructions"| E
    
    D -.->|"Writes to"| F
    E -.->|"Writes to"| G
    E -.->|"Writes to"| H
```
Sources: [scripts/convert.sh:63-157](), [integrations/gemini-cli/README.md:26-34]()

---

## Installation Pipeline

The `install.sh` script detects the environment and deploys the converted files.

### Detection Mechanisms
The script uses specific functions to verify if the tools are installed before attempting deployment:
- `detect_antigravity()`: Checks for the existence of `~/.gemini/antigravity/skills` [scripts/install.sh:68]().
- `detect_gemini_cli()`: Checks for the `gemini` command or the `~/.gemini` directory [scripts/install.sh:69]().

### Deployment Process
1. **Antigravity**: The `install_antigravity` function iterates through `integrations/antigravity/*`, creating subdirectories for each skill in the user's home directory and copying the `SKILL.md` file [scripts/install.sh:159-173]().
2. **Gemini CLI**: The `install_gemini_cli` function copies the entire extension directory (including the manifest and all skills) to `~/.gemini/extensions/agency-agents/` [scripts/install.sh:175-184]().

**Deployment Hierarchy Diagram**

Title: Skill Installation Path Mapping
```mermaid
graph LR
    subgraph "Source (Repository Root)"
        S1["integrations/antigravity/"]
        S2["integrations/gemini-cli/"]
    end

    subgraph "System Targets (User Home)"
        T1["~/.gemini/antigravity/skills/"]
        T2["~/.gemini/extensions/agency-agents/"]
    end

    subgraph "Install Logic (scripts/install.sh)"
        L1["install_antigravity()"]
        L2["install_gemini_cli()"]
    end

    S1 --> L1
    L1 --> T1
    S2 --> L2
    L2 --> T2
```
Sources: [scripts/install.sh:159-184](), [integrations/antigravity/README.md:12-13](), [integrations/gemini-cli/README.md:26-34]()

---

## Usage and Activation

Once installed, agents are activated via natural language prompts within the respective CLI tools.

### Antigravity Activation
Users must use the `agency-` prefix.
- **Example**: `Use the agency-frontend-developer skill to review this component.` [integrations/antigravity/README.md:20]()

### Gemini CLI Activation
Users reference the skill name directly as defined in the extension.
- **Example**: `Use the frontend-developer skill to help me build this UI.` [integrations/gemini-cli/README.md:21]()

### Fresh Clone Workflow
On a fresh clone, the following sequence is mandatory because the `integrations/` directory is not tracked by Git:
1. `./scripts/convert.sh --tool antigravity` (or `gemini-cli`)
2. `./scripts/install.sh --tool antigravity` (or `gemini-cli`)

Sources: [README.md:74](), [integrations/antigravity/README.md:8-10](), [integrations/gemini-cli/README.md:9-14]()

---

# Page: OpenClaw Workspace Integration

# OpenClaw Workspace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [scripts/convert.ps1](scripts/convert.ps1)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



The OpenClaw integration represents the most sophisticated transformation in the `agency-agents-zh` pipeline. Unlike simpler integrations that use single Markdown files, OpenClaw requires a structured workspace directory for each agent, consisting of specialized files that separate an agent's "personality" from its "functional capabilities."

## Workspace Architecture

Each agent is converted into a discrete workspace directory. This structure aligns with the OpenClaw framework's design to support multi-agent orchestration by providing distinct context files for different aspects of the LLM prompt [README.md:76-83]().

### Directory Structure
The standard workspace for an agent (e.g., `engineering-frontend-developer`) follows this layout:
```text
~/.openclaw/agency-agents/
└── engineering-frontend-developer/
    ├── SOUL.md      # Personality, communication style, and critical rules
    ├── AGENTS.md    # Business logic, workflows, and deliverables
    └── IDENTITY.md  # Metadata and brief description
```

### File Definitions
1.  **SOUL.md**: Contains the "internal" logic of the agent. This includes how the agent speaks, its foundational identity, and rules it must never break [scripts/convert.sh:242-243]().
2.  **AGENTS.md**: Contains the "external" logic. This defines the agent's mission, the specific steps in its workflow, and the technical standards for its output [scripts/convert.sh:244-245]().
3.  **IDENTITY.md**: A lightweight metadata file used by the OpenClaw gateway for agent discovery and indexing.

**Sources:** [README.md:76-83](), [scripts/convert.sh:229-245](), [integrations/openclaw/README.md:3-6]()

---

## Keyword-Based Content Splitting

The `convert.sh` (and `convert.ps1`) scripts use a heuristic-based approach to split a single agent Markdown file into the multi-file OpenClaw format. This process scans the `##` headers in the source file to determine where content should be routed.

### The Heuristic Algorithm
The script iterates through the body of the agent file and assigns sections based on the following keyword matches:

| Target File | Keywords (Case-Insensitive) |
| :--- | :--- |
| **SOUL.md** | `identity`, `身份`, `记忆`, `communication`, `style`, `风格`, `规则`, `rules` |
| **AGENTS.md** | `mission`, `使命`, `交付`, `workflow`, `deliverables` (and all other content) |

### Implementation Logic
The conversion logic maintains a `current_target` state while reading the file line-by-line. When a header matches a "Soul" keyword, all subsequent lines until the next header are appended to `soul_content` [scripts/convert.sh:246-270]().

### Data Flow: Markdown to Workspace
The following diagram illustrates how the `convert_openclaw` function transforms source data into the workspace structure.

**Diagram: Content Splitting Logic**
```mermaid
graph TD
    subgraph "Source: agent.md"
        FM["YAML Frontmatter"]
        H1["## Identity/身份"]
        C1["Identity Content..."]
        H2["## Core Mission/核心使命"]
        C2["Mission Content..."]
        H3["## Critical Rules/关键规则"]
        C3["Rules Content..."]
    end

    subgraph "Logic: convert_openclaw()"
        P_FM["get_field()"]
        P_BD["get_body()"]
        SPLIT{"Keyword Matcher"}
    end

    subgraph "Output: Workspace"
        ID["IDENTITY.md"]
        SOUL["SOUL.md"]
        AGNT["AGENTS.md"]
    end

    FM --> P_FM
    P_FM -- "name/desc" --> ID
    P_BD --> SPLIT
    H1 & H3 -- "Soul Keywords" --> SPLIT
    H2 -- "Default/Agent Keywords" --> SPLIT
    SPLIT -- "To Soul" --> SOUL
    SPLIT -- "To Agents" --> AGNT
    C1 & C3 --> SOUL
    C2 --> AGNT
```
**Sources:** [scripts/convert.sh:229-270](), [scripts/convert.ps1:198-235]()

---

## Installation and Registration

The installation process moves the generated workspaces from the repository's `integrations/openclaw/` folder to the user's local configuration and registers them with the OpenClaw system.

### Deployment Path
Agents are installed globally to `${HOME}/.openclaw/agency-agents/` [scripts/install.sh:21]().

### The Registration Step
After copying files, the `install_openclaw` function attempts to register the new agents with the `openclaw` CLI.
1.  **Add Command**: The script executes `openclaw agents add <path>` for each workspace [scripts/install.sh:212-213]().
2.  **Timeout Protection**: To prevent the installation from hanging if the OpenClaw daemon is unresponsive, the registration command is wrapped in a **30-second timeout** [scripts/install.sh:212]().
3.  **Gateway Refresh**: For changes to take effect, the OpenClaw gateway typically requires a restart [integrations/openclaw/README.md:24-28]().

### Registration Logic (Bash)
```bash
# From scripts/install.sh
if command -v openclaw >/dev/null 2>&1; then
    timeout 30s openclaw agents add "$dest/$name" || true
fi
```

**Sources:** [scripts/install.sh:21-25](), [scripts/install.sh:201-218](), [integrations/openclaw/README.md:14-28]()

---

## Technical Integration Summary

The OpenClaw integration bridges the gap between static documentation and an active agent gateway.

### Code Entity Mapping
The following diagram maps the high-level concepts to the specific code entities in the `agency-agents-zh` repository.

**Diagram: System Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Persona["Agent Persona (.md)"]
        Soul["Soul/Identity"]
        Skills["Skills/Workflow"]
    end

    subgraph "Code Entity Space (Scripts)"
        CV["scripts/convert.sh"]
        IN["scripts/install.sh"]
        CF["convert_openclaw()"]
        IF["install_openclaw()"]
    end

    subgraph "OpenClaw System Space"
        DIR["~/.openclaw/agency-agents/"]
        CLI["openclaw CLI"]
        GW["OpenClaw Gateway"]
    end

    Persona -- "input to" --> CV
    CV -- "uses" --> CF
    CF -- "creates" --> DIR
    Soul -- "mapped to" --> CF
    Skills -- "mapped to" --> CF
    DIR -- "source for" --> IN
    IN -- "calls" --> IF
    IF -- "executes" --> CLI
    CLI -- "registers to" --> GW
```

### Key Functions
| Function | File | Role |
| :--- | :--- | :--- |
| `convert_openclaw` | [scripts/convert.sh:229]() | Orchestrates the split of `.md` into three workspace files. |
| `install_openclaw` | [scripts/install.sh:201]() | Copies workspaces and handles CLI registration with timeout. |
| `Get-Field` / `get_field` | [scripts/convert.ps1:62](), [scripts/convert.sh:63]() | Extracts YAML metadata for `IDENTITY.md`. |
| `Get-Body` / `get_body` | [scripts/convert.ps1:75](), [scripts/convert.sh:72]() | Isolates the content for the keyword splitting heuristic. |

**Sources:** [scripts/convert.sh:229-275](), [scripts/install.sh:201-218](), [scripts/convert.ps1:198-245](), [scripts/install.ps1:193-207]()

---

# Page: MCP Memory Integration

# MCP Memory Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/engineering-code-reviewer.md](engineering/engineering-code-reviewer.md)
- [engineering/engineering-database-optimizer.md](engineering/engineering-database-optimizer.md)
- [engineering/engineering-git-workflow-master.md](engineering/engineering-git-workflow-master.md)
- [engineering/engineering-software-architect.md](engineering/engineering-software-architect.md)
- [engineering/engineering-sre.md](engineering/engineering-sre.md)
- [integrations/mcp-memory/README.md](integrations/mcp-memory/README.md)
- [integrations/mcp-memory/backend-architect-with-memory.md](integrations/mcp-memory/backend-architect-with-memory.md)
- [integrations/mcp-memory/setup.sh](integrations/mcp-memory/setup.sh)
- [marketing/marketing-book-co-author.md](marketing/marketing-book-co-author.md)
- [specialized/specialized-document-generator.md](specialized/specialized-document-generator.md)
- [specialized/specialized-mcp-builder.md](specialized/specialized-mcp-builder.md)

</details>



The **MCP Memory Integration** provides a standardized way to add persistent, cross-session memory to any agent within the Agency framework. By utilizing the **Model Context Protocol (MCP)**, agents can move beyond the limitations of single-session context, allowing them to remember decisions, deliverables, and project history across different interactions and between different agent roles [integrations/mcp-memory/README.md:1-12]().

## Core Mechanism: The Tool Pattern

The integration relies on an MCP server that exposes four fundamental tools. These tools allow the LLM to interact with a persistent data store (typically a vector database or structured JSON store) without requiring manual copy-pasting of context [integrations/mcp-memory/README.md:15-28]().

| Tool | Function | Use Case |
| :--- | :--- | :--- |
| `remember` | Stores a decision, deliverable, or context snapshot with descriptive tags. | Saving a finalized database schema or architectural decision [integrations/mcp-memory/README.md:60-61](). |
| `recall` | Searches for relevant memories using keywords, tags, or semantic similarity. | Retrieving project constraints established in a previous session [integrations/mcp-memory/README.md:61-62](). |
| `rollback` | Reverts the agent's state to a previous known-good memory. | Recovering from a failed QA check by returning to the last valid state [integrations/mcp-memory/README.md:62-63](). |
| `search` | Performs broad queries across sessions and different agents. | Finding all deliverables related to a specific feature across the entire pipeline [integrations/mcp-memory/README.md:63-64](). |

### Data Flow: Memory Lifecycle
This diagram illustrates how an agent interacts with the MCP Memory Server to maintain state across sessions.

**Memory Orchestration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt: 'Continue the API design'"]
        B["Agent Decision: 'Schema finalized'"]
        C["Error: 'Architecture invalid'"]
    end

    subgraph "Code Entity Space (MCP Tools)"
        D["recall(tags=['api', 'project-x'])"]
        E["remember(content=schema_json, tags=['final'])"]
        F["rollback(target_id='mem_123')"]
    end

    subgraph "Persistent Storage"
        G[("MCP Memory Server DB")]
    end

    A --> D
    D -- "Context Injection" --> G
    G -- "Previous State" --> D
    B --> E
    E -- "Store Artifact" --> G
    C --> F
    F -- "Revert State" --> G
```
**Sources:** [integrations/mcp-memory/README.md:37-54](), [integrations/mcp-memory/README.md:58-64]()

## Implementation: The Memory Integration Template

To enable memory for an agent, a specific **Memory Integration** section is appended to the agent's Markdown definition. This section provides the "behavioral glue" that tells the LLM when and how to use the MCP tools [integrations/mcp-memory/README.md:30-34]().

### Template Structure
The standard pattern used across the library includes instructions for three phases of the agent lifecycle [integrations/mcp-memory/README.md:37-54]():

1.  **Session Start**: Instructions to `recall` relevant context and role-specific tags.
2.  **Milestone Completion**: Instructions to `remember` key decisions and include enough context for future sessions.
3.  **Handoff**: Instructions to tag deliverables specifically for the receiving agent to ensure continuity.
4.  **Failure Recovery**: Instructions to `search` for the last known-good state and `rollback`.

### Example: Backend Architect with Memory
The `backend-architect-with-memory.md` file demonstrates this integration. By adding the memory section, the **Backend Architect** can store complex SQL schemas [integrations/mcp-memory/backend-architect-with-memory.md:91-127]() and API specifications [integrations/mcp-memory/backend-architect-with-memory.md:129-182]() into the MCP store, allowing a **Frontend Agent** or a **QA Agent** to retrieve them later without manual intervention.

**Sources:** [integrations/mcp-memory/README.md:37-54](), [integrations/mcp-memory/backend-architect-with-memory.md:1-182]()

## Configuration and Setup

### MCP Client Configuration
The memory server must be registered in the MCP client configuration (e.g., `claude_desktop_config.json` or Cursor's MCP settings). The `setup.sh` script checks for these configurations in common local paths [integrations/mcp-memory/setup.sh:36-52]().

```json
{
  "mcpServers": {
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    }
  }
}
```
**Sources:** [integrations/mcp-memory/README.md:17-25](), [integrations/mcp-memory/setup.sh:54-67]()

### Setup Workflow
The `setup.sh` utility automates the environment check for memory integration:
1.  **Validation**: Ensures the chosen MCP server supports the four required tools (`remember`, `recall`, `rollback`, `search`) [integrations/mcp-memory/setup.sh:24-31]().
2.  **Discovery**: Scans for existing config files in `~/.config/claude/mcp.json`, `~/.cursor/mcp.json`, or local `.mcp.json` [integrations/mcp-memory/setup.sh:39-52]().
3.  **Instruction**: Provides the necessary JSON snippet if no configuration is found [integrations/mcp-memory/setup.sh:54-67]().

**Sources:** [integrations/mcp-memory/setup.sh:1-75]()

## Advanced Use Case: Rollback-on-Failure

One of the most powerful features of the MCP Memory Integration is the ability to handle pipeline failures through the `rollback` tool. In a multi-agent orchestration (NEXUS), if a **Reality Checker** or **SRE Agent** identifies a critical flaw in a proposed architecture, the system does not need to prompt the user for a "fix" from scratch [integrations/mcp-memory/README.md:79-80]().

**Rollback Logic Flow**
```mermaid
sequenceDiagram
    participant B as Backend Architect
    participant M as MCP Memory Server
    participant Q as QA/Reality Checker

    B->>M: remember(state="v1_design", tags=["stable"])
    Note over B: Iterates on design...
    B->>M: remember(state="v2_design", tags=["draft"])
    B->>Q: Handoff v2_design
    Q->>Q: Validate(v2_design)
    alt Validation Failed
        Q->>B: Trigger Recovery
        B->>M: search(tags=["stable", "backend"])
        M-->>B: Return v1_design
        B->>M: rollback(v1_design)
        Note over B: Resume from v1_design
    else Validation Passed
        Q->>M: remember(tags=["verified"])
    end
```
**Sources:** [integrations/mcp-memory/README.md:51-54](), [integrations/mcp-memory/README.md:79-80](), [engineering/engineering-sre.md:111-118]()

## Key Best Practices
*   **Consistent Tagging**: Always include the agent's `name` field from the frontmatter and the project name as tags [integrations/mcp-memory/README.md:77-78]().
*   **Structural Context**: When using `remember`, include the "why" behind a decision, not just the "what," to assist future agents in understanding the logic [integrations/mcp-memory/README.md:44-46]().
*   **Tool Autonomy**: The integration relies on the LLM's ability to decide when a milestone is significant enough to warrant a memory entry [integrations/mcp-memory/README.md:78-79]().

**Sources:** [integrations/mcp-memory/README.md:75-80]()

---

# Page: NEXUS Multi-Agent Orchestration

# NEXUS Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specialized/agents-orchestrator.md](specialized/agents-orchestrator.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)
- [support/support-support-responder.md](support/support-support-responder.md)
- [testing/testing-api-tester.md](testing/testing-api-tester.md)
- [testing/testing-reality-checker.md](testing/testing-reality-checker.md)

</details>



NEXUS (Network of EXperts, Unified in Strategy) is the framework used to coordinate the 193 specialized agents in the `agency-agents-zh` library into a synchronized intelligent network [strategy/nexus-strategy.md:1-5](). It moves beyond simple prompt collections to provide a structured deployment methodology for complex projects, ensuring that agents do not produce contradictory decisions or suffer from context loss during handoffs [strategy/nexus-strategy.md:31-37]().

## Core Coordination Framework

NEXUS is built on a "Pipeline Integrity" principle where no phase can advance without passing specific quality gates [strategy/nexus-strategy.md:48-50](). It uses a hierarchical command structure led by the `AgentsOrchestrator` to manage the end-to-end workflow [strategy/nexus-strategy.md:95-115]().

### The NEXUS Hierarchy
The following diagram illustrates how high-level orchestrators manage departmental agents across the lifecycle.

**NEXUS Command Structure**
```mermaid
graph TD
    subgraph "Orchestration Layer"
        ORC["AgentsOrchestrator [specialized/agents-orchestrator.md]"]
    end

    subgraph "Management Layer"
        ORC --> PM_S["project-manager-senior"]
        ORC --> SHEP["Project Shepherd"]
        ORC --> PROD["Studio Producer"]
    end

    subgraph "Execution Layer (Departments)"
        PM_S --> ENG["Engineering Agents"]
        PM_S --> DES["Design Agents"]
        PM_S --> MKT["Marketing Agents"]
        PM_S --> QA["Testing/QA Agents"]
    end

    subgraph "Quality Control"
        QA --> REAL["TestingRealityChecker [testing/testing-reality-checker.md]"]
        REAL -- "Feedback Loop" --> ENG
    end
```
Sources: [strategy/nexus-strategy.md:95-115](), [specialized/agents-orchestrator.md:7-15](), [testing/testing-reality-checker.md:7-15]()

## Activation Modes

NEXUS provides three deployment configurations tailored to project scale and urgency [strategy/nexus-strategy.md:117-125]():

| Mode | Active Agents | Use Case | Timeline |
| :--- | :--- | :--- | :--- |
| **NEXUS-Full** | All (190+) | Enterprise product launches, full lifecycle | 12-24 Weeks |
| **NEXUS-Sprint** | 15-25 | Feature development, MVP builds | 2-6 Weeks |
| **NEXUS-Micro** | 5-10 | Bug fixes, content campaigns, single deliverables | 1-5 Days |

For activation prompts for each mode, see [NEXUS Strategy & Core Concepts](#5.1).
Sources: [strategy/nexus-strategy.md:121-125](), [strategy/QUICKSTART.md:11-18]()

## The Seven-Phase Lifecycle

The framework operates through a standardized seven-phase pipeline, each with specific "Active Agents" and "Quality Gates" [strategy/nexus-strategy.md:75-92]().

1.  **Phase 0: Discovery** — Market and user intelligence gathering [strategy/nexus-strategy.md:129-132]().
2.  **Phase 1: Strategy & Architecture** — Defining the "What" and "How" before coding [strategy/nexus-strategy.md:180-182]().
3.  **Phase 2: Foundation & Scaffolding** — Setting up technical and operational skeletons.
4.  **Phase 3: Build & Iterate** — Parallel execution of engineering and marketing tracks.
5.  **Phase 4: Hardening** — Final quality assurance and evidence collection.
6.  **Phase 5: Launch & Growth** — Coordinated market entry and scaling [strategy/playbooks/phase-5-launch.md:1-9]().
7.  **Phase 6: Operate & Evolve** — Continuous maintenance and optimization [strategy/playbooks/phase-6-operate.md:1-9]().

For detailed requirements of each phase, see [Phase Playbooks (Phases 0–6)](#5.2).
Sources: [strategy/nexus-strategy.md:75-92](), [strategy/playbooks/phase-5-launch.md:1-9](), [strategy/playbooks/phase-6-operate.md:1-9]()

## Quality Gates & Dev-Test Loop

The "Evidence Over Words" principle dictates that all quality assessments must be backed by data or visual proof, such as screenshots or test logs [strategy/nexus-strategy.md:48-54](). 

### The Dev-Test Loop (Phase 3)
Within the build phase, agents operate in a strict loop managed by the `AgentsOrchestrator` [specialized/agents-orchestrator.md:77-94]():

**Dev-QA Evidence Loop**
```mermaid
sequenceDiagram
    participant ORC as AgentsOrchestrator
    participant DEV as Frontend/Backend Agent
    participant QA as EvidenceQA/API Tester
    participant REAL as TestingRealityChecker

    ORC->>DEV: Assign Task from tasklist.md
    DEV->>DEV: Implement Code
    DEV-->>ORC: Mark Task Complete
    ORC->>QA: Request Verification with Evidence
    QA->>QA: Run qa-playwright-capture.sh
    QA-->>ORC: PASS/FAIL + Screenshots
    alt FAIL
        ORC->>DEV: Retry with QA Feedback (Max 3)
    else PASS
        ORC->>REAL: Final Integration Check
        REAL-->>ORC: Reality Certification
    end
```
Sources: [specialized/agents-orchestrator.md:77-94](), [testing/testing-reality-checker.md:39-54](), [testing/testing-api-tester.md:195-220]()

## Scenario Runbooks

NEXUS includes pre-built runbooks for common business scenarios, providing a "cheat sheet" for agent selection and timing [strategy/QUICKSTART.md:137-140]().

*   **Startup MVP**: Focuses on speed and rapid prototyping (4-6 weeks).
*   **Enterprise Feature**: Emphasizes compliance, security, and integration [strategy/runbooks/scenario-enterprise-feature.md:1-9]().
*   **Marketing Campaign**: Coordinates content creators and social media strategists.
*   **Incident Response**: Standardized protocols for P0-P3 severity levels [strategy/playbooks/phase-6-operate.md:111-122]().

For implementation details, see [Scenario Runbooks](#5.3).
Sources: [strategy/runbooks/scenario-enterprise-feature.md:1-9](), [strategy/playbooks/phase-6-operate.md:111-122](), [strategy/QUICKSTART.md:137-140]()

---

## Child Pages

- [NEXUS Strategy & Core Concepts](#5.1) — Master documents including the `nexus-strategy.md` and the `QUICKSTART.md` activation prompts.
- [Phase Playbooks (Phases 0–6)](#5.2) — Detailed reference for the seven NEXUS phases and their specific quality gate requirements.
- [Scenario Runbooks](#5.3) — Application of NEXUS to specific contexts like Enterprise Features or Incident Response.
- [Agent Coordination & Handoff Templates](#5.4) — Standardized templates for transferring context between agents to prevent "cold starts."

---

# Page: NEXUS Strategy & Core Concepts

# NEXUS Strategy & Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/coordination/agent-activation-prompts.md](strategy/coordination/agent-activation-prompts.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)
- [strategy/runbooks/scenario-incident-response.md](strategy/runbooks/scenario-incident-response.md)
- [strategy/runbooks/scenario-startup-mvp.md](strategy/runbooks/scenario-startup-mvp.md)

</details>



The **NEXUS** (Network of EXperts, Unified in Strategy) framework is the orchestration engine of the `agency-agents-zh` ecosystem. It transforms a collection of 193 specialized AI agents into a synchronized intelligent network. NEXUS provides a structured deployment doctrine that defines specific agent activations, handoff protocols, and quality gates across a seven-phase lifecycle [strategy/nexus-strategy.md:1-6]().

## 1. The Seven-Phase Pipeline

NEXUS operates on a linear pipeline where each phase must pass a "Quality Gate" before the next begins. This prevents architectural contradictions and "cold-start" context loss during agent transitions [strategy/nexus-strategy.md:31-44]().

### Pipeline Architecture
The following diagram maps the logical phases to the core agent entities responsible for their execution.

**NEXUS Phase-to-Agent Mapping**
```mermaid
graph LR
    subgraph "Phase 0: Discovery"
        P0["Intelligence Collection"] --> AG_Trend["趋势研究员 (Trend Researcher)"]
        P0 --> AG_Feedback["反馈分析师 (Feedback Analyst)"]
    end

    subgraph "Phase 1: Strategy"
        P1["Architecture Design"] --> AG_Studio["工作室制片人 (Studio Producer)"]
        P1 --> AG_Arch["后端架构师 (Backend Architect)"]
    end

    subgraph "Phase 2: Foundation"
        P2["Scaffolding"] --> AG_DevOps["DevOps 自动化师 (DevOps Automator)"]
        P2 --> AG_UX["UX 架构师 (UX Architect)"]
    end

    subgraph "Phase 3: Build"
        P3["Dev-Test Loop"] --> AG_Frontend["前端开发者 (Frontend Developer)"]
        P3 --> AG_QA["证据收集者 (Evidence Collector)"]
    end

    P0 -- "Market/User Report" --> P1
    P1 -- "Architecture Pkg" --> P2
    P2 -- "Environment/Boilerplate" --> P3
```
**Sources:** [strategy/nexus-strategy.md:75-93](), [strategy/nexus-strategy.md:129-142](), [strategy/nexus-strategy.md:180-196]()

## 2. Agent Coordination Matrix

The coordination matrix organizes agents into 9 functional departments, ensuring that every agent has a defined role within the NEXUS pipeline [strategy/nexus-strategy.md:57-69]().

| Department | Key Agents | Role in NEXUS |
| :--- | :--- | :--- |
| **Engineering** | `前端开发者`, `后端架构师`, `DevOps 自动化师` | Build, deploy, and maintain technical systems. |
| **Design** | `UI 设计师`, `UX 架构师`, `品牌守护者` | Define visual identity and UX consistency. |
| **Marketing** | `增长黑客`, `内容创作者`, `社交媒体策略师` | Drive acquisition and market impact. |
| **Project Mgmt** | `工作室制片人`, `项目牧羊人`, `高级项目经理` | Orchestrate timelines and cross-functional resources. |
| **Testing** | `证据收集者`, `现实检验者`, `性能基准师` | Validate quality via evidence-based assessment. |
| **Operations** | `基础设施运维师`, `法务合规员`, `高管摘要生成器` | Maintain compliance and business intelligence. |

**Sources:** [strategy/nexus-strategy.md:59-69](), [strategy/QUICKSTART.md:155-184]()

## 3. Core Protocols & Principles

NEXUS is governed by the **Evidence Over Words** principle: no claim of completion is accepted without verifiable proof (screenshots, logs, or test reports) [strategy/nexus-strategy.md:53-54]().

### 3.1 NEXUS Handoff Document Protocol
Every transition between agents requires a structured context transfer to ensure **Context Continuity**. Agents are prohibited from "cold-starting" a task without a handoff package [strategy/nexus-strategy.md:51-52]().

### 3.2 QA Feedback Loop (Dev-Test Loop)
In Phase 3 (Build), NEXUS enforces a strict loop between developers and the `证据收集者` (Evidence Collector) [strategy/coordination/agent-activation-prompts.md:36-59]():
1. **Implementation**: Developer agent completes a task.
2. **Validation**: `证据收集者` performs QA and provides screenshots/logs.
3. **Decision**: If failed, the task is returned for retry (max 3 attempts).
4. **Escalation**: After 3 failures, the `智能体编排者` (Orchestrator) escalates the issue [strategy/coordination/agent-activation-prompts.md:23-25]().

### 3.3 Pipeline Status Report Format
The `智能体编排者` (Orchestrator) maintains the "Single Source of Truth" by tracking [strategy/coordination/agent-activation-prompts.md:53-59]():
- Completed Tasks / Total Tasks.
- First-pass success rate.
- Average retries per task.
- Blocked tasks and blockers.

**Sources:** [strategy/nexus-strategy.md:48-56](), [strategy/coordination/agent-activation-prompts.md:7-59]()

## 4. Deployment Configurations (Activation Modes)

NEXUS supports three modes depending on project scale, activated via specific prompts in `QUICKSTART.md`.

| Mode | Active Agents | Use Case | Timeline |
| :--- | :--- | :--- | :--- |
| **NEXUS-Full** | All (193) | Enterprise-grade product launch | 12-24 Weeks |
| **NEXUS-Sprint** | 15-25 | Feature development or MVP | 2-6 Weeks |
| **NEXUS-Micro** | 5-10 | Bug fixes, content campaigns, audits | 1-5 Days |

### Activation Flow: Natural Language to Code Entity
The following diagram demonstrates how a user prompt activates the orchestration logic and specific agent personas.

**Activation Data Flow**
```mermaid
sequenceDiagram
    participant User as "User Prompt (QUICKSTART.md)"
    participant Orch as "智能体编排者 (Orchestrator)"
    participant Phase as "Phase Playbook (phase-n-*.md)"
    participant Agent as "Target Agent (.md)"

    User->>Orch: "激活智能体编排者, NEXUS-Sprint 模式"
    Orch->>Phase: Load Strategy for Phase 1
    Phase->>Orch: List: [高级项目经理, UX 架构师]
    Orch->>Agent: Apply prompt template from agent-activation-prompts.md
    Agent-->>User: Output Strategy/Architecture Docs
```
**Sources:** [strategy/nexus-strategy.md:119-126](), [strategy/QUICKSTART.md:11-121](), [strategy/coordination/agent-activation-prompts.md:9-34]()

## 5. Quickstart Activation Prompts

### 5.1 NEXUS-Full (Complete Project)
To activate the full pipeline, use the following prompt structure [strategy/QUICKSTART.md:25-42]():
> "激活智能体编排者，NEXUS-Full 模式。项目：[项目名称]。需求说明：[需求文档]。执行完整 NEXUS 流水线，每个阶段设质量门禁。所有评估必须有证据。"

### 5.2 NEXUS-Sprint (MVP/Feature)
For rapid feature builds [strategy/QUICKSTART.md:50-67]():
> "激活智能体编排者，NEXUS-Sprint 模式。功能/MVP：[描述]。跳过第 0 阶段。从第 1 阶段开始架构和 Sprint 规划。上线前必须拿到现实检验者的批准。"

### 5.3 NEXUS-Micro (Specific Tasks)
For incident response or audits [strategy/runbooks/scenario-incident-response.md:22-31]():
- **Bug Fix**: Activate `后端架构师` for fix + `API 测试员` for verification [strategy/QUICKSTART.md:75-80]().
- **Incident**: Activate `基础设施运维师` as Incident Commander + `DevOps 自动化师` for rollback [strategy/runbooks/scenario-incident-response.md:22-30]().

**Sources:** [strategy/QUICKSTART.md:21-121](), [strategy/runbooks/scenario-incident-response.md:1-51]()

---

# Page: Phase Playbooks (Phases 0–6)

# Phase Playbooks (Phases 0–6)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-0-discovery.md](strategy/playbooks/phase-0-discovery.md)
- [strategy/playbooks/phase-2-foundation.md](strategy/playbooks/phase-2-foundation.md)
- [strategy/playbooks/phase-3-build.md](strategy/playbooks/phase-3-build.md)
- [strategy/playbooks/phase-4-hardening.md](strategy/playbooks/phase-4-hardening.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)

</details>



This page provides a detailed technical reference for the seven-phase **NEXUS** orchestration pipeline. NEXUS transforms individual AI agents into a synchronized network, moving projects from initial discovery to long-term operation through structured transitions and rigorous quality gates [strategy/nexus-strategy.md:1-5]().

## NEXUS Lifecycle Overview

The NEXUS pipeline consists of seven sequential phases, each with specific active agents, parallel workflows, and mandatory quality gates [strategy/nexus-strategy.md:75-92]().

### The NEXUS Pipeline Flow
Title: NEXUS Phase Transitions and Data Flow
```mermaid
graph TD
    P0["Phase 0: Discovery"] -- "Executive Summary (SCQA)" --> P1["Phase 1: Strategy"]
    P1 -- "Approved Architecture Package" --> P2["Phase 2: Foundation"]
    P2 -- "Runnable Scaffold + CI/CD" --> P3["Phase 3: Build"]
    P3 -- "Feature-Complete App" --> P4["Phase 4: Hardening"]
    P4 -- "Hardened Release Candidate" --> P5["Phase 5: Launch"]
    P5 -- "Operational Handoff" --> P6["Phase 6: Operate"]

    subgraph "Quality Control"
        QG["Quality Gates (Evidence-Based)"]
    end

    P0 -.-> QG
    P1 -.-> QG
    P2 -.-> QG
    P3 -.-> QG
    P4 -.-> QG
    P5 -.-> QG
```
Sources: [strategy/nexus-strategy.md:77-92](), [strategy/playbooks/phase-0-discovery.md:151-174](), [strategy/playbooks/phase-4-hardening.md:273-293]()

---

## Phase 0: Discovery (Intelligence Gathering)
**Goal:** Validate the opportunity before committing resources. No code is written until the market, user needs, and regulatory environment are understood [strategy/playbooks/phase-0-discovery.md:7-9]().

### Active Agents & Outputs
| Agent | Role | Primary Output |
| :--- | :--- | :--- |
| `Trend Researcher` | Market Intelligence | TAM/SAM/SOM Analysis [strategy/playbooks/phase-0-discovery.md:21-35]() |
| `Feedback Analyst` | User Demand Analysis | Prioritized Pain Point Matrix [strategy/playbooks/phase-0-discovery.md:37-50]() |
| `UX Researcher` | User Behavior Analysis | Personas & User Journey Maps [strategy/playbooks/phase-0-discovery.md:52-65]() |
| `Data Analyst` | Data Audit | Baseline Metrics & Signal Map [strategy/playbooks/phase-0-discovery.md:69-82]() |
| `Legal Compliance` | Regulatory Scanning | Compliance Requirement Matrix [strategy/playbooks/phase-0-discovery.md:84-97]() |
| `Tool Evaluator` | Technical Landscape | Build vs. Buy Analysis [strategy/playbooks/phase-0-discovery.md:99-112]() |

**Quality Gate:** The `Executive Summary Generator` synthesizes all reports into a <500 word SCQA (Situation, Complication, Question, Answer) summary for a "Go/No-Go" decision [strategy/playbooks/phase-0-discovery.md:116-132]().

Sources: [strategy/nexus-strategy.md:129-143](), [strategy/playbooks/phase-0-discovery.md:1-178]()

---

## Phase 1: Strategy & Architecture
**Goal:** Define the "What," "How," and "Success Criteria" before a single line of production code is written [strategy/nexus-strategy.md:180-182]().

### Execution Sequence
1.  **Strategic Alignment:** `Studio Producer` defines ROI goals while `Brand Guardian` establishes the visual identity system [strategy/nexus-strategy.md:200-203]().
2.  **Technical Design:** `Backend Architect` designs services/DBs, `UX Architect` builds the CSS design system, and `Senior Project Manager` converts requirements into a task list [strategy/nexus-strategy.md:205-209]().
3.  **Prioritization:** `Sprint Ranker` uses RICE (Reach, Impact, Confidence, Effort) scoring to create the backlog and dependency graph [strategy/nexus-strategy.md:211-216]().

**Quality Gate:** Dual sign-off by `Studio Producer` and `Reality Checker` [strategy/nexus-strategy.md:220-230]().

Sources: [strategy/nexus-strategy.md:180-232]()

---

## Phase 2: Foundation & Scaffolding
**Goal:** Establish the technical and operational "skeleton" including CI/CD pipelines, environment configuration, and design tokens [strategy/playbooks/phase-2-foundation.md:7-9]().

### Code Entity Association
Title: Mapping Foundation Concepts to Code Entities
```mermaid
graph LR
    subgraph "Infrastructure (DevOps Agent)"
        CI[".github/workflows/ci-cd.yml"]
        IaC["/infrastructure/ (Terraform)"]
    end

    subgraph "App Scaffold (Frontend/Backend Agents)"
        FE["/src/ (Vite/Next.js)"]
        CSS["/src/styles/design-system.css"]
        API["/api/ (Express/FastAPI)"]
        DB["/migrations/ (SQL)"]
    end

    subgraph "Validation (Evidence Collector)"
        Check["Health Check Endpoints"]
        Screenshots["Component Screenshots"]
    end

    CI --> FE
    IaC --> API
    FE --> CSS
    API --> DB
    FE -.-> Screenshots
    API -.-> Check
```
Sources: [strategy/playbooks/phase-2-foundation.md:42-46](), [strategy/playbooks/phase-2-foundation.md:129-133](), [strategy/playbooks/phase-2-foundation.md:164-167]()

**Quality Gate:** `Evidence Collector` verifies the scaffold by capturing screenshots of the UI in multiple themes (Light/Dark) and confirming API health responses [strategy/playbooks/phase-2-foundation.md:206-222]().

Sources: [strategy/playbooks/phase-2-foundation.md:1-279]()

---

## Phase 3: Build & Iterate (Dev-Test Loop)
**Goal:** Implement all features through a continuous "Dev-Test Loop." This is the highest-volume phase in the NEXUS pipeline [strategy/playbooks/phase-3-build.md:7-9]().

### The Dev-Test Loop Mechanism
For every task in the RICE-ranked backlog, the `Agents Orchestrator` manages this loop:
1.  **Assign:** Task given to a developer agent (e.g., `Frontend Developer`, `Backend Architect`) [strategy/playbooks/phase-3-build.md:47-65]().
2.  **Implement:** Developer writes code and submits [strategy/playbooks/phase-3-build.md:27]().
3.  **Test:** `Evidence Collector` performs visual QA and functional verification [strategy/playbooks/phase-3-build.md:28-31]().
4.  **Evaluate:** If failed, feedback is sent back for up to 3 retries. If 3 retries fail, the task is escalated to the `Agents Orchestrator` [strategy/playbooks/phase-3-build.md:32-43]().

**Quality Gate:** 100% of Sprint tasks must pass QA with visual evidence, and zero P0/P1 bugs remain [strategy/playbooks/phase-3-build.md:234-245]().

Sources: [strategy/playbooks/phase-3-build.md:1-287]()

---

## Phase 4: Hardening (Final Quality Check)
**Goal:** Prove the system is production-ready using "overwhelming evidence." The `Reality Checker` is the sole authority here [strategy/playbooks/phase-4-hardening.md:7-9]().

### Verification Workflows
*   **Visual Evidence:** `Evidence Collector` captures full-page screenshots across Desktop, Tablet, and Mobile [strategy/playbooks/phase-4-hardening.md:34-60]().
*   **API Regression:** `API Tester` runs full endpoint regression including auth and rate-limiting [strategy/playbooks/phase-4-hardening.md:62-84]().
*   **Stress Testing:** `Performance Benchmarker` simulates 10x expected traffic and measures Core Web Vitals [strategy/playbooks/phase-4-hardening.md:86-111]().
*   **Final Audit:** `Legal Compliance` performs OWASP Top 10 and WCAG 2.1 AA accessibility checks [strategy/playbooks/phase-4-hardening.md:113-139]().

**Gate Decision:** The `Reality Checker` defaults to "Needs Improvement" until evidence proves otherwise [strategy/playbooks/phase-4-hardening.md:18-28]().

Sources: [strategy/playbooks/phase-4-hardening.md:1-333]()

---

## Phase 5: Launch & Growth
**Goal:** Orchestrate a synchronized go-to-market across all channels while ensuring technical stability [strategy/playbooks/phase-5-launch.md:7-9]().

### T-0 Launch Day Protocol
1.  **Deployment (DevOps/SRE):** Blue-Green deployment to production, database migration verification, and 15-minute error rate monitoring [strategy/playbooks/phase-5-launch.md:111-118]().
2.  **Marketing Activation:** `Twitter Interaction Officer`, `Reddit Community Builder`, and `TikTok Strategist` fire simultaneously to maximize noise [strategy/playbooks/phase-5-launch.md:131-155]().
3.  **Real-time Support:** `Support Responder` and `Feedback Analyst` monitor incoming user issues and sentiment [strategy/playbooks/phase-5-launch.md:160-177]().

**Quality Gate:** System stability for 48 hours with zero P0 incidents [strategy/playbooks/phase-5-launch.md:230-241]().

Sources: [strategy/playbooks/phase-5-launch.md:1-278]()

---

## Phase 6: Operate & Evolve
**Goal:** Continuous operation and improvement. This phase has no end date as long as the product is in market [strategy/playbooks/phase-6-operate.md:7-9]().

### Operational Rhythms
*   **Daily:** `Infrastructure Maintainer` performs health checks; `Data Analyst` updates KPI dashboards [strategy/playbooks/phase-6-operate.md:28-35]().
*   **Weekly:** `Sprint Ranker` grooms the backlog for maintenance tasks and minor features [strategy/playbooks/phase-6-operate.md:36-45]().
*   **Monthly:** `Executive Summary Generator` provides stakeholder briefings; `Financial Tracker` reviews ROI [strategy/playbooks/phase-6-operate.md:54-63]().

### Incident Response Protocol
Title: Incident Severity and Escalation
| Severity | Definition | Response SLA | Decision Authority |
| :--- | :--- | :--- | :--- |
| **P0 — Critical** | Service down, data loss | Immediate | Studio Producer |
| **P1 — High** | Major feature broken | < 1 Hour | Project Shepherd |
| **P2 — Medium** | Minor feature issue | < 4 Hours | Agents Orchestrator |
| **P3 — Low** | UI/UX papercuts | Next Sprint | Sprint Ranker |

Sources: [strategy/playbooks/phase-6-operate.md:1-319](), [strategy/playbooks/phase-6-operate.md:113-121]()

---

# Page: Scenario Runbooks

# Scenario Runbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/coordination/agent-activation-prompts.md](strategy/coordination/agent-activation-prompts.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)
- [strategy/runbooks/scenario-incident-response.md](strategy/runbooks/scenario-incident-response.md)
- [strategy/runbooks/scenario-marketing-campaign.md](strategy/runbooks/scenario-marketing-campaign.md)
- [strategy/runbooks/scenario-startup-mvp.md](strategy/runbooks/scenario-startup-mvp.md)

</details>



Scenario Runbooks are pre-configured execution templates within the **NEXUS** framework, designed to address specific business and technical challenges with optimized agent selections, timelines, and quality gates [strategy/nexus-strategy.md:119-125](). While the **NEXUS Phase Playbooks** provide the "how-to" for individual stages, Runbooks provide the "end-to-end" orchestration logic for specific project types.

The system includes four primary runbooks:
1.  **Startup MVP**: Rapid validation and 4-6 week build [strategy/runbooks/scenario-startup-mvp.md:3]().
2.  **Enterprise Feature**: Compliance-heavy, architecture-first integration [strategy/runbooks/scenario-enterprise-feature.md:3]().
3.  **Marketing Campaign**: Multi-channel coordination and growth [strategy/runbooks/scenario-marketing-campaign.md:3]().
4.  **Incident Response**: High-velocity P0-P3 resolution [strategy/runbooks/scenario-incident-response.md:3]().

---

## 1. Startup MVP (4-6 Week Build)

The Startup MVP runbook utilizes the **NEXUS-Sprint** mode to move from idea to a live product with real users in under six weeks [strategy/runbooks/scenario-startup-mvp.md:3-9](). It prioritizes speed and core user flows over edge-case coverage.

### Implementation Logic
*   **Compressed Discovery**: Market scanning and competitor analysis are limited to 48 hours [strategy/runbooks/scenario-startup-mvp.md:48-49]().
*   **Parallel Tracks**: Development of the core UI (Frontend) and CRUD/Logic (Backend) happens simultaneously starting in Week 2 [strategy/runbooks/scenario-startup-mvp.md:69-75]().
*   **Growth Activation**: Marketing agents are activated in Week 3 to build the launch content while engineering is still building [strategy/runbooks/scenario-startup-mvp.md:77-83]().

### Startup MVP Data Flow
The following diagram maps the rapid transition from strategy to deployment.

```mermaid
graph TD
    subgraph "Natural Language Space (Planning)"
        REQ["Project Requirements"]
        PLAN["Sprint Plan (RICE Scored)"]
    end

    subgraph "Code Entity Space (Execution)"
        ORCH["智能体编排者 (Agent Orchestrator)"]
        PM["高级项目经理 (Senior PM)"]
        SORT["Sprint 排序师 (Sprint Prioritizer)"]
        ARCH["UX 架构师 (UX Architect)"]
        FE["前端开发者 (Frontend Dev)"]
        BE["后端架构师 (Backend Architect)"]
        QA["证据收集者 (Evidence Collector)"]
    end

    REQ --> PM
    PM -->|"[strategy/runbooks/scenario-startup-mvp.md:51]"| SORT
    SORT -->|"[strategy/runbooks/scenario-startup-mvp.md:57]"| PLAN
    PLAN --> ORCH
    
    ORCH -->|"[strategy/coordination/agent-activation-prompts.md:38]"| FE
    ORCH -->|"[strategy/coordination/agent-activation-prompts.md:38]"| BE
    
    FE -->|"[strategy/runbooks/scenario-startup-mvp.md:73]"| QA
    BE -->|"[strategy/runbooks/scenario-startup-mvp.md:73]"| QA
    
    QA -->| "Evidence (Screenshots/Logs)" | ORCH
```

**Sources:** [strategy/runbooks/scenario-startup-mvp.md:13-25](), [strategy/runbooks/scenario-startup-mvp.md:45-64](), [strategy/coordination/agent-activation-prompts.md:36-59]()

---

## 2. Enterprise Feature (Compliance-Heavy)

The Enterprise Feature runbook is designed for adding significant functionality to existing production systems where security, compliance, and stakeholder alignment are non-negotiable [strategy/runbooks/scenario-enterprise-feature.md:7-10]().

### Key Differentiators
*   **Stakeholder Alignment**: Includes a dedicated "Stakeholder Analysis" phase led by the `项目牧羊人` (Project Shepherd) [strategy/runbooks/scenario-enterprise-feature.md:53]().
*   **Compliance Scanning**: The `法务合规员` (Legal/Compliance) is involved from Day 1 to map regulatory requirements [strategy/runbooks/scenario-enterprise-feature.md:55]().
*   **Hardened QA**: Requires 10x traffic stress testing by the `性能基准师` (Performance Benchmarker) and zero-vulnerability certification [strategy/runbooks/scenario-enterprise-feature.md:104-144]().

**Sources:** [strategy/runbooks/scenario-enterprise-feature.md:32-46](), [strategy/runbooks/scenario-enterprise-feature.md:137-148]()

---

## 3. Marketing Campaign (Multi-Channel)

This runbook focuses on simultaneous execution across various platforms (Twitter, TikTok, Instagram, Reddit) while maintaining brand consistency [strategy/runbooks/scenario-marketing-campaign.md:7-10]().

### Operational Structure
1.  **Strategy (Week 1)**: `社交媒体策略师` (Social Media Strategist) defines KPIs and budget allocation [strategy/runbooks/scenario-marketing-campaign.md:44-50]().
2.  **Content Production**: `内容创作者` (Content Creator) generates platform-specific assets (Blogs, Email, Video scripts) [strategy/runbooks/scenario-marketing-campaign.md:74-80]().
3.  **Optimization Loop**: `增长黑客` (Growth Hacker) and `数据分析师` (Data Analyst) monitor real-time dashboards to reallocate budget to high-performing channels [strategy/runbooks/scenario-marketing-campaign.md:126-132]().

**Sources:** [strategy/runbooks/scenario-marketing-campaign.md:12-38](), [strategy/runbooks/scenario-marketing-campaign.md:155-178]()

---

## 4. Incident Response (P0-P3 Severity)

The Incident Response runbook is a high-velocity **NEXUS-Micro** workflow triggered by monitoring alerts or user reports [strategy/runbooks/scenario-incident-response.md:3-9]().

### Severity Classification
| Level | Definition | Response Time | Decision Authority |
| :--- | :--- | :--- | :--- |
| **P0** | Service down / Data loss | Immediate | 工作室制片人 (Studio Producer) |
| **P1** | Major feature failure | < 1 Hour | 项目牧羊人 (Project Shepherd) |
| **P2** | Minor issue / Workaround exists | < 4 Hours | 智能体编排者 (Agent Orchestrator) |
| **P3** | Cosmetic / UI minor | Next Sprint | Sprint 排序师 (Sprint Prioritizer) |

[strategy/playbooks/phase-6-operate.md:113-120](), [strategy/runbooks/scenario-incident-response.md:11-19]()

### Incident Lifecycle & Code Entities
The diagram below illustrates the escalation and resolution path for a P0/P1 incident.

```mermaid
graph LR
    subgraph "Detection & Triage"
        ALRT["Monitoring Alert"]
        OPS["基础设施运维师 (Infra Ops)"]
    end

    subgraph "Response Team (P0/P1)"
        DEV_OPS["DevOps 自动化师 (DevOps Auto)"]
        ARCH_BE["后端架构师 (Backend Architect)"]
        EXEC_GEN["高管摘要生成器 (Exec Summary)"]
    end

    subgraph "Verification"
        QA_EVI["证据收集者 (Evidence Collector)"]
        QA_API["API 测试员 (API Tester)"]
    end

    ALRT -->|"[strategy/runbooks/scenario-incident-response.md:58]"| OPS
    OPS -->| "Classify P0/P1" | DEV_OPS
    OPS -->| "Root Cause Analysis" | ARCH_BE
    OPS -->| "Stakeholder Briefing" | EXEC_GEN

    ARCH_BE -->| "Hotfix / Rollback" | DEV_OPS
    DEV_OPS -->| "Deploy" | QA_EVI
    QA_EVI -->| "[strategy/runbooks/scenario-incident-response.md:131]" | QA_API
    QA_API -->| "Confirm Stable" | OPS
```

**Sources:** [strategy/runbooks/scenario-incident-response.md:22-31](), [strategy/runbooks/scenario-incident-response.md:51-126](), [strategy/runbooks/scenario-incident-response.md:128-147]()

---

## Selection and Adaptation

Selecting a runbook depends on the project context defined in the `智能体编排者` (Agent Orchestrator) activation prompt [strategy/coordination/agent-activation-prompts.md:9-15]().

| Project Context | Recommended Mode | Runbook Selection |
| :--- | :--- | :--- |
| New Venture / Greenfield | **NEXUS-Full** | Startup MVP |
| Corporate / Regulated Environment | **NEXUS-Sprint** | Enterprise Feature |
| Growth / User Acquisition | **NEXUS-Micro** | Marketing Campaign |
| System Failure / Security Breach | **NEXUS-Micro** | Incident Response |

### Adaptation Rules
1.  **Stage Skipping**: In **NEXUS-Sprint**, Phase 0 (Discovery) is often skipped if the market is already validated [strategy/QUICKSTART.md:55]().
2.  **Retry Limits**: Any task across all runbooks follows the "3-Retry Rule": if an agent fails to pass a quality gate after 3 attempts, the task is escalated to the `智能体编排者` [strategy/nexus-strategy.md:54](), [strategy/coordination/agent-activation-prompts.md:24]().
3.  **Evidence-Based Gates**: No runbook can progress past a phase boundary without evidentiary proof (screenshots, logs, or metrics) validated by the `现实检验者` (Reality Checker) [strategy/nexus-strategy.md:53](), [strategy/coordination/agent-activation-prompts.md:279-304]().

**Sources:** [strategy/nexus-strategy.md:119-125](), [strategy/QUICKSTART.md:11-18](), [strategy/coordination/agent-activation-prompts.md:388-402]()

---

# Page: Agent Coordination & Handoff Templates

# Agent Coordination & Handoff Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/coordination/agent-activation-prompts.md](strategy/coordination/agent-activation-prompts.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)
- [strategy/runbooks/scenario-incident-response.md](strategy/runbooks/scenario-incident-response.md)
- [strategy/runbooks/scenario-startup-mvp.md](strategy/runbooks/scenario-startup-mvp.md)

</details>



The `strategy/coordination/` directory provides the operational "glue" for the NEXUS multi-agent orchestration framework. While the agent library defines *who* the experts are, these coordination templates define *how* they interact to prevent context loss, eliminate "cold-start" friction, and ensure that every agent transition is backed by verifiable evidence.

## 1. Agent Activation Prompts

The `agent-activation-prompts.md` file contains standardized, copy-pasteable prompt wrappers designed to initialize any agent role within the NEXUS pipeline. These prompts bridge the gap between a raw agent persona and its specific functional duties within a project phase.

### 1.1 Pipeline Controller (Agent Orchestrator)
The **Agent Orchestrator** (智能体编排者) acts as the central processing unit of the pipeline. It uses two primary activation modes:

*   **Full Pipeline Mode**: Used for high-level management of the 7-phase lifecycle [strategy/coordination/agent-activation-prompts.md:9-34](). It enforces the NEXUS protocol, ensuring that no phase advances without passing a quality gate [strategy/coordination/agent-activation-prompts.md:21-21]().
*   **Dev-Test Loop Mode**: A specialized mode for managing the iterative build process [strategy/coordination/agent-activation-prompts.md:36-59](). It coordinates the handoff between "Builders" (e.g., Frontend Developer) and "Validators" (e.g., Evidence Collector).

### 1.2 Departmental Activation Templates
Each department has a specific activation template that defines its reference documents and implementation requirements:

| Department | Key Role | Core Requirement | Verification Source |
| :--- | :--- | :--- | :--- |
| **Engineering** | `Backend Architect` | API response < 200ms (P95) | `API Tester` |
| **Design** | `UX Architect` | WCAG 2.1 AA Compliance | `Evidence Collector` |
| **Testing** | `Reality Checker` | Default status: "Needs Improvement" | Cross-referenced Evidence |
| **Support** | `Exec Summary Gen` | SCQA Framework (Max 500 words) | Quantitative Data |

Sources: [strategy/coordination/agent-activation-prompts.md:63-384]()

## 2. The Dev-Test Loop Logic

The coordination strategy centers on a strict **Dev-Test Loop**. This prevents the "hallucination cascade" where one agent builds upon the unverified errors of a previous agent.

### Data Flow: Task Execution to Validation
The following diagram illustrates how the `Agent Orchestrator` manages the flow between the `Builder` and the `Validator` using the activation prompts.

**Title: NEXUS Dev-Test Loop Data Flow**
```mermaid
graph TD
    subgraph "Orchestration Layer"
        ORCH["Agent Orchestrator (Controller)"]
    end

    subgraph "Execution Layer (Builders)"
        FE["Frontend Developer"]
        BE["Backend Architect"]
    end

    subgraph "Validation Layer (QA)"
        EC["Evidence Collector"]
        AT["API Tester"]
    end

    ORCH -- "Assigns Task (Task ID)" --> FE
    ORCH -- "Assigns Task (Task ID)" --> BE
    
    FE -- "Implementation Complete" --> EC
    BE -- "Endpoint Ready" --> AT

    EC -- "Pass/Fail + Evidence" --> ORCH
    AT -- "CURL Results + P95 Data" --> ORCH

    ORCH -- "Retry (Max 3)" --> FE
    ORCH -- "Escalate/Next Task" --> Final["Sprint Status Report"]
```
Sources: [strategy/coordination/agent-activation-prompts.md:36-59](), [strategy/nexus-strategy.md:75-92]()

## 3. Handoff Protocols

To avoid "Cold-Start Context Loss," NEXUS mandates a structured handoff format. This ensures that when a `UX Architect` finishes a design system, the `Frontend Developer` receives not just the code, but the strategic intent and constraints.

### 3.1 Handoff Structure
A standard NEXUS handoff package includes:
1.  **Context**: Project vision and current phase.
2.  **Inputs**: Paths to specific documentation (e.g., `strategy/playbooks/phase-1-strategy.md`).
3.  **Acceptance Criteria**: Verifiable "Definition of Done."
4.  **Evidence Requirements**: What screenshots or logs are needed for the next gate.

### 3.2 Phase-Specific Handoffs
The handoff content evolves as the project moves through the NEXUS pipeline:

*   **Phase 1 → Phase 2**: Transfer of the "Architecture Package" (CSS Design System, DB Schema, API Docs) [strategy/playbooks/phase-5-launch.md:253-273]().
*   **Phase 4 → Phase 5**: Transfer of the "Hardening Package" (Load test results, Security audit, Reality Checker approval) [strategy/playbooks/phase-5-launch.md:11-16]().

Sources: [strategy/nexus-strategy.md:21-21](), [strategy/playbooks/phase-5-launch.md:250-273]()

## 4. Scenario Runbook Coordination

Runbooks provide pre-coordinated "Agent Lineups" for specific business scenarios, utilizing the activation prompts to spin up a cohesive team instantly.

**Title: Scenario-to-Code-Entity Mapping**
```mermaid
graph LR
    subgraph "Scenario Runbooks (Natural Language Space)"
        MVP["Startup MVP (4-6 Weeks)"]
        ENT["Enterprise Feature (Compliance)"]
        INC["Incident Response (P0-P3)"]
    end

    subgraph "Agent Coordination (Code/Prompt Entity Space)"
        PROMPTS["agent-activation-prompts.md"]
        ORCH_P["Orchestrator Prompt"]
        DEV_P["Developer Prompt"]
        QA_P["QA Prompt"]
    end

    MVP -- "Activates" --> ORCH_P
    ENT -- "Requires" --> QA_P
    INC -- "Triggers" --> DEV_P
    
    ORCH_P -- "Enforces" --> STRAT["nexus-strategy.md"]
    QA_P -- "Validates" --> GATE["Quality Gates"]
```

### Key Coordination Scenarios:
*   **Incident Response (P0)**: Coordination is prioritized by speed. The `Infrastructure Maintainer` acts as the "Incident Commander," activating `DevOps Automation` for rollbacks and `Backend Architect` for root cause analysis [strategy/runbooks/scenario-incident-response.md:22-31]().
*   **Startup MVP**: Coordination is prioritized by "Value Verification." The `Rapid Prototyper` is activated to build only the core user flow, ignoring edge cases to meet a 48-hour feedback goal [strategy/runbooks/scenario-startup-mvp.md:48-51]().

Sources: [strategy/runbooks/scenario-incident-response.md:1-50](), [strategy/runbooks/scenario-startup-mvp.md:1-42]()

---

# Page: Validation & CI/CD

# Validation & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/lint-agents.yml](.github/workflows/lint-agents.yml)
- [AGENT-LIST.md](AGENT-LIST.md)
- [CATALOG.md](CATALOG.md)
- [package.json](package.json)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [support/support-supply-chain-strategist.md](support/support-supply-chain-strategist.md)

</details>



The `agency-agents-zh` repository employs a multi-layered quality assurance infrastructure to ensure that all 191+ AI agents maintain structural integrity and content quality. This infrastructure consists of local linting scripts and automated GitHub Actions workflows that validate Markdown frontmatter, section presence, and internal link consistency.

### System Overview: Quality Gate Architecture

The validation pipeline bridges the gap between raw Markdown files (Natural Language Space) and the structured data required by the conversion pipeline (Code Entity Space).

**Validation Flow: From File to CI Status**

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown Files)"
        A["Agent Markdown File"] --> B["YAML Frontmatter"]
        A --> C["Markdown Body"]
    end

    subgraph "Validation Logic (Code Entity Space)"
        D["scripts/lint-agents.sh"]
        E["ci.yml (Global Check)"]
        F["lint-agents.yml (Incremental)"]
    end

    B -- "REQUIRED_FRONTMATTER Check" --> D
    C -- "RECOMMENDED_SECTIONS_PATTERNS Check" --> D
    
    D -- "Local Execution" --> G["Developer Feedback"]
    
    A -- "push/PR to main" --> E
    A -- "git diff --diff-filter=ACMR" --> F
    
    E -- "Check Broken Links" --> H["GitHub Actions Status"]
    F -- "Run lint-agents.sh" --> H
```

**Sources:**
- [.github/workflows/ci.yml:1-63]()
- [.github/workflows/lint-agents.yml:1-62]()
- [scripts/lint-agents.sh:1-129]()

---

## 6.1 Agent Linter (lint-agents.sh)

The primary tool for ensuring agent quality is the `scripts/lint-agents.sh` script. This script performs a two-pass validation on agent files:

1.  **Structural Frontmatter Check**: Validates that the YAML frontmatter contains the mandatory `name`, `description`, and `color` fields [[scripts/lint-agents.sh:33-33]](). Missing fields result in an `ERROR` and a non-zero exit code.
2.  **Content Analysis**: Scans the Markdown body for recommended sections such as "Identity/身份", "Core Mission/核心使命", and "Critical Rules/关键规则" [[scripts/lint-agents.sh:36-40]](). It also checks if the body contains at least 50 words [[scripts/lint-agents.sh:87-90]](). These checks trigger `WARN` messages but do not fail the build locally.

For details on running the linter locally and the specific regex patterns used for section matching, see **[Agent Linter (lint-agents.sh)](#6.1)**.

**Sources:**
- [scripts/lint-agents.sh:33-40]()
- [scripts/lint-agents.sh:87-90]()
- [scripts/lint-agents.sh:122-128]()

---

## 6.2 GitHub Actions Workflows

The repository uses GitHub Actions to automate validation across three distinct workflows, ensuring that no broken agents or links are merged into the `main` branch.

### CI Workflow (`ci.yml`)
The `ci.yml` workflow performs global validation on every push or pull request to the `main` branch. It calculates the total agent count [[.github/workflows/ci.yml:17-19]]() and performs a fast frontmatter check across all 17 departmental directories [[.github/workflows/ci.yml:21-49]](). Additionally, it includes a broken link checker that validates all internal Markdown references within the `README.md` [[.github/workflows/ci.yml:52-62]]().

### Lint Agents Workflow (`lint-agents.yml`)
This workflow provides incremental linting. Instead of scanning the entire library, it uses `git diff --name-only --diff-filter=ACMR` to identify only the agent files that have been Added, Copied, Modified, or Renamed in the current PR [[.github/workflows/lint-agents.yml:37-42]](). It then passes these specific files to `scripts/lint-agents.sh` for deep validation [[.github/workflows/lint-agents.yml:61-61]]().

### Validation Entity Mapping

```mermaid
graph LR
    subgraph "GitHub Actions Workflows"
        CI[".github/workflows/ci.yml"]
        LINT[".github/workflows/lint-agents.yml"]
    end

    subgraph "Validation Functions/Logic"
        FM_CHECK["head -1 | grep '^---'"]
        LINK_CHECK["grep -oP '(?<=\]\()(?!http)[^)]+\.md'"]
        INC_LINT["git diff --diff-filter=ACMR"]
    end

    CI --> FM_CHECK
    CI --> LINK_CHECK
    LINT --> INC_LINT
    INC_LINT -->|Passes files to| LINT_SCRIPT["scripts/lint-agents.sh"]
```

For details on workflow triggers, the exclusion list for non-agent files, and the `ERRORS` counter logic, see **[GitHub Actions Workflows](#6.2)**.

**Sources:**
- [.github/workflows/ci.yml:17-62]()
- [.github/workflows/lint-agents.yml:37-61]()
- [scripts/lint-agents.sh:13-31]()

---

## Agent Schema Summary

All agents must adhere to the following structural rules validated by the CI/CD pipeline:

| Requirement | Type | Source Code Reference |
| :--- | :--- | :--- |
| **Opening Delimiter** | `ERROR` | `[[scripts/lint-agents.sh:51-55]]()` |
| **Required Fields** | `name`, `description`, `color` | `[[scripts/lint-agents.sh:33-33]]()` |
| **Section Patterns** | Identity, Mission, Rules | `[[scripts/lint-agents.sh:36-40]]()` |
| **Minimum Length** | 50 words | `[[scripts/lint-agents.sh:87-90]]()` |
| **Internal Links** | Must resolve to valid `.md` file | `[[.github/workflows/ci.yml:56-61]]()` |

**Sources:**
- [scripts/lint-agents.sh:33-90]()
- [.github/workflows/ci.yml:56-61]()

---

# Page: Agent Linter (lint-agents.sh)

# Agent Linter (lint-agents.sh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/lint-agents.yml](.github/workflows/lint-agents.yml)
- [AGENT-LIST.md](AGENT-LIST.md)
- [CATALOG.md](CATALOG.md)
- [package.json](package.json)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [support/support-supply-chain-strategist.md](support/support-supply-chain-strategist.md)

</details>



The `lint-agents.sh` script is the primary quality assurance tool for the `agency-agents-zh` library. It enforces structural integrity and content standards across the 193+ agent Markdown files, ensuring they remain compatible with the downstream conversion and installation pipelines.

## Overview and Purpose

The linter performs a two-pass validation of agent files to maintain a high standard for AI persona definitions [scripts/lint-agents.sh:3-6](). It distinguishes between **Errors** (blocking issues that fail the CI build) and **Warnings** (recommendations for content depth and best practices) [scripts/lint-agents.sh:42-43]().

### Validation Logic Flow

The following diagram illustrates how `lint-agents.sh` processes a Markdown file, transitioning from the raw "Natural Language Space" (Markdown text) into the "Code Entity Space" (frontmatter variables and body patterns).

**Diagram: Agent Validation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Markdown File)"
        RawFile["Agent .md File"]
        FM_Text["YAML Frontmatter Block"]
        Body_Text["Markdown Content Body"]
    end

    subgraph "Code Entity Space (lint-agents.sh)"
        Linter["lint_file() function"]
        FM_Parser["Frontmatter Extractor (awk)"]
        Body_Parser["Body Extractor (awk)"]
        
        Check_FM_Start{"Check '---' Start"}
        Check_Required{"Check REQUIRED_FRONTMATTER"}
        Check_Sections{"Check RECOMMENDED_SECTIONS_PATTERNS"}
        Check_Length{"Check Word Count (< 50)"}
    end

    RawFile --> Linter
    Linter --> Check_FM_Start
    Check_FM_Start -- "Missing" --> Error["ERROR: Missing frontmatter"]
    Check_FM_Start -- "Present" --> FM_Parser
    
    FM_Parser --> FM_Text
    FM_Text --> Check_Required
    Check_Required -- "Missing field" --> Error
    
    Linter --> Body_Parser
    Body_Parser --> Body_Text
    Body_Text --> Check_Sections
    Check_Sections -- "Missing Pattern" --> Warn["WARN: Missing Section"]
    
    Body_Text --> Check_Length
    Check_Length -- "Too Short" --> Warn
```
Sources: [scripts/lint-agents.sh:45-91]()

---

## Validation Rules

### 1. Structural Frontmatter Check (Errors)
The linter requires every agent file to begin with a valid YAML frontmatter block. Failure to meet these criteria results in an `exit 1` status, blocking PR merges [scripts/lint-agents.sh:122-125]().

*   **Opening Delimiter**: The first line of the file must be `---` [scripts/lint-agents.sh:49-55]().
*   **Required Fields**: The `REQUIRED_FRONTMATTER` array defines three mandatory keys [scripts/lint-agents.sh:33]():
    *   `name`: The display name of the agent.
    *   `description`: A concise summary used by tools like Cursor for vector search matching.
    *   `color`: A UI hint for supported integrations (e.g., `blue`, `purple`).

### 2. Content Analysis (Warnings)
Warnings do not block the build but highlight agents that may provide a sub-optimal experience for the LLM.

*   **Recommended Section Patterns**: The script checks for the presence of specific headers using the `RECOMMENDED_SECTIONS_PATTERNS` array [scripts/lint-agents.sh:36-40](). It supports both English and Chinese variants to accommodate the library's bilingual nature:
    *   `Identity|身份|记忆` (Identity/Memory)
    *   `Core Mission|核心使命` (Core Mission)
    *   `Critical Rules|关键规则` (Critical Rules)
*   **Content Threshold**: The body of the agent (content after the frontmatter) must contain at least **50 words** [scripts/lint-agents.sh:87-90](). This prevents "empty" or "stub" agents from being deployed.

---

## Implementation Details

The linter is written in Bash and utilizes `awk` for precise text extraction between delimiters.

### Key Functions and Variables

| Entity | Type | Description |
| :--- | :--- | :--- |
| `AGENT_DIRS` | Array | List of 17 departmental directories to scan (e.g., `engineering`, `marketing`) [scripts/lint-agents.sh:13-31](). |
| `lint_file()` | Function | The core validation logic for a single file [scripts/lint-agents.sh:45](). |
| `frontmatter` | Variable | Extracted using `awk 'NR==1{next} /^---$/{exit} {print}'` [scripts/lint-agents.sh:59](). |
| `body` | Variable | Extracted using `awk 'BEGIN{n=0} /^---$/{n++; next} n>=2{print}'` [scripts/lint-agents.sh:77](). |

### Directory Mapping
The script maps the "Natural Language" departmental concepts to specific filesystem paths defined in `AGENT_DIRS`.

**Diagram: Department to Directory Mapping**
```mermaid
graph LR
    subgraph "Logical Departments"
        Eng["Engineering (工程部)"]
        Mkt["Marketing (营销部)"]
        Game["Game Dev (游戏开发部)"]
    end

    subgraph "Filesystem Entities (AGENT_DIRS)"
        Dir_Eng["/engineering/"]
        Dir_Mkt["/marketing/"]
        Dir_Game["/game-development/"]
    end

    Eng --> Dir_Eng
    Mkt --> Dir_Mkt
    Game --> Dir_Game
```
Sources: [scripts/lint-agents.sh:13-31](), [AGENT-LIST.md:20-29]()

---

## Usage and CI Integration

### Local Execution
Developers should run the linter locally before submitting a Pull Request.

*   **Scan all agents**:
    ```bash
    ./scripts/lint-agents.sh
    ```
*   **Scan specific files**:
    ```bash
    ./scripts/lint-agents.sh engineering/engineering-software-architect.md
    ```
Sources: [scripts/lint-agents.sh:8-9]()

### CI/CD Pipeline
The linter is integrated into GitHub Actions via `.github/workflows/lint-agents.yml`. 

1.  **Trigger**: The workflow triggers on any `pull_request` that modifies files in the agent directories [lint-agents.yml:3-23]().
2.  **Incremental Linting**: It uses `git diff --name-only --diff-filter=ACMR` to identify only the changed files, passing them as arguments to `lint-agents.sh` to optimize execution time [lint-agents.yml:37-61]().
3.  **Global Validation**: A separate `ci.yml` workflow performs a global check on all files to ensure no broken internal links exist in the `README.md` [ci.yml:52-62]().

Sources: [.github/workflows/lint-agents.yml:1-62](), [.github/workflows/ci.yml:1-63]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/lint-agents.yml](.github/workflows/lint-agents.yml)
- [.github/workflows/sync-to-gitee.yml](.github/workflows/sync-to-gitee.yml)

</details>



The `agency-agents-zh` repository utilizes GitHub Actions to automate the validation of agent Markdown files, enforce structural integrity, and maintain a mirror on Gitee. These workflows ensure that every contribution adheres to the required schema before it is merged into the `main` branch.

## CI Workflow (ci.yml)

The `CI` workflow is the primary gatekeeper for the repository. It runs on every `push` or `pull_request` targeting the `main` branch [.github/workflows/ci.yml:3-7](). Its main responsibility is to perform a global validation of all agent files and verify the integrity of internal documentation links.

### Agent File Validation
The workflow identifies agent files by searching for `.md` files while explicitly excluding non-agent directories such as `.github`, `scripts`, `examples`, `integrations`, and `docs` [.github/workflows/ci.yml:26-28](). 

The validation logic performs the following checks:
1.  **Frontmatter Presence**: Ensures every agent file begins with the `---` delimiter [.github/workflows/ci.yml:31-35]().
2.  **Field Validation**: Extracts the first 20 lines of the file to verify the presence of the `name` and `description` fields [.github/workflows/ci.yml:38-43]().

### Link Integrity
The workflow also parses `README.md` for internal Markdown links using a regex pattern `(?<=\]\()(?!http)[^)]+\.md` [.github/workflows/ci.yml:61](). It verifies that every linked file actually exists in the file system, preventing broken navigation for users [.github/workflows/ci.yml:56-60]().

### Implementation Details
The workflow uses a local variable `ERRORS` to track failures. If any mandatory checks fail (like missing frontmatter), the script exits with code `1`, blocking the PR [.github/workflows/ci.yml:46-49]().

**Agent Validation Flow**

```mermaid
graph TD
    "Push/PR_to_main" --> "Checkout_Code[actions/checkout@v4]"
    "Checkout_Code" --> "Count_Agents[Count .md files]"
    "Count_Agents" --> "Loop_Files[Iterate through .md files]"
    "Loop_Files" --> "Exclude_Non_Agents{Is in exclusion list?}"
    "Exclude_Non_Agents" -- "Yes" --> "Next_File[Continue]"
    "Exclude_Non_Agents" -- "No" --> "Check_Frontmatter{Has --- opening?}"
    "Check_Frontmatter" -- "No" --> "Log_Error[::error Missing frontmatter]"
    "Check_Frontmatter" -- "Yes" --> "Check_Fields[Check name/description]"
    "Check_Fields" -- "Missing" --> "Log_Warning[::warning Missing field]"
    "Log_Error" --> "Increment_ERRORS[ERRORS++]"
    "Increment_ERRORS" --> "Next_File"
    "Check_Fields" -- "Success" --> "Next_File"
    "Next_File" --> "Check_Links[Check README.md internal links]"
    "Check_Links" --> "Exit_Logic{ERRORS > 0?}"
    "Exit_Logic" -- "Yes" --> "Fail_Build[exit 1]"
    "Exit_Logic" -- "No" --> "Success[exit 0]"
```

Sources: [.github/workflows/ci.yml:1-63]()

## Agent Linter Workflow (lint-agents.yml)

The `Lint Agent Files` workflow provides incremental validation. Instead of checking the entire repository, it targets only the files changed in a Pull Request [.github/workflows/lint-agents.yml:34-42]().

### Incremental Filtering
The workflow uses `git diff` with the `--diff-filter=ACMR` flag (Added, Copied, Modified, Renamed) to identify relevant changes [.github/workflows/lint-agents.yml:37](). It restricts its scope to the 18 departmental directories (e.g., `engineering/**`, `marketing/**`, `specialized/**`) [.github/workflows/lint-agents.yml:6-23]().

### Integration with scripts/lint-agents.sh
Once the list of changed files is generated, it is passed as an environment variable `CHANGED_FILES` to the `scripts/lint-agents.sh` script [.github/workflows/lint-agents.yml:57-61](). This script performs a deeper structural and content analysis (covered in detail in section 6.1).

**Incremental Linting Data Flow**

```mermaid
graph LR
    subgraph "GitHub_Actions_Environment"
        "PR_Event[.github/workflows/lint-agents.yml]" --> "Git_Diff[git diff --diff-filter=ACMR]"
        "Git_Diff" --> "Filter_Paths[Filter by department dirs]"
        "Filter_Paths" --> "GITHUB_OUTPUT[Set output: files]"
    end

    subgraph "Script_Execution"
        "GITHUB_OUTPUT" --> "Env_Var[CHANGED_FILES]"
        "Env_Var" --> "Lint_Script[scripts/lint-agents.sh]"
    end

    "Lint_Script" --> "Pass/Fail_Result"
```

Sources: [.github/workflows/lint-agents.yml:1-62]()

## Sync to Gitee Workflow (sync-to-gitee.yml)

The `Sync to Gitee` workflow maintains a mirror of the repository on Gitee to ensure accessibility for users in the Chinese market.

### Execution Trigger
- **Automated**: Runs on every `push` to the `main` branch [.github/workflows/sync-to-gitee.yml:4-5]().
- **Manual**: Supports `workflow_dispatch` for manual synchronization if needed [.github/workflows/sync-to-gitee.yml:6]().

### Synchronization Mechanism
The workflow performs a full checkout (depth 0) to preserve history [.github/workflows/sync-to-gitee.yml:15](). It adds a remote named `gitee` using a `GITEE_TOKEN` stored in GitHub Secrets for authentication [.github/workflows/sync-to-gitee.yml:19](). Finally, it performs a force push to the Gitee `main` branch [.github/workflows/sync-to-gitee.yml:20]().

Sources: [.github/workflows/sync-to-gitee.yml:1-21]()

## Summary of Workflow Commands

The workflows utilize standard GitHub Actions workflow commands to report status directly in the PR interface:

| Command | Usage | Location |
| :--- | :--- | :--- |
| `::error` | Stops the build; used for missing frontmatter or broken links. | [.github/workflows/ci.yml:32, 47, 58]() |
| `::warning` | Alerts the user without stopping the build; used for missing recommended fields. | [.github/workflows/ci.yml:41]() |
| `exit $ERRORS` | Returns the total count of failures as the exit code. | [.github/workflows/ci.yml:62]() |

Sources: [.github/workflows/ci.yml:32-62]()

---

# Page: Examples & Workflow Patterns

# Examples & Workflow Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/README.md](examples/README.md)
- [examples/nexus-spatial-discovery.md](examples/nexus-spatial-discovery.md)
- [examples/workflow-book-chapter.md](examples/workflow-book-chapter.md)
- [examples/workflow-landing-page.md](examples/workflow-landing-page.md)
- [examples/workflow-startup-mvp.md](examples/workflow-startup-mvp.md)
- [examples/workflow-with-memory.md](examples/workflow-with-memory.md)
- [examples/workflow-xiaohongshu-launch.md](examples/workflow-xiaohongshu-launch.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)

</details>



The `examples/` directory serves as the nexus for practical application within the `agency-agents-zh` ecosystem. While the core library defines 193 specialized personas, these examples demonstrate how to orchestrate them into cohesive, multi-agent units to solve complex, real-world problems. They provide templates for parallel execution, structured handoffs, and lifecycle management across different market contexts.

## 1. High-Level Orchestration Patterns

The examples utilize three primary patterns for agent interaction, often governed by the **NEXUS** strategy [strategy/nexus-strategy.md:73-93]().

| Pattern | Description | Example File |
|:---|:---|:---|
| **Parallel Discovery** | Multiple agents (8+) activated simultaneously to validate different facets of a single opportunity. | `nexus-spatial-discovery.md` |
| **Sequential Sprint** | A linear or branching chain of agents moving from strategy to implementation and QA. | `workflow-landing-page.md` |
| **Memory-Powered** | Using MCP (Model Context Protocol) to maintain state across sessions without manual copy-pasting. | `workflow-with-memory.md` |

### Code-to-Concept Mapping: Discovery Phase
This diagram bridges the natural language "Discovery" phase with the specific code entities (agents) defined in the library.

```mermaid
graph TD
    subgraph "Natural Language Space (Phase 0: Discovery)"
        A["Market Validation"]
        B["Technical Feasibility"]
        C["User Research"]
    end

    subgraph "Code Entity Space (Agent Definitions)"
        A --> Agent1["Product Trend Researcher (product/trend-researcher.md)"]
        B --> Agent2["Backend Architect (engineering/backend-architect.md)"]
        B --> Agent3["Tool Evaluator (testing/tool-evaluator.md)"]
        C --> Agent4["UX Researcher (design/ux-researcher.md)"]
    end

    Agent1 --> Output1["TAM/SAM/SOM Report"]
    Agent2 --> Output2["System Architecture Design"]
    Agent4 --> Output3["User Personas & Journey Maps"]
```
Sources: [strategy/nexus-strategy.md:129-143](), [examples/nexus-spatial-discovery.md:28-39]()

---

## 2. Nexus Spatial: Parallel Product Discovery

The `nexus-spatial-discovery.md` example illustrates an 8-agent parallel workflow. It simulates a 2026 scenario where the agency identifies an opportunity at the intersection of AI orchestration and spatial computing [examples/nexus-spatial-discovery.md:30-38]().

### Data Flow & Agent Roles
In this pattern, the **Agent Orchestrator** (or a lead human) provides the "Concept" as a shared context, and agents execute their specialized domains independently.

1.  **Product Trend Researcher**: Conducts competitive landscape analysis against tools like LangChain and CrewAI [examples/nexus-spatial-discovery.md:69-80]().
2.  **Backend Architect**: Designs an 8-service system architecture including API Gateways and Vector Databases [examples/nexus-spatial-discovery.md:141-155]().
3.  **Project Shepherd**: Generates a 35-week execution plan with 65 specific sprint tickets [examples/README.md:25-37]().
4.  **XR Interface Architect**: Defines the spatial UI specifications for VisionOS and WebXR [examples/nexus-spatial-discovery.md:21-26]().

Sources: [examples/nexus-spatial-discovery.md:1-50](), [examples/README.md:13-41]()

---

## 3. Chinese Social Media Launch (Xiaohongshu)

The `workflow-xiaohongshu-launch.md` is a localized workflow designed for the Chinese market. It focuses on the "Seed/Planting" (种草) strategy on the Xiaohongshu platform [examples/workflow-xiaohongshu-launch.md:1-7]().

### Workflow Implementation
The process is divided into four stages, emphasizing the feedback loop between creative agents and data agents.

```mermaid
sequenceDiagram
    participant XHS as 小红书运营 (XHS Operator)
    participant BG as 品牌守护者 (Brand Guardian)
    participant CC as 内容创作者 (Content Creator)
    participant DA as 数据分析师 (Data Analyst)

    Note over XHS, BG: Phase 1: Strategy
    XHS->>BG: Provide Brand Positioning
    BG-->>XHS: Content Audit Checklist

    Note over CC: Phase 2: Production
    XHS->>CC: Content Directions & Briefs
    BG->>CC: Brand Guidelines
    CC->>XHS: Draft Notes (Copy + Image Specs)

    Note over DA: Phase 3: Optimization
    XHS->>DA: Raw Performance Data
    DA-->>XHS: ROI Analysis & Optimization Plan
```

### Key Functions & Prompts
*   **Content Generation**: The `Content Creator` uses specific Xiaohongshu "Viral Title Formulas" (e.g., Number + Pain Point + Solution) [examples/workflow-xiaohongshu-launch.md:63-67]().
*   **Quality Gate**: The `Brand Guardian` provides a "Negative Keyword List" (绝对不能出现的) to ensure compliance with Chinese advertising laws and brand tone [examples/workflow-xiaohongshu-launch.md:44-52]().

Sources: [examples/workflow-xiaohongshu-launch.md:21-128]()

---

## 4. MCP Memory-Powered Handoffs

The `workflow-with-memory.md` example demonstrates the most advanced implementation: using the **Model Context Protocol (MCP)** to handle persistent state [examples/workflow-with-memory.md:1-4]().

### Technical Implementation
Instead of manual copy-pasting, agents use a set of standardized tools to interact with a memory server:
*   `remember`: Saves a deliverable with specific tags (e.g., `retroboard`, `sprint-plan`) [examples/workflow-with-memory.md:75-77]().
*   `recall`: Retrieves context from previous agents based on project tags [examples/workflow-with-memory.md:104-106]().
*   `rollback`: Reverts the project state if a **Reality Checker** (Quality Gate) rejects a deliverable [examples/workflow-with-memory.md:201-209]().

### Data Flow with Memory Integration
This diagram shows how the `Backend Architect` (engineering/backend-architect.md) consumes data from the `Sprint Prioritizer` (product/sprint-prioritizer.md) via the MCP layer.

```mermaid
graph LR
    subgraph "Agent Layer"
        SP["Sprint Prioritizer"]
        BA["Backend Architect"]
        RC["Reality Checker"]
    end

    subgraph "MCP Memory Server"
        Mem[("Persistent Context Store")]
    end

    SP -- "remember(sprint-plan, retroboard)" --> Mem
    Mem -- "recall(sprint-plan)" --> BA
    BA -- "remember(api-spec, retroboard)" --> Mem
    Mem -- "recall(all_context)" --> RC
    RC -- "rollback(api-spec)" --> Mem
```
Sources: [examples/workflow-with-memory.md:41-60](), [examples/workflow-with-memory.md:142-156]()

---

## 5. Adapting Examples for Projects

To adapt these workflows for custom technical projects, users should follow the **Activation Prompts** defined in the strategy layer:

1.  **Select Mode**: Choose between `NEXUS-Full` (12-24 weeks), `NEXUS-Sprint` (2-6 weeks), or `NEXUS-Micro` (1-5 days) [strategy/QUICKSTART.md:13-17]().
2.  **Initialize Orchestrator**: Activate the `Agent Orchestrator` (智能体编排者) using the standard template [strategy/QUICKSTART.md:23-42]().
3.  **Enforce Quality Gates**: Every transition must be gated by a "Gatekeeper" agent, such as the `Reality Checker` (现实检验者), who operates on the principle of "Evidence Over Words" [strategy/nexus-strategy.md:53-54](), [strategy/QUICKSTART.md:149-151]().

Sources: [strategy/nexus-strategy.md:119-125](), [strategy/QUICKSTART.md:1-152]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENT-LIST.md](AGENT-LIST.md)
- [CATALOG.md](CATALOG.md)
- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [engineering/engineering-code-reviewer.md](engineering/engineering-code-reviewer.md)
- [engineering/engineering-database-optimizer.md](engineering/engineering-database-optimizer.md)
- [engineering/engineering-git-workflow-master.md](engineering/engineering-git-workflow-master.md)
- [engineering/engineering-software-architect.md](engineering/engineering-software-architect.md)
- [engineering/engineering-sre.md](engineering/engineering-sre.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [integrations/mcp-memory/README.md](integrations/mcp-memory/README.md)
- [marketing/marketing-ai-citation-strategist.md](marketing/marketing-ai-citation-strategist.md)
- [marketing/marketing-book-co-author.md](marketing/marketing-book-co-author.md)
- [package.json](package.json)
- [scripts/convert.ps1](scripts/convert.ps1)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)
- [specialized/agents-orchestrator.md](specialized/agents-orchestrator.md)
- [specialized/recruitment-specialist.md](specialized/recruitment-specialist.md)
- [specialized/specialized-document-generator.md](specialized/specialized-document-generator.md)
- [specialized/specialized-french-consulting-market.md](specialized/specialized-french-consulting-market.md)
- [specialized/specialized-korean-business-navigator.md](specialized/specialized-korean-business-navigator.md)
- [specialized/specialized-mcp-builder.md](specialized/specialized-mcp-builder.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)
- [support/support-supply-chain-strategist.md](support/support-supply-chain-strategist.md)
- [support/support-support-responder.md](support/support-support-responder.md)
- [testing/testing-api-tester.md](testing/testing-api-tester.md)
- [testing/testing-reality-checker.md](testing/testing-reality-checker.md)

</details>



This glossary defines the technical terminology, architectural patterns, and Chinese-market specific concepts used throughout the `agency-agents-zh` codebase. It serves as a reference for onboarding engineers to understand how natural language personas are transformed into functional code entities.

## 1. Core Framework Concepts

The system is built on the principle of specialized AI personas that follow strict operational protocols rather than generic prompting.

| Term | Definition | Implementation Detail |
|:---|:---|:---|
| **Agent (智能体)** | A specialized AI persona defined in Markdown with a specific identity, mission, and rules. | Located in departmental directories (e.g., `engineering/`, `marketing/`). |
| **NEXUS** | The multi-agent orchestration framework that synchronizes individual agents into a functional network. | Defined in `strategy/nexus-strategy.md` [strategy/nexus-strategy.md:1-5](). |
| **Quality Gate (质量门禁)** | A mandatory validation step between NEXUS phases that requires objective evidence to proceed. | Managed by the `AgentsOrchestrator` [specialized/agents-orchestrator.md:25-30](). |
| **Frontmatter** | The YAML block at the top of agent `.md` files containing metadata like `name`, `description`, and `color`. | Parsed by `get_field` in `scripts/convert.sh` [scripts/convert.sh:62-69](). |
| **Slug** | A URL-friendly, unique identifier for an agent derived from its filename. | Generated by `slugify_from_file` [scripts/convert.sh:76-80](). |

**Agent Identity Structure**
```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["YAML Frontmatter"] --> B["Identity & Memory (身份与记忆)"]
        B --> C["Core Mission (核心使命)"]
        C --> D["Critical Rules (关键规则)"]
        D --> E["Deliverables (交付物)"]
    end

    subgraph "Code Entity Space (Integrations)"
        F["scripts/convert.sh"] -- "Parses" --> A
        F -- "Splits" --> G["SOUL.md (Personality)"]
        F -- "Splits" --> H["AGENTS.md (Workflow)"]
        F -- "Wraps" --> I[".mdc / .windsurfrules"]
    end

    A -- "Extracted by get_field()" --> F
    E -- "Extracted by get_body()" --> F
```
Sources: [scripts/convert.sh:62-74](), [specialized/agents-orchestrator.md:11-36](), [strategy/nexus-strategy.md:46-56]().

---

## 2. Chinese Market Jargon

The "zh" version of this library includes 46 original agents specifically designed for the Chinese digital ecosystem [README.md:14-18]().

*   **Xiaohongshu (小红书)**: A social media and e-commerce platform. Agents focus on "Seed Planting" (种草) notes and influencer collaboration [marketing/marketing-xiaohongshu-operator.md:99]().
*   **Private Domain (私域流量)**: Refers to user traffic that a brand owns and can access directly (e.g., WeChat Groups, Feishu). Managed by the `private-domain-operator` [README.md:150]().
*   **Feishu/DingTalk (飞书/钉钉)**: The dominant enterprise collaboration platforms in China. Agents focus on bot integration and workflow automation [engineering/engineering-feishu-integration-developer.md:66](), [engineering/engineering-dingtalk-integration-developer.md:67]().
*   **ToG (Government Affairs)**: Specialized agents for government digital presales and compliance [README.md:7]().
*   **Kuaishou/Douyin (快手/抖音)**: Short-video platforms. Jargon includes "Old Iron Culture" (老铁文化) for Kuaishou and "Algorithm Optimization" for Douyin [README.md:163-165]().

Sources: [README.md:161-175](), [AGENT-LIST.md:99-115]().

---

## 3. Pipeline & Tooling Terms

### 3.1 Conversion Logic
*   **Aggregation Pattern**: Used for tools like Aider and Windsurf where all 193 agents are concatenated into a single file (`CONVENTIONS.md` or `.windsurfrules`).
*   **Mode: Subagent**: A specific header added during `Convert-OpenCode` to define agent behavior in the OpenCode environment [scripts/convert.ps1:157]().
*   **Heuristic Splitting**: The process in `convert_openclaw` where a single Markdown file is split into `SOUL.md` and `AGENTS.md` based on header keywords like "Identity" or "Rules" [scripts/convert.sh:242-265]().

### 3.2 Installation Scopes
*   **Global Scope**: Installation to user home directories (e.g., `~/.claude/agents/` or `~/.openclaw/`).
*   **Project Scope**: Installation to the current working directory (e.g., `.cursor/rules/` or `.trae/rules/`).

**Data Flow: From Markdown to Tool**
```mermaid
graph LR
    subgraph "Source"
        MD["engineering/*.md"]
    end

    subgraph "Transformation (scripts/convert.sh)"
        CV["get_field()"]
        BY["get_body()"]
    end

    subgraph "Deployment (scripts/install.sh)"
        CL["~/.claude/agents/"]
        CU[".cursor/rules/*.mdc"]
        OC["~/.openclaw/workspace/"]
    end

    MD --> CV
    MD --> BY
    CV --> CL
    BY --> CL
    CV --> CU
    BY --> CU
    CV --> OC
    BY --> OC
```
Sources: [scripts/convert.sh:112-240](), [scripts/install.sh:121-173](), [scripts/convert.ps1:107-205]().

---

## 4. Orchestration & Coordination

| Term | Definition | Implementation |
|:---|:---|:---|
| **Agent Coordination Matrix** | A 9-department mapping defining which agents interact during specific project phases. | [strategy/nexus-strategy.md:57-70]() |
| **Dev-QA Loop** | A continuous cycle where an implementation agent's work is verified by a QA agent before moving to the next task. | [specialized/agents-orchestrator.md:77-94]() |
| **EvidenceQA** | A specialized testing agent that uses screenshots and logs to provide PASS/FAIL decisions. | [specialized/agents-orchestrator.md:88-93]() |
| **Handoff Document** | A standardized context transfer format used when moving from one NEXUS phase to another. | [strategy/nexus-strategy.md:21]() |
| **Reality Checker** | An agent that performs final integration testing, defaulting to "NEEDS WORK" unless overwhelming evidence is found. | [specialized/agents-orchestrator.md:103-104]() |

Sources: [strategy/nexus-strategy.md:75-93](), [specialized/agents-orchestrator.md:110-145]().

---

## 5. Departmental Abbreviations

Used in file naming and orchestration logs:
*   **ACAD**: Academic (`academic/`)
*   **ENG**: Engineering (`engineering/`)
*   **MKT**: Marketing (`marketing/`)
*   **PM**: Project Management (`project-management/`)
*   **QA**: Testing/Quality Assurance (`testing/`)
*   **SC**: Spatial Computing (`spatial-computing/`)
*   **SPEC**: Specialized Agents (`specialized/`)

Sources: [AGENT-LIST.md:20-30](), [CATALOG.md:9-165]().