# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [skills.sh.json](skills.sh.json)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This page describes the `vercel-labs/agent-skills` repository: what it is, the skills it contains, how they are classified, and how to install them. It includes the latest skills for Vercel optimization, CLI authentication, documentation auditing, and advanced React transitions.

---

## What This Repository Is

`vercel-labs/agent-skills` is a monorepo containing a collection of **skills** for AI coding agents. A skill is a packaged set of instructions, rules, and/or scripts that extends what an agent can do. Skills follow the [Agent Skills](https://agentskills.io/) format: each skill lives in its own directory under `skills/` and is defined by a mandatory `SKILL.md` file that tells the agent when and how to apply it [AGENTS.md:13-22]().

The repository contains:
- **Ten active and instructional skills** under `skills/` [README.md:11-160]() [skills.sh.json:8-30]().
- **Tooling and build packages** under `packages/` for compiling rule files [README.md:147]().

Sources: [README.md:1-5](), [AGENTS.md:1-22](), [skills.sh.json:1-33]()

---

## Repository Layout

**Diagram: Directory Structure and Key Entities**

```mermaid
graph TD
    ROOT["vercel-labs/agent-skills"]
    ROOT --> SKILLS["skills/"]
    ROOT --> PKGS["packages/"]
    ROOT --> AGENTS_ROOT["AGENTS.md (Skill Authoring Guide)"]

    subgraph "Vercel & Deployment Skills"
        SKILLS --> VO["vercel-optimize/"]
        SKILLS --> DTV["deploy-to-vercel/"]
        SKILLS --> VDC["vercel-deploy-claimable/"]
        SKILLS --> VCT["vercel-cli-with-tokens/"]
    end

    subgraph "React & UI Skills"
        SKILLS --> RBP["react-best-practices/"]
        SKILLS --> RVT["react-view-transitions/"]
        SKILLS --> RNS["react-native-skills/"]
        SKILLS --> CP["composition-patterns/"]
    end

    subgraph "Guidelines & Audits"
        SKILLS --> WDG["web-design-guidelines/"]
        SKILLS --> WG["writing-guidelines/"]
    end

    PKGS --> BUILD["react-best-practices-build/"]
```

Sources: [README.md:1-147](), [skills.sh.json:1-33]()

---

## Skill Classification

Skills are categorized into two behavioral modes: **Instructional** (providing knowledge) and **Active** (executing code).

| Category | Description | Skills |
|---|---|---|
| **Instructional** | Extends the agent's knowledge base via rules. Can be local (compiled) or remote (fetched via WebFetch). | `react-best-practices`, `react-native-skills`, `composition-patterns`, `web-design-guidelines`, `writing-guidelines`, `react-view-transitions` |
| **Active** | Extends the agent's capability by providing executable scripts to interact with APIs or local files. | `vercel-optimize`, `deploy-to-vercel`, `vercel-deploy-claimable`, `vercel-cli-with-tokens` |

### Skill Implementation Patterns

**Diagram: Skill Patterns Mapped to Code Entities**

```mermaid
graph TD
    subgraph "Compiled Instructional (Local Rules)"
        RBP_MD["skills/react-best-practices/SKILL.md"]
        RBP_RULES["skills/react-best-practices/rules/*.md"]
        RBP_AGENTS["skills/react-best-practices/AGENTS.md"]
        RBP_RULES -->|"build.ts"| RBP_AGENTS
    end

    subgraph "Dynamic Instructional (Remote Rules)"
        WG_SKILL["skills/writing-guidelines/SKILL.md"]
        WG_REMOTE["raw.githubusercontent.com/.../command.md"]
        WG_SKILL -->|"WebFetch"| WG_REMOTE
    end

    subgraph "Active (Scripts & APIs)"
        VO_SKILL["skills/vercel-optimize/SKILL.md"]
        VO_SCRIPTS["skills/vercel-optimize/scripts/*.mjs"]
        VO_SKILL -->|"Invokes"| VO_SCRIPTS
        VO_SCRIPTS -->|"Vercel REST API"| VERCEL["Vercel Platform"]
    end
```

Sources: [README.md:11-160](), [AGENTS.md:71-88](), [skills/writing-guidelines/SKILL.md:14-29]()

---

## Summary of Skills

### Vercel & Deployment
*   **`vercel-optimize`**: An observability-first audit pipeline. It collects Vercel metrics (Observability Plus) to investigate specific slow or expensive routes [README.md:11-21]().
*   **`deploy-to-vercel`**: The standard path for production setups. Handles Git-push linking, authenticated CLI deployments, and environment variable sync [README.md:160]().
*   **`vercel-deploy-claimable`**: Designed for instant, unauthenticated deployments (e.g., from a Claude conversation). Returns a Preview URL and a Claim URL for ownership transfer [README.md:160-185]().
*   **`vercel-cli-with-tokens`**: Enables non-interactive Vercel CLI use by discovering tokens in `.env` files or environment variables instead of requiring `vercel login` [README.md:160]().

### React & Performance
*   **`react-best-practices`**: 40+ rules from Vercel Engineering focusing on waterfalls, bundle size, and SSR performance [README.md:23-43]().
*   **`react-view-transitions`**: Instructions for implementing smooth animations using the browser's View Transition API and Next.js integration [README.md:118-141]().
*   **`react-native-skills`**: 35+ rules for Expo and React Native, covering FlashList, Reanimated, and platform-specific patterns [README.md:97-117]().
*   **`composition-patterns`**: Architectural guidance to avoid "boolean prop explosion" through compound components and state lifting [README.md:142-159]().

### Design & Writing Audits
*   **`web-design-guidelines`**: Audits UI code against 100+ rules for accessibility (Aria), UX, and performance [README.md:44-69]().
*   **`writing-guidelines`**: Reviews documentation and prose against the Vercel writing handbook, checking voice, tone, and structure [README.md:70-96]().

Sources: [README.md:11-192](), [skills/writing-guidelines/SKILL.md:1-8]()

---

## Trigger Conditions

Agents decide which skill to use based on the `description` and `name` in the `SKILL.md` frontmatter [AGENTS.md:71-80]().

**Diagram: Natural Language to Skill Mapping**

```mermaid
flowchart TD
    PROMPT["User Prompt"]

    PROMPT -->|"Optimize my Vercel bill"| VO["vercel-optimize"]
    PROMPT -->|"Deploy this app"| DTV["deploy-to-vercel"]
    PROMPT -->|"Review my UI/Accessibility"| WDG["web-design-guidelines"]
    PROMPT -->|"Check my docs/writing"| WG["writing-guidelines"]
    PROMPT -->|"Make this component faster"| RBP["react-best-practices"]
    PROMPT -->|"Add a page transition"| RVT["react-view-transitions"]
```

Sources: [README.md:15-169](), [skills/writing-guidelines/SKILL.md:1-3]()

---

## Installation

Skills can be installed via the `skills.sh` registry:

```bash
npx skills add vercel-labs/agent-skills
```

This command adds the collection to the agent's environment. For manual installation into specific agents (like Claude Code), files are typically copied to `~/.claude/skills/` [AGENTS.md:90-103]().

Sources: [README.md:194-196](), [AGENTS.md:90-109]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This page guides end users through installing and using skills from the agent-skills repository. It covers the installation process for both Claude Code and claude.ai environments, basic usage patterns, and initial troubleshooting steps. For detailed installation procedures, see [Installation Methods](#2.1). For hands-on tutorials with specific skills, see [Quick Start: React Performance Review](#2.2), [Quick Start: Deploying with vercel-deploy](#2.3), and [Quick Start: UI Audits with web-design-guidelines](#2.4). For information about creating new skills, see [Agent Skills Framework](#3).

## Prerequisites

Before installing skills, ensure you have access to one of the following:

| Environment | Access Method | Installation Type |
|------------|---------------|-------------------|
| **Claude Code** | Desktop application at [claude.com/claude-code](https://claude.com/claude-code) | Filesystem-based |
| **claude.ai** | Web interface at [claude.ai](https://claude.ai) | Knowledge-based |

No additional CLI tools, authentication credentials, or API keys are required for basic skill usage. The skills in this repository are designed for zero-friction deployment and operation.

**Sources:** [README.md:1-54]()

## Target Environments

Skills can be installed in two distinct Claude environments, each with different installation mechanisms and operational characteristics:

### Environment Comparison

```mermaid
graph TB
    subgraph User["User's System"]
        REPO["agent-skills Repository<br/>GitHub"]
    end
    
    subgraph ClaudeCode["Claude Code Environment"]
        CCFS["~/.claude/skills/<br/>Filesystem"]
        CCLOADER["Skill Loader"]
        CCEXEC["Script Executor<br/>(Local Bash)"]
        
        CCFS --> CCLOADER
        CCLOADER --> CCEXEC
    end
    
    subgraph ClaudeAI["claude.ai Environment"]
        CAKNOW["Project Knowledge<br/>or Conversation"]
        CALOADER["Skill Loader"]
        CAEXEC["Script Executor<br/>(Sandboxed)"]
        CAFIREWALL["Network Firewall<br/>(Domain Allowlist)"]
        
        CAKNOW --> CALOADER
        CALOADER --> CAEXEC
        CAEXEC --> CAFIREWALL
    end
    
    REPO -->|"cp -r"| CCFS
    REPO -->|"Upload/Paste"| CAKNOW
    
    CCEXEC -->|"Direct Network Access"| NET["External Services<br/>*.vercel.com"]
    CAFIREWALL -->|"Allowed Domains Only"| NET
```

**Key Differences:**

| Feature | Claude Code | claude.ai |
|---------|-------------|-----------|
| **Installation** | Copy to `~/.claude/skills/` directory | Add to Project Knowledge or paste in conversation |
| **File Access** | Full filesystem access | Sandboxed environment |
| **Network Access** | Unrestricted | Requires domain allowlisting |
| **Skill Persistence** | Permanent (filesystem) | Per-project or per-conversation |
| **Script Execution** | Local Bash environment | Sandboxed executor |

**Sources:** [README.md:40-54]()

## Installation Overview

Skills follow the [Agent Skills format](https://agentskills.io/) and consist of two components:

1.  **`SKILL.md`** - Instructions that Claude reads to understand when and how to use the skill
2.  **`scripts/` directory** - Executable Bash scripts that perform the actual work

### Basic Installation Steps

#### For Claude Code

```bash
# Navigate to the repository
cd agent-skills

# Copy desired skill to Claude Code skills directory
cp -r skills/vercel-deploy ~/.claude/skills/

# Verify installation
ls ~/.claude/skills/vercel-deploy
```

#### For claude.ai

Two methods are available:

**Method 1: Project Knowledge** (Recommended)
1.  Download or clone the repository
2.  Navigate to your claude.ai project
3.  Add the skill's `.zip` file to Project Knowledge

**Method 2: Direct Paste**
1.  Open the skill's `SKILL.md` file
2.  Copy the entire contents
3.  Paste into a new claude.ai conversation

For complete installation instructions including troubleshooting, see [Installation Methods](#2.1).

**Sources:** [README.md:40-54]()

## Skill Discovery and Activation

Once installed, skills become available automatically. Claude activates skills based on natural language triggers in user requests.

### Skill Activation Workflow

```mermaid
graph LR
    USER["User Input<br/>'Deploy my app'"]
    MATCH["Pattern Matching"]
    SKILLMD["SKILL.md Loading"]
    INTERPRET["Instruction<br/>Interpretation"]
    EXEC["Script Execution<br/>(scripts/deploy.sh)"]
    OUTPUT["Formatted Output"]
    
    USER --> MATCH
    MATCH -->|"Matches description"| SKILLMD
    SKILLMD -->|"Full skill loaded"| INTERPRET
    INTERPRET -->|"bash /mnt/skills/..."| EXEC
    EXEC -->|"stdout/stderr"| OUTPUT
    OUTPUT --> USER
```

### Trigger Phrase Examples

Each skill responds to specific natural language patterns defined in its `description` field:

| Skill | Trigger Phrases | Activated Script |
|-------|----------------|------------------|
| **vercel-deploy-claimable** | "Deploy my app"<br/>"Push this live"<br/>"Deploy and give me the link" | `scripts/deploy.sh` |
| **web-design-guidelines** | "Review my UI"<br/>"Check accessibility"<br/>"Audit design" | (Inline logic in SKILL.md) |
| **react-best-practices** | "Review code for performance issues"<br/>"Optimize bundle size" | (Inline logic in SKILL.md) |
| **writing-guidelines** | "Review my docs"<br/>"Check writing style" | (Inline logic in SKILL.md) |

**Sources:** [README.md:13-20](), [README.md:28-33](), [README.md:48-54](), [README.md:75-80](), [README.md:165-170](), [skills/writing-guidelines/SKILL.md:1-3]()

## Basic Usage Patterns

### Pattern 1: Simple Command

Direct request with no additional context:

```
Deploy my app
```

Claude will:
1.  Activate the `vercel-deploy-claimable` skill
2.  Package the current directory
3.  Execute `scripts/deploy.sh`
4.  Return preview URL and claim URL

### Pattern 2: Command with Context

Request with specific parameters:

```
Deploy the ./frontend directory as a Next.js app
```

Claude will:
1.  Parse the directory path and framework hint
2.  Pass appropriate arguments to the script
3.  Execute deployment with specified context

### Pattern 3: Follow-up Questions

Claude maintains skill context across conversation turns:

```
User: Deploy my app
Claude: [Deployment complete with URLs]
User: How do I claim ownership?
Claude: [Explains claim URL process using skill knowledge]
```

**Sources:** [README.md:165-170]()

## Verifying Installation

### For Claude Code

After installing a skill, verify it was loaded correctly:

```
List my available skills
```

Claude should report the skill name and description from the YAML front matter in `SKILL.md`.

### For claude.ai

Verify the skill is accessible:

```
What skills do you have access to?
```

If using Project Knowledge, the skill should appear in the project's knowledge sources list.

## Network Access Configuration

Skills that interact with external services require network access. In claude.ai, this requires explicit configuration.

### Network Access Flow

```mermaid
graph TB
    SKILL["Skill Execution<br/>(e.g., vercel-deploy-claimable)"]
    API["External API Call<br/>(claude-skills-deploy.vercel.app)"]
    CHECK["Domain Allowlist Check"]
    SUCCESS["Request Proceeds"]
    FAIL["Network Egress Error"]
    CONFIG["Admin Settings<br/>claude.ai/admin-settings/capabilities"]
    
    SKILL --> API
    API --> CHECK
    CHECK -->|"Domain Allowed"| SUCCESS
    CHECK -->|"Domain Blocked"| FAIL
    FAIL -->|"User Action Required"| CONFIG
    CONFIG -->|"Add *.vercel.app"| CHECK
```

### Required Domains

| Skill | Required Domain | Purpose |
|-------|----------------|---------|
| **vercel-deploy-claimable** | `*.vercel.app` | Deployment API access |
| **web-design-guidelines** | `raw.githubusercontent.com` | Fetching dynamic rules |
| **writing-guidelines** | `raw.githubusercontent.com` | Fetching dynamic rules |

If you encounter "network egress error", see [Troubleshooting](#troubleshooting) below.

**Sources:** [skills/writing-guidelines/SKILL.md:26-27]()

## Skill Structure Reference

For reference, each skill directory follows this structure:

```
skills/
  vercel-deploy-claimable/
    SKILL.md                    # Skill instructions (YAML + Markdown)
    scripts/
      deploy.sh                 # Deployment automation script
  vercel-deploy-claimable.zip   # Packaged for distribution
```

The `SKILL.md` file contains:
-   YAML front matter with `name` and `description` fields
-   Markdown documentation including usage, examples, and troubleshooting
-   Script invocation paths: `/mnt/skills/user/{skill-name}/scripts/{script}.sh`

## Troubleshooting

### Issue: Network Egress Error (claude.ai)

**Symptom:**
```
Error: Network egress blocked for domain claude-skills-deploy.vercel.app
```

**Solution:**
1.  Navigate to [claude.ai/admin-settings/capabilities](https://claude.ai/admin-settings/capabilities)
2.  Add `*.vercel.app` and `raw.githubusercontent.com` to the allowed domains list, as needed by the skills you intend to use.
3.  Retry the operation

This is required because claude.ai sandboxes network access for security.

**Sources:** [skills/writing-guidelines/SKILL.md:26-27]()

### Issue: Skill Not Found (Claude Code)

**Symptom:**
```
I don't have access to that skill
```

**Solution:**
1.  Verify the skill directory exists: `ls ~/.claude/skills/vercel-deploy-claimable`
2.  Confirm `SKILL.md` is present and readable
3.  Restart Claude Code to reload skill definitions

### Issue: Script Execution Fails

**Symptom:**
```
Error executing script: Permission denied
```

**Solution (Claude Code only):**
```bash
# Make scripts executable
chmod +x ~/.claude/skills/vercel-deploy-claimable/scripts/*.sh
```

## Next Steps

### Try the Skills

Start with hands-on tutorials for the available skills:

-   **[Quick Start: React Performance Review](#2.2)** - Step-by-step guide to using `react-best-practices` to review an existing component for performance issues.
-   **[Quick Start: Deploying with vercel-deploy](#2.3)** - Step-by-step guide to deploying your first application using `vercel-deploy-claimable`.
-   **[Quick Start: UI Audits with web-design-guidelines](#2.4)** - Learn to audit interfaces against web design standards using `web-design-guidelines`.

### Learn the Framework

For developers interested in creating custom skills:

-   **[Agent Skills Framework](#3)** - Comprehensive documentation of the skill format and architecture
-   **[Creating a New Skill](#3.5)** - Step-by-step guide to building and packaging a new skill

### Explore Existing Skills

Detailed reference documentation for the included skills:

-   **[react-best-practices Skill](#4)** - Technical documentation for the React performance optimization skill.
-   **[vercel-deploy-claimable Skill](#5)** - Complete technical documentation for the deployment skill.
-   **[web-design-guidelines Skill](#6)** - Technical documentation for the UI audit skill.
-   **[writing-guidelines Skill](#13)** - Technical documentation for the writing style audit skill.

**Sources:** [README.md:1-192]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills.sh.json](skills.sh.json)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This document provides technical details on how to install skills from the `agent-skills` repository into AI coding agent environments. It covers the primary installation command, alternative manual paths, and the underlying data flow between the agent and the skill definitions.

## Primary Installation: npx skills add

The recommended method for adding skills to a local environment (such as Claude Code) is using the `npx skills add` command. This command automates the retrieval, extraction, and placement of skill assets into the agent's expected directory.

### Implementation and Data Flow

The `npx skills add` command interacts with the `skills.sh` registry to resolve skill names to their distribution packages.

```mermaid
graph TD
    subgraph "Registry Space (Natural Language Space)"
        REG["skills.sh Registry"]
        SK_MAP["skills.sh.json groupings"]
    end

    subgraph "Local Environment (Code Entity Space)"
        NPX["npx skills add [skill-name]"]
        FS_SKILLS["~/.claude/skills/"]
        SKILL_DIR["[skill-name] directory"]
        SKILL_MD["SKILL.md (frontmatter)"]
        SCRIPTS["scripts/ directory"]
    end

    NPX -- "1. Lookup skill" --> REG
    REG -- "2. Resolve via" --> SK_MAP
    REG -- "3. Download .zip" --> NPX
    NPX -- "4. Extract to" --> FS_SKILLS
    FS_SKILLS -- "Contains" --> SKILL_DIR
    SKILL_DIR -- "Defines logic" --> SKILL_MD
    SKILL_DIR -- "Provides logic" --> SCRIPTS
```

**Skill Resolution Logic**
The `skills.sh.json` file defines the canonical groupings and names for the skills available in this repository [skills.sh.json:1-32]().

Sources: [README.md:196-200](), [skills.sh.json:1-32]()

## Alternative Installation Paths

While `npx` is the preferred path for CLI-based agents, alternative methods exist for web-based environments or manual setups.

### 1. Manual Filesystem Installation (Claude Code)
Claude Code loads skills from `~/.claude/skills/`. You can manually clone the repository and copy specific skill directories.

1. Clone the repository: `git clone https://github.com/vercel-labs/agent-skills.git`.
2. Copy the desired skill folder (e.g., `skills/react-best-practices`) to `~/.claude/skills/`.

### 2. Project Knowledge Upload (claude.ai)
For the `claude.ai` web interface, skills are added by uploading the `SKILL.md` and associated scripts to a Project's Knowledge base.

| Environment | Mechanism | Data Source |
| :--- | :--- | :--- |
| **Claude Code** | Filesystem | `~/.claude/skills/[skill-name]/` |
| **claude.ai** | Project Knowledge | Uploaded `SKILL.md` + Scripts |
| **Custom Agents** | Context Injection | Raw string content of `SKILL.md` |

Sources: [README.md:1-200]()

## Skill Activation and Runtime Execution

Once installed, the agent uses the `SKILL.md` frontmatter to determine when a skill should be activated.

### Activation Flow: From Trigger to Script

The transition from a natural language prompt to a code execution follows a specific lifecycle:

```mermaid
sequenceDiagram
    participant User as "User Prompt"
    participant Agent as "AI Agent (Context)"
    participant SkillMD as "SKILL.md"
    participant Script as "Executable Script"

    User->>Agent: "Deploy my app to Vercel"
    Agent->>SkillMD: "Scan 'description' and 'metadata' triggers"
    Note over SkillMD: Match found in vercel-deploy-claimable
    SkillMD-->>Agent: "Load full instructions"
    Agent->>Script: "Invoke scripts/deploy.sh"
    Script-->>Agent: "Stdout: Preview URL"
    Agent->>User: "Deployment successful: [URL]"
```

**Key Code Entities in Activation:**
- **`SKILL.md`**: Contains the `name`, `description`, and `metadata` used for trigger matching [skills/writing-guidelines/SKILL.md:1-8]().
- **`scripts/`**: Contains the actual logic executed by the agent (e.g., `deploy.sh`) [README.md:178-184]().

Sources: [skills/writing-guidelines/SKILL.md:1-40](), [README.md:178-184]()

## Network Configuration for Installation

Certain skills require network access to fetch dynamic rules at runtime. For example, `writing-guidelines` and `web-design-guidelines` use `WebFetch` to retrieve the latest rules from GitHub [skills/writing-guidelines/SKILL.md:21-30]().

### Dynamic Rule Fetching Flow

```mermaid
graph LR
    subgraph "Agent Runtime"
        TRIGGER["Trigger Match"]
        EXEC["Skill Execution"]
    end

    subgraph "Remote Source"
        URL["https://raw.githubusercontent.com/.../command.md"]
    end

    TRIGGER --> EXEC
    EXEC -- "WebFetch (GET)" --> URL
    URL -- "Markdown Rules" --> EXEC
    EXEC -- "Audit Files" --> REPORT["terse file:line output"]
```

**Implementation Detail:**
The `writing-guidelines` skill explicitly defines the source URL in its `SKILL.md` and instructs the agent to fetch fresh guidelines before each review [skills/writing-guidelines/SKILL.md:21-30]().

Sources: [skills/writing-guidelines/SKILL.md:14-30]()

---

# Page: Quick Start: React Performance Review

# Quick Start: React Performance Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/SKILL.md](skills/react-best-practices/SKILL.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/js-request-idle-callback.md](skills/react-best-practices/rules/js-request-idle-callback.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



This page walks through using the `react-best-practices` skill to audit an existing React or Next.js component for performance issues. It covers how to phrase your request, what the agent does in response, and how to interpret the recommendations it applies.

This page focuses on the **review** use case. For information about the skill's complete rule catalog organized by category, see [4.1 Skill Overview and Rule Categories](). For installation, see [2.1 Installation Methods]().

---

## Prerequisites

The `react-best-practices` skill must be installed and registered with your agent. Verify by checking that `skills/react-best-practices/AGENTS.md` exists in your project's skill directory after running:

```bash
npx skills add vercel-labs/agent-skills
```

Once installed, the agent loads the comprehensive rule set from `AGENTS.md` when the skill is triggered. [skills/react-best-practices/AGENTS.md:1-17]().

---

## How the Skill Is Triggered

The skill activates when the agent detects intent matching any of the conditions declared in the skill metadata. [skills/react-best-practices/SKILL.md:2-3]().

| Situation | Example Trigger Phrase |
|---|---|
| Review an existing component | `"Review this component for performance issues"` |
| General review request | `"Check this file for React best practices"` |
| Optimization task | `"Help me optimize this Next.js page"` |
| Data fetching review | `"Is this data fetching pattern correct?"` |
| Bundle concern | `"Why is my bundle so large?"` |

The agent does **not** need the exact words "react-best-practices". Natural language matching on keywords like "React", "Next.js", "component", "performance", "optimize", or "bundle" is sufficient. [skills/react-best-practices/SKILL.md:3-3]().

**Diagram: Natural Language to Skill Invocation**

```mermaid
flowchart TD
    NL["Natural language prompt\n(e.g. 'review this component for performance')"]
    MATCH["Agent trigger matching\n(keywords: React, Next.js, component,\nperformance, optimize, bundle)"]
    SKILL["SKILL.md\nskills/react-best-practices/SKILL.md"]
    AGENTS["AGENTS.md\nskills/react-best-practices/AGENTS.md\n(40+ rules compiled inline)"]
    CATS["8 rule categories loaded into context"]

    NL --> MATCH
    MATCH -->|"trigger condition matched"| SKILL
    SKILL -->|"points agent to"| AGENTS
    AGENTS --> CATS
```

Sources: [skills/react-best-practices/SKILL.md:2-3](), [skills/react-best-practices/AGENTS.md:15-17]()

---

## Step-by-Step: Reviewing a Component

### Step 1 — Open the component file
Have the component file open in your editor or paste it into the conversation. The agent needs access to the source. For example:
`Review ProfileCard.tsx for performance issues.`

### Step 2 — Send the review prompt
The agent reads the `AGENTS.md` rule set and begins scanning the component. The review proceeds in priority order, starting with **CRITICAL** rules. [skills/react-best-practices/SKILL.md:25-34]().

### Step 3 — Receive annotated feedback
The agent produces feedback grouped by rule category. Each finding references the specific rule that was violated, and the agent may optionally apply fixes directly if you ask it to.

---

## What the Agent Checks

The agent works through the rule categories in priority order. The table below maps each category to its prefix in `rules/`, its declared priority, and the types of issues it catches. [skills/react-best-practices/SKILL.md:25-34]().

| Priority | Category | Rule Prefix | Example Issues Caught |
|---|---|---|---|
| 1 (CRITICAL) | Eliminating Waterfalls | `async-` | Sequential `await` calls that could be parallel |
| 2 (CRITICAL) | Bundle Size Optimization | `bundle-` | Barrel file imports, missing dynamic imports |
| 3 (HIGH) | Server-Side Performance | `server-` | Missing `React.cache()`, unauthenticated server actions |
| 4 (MEDIUM-HIGH) | Client-Side Data Fetching | `client-` | Missing SWR deduplication, non-passive scroll listeners |
| 5 (MEDIUM) | Re-render Optimization | `rerender-` | Derived state in effects, missing `useRef` for transient values |
| 6 (MEDIUM) | Rendering Performance | `rendering-` | Static JSX not hoisted, hydration mismatches |
| 7 (LOW-MEDIUM) | JavaScript Performance | `js-` | Layout thrashing, repeated property access in loops |
| 8 (LOW) | Advanced Patterns | `advanced-` | Event handlers not in refs, app-init inside `useEffect` |

Sources: [skills/react-best-practices/SKILL.md:25-34](), [skills/react-best-practices/AGENTS.md:23-98]()

---

## Diagram: Rule Category Hierarchy Mapped to Rule Files

```mermaid
graph TD
    AGENTS["AGENTS.md\n(compiled rule document)"]

    AGENTS --> CAT1["Category 1: Eliminating Waterfalls\nCRITICAL\n(async-*)"]
    AGENTS --> CAT2["Category 2: Bundle Size Optimization\nCRITICAL\n(bundle-*)"]
    AGENTS --> CAT3["Category 3: Server-Side Performance\nHIGH\n(server-*)"]
    AGENTS --> CAT4["Category 4: Client-Side Data Fetching\nMEDIUM-HIGH\n(client-*)"]
    AGENTS --> CAT5["Category 5: Re-render Optimization\nMEDIUM\n(rerender-*)"]
    AGENTS --> CAT6["Category 6: Rendering Performance\nMEDIUM\n(rendering-*)"]
    AGENTS --> CAT7["Category 7: JavaScript Performance\nLOW-MEDIUM\n(js-*)"]
    AGENTS --> CAT8["Category 8: Advanced Patterns\nLOW\n(advanced-*)"]

    CAT1 --> R_W["async-parallel"]
    CAT2 --> R_B["bundle-analyzable-paths"]
    CAT3 --> R_S["server-hoist-static-io"]
    CAT7 --> R_J["js-request-idle-callback"]
    CAT6 --> R_R["rendering-usetransition-loading"]
```

Sources: [skills/react-best-practices/SKILL.md:38-130](), [skills/react-best-practices/rules/bundle-analyzable-paths.md:1-6](), [skills/react-best-practices/rules/server-hoist-static-io.md:1-6](), [skills/react-best-practices/rules/js-request-idle-callback.md:1-6](), [skills/react-best-practices/rules/rendering-usetransition-loading.md:1-6]()

---

## Common Findings During a Review

The following are frequent rule violations identified during reviews. Each maps to specific logic defined in the skill.

### Waterfall Chains in API Routes
Rule: `async-api-routes` — [skills/react-best-practices/SKILL.md:44]()
The agent detects when an API route awaits multiple independent promises sequentially. It suggests starting promises early and awaiting them late using `Promise.all()`. [packages/react-best-practices-build/test-cases.json:68-81]().

### Non-Statically Analyzable Paths
Rule: `bundle-analyzable-paths` — [skills/react-best-practices/rules/bundle-analyzable-paths.md:8-12]()
The agent flags dynamic import paths that use variables or string concatenation which prevent bundlers from narrowing the reachable file set. [skills/react-best-practices/rules/bundle-analyzable-paths.md:22-42]().

### Repeated Server-Side I/O
Rule: `server-hoist-static-io` — [skills/react-best-practices/rules/server-hoist-static-io.md:8-12]()
When loading fonts or config files in route handlers, the agent identifies code that performs I/O on every request and suggests hoisting the operations to the module level. [skills/react-best-practices/rules/server-hoist-static-io.md:14-67]().

### Manual Loading States
Rule: `rendering-usetransition-loading` — [skills/react-best-practices/rules/rendering-usetransition-loading.md:8-10]()
The agent identifies manual `setIsLoading(true/false)` patterns and suggests replacing them with `useTransition` and the built-in `isPending` state for better responsiveness. [skills/react-best-practices/rules/rendering-usetransition-loading.md:12-66]().

### App-wide initialization inside `useEffect`
Rule: `advanced-init-once` — [skills/react-best-practices/SKILL.md:129]()
Placing one-time setup (e.g., `loadFromStorage()`) inside `useEffect` causes it to re-run on every remount. The agent suggests a module-level guard flag. [packages/react-best-practices-build/test-cases.json:36-49]().

---

## Example Agent Session

The following illustrates a realistic interaction pattern:

```text
User:  Review Dashboard.tsx for performance issues.

Agent: I'll apply the vercel-react-best-practices skill.
       Reading rules from AGENTS.md...

       [CRITICAL] async-parallel — Lines 12–18:
         getUser() and getOrders() are awaited sequentially.
         These are independent; wrap in Promise.all().

       [HIGH] server-hoist-static-io — Lines 5-8:
         Config file is read inside the GET handler. 
         Hoist this fs.readFile to module level.

       [MEDIUM] rendering-usetransition-loading — Lines 45–55:
         Manual isLoading state used for search. 
         Use useTransition for built-in pending state.

       Shall I apply these fixes?
```

---

## Focusing on a Specific Category

If you only want feedback for one concern, you can narrow the request:

| Focused Prompt | Primary Rule Categories Consulted |
|---|---|
| `"Check my data fetching for waterfalls"` | `async-*` (CRITICAL) |
| `"Why is my bundle large?"` | `bundle-*` (CRITICAL) |
| `"Am I causing unnecessary re-renders?"` | `rerender-*` (MEDIUM) |
| `"Check my server components"` | `server-*` (HIGH) |
| `"Review my event listeners"` | `client-*` (MEDIUM-HIGH) |

The agent still loads all rules into context, but it prioritizes the most relevant ones. [skills/react-best-practices/SKILL.md:25-34]().

---

## Next Steps

- For the complete rule reference, see [4.1 Skill Overview and Rule Categories]().
- To understand the build process for these rules, see [4.10 Build System and Test Generation]().
- To deploy your optimized component, see [2.3 Quick Start: Deploying with vercel-deploy]().

---

# Page: Quick Start: Deploying with vercel-deploy

# Quick Start: Deploying with vercel-deploy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



This page provides a step-by-step tutorial for deploying your first application using the `deploy-to-vercel` skill. It covers the basic deployment workflow, expected outputs, and how to use the "claimable deployment" fallback when authentication is not available.

## Purpose and Scope

The `deploy-to-vercel` skill is designed to transition users from a local environment to a robust, git-integrated Vercel setup [skills/deploy-to-vercel/SKILL.md:13-14]().

This tutorial walks through:
- Triggering a deployment through natural language.
- Understanding the automated project state detection.
- Using the **No-Auth Fallback** for immediate preview and claim URLs.
- Resolving environment-specific constraints.

---

## Deployment Workflow Overview

The skill follows a hierarchical logic: it prefers **Git Push** if the project is linked, falls back to **CLI Deployment** if authenticated, and uses a **Claimable Tarball Upload** as a last resort [skills/deploy-to-vercel/SKILL.md:53-164]().

**Workflow: Natural Language to Deployment**

```mermaid
graph TB
    User["User in Claude"]
    User -->|"Deploy my app"| Agent["AI Agent"]
    
    subgraph "State Detection"
    Agent -->|"Executes"| Detect["Step 1: Gather State"]
    Detect -->|"git remote get-url"| Git["Git Status"]
    Detect -->|"cat .vercel/project.json"| Link["Link Status"]
    Detect -->|"vercel whoami"| Auth["Auth Status"]
    end

    subgraph "Deployment Strategy"
    Git & Link & Auth --> Strategy{"Choose Method"}
    Strategy -->|"Linked + Git"| GitPush["git push"]
    Strategy -->|"Linked + No Git"| CLIDeploy["vercel deploy"]
    Strategy -->|"Not Linked + Auth"| LinkDeploy["vercel link && deploy"]
    Strategy -->|"No Auth"| Fallback["deploy.sh (Claimable)"]
    end
    
    Fallback -->|"POST tarball"| API["Deployment API"]
    API -->|"JSON"| Output["Preview URL + Claim URL"]
    Output --> User
```

**Sources:** [skills/deploy-to-vercel/SKILL.md:15-31](), [skills/deploy-to-vercel/SKILL.md:53-164]()

---

## Step 1: Trigger the Deployment

The skill activates when it matches specific natural language intent [skills/deploy-to-vercel/SKILL.md:2-3]().

**Trigger Phrases:**
- "Deploy my app"
- "Push this live"
- "Create a preview deployment"
- "Deploy and give me the link"

**Sources:** [skills/deploy-to-vercel/SKILL.md:2-3]()

---

## Step 2: Automatic State Detection

Before performing any action, the agent runs a series of non-destructive checks to determine the best deployment path [skills/deploy-to-vercel/SKILL.md:15-31]().

| Command | Purpose |
|---------|---------|
| `git remote get-url origin` | Check if a git provider is connected for automatic CI/CD [skills/deploy-to-vercel/SKILL.md:21-21]() |
| `cat .vercel/project.json` | Detect if the project is already linked to a Vercel Project ID [skills/deploy-to-vercel/SKILL.md:24-24]() |
| `vercel whoami` | Verify if the user is logged into the Vercel CLI [skills/deploy-to-vercel/SKILL.md:27-27]() |
| `vercel teams list --format json` | Identify available team scopes for the deployment [skills/deploy-to-vercel/SKILL.md:30-30]() |

**Sources:** [skills/deploy-to-vercel/SKILL.md:15-52]()

---

## Step 3: Deploying via No-Auth Fallback

In environments like the `claude.ai` sandbox where `vercel login` is not possible, the agent uses the `deploy.sh` resource [skills/deploy-to-vercel/SKILL.md:162-168]().

### Triggering the Script
The agent executes the script with the project path:
```bash
bash /mnt/skills/user/deploy-to-vercel/resources/deploy.sh [path]
```
**Sources:** [skills/deploy-to-vercel/SKILL.md:167-167]()

### Script Logic: `deploy.sh`
The script performs the following steps:
1. **Framework Detection**: Scans `package.json` for over 40 supported frameworks (Next.js, Vite, Nuxt, etc.) [skills/deploy-to-vercel/resources/deploy.sh:11-162]().
2. **Packaging**: Creates a temporary tarball (`project.tgz`), explicitly excluding `node_modules`, `.git`, and `.env` files [skills/deploy-to-vercel/resources/deploy.sh:201-207]().
3. **Upload**: Sends the tarball to the claimable deployment endpoint [skills/deploy-to-vercel/resources/deploy.sh:9-9]().

**Execution Flow: deploy.sh**

```mermaid
stateDiagram-v2
    [*] --> Detect: "detect_framework()"
    Detect --> Stage: "Stage files to TEMP_DIR"
    Stage --> Package: "tar -czf project.tgz"
    Package --> Upload: "curl POST to DEPLOY_ENDPOINT"
    Upload --> Response: "Parse JSON output"
    Response --> [*]: "Return previewUrl & claimUrl"

    state Detect {
        "Check package.json" --> "has_dep_exact()"
        "has_dep_exact()" --> "Set FRAMEWORK"
    }
```

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:11-235]()

---

## Step 4: Claiming the Deployment

Upon success, the script returns a JSON object containing two critical URLs [skills/deploy-to-vercel/resources/deploy.sh:5-5]().

| URL Type | Description |
|----------|-------------|
| **Preview URL** | The live URL where the application is hosted immediately. |
| **Claim URL** | A unique URL that allows you to transfer the deployment to your own Vercel account. |

**How to Claim:**
1. Open the **Claim URL** in your browser.
2. Log in to your Vercel account.
3. The project will be imported into your dashboard, allowing you to manage environment variables and domains [skills/deploy-to-vercel/SKILL.md:164-164]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:5-5](), [skills/deploy-to-vercel/SKILL.md:162-164]()

---

## Troubleshooting

### Framework Detection Issues
If your project lacks a `package.json`, the script attempts to detect a static HTML project. If exactly one `.html` file is found, it is automatically renamed to `index.html` to ensure it serves correctly on Vercel [skills/deploy-to-vercel/resources/deploy.sh:209-223]().

### Network Egress (claude.ai)
If the deployment fails with a network error in the Claude sandbox, ensure that the following domain is allowlisted in your settings:
- `claude-skills-deploy.vercel.com` [skills/deploy-to-vercel/resources/deploy.sh:9-9]()

### Authentication Errors
If `vercel whoami` fails, the agent will automatically suggest the **No-Auth Fallback** method [skills/deploy-to-vercel/SKILL.md:162-164]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:9-223](), [skills/deploy-to-vercel/SKILL.md:162-164]()

---

# Page: Quick Start: UI Audits with web-design-guidelines

# Quick Start: UI Audits with web-design-guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/.gitignore](packages/react-best-practices-build/.gitignore)
- [skills/react-best-practices/metadata.json](skills/react-best-practices/metadata.json)
- [skills/web-design-guidelines.zip](skills/web-design-guidelines.zip)
- [skills/web-design-guidelines/SKILL.md](skills/web-design-guidelines/SKILL.md)

</details>



This page walks through the end-to-end process of running a UI audit using the `web-design-guidelines` skill: what phrases trigger it, how to point it at your files, what it fetches, and how to read the output. For architectural detail on how this skill is structured internally, see [Audit Workflow](). For an explanation of how skill trigger routing works in general, see [Framework Architecture]().

---

## What This Skill Does

`web-design-guidelines` is a dynamic audit skill that fetches its ruleset at invocation time rather than baking them into the skill package. When triggered, the agent performs a `WebFetch` call to retrieve the latest `command.md` from the remote repository and applies those rules to the files you specify.

This ensures that the agent always uses the most up-to-date Vercel Web Interface Guidelines without requiring a re-installation of the skill collection.

**Diagram: Invocation Lifecycle**

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "Agent"
    participant S as "skills/web-design-guidelines/SKILL.md"
    participant G as "github.com/.../command.md"
    participant F as "Project Source Files"

    U->>A: "Review my UI" / "Audit design"
    A->>S: "Match trigger in description"
    S-->>A: "Instructions: WebFetch guidelines then apply"
    A->>G: "WebFetch https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md"
    G-->>A: "Rules + output format spec"
    A->>F: "Read files matching <file-or-pattern>"
    F-->>A: "Source code contents"
    A->>U: "Findings in file:line format"
```

Sources: [skills/web-design-guidelines/SKILL.md:14-29](), [skills/web-design-guidelines/SKILL.md:31-37]()

---

## Trigger Phrases

The skill activates when user input matches any of the following natural language phrases. These are defined in the `description` field of the `SKILL.md` frontmatter.

| Phrase | Intent |
|---|---|
| `"Review my UI"` | General UI review |
| `"Check accessibility"` | Targets accessibility-specific rules |
| `"Audit design"` | Full audit across all design categories |
| `"Review UX"` | User experience focused review |
| `"Check my site against best practices"` | Broad ruleset application |

The `description` field in [skills/web-design-guidelines/SKILL.md:3-3]() explicitly lists these triggers to ensure the LLM routes the request correctly.

Sources: [skills/web-design-guidelines/SKILL.md:1-8]()

---

## Supplying Files for the Audit

The skill declares an `argument-hint` of `<file-or-pattern>` in its metadata [skills/web-design-guidelines/SKILL.md:7]().

### Option 1: Inline Argument
You can provide the file path or a glob pattern directly in your prompt:
- `"Audit design src/components/Header.tsx"`
- `"Review my UI src/pages/**/*.tsx"`

### Option 2: Interactive Prompting
If you provide a trigger phrase without a file argument, the skill instructions state: "If no files specified, ask the user which files to review" [skills/web-design-guidelines/SKILL.md:39]().

---

## Data Flow and Guidelines Source

On every invocation, the agent is instructed to fetch fresh guidelines from the following source:

`https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md` [skills/web-design-guidelines/SKILL.md:26]()

**Diagram: Data Sources and Code Entities**

```mermaid
graph TD
    SKILL_MD["skills/web-design-guidelines/SKILL.md"]
    REMOTE_CMD["github.com/.../command.md (Remote Rules)"]
    FILES["Local Source Files (argument-hint)"]
    AGENT["AI Agent Runtime"]
    REPORT["Audit Report (file:line format)"]

    SKILL_MD -->|"Provides trigger & URL"| AGENT
    AGENT -->|"WebFetch"| REMOTE_CMD
    REMOTE_CMD -->|"Injects Rules into Context"| AGENT
    AGENT -->|"Reads content"| FILES
    AGENT -->|"Generates"| REPORT
```

Sources: [skills/web-design-guidelines/SKILL.md:21-29](), [skills/web-design-guidelines/SKILL.md:31-37]()

---

## Audit Categories

The ruleset fetched from GitHub covers 11 specific categories. While the exact rules may change as the remote `command.md` is updated, they typically include:

| Category | Scope |
|---|---|
| **Accessibility** | Semantic HTML, ARIA attributes, and keyboard navigation. |
| **Focus States** | Visibility and behavior of focus rings and `focus-visible`. |
| **Forms** | Input labels, `autocomplete` attributes, and validation UX. |
| **Animation** | Motion safety (`prefers-reduced-motion`) and performance. |
| **Typography** | Font usage, character choices (curly quotes), and spacing. |
| **Images** | Alt text, aspect ratios, and loading strategies. |
| **Performance** | Layout thrashing and DOM complexity. |
| **Navigation** | State persistence in URLs and link behaviors. |
| **Dark Mode** | Theming consistency and system preference handling. |
| **Touch** | Tap targets and touch-action optimization. |
| **Locale & i18n** | Date/number formatting and language attributes. |

Sources: [skills/web-design-guidelines/SKILL.md:10-12]()

---

## Reading the Output Report

The agent is instructed to output findings in a **terse `file:line` format** [skills/web-design-guidelines/SKILL.md:19](). This allows for rapid scanning and integration into developer workflows.

### Example Output:
```text
src/components/Button.tsx:12  Missing aria-label for icon-only button.
src/components/Input.tsx:45   Input missing autocomplete attribute.
src/styles/globals.css:102    Focus ring uses outline: none without focus-visible replacement.
```

Each line contains:
1. **File Path**: The relative path to the file.
2. **Line Number**: The specific location of the violation.
3. **Finding**: A short description of the guideline violation.

Sources: [skills/web-design-guidelines/SKILL.md:14-20](), [skills/web-design-guidelines/SKILL.md:31-37]()

---

## Comparison with Other Skills

The `web-design-guidelines` skill uses a "Remote Fetch" pattern, which distinguishes it from the "Compiled Markdown" pattern used by skills like `react-best-practices`.

| Property | `web-design-guidelines` | `react-best-practices` |
|---|---|---|
| **Rule Storage** | Remote GitHub (`command.md`) | Local `rules/` directory |
| **Update Cycle** | Instant (on-fetch) | Requires `build` script |
| **Primary Tool** | `WebFetch` | `readFile` |
| **Output Style** | Terse `file:line` | Explanatory code review |

Sources: [skills/web-design-guidelines/SKILL.md:21-29](), [skills/react-best-practices/metadata.json:1-15]()

---

# Page: Agent Skills Framework

# Agent Skills Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This page describes the Agent Skills framework: what a skill is, the structural patterns skills use, how the framework loads and invokes them, and the governing design principles. For a step-by-step installation guide, see [Getting Started](#2). For the anatomy of a specific skill type, see [Skill Anatomy](#3.2).

---

## What Is a Skill?

A **skill** is a directory under `skills/` that packages instructions and, optionally, executable scripts for an AI coding agent. Once installed, the agent automatically gains the capability described by the skill and applies it when it detects a matching user request.

Each skill must contain a `SKILL.md` file as its entry point. `SKILL.md` uses YAML frontmatter to declare the skill's `name` and `description`. The description is the primary signal the agent uses to decide whether to activate the skill.

```
skills/
  {skill-name}/
    SKILL.md           ← required
    rules/             ← optional (compiled-rules skills)
    scripts/           ← optional (active skills)
    AGENTS.md          ← optional (generated output for compiled skills)
    metadata.json      ← optional (version metadata)
```

Sources: [AGENTS.md:10-28](), [README.md:1-147]()

---

## Three Structural Patterns

The skills in this repository follow one of three structural patterns. The pattern determines how the skill delivers its content to the agent at invocation time.

**Pattern summary:**

| Pattern | Skills | Rule delivery | External I/O |
|---|---|---|---|
| Compiled Instructional | `react-best-practices`, `react-native-skills`, `composition-patterns` | Rules baked into `AGENTS.md` at build time | None at runtime |
| Dynamic Rules | `web-design-guidelines`, `writing-guidelines` | Rules fetched from GitHub on every invocation | `WebFetch` to GitHub |
| Script-Based Active | `vercel-deploy-claimable`, `vercel-optimize`, `vercel-cli-with-tokens`, `deploy-to-vercel` | Instructions in `SKILL.md` + Scripts | HTTP, CLI, or File System |

**Compiled Instructional Skills** maintain a `rules/` directory of individual rule Markdown files. A build step compiles these into a single `AGENTS.md` that the agent reads inline. The agent never needs to fetch anything at runtime.

**Dynamic Rules Skills** keep `SKILL.md` lightweight. On activation, the skill instructs the agent to issue a `WebFetch` to retrieve the current ruleset from a remote source (e.g., `command.md` on GitHub). This ensures rules are always up-to-date.

**Script-Based Active Skills** contain executable shell or Node.js scripts under `scripts/`. `SKILL.md` instructs the agent to invoke the script by path. These skills perform real-world actions like deploying code or auditing metrics.

Sources: [AGENTS.md:10-19](), [skills/writing-guidelines/SKILL.md:14-29](), [README.md:11-21](), [README.md:160-184]()

---

**Diagram: Structural Patterns Mapped to Code**

```mermaid
graph TD
  subgraph "Pattern A: Compiled Instructional"
    A_SKILL["SKILL.md\n(name, description, trigger conditions)"]
    A_RULES["rules/*.md\n(individual rule files)"]
    A_AGENTS["AGENTS.md\n(generated by build.ts)"]
    A_SKILL -->|"indexes"| A_RULES
    A_RULES -->|"compiled into"| A_AGENTS
  end

  subgraph "Pattern B: Script-Based Active"
    B_SKILL["SKILL.md\n(invocation instructions)"]
    B_SH["scripts/deploy.sh\n(tarball + POST to endpoint)"]
    B_MJS["scripts/collect-signals.mjs\n(Node.js metrics collection)"]
    B_SKILL -->|"agent executes"| B_SH
    B_SKILL -->|"agent executes"| B_MJS
  end

  subgraph "Pattern C: Dynamic Rules"
    C_SKILL["SKILL.md\n(WebFetch instruction)"]
    C_REMOTE["raw.githubusercontent.com\n/.../command.md"]
    C_SKILL -->|"WebFetch on invocation"| C_REMOTE
  end
```

Sources: [AGENTS.md:10-87](), [skills/writing-guidelines/SKILL.md:21-29](), [README.md:178-184]()

---

## How the Framework Loads Skills

Skills are loaded on-demand. At agent startup, only the `name` and `description` fields from each skill's `SKILL.md` frontmatter are held in context. The full `SKILL.md` body is read into context only when the agent determines the skill is relevant to the current request.

This two-phase loading approach keeps the agent's working context small when no relevant task is active.

**Diagram: Skill Loading Lifecycle**

```mermaid
sequenceDiagram
  participant U as "User"
  participant A as "Agent"
  participant FS as "skills/{name}/SKILL.md"
  participant SC as "scripts/*.sh or WebFetch"

  Note over A: Startup: load name+description only
  U->>A: "Review my React code"
  A->>A: "Match description in SKILL.md frontmatter"
  A->>FS: "Read full SKILL.md body"
  FS-->>A: "Full instructions loaded into context"
  A->>SC: "Execute script or fetch rules"
  SC-->>A: "Output (JSON or rule text)"
  A-->>U: "Response with findings"
```

Sources: [AGENTS.md:72-78](), [skills/writing-guidelines/SKILL.md:1-8]()

---

## SKILL.md Frontmatter Format

Every skill's `SKILL.md` begins with a YAML frontmatter block:

```markdown
---
name: {skill-name}
description: {One sentence with trigger phrases. E.g. "Review docs/prose for compliance."}
metadata:
  author: {org}
  version: "1.0.0"
---
```

The `description` field is the most operationally significant field — it is what the agent matches against user input to determine whether to activate the skill. Trigger phrases should be embedded directly in the description text.

Sources: [AGENTS.md:29-36](), [skills/writing-guidelines/SKILL.md:1-8]()

---

## Design Principles

The following principles govern all skills in this repository to ensure efficiency and reliability.

| Principle | Rationale |
|---|---|
| Keep `SKILL.md` under 500 lines | Limits context consumption when the skill is activated. [AGENTS.md:75]() |
| Write specific descriptions | Reduces false-positive activation. [AGENTS.md:76]() |
| Use progressive disclosure | Reference supporting files so they are only read when needed. [AGENTS.md:77]() |
| Prefer scripts over inline code | Script execution consumes only the output in context, not the script body. [AGENTS.md:78]() |
| Write status to stderr, data to stdout | Allows for clean machine-readable output while providing human-readable logs. [AGENTS.md:85-86]() |
| Use `set -e` in shell scripts | Ensures scripts fail fast on any error. [AGENTS.md:83]() |
| Include a cleanup trap | Temp directories are cleaned up to avoid leaving artifacts. [AGENTS.md:87]() |

Sources: [AGENTS.md:71-89]()

---

## Related Pages

- [Framework Architecture](#3.1) — installation, registration, and trigger routing.
- [Skill Anatomy](#3.2) — detailed breakdown of the skill directory structure and mandatory files.
- [Context Management Strategy](#3.3) — how skills are loaded into agent context efficiently.
- [Script Requirements](#3.4) — Document the conventions for executable scripts (Bash/Node).
- [Creating a New Skill](#3.5) — Walk through the process of authoring and building a new skill.

---

# Page: Framework Architecture

# Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This page explains how the Agent Skills framework operates: how skills are installed, how the agent discovers and activates them, and the two distinct execution modes. It covers the lifecycle from a user's natural language request through to skill execution.

For details on the internal structure of individual skill directories, see [Skill Anatomy (3.2)](). For how context efficiency is achieved at runtime, see [Context Management Strategy (3.3)]().

---

## What Is a Skill?

A **skill** is a directory placed in a known location on disk. It contains at minimum a `SKILL.md` file that declares the skill's name, a short description, and its operational instructions. The framework does not use a service registry, daemon, or config file — skill discovery is purely filesystem-based.

Skills follow the [Agent Skills](https://agentskills.io/) format, which standardizes the `SKILL.md` frontmatter and directory layout across different agent environments.

Sources: [README.md:1-5](), [AGENTS.md:10-22](), [CLAUDE.md:10-22]()

---

## Installation and Registration

Skills are distributed as zip archives. The canonical installation command is:

```bash
npx skills add vercel-labs/agent-skills --skill {skill-name}
```

This command unpacks the skill directories to a location the agent runtime monitors. For manual installation into Claude Code, the equivalent is:

```bash
cp -r skills/{skill-name} ~/.claude/skills/
```

Once a skill directory exists under the monitored path, it is automatically available — no further registration step is required. The agent reads the `name` and `description` fields from each skill's `SKILL.md` frontmatter at startup and holds only those two fields in memory.

Sources: [AGENTS.md:90-104](), [CLAUDE.md:90-104]()

---

## Skill Discovery and Trigger Routing

The agent reads only the `name` and `description` fields from `SKILL.md` at startup. These two fields function as the **trigger surface**: the agent matches incoming user messages against the description text to decide whether a skill is relevant.

**Trigger routing diagram:**

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "Agent Runtime"
    participant SM as "SKILL.md (name+description)"
    participant SF as "SKILL.md (full content)"
    participant SC as "scripts/*.sh / scripts/*.mjs"

    U->>A: "Natural language request"
    A->>SM: "Compare request against descriptions"
    SM-->>A: "Skill match found"
    A->>SF: "Load full SKILL.md into context"
    SF-->>A: "Instructions, usage, examples"
    alt "Instructional Skill"
        A-->>U: "Apply rules, generate response"
    else "Active Skill"
        A->>SC: "Execute script via bash/node"
        SC-->>A: "stdout JSON + stderr status"
        A-->>U: "Present results"
    end
```

Sources: [AGENTS.md:71-80](), [CLAUDE.md:71-80](), [skills/writing-guidelines/SKILL.md:1-8]()

---

## The Two Execution Modes

All skills in this repository fall into one of two behavioral modes. The mode is determined by what the `SKILL.md` instructs the agent to do after activation.

| Mode | How it works | Output source | Examples |
|---|---|---|---|
| **Instructional** | Agent reads compiled rules and applies them during generation | Rules baked into `AGENTS.md` or fetched via `WebFetch` | `react-best-practices`, `react-native-skills`, `writing-guidelines` |
| **Active** | Agent invokes a script; skill is a thin wrapper over a shell command | `stdout` / `stderr` from the script process | `vercel-deploy-claimable`, `vercel-optimize`, `deploy-to-vercel` |

### Instructional Mode

In instructional mode, the skill provides the agent with a body of rules that guide its code generation or review behavior. There are two sub-variants:

- **Compiled rules** — rules are pre-built into `AGENTS.md` by the build pipeline. The agent reads this file and reasons against it. Applies to `react-best-practices`, `react-native-skills`, and `composition-patterns`.
- **Dynamic rules** — rules are fetched at invocation time via `WebFetch` from an external URL. Applies to `web-design-guidelines` and `writing-guidelines`, which fetch a `command.md` from GitHub on every audit.

### Active Mode

In active mode, the `SKILL.md` instructs the agent to execute a shell or Node.js script. The skill itself contains minimal logic; nearly all behavior lives in the `scripts/` directory. The agent passes arguments to the script and presents the human-readable output from `stderr` plus the structured `stdout` JSON to the user.

Skills like `vercel-optimize` use this pattern: `SKILL.md` defines the trigger, while `scripts/collect-signals.mjs` and other scripts handle the heavy lifting.

Sources: [AGENTS.md:71-88](), [CLAUDE.md:71-88](), [skills/writing-guidelines/SKILL.md:14-30](), [README.md:11-21]()

---

## Full Architecture Map

The diagram below maps each skill to its execution mode, primary code files, and data flows.

```mermaid
graph TD
    subgraph "Agent Runtime"
        NLP["Natural language request"]
        DISPATCH["Trigger match\n(name + description fields)"]
    end

    subgraph "Instructional Skills — Compiled"
        RBP_SKILL["skills/react-best-practices/SKILL.md"]
        RBP_AGENTS["skills/react-best-practices/AGENTS.md"]
        RNS_SKILL["skills/react-native-skills/SKILL.md"]
        RNS_AGENTS["skills/react-native-skills/AGENTS.md"]
    end

    subgraph "Instructional Skill — Dynamic"
        WG_SKILL["skills/writing-guidelines/SKILL.md"]
        REMOTE["github.com/.../command.md\n(WebFetch at invocation)"]
    end

    subgraph "Active Skill"
        VO_SKILL["skills/vercel-optimize/SKILL.md"]
        VO_MJS["skills/vercel-optimize/scripts/collect-signals.mjs"]
        VDC_SKILL["skills/vercel-deploy-claimable/SKILL.md"]
        VDC_SH["skills/vercel-deploy-claimable/scripts/deploy.sh"]
    end

    NLP --> DISPATCH

    DISPATCH --> RBP_SKILL
    RBP_SKILL --> RBP_AGENTS

    DISPATCH --> RNS_SKILL
    RNS_SKILL --> RNS_AGENTS

    DISPATCH --> WG_SKILL
    WG_SKILL -->|"WebFetch"| REMOTE

    DISPATCH --> VO_SKILL
    VO_SKILL -->|"node invocation"| VO_MJS

    DISPATCH --> VDC_SKILL
    VDC_SKILL -->|"bash invocation"| VDC_SH
```

Sources: [README.md:9-192](), [AGENTS.md:11-22](), [skills/writing-guidelines/SKILL.md:1-40]()

---

## Context Efficiency Principle

The framework is designed so that loading all installed skills at startup is cheap. The agent holds only `name` and `description` in working context. Full `SKILL.md` content is loaded lazily, only after the agent determines a skill is relevant to the current request.

Practical constraints that follow from this design:

- `SKILL.md` should stay under 500 lines to minimize context usage.
- Detailed reference material belongs in separate files (e.g., `references/`) linked from `SKILL.md`.
- Scripts are preferred over inline code because script execution does not consume context — only the script's output does.

Sources: [AGENTS.md:71-80](), [CLAUDE.md:71-80]()

---

## Skill Classification Summary

```mermaid
graph LR
    subgraph "Instructional — Compiled at build time"
        RBP["react-best-practices\nSKILL.md · AGENTS.md"]
        RNS["react-native-skills\nSKILL.md · AGENTS.md"]
        CP["composition-patterns\nSKILL.md · AGENTS.md"]
    end

    subgraph "Instructional — Fetched at runtime"
        WDG["web-design-guidelines\nSKILL.md · WebFetch"]
        WG["writing-guidelines\nSKILL.md · WebFetch"]
    end

    subgraph "Active — Script execution"
        VO["vercel-optimize\nSKILL.md · collect-signals.mjs"]
        VDC["vercel-deploy-claimable\nSKILL.md · deploy.sh"]
        DTV["deploy-to-vercel\nSKILL.md · scripts/"]
    end
```

| Skill | Mode | Rules source | Primary Script |
|---|---|---|---|
| `react-best-practices` | Instructional (compiled) | `AGENTS.md` | None |
| `writing-guidelines` | Instructional (dynamic) | Remote `command.md` | None |
| `vercel-optimize` | Active | `SKILL.md` contract | `collect-signals.mjs` |
| `vercel-deploy-claimable` | Active | `SKILL.md` contract | `deploy.sh` |

Sources: [README.md:9-185](), [skills/writing-guidelines/SKILL.md:1-8]()

---

# Page: Skill Anatomy

# Skill Anatomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/react-best-practices/README.md](skills/react-best-practices/README.md)
- [skills/react-best-practices/rules/_sections.md](skills/react-best-practices/rules/_sections.md)
- [skills/react-best-practices/rules/_template.md](skills/react-best-practices/rules/_template.md)
- [skills/react-best-practices/rules/advanced-event-handler-refs.md](skills/react-best-practices/rules/advanced-event-handler-refs.md)
- [skills/react-best-practices/rules/advanced-use-latest.md](skills/react-best-practices/rules/advanced-use-latest.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This document provides a detailed breakdown of the structural components that comprise an Agent Skill. It covers the directory layout, the mandatory `SKILL.md` file, optional `rules/` and `scripts/` directories, and the generated `AGENTS.md` output.

## Skill Structural Patterns

The repository utilizes three distinct structural patterns for skills, ranging from static instruction sets to dynamic, script-driven tools.

| Pattern | Description | Examples |
|---------|-------------|----------|
| **Instructional (Static)** | Purely markdown-based rules and guidelines. Often compiled from a `rules/` directory into a single `AGENTS.md`. | `react-best-practices`, `react-native-skills`, `composition-patterns` |
| **Active (Script-Driven)** | Contains executable logic in a `scripts/` directory to perform side effects (e.g., deployments). | `vercel-deploy-claimable`, `deploy-to-vercel`, `vercel-cli-with-tokens` |
| **Dynamic (Remote)** | Uses `WebFetch` to pull the latest rules from a remote source at invocation time. | `web-design-guidelines`, `writing-guidelines` |

**Sources:** [README.md:9-184](), [skills/react-best-practices/README.md:5-15](), [skills/writing-guidelines/SKILL.md:14-30]()

## Skill Directory Layout

Each skill is organized as a self-contained directory. While `SKILL.md` is the primary entry point for the agent, the internal structure varies by pattern.

```mermaid
graph TB
    subgraph "Skill Directory Patterns"
        subgraph "Instructional Pattern"
            IP["react-best-practices/"] --> IP_S["SKILL.md (Metadata)"]
            IP --> IP_R["rules/"]
            IP --> IP_A["AGENTS.md (Generated)"]
            IP_R --> IP_T["_template.md"]
            IP_R --> IP_SEC["_sections.md"]
        end
        
        subgraph "Active Pattern"
            AP["vercel-deploy-claimable/"] --> AP_S["SKILL.md (Full Instructions)"]
            AP --> AP_SCR["scripts/"]
            AP_SCR --> AP_SH["deploy.sh"]
        end
        
        subgraph "Dynamic Pattern"
            DP["writing-guidelines/"] --> DP_S["SKILL.md (Fetch Logic)"]
        end
    end
```

**Directory Structure Diagram**: Shows the variations in file organization based on skill type.

| Component | Path | Role | Required |
|-----------|------|------|----------|
| **Skill Definition** | `SKILL.md` | Contains YAML frontmatter and core instructions. | Yes |
| **Rules Directory** | `rules/` | Source markdown files for instructional skills. | Optional |
| **Scripts Directory** | `scripts/` | Executable Bash/Node scripts for active skills. | Optional |
| **Generated Output** | `AGENTS.md` | The final concatenated rule set for the agent. | For `rules/` skills |
| **Metadata** | `metadata.json` | Versioning and author information. | Yes |

**Sources:** [skills/react-best-practices/README.md:5-15](), [skills/writing-guidelines/SKILL.md:1-8]()

## SKILL.md Anatomy

The `SKILL.md` file serves as the manifest. For instructional skills, it often contains only metadata, while for active skills, it contains the full operational logic.

### YAML Frontmatter
Every `SKILL.md` must start with a YAML block. This is the only part of the skill loaded during the "Dormant" state to save context.

```yaml
---
name: react-best-practices
description: React and Next.js performance optimization guidelines. Use when writing components or reviewing code.
metadata:
  author: vercel
  version: "1.0.0"
  argument-hint: <file-or-pattern>
---
```

**Sources:** [skills/writing-guidelines/SKILL.md:1-8](), [skills/react-best-practices/rules/advanced-use-latest.md:1-6]()

### Instructional vs. Active Content
The markdown body of `SKILL.md` defines how the agent interacts with the skill.

*   **Instructional Skills:** Often point the agent to read the `AGENTS.md` file for the full rule set.
*   **Active Skills:** Detail the `How It Works` workflow, `Usage` (script paths), and `Output` formats. [skills/writing-guidelines/SKILL.md:14-19]()
*   **Dynamic Skills:** Provide a `Guidelines Source` URL for the agent to fetch via `WebFetch`. [skills/writing-guidelines/SKILL.md:21-30]()

## The Rules Pattern (Instructional)

Skills like `react-best-practices` use a "Rules Pattern" where individual markdown files are compiled into a single `AGENTS.md`.

### Rule File Structure
Each file in `rules/` (e.g., `async-parallel.md`) follows a strict template:
1.  **Frontmatter:** `title`, `impact` (CRITICAL to LOW), and `tags`. [skills/react-best-practices/rules/advanced-use-latest.md:1-6]()
2.  **Comparison:** Clear `Incorrect` vs. `Correct` code blocks. [skills/react-best-practices/rules/advanced-use-latest.md:12-39]()
3.  **Explanation:** Brief technical justification.

### Metadata and Sections
*   **`_sections.md`**: Defines the categories, their order, and their impact descriptions. [skills/react-best-practices/rules/_sections.md:8-47]()
*   **`_template.md`**: A boilerplate for contributors to create new rules. [skills/react-best-practices/rules/_template.md:1-29]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'Optimize my React code'"]
    end

    subgraph "Code Entity Space"
        SKILL["SKILL.md (description)"]
        BUILD["pnpm build (scripts/build.ts)"]
        RULES["rules/*.md"]
        SECTIONS["rules/_sections.md"]
        OUTPUT["AGENTS.md"]
    end

    UserPrompt -->|"Trigger Match"| SKILL
    RULES --> BUILD
    SECTIONS --> BUILD
    BUILD -->|"Generates"| OUTPUT
    SKILL -->|"Instructs Agent to read"| OUTPUT
```

**Rule Compilation Diagram**: Bridging user intent to the generated `AGENTS.md` entity.

**Sources:** [skills/react-best-practices/README.md:38-53](), [skills/react-best-practices/rules/_sections.md:1-6]()

## The Scripts Pattern (Active)

Active skills provide the agent with tools to perform actions in the environment.

### Script Execution
Scripts are located in `scripts/` and invoked by the agent using full paths.
*   **Pathing:** Agents are instructed to use `/mnt/skills/user/{skill-name}/scripts/{script}.sh`.
*   **I/O:** Scripts should use `stderr` for progress logs and `stdout` for the final result (often JSON).

### Data Flow for Active Skills

```mermaid
graph TD
    subgraph "Natural Language Space"
        DeployReq["'Deploy this app to Vercel'"]
    end

    subgraph "Code Entity Space"
        DS["deploy.sh"]
        PCK["package.json (framework detection)"]
        VAPI["Vercel Deployment API"]
        OUT["stdout (Preview/Claim URLs)"]
    end

    DeployReq -->|"Triggers"| DS
    DS -->|"Reads"| PCK
    DS -->|"POST tarball"| VAPI
    VAPI -->|"Response JSON"| DS
    DS -->|"Format Result"| OUT
```

**Active Skill Data Flow**: Mapping the deployment request to the `deploy.sh` script and external API entities.

**Sources:** [README.md:178-184](), [skills/writing-guidelines/SKILL.md:31-39]()

## Packaging and Distribution

Skills are distributed as zip archives. The build process ensures that the agent receives a consistent environment.

1.  **Validation**: Rules are checked for valid frontmatter and required code blocks via `pnpm validate`. [skills/react-best-practices/README.md:28-31]()
2.  **Compilation**: `pnpm build` merges rules into `AGENTS.md`. [skills/react-best-practices/README.md:23-26]()
3.  **Test Extraction**: `pnpm extract-tests` generates `test-cases.json` from the `Incorrect`/`Correct` blocks for LLM evaluation. [skills/react-best-practices/README.md:33-36]()

**Sources:** [skills/react-best-practices/README.md:103-109]()

---

# Page: Context Management Strategy

# Context Management Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This page explains how the agent skills framework loads skill content into agent context, the rationale behind the two-phase loading model, and the authoring conventions that follow from it. For a description of the physical structure of a skill directory, see **Skill Anatomy (3.2)**. For instructions on writing a new skill, see **Creating a New Skill (3.5)**.

---

## The Two-Phase Loading Model

Agent context windows are finite. Loading every skill's full instructions at startup would consume context space regardless of whether those skills are ever needed in a given conversation. The framework avoids this by separating skill loading into two distinct phases [AGENTS.md:71-78]().

| Phase | When | What is loaded |
|---|---|---|
| **Startup** | Agent session begins | `name` and `description` fields from `SKILL.md` frontmatter only [AGENTS.md:71-78]() |
| **Activation** | Agent determines skill is relevant to the current request | Full `SKILL.md` body content [AGENTS.md:71-78]() |

Only the `name` and `description` frontmatter fields are kept resident across the entire session. The full body of `SKILL.md` — usage instructions, argument documentation, examples, troubleshooting steps — is loaded into context only at the moment the agent routes a user request to that skill [AGENTS.md:71-78]().

**Diagram: Two-Phase Context Loading**

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "Agent"
    participant SM as "SKILL.md (frontmatter)"
    participant SF as "SKILL.md (body)"

    note over A,SM: "Startup Phase"
    A->>SM: "Read frontmatter for all installed skills"
    SM-->>A: "name, description (per skill)"

    note over U,A: "Activation Phase"
    U->>A: "User request (e.g. 'Review my docs')"
    A->>SM: "Match request against loaded descriptions"
    SM-->>A: "Skill identified: writing-guidelines"
    A->>SF: "Read full SKILL.md body"
    SF-->>A: "Usage, Guidelines Source, Output Format"
    A->>U: "Execute skill"
```

Sources: [AGENTS.md:71-78](), [CLAUDE.md:71-78](), [skills/writing-guidelines/SKILL.md:1-8]()

---

## Frontmatter as the Routing Signal

Because the `description` field is the only content the agent reads during the routing decision, it serves as the primary signal for trigger matching [AGENTS.md:71-78](). A vague description forces the agent to guess; a precise description with explicit trigger phrases enables deterministic routing.

Example frontmatter from `skills/writing-guidelines/SKILL.md`:

```markdown
---
name: writing-guidelines
description: Review docs/prose for Writing Guidelines compliance. Use when asked to "review my docs", "check writing style", "audit prose", "review docs voice and tone", or "check this page against the writing handbook".
---
```

The description does three things:
1. **States the action domain**: "Review docs/prose for Writing Guidelines compliance."
2. **Lists literal trigger phrases**: "review my docs", "check writing style", etc.
3. **Provides context for use**: "audit prose", "check this page against the writing handbook".

Sources: [skills/writing-guidelines/SKILL.md:1-8](), [AGENTS.md:71-78](), [README.md:70-80]()

---

## Progressive Disclosure of Supporting Content

Even after a skill activates and its `SKILL.md` body loads into context, not all associated content needs to be loaded simultaneously. The framework supports one additional level of deferral: `SKILL.md` can reference external files or remote resources that are only read when the agent decides to act on them [AGENTS.md:77-79]().

**Diagram: Progressive Disclosure Chain (Code Entity View)**

```mermaid
flowchart TD
    STARTUP["Agent startup"]
    FRONTMATTER["SKILL.md frontmatter\n(name, description)"]
    TRIGGER["Trigger match"]
    BODY["SKILL.md body\n(usage, args, examples,\ntroubleshooting)"]
    SCRIPTS["scripts/deploy.sh\n(executed, not read into context)"]
    RULES["rules/*.md\n(compiled into AGENTS.md at build time)"]
    REMOTE["raw.githubusercontent.com/.../command.md\n(WebFetch on invocation)"]

    STARTUP -->|"always loaded"| FRONTMATTER
    FRONTMATTER -->|"on trigger match"| TRIGGER
    TRIGGER -->|"loaded into context"| BODY
    BODY -->|"vercel-deploy-claimable"| SCRIPTS
    BODY -->|"react-best-practices\nreact-native-skills"| RULES
    BODY -->|"writing-guidelines\nweb-design-guidelines"| REMOTE
```

The structural patterns diverge at this layer based on how they handle instructions:

| Skill Pattern | Supporting Content Strategy |
|---|---|
| **Compiled Instructions** | Rules from `rules/` are compiled into a single `AGENTS.md` or large `SKILL.md` at build time; loaded as part of skill body [README.md:23-43](). |
| **Active Scripts** | `scripts/*.sh` or `scripts/*.mjs` are executed by the agent; only stdout/stderr enters context [AGENTS.md:78-88](). |
| **Dynamic Remote Fetch** | Rules are fetched via `WebFetch` from an external URL (e.g., GitHub) at invocation time [skills/writing-guidelines/SKILL.md:21-30](). |

Sources: [AGENTS.md:71-88](), [skills/writing-guidelines/SKILL.md:21-30](), [README.md:160-184]()

---

## Authoring Guidelines for Context Efficiency

The following guidelines are documented in [AGENTS.md:71-78]() and apply to all skills in the collection to ensure they remain lightweight and responsive.

### Keep `SKILL.md` Under 500 Lines
Every line of the `SKILL.md` body consumes context tokens whenever the skill activates. Detailed reference material that is not needed for most invocations should be placed in separate files (e.g., in `references/`) and referenced, not inlined [AGENTS.md:75]().

### Prefer Scripts Over Inline Code
When a skill needs to execute logic, placing that logic in a `scripts/` file rather than as inline shell code in `SKILL.md` means the code itself never enters the context window. Only the script's output is observed by the agent [AGENTS.md:78]().

### Use Progressive Disclosure for Reference Material
`SKILL.md` can link to supporting files that the agent reads only when explicitly needed. However, this link resolution works only one level deep: files referenced from `SKILL.md` can be read, but deeper nested references are not automatically resolved [AGENTS.md:77-79]().

### Write Specific Descriptions
The `description` field should include example trigger phrases verbatim. The agent compares user input against this field to decide which skill to activate [AGENTS.md:76]().

**Summary of Efficiency Guidelines:**

| Guideline | Rationale |
|---|---|
| `SKILL.md` body ≤ 500 lines | Limits per-activation context consumption [AGENTS.md:75](). |
| Include trigger phrases in `description` | Enables deterministic routing from frontmatter alone [AGENTS.md:76](). |
| Put logic in `scripts/`, not inline | Script execution produces output, not context overhead [AGENTS.md:78](). |
| File references are one level deep | Prevents uncontrolled context expansion [AGENTS.md:79](). |

Sources: [AGENTS.md:71-78](), [CLAUDE.md:71-78]()

---

## Relationship to Skill Structural Patterns

The context management strategy directly shapes which structural pattern a skill uses. Skills with large, stable rule sets (like `react-best-practices`) compile rules upfront, accepting the context cost on activation. Skills with procedural logic (like `vercel-deploy-claimable`) delegate to scripts. Skills requiring the absolute latest standards (like `writing-guidelines`) use dynamic fetching.

**Diagram: Skill Pattern Selection by Context Strategy**

```mermaid
flowchart TD
    Q1{"Content size?"}
    Q2{"Content changes\nfrequently?"}
    Q3{"Logic or data?"}

    P_COMPILED["Pattern A: Compiled Rules\nrules/*.md → AGENTS.md\n(react-best-practices,\nreact-native-skills)"]
    P_SCRIPT["Pattern B: Script-Based\nSKILL.md references scripts/\n(vercel-deploy-claimable,\nvercel-optimize)"]
    P_DYNAMIC["Pattern C: Dynamic Fetch\nSKILL.md triggers WebFetch\n(writing-guidelines,\nweb-design-guidelines)"]

    Q1 -->|"Large rule set,\nstable content"| P_COMPILED
    Q1 -->|"Procedural logic"| Q3
    Q3 -->|"Logic"| P_SCRIPT
    Q3 -->|"Data / rules"| Q2
    Q2 -->|"Externally maintained"| P_DYNAMIC
    Q2 -->|"Locally maintained"| P_COMPILED
```

For the full description of each structural pattern, see **Skill Anatomy (3.2)**. For the deployment logic used in script-based patterns, see **Vercel Deploy Claimable (5.0)**.

Sources: [AGENTS.md:11-22](), [README.md:9-141](), [skills/writing-guidelines/SKILL.md:14-20]()

---

# Page: Script Requirements

# Script Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vercel-optimize/scripts/collect-signals.mjs](skills/vercel-optimize/scripts/collect-signals.mjs)
- [skills/vercel-optimize/scripts/scan-codebase.mjs](skills/vercel-optimize/scripts/scan-codebase.mjs)

</details>



This page documents the conventions and technical requirements for executable scripts within skill packages. It covers naming rules, directory placement, how the agent invokes scripts, and required stdin/stdout/stderr behavior.

Scripts apply to **active skills** that perform real I/O or complex analysis at runtime. While simple active skills like `vercel-deploy-claimable` use Bash scripts, advanced skills like `vercel-optimize` utilize a multi-stage Node.js pipeline. For a broader explanation of skill structural patterns, see [Skill Anatomy (3.2)]().

---

## File System Conventions

Scripts must be placed under a `scripts/` subdirectory inside the skill directory. The skill directory itself follows a fixed layout:

```
skills/
  {skill-name}/
    SKILL.md
    scripts/
      {script-name}.sh  # Bash pattern
      {script-name}.mjs # Node.js pattern
```

**Naming and Location rules:**

| Artifact | Convention | Example |
|---|---|---|
| Skill directory | `kebab-case` | `vercel-optimize` |
| `SKILL.md` | Uppercase, exact filename | `SKILL.md` |
| Script files | `kebab-case` with `.sh` or `.mjs` | `collect-signals.mjs`, `deploy.sh` |
| Distribution archive | `{skill-name}.zip` | `vercel-optimize.zip` |

Sources: [skills/vercel-optimize/scripts/collect-signals.mjs:1-4](), [skills/vercel-optimize/scripts/scan-codebase.mjs:1-4]()

---

## Script Structure Requirements

Every script must satisfy these structural requirements to ensure compatibility with the agent runtime:

| Requirement | Implementation |
|---|---|
| Interpreter Shebang | `#!/bin/bash` or `#!/usr/bin/env node` on line 1 |
| Fail-fast mode | `set -e` (Bash) or proper Promise rejection handling (Node) |
| Status messages | Written to **stderr** |
| Machine-readable output | **JSON** written to **stdout** |
| Graceful Degradation | Scripts must handle missing capabilities (e.g., no auth) without crashing |

The rationale for the stdout/stderr split is that the agent captures stdout programmatically while stderr is displayed to the user as progress messages. This keeps structured data clean and human-readable progress separate.

Sources: [skills/vercel-optimize/scripts/collect-signals.mjs:1-4](), [skills/vercel-optimize/scripts/collect-signals.mjs:29]()

---

## I/O and Data Flow

**I/O channel diagram: `collect-signals.mjs` signal flow**

```mermaid
flowchart LR
    AGENT["Agent\n(Claude)"]
    SCRIPT["collect-signals.mjs"]
    USER["User / Terminal"]
    V_CLI["Vercel CLI\n(Child Process)"]

    AGENT -->|"node scripts/collect-signals.mjs [projectId]"| SCRIPT
    SCRIPT -->|"stderr: [collect-signals] checking auth..."| USER
    SCRIPT -->|"exec: vercel whoami / project ls"| V_CLI
    V_CLI -->|"Exit Code / JSON"| SCRIPT
    SCRIPT -->|"stdout: signals.json\n(SCHEMA_VERSION 1.2)"| AGENT
```

Sources: [skills/vercel-optimize/scripts/collect-signals.mjs:27-29](), [skills/vercel-optimize/scripts/collect-signals.mjs:58-76](), [skills/vercel-optimize/scripts/collect-signals.mjs:220-230]()

### stderr — Human-Readable Progress

All status lines go to stderr. In Node.js scripts, this is often implemented via a `log` helper. These messages provide the user with feedback during long-running operations like codebase scanning or metric querying.

Example from `collect-signals.mjs`:
[skills/vercel-optimize/scripts/collect-signals.mjs:29]()
[skills/vercel-optimize/scripts/collect-signals.mjs:61]() — `log('checking Vercel CLI version…');`

### stdout — Machine-Readable JSON

Only the final structured result is written to stdout. This output must follow a defined schema (e.g., `SCHEMA_VERSION`) so the agent or subsequent scripts in a pipeline can parse it reliably.

Example from `scan-codebase.mjs`:
[skills/vercel-optimize/scripts/scan-codebase.mjs:69-85]() — Emits a JSON object containing `stack`, `routes`, and `findings`.

---

## Agent Invocation Model

The agent invokes scripts using an explicit shell call. For Node.js scripts, the agent uses `node`, and for Bash scripts, it uses `bash`.

**Invocation model diagram: Natural Language to Code Execution**

```mermaid
flowchart TD
    NL["User: 'Optimize my Vercel project'"]
    SKILL_MD["SKILL.md\n(Triggers: optimize, Vercel cost)"]
    PIPELINE["Optimization Pipeline\n(collect-signals.mjs -> scan-codebase.mjs)"]
    FS_SCAN["scan-codebase.mjs"]
    V_API["Vercel Metrics API"]

    NL -->|"Trigger Match"| SKILL_MD
    SKILL_MD -->|"Invoke Step 1"| PIPELINE
    PIPELINE -->|"Fetch Telemetry"| V_API
    PIPELINE -->|"Invoke Step 2"| FS_SCAN
    FS_SCAN -->|"Static Analysis"| STDOUT["findings.json"]
```

Sources: [skills/vercel-optimize/scripts/collect-signals.mjs:58-88](), [skills/vercel-optimize/scripts/scan-codebase.mjs:21-45]()

### Arguments and Environment Variables

Scripts often accept positional arguments or environment variables to control behavior, especially for "Stop-And-Ask" workflows where the agent must confirm an action before proceeding.

| Mechanism | Example | Purpose |
|---|---|---|
| Positional Arg | `process.argv[2]` | Target directory or Project ID |
| Env Var | `VERCEL_OPTIMIZE_CONTINUE_WITHOUT_OBSERVABILITY` | Bypass blockers via agent instruction |

Sources: [skills/vercel-optimize/scripts/collect-signals.mjs:31-56](), [skills/vercel-optimize/scripts/scan-codebase.mjs:22]()

---

## Error Handling and Blockers

Scripts must distinguish between fatal errors (system failures) and "Blockers" (missing user configuration). 

1.  **Fatal Errors:** Use `throw new Error()` or `exit 1`. This signals the agent that the script failed to execute.
    [skills/vercel-optimize/scripts/collect-signals.mjs:72-75]()
2.  **Blockers:** Emit a JSON response containing a `blocker` code (e.g., `NO_PROJECT_ID`, `no_oplus_probe`). This allows the agent to provide specific instructions to the user to resolve the issue.
    [skills/vercel-optimize/scripts/collect-signals.mjs:97-103]()

---

## Summary Checklist

The following checklist applies to every script added to a skill:

| Requirement | Implementation Detail | Source |
|---|---|---|
| **Interpreter** | Correct shebang for Node or Bash | [collect-signals.mjs:1]() |
| **Output Split** | Logs to `stderr`, Data to `stdout` | [collect-signals.mjs:29]() |
| **Schema** | Define a `SCHEMA_VERSION` for JSON | [collect-signals.mjs:27]() |
| **Clean Paths** | Use `relative()` to keep paths portable | [scan-codebase.mjs:127]() |
| **Security** | Redact sensitive tokens in output | [collect-signals.mjs:22]() |
| **Location** | Must reside in `scripts/` directory | [scan-codebase.mjs:4]() |

Sources: [skills/vercel-optimize/scripts/collect-signals.mjs:1-29](), [skills/vercel-optimize/scripts/scan-codebase.mjs:1-17](), [skills/vercel-optimize/scripts/scan-codebase.mjs:127]()

---

# Page: Creating a New Skill

# Creating a New Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/src/config.ts](packages/react-best-practices-build/src/config.ts)
- [skills/react-best-practices/README.md](skills/react-best-practices/README.md)
- [skills/react-best-practices/rules/_sections.md](skills/react-best-practices/rules/_sections.md)
- [skills/react-best-practices/rules/_template.md](skills/react-best-practices/rules/_template.md)
- [skills/react-best-practices/rules/advanced-event-handler-refs.md](skills/react-best-practices/rules/advanced-event-handler-refs.md)
- [skills/react-best-practices/rules/advanced-use-latest.md](skills/react-best-practices/rules/advanced-use-latest.md)

</details>



## Purpose and Scope

This document provides a step-by-step guide for developers who want to create new skills for the Agent Skills repository. It covers the complete skill authoring lifecycle: directory setup, file creation, script implementation, and the build process for rule-based instructional skills.

For information about the theoretical framework and context management principles behind skills, see [Framework Architecture]() and [Context Management Strategy](). For detailed script implementation requirements, see [Script Requirements](). For skill structure anatomy, see [Skill Anatomy]().

---

## Skill Creation Workflow

The following diagram shows the complete workflow for creating a new skill, distinguishing between **Active Skills** (script-based) and **Instructional Skills** (rule-based).

**Skill Development Pipeline**

```mermaid
graph TD
    START["Developer begins skill creation"]
    
    START --> CONCEPT["Define skill concept"]
    CONCEPT --> TYPE{Skill Type?}
    
    TYPE -->|"Active (Script-based)"| CREATE_DIR["Create directory skills/{name}/"]
    CREATE_DIR --> CREATE_SKILL["Create SKILL.md"]
    CREATE_SKILL --> CREATE_SCRIPTS["Create scripts/ directory"]
    CREATE_SCRIPTS --> IMPL["Implement {script}.sh"]
    
    TYPE -->|"Instructional (Rule-based)"| TEMPLATE["Copy rules/_template.md"]
    TEMPLATE --> FRONTMATTER["Write YAML Frontmatter"]
    FRONTMATTER --> RULES["Add rules/area-description.md"]
    RULES --> BUILD["Run pnpm build"]
    BUILD --> GEN_AGENTS["Generate AGENTS.md"]
    
    IMPL --> TEST["Test skill locally"]
    GEN_AGENTS --> TEST
    
    TEST --> VERIFY{Works correctly?}
    VERIFY -->|Yes| PACKAGE["Create {skill-name}.zip"]
    VERIFY -->|No| DEBUG["Debug issues"]
    DEBUG --> TEST
```

**Sources:** [CLAUDE.md:9-111](), [skills/react-best-practices/README.md:38-53]()

---

## Directory Structure and Naming Conventions

All skills must follow a standardized directory structure with strict naming conventions to ensure compatibility with Claude Code and build tooling.

**Required Directory Layout**

```mermaid
graph TB
    subgraph "Repository Root"
        SKILLS["skills/"]
        PACKAGES["packages/"]
    end
    
    subgraph "Instructional Skill (e.g. react-best-practices)"
        SKILLS --> INSTR_DIR["{skill-name}/"]
        INSTR_DIR --> RULES_DIR["rules/"]
        RULES_DIR --> SECTIONS["_sections.md"]
        RULES_DIR --> RULE_FILE["{area}-{desc}.md"]
        INSTR_DIR --> METADATA["metadata.json"]
        INSTR_DIR --> AGENTS_MD["AGENTS.md (Generated)"]
    end
    
    subgraph "Active Skill (e.g. vercel-deploy)"
        SKILLS --> ACTIVE_DIR["{skill-name}/"]
        ACTIVE_DIR --> SKILL_MD["SKILL.md"]
        ACTIVE_DIR --> SCRIPTS_DIR["scripts/"]
        SCRIPTS_DIR --> SCRIPT_SH["{name}.sh"]
    end
```

### Naming Rules for Rules-based Skills

For skills like `react-best-practices` or `react-native-skills`, rule files must follow a specific prefix convention linked to the `sectionMap` in the build configuration.

| Component | Naming Pattern | Example | Requirement |
|-----------|---------------|---------|-------------|
| Rule File | `{prefix}-{name}.md` | `async-parallel.md` | Prefix determines section [skills/react-best-practices/README.md:88-90]() |
| Section Metadata | `_sections.md` | `_sections.md` | Defines order and impact [skills/react-best-practices/rules/_sections.md:1-6]() |
| Output File | `AGENTS.md` | `AGENTS.md` | Compiled output [packages/react-best-practices-build/src/config.ts:34]() |

**Sources:** [packages/react-best-practices-build/src/config.ts:15-86](), [skills/react-best-practices/README.md:5-15]()

---

## Authoring an Instructional Rule

Instructional skills are composed of individual markdown files. Each rule must follow the template structure to be correctly parsed by the build system.

### 1. Frontmatter and Metadata
Every rule file begins with a YAML block. The `impact` level is critical for the agent to prioritize optimizations.

```markdown
---
title: Rule Title Here
impact: MEDIUM
impactDescription: Optional description
tags: tag1, tag2
---
```
[skills/react-best-practices/rules/_template.md:1-6]()

### 2. Rule Content Structure
A high-quality rule includes a brief explanation followed by "Incorrect" and "Correct" code examples.

| Element | Requirement | Example |
|---------|-------------|---------|
| **Title** | H2 Heading | `## useEffectEvent for Stable Callback Refs` [skills/react-best-practices/rules/advanced-use-latest.md:8]() |
| **Explanation** | Concise text | "Access latest values without adding to dependency arrays." [skills/react-best-practices/rules/advanced-use-latest.md:10]() |
| **Incorrect** | Bad code block | `**Incorrect (effect re-runs...):**` [skills/react-best-practices/rules/advanced-use-latest.md:12-23]() |
| **Correct** | Good code block | `**Correct (using React's useEffectEvent):**` [skills/react-best-practices/rules/advanced-use-latest.md:25-39]() |

**Sources:** [skills/react-best-practices/README.md:54-84](), [skills/react-best-practices/rules/_template.md:1-29]()

---

## Building and Validation

The `react-best-practices-build` package automates the assembly of individual rules into a single `AGENTS.md` file.

### Build Configuration
The build tool uses a `SkillConfig` object to locate files and map filename prefixes to sections.

```typescript
export interface SkillConfig {
  name: string
  title: string
  description: string
  skillDir: string
  rulesDir: string
  metadataFile: string
  outputFile: string
  sectionMap: Record<string, number>
}
```
[packages/react-best-practices-build/src/config.ts:15-24]()

### Development Commands
Run these commands from the root or within the build package:

| Command | Action |
|---------|--------|
| `pnpm build` | Compiles all rules into `AGENTS.md` [skills/react-best-practices/README.md:105]() |
| `pnpm validate` | Checks for missing frontmatter or broken links [skills/react-best-practices/README.md:106]() |
| `pnpm extract-tests` | Generates `test-cases.json` for LLM evaluation [skills/react-best-practices/README.md:107]() |

**Sources:** [skills/react-best-practices/README.md:16-36](), [packages/react-best-practices-build/src/config.ts:26-86]()

---

## Packaging and Distribution

Once the `AGENTS.md` (for instructional skills) or `SKILL.md` (for active skills) is ready, the skill is packaged for distribution.

### Creating the Zip Package
The zip must be created from within the `skills/` directory to ensure the agent can correctly resolve internal paths.

```bash
cd skills
zip -r {skill-name}.zip {skill-name}/
```
[CLAUDE.md:89-96]()

### Installation Methods
1. **Claude Code:** Copy the directory to `~/.claude/skills/{skill-name}/`. [CLAUDE.md:98-103]()
2. **claude.ai:** Upload the `{skill-name}.zip` to Project Knowledge. [CLAUDE.md:105-111]()

**Sources:** [CLAUDE.md:89-111]()

---

# Page: react-best-practices Skill

# react-best-practices Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/SKILL.md](skills/react-best-practices/SKILL.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/js-request-idle-callback.md](skills/react-best-practices/rules/js-request-idle-callback.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



The `react-best-practices` skill is a compiled instructional skill located at `skills/react-best-practices/`. It packages over 40 rules across 8 priority-based categories for AI agents to use when reviewing, refactoring, or generating React and Next.js code.

This is the top-level page for the skill. Sub-pages cover each rule category in detail:

- **[Skill Overview and Rule Categories](#4.1)** — trigger conditions, full category listing
- **[Eliminating Waterfalls (CRITICAL)](#4.2)** — `async-*` rules
- **[Bundle Size Optimization (CRITICAL)](#4.3)** — `bundle-*` rules
- **[Server-Side Performance (HIGH)](#4.4)** — `server-*` rules
- **[Client-Side Data Fetching (MEDIUM-HIGH)](#4.5)** — `client-*` rules
- **[Re-render Optimization (MEDIUM)](#4.6)** — `rerender-*` rules
- **[Rendering Performance (MEDIUM)](#4.7)** — `rendering-*` rules
- **[JavaScript Performance (LOW-MEDIUM)](#4.8)** — `js-*` rules
- **[Advanced Patterns (LOW)](#4.9)** — `advanced-*` rules
- **[Build System and Test Generation](#4.10)** — how `AGENTS.md` is compiled

For information about all skills in the repository, see [Overview (page 1)]. For the framework that loads and invokes skills, see [Agent Skills Framework (page 3)].

## Summary

| Property | Value |
|---|---|
| Skill directory | `skills/react-best-practices/` |
| `SKILL.md` name | `vercel-react-best-practices` |
| Rule count | 40+ rules across 8 categories |
| Primary output | `skills/react-best-practices/AGENTS.md` |
| Source rules | `skills/react-best-practices/rules/*.md` |
| Build package | `packages/react-best-practices-build/` |
| Skill type | Compiled instructional (rules baked into `AGENTS.md` at build time) |

**Primary trigger conditions** (from `SKILL.md` description field):
- Writing new React components or Next.js pages
- Implementing data fetching (client or server-side)
- Reviewing code for performance issues
- Refactoring existing React/Next.js code
- Optimizing bundle size or load times

Sources: [skills/react-best-practices/SKILL.md:1-21](), [skills/react-best-practices/AGENTS.md:1-17]()

## Skill File Structure

The skill uses the rules-based pattern: individual rule markdown files are the source of truth and are compiled into `AGENTS.md` by the build tool.

**Skill directory layout: `skills/react-best-practices/`**

Title: React Best Practices File Structure
```mermaid
graph TD
    skilldir["skills/react-best-practices/"]
    skilldir --> SKILLMD["SKILL.md\nfrontmatter: name, description, license\nquick-reference rule index by ID"]
    skilldir --> AGENTSMD["AGENTS.md\ngenerated: all rules compiled inline\nversion 1.0.0 · Vercel Engineering"]
    skilldir --> metajson["metadata.json\nversion · organization · date · abstract"]
    skilldir --> rulesdir["rules/"]
    rulesdir --> templatemd["_template.md\nrule authoring template"]
    rulesdir --> sectionsmd["_sections.md\nsection titles and intro text"]
    rulesdir --> asyncfiles["async-*.md\nEliminating Waterfalls"]
    rulesdir --> bundlefiles["bundle-*.md\nBundle Size Optimization"]
    rulesdir --> serverfiles["server-*.md\nServer-Side Performance"]
    rulesdir --> clientfiles["client-*.md\nClient-Side Data Fetching"]
    rulesdir --> rerenderfiles["rerender-*.md\nRe-render Optimization"]
    rulesdir --> renderingfiles["rendering-*.md\nRendering Performance"]
    rulesdir --> jsfiles["js-*.md\nJavaScript Performance"]
    rulesdir --> advancedfiles["advanced-*.md\nAdvanced Patterns"]
```

**File roles:**

| File | Role | Audience |
|---|---|---|
| `SKILL.md` | Agent metadata, trigger description, quick-reference rule IDs | Agent discovery phase |
| `AGENTS.md` | All rules compiled with examples and metrics | Agent execution phase |
| `rules/*.md` | Individual rule source files (frontmatter + code examples) | Build system input |
| `metadata.json` | Version, author, abstract — injected into `AGENTS.md` header | Build system |
| `_sections.md` | Section titles and introductory text for each category | Build system |
| `test-cases.json` | Extracted incorrect/correct code pairs for LLM evaluation | Testing |

`SKILL.md` is intentionally lightweight — it holds the `name` and `description` fields used for trigger matching, plus a quick-reference table of all rule IDs. Full rule content lives in `AGENTS.md`, which agents load only after the skill is triggered.

Sources: [skills/react-best-practices/SKILL.md:1-137](), [skills/react-best-practices/AGENTS.md:1-21](), [skills/react-best-practices/AGENTS.md:22-88]()

## Rule Categories

Rules are organized into 8 categories based on performance impact. Each category has a filename prefix used to sort rules during the build process.

**Category overview:**

| # | Impact | Category | File prefix | Wiki sub-page |
|---|---|---|---|---|
| 1 | CRITICAL | Eliminating Waterfalls | `async-` | [4.2] |
| 2 | CRITICAL | Bundle Size Optimization | `bundle-` | [4.3] |
| 3 | HIGH | Server-Side Performance | `server-` | [4.4] |
| 4 | MEDIUM-HIGH | Client-Side Data Fetching | `client-` | [4.5] |
| 5 | MEDIUM | Re-render Optimization | `rerender-` | [4.6] |
| 6 | MEDIUM | Rendering Performance | `rendering-` | [4.7] |
| 7 | LOW-MEDIUM | JavaScript Performance | `js-` | [4.8] |
| 8 | LOW | Advanced Patterns | `advanced-` | [4.9] |

**Rule ID convention:** `<file-prefix>-<descriptive-name>`, e.g.:

- `async-parallel` → "Promise.all() for Independent Operations" [skills/react-best-practices/AGENTS.md:28-28]()
- `bundle-barrel-imports` → "Avoid Barrel File Imports" [skills/react-best-practices/AGENTS.md:31-31]()
- `server-cache-react` → "Per-Request Deduplication with React.cache()" [skills/react-best-practices/AGENTS.md:46-46]()
- `rerender-functional-setstate` → "Use Functional setState Updates" [skills/react-best-practices/AGENTS.md:64-64]()

Sources: [skills/react-best-practices/SKILL.md:23-117](), [skills/react-best-practices/AGENTS.md:21-88]()

## Rule File Format

Each file in `rules/*.md` uses a standardized structure. The build tool's `parseRuleFile()` function extracts frontmatter fields and identifies code block examples by their heading labels.

Title: Rule Source File Structure
```mermaid
graph TD
    A["rules/async-parallel.md"]
    A --> FM["YAML frontmatter\ntitle: string\nimpact: CRITICAL|HIGH|MEDIUM|LOW|LOW-MEDIUM|MEDIUM-HIGH\nimpactDescription: string\ntags: string[]"]
    A --> H2["## Rule Title heading"]
    A --> Body["Explanation prose"]
    A --> Incorrect["Section headed 'Incorrect:'\ncode block with language tag\nexplanation text"]
    A --> Correct["Section headed 'Correct:'\ncode block with language tag\nexplanation text"]
    A --> Refs["Reference: URL"]
```

The `extract-tests` script reads the same rule files and emits `test-cases.json` with one entry per `Incorrect`/`Correct` pair.

Sources: [skills/react-best-practices/rules/server-hoist-static-io.md:1-10](), [skills/react-best-practices/rules/rendering-usetransition-loading.md:1-8](), [packages/react-best-practices-build/test-cases.json:1-10]()

## Agent Consumption Pattern

The skill uses the standard two-phase loading pattern.

Title: Agent Consumption Workflow
```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant SKILLmd["SKILL.md"]
    participant AGENTSmd["AGENTS.md"]

    User->>Agent: "Review this component for performance"

    Note over Agent,SKILLmd: Discovery phase (startup)
    Agent->>SKILLmd: "Read name + description"
    SKILLmd-->>Agent: "name: vercel-react-best-practices\ndescription: ...React/Next.js code..."
    Agent->>Agent: "Trigger match: performance review task"

    Note over Agent,AGENTSmd: Execution phase (on trigger)
    Agent->>AGENTSmd: "Load full compiled guide"
    AGENTSmd-->>Agent: "Abstract + ToC + 40+ rules with examples"
    Agent->>Agent: "Apply rules in priority order\nCRITICAL first, LOW last"
    Agent->>User: "Issues found:\nasync-parallel: use Promise.all()\nbundle-barrel-imports: use direct imports"
```

Sources: [skills/react-best-practices/SKILL.md:1-8](), [skills/react-best-practices/AGENTS.md:1-88]()

## Build System Overview

The `packages/react-best-practices-build/` package compiles `rules/*.md` into `AGENTS.md` and `test-cases.json`.

Title: Build Pipeline for React Best Practices
```mermaid
flowchart LR
    rulesDir["rules/*.md\nSource files"]
    sectionsmd["rules/_sections.md\nSection titles"]
    metajson["metadata.json\nVersion 1.0.0"]
    parser["parseRuleFile()\nparser.ts"]
    generator["generateMarkdown()\nbuild.ts"]
    AGENTSmd["AGENTS.md\nCompiled output"]
    extractTests["extractTests()\nextract-tests.ts"]
    testjson["test-cases.json"]

    rulesDir --> parser
    parser --> generator
    sectionsmd --> generator
    metajson --> generator
    generator --> AGENTSmd
    parser --> extractTests
    extractTests --> testjson
```

Full documentation of the build system is in [4.10 Build System and Test Generation].

Sources: [packages/react-best-practices-build/test-cases.json:1-10](), [skills/react-best-practices/AGENTS.md:1-18]()

---

# Page: Skill Overview and Rule Categories

# Skill Overview and Rule Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/SKILL.md](skills/react-best-practices/SKILL.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/js-request-idle-callback.md](skills/react-best-practices/rules/js-request-idle-callback.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



The `react-best-practices` skill (`vercel-react-best-practices`) contains 70 performance optimization rules for React and Next.js applications, organized into 8 priority-based categories [skills/react-best-practices/SKILL.md:12](). Each category has a standardized file-naming prefix, impact level, and rule ID scheme.

For information about the build system that compiles these rules into `AGENTS.md`, see page 4.10. For details on individual category contents, see pages 4.2 through 4.9.

---

## Activation and Trigger Conditions

The skill is registered under the name `vercel-react-best-practices` in the frontmatter of [skills/react-best-practices/SKILL.md:2-3](). The `description` field instructs the agent to activate when the task involves React components, Next.js pages, data fetching, bundle optimization, or performance improvements.

**Activation conditions** [skills/react-best-practices/SKILL.md:14-21]():

| Condition | Typical task examples |
|-----------|----------------------|
| Writing new React components or Next.js pages | New component, new route page |
| Implementing data fetching (client or server-side) | `fetch`, SWR, Server Components, API routes |
| Reviewing code for performance issues | PR review, audit, profiling followup |
| Refactoring existing React/Next.js code | Component refactor, hook extraction |
| Optimizing bundle size or load times | Import cleanup, dynamic imports, lazy loading |

When triggered, the agent loads the full `SKILL.md` content. `SKILL.md` provides a quick-reference index and points to `AGENTS.md` for the complete compiled rule set [skills/react-best-practices/SKILL.md:147-149]().

The following diagram maps natural language task descriptions to the relevant code artifacts:

**Diagram: Trigger Conditions to Code Artifacts**

```mermaid
graph LR
    subgraph "Natural Language Triggers"
        T1["\"Write a React component\""]
        T2["\"Review for performance\""]
        T3["\"Optimize bundle size\""]
        T4["\"Implement data fetching\""]
    end

    subgraph "Skill Entry Point"
        SKILLMD["skills/react-best-practices/SKILL.md\nname: vercel-react-best-practices"]
    end

    subgraph "Rule Content"
        AGENTSMD["skills/react-best-practices/AGENTS.md\n70 rules compiled"]
        RULESDIR["skills/react-best-practices/rules/\n*.md individual rule files"]
    end

    T1 --> SKILLMD
    T2 --> SKILLMD
    T3 --> SKILLMD
    T4 --> SKILLMD
    SKILLMD -->|"indexes"| AGENTSMD
    RULESDIR -->|"compiled into"| AGENTSMD
```

Sources: [skills/react-best-practices/SKILL.md:1-21](), [skills/react-best-practices/AGENTS.md:1-18]()

---

## Rule Organization System

Rules are grouped by performance impact and functional area, enabling agents to prioritize optimizations in order of effectiveness. The organization is reflected in the Table of Contents of `AGENTS.md` [skills/react-best-practices/AGENTS.md:21-98]() and the category table in `SKILL.md` [skills/react-best-practices/SKILL.md:23-34]().

**Diagram: Category Hierarchy in `AGENTS.md`**

```mermaid
graph TB
    Skill["AGENTS.md\n(vercel-react-best-practices)\n70 rules total"]

    subgraph CRITICAL["CRITICAL Priority"]
        Cat1["1. Eliminating Waterfalls\n6 rules (1.1-1.6)\nprefix: async-"]
        Cat2["2. Bundle Size Optimization\n6 rules (2.1-2.6)\nprefix: bundle-"]
    end

    subgraph HIGH["HIGH Priority"]
        Cat3["3. Server-Side Performance\n10 rules (3.1-3.10)\nprefix: server-"]
    end

    subgraph MEDIUMHIGH["MEDIUM-HIGH Priority"]
        Cat4["4. Client-Side Data Fetching\n4 rules (4.1-4.4)\nprefix: client-"]
    end

    subgraph MEDIUM["MEDIUM Priority"]
        Cat5["5. Re-render Optimization\n15 rules (5.1-5.15)\nprefix: rerender-"]
        Cat6["6. Rendering Performance\n11 rules (6.1-6.11)\nprefix: rendering-"]
    end

    subgraph LOWMEDIUM["LOW-MEDIUM Priority"]
        Cat7["7. JavaScript Performance\n14 rules (7.1-7.14)\nprefix: js-"]
    end

    subgraph LOW["LOW Priority"]
        Cat8["8. Advanced Patterns\n4 rules (8.1-8.4)\nprefix: advanced-"]
    end

    Skill --> Cat1
    Skill --> Cat2
    Skill --> Cat3
    Skill --> Cat4
    Skill --> Cat5
    Skill --> Cat6
    Skill --> Cat7
    Skill --> Cat8
```

Sources: [skills/react-best-practices/AGENTS.md:21-98](), [skills/react-best-practices/SKILL.md:23-34]()

---

## Category Breakdown

The 8 categories distribute 70 rules based on performance impact and functional scope [skills/react-best-practices/SKILL.md:12]():

| Category | Priority | Rules | Impact | Primary Focus |
|----------|----------|-------|--------|---------------|
| **1. Eliminating Waterfalls** | CRITICAL | 6 | Highest | Sequential async blocking |
| **2. Bundle Size Optimization** | CRITICAL | 6 | Highest | Initial load optimization |
| **3. Server-Side Performance** | HIGH | 10 | High | SSR/RSC optimization |
| **4. Client-Side Data Fetching** | MEDIUM-HIGH | 4 | Med-High | Client data patterns |
| **5. Re-render Optimization** | MEDIUM | 15 | Medium | Component update frequency |
| **6. Rendering Performance** | MEDIUM | 11 | Medium | DOM rendering cost |
| **7. JavaScript Performance** | LOW-MEDIUM | 14 | Low-Med | Hot path efficiency |
| **8. Advanced Patterns** | LOW | 4 | Low | Specialized scenarios |

**Sources:** [skills/react-best-practices/AGENTS.md:21-98](), [skills/react-best-practices/SKILL.md:23-34]()

---

## Filename Convention and Rule ID Mapping

Each rule resides in an individual markdown file under `skills/react-best-practices/rules/`. The filename prefix determines which category (section number) the rule belongs to. The build system in `packages/react-best-practices-build/src/` reads these files, groups them by prefix, and assigns IDs of the form `{section}.{position}`.

**Diagram: Filename Prefix to Rule ID (Code-Level Mapping)**

```mermaid
graph LR
    subgraph "rules/ directory"
        F1["async-parallel.md"]
        F2["bundle-barrel-imports.md"]
        F3["server-cache-react.md"]
        F4["rerender-derived-state-no-effect.md"]
        F5["rendering-hydration-suppress-warning.md"]
        F6["js-index-maps.md"]
        F7["advanced-init-once.md"]
    end

    subgraph "Build: config.ts sectionMap"
        SM1["\"async-\" -> section 1"]
        SM2["\"bundle-\" -> section 2"]
        SM3["\"server-\" -> section 3"]
        SM4["\"rerender-\" -> section 5"]
        SM5["\"rendering-\" -> section 6"]
        SM6["\"js-\" -> section 7"]
        SM7["\"advanced-\" -> section 8"]
    end

    subgraph "AGENTS.md Rule IDs"
        ID1["1.5 Promise.all() for Independent Operations"]
        ID2["2.1 Avoid Barrel File Imports"]
        ID3["3.9 Per-Request Deduplication with React.cache()"]
        ID4["5.1 Calculate Derived State During Rendering"]
        ID5["6.6 Suppress Expected Hydration Mismatches"]
        ID6["7.2 Build Index Maps for Repeated Lookups"]
        ID7["8.3 Initialize App Once, Not Per Mount"]
    end

    F1 --> SM1 --> ID1
    F2 --> SM2 --> ID2
    F3 --> SM3 --> ID3
    F4 --> SM4 --> ID4
    F5 --> SM5 --> ID5
    F6 --> SM6 --> ID6
    F7 --> SM7 --> ID7
```

Sources: [skills/react-best-practices/SKILL.md:38-131](), [skills/react-best-practices/AGENTS.md:21-98]()

**Prefix-to-Category Mapping:**

| Prefix | Category Number | Example Rule Files |
|--------|----------------|--------------------|
| `async-` | 1 | `async-parallel.md`, `async-defer-await.md` |
| `bundle-` | 2 | `bundle-barrel-imports.md`, `bundle-dynamic-imports.md` |
| `server-` | 3 | `server-cache-react.md`, `server-auth-actions.md` |
| `client-` | 4 | `client-swr-dedup.md`, `client-event-listeners.md` |
| `rerender-` | 5 | `rerender-memo.md`, `rerender-functional-setstate.md` |
| `rendering-` | 6 | `rendering-content-visibility.md`, `rendering-hoist-jsx.md` |
| `js-` | 7 | `js-index-maps.md`, `js-cache-function-results.md` |
| `advanced-` | 8 | `advanced-init-once.md`, `advanced-event-handler-refs.md` |

Sources: [skills/react-best-practices/SKILL.md:38-131](), [skills/react-best-practices/AGENTS.md:21-98]()

---

## Rule File Structure

Each rule file follows a standardized markdown format. The build package extracts the frontmatter fields `title`, `impact`, `impactDescription`, and `tags`.

**Diagram: `rules/*.md` Anatomy**

```mermaid
graph TB
    RuleFile["rules/{prefix}-{name}.md\ne.g. server-hoist-static-io.md"]

    subgraph "YAML Frontmatter"
        Title["title: string"]
        Impact["impact: CRITICAL|HIGH|MEDIUM|LOW"]
        ImpactDesc["impactDescription: string"]
        Tags["tags: comma-separated keywords"]
    end

    subgraph "Markdown Body"
        Explanation["Opening explanation paragraph"]
        Incorrect["Incorrect code block"]
        Correct["Correct code block"]
        Extra["Additional context / references"]
    end

    RuleFile --> Title
    RuleFile --> Impact
    RuleFile --> ImpactDesc
    RuleFile --> Tags
    RuleFile --> Explanation
    RuleFile --> Incorrect
    RuleFile --> Correct
    RuleFile --> Extra
```

Example frontmatter from [skills/react-best-practices/rules/bundle-analyzable-paths.md:1-6]():

```yaml
---
title: Prefer Statically Analyzable Paths
impact: HIGH
impactDescription: avoids accidental broad bundles and file traces
tags: bundle, nextjs, vite, webpack, rollup, esbuild, path
---
```

Sources: [skills/react-best-practices/rules/bundle-analyzable-paths.md:1-6](), [skills/react-best-practices/rules/server-hoist-static-io.md:1-6]()

---

## Impact Level System

Rules are assigned impact levels that indicate the magnitude of performance improvement. The `AGENTS.md` document displays these prominently:

- **Category level:** [skills/react-best-practices/AGENTS.md:23-96]() - Priority tags (CRITICAL, HIGH, etc.)
- **Rule level:** [skills/react-best-practices/rules/server-hoist-static-io.md:3-4]() - "Impact: HIGH" in frontmatter.

**Decision Matrix for Rule Application:**

```mermaid
graph TD
    Start["Performance Issue Identified"]
    
    TypeCheck{"Issue Type?"}
    
    Network["Network/Loading<br/>Slow initial load<br/>High TTFB"]
    Runtime["Runtime/Interaction<br/>Laggy UI<br/>Slow updates"]
    Bundle["Bundle Size<br/>Large downloads"]
    
    ApplyCritical1["Apply CRITICAL<br/>Eliminating Waterfalls<br/>Section 1"]
    ApplyCritical2["Apply CRITICAL<br/>Bundle Size Optimization<br/>Section 2"]
    ApplyHigh["Apply HIGH<br/>Server Performance<br/>Section 3"]
    ApplyMedium["Apply MEDIUM<br/>Re-render & Rendering<br/>Sections 5-6"]
    
    Start --> TypeCheck
    TypeCheck --> Network
    TypeCheck --> Runtime
    TypeCheck --> Bundle
    
    Network --> ApplyCritical1
    Network --> ApplyHigh
    Bundle --> ApplyCritical2
    Runtime --> ApplyMedium
```

Sources: [skills/react-best-practices/AGENTS.md:23-96](), [skills/react-best-practices/SKILL.md:25-34]()

---

## Metadata and Version Information

The skill maintains version metadata in its frontmatter:

```yaml
metadata:
  author: vercel
  version: "1.0.0"
```

This is consumed by the build system to generate the header in `AGENTS.md` [skills/react-best-practices/AGENTS.md:3-5]().

Sources: [skills/react-best-practices/SKILL.md:5-7](), [skills/react-best-practices/AGENTS.md:3-5]()

---

# Page: Eliminating Waterfalls (CRITICAL)

# Eliminating Waterfalls (CRITICAL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/pnpm-lock.yaml](packages/react-best-practices-build/pnpm-lock.yaml)
- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/rules/async-cheap-condition-before-await.md](skills/react-best-practices/rules/async-cheap-condition-before-await.md)
- [skills/react-best-practices/rules/async-defer-await.md](skills/react-best-practices/rules/async-defer-await.md)
- [skills/react-best-practices/rules/async-dependencies.md](skills/react-best-practices/rules/async-dependencies.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



## Purpose and Scope

This document covers the five CRITICAL-priority rules in the `react-best-practices` skill for eliminating request waterfalls—the single highest-impact performance optimization category. Each sequential `await` adds full network latency, making waterfalls the #1 performance killer in React and Next.js applications. These rules achieve 2-10× performance improvements through parallelization and deferral techniques.

**Sources:** [skills/react-best-practices/AGENTS.md:1-29](), [skills/react-best-practices/AGENTS.md:91-95]()

---

## Waterfall Problem Overview

Waterfalls occur when asynchronous operations execute sequentially when they could run in parallel. Each sequential step adds complete network round-trip latency.

### Natural Language to Code Entity Mapping: Execution Flows

The following diagram bridges the conceptual "Waterfall" with specific code entities and patterns defined in the `react-best-practices` skill.

```mermaid
graph TD
    subgraph "Natural Language Space"
        W[/"Waterfall (Slow)"/]
        P[/"Parallel (Fast)"/]
    end

    subgraph "Code Entity Space"
        SA["Sequential await calls"]
        PA["Promise.all()"]
        BA["better-all library"]
        SB["Suspense Boundaries"]
    end

    W -->|"leads to"| SA
    P -->|"implemented via"| PA
    P -->|"implemented via"| BA
    P -->|"implemented via"| SB

    style SA stroke-dasharray: 5 5
    style PA stroke-width:2px
```

**Impact Metrics:**
- 3 sequential requests at 200ms each = 600ms total
- 3 parallel requests at 200ms each = 200ms total
- **Improvement: 3× faster (from 600ms to 200ms)**

**Sources:** [skills/react-best-practices/AGENTS.md:91-95]()

---

## The Five Waterfall Elimination Rules

| Rule ID | Rule Name | Impact Level | Performance Gain | Key Technique |
|---------|-----------|--------------|------------------|---------------|
| 1.1 | Check Cheap Conditions Before Async Flags | HIGH | Avoids unnecessary async work | Short-circuiting |
| 1.2 | Defer Await Until Needed | HIGH | Avoids blocking unused paths | Move `await` into branches |
| 1.3 | Dependency-Based Parallelization | CRITICAL | 2-10× improvement | `better-all` or promise chaining |
| 1.4 | Prevent Waterfall Chains in API Routes | CRITICAL | 2-10× improvement | Start promises immediately |
| 1.5 | Promise.all() for Independent Operations | CRITICAL | 2-10× improvement | Concurrent execution |
| 1.6 | Strategic Suspense Boundaries | HIGH | Faster initial paint | Stream data with Suspense |

**Sources:** [skills/react-best-practices/AGENTS.md:23-29]()

---

## 1.1 Check Cheap Conditions Before Async Flags

When a branch uses `await` for a flag and also requires a cheap synchronous condition (local props, already-loaded state), evaluate the cheap condition first.

**Incorrect:**
[skills/react-best-practices/rules/async-cheap-condition-before-await.md:16-22]()

**Correct:**
[skills/react-best-practices/rules/async-cheap-condition-before-await.md:26-33]()

**Sources:** [skills/react-best-practices/rules/async-cheap-condition-before-await.md:1-38]()

---

## 1.2 Defer Await Until Needed

### Concept
Move `await` operations into the specific branches where they're actually used. This prevents blocking code paths that don't need the async result.

### Implementation Pattern
The incorrect pattern awaits data regardless of whether it will be used:
[skills/react-best-practices/AGENTS.md:105-117]()

The correct pattern defers the await:
[skills/react-best-practices/AGENTS.md:119-132]()

### Real-World Example: Early Returns
[skills/react-best-practices/AGENTS.md:153-169]()

**Sources:** [skills/react-best-practices/AGENTS.md:97-172](), [skills/react-best-practices/rules/async-defer-await.md:1-83]()

---

## 1.3 Dependency-Based Parallelization

### Concept
For operations with partial dependencies, use `better-all` or promise chaining to maximize parallelism.

### Code Entity: `better-all` Usage
The `better-all` library provides automatic dependency resolution:
[skills/react-best-practices/AGENTS.md:192-201]()

### Alternative: Manual Promise Chaining
[skills/react-best-practices/AGENTS.md:203-214]()

**Sources:** [skills/react-best-practices/AGENTS.md:173-218](), [skills/react-best-practices/rules/async-dependencies.md:1-52]()

---

## 1.4 Prevent Waterfall Chains in API Routes

In API routes and Server Actions, start independent operations immediately by creating all promises upfront.

### Next.js Route Handler Implementation
**Incorrect:**
[skills/react-best-practices/AGENTS.md:227-235]()

**Correct:**
[skills/react-best-practices/AGENTS.md:237-250]()

**Sources:** [skills/react-best-practices/AGENTS.md:220-252]()

---

## 1.5 Promise.all() for Independent Operations

When async operations have zero interdependencies, execute them concurrently.

### Code Implementation
**Correct (Parallel):**
[skills/react-best-practices/AGENTS.md:266-276]()

**Sources:** [skills/react-best-practices/AGENTS.md:254-276]()

---

## 1.6 Strategic Suspense Boundaries

### Concept
Use React `Suspense` boundaries to show wrapper UI immediately while data streams in.

### Implementation Pattern
**Correct approach** - wrapper shows immediately, data streams:
[skills/react-best-practices/AGENTS.md:306-330]()

### Advanced: Parallel Nested Data Fetching
When fetching nested data, chain dependent fetches within each item's promise so a slow item doesn't block the rest.
[skills/react-best-practices/rules/server-parallel-nested-fetching.md:28-32]()

**Sources:** [skills/react-best-practices/AGENTS.md:278-375](), [skills/react-best-practices/rules/server-parallel-nested-fetching.md:1-35]()

---

## Integration and Decision Tree

### Rule Selection Decision Tree

```mermaid
flowchart TD
    Start{{"Async operations<br/>to optimize"}}
    
    Start --> Q1{"Operations<br/>independent?"}
    
    Q1 -->|Yes| R15["Use Rule 1.5:<br/>Promise.all()"]
    
    Q1 -->|No| Q2{"Partial<br/>dependencies?"}
    
    Q2 -->|Yes| R13["Use Rule 1.3:<br/>better-all or chaining"]
    
    Q2 -->|No| Q3{"In API route or<br/>Server Action?"}
    
    Q3 -->|Yes| R14["Use Rule 1.4:<br/>Start promises early"]
    
    Q3 -->|No| Q4{"In Server<br/>Component?"}
    
    Q4 -->|Yes| R16["Use Rule 1.6:<br/>Suspense boundaries"]
    
    Q4 -->|No| Q5{"Conditional<br/>usage?"}
    
    Q5 -->|Yes| R12["Use Rule 1.2:<br/>Defer await"]
```

**Sources:** [skills/react-best-practices/AGENTS.md:91-375]()

---

# Page: Bundle Size Optimization (CRITICAL)

# Bundle Size Optimization (CRITICAL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/bundle-barrel-imports.md](skills/react-best-practices/rules/bundle-barrel-imports.md)
- [skills/react-best-practices/rules/bundle-conditional.md](skills/react-best-practices/rules/bundle-conditional.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/rerender-derived-state.md](skills/react-best-practices/rules/rerender-derived-state.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



## Purpose and Scope

This page documents the five rules in the **Bundle Size Optimization** category (section 2) of the `react-best-practices` skill. These rules address the size and timing of JavaScript delivered to the client, targeting Time to Interactive (TTI) and Largest Contentful Paint (LCP).

The source rule files live in `skills/react-best-practices/rules/` under filenames prefixed with `bundle-`. The compiled output for all rules appears in `skills/react-best-practices/AGENTS.md` under section 2. This category includes critical optimizations like avoiding barrel files and strategic use of dynamic imports to keep initial bundles lean.

---

## Rule Summary

| Rule ID | Title | Impact | Source File |
|---------|-------|--------|-------------|
| 2.1 | Avoid Barrel File Imports | **CRITICAL** | `bundle-barrel-imports.md` |
| 2.2 | Conditional Module Loading | **HIGH** | `bundle-conditional.md` |
| 2.3 | Defer Non-Critical Third-Party Libraries | **MEDIUM** | `bundle-defer-third-party.md` |
| 2.4 | Dynamic Imports for Heavy Components | **CRITICAL** | *(compiled in AGENTS.md)* |
| 2.5 | Prefer Statically Analyzable Paths | **HIGH** | `bundle-analyzable-paths.md` |
| 2.6 | Preload Based on User Intent | **MEDIUM** | *(compiled in AGENTS.md)* |

Sources: [skills/react-best-practices/AGENTS.md:30-36]()

---

## Choosing a Technique

**Diagram: Rule Selection by Problem Type**

```mermaid
flowchart TD
    START["Module is too large in the bundle"] --> Q1{"Imported from a\nlibrary barrel file?"}
    Q1 -->|"Yes"| R21["Rule 2.1\ndirect path import\nor optimizePackageImports\nin next.config.js"]
    Q1 -->|"No"| Q2{"Required on initial\npage render?"}
    Q2 -->|"Heavy UI component\ne.g. MonacoEditor"| R24["Rule 2.4\nnext/dynamic\nssr:false"]
    Q2 -->|"Analytics or logging\nthird-party library"| R23["Rule 2.3\nnext/dynamic\nssr:false"]
    Q2 -->|"Behind a feature flag\nor user toggle"| R22["Rule 2.2\nimport() inside\nuseEffect"]
    Q2 -->|"Likely opened but\nnot yet"| R26["Rule 2.6\nvoid import() on\nonMouseEnter or onFocus"]
    Q2 -->|"Dynamic path logic\nwidening bundle"| R25["Rule 2.5\nUse explicit maps\nfor static analysis"]
```

Sources: [skills/react-best-practices/AGENTS.md:378-587](), [skills/react-best-practices/rules/bundle-barrel-imports.md:1-59](), [skills/react-best-practices/rules/bundle-conditional.md:1-31](), [skills/react-best-practices/rules/bundle-analyzable-paths.md:1-63]()

---

**Diagram: Module Loading Timeline by Rule**

This maps each rule to the browser lifecycle phase in which the chunk actually downloads.

```mermaid
sequenceDiagram
    participant Browser
    participant MainChunk as "main.js (initial bundle)"
    participant DeferredLib as "analytics.js chunk"
    participant HeavyComp as "monaco-editor.js chunk"
    participant FlaggedMod as "animation-frames.js chunk"

    Browser->>MainChunk: "Page load — only direct-path imports included (Rule 2.1)"
    MainChunk-->>Browser: "HTML rendered, hydration begins"
    Browser->>DeferredLib: "next/dynamic ssr:false fires post-hydration (Rule 2.3)"
    Browser->>HeavyComp: "next/dynamic ssr:false fires on component mount (Rule 2.4)"
    Note over Browser: "User hovers or focuses a button"
    Browser->>HeavyComp: "void import() preload on onMouseEnter/onFocus (Rule 2.6)"
    Note over Browser: "Feature flag becomes truthy"
    Browser->>FlaggedMod: "import() in useEffect fires (Rule 2.2)"
```

Sources: [skills/react-best-practices/AGENTS.md:378-587]()

---

## 2.1 Avoid Barrel File Imports

**Impact: CRITICAL — 200–800ms import cost, slow builds**

A *barrel file* is any module that re-exports from many sub-modules (e.g., `index.js` containing `export * from './module'`). Popular libraries can have up to 10,000 re-exports in their entry file, causing the runtime to resolve the entire module graph even for a single icon [skills/react-best-practices/rules/bundle-barrel-imports.md:10-12]().

### Quantified cost

| Library | Modules loaded via barrel | Dev boot penalty |
|---------|---------------------------|-----------------|
| `lucide-react` | 1,583 | ~2.8 s extra |
| `@mui/material` | 2,225 | ~4.2 s extra |

Sources: [skills/react-best-practices/rules/bundle-barrel-imports.md:19-25]()

### Correct patterns

**Option A — `optimizePackageImports` (Next.js 13.5+)**
Configure `next.config.js` to automatically transform barrel imports into direct imports at build time [skills/react-best-practices/rules/bundle-barrel-imports.md:30-36]().

**Option B — Direct path imports**
Manually import from the specific file: `import Button from '@mui/material/Button'` [skills/react-best-practices/rules/bundle-barrel-imports.md:49-50]().

---

## 2.2 Conditional Module Loading

**Impact: HIGH — loads large data only when needed**

Use dynamic `import()` within a `useEffect` to fetch modules only when a feature is activated.

### Implementation Pattern
The `typeof window !== 'undefined'` check is critical to prevent bundling the module for SSR, optimizing server bundle size [skills/react-best-practices/rules/bundle-conditional.md:19-31]().

```tsx
useEffect(() => {
  if (enabled && !frames && typeof window !== 'undefined') {
    import('./animation-frames.js')
      .then(mod => setFrames(mod.frames))
  }
}, [enabled, frames])
```

Sources: [skills/react-best-practices/rules/bundle-conditional.md:15-31]()

---

## 2.3 Defer Non-Critical Third-Party Libraries

**Impact: MEDIUM — loads after hydration**

Third-party scripts like analytics or error tracking should not block the critical rendering path.

### Correct Pattern
Wrap the component with `next/dynamic` using `{ ssr: false }`. This ensures the library is fetched as a separate chunk only after client-side hydration [skills/react-best-practices/AGENTS.md:488-502]().

Sources: [skills/react-best-practices/AGENTS.md:466-509]()

---

## 2.4 Dynamic Imports for Heavy Components

**Impact: CRITICAL — directly affects TTI and LCP**

Heavy UI components (editors, charts, maps) should be lazy-loaded to reduce the main bundle size.

### Pattern: `next/dynamic`
Instead of a static import, use:
`const MonacoEditor = dynamic(() => import('./monaco-editor').then(m => m.MonacoEditor), { ssr: false })` [skills/react-best-practices/AGENTS.md:530-534]().

Sources: [skills/react-best-practices/AGENTS.md:511-539]()

---

## 2.5 Prefer Statically Analyzable Paths

**Impact: HIGH — avoids accidental broad bundles and file traces**

Build tools (Vite, Webpack, Next.js) perform best when paths are literal strings at the callsite. Dynamic path construction (e.g., `import(PAGE_MODULES[pageName])`) forces the bundler to include all possible files in that directory [skills/react-best-practices/rules/bundle-analyzable-paths.md:10-31]().

### Correct Pattern: Explicit Maps
Use a map of factory functions to keep the set of reachable files narrow and predictable [skills/react-best-practices/rules/bundle-analyzable-paths.md:36-42]().

```ts
const PAGE_MODULES = {
  home: () => import('./pages/home'),
  settings: () => import('./pages/settings'),
} as const
```

Sources: [skills/react-best-practices/rules/bundle-analyzable-paths.md:1-63]()

---

## 2.6 Preload Based on User Intent

**Impact: MEDIUM — reduces perceived latency**

Preloading initiates the download before the user triggers a render (e.g., on hover or focus), so the chunk is already cached when the component mounts.

### Trigger Patterns
*   **Hover/Focus:** Use `onMouseEnter` or `onFocus` to trigger `void import('./module')` [skills/react-best-practices/AGENTS.md:551-567]().
*   **Feature Flag:** Use `useEffect` to preload as soon as a flag becomes truthy [skills/react-best-practices/AGENTS.md:571-585]().

Sources: [skills/react-best-practices/AGENTS.md:542-587]()

---

# Page: Server-Side Performance (HIGH)

# Server-Side Performance (HIGH)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/client-localstorage-schema.md](skills/react-best-practices/rules/client-localstorage-schema.md)
- [skills/react-best-practices/rules/client-passive-event-listeners.md](skills/react-best-practices/rules/client-passive-event-listeners.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/server-auth-actions.md](skills/react-best-practices/rules/server-auth-actions.md)
- [skills/react-best-practices/rules/server-cache-react.md](skills/react-best-practices/rules/server-cache-react.md)
- [skills/react-best-practices/rules/server-dedup-props.md](skills/react-best-practices/rules/server-dedup-props.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-fetching.md](skills/react-best-practices/rules/server-parallel-fetching.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



This page documents the seven rules in the **Server-Side Performance** category of the `react-best-practices` skill. These rules target Next.js App Router applications using React Server Components (RSC), Server Actions, and Route Handlers. They address server-side data fetch parallelism, RSC boundary serialization cost, per-request and cross-request caching, deferred side effects, and Server Action security.

For client-side data fetching patterns (SWR, event listeners, localStorage), see [Client-Side Data Fetching (MEDIUM-HIGH)](#4.5). For eliminating sequential `await` chains in general, see [Eliminating Waterfalls (CRITICAL)](#4.2).

---

## Rule Summary

| Rule | ID | Impact | Category |
|---|---|---|---|
| Authenticate Server Actions Like API Routes | 3.1 | **CRITICAL** | Security |
| Parallel Data Fetching with Component Composition | 3.7 | **CRITICAL** | Data fetching |
| Parallel Nested Data Fetching | 3.8 | **CRITICAL** | Data fetching |
| Minimize Serialization at RSC Boundaries | 3.6 | **HIGH** | Serialization |
| Hoist Static I/O to Module Level | 3.5 | **HIGH** | Performance |
| Cross-Request LRU Caching | 3.4 | **HIGH** | Caching |
| Per-Request Deduplication with `React.cache()` | 3.9 | **MEDIUM** | Caching |
| Use `after()` for Non-Blocking Operations | 3.10 | **MEDIUM** | Response time |
| Avoid Duplicate Serialization in RSC Props | 3.2 | **LOW** | Serialization |

Sources: [skills/react-best-practices/AGENTS.md:37-47]()

---

## Architecture Overview

The following diagram maps each rule to the API surface it governs in the Next.js request/response lifecycle.

**Diagram: Server-Side Rules Mapped to Next.js API Surface**

```mermaid
flowchart TD
    subgraph "Incoming Request"
        REQ["HTTP Request"]
    end

    subgraph "Server Action / Route Handler"
        AUTH["verifySession()\n[Rule 3.1 — auth check]"]
        DEDUP_REQ["React.cache()\n[Rule 3.9 — per-request dedup]"]
        LRU["LRUCache\n[Rule 3.4 — cross-request cache]"]
        DB["db.user.findUnique()\nDB query"]
        AFTER["after()\n[Rule 3.10 — deferred side effect]"]
        HOIST["Module-Level fetch()\n[Rule 3.5 — static I/O]"]
    end

    subgraph "RSC Boundary"
        RSC["async Server Component"]
        SERIAL["Serialized Props\n[Rules 3.2, 3.6 — minimize payload]"]
        CLIENT["\"use client\" Component"]
    end

    subgraph "Component Tree"
        COMP_A["async Header()\n[Rule 3.7 — parallel fetch]"]
        COMP_B["async Sidebar()\n[Rule 3.7 — parallel fetch]"]
        NESTED["Parallel Nested Map\n[Rule 3.8 — nested fetch]"]
    end

    REQ --> AUTH
    AUTH --> DEDUP_REQ
    DEDUP_REQ --> LRU
    LRU --> DB
    DB --> RSC
    RSC --> SERIAL
    SERIAL --> CLIENT
    RSC --> COMP_A
    RSC --> COMP_B
    RSC --> NESTED
    HOIST -->|"module init"| REQ
    AUTH -->|"response sent"| AFTER
```

Sources: [skills/react-best-practices/AGENTS.md:590-1035](), [skills/react-best-practices/rules/server-hoist-static-io.md:8-12](), [skills/react-best-practices/rules/server-parallel-nested-fetching.md:8-10]()

---

## 3.1 Authenticate Server Actions Like API Routes

**Impact: CRITICAL** — prevents unauthorized access to server mutations

Server Actions (marked `"use server"`) are publicly callable HTTP endpoints, identical in exposure to API routes. Middleware, layout guards, and page-level session checks do not protect them from direct invocation. Authentication and authorization must be verified **inside** each action body.

Next.js documentation states: *"Treat Server Actions with the same security considerations as public-facing API endpoints, and verify if the user is allowed to perform a mutation."*

**The required pattern inside every mutating Server Action:**

1. Validate input (e.g. with `zod`)
2. Verify session with `verifySession()`
3. Check role/ownership authorization
4. Perform the mutation

**Diagram: Server Action Security Check Order**

```mermaid
flowchart TD
    CALL["Server Action called"]
    VALIDATE["z.parse(data)\nInput validation"]
    AUTHN["verifySession()\nAuthentication"]
    AUTHZ["session.user.role / session.user.id\nAuthorization"]
    MUTATE["db.user.update()\nMutation"]
    ERR_INPUT["throw Error — invalid input"]
    ERR_AUTHN["throw Error — Unauthorized"]
    ERR_AUTHZ["throw Error — Forbidden"]

    CALL --> VALIDATE
    VALIDATE -->|"invalid"| ERR_INPUT
    VALIDATE -->|"valid"| AUTHN
    AUTHN -->|"no session"| ERR_AUTHN
    AUTHN -->|"authenticated"| AUTHZ
    AUTHZ -->|"not allowed"| ERR_AUTHZ
    AUTHZ -->|"allowed"| MUTATE
```

**Incorrect — no auth check:**

[skills/react-best-practices/rules/server-auth-actions.md:16-26]()

```typescript
'use server'

export async function deleteUser(userId: string) {
  // Anyone can call this! No auth check
  await db.user.delete({ where: { id: userId } })
  return { success: true }
}
```

**Correct — auth inside the action:**

[skills/react-best-practices/rules/server-auth-actions.md:28-52]()

**With input validation using `zod`:**

[skills/react-best-practices/rules/server-auth-actions.md:54-94]()

Sources: [skills/react-best-practices/rules/server-auth-actions.md:1-97]()

---

## 3.2 Avoid Duplicate Serialization in RSC Props

**Impact: LOW** — reduces network payload by avoiding duplicate serialization

The RSC-to-client serializer deduplicates by **object reference**, not by value. Passing a transformed copy of an array (e.g. via `.toSorted()`, `.filter()`, `.map()`) creates a new reference and causes both the original and the copy to be serialized independently.

**Key rule:** perform array/object transformations in the client component, not in the Server Component.

**Operations that break deduplication (create new references):**

| Operation type | Examples |
|---|---|
| Array | `.toSorted()`, `.filter()`, `.map()`, `.slice()`, `[...arr]` |
| Object | `{...obj}`, `Object.assign()`, `structuredClone()`, `JSON.parse(JSON.stringify())` |

Sources: [skills/react-best-practices/rules/server-dedup-props.md:47-51]()

**Impact by data type:**

| Prop type | Duplication cost |
|---|---|
| `string[]`, `number[]`, `boolean[]` | **HIGH** — array + all primitives fully duplicated |
| `object[]` | **LOW** — array structure duplicated, nested objects deduplicated by reference |

Sources: [skills/react-best-practices/rules/server-dedup-props.md:34-45]()

**Incorrect:**
[skills/react-best-practices/rules/server-dedup-props.md:14-19]()
```tsx
// RSC: sends 6 strings (2 arrays × 3 items)
<ClientList usernames={usernames} usernamesOrdered={usernames.toSorted()} />
```

**Correct:**
[skills/react-best-practices/rules/server-dedup-props.md:21-30]()
```tsx
// RSC: send once
<ClientList usernames={usernames} />

// Client: transform there
'use client'
const sorted = useMemo(() => [...usernames].sort(), [usernames])
```

Sources: [skills/react-best-practices/rules/server-dedup-props.md:1-66]()

---

## 3.4 Cross-Request LRU Caching

**Impact: HIGH** — caches data across sequential requests

`React.cache()` (see Rule 3.9) is scoped to a single request. When sequential user actions (e.g. clicking through pages) make multiple server requests that need the same data, use a module-level `LRUCache` from the `lru-cache` package.

**Diagram: React.cache() vs LRUCache Scope**

```mermaid
graph LR
    subgraph "Request A"
        RCA["React.cache()\ndeduplicates within A"]
        DBA["db.user.findUnique()"]
        RCA --> DBA
    end

    subgraph "Request B"
        RCB["React.cache()\nnew scope, no memory of A"]
        LRU_HIT["LRUCache.get(id)\ncache hit — no DB call"]
        RCB --> LRU_HIT
    end

    subgraph "Module-level"
        LRU["LRUCache\nmax: 1000\nttl: 5 * 60 * 1000"]
    end

    DBA -->|"cache.set(id, user)"| LRU
    LRU --> LRU_HIT
```

**Implementation pattern:**

```typescript
import { LRUCache } from 'lru-cache'

const cache = new LRUCache<string, any>({
  max: 1000,
  ttl: 5 * 60 * 1000  // 5 minutes
})

export async function getUser(id: string) {
  const cached = cache.get(id)
  if (cached) return cached
  const user = await db.user.findUnique({ where: { id } })
  cache.set(id, user)
  return user
}
```

Sources: [skills/react-best-practices/AGENTS.md:753-782]()

---

## 3.5 Hoist Static I/O to Module Level

**Impact: HIGH** — avoids repeated file/network I/O per request

When loading static assets like fonts, logos, or configuration files in route handlers, hoist the I/O operation to the module level. This ensures the I/O runs once during module initialization rather than on every request.

**Incorrect (reads font file on every request):**
[skills/react-best-practices/rules/server-hoist-static-io.md:14-38]()

**Correct (loads once at module initialization):**
[skills/react-best-practices/rules/server-hoist-static-io.md:40-67]()

**Correct (synchronous fs at module level):**
[skills/react-best-practices/rules/server-hoist-static-io.md:69-95]()

Sources: [skills/react-best-practices/rules/server-hoist-static-io.md:1-150]()

---

## 3.6 Minimize Serialization at RSC Boundaries

**Impact: HIGH** — reduces data transfer size

Every prop passed from a Server Component to a `"use client"` component is serialized. Passing large server-side objects when only a few fields are needed inflates page weight.

**Incorrect — 50 fields serialized, 1 used:**
[skills/react-best-practices/AGENTS.md:791-795]()

**Correct — 1 field serialized:**
[skills/react-best-practices/AGENTS.md:797-802]()

Sources: [skills/react-best-practices/AGENTS.md:784-816]()

---

## 3.7 Parallel Data Fetching with Component Composition

**Impact: CRITICAL** — eliminates server-side waterfalls

React Server Components execute sequentially within a tree if parents `await` data before rendering children. Restructure with composition to parallelize data fetching.

**Incorrect — Sidebar waits for Page's fetch:**
[skills/react-best-practices/rules/server-parallel-fetching.md:12-29]()

**Correct — both fetch simultaneously:**
[skills/react-best-practices/rules/server-parallel-fetching.md:31-52]()

**Alternative with children prop:**
[skills/react-best-practices/rules/server-parallel-fetching.md:54-83]()

Sources: [skills/react-best-practices/rules/server-parallel-fetching.md:1-84]()

---

## 3.8 Parallel Nested Data Fetching

**Impact: CRITICAL** — eliminates server-side waterfalls

When fetching nested data in parallel (e.g., in a `.map()`), chain dependent fetches within each item's promise so a slow item doesn't block the rest of the batch.

**Incorrect (a single slow item blocks all nested fetches):**
[skills/react-best-practices/rules/server-parallel-nested-fetching.md:12-22]()

**Correct (each item chains its own nested fetch):**
[skills/react-best-practices/rules/server-parallel-nested-fetching.md:26-32]()

Sources: [skills/react-best-practices/rules/server-parallel-nested-fetching.md:1-35]()

---

## 3.9 Per-Request Deduplication with `React.cache()`

**Impact: MEDIUM** — deduplicates within a single request

Use `React.cache()` for server-side request deduplication. Within a single request, multiple calls to the cached function execute only once.

**Usage:**
[skills/react-best-practices/rules/server-cache-react.md:14-24]()

**Cache key semantics:** `React.cache()` uses `Object.is` (shallow equality). Avoid inline objects as arguments.

**Incorrect (always cache miss):**
[skills/react-best-practices/rules/server-cache-react.md:32-42]()

**Correct (cache hit using primitives):**
[skills/react-best-practices/rules/server-cache-react.md:44-54]()

Sources: [skills/react-best-practices/rules/server-cache-react.md:1-77]()

---

## 3.10 Use `after()` for Non-Blocking Operations

**Impact: MEDIUM** — faster response times

`after()` schedules a callback to run after the response has been sent. This prevents side effects like logging or analytics from adding to the user-visible response latency.

**Incorrect — logging delays response:**
[skills/react-best-practices/AGENTS.md:969-985]()

**Correct — logging deferred with `after()`:**
[skills/react-best-practices/AGENTS.md:987-1013]()

Sources: [skills/react-best-practices/AGENTS.md:963-1035]()

---

# Page: Client-Side Data Fetching (MEDIUM-HIGH)

# Client-Side Data Fetching (MEDIUM-HIGH)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/client-localstorage-schema.md](skills/react-best-practices/rules/client-localstorage-schema.md)
- [skills/react-best-practices/rules/client-passive-event-listeners.md](skills/react-best-practices/rules/client-passive-event-listeners.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/server-cache-react.md](skills/react-best-practices/rules/server-cache-react.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



## Purpose and Scope

This document covers client-side data fetching optimization patterns in the `react-best-practices` skill. These patterns achieve MEDIUM-HIGH impact by eliminating redundant network requests, reducing event listener overhead, and optimizing client-side storage. The four rules in this category address automatic deduplication, efficient event handling, and storage management.

For server-side data fetching and caching, see page 4.4. For re-render optimization that may trigger data refetching, see page 4.6.

**Sources:** [skills/react-best-practices/AGENTS.md:48-52](), [skills/react-best-practices/AGENTS.md:1039-1044]()

---

## Category Overview

The Client-Side Data Fetching category contains 4 rules that optimize how React applications fetch and manage data on the client:

| Rule ID | Rule Name | Impact | Primary Benefit |
|---------|-----------|--------|-----------------|
| 4.1 | Deduplicate Global Event Listeners | LOW | Single listener for N components |
| 4.2 | Use Passive Event Listeners | MEDIUM | Eliminates scroll delay |
| 4.3 | Use SWR for Automatic Deduplication | MEDIUM-HIGH | Automatic request deduplication |
| 4.4 | Version and Minimize localStorage Data | MEDIUM | Prevents schema conflicts, reduces size |

These rules collectively reduce redundant network requests, minimize browser event processing overhead, and optimize client-side storage patterns.

**Sources:** [skills/react-best-practices/AGENTS.md:48-52]()

---

## SWR-Based Request Deduplication Architecture

```mermaid
graph TB
    subgraph "Multiple Component Instances"
        C1["Component A<br/>useSWR('/api/users')"]
        C2["Component B<br/>useSWR('/api/users')"]
        C3["Component C<br/>useSWR('/api/users')"]
    end
    
    subgraph "SWR Cache Layer"
        Cache["SWR Global Cache<br/>Key: '/api/users'<br/>Status: loading/data"]
        Dedup["Deduplication Logic<br/>• Same key = single request<br/>• All subscribers notified"]
    end
    
    subgraph "Network Layer"
        Fetcher["fetcher() function<br/>Single HTTP request"]
        API["API endpoint<br/>/api/users"]
    end
    
    C1 --> Cache
    C2 --> Cache
    C3 --> Cache
    
    Cache --> Dedup
    Dedup --> Fetcher
    Fetcher --> API
    
    API -.response.-> Fetcher
    Fetcher -.update.-> Cache
    Cache -.notify.-> C1
    Cache -.notify.-> C2
    Cache -.notify.-> C3
    
    Note1["Without SWR:<br/>3 components = 3 requests"]
    Note2["With SWR:<br/>3 components = 1 request"]
```

**Diagram: SWR Request Deduplication Pattern**

The diagram illustrates how SWR consolidates multiple component requests into a single network call. When multiple components mount simultaneously and call `useSWR('/api/users', fetcher)`, the SWR cache layer detects the duplicate key and executes only one fetch operation. All subscribing components receive the same data when it arrives.

**Sources:** [skills/react-best-practices/AGENTS.md:1160-1209]()

---

## Rule 4.3: Use SWR for Automatic Deduplication

### Overview

SWR (Stale-While-Revalidate) enables automatic request deduplication, caching, and revalidation across React component instances. Multiple components requesting the same data generate only one network request.

**Impact:** MEDIUM-HIGH (automatic deduplication)

### Implementation Pattern

The incorrect pattern uses manual `useEffect` + `fetch`, causing each component instance to make its own request:

**Incorrect Pattern:**
```typescript
// Each component instance makes its own request
function UserList() {
  const [users, setUsers] = useState([])
  useEffect(() => {
    fetch('/api/users')
      .then(r => r.json())
      .then(setUsers)
  }, [])
}
```

The correct pattern uses `useSWR`, which automatically deduplicates requests with the same key:

**Correct Pattern:**
```typescript
import useSWR from 'swr'

function UserList() {
  const { data: users } = useSWR('/api/users', fetcher)
}
```

**Sources:** [skills/react-best-practices/AGENTS.md:1160-1186]()

### SWR Variants for Different Use Cases

```mermaid
graph LR
    subgraph "SWR API Variants"
        Base["useSWR<br/>Standard caching + revalidation"]
        Immutable["useImmutableSWR<br/>No revalidation for static data"]
        Mutation["useSWRMutation<br/>POST/PUT/DELETE operations"]
        Subscription["useSWRSubscription<br/>Real-time event streams"]
    end
    
    subgraph "Use Cases"
        U1["Dynamic data<br/>User profiles, posts"]
        U2["Static data<br/>Config, translations"]
        U3["Mutations<br/>Update, delete actions"]
        U4["Events<br/>WebSocket, SSE"]
    end
    
    Base --> U1
    Immutable --> U2
    Mutation --> U3
    Subscription --> U4
```

**Diagram: SWR API Variant Selection**

For immutable data that never changes:
```typescript
import { useImmutableSWR } from '@/lib/swr'

function StaticContent() {
  const { data } = useImmutableSWR('/api/config', fetcher)
}
```

For mutations (POST/PUT/DELETE):
```typescript
import { useSWRMutation } from 'swr/mutation'

function UpdateButton() {
  const { trigger } = useSWRMutation('/api/user', updateUser)
  return <button onClick={() => trigger()}>Update</button>
}
```

**Sources:** [skills/react-best-practices/AGENTS.md:1188-1209]()

---

## Rule 4.1: Deduplicate Global Event Listeners

### Overview

Use `useSWRSubscription()` to share global event listeners (keyboard, resize, network) across component instances. Without deduplication, N component instances create N event listeners, wasting memory and CPU cycles.

**Impact:** LOW (single listener for N components)

### Implementation

The incorrect pattern attaches a new listener for each component instance:

```typescript
// N instances = N listeners
function useKeyboardShortcut(key: string, callback: () => void) {
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.metaKey && e.key === key) {
        callback()
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [key, callback])
}
```

The correct pattern uses `useSWRSubscription` to maintain a single listener:

```typescript
import useSWRSubscription from 'swr/subscription'

// Module-level Map to track callbacks per key
const keyCallbacks = new Map<string, Set<() => void>>()

function useKeyboardShortcut(key: string, callback: () => void) {
  useEffect(() => {
    if (!keyCallbacks.has(key)) {
      keyCallbacks.set(key, new Set())
    }
    keyCallbacks.get(key)!.add(callback)

    return () => {
      const set = keyCallbacks.get(key)
      if (set) {
        set.delete(callback)
        if (set.size === 0) keyCallbacks.delete(key)
      }
    }
  }, [key, callback])

  useSWRSubscription('global-keydown', () => {
    const handler = (e: KeyboardEvent) => {
      if (e.metaKey && keyCallbacks.has(e.key)) {
        keyCallbacks.get(e.key)!.forEach(cb => cb())
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  })
}
```

**Sources:** [skills/react-best-practices/AGENTS.md:1045-1113]()

---

## Rule 4.2: Use Passive Event Listeners for Scrolling Performance

### Overview

Add `{ passive: true }` option to touch and wheel event listeners to enable immediate scrolling. Browsers normally wait for event listeners to complete before scrolling to check if `preventDefault()` is called. Passive listeners eliminate this delay.

**Impact:** MEDIUM (eliminates scroll delay)

### Browser Event Processing Flow

```mermaid
graph TD
    subgraph "Non-Passive Listener Flow"
        E1["Touch/Wheel Event"]
        W1["Wait for listener"]
        C1["Check preventDefault()"]
        S1["Start scroll<br/>DELAYED"]
        
        E1 --> W1
        W1 --> C1
        C1 --> S1
    end
    
    subgraph "Passive Listener Flow"
        E2["Touch/Wheel Event"]
        S2["Start scroll<br/>IMMEDIATE"]
        N2["Notify listener<br/>in parallel"]
        
        E2 --> S2
        E2 --> N2
    end
```

**Diagram: Passive vs Non-Passive Event Processing**

### Implementation

```typescript
useEffect(() => {
  const handleTouch = (e: TouchEvent) => console.log(e.touches[0].clientX)
  
  // Browser scrolls immediately without waiting
  document.addEventListener('touchstart', handleTouch, { passive: true })
  
  return () => {
    document.removeEventListener('touchstart', handleTouch)
  }
}, [])
```

**Sources:** [skills/react-best-practices/rules/client-passive-event-listeners.md:1-49](), [skills/react-best-practices/AGENTS.md:1115-1152]()

---

## Rule 4.4: Version and Minimize localStorage Data

### Overview

Add version prefixes to localStorage keys and store only essential fields. This prevents schema conflicts between application versions and reduces storage size.

**Impact:** MEDIUM (prevents schema conflicts, reduces storage size)

### Implementation Pattern

```typescript
const VERSION = 'v2'

function saveConfig(config: { theme: string; language: string }) {
  try {
    // Version prefix and try-catch for private browsing/quota
    localStorage.setItem(`userConfig:${VERSION}`, JSON.stringify(config))
  } catch {}
}

function migrate() {
  try {
    const v1 = localStorage.getItem('userConfig:v1')
    if (v1) {
      const old = JSON.parse(v1)
      saveConfig({ theme: old.darkMode ? 'dark' : 'light', language: old.lang })
      localStorage.removeItem('userConfig:v1')
    }
  } catch {}
}
```

**Sources:** [skills/react-best-practices/rules/client-localstorage-schema.md:1-72](), [skills/react-best-practices/AGENTS.md:1211-1277]()

---

## Performance Metrics

The client-side data fetching optimizations provide measurable improvements:

| Optimization | Metric Impact | Measurement Method |
|--------------|---------------|-------------------|
| SWR deduplication | 50-90% fewer network requests | Network panel request count |
| Event deduplication | 75-95% fewer listener allocations | Memory profiler |
| Passive listeners | 16-100ms scroll jank elimination | Chrome DevTools Performance |
| localStorage minimization | 60-95% storage size reduction | `localStorage.length` comparison |

**Sources:** [skills/react-best-practices/AGENTS.md:1039-1044]()

---

# Page: Re-render Optimization (MEDIUM)

# Re-render Optimization (MEDIUM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/rules/advanced-init-once.md](skills/react-best-practices/rules/advanced-init-once.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/bundle-conditional.md](skills/react-best-practices/rules/bundle-conditional.md)
- [skills/react-best-practices/rules/rendering-hydration-suppress-warning.md](skills/react-best-practices/rules/rendering-hydration-suppress-warning.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/rerender-derived-state-no-effect.md](skills/react-best-practices/rules/rerender-derived-state-no-effect.md)
- [skills/react-best-practices/rules/rerender-derived-state.md](skills/react-best-practices/rules/rerender-derived-state.md)
- [skills/react-best-practices/rules/rerender-memo-with-default-value.md](skills/react-best-practices/rules/rerender-memo-with-default-value.md)
- [skills/react-best-practices/rules/rerender-move-effect-to-event.md](skills/react-best-practices/rules/rerender-move-effect-to-event.md)
- [skills/react-best-practices/rules/rerender-simple-expression-in-memo.md](skills/react-best-practices/rules/rerender-simple-expression-in-memo.md)
- [skills/react-best-practices/rules/rerender-use-ref-transient-values.md](skills/react-best-practices/rules/rerender-use-ref-transient-values.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



This page documents all twelve rules in the **Re-render Optimization** category of the `react-best-practices` skill. These rules target unnecessary React re-renders caused by incorrect state modeling, missed memoization, and poor hook usage patterns. The impact level is **MEDIUM**: individually small, but collectively significant in component-heavy applications.

This category deals exclusively with client-side re-render behavior. For server-side rendering concerns, see [4.4: Server-Side Performance](). For rules about how client components fetch data, see [4.5: Client-Side Data Fetching](). For rendering infrastructure patterns (hydration, Suspense, Activity), see [4.7: Rendering Performance]().

---

## Category Summary

The rules in this category are prioritized to ensure efficient reconciliation and minimize the work React performs during the render phase.

| Rule ID | Title | Primary React API | Key Concept |
|---------|-------|-------------------|-------------|
| 5.1 | Calculate Derived State During Rendering | *(no hook)* | Compute from props/state at render time |
| 5.2 | Defer State Reads to Usage Point | `useContext`, selectors | Read state where it's consumed |
| 5.3 | Do Not Wrap Simple Primitive Expressions in `useMemo` | `useMemo` | Avoid overhead on cheap computations |
| 5.4 | Extract Default Non-primitive Parameter Value to Constant | `memo` | Stable default props for memoized components |
| 5.5 | Extract to Memoized Components | `memo` | Isolate expensive subtrees |
| 5.6 | Narrow Effect Dependencies | `useEffect` | Reduce how often effects re-run |
| 5.7 | Put Interaction Logic in Event Handlers | `useEffect` | Avoid effects for user-triggered side effects |
| 5.8 | Subscribe to Derived State | Custom hooks | Subscribe to boolean, not raw values |
| 5.9 | Use Functional `setState` Updates | `useState` | Avoid stale closure state |
| 5.10 | Use Lazy State Initialization | `useState` | Run initializer only once |
| 5.11 | Use Transitions for Non-Urgent Updates | `useTransition` | Defer low-priority state changes |
| 5.12 | Use `useRef` for Transient Values | `useRef` | Skip re-render for non-visual state |

Sources: [skills/react-best-practices/AGENTS.md:53-68]()

---

## Mapping: Rules to React APIs

**Diagram: Re-render Rules and Their React API Targets**

```mermaid
graph LR
  subgraph "useState"
    r51["5.1 Calculate Derived State\n(avoid state for derived values)"]
    r59["5.9 Functional setState\nsetState(prev => ...)"]
    r510["5.10 Lazy State Initialization\nuseState(initFn)"]
  end

  subgraph "useMemo"
    r53["5.3 Avoid useMemo\nfor simple primitives"]
  end

  subgraph "memo()"
    r54["5.4 Extract Default\nNon-primitive to Constant"]
    r55["5.5 Extract to\nMemoized Components"]
  end

  subgraph "useEffect"
    r56["5.6 Narrow\nEffect Dependencies"]
    r57["5.7 Interaction Logic\nin Event Handlers"]
  end

  subgraph "useRef"
    r512["5.12 useRef for\nTransient Values"]
  end

  subgraph "useTransition"
    r511["5.11 Transitions for\nNon-Urgent Updates"]
  end

  subgraph "Custom Hooks / Selectors"
    r52["5.2 Defer State\nReads to Usage Point"]
    r58["5.8 Subscribe to\nDerived State"]
  end
```

Sources: [skills/react-best-practices/AGENTS.md:53-68](), [skills/react-best-practices/rules/rerender-derived-state.md:8-30](), [skills/react-best-practices/rules/rerender-memo-with-default-value.md:10-38](), [skills/react-best-practices/rules/rerender-simple-expression-in-memo.md:8-35]()

---

## Rule Details

### 5.1 — Calculate Derived State During Rendering

**Impact: MEDIUM**

If a value can be computed directly from existing props or state, compute it during the render function rather than storing it as a separate state variable synchronized via `useEffect`. Syncing state with effects introduces an extra render cycle: the component renders once with stale state, the effect fires, state updates, and the component renders again.

### 5.2 — Defer State Reads to Usage Point

**Impact: MEDIUM**

Read context or store values as close as possible to where they are actually rendered. Components that read more state than they display will re-render unnecessarily when unrelated state changes.

### 5.3 — Do Not Wrap Simple Primitive Expressions in `useMemo`

**Impact: LOW-MEDIUM**

`useMemo` introduces overhead: it must allocate the memoized value, store a dependency array, and perform a shallow comparison on every render. For expressions that are already cheap — such as simple boolean logic or arithmetic resulting in a primitive — this overhead can exceed the cost of just recomputing the value.

**Incorrect pattern** — wrapping a boolean OR in `useMemo`:
```tsx
const isLoading = useMemo(() => {
  return user.isLoading || notifications.isLoading
}, [user.isLoading, notifications.isLoading])
```
[skills/react-best-practices/rules/rerender-simple-expression-in-memo.md:15-23]()

**Correct pattern** — computing inline:
```tsx
const isLoading = user.isLoading || notifications.isLoading
```
[skills/react-best-practices/rules/rerender-simple-expression-in-memo.md:28-35]()

Sources: [skills/react-best-practices/rules/rerender-simple-expression-in-memo.md:8-35]()

---

### 5.4 — Extract Default Non-primitive Parameter Value from Memoized Component to Constant

**Impact: MEDIUM**

When a component wrapped in `memo()` has an optional prop with a non-primitive default value (array, object, or function), defining that default inline in the destructuring pattern causes `memo()` to always see a new reference for that prop.

**Incorrect pattern** — default function defined inline:
```tsx
const UserAvatar = memo(function UserAvatar({ onClick = () => {} }: { onClick?: () => void }) { ... })
```
[skills/react-best-practices/rules/rerender-memo-with-default-value.md:18-21]()

**Correct pattern** — default extracted to a module-level constant:
```tsx
const NOOP = () => {};
const UserAvatar = memo(function UserAvatar({ onClick = NOOP }: { onClick?: () => void }) { ... })
```
[skills/react-best-practices/rules/rerender-memo-with-default-value.md:29-34]()

Sources: [skills/react-best-practices/rules/rerender-memo-with-default-value.md:10-38]()

---

### 5.5 — Extract to Memoized Components

**Impact: MEDIUM**

Wrapping a component with `memo()` makes it skip re-rendering when its parent re-renders but its own props have not changed. This is most valuable for components with expensive render logic or deep subtrees.

### 5.6 — Narrow Effect Dependencies

**Impact: MEDIUM**

A `useEffect` re-runs whenever any of its dependencies change. If a dependency is a large object but the effect only uses one field, destructure that field in the component body and list the field as the dependency rather than the whole object.

### 5.7 — Put Interaction Logic in Event Handlers

**Impact: MEDIUM**

If a side effect is triggered by a specific user action (submit, click, drag), run it in that event handler. Do not model the action as state + effect; it makes effects re-run on unrelated changes and can duplicate the action.

**Incorrect pattern** — event modeled as state + effect:
```tsx
useEffect(() => {
  if (submitted) {
    post('/api/register')
    showToast('Registered', theme)
  }
}, [submitted, theme])
```
[skills/react-best-practices/rules/rerender-move-effect-to-event.md:19-24]()

**Correct pattern** — doing it in the handler:
```tsx
function handleSubmit() {
  post('/api/register')
  showToast('Registered', theme)
}
```
[skills/react-best-practices/rules/rerender-move-effect-to-event.md:36-39]()

Sources: [skills/react-best-practices/rules/rerender-move-effect-to-event.md:8-43]()

---

### 5.8 — Subscribe to Derived State

**Impact: MEDIUM**

Subscribe to derived boolean state instead of continuous values to reduce re-render frequency.

**Incorrect pattern** — re-renders on every pixel change:
```tsx
const width = useWindowWidth()  // updates continuously
const isMobile = width < 768
```
[skills/react-best-practices/rules/rerender-derived-state.md:15-17]()

**Correct pattern** — re-renders only when boolean changes:
```tsx
const isMobile = useMediaQuery('(max-width: 767px)')
```
[skills/react-best-practices/rules/rerender-derived-state.md:25-26]()

Sources: [skills/react-best-practices/rules/rerender-derived-state.md:8-30]()

---

### 5.9 — Use Functional `setState` Updates

**Impact: MEDIUM**

When a state update depends on the current state value, pass an updater function to the setter instead of reading the state variable directly: `setState(prev => prev + 1)`. This avoids stale closure issues where the captured state value does not reflect the most recent update.

### 5.10 — Use Lazy State Initialization

**Impact: LOW-MEDIUM**

`useState` accepts an initializer function: `useState(() => compute())`. This function runs only once on mount. If the initial value is computed by an expensive operation (e.g., `localStorage` access), this prevents re-executing that computation on every render.

### 5.11 — Use Transitions for Non-Urgent Updates

**Impact: MEDIUM**

Use `useTransition` instead of manual `useState` for loading states. This provides a built-in `isPending` flag and marks the state update as non-urgent, keeping the UI responsive.

**Correct pattern** — using `useTransition`:
```tsx
const [isPending, startTransition] = useTransition()
const handleSearch = (value: string) => {
  setQuery(value) // Urgent
  startTransition(async () => {
    const data = await fetchResults(value) // Non-urgent
    setResults(data)
  })
}
```
[skills/react-best-practices/rules/rendering-usetransition-loading.md:46-56]()

Sources: [skills/react-best-practices/rules/rendering-usetransition-loading.md:8-66]()

---

### 5.12 — Use `useRef` for Transient Values

**Impact: MEDIUM**

When a value changes frequently and you don't want a re-render on every update (e.g., mouse trackers, intervals), store it in `useRef` instead of `useState`. Updating a ref does not trigger a re-render.

**Correct pattern** — using `useRef` for tracking:
```tsx
const lastXRef = useRef(0)
const dotRef = useRef<HTMLDivElement>(null)

const onMove = (e: MouseEvent) => {
  lastXRef.current = e.clientX
  const node = dotRef.current
  if (node) {
    node.style.transform = `translateX(${e.clientX}px)`
  }
}
```
[skills/react-best-practices/rules/rerender-use-ref-transient-values.md:43-53]()

Sources: [skills/react-best-practices/rules/rerender-use-ref-transient-values.md:8-73]()

---

## Decision Guide

**Diagram: Choosing the Right Re-render Optimization**

```mermaid
flowchart TD
  Q1{"Is the value derived\npurely from props or state?"}
  Q1 -- "Yes" --> Q2{"Is it computed by\nan expensive operation?"}
  Q1 -- "No" --> Q3{"Does changing it\nneed to trigger a re-render?"}

  Q2 -- "Yes, complex" --> R_MEMO["useMemo()\n+ rule 5.3: skip for simple primitives"]
  Q2 -- "No, simple / primitive" --> R_INLINE["Compute inline during render\nRule 5.1"]

  Q3 -- "No" --> R_REF["useRef\nRule 5.12"]
  Q3 -- "Yes, but not urgent" --> R_TRANS["useTransition / startTransition\nRule 5.11"]
  Q3 -- "Yes, urgent" --> Q4{"Does it depend on\nprevious state?"}

  Q4 -- "Yes" --> R_FUNC["Functional setState\nRule 5.9"]
  Q4 -- "No, but expensive initial value" --> R_LAZY["useState(initFn)\nRule 5.10"]
  Q4 -- "No" --> R_STATE["Plain useState"]

  R_MEMO --> Q5{"Is the consuming component\nmemoized with memo()?"}
  Q5 -- "Yes, and has non-primitive default props" --> R_CONST["Extract default to constant\nRule 5.4"]
  Q5 -- "No, but subtree is expensive" --> R_EXTRACT["Wrap with memo()\nRule 5.5"]

  Q1 -- "Continuous source\ne.g. scroll width" --> R_DERIVED["Subscribe to boolean\nuseMediaQuery, useIsScrolled\nRule 5.8"]
```

Sources: [skills/react-best-practices/AGENTS.md:53-68](), [skills/react-best-practices/rules/rerender-derived-state.md:8-30](), [skills/react-best-practices/rules/rerender-memo-with-default-value.md:10-38](), [skills/react-best-practices/rules/rerender-simple-expression-in-memo.md:8-35]()

---

# Page: Rendering Performance (MEDIUM)

# Rendering Performance (MEDIUM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/rules/advanced-init-once.md](skills/react-best-practices/rules/advanced-init-once.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/js-flatmap-filter.md](skills/react-best-practices/rules/js-flatmap-filter.md)
- [skills/react-best-practices/rules/rendering-hydration-suppress-warning.md](skills/react-best-practices/rules/rendering-hydration-suppress-warning.md)
- [skills/react-best-practices/rules/rendering-resource-hints.md](skills/react-best-practices/rules/rendering-resource-hints.md)
- [skills/react-best-practices/rules/rendering-script-defer-async.md](skills/react-best-practices/rules/rendering-script-defer-async.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/rerender-derived-state-no-effect.md](skills/react-best-practices/rules/rerender-derived-state-no-effect.md)
- [skills/react-best-practices/rules/rerender-move-effect-to-event.md](skills/react-best-practices/rules/rerender-move-effect-to-event.md)
- [skills/react-best-practices/rules/rerender-no-inline-components.md](skills/react-best-practices/rules/rerender-no-inline-components.md)
- [skills/react-best-practices/rules/rerender-use-ref-transient-values.md](skills/react-best-practices/rules/rerender-use-ref-transient-values.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)

</details>



This page documents the rules in the **Rendering Performance** category of the `react-best-practices` skill. These rules address browser-level rendering costs: CSS paint optimization, JSX reconciliation overhead, SSR/hydration correctness, and React's concurrent rendering APIs.

This category is distinct from re-render frequency concerns (see [Re-render Optimization (MEDIUM)](#4.6)) and server data-fetching costs (see [Server-Side Performance (HIGH)](#4.4)). All rules in this category carry a **MEDIUM** overall priority.

---

## Rule Summary

| Rule ID | Rule Title | Impact |
|---|---|---|
| `rendering-animate-svg-wrapper` | Animate SVG Wrapper Instead of SVG Element | MEDIUM |
| `rendering-content-visibility` | CSS `content-visibility` for Long Lists | MEDIUM |
| `rendering-hoist-jsx` | Hoist Static JSX Elements | MEDIUM |
| `rendering-svg-precision` | Optimize SVG Precision | LOW |
| `rendering-hydration-no-flicker` | Prevent Hydration Mismatch Without Flickering | MEDIUM-HIGH |
| `rendering-hydration-suppress-warning` | Suppress Expected Hydration Mismatches | LOW-MEDIUM |
| `rendering-activity` | Use Activity Component for Show/Hide | MEDIUM |
| `rendering-defer-async-scripts` | Use defer or async on Script Tags | HIGH |
| `rendering-conditional-render` | Use Explicit Conditional Rendering | MEDIUM |
| `rendering-resource-hints` | Use React DOM Resource Hints | HIGH |
| `rendering-usetransition-loading` | Use `useTransition` Over Manual Loading States | LOW |

Sources: [skills/react-best-practices/AGENTS.md:69-80](), [skills/react-best-practices/rules/rendering-usetransition-loading.md:1-6](), [skills/react-best-practices/rules/rendering-resource-hints.md:1-6]()

---

## Rule Map: IDs to Code Entities

**Diagram: Rule IDs, source files, and key API symbols**

```mermaid
graph LR
    subgraph "rules/ directory"
        R1["rendering-animate-svg-wrapper.md"]
        R2["rendering-content-visibility.md"]
        R3["rendering-hoist-jsx.md"]
        R5["rendering-hydration-no-flicker.md"]
        R6["rendering-hydration-suppress-warning.md"]
        R7["rendering-activity.md"]
        R8["rendering-script-defer-async.md"]
        R9["rendering-resource-hints.md"]
        R10["rendering-usetransition-loading.md"]
    end

    subgraph "Key APIs and Code Entities"
        A1["animate-spin on div wrapper\nnot on svg element"]
        A2["content-visibility: auto\ncontain-intrinsic-size"]
        A3["const jsx = JSX hoisted\nto module scope"]
        A5["dangerouslySetInnerHTML\ninline script tag"]
        A6["suppressHydrationWarning\nprop on element"]
        A7["Activity component\nfrom react"]
        A8["defer vs async\nnext/script strategy"]
        A9["preconnect prefetchDNS\npreload preinit"]
        A10["useTransition\nisPending startTransition"]
    end

    R1 --> A1
    R2 --> A2
    R3 --> A3
    R5 --> A5
    R6 --> A6
    R7 --> A7
    R8 --> A8
    R9 --> A9
    R10 --> A10
```

Sources: [skills/react-best-practices/AGENTS.md:70-80](), [skills/react-best-practices/rules/rendering-hydration-suppress-warning.md:1-5](), [skills/react-best-practices/rules/rendering-usetransition-loading.md:1-6](), [skills/react-best-practices/rules/rendering-resource-hints.md:1-6](), [skills/react-best-practices/rules/rendering-script-defer-async.md:1-6]()

---

## 6.1 — Animate SVG Wrapper Instead of SVG Element

**Impact: MEDIUM**

Applying CSS animations directly to an `<svg>` element bypasses GPU compositing. The browser cannot hardware-accelerate SVG transforms the same way it can for `div` elements. Wrapping the SVG in a `<div>` and applying the animation class to the wrapper enables compositor-thread animation with no layout or paint cost.

| Approach | Hardware Accelerated | Paint Required |
|---|---|---|
| `animate-spin` on `<svg>` | No | Yes |
| `animate-spin` on `<div>` wrapping `<svg>` | Yes | No |

The incorrect form applies `className="animate-spin"` directly to the `<svg>` element. The correct form wraps the `<svg>` inside a `<div>` and moves `animate-spin` to the `<div>`.

Sources: [skills/react-best-practices/AGENTS.md:70](), [packages/react-best-practices-build/test-cases.json:452-465]()

---

## 6.2 — CSS `content-visibility` for Long Lists

**Impact: MEDIUM**

The CSS property `content-visibility: auto` instructs the browser to skip rendering of off-screen elements entirely — layout, paint, and compositing are deferred until the element is near the viewport. This is most useful for long, vertically scrolling lists of DOM-heavy items where virtualizing with a JS library would be overengineering.

Pairing `content-visibility: auto` with `contain-intrinsic-size` prevents layout shift by giving the browser a placeholder size for skipped elements.

```css
.list-item {
  content-visibility: auto;
  contain-intrinsic-size: 0 120px;  /* estimated item height */
}
```

**When to apply:** Static or server-rendered lists with many repeated items (e.g., changelog entries, comment threads) where virtualization is not already in use.

Sources: [skills/react-best-practices/AGENTS.md:71]()

---

## 6.3 — Hoist Static JSX Elements

**Impact: MEDIUM**

JSX that contains no props or children derived from component state or props creates a new object on every render. React's reconciler must compare it with the previous output even though it never changes. Hoisting the element to module scope creates a single stable reference that React can short-circuit.

The pattern involves moving the JSX expression to a `const` at module level (outside any component function).

**Incorrect (recreated on every render):**
```tsx
function MyComponent() {
  return (
    <div>
      <div className="static-icon">...</div>
      {/* state-driven content */}
    </div>
  )
}
```

**Correct (hoisted to module scope):**
```tsx
const STATIC_ICON = <div className="static-icon">...</div>

function MyComponent() {
  return (
    <div>
      {STATIC_ICON}
      {/* state-driven content */}
    </div>
  )
}
```

Sources: [skills/react-best-practices/AGENTS.md:72](), [packages/react-best-practices-build/test-cases.json:483-496]()

---

## 6.5 — Prevent Hydration Mismatch Without Flickering

**Impact: MEDIUM-HIGH**

In Next.js and other SSR frameworks, values stored in browser-only APIs (`localStorage`, `sessionStorage`, cookies) are unavailable during server rendering. Accessing them during component rendering either throws (on the server) or produces a hydration mismatch.

The correct approach uses an inline `<script>` tag with `dangerouslySetInnerHTML` to run synchronously before the browser paints. This reads the browser value and patches the DOM before React hydrates.

**Mechanism:** The inline script runs synchronously at DOM parse time. It reads `localStorage`, finds the target element by `id`, and sets the class or attribute. By the time React hydrates, the DOM already matches the client state.

Sources: [skills/react-best-practices/AGENTS.md:74](), [packages/react-best-practices-build/test-cases.json:499-521]()

---

## 6.6 — Suppress Expected Hydration Mismatches

**Impact: LOW-MEDIUM**

Some values are legitimately different between server and client render: timestamps, locale-formatted dates, or random IDs. These produce React hydration warnings that are technically correct but expected.

The `suppressHydrationWarning` prop on the containing element silences the warning for that specific element. It does not propagate to children.

**Usage example:**
- **Incorrect:** `<span>{new Date().toLocaleString()}</span>` — causes warning.
- **Correct:** `<span suppressHydrationWarning>{new Date().toLocaleString()}</span>` — warning suppressed.

Sources: [skills/react-best-practices/rules/rendering-hydration-suppress-warning.md:1-31](), [skills/react-best-practices/AGENTS.md:75]()

---

## 6.7 — Use Activity Component for Show/Hide

**Impact: MEDIUM**

Mounting and unmounting components with conditional rendering (`condition && <Component />`) tears down and rebuilds component state on every toggle. For components with expensive initialization (e.g., rich text editors, maps), this cost is paid repeatedly.

React's `Activity` component allows toggling visibility while keeping the component mounted and its state intact. Hidden `Activity` children are kept in memory and paused.

```tsx
<Activity mode={isVisible ? "visible" : "hidden"}>
  <ExpensiveComponent />
</Activity>
```

Sources: [skills/react-best-practices/AGENTS.md:76]()

---

## 6.8 — Use defer or async on Script Tags

**Impact: HIGH**

Script tags without `defer` or `async` block HTML parsing while the script downloads and executes.

- **`defer`**: Downloads in parallel, executes after HTML parsing completes, maintains execution order.
- **`async`**: Downloads in parallel, executes immediately when ready, no guaranteed order.

In Next.js, prefer the `next/script` component with the `strategy` prop.

| Strategy | Behavior |
|---|---|
| `beforeInteractive` | Load before any Next.js code and before page hydration |
| `afterInteractive` | (Default) Load immediately after the page is interactive |
| `lazyOnload` | Load during browser idle time |

Sources: [skills/react-best-practices/rules/rendering-script-defer-async.md:1-68](), [skills/react-best-practices/AGENTS.md:77]()

---

## 6.10 — Use React DOM Resource Hints

**Impact: HIGH**

React DOM provides APIs to hint the browser about resources it will need. These are especially useful in server components to start loading resources before the client receives the full HTML.

| API | Use Case |
|---|---|
| `prefetchDNS(href)` | Resolve DNS for a domain you expect to connect to later |
| `preconnect(href)` | Establish connection (DNS + TCP + TLS) to an API/CDN immediately |
| `preload(href, options)` | Fetch critical resources (fonts, styles) needed for current page |
| `preloadModule(href)` | Fetch JS modules for likely next navigation |
| `preinit(href, options)` | Fetch and evaluate a stylesheet or script that must execute early |

Sources: [skills/react-best-practices/rules/rendering-resource-hints.md:1-86](), [skills/react-best-practices/AGENTS.md:79]()

---

## 6.11 — Use useTransition Over Manual Loading States

**Impact: LOW**

Manual loading state requires `useState` variables and explicit `setIsLoading(true/false)` calls. `useTransition` provides a built-in `isPending` state and automatically manages transitions.

**Correct Implementation:**
```tsx
import { useTransition, useState } from 'react'

function SearchResults() {
  const [results, setResults] = useState([])
  const [isPending, startTransition] = useTransition()

  const handleSearch = (value: string) => {
    startTransition(async () => {
      const data = await fetchResults(value)
      setResults(data)
    })
  }

  return (
    <>
      {isPending && <Spinner />}
      <ResultsList results={results} />
    </>
  )
}
```

Sources: [skills/react-best-practices/rules/rendering-usetransition-loading.md:1-75](), [skills/react-best-practices/AGENTS.md:80]()

---

## Hydration Mismatch Decision Tree

**Diagram: Choosing the right hydration strategy**

```mermaid
flowchart TD
    Q1["Is the value available\non the server?"]
    Q1 -->|"Yes"| Q2["Does it change\nbetween server\nand client?"]
    Q1 -->|"No (browser-only API)"| Q3["Does the value affect\nvisible layout?"]

    Q2 -->|"No"| FINE["No action needed\nNormal SSR render"]
    Q2 -->|"Yes, intentionally\n(timestamp, locale)"| SUPPRESS["suppressHydrationWarning\non the element\nrule: rendering-hydration-suppress-warning"]

    Q3 -->|"Yes (theme class,\nfont size)"| INLINESCRIPT["Inline script tag\nvia dangerouslySetInnerHTML\nrule: rendering-hydration-no-flicker"]
    Q3 -->|"No (analytics,\nnon-visual)"| EFFECT["useEffect to read\nafter hydration"]
```

Sources: [skills/react-best-practices/rules/rendering-hydration-suppress-warning.md:1-31](), [packages/react-best-practices-build/test-cases.json:499-521]()

---

## Show/Hide Strategy Comparison

**Diagram: Choosing between unmount, CSS display, and Activity**

```mermaid
flowchart LR
    TOGGLE["Component needs\nshow/hide toggle"]

    TOGGLE --> Q1["Is state preservation\nrequired?"]
    Q1 -->|"No"| COND["Conditional render\ncondition && or ternary\nrule: rendering-conditional-render"]
    Q1 -->|"Yes"| Q2["Does component\nhave expensive init?"]
    Q2 -->|"No (low cost)"| CSS["CSS display: none"]
    Q2 -->|"Yes (editor, map,\nvideo, canvas)"| ACT["Activity component\nmode=visible or hidden\nrule: rendering-activity"]
```

Sources: [skills/react-best-practices/AGENTS.md:76-78](), [packages/react-best-practices-build/test-cases.json:468-481]()

---

# Page: JavaScript Performance (LOW-MEDIUM)

# JavaScript Performance (LOW-MEDIUM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-best-practices/rules/js-batch-dom-css.md](skills/react-best-practices/rules/js-batch-dom-css.md)
- [skills/react-best-practices/rules/js-length-check-first.md](skills/react-best-practices/rules/js-length-check-first.md)
- [skills/react-best-practices/rules/js-min-max-loop.md](skills/react-best-practices/rules/js-min-max-loop.md)

</details>



This page documents the JavaScript micro-optimization rules in the `react-best-practices` skill. These rules focus on improving code efficiency through better DOM interaction patterns, algorithm selection, and array processing. While individually lower-impact than architectural rules, these optimizations are critical in "hot paths" such as event handlers, render loops, and large-scale data processing.

---

## Rule Categories and Impact Levels

The JavaScript performance rules are organized into categories based on their optimization targets:

| Category | Primary Impact | Key Rules | Purpose |
|----------|----------------|-----------|---------|
| **DOM & Layout** | MEDIUM | Avoid Layout Thrashing | Prevent forced synchronous reflows by batching reads/writes. |
| **Array Operations** | MEDIUM-HIGH | Early Length Check | Avoid O(n log n) or O(n) operations if lengths differ. |
| **Algorithm Choice**| LOW | Loop for Min/Max | Use O(n) single-pass instead of O(n log n) sorting. |
| **Data Structures** | LOW-MEDIUM | Set/Map Lookups | Achieve O(1) membership testing and key-value retrieval. |

**Sources:** [skills/react-best-practices/rules/js-batch-dom-css.md:1-6](), [skills/react-best-practices/rules/js-min-max-loop.md:1-6](), [skills/react-best-practices/rules/js-length-check-first.md:1-6]()

---

## Code Entity to System Mapping

The following diagrams bridge the natural language performance concepts to the specific code implementations and build artifacts.

### 1. Performance Rule Lifecycle
This diagram shows how markdown rule files are transformed into the system's final instruction set.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept1["'Avoid Layout Thrashing'"]
        Concept2["'O(n) Min/Max'"]
    end

    subgraph "Code Entity Space"
        File1["js-batch-dom-css.md"]
        File2["js-min-max-loop.md"]
        File3["js-length-check-first.md"]
        
        BuildScript["react-best-practices-build"]
        
        Output1["AGENTS.md Section 7"]
        Output2["test-cases.json"]
    end

    Concept1 --> File1
    Concept2 --> File2
    
    File1 --> BuildScript
    File2 --> BuildScript
    File3 --> BuildScript
    
    BuildScript --> Output1
    BuildScript --> Output2
```
**Sources:** [skills/react-best-practices/rules/js-batch-dom-css.md:1-5](), [skills/react-best-practices/rules/js-min-max-loop.md:1-5](), [skills/react-best-practices/rules/js-length-check-first.md:1-5]()

### 2. DOM Performance Pattern Mapping
Mapping specific browser APIs to the "Layout Thrashing" prevention logic.

```mermaid
graph LR
    subgraph "Triggers (Reads)"
        R1["offsetWidth"]
        R2["offsetHeight"]
        R3["getBoundingClientRect()"]
        R4["getComputedStyle()"]
    end

    subgraph "Logic (js-batch-dom-css.md)"
        Batching["Batch Writes Then Read"]
        CSSClass["Prefer CSS Classes"]
    end

    subgraph "Implementation"
        Code1["element.classList.add()"]
        Code2["element.style.width = ..."]
    end

    R1 --> Batching
    R2 --> Batching
    Batching --> Code2
    CSSClass --> Code1
```
**Sources:** [skills/react-best-practices/rules/js-batch-dom-css.md:10-21](), [skills/react-best-practices/rules/js-batch-dom-css.md:61-76]()

---

## Core Optimization Rules

### Avoid Layout Thrashing (MEDIUM)
Layout thrashing occurs when style writes and layout reads are interleaved, forcing the browser to perform synchronous reflows.

*   **Incorrect Pattern:** Reading a layout property (like `offsetWidth`) immediately after changing a style property. [skills/react-best-practices/rules/js-batch-dom-css.md:23-31]()
*   **Correct Pattern (Batching):** Group all style modifications together, then perform reads. [skills/react-best-practices/rules/js-batch-dom-css.md:33-45]()
*   **Preferred Pattern (CSS Classes):** Use `element.classList.add()` to trigger a single style recalculation. [skills/react-best-practices/rules/js-batch-dom-css.md:61-76]()

### Early Length Check for Array Comparisons (MEDIUM-HIGH)
When comparing two arrays using expensive operations (sorting, deep equality, or serialization), an O(1) length check should always come first.

*   **Logic:** If `current.length !== original.length`, the arrays cannot be equal, allowing an immediate return and skipping O(n log n) sorting or O(n) iteration. [skills/react-best-practices/rules/js-length-check-first.md:27-43]()
*   **Use Case:** This is particularly effective in React `useEffect` dependencies or hot paths like event handlers. [skills/react-best-practices/rules/js-length-check-first.md:10-13]()

### Use Loop for Min/Max Instead of Sort (LOW)
Finding the smallest or largest element in an array only requires a single pass (O(n)).

*   **Inefficient Pattern:** Using `[...projects].sort()` to find the first or last element, which has O(n log n) complexity and creates an array copy. [skills/react-best-practices/rules/js-min-max-loop.md:12-25]()
*   **Efficient Pattern:** A standard `for` loop tracking the current min/max value. [skills/react-best-practices/rules/js-min-max-loop.md:40-70]()
*   **Constraint:** `Math.min(...numbers)` is acceptable for small arrays but fails on very large arrays (approx. >124k in Chrome) due to stack size limits with the spread operator. [skills/react-best-practices/rules/js-min-max-loop.md:74-83]()

---

## Implementation Comparison Table

| Pattern | Incorrect Approach | Correct Approach | Efficiency Gain |
| :--- | :--- | :--- | :--- |
| **DOM Styling** | Interleaved `style.width` and `offsetWidth` | `classList.add()` or Batch Writes | Reduces Reflows |
| **Array Equality** | `sort().join() === sort().join()` | `if (a.length !== b.length) return` | O(1) vs O(n log n) |
| **Finding Max** | `array.sort((a,b) => b-a)[0]` | `for` loop with `max` variable | O(n) vs O(n log n) |

**Sources:** [skills/react-best-practices/rules/js-batch-dom-css.md:1-108](), [skills/react-best-practices/rules/js-min-max-loop.md:1-83](), [skills/react-best-practices/rules/js-length-check-first.md:1-50]()

---

# Page: Advanced Patterns (LOW)

# Advanced Patterns (LOW)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-best-practices/README.md](skills/react-best-practices/README.md)
- [skills/react-best-practices/rules/_sections.md](skills/react-best-practices/rules/_sections.md)
- [skills/react-best-practices/rules/_template.md](skills/react-best-practices/rules/_template.md)
- [skills/react-best-practices/rules/advanced-event-handler-refs.md](skills/react-best-practices/rules/advanced-event-handler-refs.md)
- [skills/react-best-practices/rules/advanced-init-once.md](skills/react-best-practices/rules/advanced-init-once.md)
- [skills/react-best-practices/rules/advanced-use-latest.md](skills/react-best-practices/rules/advanced-use-latest.md)
- [skills/react-best-practices/rules/rendering-hydration-suppress-warning.md](skills/react-best-practices/rules/rendering-hydration-suppress-warning.md)
- [skills/react-best-practices/rules/rerender-derived-state-no-effect.md](skills/react-best-practices/rules/rerender-derived-state-no-effect.md)
- [skills/react-best-practices/rules/rerender-move-effect-to-event.md](skills/react-best-practices/rules/rerender-move-effect-to-event.md)
- [skills/react-best-practices/rules/rerender-use-ref-transient-values.md](skills/react-best-practices/rules/rerender-use-ref-transient-values.md)

</details>



## Purpose and Scope

This page documents the 3 LOW-priority rules in the Advanced Patterns category of the `react-best-practices` skill. These rules address specialized edge cases that arise in specific React scenarios: preventing duplicate initialization in development mode, maintaining stable event subscriptions without re-subscribing, and accessing fresh values in effects without triggering re-runs.

These patterns are categorized as LOW priority because they solve uncommon problems that most applications won't encounter frequently. Apply them only when you've identified the specific issue they address.

**Sources:** [skills/react-best-practices/rules/_sections.md:43-47](), [skills/react-best-practices/README.md:101-101]()

---

## Category Overview

The Advanced Patterns category contains edge-case solutions for specific React behavior quirks. All three rules share a common theme: they handle scenarios where React's default behavior (effects running on every dependency change, effects running twice in development, closures capturing stale values) creates problems that standard patterns cannot solve cleanly.

| Rule ID | Title | Impact | Problem Solved |
|---------|-------|--------|----------------|
| 8.1 | Initialize App Once, Not Per Mount | LOW-MEDIUM | Prevents app initialization code from running twice in development strict mode or when components remount. |
| 8.2 | Store Event Handlers in Refs | LOW | Prevents event listener re-subscription when callback functions change but subscription should remain stable. |
| 8.3 | useEffectEvent for Stable Callback Refs | LOW | Accesses latest callback values in effects without adding callbacks to dependency arrays, preventing unnecessary effect re-runs. |

**Sources:** [skills/react-best-practices/rules/advanced-init-once.md:1-6](), [skills/react-best-practices/rules/advanced-event-handler-refs.md:1-6](), [skills/react-best-practices/rules/advanced-use-latest.md:1-6](), [skills/react-best-practices/rules/_sections.md:43-47]()

---

## Pattern Selection Decision Tree

```mermaid
flowchart TD
    Start["Problem: Effect or subscription behavior issue"]
    
    Start --> Q1{"Does code need to run<br/>exactly once per app load?"}
    
    Q1 -->|Yes| Q2{"Is it in a component<br/>that might remount?"}
    Q2 -->|Yes| Init["Use Rule 8.1:<br/>Initialize App Once<br/>Module-level guard:<br/>let didInit = false"]
    Q2 -->|No| Standard1["Use top-level init<br/>in entry module"]
    
    Q1 -->|No| Q3{"Do you have event listener<br/>that shouldn't re-subscribe<br/>when handler changes?"}
    
    Q3 -->|Yes| Q4{"React version >= 18.2+<br/>with experimental support?"}
    Q4 -->|Yes| UseEffectEvent["Use Rule 8.3:<br/>useEffectEvent<br/>const onEvent = useEffectEvent(handler)"]
    Q4 -->|No| UseRef["Use Rule 8.2:<br/>Store in Ref<br/>const handlerRef = useRef(handler)"]
    
    Q3 -->|No| Q5{"Do you need latest value<br/>in effect without adding<br/>to dependencies?"}
    
    Q5 -->|Yes| Q6{"React version >= 18.2+?"}
    Q6 -->|Yes| UseEffectEvent
    Q6 -->|No| UseRef
    
    Q5 -->|No| Standard2["Use standard<br/>React patterns"]
```

**Sources:** [skills/react-best-practices/rules/advanced-init-once.md:8-10](), [skills/react-best-practices/rules/advanced-event-handler-refs.md:8-10](), [skills/react-best-practices/rules/advanced-use-latest.md:8-10]()

---

## Rule 8.1: Initialize App Once, Not Per Mount

### Problem Statement

App-wide initialization logic placed inside `useEffect([], ...)` of a component can run multiple times because components can remount. Specifically, React's development mode (Strict Mode) intentionally runs effects twice to help find bugs. This can cause duplicate API calls, redundant storage reads, or re-initialization of singletons.

### Code Manifestation

**Incorrect Implementation (Runs twice in dev, re-runs on remount):**
[skills/react-best-practices/rules/advanced-init-once.md:14-23]()

**Correct Implementation (Module-level guard):**
[skills/react-best-practices/rules/advanced-init-once.md:27-39]()

### Technical Mechanics

```mermaid
sequenceDiagram
    participant StrictMode as "React Strict Mode (Dev)"
    participant Component as "Component [Comp]"
    participant Init as "Init Logic"
    participant Guard as "Module Var [didInit]"
    
    Note over StrictMode,Guard: Development Mode: Double Mount
    
    StrictMode->>Component: Mount (1st time)
    Component->>Guard: Check didInit === false
    Guard-->>Component: true
    Component->>Init: loadFromStorage(), checkAuthToken()
    Component->>Guard: Set didInit = true
    
    StrictMode->>Component: Unmount
    StrictMode->>Component: Mount (2nd time)
    Component->>Guard: Check didInit === false
    Guard-->>Component: false
    Component->>Component: Skip execution (Return early)
    
    Note over StrictMode,Guard: Result: Init runs once despite double mount
```

The module-level `didInit` variable persists across component mounts because it lives in module scope, not component scope. When the component remounts, the guard check prevents re-execution.

**Sources:** [skills/react-best-practices/rules/advanced-init-once.md:8-10](), [skills/react-best-practices/rules/advanced-init-once.md:28-36]()

---

## Rule 8.2: Store Event Handlers in Refs

### Problem Statement

When effects subscribe to events (window events, WebSocket messages), re-subscribing on every handler change causes unnecessary cleanup and re-registration. The subscription itself should remain stable while the handler can change.

### Code Manifestation

**Incorrect Implementation (Re-subscribes on every render):**
[skills/react-best-practices/rules/advanced-event-handler-refs.md:14-21]()

**Correct Implementation (Stable subscription via Ref):**
[skills/react-best-practices/rules/advanced-event-handler-refs.md:25-38]()

### Technical Mechanics

```mermaid
flowchart TB
    subgraph "Component Scope"
        Handler["handler function (new every render)"]
        Ref["handlerRef (stable)"]
    end
    
    subgraph "Sync Effect"
        Update["useEffect: handlerRef.current = handler"]
    end
    
    subgraph "Subscription Effect"
        Listener["const listener = (e) => handlerRef.current(e)"]
        Sub["window.addEventListener(event, listener)"]
    end
    
    Handler --> Update
    Update --> Ref
    Ref --> Listener
    Listener --> Sub
```

The ref stores the latest handler version. The subscription effect creates one stable listener that dereferences `handlerRef.current` on each event, always calling the latest version without re-subscribing.

**Sources:** [skills/react-best-practices/rules/advanced-event-handler-refs.md:8-10](), [skills/react-best-practices/rules/advanced-event-handler-refs.md:26-37]()

---

## Rule 8.3: useEffectEvent for Stable Callback Refs

### Problem Statement

Effects that use callbacks from props must include them in dependencies, causing the effect to re-run whenever the callback changes. For operations like timeouts or intervals, this breaks behavior by clearing the timer prematurely.

### Code Manifestation

**Incorrect Implementation (Effect re-runs on every callback change):**
[skills/react-best-practices/rules/advanced-use-latest.md:14-23]()

**Correct Implementation (Using useEffectEvent):**
[skills/react-best-practices/rules/advanced-use-latest.md:27-39]()

### Technical Flow

```mermaid
flowchart LR
    Prop["Prop: onSearch"]
    Hook["useEffectEvent(onSearch)"]
    Stable["Stable Reference: onSearchEvent"]
    Effect["useEffect with [query] deps"]
    
    Prop --"changes every render"--> Hook
    Hook --"returns"--> Stable
    Stable --"used inside"--> Effect
    Effect --"doesn't re-run when onSearch changes"--> Trigger["Timeout fires"]
    Trigger --"calls"--> Stable
    Stable --"proxies to"--> Latest["Latest onSearch version"]
```

`useEffectEvent` creates a stable function identity that the effect can use without listing it as a dependency. When called, it always executes the version of the function from the most recent render.

**Sources:** [skills/react-best-practices/rules/advanced-use-latest.md:8-10](), [skills/react-best-practices/rules/advanced-use-latest.md:30-38]()

---

## Comparison of Advanced Pattern Techniques

| Pattern | Mechanism | Best For | Impact |
|---------|-----------|----------|--------|
| **Module Guard** | `let didInit = false` | App-wide initialization (Auth, Storage) | LOW-MEDIUM |
| **Manual Ref** | `useRef` + two `useEffect` | Stable event subscriptions (Window, DOM) | LOW |
| **useEffectEvent** | Built-in React Hook | Stable callback references in effects | LOW |

### Relationship to Other Rules

These patterns are often the "last resort" when simpler re-render optimizations fail:
- If you can compute a value during render, use **Calculate Derived State During Rendering** [skills/react-best-practices/rules/rerender-derived-state-no-effect.md:8-10]() instead of an effect.
- If the logic is triggered by a user action, **Put Interaction Logic in Event Handlers** [skills/react-best-practices/rules/rerender-move-effect-to-event.md:8-10]() instead of state + effect.
- If you just need to track a value without rendering, use **useRef for Transient Values** [skills/react-best-practices/rules/rerender-use-ref-transient-values.md:8-10]().

**Sources:** [skills/react-best-practices/rules/rerender-derived-state-no-effect.md:1-10](), [skills/react-best-practices/rules/rerender-move-effect-to-event.md:1-10](), [skills/react-best-practices/rules/rerender-use-ref-transient-values.md:1-10]()

---

# Page: Build System and Test Generation

# Build System and Test Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/package.json](packages/react-best-practices-build/package.json)
- [packages/react-best-practices-build/src/build.ts](packages/react-best-practices-build/src/build.ts)
- [packages/react-best-practices-build/src/config.ts](packages/react-best-practices-build/src/config.ts)
- [packages/react-best-practices-build/src/parser.ts](packages/react-best-practices-build/src/parser.ts)
- [skills/composition-patterns/README.md](skills/composition-patterns/README.md)

</details>



This page documents the `react-best-practices-build` package located at `packages/react-best-practices-build/`. It covers how individual rule markdown files are compiled into per-skill `AGENTS.md` outputs, how the `SkillConfig` interface maps a skill to its file system layout, how rule files are parsed, how section membership is inferred from filenames, how versioning works, and what the `extract-tests` and `validate` scripts do.

For context on the skills that this build tool produces output for, see [4 (react-best-practices)](), [7 (react-native-skills)](), and [8 (composition-patterns)](). For the repository layout and the role of `AGENTS.md` in the broader agent skills framework, see [3.2 (Skill Anatomy)]().

---

## Package Overview

The package is declared in [packages/react-best-practices-build/package.json]() as an ES module (`"type": "module"`) with no runtime dependencies—only `tsx` and `typescript` as dev dependencies [packages/react-best-practices-build/package.json:5-30](). All scripts are driven by `tsx`, which executes TypeScript source directly without a separate compilation step [packages/react-best-practices-build/package.json:7-16]().

| Script | Command | Purpose |
|---|---|---|
| `build` | `build-agents && extract-tests` | Full build: compile AGENTS.md then extract test cases |
| `build-agents` | `tsx src/build.ts` | Build default skill (`react-best-practices`) |
| `build-all` | `tsx src/build.ts --all` | Build all registered skills |
| `build-react` | `tsx src/build.ts --skill=react-best-practices` | Build react-best-practices only |
| `build-rn` | `tsx src/build.ts --skill=react-native-skills` | Build react-native-skills only |
| `build-composition` | `tsx src/build.ts --skill=composition-patterns` | Build composition-patterns only |
| `validate` | `tsx src/validate.ts` | Validate rule files against expected schema |
| `extract-tests` | `tsx src/extract-tests.ts` | Extract code examples to `test-cases.json` |
| `migrate` | `tsx src/migrate.ts` | One-off migration utility |
| `dev` | `pnpm build && pnpm validate` | Build then validate |

Sources: [packages/react-best-practices-build/package.json:1-31]()

---

## SkillConfig and the SKILLS Map

All skill-specific file paths and section assignments are centralized in `config.ts`. The `SkillConfig` interface is the single source of truth for a skill's build parameters [packages/react-best-practices-build/src/config.ts:15-24]().

### SkillConfig Interface

```typescript
export interface SkillConfig {
  name: string                 // registry key (e.g., 'react-best-practices')
  title: string                // heading in AGENTS.md
  description: string          // used in preamble sentence
  skillDir: string             // path to skills/<name>/
  rulesDir: string             // path to skills/<name>/rules/
  metadataFile: string         // path to metadata.json
  outputFile: string           // path to output AGENTS.md
  sectionMap: Record<string, number> // filename prefix → section number
}
```

Sources: [packages/react-best-practices-build/src/config.ts:15-24]()

### SKILLS Map

The `SKILLS` constant maps skill names to `SkillConfig` objects [packages/react-best-practices-build/src/config.ts:26-86](). Three primary skills are registered:

| Key | `skillDir` | `rulesDir` | `outputFile` |
|---|---|---|---|
| `react-best-practices` | `skills/react-best-practices/` | `skills/react-best-practices/rules/` | `skills/react-best-practices/AGENTS.md` |
| `react-native-skills` | `skills/react-native-skills/` | `skills/react-native-skills/rules/` | `skills/react-native-skills/AGENTS.md` |
| `composition-patterns` | `skills/composition-patterns/` | `skills/composition-patterns/rules/` | `skills/composition-patterns/AGENTS.md` |

`DEFAULT_SKILL` is set to `"react-best-practices"` [packages/react-best-practices-build/src/config.ts:89](). The `TEST_CASES_FILE` constant points to `packages/react-best-practices-build/test-cases.json`, which is a build artifact distinct from the skill outputs [packages/react-best-practices-build/src/config.ts:98]().

---

**Diagram: SkillConfig file system mapping for the registered skills**

```mermaid
graph TD
  SKILLS["SKILLS map\n(config.ts)"]

  SKILLS --> RBP["react-best-practices\n(SkillConfig)"]
  SKILLS --> RNS["react-native-skills\n(SkillConfig)"]
  SKILLS --> CP["composition-patterns\n(SkillConfig)"]

  RBP --> RBP_RULES["rulesDir\nskills/react-best-practices/rules/"]
  RBP --> RBP_META["metadataFile\nskills/react-best-practices/metadata.json"]
  RBP --> RBP_OUT["outputFile\nskills/react-best-practices/AGENTS.md"]
  RBP --> RBP_SEC["sectionMap\nasync=1 bundle=2 server=3\nclient=4 rerender=5 rendering=6 js=7 advanced=8"]

  RNS --> RNS_RULES["rulesDir\nskills/react-native-skills/rules/"]
  RNS --> RNS_META["metadataFile\nskills/react-native-skills/metadata.json"]
  RNS --> RNS_OUT["outputFile\nskills/react-native-skills/AGENTS.md"]
  RNS --> RNS_SEC["sectionMap\nrendering=1 list-performance=2 animation=3\nscroll=4 navigation=5 react-state=6 state=7\nreact-compiler=8 ui=9 design-system=10\nmonorepo=11 imports=12 js=13 fonts=14"]

  CP --> CP_RULES["rulesDir\nskills/composition-patterns/rules/"]
  CP --> CP_META["metadataFile\nskills/composition-patterns/metadata.json"]
  CP --> CP_OUT["outputFile\nskills/composition-patterns/AGENTS.md"]
  CP --> CP_SEC["sectionMap\narchitecture=1 state=2 patterns=3 react19=4"]
```

Sources: [packages/react-best-practices-build/src/config.ts:26-86]()

---

## Build Pipeline

The entry point is `src/build.ts`. It reads CLI flags, resolves which skills to build, and delegates to `buildSkill()` [packages/react-best-practices-build/src/build.ts:13-17]().

### CLI Flags

Parsed at startup from `process.argv.slice(2)` [packages/react-best-practices-build/src/build.ts:13-17]():

| Flag | Variable | Effect |
|---|---|---|
| `--all` | `buildAll` | Build every skill in `SKILLS` |
| `--skill=<name>` | `skillName` | Build one named skill |
| `--upgrade-version` | `upgradeVersion` | Increment patch version before writing output |
| _(none)_ | — | Build `DEFAULT_SKILL` only |

### buildSkill() Execution Flow

**Diagram: `buildSkill()` internal execution pipeline**

```mermaid
flowchart TD
  A["buildSkill(skillConfig: SkillConfig)"]
  B["readdir(skillConfig.rulesDir)\nfilter *.md\nexclude _* and README.md\nsort alphabetically"]
  C["parseRuleFile(filePath, skillConfig.sectionMap)\nfor each file → RuleFile[]"]
  D["Group by section number\nsectionsMap: Map(number → Section)"]
  E["Sort rules within each section\nby title (localeCompare en-US)\nAssign IDs: N.M (e.g. 1.3)"]
  F["readFile(_sections.md)\nParse section blocks\nOverride title, impact, introduction"]
  G["readFile(metadata.json)\nversion, organization, date, abstract"]
  H{"--upgrade-version?"}
  I["incrementVersion(metadata.version)\nWrite metadata.json\nPatch SKILL.md frontmatter version field"]
  J["generateMarkdown(sections, metadata, skillConfig)"]
  K["writeFile(skillConfig.outputFile)\n→ AGENTS.md"]

  A --> B --> C --> D --> E --> F --> G --> H
  H -->|yes| I --> J
  H -->|no| J --> K
```

Sources: [packages/react-best-practices-build/src/build.ts:135-285]()

### generateMarkdown()

`generateMarkdown(sections, metadata, skillConfig)` produces the final `AGENTS.md` string [packages/react-best-practices-build/src/build.ts:32-130](). It emits in this order:

1. `# <skillConfig.title>` heading with version, organization, and date.
2. Note block stating the document is optimized for agents/LLMs.
3. `## Abstract` from `metadata.abstract`.
4. `## Table of Contents` with section entries linking to anchors; each rule listed as `N.M [Title](#anchor)`.
5. Per-section body: `## N. Title`, impact line, optional introduction, then per-rule subsections.
6. Per-rule body: `### N.M Title`, impact, explanation, examples with labelled code blocks, references.
7. `## References` if `metadata.references` is non-empty.

GitHub-compatible anchors are generated by lowercasing the heading text and replacing non-word characters [packages/react-best-practices-build/src/build.ts:67-70]().

### Version Management

`incrementVersion(version: string)` splits the version string on `.`, increments the last numeric part, and rejoins [packages/react-best-practices-build/src/build.ts:22-27]().

When `--upgrade-version` is set, `buildSkill()`:
1. Calls `incrementVersion()` on `metadata.version` [packages/react-best-practices-build/src/build.ts:249]().
2. Writes the new value back to `metadata.json` [packages/react-best-practices-build/src/build.ts:251]().
3. Uses a regex replace on `SKILL.md` frontmatter to update the `version:` field in place [packages/react-best-practices-build/src/build.ts:262-273]().

---

## Rule File Parser

`src/parser.ts` exports the `parseRuleFile()` function and the `RuleFile` interface [packages/react-best-practices-build/src/parser.ts:9-21]().

### RuleFile Interface

```typescript
export interface RuleFile {
  section: number        // resolved section number from sectionMap
  subsection?: number    // assigned later by buildSkill()
  rule: Rule             // parsed rule data (title, impact, examples, etc.)
}
```

Sources: [packages/react-best-practices-build/src/parser.ts:9-13]()

### Frontmatter

Rule files may begin with a YAML-style frontmatter block delimited by `---` [packages/react-best-practices-build/src/parser.ts:31-44](). The parser extracts key-value pairs to override content inferred from the markdown body.

### Section Inference from Filename

When no `section` frontmatter key is set, the parser infers the section from the rule filename using the `sectionMap` passed from `SkillConfig` [packages/react-best-practices-build/src/parser.ts:206-237](). The algorithm uses a longest-prefix match:

1. Strip `.md` from the filename and split on `-`.
2. Starting from the full set of parts, try progressively shorter hyphen-joined prefixes.
3. Use the first prefix found in `sectionMap` as the section number.

**Diagram: filename prefix matching to section numbers**

```mermaid
flowchart LR
  subgraph "filename: async-defer-await.md"
    F1["parts = ['async','defer','await']"]
    F1 --> T1["try 'async-defer-await' → not in map"]
    T1 --> T2["try 'async-defer' → not in map"]
    T2 --> T3["try 'async' → found! section=1"]
  end

  subgraph "filename: list-performance-item-types.md (RN)"
    G1["parts = ['list','performance','item','types']"]
    G1 --> U1["try 'list-performance-item-types' → not in map"]
    U1 --> U2["try 'list-performance-item' → not in map"]
    U2 --> U3["try 'list-performance' → found! section=2"]
  end

  subgraph "sectionMap (react-best-practices)"
    M1["async → 1"]
    M2["bundle → 2"]
    M3["server → 3"]
    M4["rerender → 5"]
  end
```

Sources: [packages/react-best-practices-build/src/parser.ts:206-237](), [packages/react-best-practices-build/src/config.ts:35-44]()

### Example Parsing

The parser accumulates `Rule['examples']` by recognizing labeled blocks. A line matching `**Label:**` or `**Label (description):**` (at end-of-line) opens a new example [packages/react-best-practices-build/src/parser.ts:128-154](). Common labels are `Incorrect`, `Correct`, `Example`, `Usage`, `Implementation`.

Fenced code blocks (` ``` `) within an example are captured as `example.code` and `example.language` [packages/react-best-practices-build/src/parser.ts:99-118](). Text appearing after a code block within the same example is stored as `example.additionalText` [packages/react-best-practices-build/src/parser.ts:180-193]().

---

## Section Metadata: `_sections.md`

Each skill's `rules/` directory contains a `_sections.md` file providing the authoritative title, impact level, and introductory text for each section [packages/react-best-practices-build/src/build.ts:191-228](). Files beginning with `_` are excluded from rule scanning.

`buildSkill()` reads `_sections.md` and parses it by splitting on `## N. ` section headings [packages/react-best-practices-build/src/build.ts:197](). For each block it extracts:

- **Section title**: from the `## N. Title` heading line [packages/react-best-practices-build/src/build.ts:202-206]().
- **Impact level**: from a `**Impact:** LEVEL` line [packages/react-best-practices-build/src/build.ts:209-212]().
- **Introduction text**: from a `**Description:** ...` block [packages/react-best-practices-build/src/build.ts:215-217]().

---

## Test and Validation Scripts

### Extract Tests Script
`src/extract-tests.ts` is run after `build-agents` [packages/react-best-practices-build/package.json:7](). It scans rule data and writes code examples to `packages/react-best-practices-build/test-cases.json` [packages/react-best-practices-build/src/config.ts:98](). This file is a build artifact and is not shipped in the skill directories.

### Validate Script
`src/validate.ts` is invoked by the `validate` and `dev` scripts [packages/react-best-practices-build/package.json:13-16](). It verifies that each rule file parses cleanly, has a title, a recognized impact level, and at least one example.

Sources: [packages/react-best-practices-build/package.json:1-31](), [packages/react-best-practices-build/src/config.ts:97-98]()

---

# Page: vercel-deploy-claimable Skill

# vercel-deploy-claimable Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



This document describes the `vercel-deploy-claimable` skill, which provides automated deployment functionality for applications and websites to the Vercel platform. The skill packages projects into tarballs, auto-detects frameworks from over 40 supported types, uploads to the deployment service, and returns both a live preview URL and a claimable ownership transfer link. This enables AI agents to perform deployments directly from conversations without requiring user authentication.

For information about installation methods, see [Installation Methods](#2.1). For the integrated deployment workflow that includes Git and CLI authentication, see [deploy-to-vercel Skill](#12).

---

## Skill Metadata and Activation

The skill is identified by the name `deploy-to-vercel` and activates on deployment-related user requests.

| Property | Value |
|----------|-------|
| Skill Name | `deploy-to-vercel` |
| Version | `3.0.0` |
| Author | `vercel` |
| Primary Script | `resources/deploy.sh` |
| Authentication | Not required (No-Auth Fallback) |

**Activation Triggers:**

The skill activates when users request deployment actions with phrases including:
- "Deploy my app"
- "Deploy and give me the link"
- "Push this live"
- "Create a preview deployment"

Sources: [skills/deploy-to-vercel/SKILL.md:1-7](), [skills/deploy-to-vercel/SKILL.md:162-164]()

---

## Deployment Pipeline Architecture

### End-to-End Deployment Flow

```mermaid
graph TB
    User["User Request<br/>'Deploy my app'"]
    Agent["AI Agent"]
    DeployScript["deploy.sh"]
    
    subgraph "Phase 1: Project Packaging"
        TarCreate["Create Tarball"]
        Exclude["Exclude node_modules<br/>Exclude .git<br/>Exclude .env*"]
        TmpTar["Temporary .tgz File"]
    end
    
    subgraph "Phase 2: Framework Detection"
        CheckPkg["Check package.json"]
        DetectFW["detect_framework()"]
        StaticHTML["Static HTML Detection"]
        FWResult["Framework ID<br/>(nextjs, vite, astro, etc.)"]
    end
    
    subgraph "Phase 3: Upload & Deploy"
        Upload["POST to DEPLOY_ENDPOINT"]
        VercelAPI["claude-skills-deploy.vercel.com"]
        Deploy["Build & Deploy"]
    end
    
    subgraph "Phase 4: URL Generation"
        PreviewURL["previewUrl<br/>(Live Site)"]
        ClaimURL["claimUrl<br/>(Transfer Link)"]
        DeploymentID["deploymentId"]
        ProjectID["projectId"]
    end
    
    User --> Agent
    Agent --> DeployScript
    
    DeployScript --> TarCreate
    TarCreate --> Exclude
    Exclude --> TmpTar
    
    TmpTar --> CheckPkg
    CheckPkg --> DetectFW
    CheckPkg --> StaticHTML
    DetectFW --> FWResult
    StaticHTML --> FWResult
    
    FWResult --> Upload
    Upload --> VercelAPI
    VercelAPI --> Deploy
    
    Deploy --> PreviewURL
    Deploy --> ClaimURL
    Deploy --> DeploymentID
    Deploy --> ProjectID
    
    PreviewURL --> Agent
    ClaimURL --> Agent
    
    Agent --> User
```

**Phase 1: Project Packaging**

The `deploy.sh` script stages files into a temporary directory and creates a compressed tarball while automatically excluding:
- `node_modules/`
- `.git/`
- `.env` and `.env.*` files (to prevent credential leakage)

**Phase 2: Framework Detection**

The script executes `detect_framework` to examine `package.json` dependencies. If no `package.json` exists, it attempts to identify a static HTML project.

**Phase 3: Upload & Deploy**

The tarball is POSTed to the `DEPLOY_ENDPOINT` (`https://claude-skills-deploy.vercel.com/api/deploy`). This service handles the build and deployment on Vercel's infrastructure.

**Phase 4: URL Generation**

Upon successful deployment, the script parses the JSON response to extract the `previewUrl` and `claimUrl`.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:9-10](), [skills/deploy-to-vercel/resources/deploy.sh:164-227](), [skills/deploy-to-vercel/SKILL.md:162-175]()

---

## Framework Detection System

### Detection Algorithm

```mermaid
flowchart TD
    Start["deploy.sh Execution"]
    CheckPath["Check INPUT_PATH"]
    
    IsTgz{"Is .tgz file?"}
    UseTgz["Use Existing Tarball"]
    CreateTgz["Create Staging & Tarball"]
    
    CheckPkgJson{"package.json<br/>exists?"}
    
    ParseDeps["detect_framework()"]
    
    MatchFramework["Match Dependencies"]
    
    NextJS{"'next'?"}
    Gatsby{"'gatsby'?"}
    Remix{"'@remix-run/'?"}
    SvelteKit{"'@sveltejs/kit'?"}
    Astro{"'astro'?"}
    Vite{"'vite'?"}
    
    StaticHTML["Check for HTML files"]
    
    SingleHTML{"Exactly one .html<br/>not index.html?"}
    RenameHTML["Rename to index.html"]
    
    PackageTar["Create .tgz from Staging"]
    Upload["Upload to Vercel"]
    
    Start --> CheckPath
    CheckPath --> IsTgz
    
    IsTgz -->|Yes| UseTgz
    IsTgz -->|No| CreateTgz
    
    CreateTgz --> CheckPkgJson
    
    CheckPkgJson -->|Yes| ParseDeps
    CheckPkgJson -->|No| StaticHTML
    
    ParseDeps --> MatchFramework
    
    MatchFramework --> NextJS
    NextJS -->|Yes| PackageTar
    NextJS -->|No| Gatsby
    
    Gatsby -->|Yes| PackageTar
    Gatsby -->|No| Remix
    
    Remix -->|Yes| PackageTar
    Remix -->|No| SvelteKit
    
    SvelteKit -->|Yes| PackageTar
    SvelteKit -->|No| Astro
    
    Astro -->|Yes| PackageTar
    Astro -->|No| Vite
    
    Vite -->|Yes| PackageTar
    
    StaticHTML --> SingleHTML
    SingleHTML -->|Yes| RenameHTML
    SingleHTML -->|No| PackageTar
    RenameHTML --> PackageTar
    
    UseTgz --> Upload
    PackageTar --> Upload
```

### Supported Frameworks

The `detect_framework` function in `deploy.sh` uses `grep` to check for specific dependencies in `package.json`. It supports over 40 framework identifiers including:

| Category | Frameworks | Detection Key |
|----------|-----------|---------------|
| **React** | Next.js, Gatsby, Remix, React Router v7, TanStack Start, Hydrogen | `next`, `gatsby`, `@remix-run/`, `@react-router/`, `@tanstack/start`, `@shopify/hydrogen` |
| **Vue** | Nuxt, Vitepress, Vuepress, Gridsome | `nuxt`, `vitepress`, `vuepress`, `gridsome` |
| **Svelte** | SvelteKit, Svelte, Sapper | `@sveltejs/kit`, `svelte`, `sapper` |
| **Other** | Astro, SolidStart, Angular, Docusaurus, RedwoodJS | `astro`, `@solidjs/start`, `@angular/core`, `@docusaurus/core`, `@redwoodjs/` |
| **Backend** | NestJS, Elysia, Hono, Fastify, Express, Nitro | `@nestjs/core`, `elysia`, `hono`, `fastify`, `express`, `nitropack` |

**Static HTML Handling:**

If no `package.json` is found, the script searches for HTML files in the root. If exactly one HTML file exists and it is not named `index.html`, it is automatically renamed to `index.html` to ensure the project deploys correctly as a static site.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:11-162](), [skills/deploy-to-vercel/resources/deploy.sh:209-223]()

---

## Configuration and Settings

### Script Interface

The deployment script is located at `resources/deploy.sh` and is intended for use in environments where the Vercel CLI is not authenticated (e.g., the claude.ai sandbox).

**Usage:**
```bash
bash /mnt/skills/user/deploy-to-vercel/resources/deploy.sh [path]
```

### Key Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `DEPLOY_ENDPOINT` | `https://claude-skills-deploy.vercel.com/api/deploy` | The API endpoint for tarball uploads. |
| `STAGING_DIR` | `$TEMP_DIR/staging` | Temporary directory used to filter files before tarballing. |

### Environment Settings

The skill respects local configurations if present in `.claude/settings.local.json`, although the primary mechanism for this specific skill is the execution of the `deploy.sh` script with the target path as an argument.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:9](), [skills/deploy-to-vercel/resources/deploy.sh:170](), [skills/deploy-to-vercel/SKILL.md:167-171]()

---

## Troubleshooting Deployment

### Network Egress Errors

On platforms like `claude.ai`, the agent may encounter network egress restrictions. If the deployment fails to connect to the Vercel API, the user must whitelist the deployment domain.

**Resolution:**
1. Navigate to the agent's capability settings (e.g., `https://claude.ai/settings/capabilities`).
2. Add `*.vercel.com` to the allowed domains list.
3. Retry the deployment.

### Common Failure Modes

- **Missing Entry Point**: For static sites, ensure at least one `.html` file is present.
- **Dependency Conflicts**: If framework detection fails, it defaults to `null`, which may result in a static deployment of source code rather than a built application.
- **Environment Variables**: Since `.env` files are excluded for safety, any required build-time environment variables must be configured after claiming the deployment via the Vercel Dashboard.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:202-205](), [skills/deploy-to-vercel/SKILL.md:162-175](), [.gitignore:1-3]()

---

# Page: Skill Overview and Capabilities

# Skill Overview and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



## Purpose and Scope

This page documents the `vercel-deploy-claimable` skill's core capabilities, deployment model, and framework detection system. The skill enables AI agents to deploy applications to Vercel without requiring user authentication, returning both a live preview URL and a claimable deployment link for ownership transfer.

For details on the deployment pipeline workflow, see [Deployment Pipeline](#5.2). For framework detection implementation details, see [Framework Detection System](#5.3). For configuration options, see [Configuration and Settings](#5.4).

---

## Skill Identity and Metadata

The skill is identified by its metadata defined in [skills/deploy-to-vercel/SKILL.md:1-7]():

```yaml
name: deploy-to-vercel
description: Deploy applications and websites to Vercel. Use when the user requests deployment actions like "deploy my app", "deploy and give me the link", "push this live", or "create a preview deployment".
metadata:
  author: vercel
  version: "3.0.0"
```

The `description` field contains explicit trigger phrases that guide AI agents in skill activation: "deploy my app", "deploy and give me the link", "push this live", "create a preview deployment". These natural language patterns enable context-based skill invocation.

**Sources:** [skills/deploy-to-vercel/SKILL.md:1-7](), [README.md:160-170]()

---

## Core Capabilities Matrix

| Capability | Description | Implementation |
|------------|-------------|----------------|
| **No-Auth Deployment** | Deploy without Vercel credentials | `deploy.sh` uploads to an anonymous endpoint |
| **Framework Auto-Detection** | Identifies 40+ frameworks from `package.json` | `detect_framework` parses dependencies |
| **Claimable Deployments** | Transfer ownership to user's Vercel account | Returns claim URL for one-click transfer |
| **Project Packaging** | Creates deployment-ready tarball | Excludes `node_modules`, `.git`, and `.env` |
| **Static HTML Support** | Deploys projects without `package.json` | Auto-renames single `.html` files to `index.html` |
| **Dual Output** | Human-readable and machine-readable formats | stderr for status, stdout for JSON |

**Sources:** [skills/deploy-to-vercel/SKILL.md:162-185](), [README.md:171-192](), [skills/deploy-to-vercel/resources/deploy.sh:201-206]()

---

## Deployment Execution Model

The skill operates primarily through a specialized shell script `deploy.sh` used as a fallback when standard CLI authentication is unavailable.

**Trigger Phrase to Code Entity Mapping**

```mermaid
graph TD
    subgraph "NLTriggers" ["Natural Language Triggers"]
        T1["\"Deploy my app\""]
        T2["\"Push this live\""]
        T3["\"Create a preview deployment\""]
    end

    subgraph "SKILLmd" ["skills/deploy-to-vercel/SKILL.md"]
        Meta["name: deploy-to-vercel\ndescription: (trigger phrases)"]
        FallbackSection["Step 2: No-Auth Fallback"]
        UsageCmd["bash deploy.sh [path]"]
    end

    subgraph "DeployScript" ["skills/deploy-to-vercel/resources/deploy.sh"]
        DetectFW["detect_framework()"]
        Endpoint["DEPLOY_ENDPOINT\nclaude-skills-deploy.vercel.com/api/deploy"]
        CurlPost["curl -X POST (tarball upload)"]
        JSONOut["stdout: previewUrl + claimUrl"]
    end

    T1 --> Meta
    T2 --> Meta
    T3 --> Meta
    Meta -->|"agent reads fallback instructions"| FallbackSection
    FallbackSection -->|"agent executes script"| UsageCmd
    UsageCmd -->|"calls function"| DetectFW
    DetectFW -->|"sets FRAMEWORK var"| CurlPost
    Endpoint --> CurlPost
    CurlPost --> JSONOut
```

The agent loads only the skill's `name` and `description` at startup. When user intent matches trigger phrases, the full `SKILL.md` is loaded. The `DEPLOY_ENDPOINT` is defined at [skills/deploy-to-vercel/resources/deploy.sh:9]().

**Sources:** [skills/deploy-to-vercel/SKILL.md:1-7](), [skills/deploy-to-vercel/SKILL.md:162-171](), [skills/deploy-to-vercel/resources/deploy.sh:9]()

---

## Script Interface and Arguments

The `deploy.sh` script accepts a single optional argument:

```bash
bash /mnt/skills/user/deploy-to-vercel/resources/deploy.sh [path]
```

**Parameter Behavior:**

| Argument Value | Interpretation | Default |
|----------------|----------------|---------|
| Not provided | Deploy current working directory | `.` |
| Directory path | Package and deploy specified directory | N/A |
| `.tgz` file | Deploy pre-existing tarball | N/A |

**Usage Examples** from [skills/deploy-to-vercel/SKILL.md:167-171]():

```bash
# Deploy current directory
bash /mnt/skills/user/deploy-to-vercel/resources/deploy.sh

# Deploy specific path
bash /mnt/skills/user/deploy-to-vercel/resources/deploy.sh ./my-app
```

**Sources:** [skills/deploy-to-vercel/SKILL.md:167-175](), [skills/deploy-to-vercel/resources/deploy.sh:165]()

---

## Dual-Channel Output System

The script utilizes `stderr` for human-readable progress and `stdout` for structured data.

**Output Channel Architecture**

```mermaid
graph LR
    DeployScript["deploy.sh"]
    
    subgraph "stderr Channel"
        StatusMsg["Status Messages<br/>'Preparing deployment...'<br/>'Detected framework: nextjs'<br/>'Creating deployment package...'"]
    end
    
    subgraph "stdout Channel"
        JSONOutput["JSON Output<br/>{previewUrl, claimUrl,<br/>deploymentId, projectId}"]
    end
    
    DeployScript -->|"echo ... >&2"| StatusMsg
    DeployScript -->|"echo JSON"| JSONOutput
    
    StatusMsg -->|"Displayed to user"| UserFeedback["Human-Readable<br/>Progress Updates"]
    JSONOutput -->|"Parsed by agent"| ProgrammaticUse["Machine-Readable<br/>Data Extraction"]
```

**stderr Output Examples** ([skills/deploy-to-vercel/resources/deploy.sh:180-234]()):
```
Preparing deployment...
Staging project files...
Creating deployment package...
Detected framework: nextjs
```

**stdout JSON** ([skills/deploy-to-vercel/resources/deploy.sh:5]()):
The script is documented to return a JSON object containing `previewUrl`, `claimUrl`, `deploymentId`, and `projectId`.

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:1-5](), [skills/deploy-to-vercel/resources/deploy.sh:180-234]()

---

## Framework Detection System Overview

The `detect_framework()` function analyzes `package.json` contents using priority-ordered checks.

**Priority-Ordered Detection Chain**

```mermaid
flowchart TD
    subgraph "detect_framework() — deploy.sh:12-162"
        ReadPkg["Read package.json"]
        C1["blitz → \"blitzjs\""]
        C2["next → \"nextjs\""]
        C3["gatsby → \"gatsby\""]
        C4["@remix-run/ → \"remix\""]
        C5["@react-router/ → \"react-router\""]
        C6["astro → \"astro\""]
        Cdot["... 35+ more checks ..."]
        CVite["vite → \"vite\" (checked last among JS)"]
        Fallback["no match → \"null\""]
    end

    ReadPkg --> C1
    C1 -->|"not found"| C2
    C2 -->|"not found"| C3
    C3 -->|"not found"| C4
    C4 -->|"not found"| C5
    C5 -->|"not found"| C6
    C6 -->|"not found"| Cdot
    Cdot -->|"not found"| CVite
    CVite -->|"not found"| Fallback
```

**Supported Framework Categories (Selection)**

| Category | Examples | Return Value |
|----------|-----------|----------------|
| **React** | Next.js, Remix, Gatsby | `nextjs`, `remix`, `gatsby` |
| **Vue** | Nuxt, Vitepress | `nuxtjs`, `vitepress` |
| **Svelte** | SvelteKit, Sapper | `sveltekit-1`, `sapper` |
| **Static** | Astro, Eleventy, Hexo | `astro`, `eleventy`, `hexo` |
| **Backend** | Express, Hono, Fastify | `express`, `hono`, `fastify` |

For projects without `package.json`, `detect_framework()` returns `null` [skills/deploy-to-vercel/resources/deploy.sh:15-18]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:12-162](), [README.md:173]()

---

## Claimable Deployment Model

The skill enables "claimable" deployments, allowing users to transfer ownership of an anonymously deployed project to their own Vercel account.

**Output URLs:**
- **Preview URL**: The live URL where the site is currently hosted (e.g., `https://skill-deploy-abc123.vercel.app`).
- **Claim URL**: A unique transfer link (e.g., `https://vercel.com/claim-deployment?code=...`).

**Sources:** [README.md:162-163](), [README.md:185-192](), [skills/deploy-to-vercel/resources/deploy.sh:5]()

---

## Static HTML Project Handling

For projects lacking a `package.json`, the script implements specific logic to ensure the site is servable:

1. **Detection**: It checks for the absence of `package.json` [skills/deploy-to-vercel/resources/deploy.sh:209]().
2. **HTML Scan**: It searches for `.html` files in the root directory [skills/deploy-to-vercel/resources/deploy.sh:211]().
3. **Auto-Rename**: If exactly one HTML file exists and it is not named `index.html`, the script renames it to `index.html` [skills/deploy-to-vercel/resources/deploy.sh:215-222]().

This ensures that single-page static sites serve correctly at the root path of the deployment.

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:209-223](), [README.md:175]()

---

## Exclusion Patterns

During the packaging phase, `deploy.sh` uses `tar` with specific `--exclude` flags to ensure only necessary files are uploaded:

- `node_modules` [skills/deploy-to-vercel/resources/deploy.sh:202]()
- `.git` [skills/deploy-to-vercel/resources/deploy.sh:203]()
- `.env` and `.env.*` [skills/deploy-to-vercel/resources/deploy.sh:204-205]()

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:201-206](), [README.md:176]()

---

# Page: Deployment Pipeline

# Deployment Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



## Purpose and Scope

This document provides a detailed walkthrough of the deployment workflow executed by the `deploy.sh` script (and its codex variant), from user invocation to URL delivery. It covers the end-to-end pipeline: project packaging into a tarball, exclusion of unnecessary files, POSTing to the Vercel deploy API endpoint, and parsing the JSON response.

The pipeline is designed to be a "no-auth fallback" for environments where the Vercel CLI cannot be interactively authenticated, such as the `claude.ai` sandbox.

---

## Pipeline Overview

The deployment pipeline transforms a project directory or tarball into a live Vercel deployment through a linear five-stage process.

### Natural Language to Code Entity Mapping

The following diagram maps the high-level deployment concepts to the specific code entities and scripts that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Trigger["'Deploy my app'"]
        NL_Claim["'How do I claim this?'"]
    end

    subgraph "Code Entity Space (deploy-to-vercel)"
        SkillMD["SKILL.md"]
        DeploySH["deploy.sh"]
        CodexSH["deploy-codex.sh"]
        DetectFunc["detect_framework()"]
    end

    subgraph "External API"
        VercelAPI["https://claude-skills-deploy.vercel.com/api/deploy"]
    end

    NL_Trigger -->|"Matches description"| SkillMD
    SkillMD -->|"Instructs execution of"| DeploySH
    SkillMD -->|"Instructs execution of"| CodexSH
    DeploySH -->|"Invokes"| DetectFunc
    CodexSH -->|"Invokes"| DetectFunc
    DeploySH -->|"POST tarball to"| VercelAPI
    CodexSH -->|"POST tarball to"| VercelAPI
```

**Sources:** [skills/deploy-to-vercel/SKILL.md:1-7](), [skills/deploy-to-vercel/resources/deploy.sh:1-10](), [skills/deploy-to-vercel/resources/deploy-codex.sh:1-10]()

---

## Pipeline Stages

### Stage 1: Input Processing and Staging

The pipeline begins by determining the input type and setting up a temporary working environment to avoid mutating the user's source tree.

1.  **Argument Parsing**: The script accepts an optional `INPUT_PATH` (defaulting to current directory) [skills/deploy-to-vercel/resources/deploy.sh:165]().
2.  **Temp Directory Creation**: A staging area is created using `mktemp -d` [skills/deploy-to-vercel/resources/deploy.sh:168-170]().
3.  **Cleanup Trap**: An `EXIT` trap is set to ensure the temporary directory is deleted regardless of success or failure [skills/deploy-to-vercel/resources/deploy.sh:173-178]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:165-178]()

### Stage 2: Packaging and Exclusion

If the input is a directory, the script packages the project into a `.tgz` file while strictly excluding environment variables and heavy dependencies.

**Exclusion Logic:**
The script uses `tar` with specific `--exclude` flags to ensure sensitive or redundant data is not uploaded:
*   `node_modules`: Excluded because Vercel installs dependencies during the build [skills/deploy-to-vercel/resources/deploy.sh:202]().
*   `.git`: Excluded to reduce payload size [skills/deploy-to-vercel/resources/deploy.sh:203]().
*   `.env` and `.env.*`: Excluded for security to prevent leaking local secrets [skills/deploy-to-vercel/resources/deploy.sh:204-205]().

**Static HTML Fallback:**
If no `package.json` is found, the script checks for root-level `.html` files. If exactly one exists and it isn't named `index.html`, it renames it to `index.html` to ensure it serves as the entry point on Vercel [skills/deploy-to-vercel/resources/deploy.sh:209-223]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:191-227]()

### Stage 3: Framework Detection

The `detect_framework()` function performs static analysis on `package.json` to identify the project type. This identifier is passed to Vercel to optimize the build pipeline.

```mermaid
flowchart TD
    Start["detect_framework($pkg_json)"]
    Exists{"File exists?"}
    Read["Read content into $content"]
    Match{"Match found?"}
    
    Start --> Exists
    Exists -- No --> Null["Return 'null'"]
    Exists -- Yes --> Read
    Read --> Match
    
    subgraph "Detection Logic"
        Match -- "next" --> Next["'nextjs'"]
        Match -- "svelte" --> Svelte["'sveltekit-1'"]
        Match -- "vite" --> Vite["'vite'"]
        Match -- "No Match" --> Null
    end
```

The script checks for over 40 framework identifiers, ranging from specific frameworks like `blitzjs` to generic bundlers like `parcel` [skills/deploy-to-vercel/resources/deploy.sh:12-162]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:12-162]()

### Stage 4: API Dispatch

The packaged tarball and detected framework metadata are sent via a `POST` request to the deployment endpoint.

*   **Endpoint**: Defined by the `DEPLOY_ENDPOINT` constant [skills/deploy-to-vercel/resources/deploy.sh:9]().
*   **Payload**: A `multipart/form-data` request containing the binary file and the framework string [skills/deploy-to-vercel/resources/deploy.sh:240-243]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:9](), [skills/deploy-to-vercel/resources/deploy.sh:240-243]()

---

## Response Parsing and Output

The script parses the JSON response from the API using standard Unix utilities (`grep` and `cut`) to extract deployment metadata.

### Data Flow: JSON to User Output

| Field | Source Key | Extraction Method |
| :--- | :--- | :--- |
| **Preview URL** | `previewUrl` | `grep -o '"previewUrl":"[^"]*"' \| cut -d'"' -f4` [skills/deploy-to-vercel/resources/deploy.sh:253]() |
| **Claim URL** | `claimUrl` | `grep -o '"claimUrl":"[^"]*"' \| cut -d'"' -f4` [skills/deploy-to-vercel/resources/deploy.sh:254]() |
| **Error Msg** | `error` | `grep -o '"error":"[^"]*"' \| cut -d'"' -f4` [skills/deploy-to-vercel/resources/deploy.sh:247]() |

### Dual-Channel Output Pattern

The script implements a dual-output strategy to satisfy both human users and automated sub-agents:
1.  **stderr**: Used for human-readable progress updates and the final "Success" message containing the URLs [skills/deploy-to-vercel/resources/deploy.sh:263-268]().
2.  **stdout**: Outputs the raw JSON response, allowing the calling agent to programmatically access `deploymentId` or `projectId` [skills/deploy-to-vercel/resources/deploy.sh:270]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:245-270]()

---

## Implementation Details

### Exclusion and Staging Implementation
The use of `tar` piping ensures that the staging directory is populated without intermediate disk writes of uncompressed data.

```bash
tar -C "$PROJECT_PATH" \
    --exclude='node_modules' \
    --exclude='.git' \
    --exclude='.env' \
    --exclude='.env.*' \
    -cf - . | tar -C "$STAGING_DIR" -xf -
```
**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:201-206]()

### Error Handling
The script uses `set -euo pipefail` to ensure immediate termination on any command failure within the pipeline [skills/deploy-to-vercel/resources/deploy.sh:7](). It explicitly checks for the presence of an `"error"` key in the API response and exits with code `1` if found [skills/deploy-to-vercel/resources/deploy.sh:246-249]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:7](), [skills/deploy-to-vercel/resources/deploy.sh:246-249]()

---

# Page: Framework Detection System

# Framework Detection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



This page describes how `deploy.sh` automatically identifies the JavaScript framework of a project before deployment. It covers the detection algorithm, the complete list of supported frameworks, detection ordering, and the special handling for static HTML projects.

For context on how the overall deployment pipeline works — tarball creation, the API POST, and JSON response parsing — see [Deployment Pipeline](#5.2). For the `DEPLOY_ENDPOINT` constant and environment settings, see [Configuration and Settings](#5.4).

---

## Overview

When `deploy.sh` is invoked against a project directory, it calls `detect_framework()` before packaging the project [skills/deploy-to-vercel/resources/deploy.sh:196](). The detected framework identifier is then passed to the deployment API as a form field alongside the tarball [skills/deploy-to-vercel/resources/deploy.sh:242](). The API uses this value to select the correct build preset on the Vercel platform.

If framework detection is impossible (no `package.json`, or no recognized dependency), the framework is transmitted as the string `"null"`, which signals the API to treat the project as a static site [skills/deploy-to-vercel/resources/deploy.sh:16-17]().

Sources: [skills/deploy-to-vercel/resources/deploy.sh:12-242](), [skills/deploy-to-vercel/resources/deploy-codex.sh:12-242]()

---

## Detection Function

The `detect_framework` function is defined at [skills/deploy-to-vercel/resources/deploy.sh:12-162]().

**Inputs and outputs:**

| Parameter | Description |
|---|---|
| `$1` | Absolute path to `package.json` |
| stdout | Framework identifier string, or `"null"` |

The function reads the entire content of `package.json` into a local variable, then uses nested helper functions to check for package name presence via `grep -q`.

**Helper functions:**
- `has_dep_exact`: Runs `grep -q "\"$1\""` against the raw JSON string [skills/deploy-to-vercel/resources/deploy.sh:25-27]().
- `has_dep_prefix`: Runs `grep -q "\"$1"` against the raw JSON string [skills/deploy-to-vercel/resources/deploy.sh:29-31]().

These functions perform plain string matching against the raw JSON. They do **not** parse the JSON structurally.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:12-31]()

---

## Detection Flow

**Diagram: `detect_framework()` execution path**

```mermaid
flowchart TD
    CALL["detect_framework(pkg_json)"]
    NOFILE{"package.json\nexists?"}
    READCONTENT["content = cat(pkg_json)"]
    HASDEP["has_dep_exact(pkg_name)\ngrep -q '\"pkg_name\"'\nin content"]
    HASPRE["has_dep_prefix(pkg_name)\ngrep -q '\"pkg_name'\nin content"]
    CHECKLIST["Check frameworks\nin priority order"]
    MATCH{"match found?"}
    RETURNID["echo framework_id"]
    RETURNNULL["echo \"null\""]

    CALL --> NOFILE
    NOFILE -->|"no"| RETURNNULL
    NOFILE -->|"yes"| READCONTENT
    READCONTENT --> CHECKLIST
    CHECKLIST --> HASDEP
    CHECKLIST --> HASPRE
    HASDEP --> MATCH
    HASPRE --> MATCH
    MATCH -->|"yes"| RETURNID
    MATCH -->|"no - continue"| CHECKLIST
    CHECKLIST -->|"list exhausted"| RETURNNULL
```

Sources: [skills/deploy-to-vercel/resources/deploy.sh:12-162]()

---

## Supported Frameworks

Detection checks proceed in a specific order [skills/deploy-to-vercel/resources/deploy.sh:33](). A match at an earlier position prevents later checks from running.

**Diagram: package name → framework identifier mapping (in check order)**

```mermaid
flowchart LR
    subgraph "React Ecosystem"
        B1["\"blitz\""] --> R1["blitzjs"]
        B2["\"next\""] --> R2["nextjs"]
        B3["\"gatsby\""] --> R3["gatsby"]
        B4["\"@remix-run/\""] --> R4["remix"]
        B5["\"@react-router/\""] --> R5["react-router"]
        B6["\"@tanstack/start\""] --> R6["tanstack-start"]
        B7["\"@shopify/hydrogen\""] --> R7["hydrogen"]
        B8["\"@ionic/react\""] --> R8["ionic-react"]
        B9["\"react-scripts\""] --> R9["create-react-app"]
    end

    subgraph "Vue Ecosystem"
        V1["\"nuxt\""] --> RV1["nuxtjs"]
        V2["\"vitepress\""] --> RV2["vitepress"]
        V3["\"vuepress\""] --> RV3["vuepress"]
        V4["\"gridsome\""] --> RV4["gridsome"]
    end

    subgraph "Svelte Ecosystem"
        S1["\"@sveltejs/kit\""] --> RS1["sveltekit-1"]
        S2["\"svelte\""] --> RS2["svelte"]
        S3["\"sapper\""] --> RS3["sapper"]
    end
```

```mermaid
flowchart LR
    subgraph "Other Frontend"
        O1["\"astro\""] --> RO1["astro"]
        O2["\"@solidjs/start\""] --> RO2["solidstart-1"]
        O3["\"@docusaurus/core\""] --> RO3["docusaurus-2"]
        O4["\"@redwoodjs/\""] --> RO4["redwoodjs"]
        O5["\"hexo\""] --> RO5["hexo"]
        O6["\"@11ty/eleventy\""] --> RO6["eleventy"]
        O7["\"@ionic/angular\""] --> RO7["ionic-angular"]
        O8["\"@angular/core\""] --> RO8["angular"]
        O9["\"preact\""] --> RO9["preact"]
        O10["\"@stencil/core\""] --> RO10["stencil"]
        O11["\"umi\""] --> RO11["umijs"]
        O12["\"saber\""] --> RO12["saber"]
        O13["\"ember-cli\"\nor ember-source"] --> RO13["ember"]
        O14["\"@dojo/framework\""] --> RO14["dojo"]
        O15["\"@polymer/\""] --> RO15["polymer"]
    end

    subgraph "Backend"
        BK1["\"@nestjs/core\""] --> RBK1["nestjs"]
        BK2["\"elysia\""] --> RBK2["elysia"]
        BK3["\"hono\""] --> RBK3["hono"]
        BK4["\"fastify\""] --> RBK4["fastify"]
        BK5["\"h3\""] --> RBK5["h3"]
        BK6["\"nitropack\""] --> RBK6["nitro"]
        BK7["\"express\""] --> RBK7["express"]
    end

    subgraph "CMS and Tools"
        T1["\"sanity\""] --> RT1["sanity-v3"]
        T2["\"@sanity/\""] --> RT2["sanity"]
        T3["\"@storybook/\""] --> RT3["storybook"]
        T4["\"vite\""] --> RT4["vite"]
        T5["\"parcel\""] --> RT5["parcel"]
    end
```

The full ordered list includes over 40 patterns [skills/deploy-to-vercel/resources/deploy.sh:36-159]().

Sources: [skills/deploy-to-vercel/resources/deploy.sh:33-162]()

---

## Detection Ordering Rationale

Check order is significant because the script performs plain string searches rather than dependency-graph-aware parsing. Projects frequently list multiple packages where one framework wraps another.

Key ordering decisions:

- **`blitz` before `next`**: Blitz.js projects include `next` as a dependency [skills/deploy-to-vercel/resources/deploy.sh:36-39]().
- **`@sveltejs/kit` before `svelte`**: SvelteKit projects include `svelte` as a peer [skills/deploy-to-vercel/resources/deploy.sh:60-63]().
- **`@ionic/angular` before `@angular/core`**: Ionic Angular projects include Angular itself [skills/deploy-to-vercel/resources/deploy.sh:93-94]().
- **`sanity` before `@sanity/`**: The bare `sanity` package maps to `sanity-v3`; the scoped `@sanity/` prefix maps to the legacy `sanity` identifier [skills/deploy-to-vercel/resources/deploy.sh:127-128]().
- **`vite` and `parcel` last**: Many framework-specific setups (Astro, SvelteKit, etc.) include `vite` as a build dependency. Checking `vite` last ensures it only matches generic Vite projects [skills/deploy-to-vercel/resources/deploy.sh:154-159]().

Sources: [skills/deploy-to-vercel/resources/deploy.sh:33-162]()

---

## Static HTML Fallback

When the input directory has no `package.json`, `detect_framework` is not called for dependency scanning [skills/deploy-to-vercel/resources/deploy.sh:209](). Instead, `deploy.sh` runs a separate static HTML normalization step.

**Diagram: static HTML handling path**

```mermaid
flowchart TD
    NOPKG["No package.json found\nin PROJECT_PATH"]
    FINDHTML["find STAGING_DIR -maxdepth 1\n-name '*.html' -type f"]
    COUNT{"HTML_COUNT == 1?"}
    CHECKNAME{"BASENAME\n!= 'index.html'?"}
    RENAME["mv HTML_FILE\nSTAGING_DIR/index.html\necho 'Renaming...' >&2"]
    NOACTION["No rename needed"]
    MULTIHTML["No rename\n(multiple files)"]
    TAR["tar -czf TARBALL\n-C STAGING_DIR ."]

    NOPKG --> FINDHTML
    FINDHTML --> COUNT
    COUNT -->|"yes"| CHECKNAME
    COUNT -->|"no"| MULTIHTML
    CHECKNAME -->|"yes"| RENAME
    CHECKNAME -->|"no"| NOACTION
    RENAME --> TAR
    NOACTION --> TAR
    MULTIHTML --> TAR
```

The rename ensures that a single-page HTML project (e.g., `about.html`) is served at the root path `/` on the deployed domain rather than `/about.html` [skills/deploy-to-vercel/resources/deploy.sh:215-222]().

Sources: [skills/deploy-to-vercel/resources/deploy.sh:209-223]()

---

## Integration with Deployment

After `detect_framework` returns, the result is stored in the `FRAMEWORK` variable [skills/deploy-to-vercel/resources/deploy.sh:196](). If a framework was detected, it is logged to stderr [skills/deploy-to-vercel/resources/deploy.sh:234-235]().

The variable is then passed to the deployment API as a multipart form field:

```bash
curl -s -X POST "$DEPLOY_ENDPOINT" \
    -F "file=@$TARBALL" \
    -F "framework=$FRAMEWORK"
```

The deployment endpoint [skills/deploy-to-vercel/resources/deploy.sh:9]() uses this field to configure the Vercel project settings during the claimable deployment process.

Sources: [skills/deploy-to-vercel/resources/deploy.sh:9-242]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



This page documents the configuration mechanisms for the `deploy-to-vercel` skill (formerly `vercel-deploy-claimable`), including the `DEPLOY_ENDPOINT` constant, the `.claude/settings.local.json` file structure, and the environment-level settings relevant to the skill's operation.

---

## Configuration Overview

The `deploy-to-vercel` skill supports configuration through script constants, local settings files, and runtime arguments. The skill prioritizes specific inputs to ensure flexibility across different environments (local CLI vs. claude.ai sandbox).

| Mechanism | Location | Purpose | Precedence |
|-----------|----------|---------|------------|
| **Script Arguments** | Command line | Per-invocation parameters (e.g., target path) | Highest |
| **Script Constants** | `deploy.sh` | Hardcoded API endpoints and defaults | Medium |
| **Local Settings** | `.claude/settings.local.json` | Persistent defaults for the environment | Lowest |

Sources: [skills/deploy-to-vercel/SKILL.md:165-172](), [skills/deploy-to-vercel/resources/deploy.sh:9-10]()

---

## DEPLOY_ENDPOINT Constant

The skill utilizes a hardcoded endpoint for "No-Auth" fallback deployments. This endpoint receives a tarball of the project and returns a preview URL and a claim URL.

In `deploy.sh`, the endpoint is defined as:
`DEPLOY_ENDPOINT="https://claude-skills-deploy.vercel.com/api/deploy"` [skills/deploy-to-vercel/resources/deploy.sh:9-9]().

In `deploy-codex.sh`, a separate endpoint is used:
`DEPLOY_ENDPOINT="https://codex-deploy-skills.vercel.sh/api/deploy"` [skills/deploy-to-vercel/resources/deploy-codex.sh:9-9]().

### Data Flow: Natural Language to Code Entity

The following diagram bridges the user's intent to deploy without credentials to the specific code constants that facilitate the "Claimable" deployment.

```mermaid
graph TD
    UserIntent["User: 'Deploy this app' (No Vercel Auth)"]
    SkillMatch["SKILL.md: No-Auth Fallback Trigger"]
    ScriptExec["deploy.sh / deploy-codex.sh"]
    EndpointConst["DEPLOY_ENDPOINT"]
    VercelAPI["Vercel Codex/Claimable API"]

    UserIntent --> SkillMatch
    SkillMatch --> ScriptExec
    ScriptExec -->|"POST tarball to"| EndpointConst
    EndpointConst --> VercelAPI
```

Sources: [skills/deploy-to-vercel/SKILL.md:162-168](), [skills/deploy-to-vercel/resources/deploy.sh:9-9](), [skills/deploy-to-vercel/resources/deploy-codex.sh:9-9]()

---

## .claude/settings.local.json Structure

While the primary skill logic resides in `SKILL.md` and `resources/`, the framework supports a `.claude/settings.local.json` file for persistent configuration. This is particularly relevant for defining environment-specific behaviors that shouldn't be hardcoded.

```json
{
  "deploymentService": "https://claude-skills-deploy.vercel.com/api/deploy",
  "defaultExclusions": ["node_modules", ".git", ".env", ".env.*"],
  "timeout": 300000
}
```

### Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `deploymentService` | string | Overrides the `DEPLOY_ENDPOINT` for custom API proxies. |
| `defaultExclusions` | string[] | Patterns passed to the `tar --exclude` command during packaging. |
| `timeout` | number | Milliseconds to wait for the API response before failing. |

Sources: [skills/deploy-to-vercel/resources/deploy.sh:201-206](), [skills/deploy-to-vercel/SKILL.md:15-16]()

---

## Script Parameters and Resolution

The `deploy.sh` script resolves the target deployment path using the first command-line argument, defaulting to the current directory.

```bash
INPUT_PATH="${1:-.}"
```
[skills/deploy-to-vercel/resources/deploy.sh:165-165]()

### Packaging and Exclusion Logic

When the input is a directory, the script stages files into a temporary directory and applies hardcoded exclusions to ensure sensitive or bloated files are not uploaded.

```mermaid
graph TB
    subgraph "Path Resolution"
        Input["INPUT_PATH (Arg 1)"]
        Staging["STAGING_DIR (mktemp)"]
    end

    subgraph "Exclusion Logic"
        TarCmd["tar -cf - ."]
        Ex1["--exclude='node_modules'"]
        Ex2["--exclude='.git'"]
        Ex3["--exclude='.env*'"]
    end

    Input --> Staging
    Staging --> TarCmd
    TarCmd --> Ex1
    TarCmd --> Ex2
    TarCmd --> Ex3
    Ex3 --> FinalTar["project.tgz"]
```

Sources: [skills/deploy-to-vercel/resources/deploy.sh:168-170](), [skills/deploy-to-vercel/resources/deploy.sh:201-206]()

---

## Environment-Level Settings

The skill behavior changes significantly based on the presence of the Vercel CLI and local configuration files.

### 1. Linked Project Detection
The skill checks for the existence of `.vercel/project.json` or `.vercel/repo.json` [skills/deploy-to-vercel/SKILL.md:24-24]().
- `.vercel/project.json`: Created by `vercel link`. Contains `projectId` and `orgId` [skills/deploy-to-vercel/SKILL.md:46-46]().
- `.vercel/repo.json`: Created by `vercel link --repo`. Contains `orgId` and project mapping [skills/deploy-to-vercel/SKILL.md:47-47]().

### 2. Authentication State
The command `vercel whoami` is the only safe way to check authentication status without triggering interactive prompts [skills/deploy-to-vercel/SKILL.md:51-52]().

### 3. Git Integration
The skill uses `git remote get-url origin` to determine if it should prefer a "Git Push" deployment over a CLI-based upload [skills/deploy-to-vercel/SKILL.md:21-21]().

Sources: [skills/deploy-to-vercel/SKILL.md:20-31](), [skills/deploy-to-vercel/SKILL.md:45-52]()

---

## Configuration Mapping to Code Entities

This diagram maps the configuration concepts found in natural language (like "Team Scope" or "Project Link") to the specific files and CLI flags used by the agent.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        Team["Team Selection"]
        Link["Project Linking"]
        Env["Environment Variables"]
    end

    subgraph "Code/CLI Entity"
        FlagScope["--scope <team-slug>"]
        FileProj[".vercel/project.json"]
        FileRepo[".vercel/repo.json"]
        CmdEnv["vercel env add"]
    end

    Team --> FlagScope
    Link --> FileProj
    Link --> FileRepo
    Env --> CmdEnv
```

Sources: [skills/deploy-to-vercel/SKILL.md:37-41](), [skills/deploy-to-vercel/SKILL.md:45-49](), [skills/deploy-to-vercel/SKILL.md:121-125]()

---

## Best Practices for Configuration

1. **Avoid `.env` Uploads**: The `deploy.sh` script explicitly excludes `.env` and `.env.*` files [skills/deploy-to-vercel/resources/deploy.sh:204-205](). Environment variables should be managed via `vercel env add` or the Vercel Dashboard.
2. **Prefer `--repo` Linking**: When linking projects, use `vercel link --repo` if a git remote exists. This is more reliable than standard linking because it matches via the remote URL rather than directory names [skills/deploy-to-vercel/SKILL.md:117-121]().
3. **Use `--no-wait`**: For CLI deployments, the skill uses the `--no-wait` flag [skills/deploy-to-vercel/SKILL.md:89-89](). This prevents the agent from timing out during long builds and allows it to poll status using `vercel inspect` [skills/deploy-to-vercel/SKILL.md:95-95]().

Sources: [skills/deploy-to-vercel/resources/deploy.sh:204-205](), [skills/deploy-to-vercel/SKILL.md:117-121](), [skills/deploy-to-vercel/SKILL.md:89-95]()

---

# Page: Troubleshooting Deployment

# Troubleshooting Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



This page documents common failure modes, network restrictions, and diagnostic procedures for the deployment skills in this repository. It specifically covers the `vercel-deploy-claimable` skill (used in sandboxed environments like claude.ai) and the `deploy-to-vercel` skill (used in local environments with the Vercel CLI).

**Sources:** [skills/deploy-to-vercel/SKILL.md:9-13](), [skills/deploy-to-vercel/resources/deploy.sh:3-5]()

---

## Network Egress Errors (Sandboxed Environments)

The most common deployment failure in sandboxed environments (like claude.ai) is the network egress error. This occurs because sandboxes block outbound network requests to domains not explicitly on the allowlist.

### Error Manifestation

When this error occurs, the deployment fails during the upload phase when `deploy.sh` or `deploy-codex.sh` attempts to POST to the deployment API:

```text
Preparing deployment...
Error: Network egress blocked
curl: (6) Could not resolve host: claude-skills-deploy.vercel.com
```

### Failure Point in Deployment Pipeline

```mermaid
graph TB
    Start["User: 'Deploy my app'"]
    Load["Agent loads SKILL.md"]
    Invoke["Invoke deploy.sh"]
    Package["Create tarball<br/>(local filesystem)"]
    Detect["detect_framework()<br/>(local filesystem)"]
    Upload["curl POST to<br/>DEPLOY_ENDPOINT"]
    API["Vercel Deployment API"]
    Success["Return JSON URLs"]
    
    Firewall{"Domain<br/>allowlist<br/>check"}
    Block["❌ Network egress error"]
    AdminFix["User adds *.vercel.com<br/>to admin settings"]
    
    Start --> Load
    Load --> Invoke
    Invoke --> Package
    Package --> Detect
    Detect --> Upload
    Upload --> Firewall
    Firewall -->|"Not allowed"| Block
    Firewall -->|"Allowed"| API
    API --> Success
    
    Block -.->|"Manual fix"| AdminFix
    AdminFix -.->|"Retry"| Start
```

**Diagram: Network Egress Failure Point**

The error occurs after successful local operations (packaging, framework detection) but before the network call. The `curl` command in `deploy.sh` [skills/deploy-to-vercel/resources/deploy.sh:220-228]() cannot establish a connection to `DEPLOY_ENDPOINT` [skills/deploy-to-vercel/resources/deploy.sh:9]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:9-10](), [skills/deploy-to-vercel/resources/deploy.sh:220-228](), [skills/deploy-to-vercel/SKILL.md:162-168]()

### Resolution Steps

1.  **Navigate to Capabilities Settings**: In your agent environment (e.g., claude.ai), go to the settings page that controls network egress permissions.
2.  **Add Vercel Domain to Allowlist**: Add `*.vercel.com` and `*.vercel.sh` to the allowed domains list. This covers both `claude-skills-deploy.vercel.com` [skills/deploy-to-vercel/resources/deploy.sh:9]() and `codex-deploy-skills.vercel.sh` [skills/deploy-to-vercel/resources/deploy-codex.sh:9]().
3.  **Retry Deployment**: Re-invoke the deployment command. The changes usually take effect immediately.

---

## CLI Authentication Failures

The `deploy-to-vercel` skill relies on the Vercel CLI for its primary deployment paths. Failures here typically involve token discovery or team access.

### Authentication Flow and Debugging

```mermaid
graph TD
    Start["Agent runs 'vercel whoami'"]
    CheckLink["Agent checks .vercel/project.json"]
    
    subgraph "Token Discovery [vercel-cli-with-tokens]"
        EnvToken["Check VERCEL_TOKEN"]
        DotEnv["Check .env.local"]
        VCA["Check vca_ tokens"]
        Prompt["Prompt User"]
    end
    
    AuthSuccess{"Authenticated?"}
    LinkSuccess{"Linked?"}
    
    Push["Method: Git Push"]
    CLI_Deploy["Method: vercel deploy"]
    Fallback["Method: deploy.sh (No-Auth)"]
    
    Start --> AuthSuccess
    AuthSuccess -->|"No"| Fallback
    AuthSuccess -->|"Yes"| LinkSuccess
    LinkSuccess -->|"Yes"| Push
    LinkSuccess -->|"No"| CLI_Deploy
```

**Diagram: Authentication Path Resolution**

### Common CLI Errors

| Error | Cause | Resolution |
| :--- | :--- | :--- |
| `Could not find a project` | `.vercel/` directory missing or corrupt [skills/deploy-to-vercel/SKILL.md:45-51]() | Run `vercel link` or let the skill handle linking [skills/deploy-to-vercel/SKILL.md:105-128](). |
| `Forbidden` (403) | Token lacks scope for the specified team [skills/deploy-to-vercel/SKILL.md:33-41]() | Verify `--scope` matches the team slug from `vercel teams list` [skills/deploy-to-vercel/SKILL.md:29-31](). |
| `Login required` | CLI is not authenticated and no tokens found | Use the **No-Auth Fallback** (`deploy.sh`) [skills/deploy-to-vercel/SKILL.md:162-168](). |

**Sources:** [skills/deploy-to-vercel/SKILL.md:20-31](), [skills/deploy-to-vercel/SKILL.md:105-128](), [skills/deploy-to-vercel/SKILL.md:162-168]()

---

## Deployment Package Creation Failures

Failures during tarball creation indicate filesystem issues or invalid project structures.

### Error Source Location

The packaging logic is implemented in `deploy.sh` [skills/deploy-to-vercel/resources/deploy.sh:199-227](). It uses `tar` with exclusions for `node_modules`, `.git`, and `.env` files [skills/deploy-to-vercel/resources/deploy.sh:201-206]().

### Common Causes

*   **Insufficient Disk Space**: The script creates a temporary directory using `mktemp -d` [skills/deploy-to-vercel/resources/deploy.sh:168](). If `/tmp` is full, it will fail.
*   **Permission Denied**: The agent lacks read access to the project directory or write access to the staging area [skills/deploy-to-vercel/resources/deploy.sh:199]().
*   **Large Excluded Files**: If `node_modules` or `.git` are not correctly excluded, the tarball will exceed the size limit of the deployment API.

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:168-171](), [skills/deploy-to-vercel/resources/deploy.sh:201-206]()

---

## Framework Detection Issues

The `detect_framework()` function identifies frameworks by scanning `package.json` [skills/deploy-to-vercel/resources/deploy.sh:12-162]().

### Detection Logic Flow

```mermaid
graph TB
    Start["deploy.sh: detect_framework()"]
    CheckPkg{"package.json<br/>exists?"}
    ReadPkg["Read package.json content"]
    
    subgraph "has_dep_exact / has_dep_prefix"
        Next["Check 'next' -> 'nextjs'"]
        Astro["Check 'astro' -> 'astro'"]
        Svelte["Check '@sveltejs/kit' -> 'sveltekit-1'"]
        Fallback["Check 'vite' -> 'vite'"]
    end
    
    Match{"Match found?"}
    SetFW["Set FRAMEWORK"]
    SetNull["Set FRAMEWORK=null"]
    
    Start --> CheckPkg
    CheckPkg -->|"Yes"| ReadPkg
    CheckPkg -->|"No"| SetNull
    ReadPkg --> Next
    Next --> Astro
    Astro --> Svelte
    Svelte --> Fallback
    Fallback --> Match
    Match -->|"Yes"| SetFW
    Match -->|"No"| SetNull
```

**Diagram: Framework Detection Logic**

### Symptoms and Fixes

1.  **Framework not detected**: If `package.json` is missing or the framework isn't in the 40+ supported list [skills/deploy-to-vercel/resources/deploy.sh:33-158](), it defaults to `null`.
2.  **Wrong framework detected**: This usually happens if multiple framework dependencies exist. The function checks in a specific order (e.g., `blitz` before `next`) [skills/deploy-to-vercel/resources/deploy.sh:36-39]().
3.  **Static Site Fallback**: If no `package.json` is found, the script looks for `.html` files and renames a single HTML file to `index.html` to ensure it serves correctly [skills/deploy-to-vercel/resources/deploy.sh:209-223]().

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:12-162](), [skills/deploy-to-vercel/resources/deploy.sh:209-223]()

---

## Diagnostic Workflow

When a deployment fails, follow this sequence:

1.  **Check Local State**: Run the four checks from the skill documentation (git remote, `.vercel/` files, `whoami`, and `teams list`) [skills/deploy-to-vercel/SKILL.md:20-31]().
2.  **Inspect Stderr**: The `deploy.sh` script pipes progress messages to stderr [skills/deploy-to-vercel/resources/deploy.sh:180](). Look for "Staging project files..." or "Creating deployment package..." to pinpoint the failure phase.
3.  **Verify curl Output**: If the failure is during "Deploying...", check the `curl` exit code.
    *   **Exit 6**: DNS/Network egress blocked.
    *   **Exit 22**: HTTP error (API rejected the request).
4.  **Check API Response**: The deployment API returns a JSON object. If the `curl` command succeeds but the response contains an `error` field, the problem is on the Vercel side (e.g., invalid framework, size limit) [skills/deploy-to-vercel/resources/deploy.sh:239-245]().

**Sources:** [skills/deploy-to-vercel/SKILL.md:15-31](), [skills/deploy-to-vercel/resources/deploy.sh:180-245]()

---

# Page: web-design-guidelines Skill

# web-design-guidelines Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/.gitignore](packages/react-best-practices-build/.gitignore)
- [skills/react-best-practices/metadata.json](skills/react-best-practices/metadata.json)
- [skills/web-design-guidelines.zip](skills/web-design-guidelines.zip)
- [skills/web-design-guidelines/SKILL.md](skills/web-design-guidelines/SKILL.md)

</details>



The `web-design-guidelines` skill is an active auditing tool designed to review UI code for compliance with modern web interface standards. Unlike static rule-based skills, it uses a dynamic architecture where the latest guidelines are fetched from a remote repository at invocation time, ensuring audits always reflect the most current best practices.

## Purpose and Scope

This skill enables an agent to perform comprehensive UI/UX reviews, accessibility audits, and design system compliance checks. It is triggered by natural language requests such as "review my UI", "check accessibility", or "audit design". 

The skill focuses on eleven core categories ranging from technical performance to visual theming and internationalization. It outputs findings in a terse, actionable format designed for rapid developer iteration.

**Sources:** [skills/web-design-guidelines/SKILL.md:2-3](), [skills/web-design-guidelines/SKILL.md:10-12]()

## Dynamic Architecture

The `web-design-guidelines` skill follows a "Fetch-on-Demand" pattern. Instead of storing rules locally in the skill directory, it retrieves them from a centralized GitHub repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["'Review my UI components'"]
        TRIGGER["Trigger: 'review my UI'"]
    end

    subgraph "Code Entity Space: web-design-guidelines"
        SKILL_MD["SKILL.md"]
        FETCH_STEP["WebFetch command.md"]
        SOURCE_URL["https://raw.githubusercontent.com/.../command.md"]
    end

    PROMPT --> TRIGGER
    TRIGGER --> SKILL_MD
    SKILL_MD --> FETCH_STEP
    FETCH_STEP --> SOURCE_URL
    SOURCE_URL -->|Returns Rules| SKILL_MD
```
**Dynamic Rule Fetching**: This diagram illustrates how the skill bridges a natural language request to the external `command.md` source via the instructions in `SKILL.md`.

**Sources:** [skills/web-design-guidelines/SKILL.md:21-29]()

## Audit Workflow

The execution lifecycle follows a strict sequence to ensure the agent has both the latest rules and the relevant source code before beginning the analysis:

1.  **Trigger Matching**: Matches user intent against the `description` metadata.
2.  **Rule Retrieval**: Uses `WebFetch` to pull `command.md` from the Vercel Labs GitHub repository.
3.  **File Identification**: Identifies target files based on the `argument-hint` or by prompting the user.
4.  **Analysis and Output**: Applies the fetched rules and generates a report in the `file:line` format.

For a detailed breakdown of the execution steps, see [Audit Workflow](#6.1).

**Sources:** [skills/web-design-guidelines/SKILL.md:4-7](), [skills/web-design-guidelines/SKILL.md:14-19]()

## Audit Categories

The skill evaluates code across eleven distinct dimensions to ensure a high-quality user experience:

*   **Accessibility & Focus States**: Ensuring keyboard navigability and screen reader support.
*   **Forms & Interaction**: Validating input handling and touch targets.
*   **Visuals & Motion**: Reviewing animations, images, and typography.
*   **Technical UX**: Checking performance, state management, and theming (Dark Mode).
*   **Global Reach**: Auditing locale and i18n implementation.

For a full list of categories and their specific checks, see [Audit Categories](#6.2).

**Sources:** [skills/web-design-guidelines/SKILL.md:31-39]() (Referencing categories defined in the external source URL)

## Report Format and Integration

The skill is optimized for developer workflows by providing a terse output format. Each finding is mapped to a specific file and line number, making it easy for agents or developers to jump directly to the issue.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CMD_MD["command.md<br/>(External Rules)"]
        OUTPUT_DEF["Output Format Instructions"]
    end

    subgraph "Execution Output"
        REPORT["Audit Report"]
        FL_FORMAT["file:line - Issue Description"]
    end

    CMD_MD --> OUTPUT_DEF
    OUTPUT_DEF --> REPORT
    REPORT --> FL_FORMAT
```
**Format Definition**: This diagram shows how the output format is controlled by the externally fetched `command.md` rather than the local skill definition.

For details on the report structure and how to use it for automated refactoring, see [Report Format and Integration](#6.3).

**Sources:** [skills/web-design-guidelines/SKILL.md:19-19](), [skills/web-design-guidelines/SKILL.md:29-29]()

## Implementation Details

| Feature | Implementation |
| :--- | :--- |
| **Skill Name** | `web-design-guidelines` |
| **Version** | `1.0.0` |
| **Primary File** | `SKILL.md` |
| **External Dependency** | `command.md` (via GitHub) |
| **Input Argument** | `<file-or-pattern>` |

**Sources:** [skills/web-design-guidelines/SKILL.md:1-8]()

---

# Page: Audit Workflow

# Audit Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/.gitignore](packages/react-best-practices-build/.gitignore)
- [skills/react-best-practices/metadata.json](skills/react-best-practices/metadata.json)
- [skills/web-design-guidelines.zip](skills/web-design-guidelines.zip)
- [skills/web-design-guidelines/SKILL.md](skills/web-design-guidelines/SKILL.md)

</details>



This page documents the execution lifecycle of a `web-design-guidelines` audit: how a trigger phrase activates the skill, how the agent fetches the live rule set, how files are selected, and how the output is produced.

For a description of the audit categories themselves, see [6.2](). For details on the output report format and how to integrate findings into a workflow, see [6.3](). For background on how skills are triggered and loaded in general, see [3.1]().

---

## Overview

The `web-design-guidelines` skill differs from the compiled instructional skills (such as `react-best-practices` or `react-native-skills`) in one important way: **its rules are not baked into the repository at build time**. Instead, every audit begins with a live `WebFetch` call to retrieve the current rule set from an external GitHub repository. This ensures that the audit always reflects the latest published version of the Vercel Web Interface Guidelines without requiring a local skill update or rebuild.

The skill is defined entirely in a single file:
[skills/web-design-guidelines/SKILL.md]()

There is no `rules/` directory, no `AGENTS.md`, and no build step. The `SKILL.md` itself serves as the complete runtime instruction set for the agent.

---

## Trigger Conditions

The agent loads this skill when a user message matches one of the trigger phrases listed in the `description` field of the frontmatter [skills/web-design-guidelines/SKILL.md:2-3]().

**Trigger phrases:**

| Phrase | Example user message |
|---|---|
| `review my UI` | "Can you review my UI for issues?" |
| `check accessibility` | "Check accessibility on this page" |
| `audit design` | "Audit design on the dashboard component" |
| `review UX` | "Review UX of the settings form" |
| `check my site against best practices` | "Check my site against best practices" |

The `argument-hint` field in the frontmatter declares that the skill accepts an optional `<file-or-pattern>` argument [skills/web-design-guidelines/SKILL.md:7]().

---

## Execution Lifecycle

The full audit runs in five ordered steps. Steps 1–2 happen before any local file content is examined.

**Diagram: Audit Execution Lifecycle**

```mermaid
flowchart TD
    TRG["Trigger phrase matched\n(e.g. 'audit design')"]
    LOAD["Agent loads SKILL.md\nskills/web-design-guidelines/SKILL.md"]
    FETCH["WebFetch\nhttps://raw.githubusercontent.com/\nvercel-labs/web-interface-guidelines/\nmain/command.md"]
    RULES["command.md loaded\n(rules + output format instructions)"]
    FILE_Q{"Argument provided\nin user message?"}
    FILES_ARG["Read specified\nfile-or-pattern"]
    FILES_PROMPT["Prompt user:\nwhich files to review?"]
    APPLY["Apply all rules from\nfetched command.md\nagainst file contents"]
    OUT["Output findings\nin terse file:line format\n(as specified by command.md)"]

    TRG --> LOAD
    LOAD --> FETCH
    FETCH --> RULES
    RULES --> FILE_Q
    FILE_Q -->|"yes"| FILES_ARG
    FILE_Q -->|"no"| FILES_PROMPT
    FILES_ARG --> APPLY
    FILES_PROMPT --> APPLY
    APPLY --> OUT
```

Sources: [skills/web-design-guidelines/SKILL.md:14-39]()

---

## Step 1: SKILL.md Load

When the trigger fires, the agent reads `skills/web-design-guidelines/SKILL.md` in full. This file contains the guidelines source URL, the four-step procedural instructions, and the file-selection logic (argument vs. prompt) [skills/web-design-guidelines/SKILL.md:1-8]().

The agent does **not** have pre-compiled rules available at this point; `SKILL.md` only provides the pointer to the external source and the logic for how to proceed.

Sources: [skills/web-design-guidelines/SKILL.md:1-8]()

---

## Step 2: WebFetch of `command.md`

Before reading any user files, the agent fetches the live rule set from the specified GitHub URL [skills/web-design-guidelines/SKILL.md:25-28]():

```
https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md
```

The fetched `command.md` contains two primary components:
1. **All audit rules**, organized into categories (see [6.2]()).
2. **Output format instructions**, which define how findings must be reported (see [6.3]()).

Because this is a fresh HTTP fetch on every invocation, rule updates published to the external repository take effect immediately without any change to the local skill files.

**Diagram: SKILL.md and command.md Roles**

```mermaid
graph LR
    subgraph "Local Skill Entity"
        SKILLMD["skills/web-design-guidelines/SKILL.md\n(procedure + source URL)"]
    end

    subgraph "External GitHub Source"
        CMD["vercel-labs/web-interface-guidelines\nmain/command.md\n(rules + output format)"]
    end

    SKILLMD -->|"WebFetch at runtime"| CMD
    CMD -->|"rules injected into agent context"| APPLY["Rule Application"]
```

Sources: [skills/web-design-guidelines/SKILL.md:22-29]()

---

## Step 3: File Identification

After fetching the rules, the agent determines which files to audit based on the user's input.

| Scenario | Behavior |
|---|---|
| User provided a `<file-or-pattern>` argument | Agent reads the specified file(s) or glob pattern directly [skills/web-design-guidelines/SKILL.md:33-37](). |
| No argument provided | Agent prompts the user to specify which files or pattern to review [skills/web-design-guidelines/SKILL.md:39](). |

The `argument-hint: <file-or-pattern>` in the frontmatter [skills/web-design-guidelines/SKILL.md:7]() signals to the agent framework that a file path or glob is the expected argument form.

---

## Step 4: Rule Application

With both the fetched rules from `command.md` and the file contents in context, the agent applies every rule from the fetched guidelines to the files. The rule set covers eleven categories, including accessibility, focus states, typography, and dark mode (see [6.2]() for the full category list).

The agent does **not** filter or select rules; the `SKILL.md` explicitly instructs it to "check against all rules in the fetched guidelines" [skills/web-design-guidelines/SKILL.md:18]().

---

## Step 5: Output Generation

The output format is **not defined locally in `SKILL.md`**. It is defined inside the fetched `command.md`. The `SKILL.md` instructs the agent to "Output findings using the format specified in the guidelines" [skills/web-design-guidelines/SKILL.md:37]().

The format is typically a terse `file:line` notation. Details of the report structure and how to act on findings are documented in [6.3]().

---

## Comparison: Dynamic vs. Compiled Skills

This skill's runtime-fetch pattern is unique in the repository compared to instructional skills like `react-best-practices`.

| Property | `web-design-guidelines` | Compiled skills (e.g. `react-best-practices`) |
|---|---|---|
| **Rules location** | External `command.md` fetched at runtime | `rules/*.md` compiled into `AGENTS.md` at build time |
| **Rule updates** | Immediate (next invocation picks up changes) | Require a rebuild via `packages/react-best-practices-build` |
| **Local rule files** | None | `rules/` directory with one `.md` per rule |
| **Output format source** | Defined in fetched `command.md` | Defined by the build tool's markdown generator |
| **Build step required** | No | Yes |

Sources: [skills/web-design-guidelines/SKILL.md:1-40](), [skills/react-best-practices/metadata.json:1-15]()

---

# Page: Audit Categories

# Audit Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/react-best-practices-build/.gitignore](packages/react-best-practices-build/.gitignore)
- [skills/react-best-practices/metadata.json](skills/react-best-practices/metadata.json)
- [skills/web-design-guidelines.zip](skills/web-design-guidelines.zip)
- [skills/web-design-guidelines/SKILL.md](skills/web-design-guidelines/SKILL.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



## Purpose and Scope

This document provides a technical breakdown of the eleven audit categories used by the `web-design-guidelines` skill. While previous versions of this skill utilized an eight-category structure, the current implementation dynamically fetches 100+ rules covering eleven specialized domains [README.md:44-68](). These categories ensure comprehensive coverage of accessibility, performance, and user experience standards.

The skill operates by fetching a remote instruction set (`command.md`) which defines the logic for applying these categories to local source code [skills/web-design-guidelines/SKILL.md:21-29]().

## Category Overview

The `web-design-guidelines` skill organizes its audit findings into the following eleven categories. These are used to classify issues detected during the static analysis of UI code.

| Category | Focus Area | Key Code Entities Checked |
| :--- | :--- | :--- |
| **Accessibility** | Semantic HTML & ARIA | `aria-label`, `<nav>`, `alt`, `role` |
| **Focus States** | Keyboard Navigation | `:focus-visible`, `outline`, `tabIndex` |
| **Forms** | Input UX & Validation | `autocomplete`, `<label>`, `aria-invalid` |
| **Animation** | Motion & Performance | `prefers-reduced-motion`, `transform` |
| **Typography** | Textual Presentation | `font-variant-numeric`, curly quotes, `&nbsp;` |
| **Images** | Asset Optimization | `loading="lazy"`, `width`/`height`, `srcset` |
| **Performance** | Runtime Efficiency | `content-visibility`, `will-change`, `Intl` |
| **Navigation & State** | URL & History Sync | `window.history`, Query Params, `Link` |
| **Dark Mode** | Theming & Contrast | `color-scheme`, `prefers-color-scheme` |
| **Touch & Interaction** | Mobile UX | `touch-action`, `min-width: 44px` |
| **Locale & i18n** | Internationalization | `Intl.DateTimeFormat`, `Intl.NumberFormat` |

**Sources:** [README.md:56-68](), [skills/web-design-guidelines/SKILL.md:1-8]()

## Audit Data Flow and Category Mapping

The following diagram illustrates how natural language triggers are resolved into category-specific audits by fetching external rules and applying them to the codebase.

### Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["'Review my UI accessibility'"]
        TRIGGER["Trigger: web-design-guidelines"]
    end

    subgraph "Agent Skill Logic (SKILL.md)"
        FETCH["WebFetch: command.md"]
        PARSE["Parse 11 Categories"]
    end

    subgraph "Code Entity Space"
        DOM["DOM/JSX Structure"]
        CSS["CSS Style Sheets"]
        LOGIC["React/JS State Logic"]
    end

    subgraph "Audit Categories"
        A11Y["Accessibility"]
        FOCUS["Focus States"]
        PERF["Performance"]
        THEME["Dark Mode"]
    end

    PROMPT --> TRIGGER
    TRIGGER --> FETCH
    FETCH --> PARSE
    
    PARSE --> A11Y
    PARSE --> FOCUS
    PARSE --> PERF
    PARSE --> THEME

    A11Y -.-> DOM
    FOCUS -.-> CSS
    PERF -.-> LOGIC
    THEME -.-> CSS
```

**Sources:** [skills/web-design-guidelines/SKILL.md:14-19](), [README.md:44-55]()

## Detailed Category Specifications

### 1. Accessibility
Focuses on making the interface perceivable and operable for users with disabilities.
*   **Implementation:** Scans JSX for semantic elements (`<main>`, `<header>`) and ensures `aria-label` or `aria-labelledby` are present on non-textual interactive elements [README.md:58]().

### 2. Focus States
Ensures keyboard users can track their position on the page.
*   **Implementation:** Checks CSS for `:focus` and `:focus-visible` declarations. Flags instances where `outline: none` is used without a suitable `focus-visible` alternative [README.md:59]().

### 3. Forms
Optimizes the data entry experience.
*   **Implementation:** Validates that every `<input>` has an associated `<label>` (via `htmlFor` or nesting). Checks for appropriate `autocomplete` values (e.g., `email`, `tel`, `current-password`) [README.md:60]().

### 4. Animation
Ensures motion is meaningful and doesn't cause vestibulopathy issues.
*   **Implementation:** Scans for CSS transitions and animations. Requires `prefers-reduced-motion` media queries and prefers compositor-friendly properties like `transform` and `opacity` over `top`/`left` [README.md:61]().

### 5. Typography
Refines the professional appearance of text.
*   **Implementation:** Audits string literals for "smart" typography (curly quotes, real ellipses `…` instead of `...`) and checks for `tabular-nums` in data tables [README.md:62]().

### 6. Images
Focuses on Core Web Vitals (LCP/CLS).
*   **Implementation:** Flags `<img>` tags missing `width` and `height` attributes (to prevent layout shift) and ensures `loading="lazy"` is used for below-the-fold content [README.md:63]().

### 7. Performance
Identifies runtime bottlenecks in the UI layer.
*   **Implementation:** Checks for layout thrashing (interleaved DOM reads/writes) and suggests `content-visibility: auto` for long lists [README.md:64]().

### 8. Navigation and State
Ensures the UI state is reproducible via the URL.
*   **Implementation:** Reviews event handlers that modify complex UI state (tabs, filters, modals) to ensure state is reflected in URL search parameters [README.md:65]().

### 9. Dark Mode and Theming
Ensures a consistent experience across system preferences.
*   **Implementation:** Checks for the `color-scheme` meta tag and CSS variables that respond to `prefers-color-scheme` [README.md:66]().

### 10. Touch and Interaction
Optimizes for mobile and pointer devices.
*   **Implementation:** Audits CSS for `touch-action: manipulation` to remove tap delays and ensures interactive elements meet minimum hit target sizes (typically 44x44px) [README.md:67]().

### 11. Locale and i18n
Ensures the UI is ready for international audiences.
*   **Implementation:** Flags hardcoded date or number formatting in favor of `Intl.DateTimeFormat` and `Intl.NumberFormat` [README.md:68]().

## Technical Implementation: The Audit Pipeline

The audit categories are applied through a stateless execution model where the agent acts as the engine for the fetched rules.

```mermaid
sequenceDiagram
    participant Agent
    participant GitHub as raw.githubusercontent.com
    participant Files as Local Workspace

    Agent->>GitHub: GET /vercel-labs/web-interface-guidelines/main/command.md
    GitHub-->>Agent: Guidelines (Markdown with 11 Categories)
    Agent->>Files: Read target files (e.g., components/*.tsx)
    Note over Agent: Apply Category Logic to File Content
    Agent->>Agent: Generate findings (file:line format)
    Agent-->>User: Final Audit Report
```

**Sources:** [skills/web-design-guidelines/SKILL.md:14-19](), [skills/web-design-guidelines/SKILL.md:21-29]()

## Report Format and Category Grouping

Findings are reported in a terse format to minimize token usage while providing actionable pointers. The category is often implied by the rule name in the output:

```text
path/to/Component.tsx:42: [Accessibility] Missing aria-label on icon button.
path/to/styles.css:12: [Focus States] Outline hidden without focus-visible alternative.
path/to/Hero.tsx:85: [Images] Image missing explicit width/height attributes.
```

**Sources:** [skills/web-design-guidelines/SKILL.md:19](), [skills/web-design-guidelines/SKILL.md:37]()

---

# Page: Report Format and Integration

# Report Format and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/.gitignore](packages/react-best-practices-build/.gitignore)
- [skills/react-best-practices/metadata.json](skills/react-best-practices/metadata.json)
- [skills/web-design-guidelines.zip](skills/web-design-guidelines.zip)
- [skills/web-design-guidelines/SKILL.md](skills/web-design-guidelines/SKILL.md)

</details>



This page details the output format and workflow integration for the `web-design-guidelines` skill. Unlike static instructional skills, this skill utilizes a dynamic rule-fetching mechanism and a specialized terse reporting format to ensure audit results are both up-to-date and highly actionable for developers.

## Terse Output Format

The `web-design-guidelines` skill is designed to produce high-density, machine-readable, and human-navigable reports. The primary output requirement is the `file:line` format [skills/web-design-guidelines/SKILL.md:19-19]().

### Format Specification
The output follows a strict structure defined externally in the guidelines source [skills/web-design-guidelines/SKILL.md:21-29](). Every finding must include:

1.  **File Path**: Relative path from the project root.
2.  **Line Number**: The specific line or range where the violation occurs.
3.  **Violation Description**: A concise explanation of the guideline breach.
4.  **Actionable Fix**: A code snippet or specific instruction to resolve the issue.

### Example Terse Output
```text
components/SubmitButton.tsx:14 - Critical: Missing aria-label on icon-only button.
Fix: Add aria-label="Submit Form" to the <button> element.

lib/animations.ts:42-45 - Warning: Animation duration exceeds 500ms.
Fix: Reduce transition-duration to 200ms-300ms for improved perceived performance.
```

**Sources:** [skills/web-design-guidelines/SKILL.md:14-19](), [skills/web-design-guidelines/SKILL.md:31-37]()

## Dynamic Configuration via command.md

The behavior of the audit, including the specific rules applied and the exact formatting instructions, is defined in a remote `command.md` file [skills/web-design-guidelines/SKILL.md:21-27]().

### External Integration Logic

```mermaid
graph TD
    subgraph "Natural Language Space"
        Trigger["User: 'audit my UI'"]
    end

    subgraph "Code Entity Space"
        SKILL_MD["skills/web-design-guidelines/SKILL.md"]
        WebFetch["WebFetch Action"]
        SourceURL["command.md (GitHub)"]
        FileIO["Agent: read files"]
    end

    Trigger -->|Matches Trigger| SKILL_MD
    SKILL_MD -->|Instruction 1| WebFetch
    WebFetch -->|GET| SourceURL
    SourceURL -->|Returns Rules & Format| SKILL_MD
    SKILL_MD -->|Instruction 2| FileIO
    FileIO -->|Context| ReportGen["Generate Terse Report"]
```

The agent uses `WebFetch` to retrieve `https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md` before processing any files [skills/web-design-guidelines/SKILL.md:23-29](). This ensures that the "Source of Truth" for design standards remains decoupled from the agent-skills repository versioning.

**Sources:** [skills/web-design-guidelines/SKILL.md:21-29](), [skills/web-design-guidelines/SKILL.md:34-34]()

## Development Workflow Integration

Integrating audit results into a development workflow involves a three-step data flow: ingestion, execution, and remediation.

### Audit Data Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Agent as AI Agent (Skill-Enabled)
    participant GitHub as GitHub (command.md)
    participant FS as Local Filesystem

    Dev->>Agent: "Review components/ui/ for accessibility"
    Agent->>GitHub: WebFetch command.md
    GitHub-->>Agent: Guidelines + Format Instructions
    Agent->>FS: Read components/ui/*.tsx
    FS-->>Agent: File Content
    Note over Agent: Compare Content vs Guidelines
    Agent->>Dev: Terse file:line report
    Dev->>Agent: "Apply the fixes to these files"
    Agent->>FS: Write updated files
```

### Integration Modes
1.  **Manual Audit**: Triggered by phrases like "review my UI" or "audit design" [skills/web-design-guidelines/SKILL.md:3-3]().
2.  **Targeted Review**: The agent accepts a `<file-or-pattern>` argument to limit scope (e.g., `audit design components/forms/*.tsx`) [skills/web-design-guidelines/SKILL.md:7-7]().
3.  **Interactive Remediation**: If no files are specified, the skill instructs the agent to prompt the user for the target scope [skills/web-design-guidelines/SKILL.md:39-39]().

**Sources:** [skills/web-design-guidelines/SKILL.md:1-8](), [skills/web-design-guidelines/SKILL.md:31-40]()

## Severity Levels

While the specific rule text is fetched dynamically, the `web-design-guidelines` skill categorizes findings into standard severity tiers to help developers prioritize fixes:

| Severity | Criteria | Impact |
| :--- | :--- | :--- |
| **Critical** | Accessibility (WCAG) failures or broken interaction patterns. | Must fix before deployment. |
| **Warning** | Performance issues (layout thrashing) or inconsistent UI states. | Should fix for better UX. |
| **Suggestion** | Polish, typography refinements, or micro-interaction improvements. | Optional "nice-to-have" polish. |

The agent applies these levels based on the fetched `command.md` instructions and outputs them within the terse `file:line` entries [skills/web-design-guidelines/SKILL.md:19-19](), [skills/web-design-guidelines/SKILL.md:36-37]().

**Sources:** [skills/web-design-guidelines/SKILL.md:19-19](), [skills/web-design-guidelines/SKILL.md:31-37]()

---

# Page: react-native-skills Skill

# react-native-skills Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/SKILL.md](skills/composition-patterns/SKILL.md)
- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/SKILL.md](skills/react-native-skills/SKILL.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)

</details>



This page documents the `react-native-skills` skill: what it covers, when it activates, how its rules are organized, and where each rule lives on disk. For documentation on the build pipeline that compiles individual rule files into `AGENTS.md`, see [Build System and Test Generation](#4.10). For information on a related skill that covers React component composition patterns, see [composition-patterns Skill](#8).

---

## Purpose and Scope

`react-native-skills` is a compiled instructional skill that provides 35+ performance and best-practice rules for React Native and Expo applications. Rules cover areas from crash-prevention rendering patterns (CRITICAL) to low-impact configuration hints (LOW). The skill is loaded into an agent's context when it detects tasks related to React Native, Expo, mobile performance, or native platform APIs. The compiled rule document is `AGENTS.md`; individual source rules live in `rules/`.

---

## Skill Activation

The skill is defined in [skills/react-native-skills/SKILL.md:1-12]() with the name `vercel-react-native-skills`. Its `description` field is used by the agent framework for trigger matching.

**Trigger conditions** ([skills/react-native-skills/SKILL.md:24-29]()):

- Building React Native or Expo apps
- Optimizing list and scroll performance
- Implementing animations with Reanimated
- Working with images and media
- Configuring native modules or fonts
- Structuring monorepo projects with native dependencies

---

## Directory Structure

**Diagram: File layout of `react-native-skills`**

```mermaid
graph TD
    RNS["skills/react-native-skills/"]
    RNS --> SKILL["SKILL.md\n(name, description, trigger conditions,\nquick-reference index)"]
    RNS --> AGENTS["AGENTS.md\n(compiled output — all rules inline)"]
    RNS --> META["metadata.json\n(version 1.0.0, abstract)"]
    RNS --> RULES["rules/"]
    RULES --> SECTIONS["_sections.md\n(section titles and impacts)"]
    RULES --> TEMPLATE["_template.md\n(rule authoring template)"]
    RULES --> RENDERING1["rendering-no-falsy-and.md"]
    RULES --> RENDERING2["rendering-text-in-text-component.md"]
    RULES --> LIST1["list-performance-virtualize.md"]
    RULES --> LIST2["list-performance-inline-objects.md"]
    RULES --> LIST3["list-performance-callbacks.md"]
    RULES --> LISTDOT["... 5 more list-performance-*.md"]
    RULES --> ANIM1["animation-gpu-properties.md"]
    RULES --> ANIM2["animation-gesture-detector-press.md"]
    RULES --> ANIM3["animation-derived-value.md"]
    RULES --> SCROLL["scroll-position-no-state.md"]
    RULES --> NAV["navigation-native-navigators.md"]
    RULES --> STATE["react-state-*.md\nstate-ground-truth.md"]
    RULES --> COMPILER["react-compiler-*.md"]
    RULES --> UI["ui-*.md\n(9 rules)"]
    RULES --> DESIGN["design-system-compound-components.md"]
    RULES --> MONO["monorepo-*.md"]
    RULES --> MISC["imports-design-system-folder.md\njs-hoist-intl.md\nfonts-config-plugin.md"]
```

Sources: [skills/react-native-skills/SKILL.md:1-122](), [skills/react-native-skills/AGENTS.md:21-73]()

---

## Rule Categories

`AGENTS.md` is organized into 14 numbered sections. The `SKILL.md` quick-reference groups them into 8 priority tiers. The table below reconciles both views.

| Section | Category | Priority | Rule Count | File Prefix |
|---------|----------|----------|------------|-------------|
| 1 | Core Rendering | CRITICAL | 2 | `rendering-` |
| 2 | List Performance | HIGH | 8 | `list-performance-` |
| 3 | Animation | HIGH | 3 | `animation-` |
| 4 | Scroll Performance | HIGH | 1 | `scroll-` |
| 5 | Navigation | HIGH | 1 | `navigation-` |
| 6 | React State | MEDIUM | 3 | `react-state-` |
| 7 | State Architecture | MEDIUM | 1 | `state-` |
| 8 | React Compiler | MEDIUM | 2 | `react-compiler-` |
| 9 | User Interface | MEDIUM | 9 | `ui-` |
| 10 | Design System | MEDIUM | 1 | `design-system-` |
| 11 | Monorepo | LOW | 2 | `monorepo-` |
| 12 | Third-Party Dependencies | LOW | 1 | `imports-` |
| 13 | JavaScript | LOW | 1 | `js-` |
| 14 | Fonts | LOW | 1 | `fonts-` |

Sources: [skills/react-native-skills/AGENTS.md:22-73](), [skills/react-native-skills/SKILL.md:33-102]()

---

## Rule Map: Filename to Compiled Section

**Diagram: Rule file → section mapping (code entities)**

```mermaid
graph LR
    subgraph "Section 1: Core Rendering (CRITICAL)"
        RNF["rendering-no-falsy-and.md"] --> R11["1.1 Never Use && with Falsy Values"]
        RTT["rendering-text-in-text-component.md"] --> R12["1.2 Wrap Strings in Text Components"]
    end

    subgraph "Section 2: List Performance (HIGH)"
        LPV["list-performance-virtualize.md"] --> R26["2.6 Use a List Virtualizer"]
        LPF["list-performance-function-references.md"] --> R24["2.4 Stable Object References"]
        LPC["list-performance-callbacks.md"] --> R22["2.2 Hoist Callbacks"]
        LPI["list-performance-inline-objects.md"] --> R21["2.1 Avoid Inline Objects"]
        LPM["list-performance-item-memo.md"] --> R25["2.5 Pass Primitives for Memoization"]
        LPE["list-performance-item-expensive.md"] --> R23["2.3 Keep Items Lightweight"]
        LPIM["list-performance-images.md"] --> R27["2.7 Compressed Images"]
        LPIT["list-performance-item-types.md"] --> R28["2.8 Item Types for Heterogeneous Lists"]
    end

    subgraph "Section 3-5: Animation & Navigation (HIGH)"
        AGP["animation-gpu-properties.md"] --> R31["3.1 Animate Transform/Opacity"]
        ADV["animation-derived-value.md"] --> R32["3.2 useDerivedValue over useAnimatedReaction"]
        AGD["animation-gesture-detector-press.md"] --> R33["3.3 GestureDetector for Press States"]
        SPS["scroll-position-no-state.md"] --> R41["4.1 Never Track Scroll in useState"]
        NNN["navigation-native-navigators.md"] --> R51["5.1 Use Native Navigators"]
    end

    subgraph "Section 6-8: State & Compiler (MEDIUM)"
        RSD["react-state-dispatcher.md"] --> R63["6.3 Functional setState"]
        RSF["react-state-fallback.md"] --> R62["6.2 Fallback State Pattern"]
        RSM["react-state-minimize.md"] --> R61["6.1 Minimize State Variables"]
        SGT["state-ground-truth.md"] --> R71["7.1 State as Ground Truth"]
        RCD["react-compiler-destructure-functions.md"] --> R81["8.1 Destructure Functions Early"]
        RCR["react-compiler-reanimated-shared-values.md"] --> R82["8.2 Use .get()/.set()"]
    end
```

Sources: [skills/react-native-skills/SKILL.md:46-102](), [skills/react-native-skills/AGENTS.md:22-73]()

---

## CRITICAL Rules: Core Rendering

These rules prevent hard runtime crashes and must be addressed before any performance work.

**Diagram: Rule 1.1 — Falsy `&&` guard pattern**

```mermaid
flowchart LR
    subgraph "Incorrect (crash risk)"
        A["count && \n<Text>{count}</Text>"]
        A -->|"count === 0"| B["React Native renders 0\nas text node → crash"]
    end
    subgraph "Correct patterns"
        C["count > 0 ?\n<Text/> : null\n(ternary)"]
        D["!!count &&\n<Text/>\n(boolean coercion)"]
        E["if (!count)\nreturn null\n(early return)"]
    end
```

| Rule | File | Crash Scenario |
|------|------|----------------|
| 1.1 Never Use `&&` with Falsy Values | `rendering-no-falsy-and.md` | `count === 0` or `name === ""` renders bare text node outside `<Text>` |
| 1.2 Wrap Strings in Text Components | `rendering-text-in-text-component.md` | String literal as direct child of `<View>` throws immediately |

Both rules are enforced by the lint rule `react/jsx-no-leaked-render`. See [skills/react-native-skills/AGENTS.md:83-156]().

---

## HIGH Priority Rules

### List Performance (Section 2)

List rules address the most common source of scroll jank. The recommended virtualizers include `LegendList` (`@legendapp/list`) and `FlashList` (`@shopify/flash-list`).

| Rule ID | Rule | Key API |
|---------|------|---------|
| 2.1 | Avoid Inline Objects in `renderItem` | `memo()`, `StyleSheet.create` |
| 2.2 | Hoist Callbacks to Root | `useCallback` |
| 2.3 | Keep List Items Lightweight | Avoid heavy logic in `renderItem` |
| 2.4 | Stable Object References | Avoid inline `.map()` or `.filter()` in props |
| 2.5 | Pass Primitives for Memoization | `memo()` shallow comparison |
| 2.6 | Use a List Virtualizer | `LegendList`, `FlashList` |
| 2.7 | Compressed Images in Lists | `expo-image` |
| 2.8 | Item Types for Heterogeneous Lists | `getItemType`, `recycleItems` |

Rule 2.8 highlights that when a list has different layouts (messages, images, headers), using `getItemType` allows the list to recycle items into separate pools, preventing layout thrashing. See [skills/react-native-skills/rules/list-performance-item-types.md:8-69]().

### Animation (Section 3)

All animation rules assume `react-native-reanimated` and `react-native-gesture-handler`.

| Rule | Incorrect API | Correct API |
|------|--------------|-------------|
| 3.1 GPU Properties | `width`, `height`, `top` (layout) | `transform`, `opacity` |
| 3.2 Derived Values | `useAnimatedReaction` for derivation | `useDerivedValue` |
| 3.3 Press Animations | `Pressable` style callback | `GestureDetector` + Reanimated |

For details, see [Animation and Scroll Performance](#7.3).

### Navigation (Section 5)

Always use native navigators for platform-appropriate UI and performance.

| Category | Incorrect (JS-based) | Correct (Native) |
|-----------|---------|---------|
| Stacks | `@react-navigation/stack` | `@react-navigation/native-stack` |
| Tabs | `@react-navigation/bottom-tabs` | `react-native-bottom-tabs` |
| Headers | Custom `header` components | Native options (`headerLargeTitleEnabled`) |

For details, see [Navigation](#7.4).

---

## MEDIUM Priority Rules

### React State (Section 6) and State Architecture (Section 7)

**Diagram: State pattern relationships**

```mermaid
graph TD
    subgraph "react-state-minimize.md (6.1)"
        A["Redundant useState\n+ useEffect sync"] -->|"Replace with"| B["Derive during render\nconst total = items.reduce(...)"]
    end
    subgraph "react-state-fallback.md (6.2)"
        C["useState(defaultEnabled)\nstale if prop changes"] -->|"Replace with"| D["useState(undefined)\nconst val = _val ?? fallbackProp"]
    end
    subgraph "react-state-dispatcher.md (6.3)"
        E["setCount(count + 1)\nstale closure risk"] -->|"Replace with"| F["setCount(prev => prev + 1)\nfunctional updater"]
    end
    subgraph "state-ground-truth.md (7.1)"
        G["useSharedValue scale\nstores visual output"] -->|"Replace with"| H["useSharedValue pressed\ninterpolate to scale"]
    end
```

Sources: [skills/react-native-skills/AGENTS.md:43-48](), [skills/react-native-skills/SKILL.md:79-82]()

### React Compiler (Section 8)

Two rules ensure compatibility with the React Compiler's automatic memoization:
- **8.1 Destructure Functions Early**: Destructure callback props at the top of the render function.
- **8.2 Use `.get()` / `.set()`**: Use `sharedValue.get()` and `sharedValue.set()` instead of the `.value` property for Reanimated shared values.

For details, see [State Management and React Compiler](#7.5).

### User Interface (Section 9)

| Rule | File | Replaces |
|------|------|---------|
| 9.1 Measuring Views | `ui-measure-views.md` | `measure()` → `onLayout` |
| 9.2 Modern Styling | `ui-styling.md` | Legacy `StyleSheet` → `gap`, `boxShadow` |
| 9.5 `expo-image` | `ui-expo-image.md` | RN `Image` → `expo-image` |
| 9.7 Native Menus | `ui-menus.md` | Custom dropdowns → Native context menus |
| 9.9 Pressable | `ui-pressable.md` | `TouchableOpacity` → `Pressable` |

For details, see [UI Patterns](#7.6).

---

## LOW Priority Rules

| Section | Rule | File |
|---------|------|------|
| 11 Monorepo | Install native deps in app directory | `monorepo-native-deps-in-app.md` |
| 11 Monorepo | Single dependency versions | `monorepo-single-dependency-versions.md` |
| 13 JavaScript | Hoist `Intl` formatter creation | `js-hoist-intl.md` |
| 14 Fonts | Load fonts natively at build time | `fonts-config-plugin.md` |

Sources: [skills/react-native-skills/AGENTS.md:64-73](), [skills/react-native-skills/SKILL.md:92-102]()

---

## Sub-Pages

Detailed per-category rule documentation is split across the following pages:

| Page | Coverage |
|------|----------|
| [Skill Overview and Rule Categories](#7.1) | Activation conditions, priority levels, and full category list. |
| [Core Rendering and List Performance](#7.2) | CRITICAL crash prevention and HIGH list optimization rules. |
| [Animation and Scroll Performance](#7.3) | Reanimated best practices and scroll state management. |
| [Navigation](#7.4) | Native navigators, Expo Router, and native header configuration. |
| [State Management and React Compiler](#7.5) | State derivation patterns and React Compiler compatibility. |
| [UI Patterns](#7.6) | Modern styling, native components (modals, menus), and configuration. |

---

# Page: Skill Overview and Rule Categories

# Skill Overview and Rule Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/SKILL.md](skills/composition-patterns/SKILL.md)
- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/README.md](skills/react-native-skills/README.md)
- [skills/react-native-skills/SKILL.md](skills/react-native-skills/SKILL.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)

</details>



The `react-native-skills` skill (`vercel-react-native-skills`) provides a comprehensive set of 35+ performance optimization and architecture rules for React Native and Expo applications [skills/react-native-skills/AGENTS.md:17-18](). These rules are organized into 13 categories ranging from **CRITICAL** core rendering fixes to **LOW** priority configuration improvements [skills/react-native-skills/AGENTS.md:21-72]().

---

## Activation and Trigger Conditions

The skill is identified as `vercel-react-native-skills` [skills/react-native-skills/SKILL.md:2](). It is designed to activate during mobile development tasks involving React Native, Expo, or platform-specific APIs [skills/react-native-skills/SKILL.md:4-7]().

**Activation conditions** [skills/react-native-skills/SKILL.md:20-29]():

| Condition | Typical task examples |
|-----------|----------------------|
| Building React Native/Expo apps | Creating screens, configuring `app.json` |
| Optimizing list/scroll performance | Refactoring `FlatList` or `FlashList` |
| Implementing animations | Using `react-native-reanimated` |
| Working with native media | Implementing `expo-image` or galleries |
| Configuring native modules | Modifying `Config Plugins`, adding fonts |
| Monorepo management | Handling native dependencies in workspaces |

**Diagram: Trigger Conditions to Code Entities**

```mermaid
graph LR
    subgraph "Natural Language Triggers"
        T1["\"Build a React Native list\""]
        T2["\"Optimize Expo app performance\""]
        T3["\"Add an animation to this screen\""]
        T4["\"Fix a crash in my mobile app\""]
    end

    subgraph "Skill Entry Point"
        SKILLMD["skills/react-native-skills/SKILL.md\nname: vercel-react-native-skills"]
    end

    subgraph "Rule Implementation"
        AGENTSMD["skills/react-native-skills/AGENTS.md\n35+ rules compiled"]
        RULESDIR["skills/react-native-skills/rules/\nIndividual .md rule files"]
    end

    T1 --> SKILLMD
    T2 --> SKILLMD
    T3 --> SKILLMD
    T4 --> SKILLMD
    SKILLMD -->|"indexes"| AGENTSMD
    RULESDIR -->|"compiled into"| AGENTSMD
```

Sources: [skills/react-native-skills/SKILL.md:1-12](), [skills/react-native-skills/AGENTS.md:1-18]()

---

## Rule Categories and Priority Levels

Rules are categorized by their impact on the application's stability and performance. The categories are prioritized to ensure agents address critical issues (like production crashes) before incremental optimizations [skills/react-native-skills/AGENTS.md:17-18]().

| Priority | Category | Impact | Rule Count | Focus Area |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Core Rendering** | **CRITICAL** | 2 | Preventing runtime crashes |
| 2 | **List Performance** | **HIGH** | 8 | Smooth scrolling and recycling |
| 3 | **Animation** | **HIGH** | 3 | UI thread execution |
| 4 | **Scroll Performance** | **HIGH** | 1 | Avoiding JS-thread bottlenecks |
| 5 | **Navigation** | **HIGH** | 1 | Native platform transitions |
| 6 | **React State** | **MEDIUM** | 3 | Efficient updates |
| 7 | **State Architecture** | **MEDIUM** | 1 | Data integrity |
| 8 | **React Compiler** | **MEDIUM** | 2 | Future-proofing & compatibility |
| 9 | **User Interface** | **MEDIUM** | 9 | Modern component patterns |
| 10 | **Design System** | **MEDIUM** | 1 | Component composition |
| 11 | **Monorepo** | **LOW** | 2 | Dependency management |
| 12 | **Dependencies** | **LOW** | 1 | Import organization |
| 13 | **JavaScript/Fonts** | **LOW** | 2 | Micro-optimizations |

Sources: [skills/react-native-skills/AGENTS.md:21-72](), [skills/react-native-skills/SKILL.md:31-42]()

---

## Implementation and Data Flow

The skill follows the standard Agent Skills structure where individual rule files in the `rules/` directory are compiled into a single `AGENTS.md` file [skills/react-native-skills/README.md:6-14]().

**Diagram: Rule Application Data Flow**

```mermaid
graph TD
    subgraph "Rule Definition"
        R1["rules/rendering-no-falsy-and.md"]
        R2["rules/list-performance-item-types.md"]
        R3["rules/navigation-native-navigators.md"]
    end

    subgraph "Rule Metadata (Frontmatter)"
        FM["title: string\nimpact: CRITICAL|HIGH|MEDIUM|LOW\ntags: string[]"]
    end

    subgraph "Agent Context (AGENTS.md)"
        C1["1.1 Never Use && with Falsy Values"]
        C2["2.8 Use Item Types for Heterogeneous Lists"]
        C3["5.1 Use Native Navigators"]
    end

    R1 --> FM
    R2 --> FM
    R3 --> FM
    FM -->|"Build Process"| C1
    FM -->|"Build Process"| C2
    FM -->|"Build Process"| C3
```

### Key Implementation Patterns
- **Crash Prevention**: Rules like `rendering-no-falsy-and` [skills/react-native-skills/rules/rendering-no-falsy-and.md]() target specific React Native behaviors where falsy values (like `0`) cause runtime exceptions [skills/react-native-skills/AGENTS.md:83-91]().
- **Performance Constraints**: Rules emphasize offloading work to the UI thread via Native Navigators [skills/react-native-skills/rules/navigation-native-navigators.md:10-12]() and Reanimated's `useDerivedValue` [skills/react-native-skills/AGENTS.md:37]().
- **Memory Management**: List rules enforce the use of `getItemType` and stable object references to maximize component recycling efficiency [skills/react-native-skills/rules/list-performance-item-types.md:10-14]().

Sources: [skills/react-native-skills/README.md:15-166](), [skills/react-native-skills/AGENTS.md:76-162](), [skills/react-native-skills/rules/navigation-native-navigators.md:1-12]()

---

## Rule Sub-Pages
For detailed technical documentation on specific categories, refer to the following sections:
- **7.2 Core Rendering and List Performance**: Critical crash prevention and high-impact list recycling.
- **7.3 Animation and Scroll Performance**: Reanimated patterns and UI-thread scroll handling.
- **7.4 Navigation**: Native stack and tab configurations.
- **7.5 State Management and React Compiler**: Derived state patterns and compiler-safe Reanimated usage.
- **7.6 UI Patterns**: Native modals, menus, and styling conventions.

---

# Page: Core Rendering and List Performance

# Core Rendering and List Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/rules/list-performance-callbacks.md](skills/react-native-skills/rules/list-performance-callbacks.md)
- [skills/react-native-skills/rules/list-performance-images.md](skills/react-native-skills/rules/list-performance-images.md)
- [skills/react-native-skills/rules/list-performance-inline-objects.md](skills/react-native-skills/rules/list-performance-inline-objects.md)
- [skills/react-native-skills/rules/list-performance-item-expensive.md](skills/react-native-skills/rules/list-performance-item-expensive.md)
- [skills/react-native-skills/rules/list-performance-item-memo.md](skills/react-native-skills/rules/list-performance-item-memo.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/list-performance-virtualize.md](skills/react-native-skills/rules/list-performance-virtualize.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)

</details>



This page documents the **CRITICAL** core rendering rules (section 1 of the react-native-skills skill) and the **HIGH**-priority list performance rules (section 2). These two categories are the highest-impact rules in the skill: core rendering violations cause hard crashes, and list performance violations cause scroll jank and excessive memory use.

For the full list of rule categories and their priority levels, see [7.1](). For animation and scroll performance rules that also carry HIGH priority, see [7.3]().

---

## Core Rendering

**Impact: CRITICAL** — violations cause runtime crashes or broken UI in production.

Sources: [skills/react-native-skills/AGENTS.md:76-81]()

---

### Rule 1.1 — Never Use `&&` with Potentially Falsy Values

**Rule file:** [skills/react-native-skills/rules/rendering-no-falsy-and.md]() (referenced via [skills/react-native-skills/AGENTS.md:83-157]())

React Native differs from React on the web in a critical way: values like `0` and `""` (empty string) are falsy but still JSX-renderable. If they appear as children of a `<View>`, React Native attempts to render them as text nodes outside a `<Text>` component, causing a **hard crash in production** [skills/react-native-skills/AGENTS.md:87-91]().

The pattern `{value && <Component />}` is unsafe when `value` is a `string` or `number` [skills/react-native-skills/AGENTS.md:93-105]().

| Approach | Example | Safe? |
|---|---|---|
| `&&` with string/number | `{count && <Text>...</Text>}` | ❌ Crashes when `count === 0` |
| Ternary with `null` | `{count ? <Text>...</Text> : null}` | ✅ [skills/react-native-skills/AGENTS.md:110-118]() |
| Explicit boolean coercion | `{!!count && <Text>...</Text>}` | ✅ [skills/react-native-skills/AGENTS.md:123-131]() |
| Early return | `if (!count) return null` | ✅ (preferred) [skills/react-native-skills/AGENTS.md:133-146]() |

The rule recommends early returns as the clearest approach. The `react/jsx-no-leaked-render` rule from `eslint-plugin-react` can catch this automatically at lint time [skills/react-native-skills/AGENTS.md:152-156]().

---

### Rule 1.2 — Wrap Strings in Text Components

**Rule file:** [skills/react-native-skills/rules/rendering-text-in-text-component.md]() (referenced via [skills/react-native-skills/AGENTS.md:158-191]())

All string content must be wrapped in a `<Text>` component. A bare string as a direct child of a `<View>` produces a hard crash [skills/react-native-skills/AGENTS.md:160-162](). The fix is always to wrap the string: `<Text>Hello, {name}!</Text>`.

---

**Decision diagram — safe conditional rendering**

```mermaid
flowchart TD
    A["Value to conditionally render"] --> B{"Value type?"}
    B -->|"boolean" | C["Safe to use &&"]
    B -->|"string or number"| D{"Using && operator?"}
    D -->|"yes"| E["CRASH RISK\n0 or empty string renders as text node"]
    D -->|"no — ternary or early return"| F["Safe"]
    B -->|"object/array"| G["Safe to use && (falsy is null/undefined)"]
```

Sources: [skills/react-native-skills/AGENTS.md:83-157]()

---

## List Performance

**Impact: HIGH** — applies to all virtualized lists (`FlatList`, `LegendList`, `FlashList`).

The eight rules in this section address the main causes of scroll jank, excessive memory, and broken memoization in list components [skills/react-native-skills/AGENTS.md:26-34]().

**Rule overview**

| Rule ID | Rule Name | Impact |
|---|---|---|
| 2.1 | Avoid Inline Objects in `renderItem` | HIGH [skills/react-native-skills/rules/list-performance-inline-objects.md:3]() |
| 2.2 | Hoist Callbacks to the Root of Lists | MEDIUM/HIGH [skills/react-native-skills/rules/list-performance-callbacks.md:3-10]() |
| 2.3 | Keep List Items Lightweight | HIGH [skills/react-native-skills/rules/list-performance-item-expensive.md:3]() |
| 2.4 | Optimize List Performance with Stable Object References | CRITICAL [skills/react-native-skills/AGENTS.md:30]() |
| 2.5 | Pass Primitives to List Items for Memoization | HIGH [skills/react-native-skills/rules/list-performance-item-memo.md:3]() |
| 2.6 | Use a List Virtualizer for Any List | HIGH [skills/react-native-skills/rules/list-performance-virtualize.md:3]() |
| 2.7 | Use Compressed Images in Lists | HIGH [skills/react-native-skills/rules/list-performance-images.md:3]() |
| 2.8 | Use Item Types for Heterogeneous Lists | HIGH [skills/react-native-skills/rules/list-performance-item-types.md:3]() |

Sources: [skills/react-native-skills/AGENTS.md:21-34]()

---

### Rule 2.6 — Use a List Virtualizer for Any List

**Rule file:** [skills/react-native-skills/rules/list-performance-virtualize.md]()

`ScrollView` with `.map()` mounts all children immediately, which gets expensive quickly [skills/react-native-skills/rules/list-performance-virtualize.md:12-13](). For any list of items, use a virtualizer — preferably `LegendList` (`@legendapp/list`) or `FlashList` (`@shopify/flash-list`) [skills/react-native-skills/rules/list-performance-virtualize.md:10-11](). Virtualizers mount only visible items, reducing memory and mount time [skills/react-native-skills/rules/list-performance-virtualize.md:11-12]().

Key `LegendList` props to set:

| Prop | Purpose |
|---|---|
| `data` | The data array [skills/react-native-skills/rules/list-performance-virtualize.md:38]() |
| `renderItem` | Render function (wrap with `useCallback` if not using React Compiler) [skills/react-native-skills/rules/list-performance-virtualize.md:40]() |
| `keyExtractor` | Stable string key per item [skills/react-native-skills/rules/list-performance-virtualize.md:41]() |
| `estimatedItemSize` | Approximate item height for scroll estimation [skills/react-native-skills/rules/list-performance-virtualize.md:42]() |

Sources: [skills/react-native-skills/rules/list-performance-virtualize.md:1-68]()

---

### Rule 2.4 — Optimize List Performance with Stable Object References

**Rule file:** [skills/react-native-skills/rules/list-performance-function-references.md]() (referenced via [skills/react-native-skills/AGENTS.md:434-546]())

Virtualization engines use object reference equality to determine which items changed. If you `.map()` or `.filter()` data before passing it to a list, you produce new object references on every render — defeating the virtualizer's diffing entirely [skills/react-native-skills/AGENTS.md:441-447]().

**Correct pattern:** Pass the raw, stable data array directly. Push the dynamic computation inside each list item, using a Zustand selector to read only the slice of state that item needs [skills/react-native-skills/AGENTS.md:464-472]().

```mermaid
flowchart LR
    subgraph "Anti-pattern"
        AP1["Parent renders"] --> AP2["data.map() creates new objects"]
        AP2 --> AP3["List data prop changes reference"]
        AP3 --> AP4["All visible items re-render"]
    end

    subgraph "Correct pattern"
        CP1["Parent renders"] --> CP2["data={items} — stable references"]
        CP2 --> CP3["Virtualizer skips unchanged items"]
        CP3 --> CP4["Item reads specific state\nvia Zustand selector"]
    end
```

Sources: [skills/react-native-skills/AGENTS.md:434-546]()

---

### Rule 2.1 — Avoid Inline Objects in `renderItem`

**Rule file:** [skills/react-native-skills/rules/list-performance-inline-objects.md]()

Every object literal `{}` written inside `renderItem` creates a new reference on every call, breaking `memo()` shallow comparison [skills/react-native-skills/rules/list-performance-inline-objects.md:10-12]().

| What to avoid | Preferred alternative |
|---|---|
| `user={{ id: item.id, name: item.name }}` | `user={item}` or separate primitives [skills/react-native-skills/rules/list-performance-inline-objects.md:44-57]() |
| `style={{ backgroundColor: ... }}` | Hoist static style objects or derive inside the memoized child [skills/react-native-skills/rules/list-performance-inline-objects.md:60-91]() |

Sources: [skills/react-native-skills/rules/list-performance-inline-objects.md:1-98]()

---

### Rule 2.5 — Pass Primitives to List Items for Memoization

**Rule file:** [skills/react-native-skills/rules/list-performance-item-memo.md]()

`memo()` uses shallow equality. Primitive props (`string`, `number`, `boolean`) compare by value; object props compare by reference [skills/react-native-skills/rules/list-performance-item-memo.md:10-12](). Passing individual primitive fields makes `memo()` reliably skip re-renders [skills/react-native-skills/rules/list-performance-item-memo.md:30-50]().

For callbacks: instead of `onPress={() => handlePress(item.id)}` (new function per render), pass `id` as a primitive and define the handler inside the item [skills/react-native-skills/rules/list-performance-item-memo.md:62-77]().

Sources: [skills/react-native-skills/rules/list-performance-item-memo.md:1-83]()

---

### Rule 2.2 — Hoist Callbacks to the Root of Lists

**Rule file:** [skills/react-native-skills/rules/list-performance-callbacks.md]()

When passing callback functions to list items, create a single instance of the callback at the root of the list [skills/react-native-skills/rules/list-performance-callbacks.md:12-14](). Defining callbacks inside `renderItem` creates a new callback on each render, causing unnecessary re-renders of list items [skills/react-native-skills/rules/list-performance-callbacks.md:16-28]().

Sources: [skills/react-native-skills/rules/list-performance-callbacks.md:1-45]()

---

### Rule 2.3 — Keep List Items Lightweight

**Rule file:** [skills/react-native-skills/rules/list-performance-item-expensive.md]()

List items should be as inexpensive as possible. Minimize hooks, avoid queries, and limit React Context access [skills/react-native-skills/rules/list-performance-item-expensive.md:10-11](). Virtualized lists render many items during scroll; expensive items cause jank [skills/react-native-skills/rules/list-performance-item-expensive.md:11-12]().

**Guidelines for list item components:**
- No queries or data fetching [skills/react-native-skills/rules/list-performance-item-expensive.md:87]()
- No expensive computations (move to parent) [skills/react-native-skills/rules/list-performance-item-expensive.md:88]()
- Prefer Zustand selectors over React Context to prevent unnecessary re-renders [skills/react-native-skills/rules/list-performance-item-expensive.md:67-82]()
- Accept pre-computed primitive props [skills/react-native-skills/rules/list-performance-item-expensive.md:91]()

Sources: [skills/react-native-skills/rules/list-performance-item-expensive.md:1-95]()

---

### Rule 2.8 — Use Item Types for Heterogeneous Lists

**Rule file:** [skills/react-native-skills/rules/list-performance-item-types.md]()

When a list has different item layouts (messages, images, headers), use a `type` field and provide `getItemType` to the list [skills/react-native-skills/rules/list-performance-item-types.md:10-11](). This puts items into separate recycling pools so components are never recycled into a different type, preventing layout thrashing [skills/react-native-skills/rules/list-performance-item-types.md:11-13]().

```mermaid
flowchart TD
    subgraph "Without getItemType"
        W1["Single recycling pool"]
        W1 --> W2["Header recycled into Image slot"]
        W2 --> W3["Layout thrash/Resize jank"]
    end

    subgraph "With getItemType"
        G1["Pool: 'header'"] --> G2["Header components"]
        G3["Pool: 'message'"] --> G4["Message components"]
        G5["Pool: 'image'"] --> G6["Image components"]
    end
```

Key props used together:
- `getItemType`: Routes items into separate recycling pools [skills/react-native-skills/rules/list-performance-item-types.md:54]()
- `getEstimatedItemSize`: Provides accurate estimates per type [skills/react-native-skills/rules/list-performance-item-types.md:76-77]()
- `recycleItems`: Enables the recycling behavior [skills/react-native-skills/rules/list-performance-item-types.md:65]()

Sources: [skills/react-native-skills/rules/list-performance-item-types.md:1-105]()

---

### Rule 2.7 — Use Compressed Images in Lists

**Rule file:** [skills/react-native-skills/rules/list-performance-images.md]()

Always load compressed, appropriately-sized images in lists [skills/react-native-skills/rules/list-performance-images.md:10-11](). Full-resolution images consume excessive memory and cause scroll jank [skills/react-native-skills/rules/list-performance-images.md:11-12](). Request images at 2x the display size for retina screens (e.g., 200x200 for a 100x100 thumbnail) [skills/react-native-skills/rules/list-performance-images.md:35-36]().

Sources: [skills/react-native-skills/rules/list-performance-images.md:1-54]()

---

## Relationship Between Rules

The diagram below shows how the list performance rules interact at the component boundary.

```mermaid
flowchart TD
    subgraph "List Parent Component"
        D["data: stable array\n(Rule 2.4)"]
        CB["onPress callback\nuseCallback at root\n(Rule 2.2)"]
        RI["renderItem\nno inline objects\n(Rule 2.1)\ngetItemType\n(Rule 2.8)"]
    end

    subgraph "Virtualizer"
        LG["LegendList / FlashList\n(Rule 2.6)"]
        POOL["Per-type recycling pools\n(Rule 2.8)"]
    end

    subgraph "List Item Component — memo()"
        PRIM["Primitive props only\n(Rule 2.5)"]
        LIGHT["No queries, minimal hooks\n(Rule 2.3)"]
        IMG["Compressed image URLs\n(Rule 2.7)"]
    end

    D --> LG
    RI --> LG
    LG --> POOL
    POOL --> PRIM
    CB --> PRIM
    PRIM --> LIGHT
    LIGHT --> IMG
```

Sources: [skills/react-native-skills/AGENTS.md:26-34](), [skills/react-native-skills/rules/list-performance-virtualize.md](), [skills/react-native-skills/rules/list-performance-item-types.md]()

---

# Page: Animation and Scroll Performance

# Animation and Scroll Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/metadata.json](skills/react-native-skills/metadata.json)
- [skills/react-native-skills/rules/_template.md](skills/react-native-skills/rules/_template.md)
- [skills/react-native-skills/rules/animation-derived-value.md](skills/react-native-skills/rules/animation-derived-value.md)
- [skills/react-native-skills/rules/animation-gesture-detector-press.md](skills/react-native-skills/rules/animation-gesture-detector-press.md)
- [skills/react-native-skills/rules/animation-gpu-properties.md](skills/react-native-skills/rules/animation-gpu-properties.md)
- [skills/react-native-skills/rules/design-system-compound-components.md](skills/react-native-skills/rules/design-system-compound-components.md)
- [skills/react-native-skills/rules/fonts-config-plugin.md](skills/react-native-skills/rules/fonts-config-plugin.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)

</details>



This page documents the **Animation** (section 3, HIGH priority) and **Scroll Performance** (section 4, HIGH priority) rule categories within the `react-native-skills` skill. These rules govern how animations should be implemented using `react-native-reanimated` and `react-native-gesture-handler`, and how scroll events should be tracked without causing render thrashing.

For the full list of rule categories in this skill, see [7.1](). For navigation-related performance, see [7.4](). For list-specific scroll optimization, see [7.2]().

---

## Rule Overview

| ID  | Rule | Impact | Source File |
|-----|------|--------|-------------|
| 3.1 | Animate Transform and Opacity Instead of Layout Properties | HIGH | `animation-gpu-properties.md` |
| 3.2 | Prefer `useDerivedValue` Over `useAnimatedReaction` | MEDIUM | `animation-derived-value.md` |
| 3.3 | Use `GestureDetector` for Animated Press States | MEDIUM | `animation-gesture-detector-press.md` |
| 4.1 | Never Track Scroll Position in `useState` | HIGH | `scroll-position-no-state.md` |

Sources: [skills/react-native-skills/AGENTS.md:35-40](), [skills/react-native-skills/rules/animation-gpu-properties.md:1-6](), [skills/react-native-skills/rules/animation-derived-value.md:1-6](), [skills/react-native-skills/rules/animation-gesture-detector-press.md:1-6]()

---

## How These Rules Relate

The following diagram maps the animation and scroll rules to the specific APIs and thread boundaries they involve.

**Rule-to-API Mapping**

```mermaid
graph TD
    subgraph "Animation Rules (Section 3)"
        R31["Rule 3.1\n(animation-gpu-properties.md)"]
        R32["Rule 3.2\n(animation-derived-value.md)"]
        R33["Rule 3.3\n(animation-gesture-detector-press.md)"]
    end

    subgraph "Scroll Rule (Section 4)"
        R41["Rule 4.1\n(scroll-position-no-state.md)"]
    end

    subgraph "react-native-reanimated"
        useAnimatedStyle["useAnimatedStyle()"]
        useSharedValue["useSharedValue()"]
        useDerivedValue["useDerivedValue()"]
        useAnimatedReaction["useAnimatedReaction()"]
        useAnimatedScrollHandler["useAnimatedScrollHandler()"]
        withTiming["withTiming()"]
        interpolate["interpolate()"]
    end

    subgraph "react-native-gesture-handler"
        GestureDetector["GestureDetector"]
        GestureTap["Gesture.Tap()"]
    end

    R31 --> useAnimatedStyle
    R31 --> withTiming
    R32 --> useDerivedValue
    R32 -.->|"avoid for derivation"| useAnimatedReaction
    R33 --> GestureDetector
    R33 --> GestureTap
    R33 --> useSharedValue
    R33 --> interpolate
    R41 --> useSharedValue
    R41 --> useAnimatedScrollHandler
    R41 -.->|"avoid"| useState["useState (React)"]
```

Sources: [skills/react-native-skills/rules/animation-gpu-properties.md:15-25](), [skills/react-native-skills/rules/animation-derived-value.md:38-47](), [skills/react-native-skills/rules/animation-gesture-detector-press.md:49-88](), [skills/react-native-skills/AGENTS.md:857-1160]()

---

## Rule 3.1 — Animate Transform and Opacity Instead of Layout Properties

**Impact: HIGH** — GPU-accelerated animations, no layout recalculation.

Animating `width`, `height`, `top`, `left`, `margin`, or `padding` causes the layout engine to recalculate geometry on every animation frame. The `transform` and `opacity` properties are composited on the GPU and bypass layout entirely.

**Property classification:**

| Property | Thread | Layout Recalculation | Use For |
|----------|--------|----------------------|---------|
| `transform` (translate, scale, rotate) | GPU | No | Slide, scale, rotate animations |
| `opacity` | GPU | No | Fade animations |
| `height`, `width` | JS/UI | **Yes** | Avoid in animations |
| `top`, `left`, `margin`, `padding` | JS/UI | **Yes** | Avoid in animations |

**Collapsible panel pattern** — instead of animating `height`, animate `scaleY` with a fixed height and `transformOrigin: 'top'`:

[skills/react-native-skills/rules/animation-gpu-properties.md:29-45]()

**Slide-in pattern** — use `translateY` combined with `opacity`:

[skills/react-native-skills/rules/animation-gpu-properties.md:50-63]()

Both correct patterns use `useAnimatedStyle()` and `withTiming()` from `react-native-reanimated`, applying only GPU-composited properties.

Sources: [skills/react-native-skills/rules/animation-gpu-properties.md:8-66](), [skills/react-native-skills/AGENTS.md:864-923]()

---

## Rule 3.2 — Prefer `useDerivedValue` Over `useAnimatedReaction`

**Impact: MEDIUM** — cleaner code, automatic dependency tracking.

`useAnimatedReaction` exists for **side effects** (triggering haptics, calling `runOnJS`, logging). When the goal is computing one shared value from another, `useDerivedValue` is the correct tool: it is declarative, tracks its dependencies automatically, and returns a `SharedValue` that can be consumed directly.

**Decision diagram:**

```mermaid
flowchart TD
    Q{"Does the animation\nworklet produce\na new value?"}
    Q -->|"Yes"| useDerivedValue["useDerivedValue()\nautomatically tracks deps\nreturns SharedValue"]
    Q -->|"No (side effect only)"| useAnimatedReaction["useAnimatedReaction()\nhaptics, runOnJS, logging"]
```

**Incorrect pattern** — using `useAnimatedReaction` to write to a second `useSharedValue`:

[skills/react-native-skills/rules/animation-derived-value.md:17-33]()

**Correct pattern** — `useDerivedValue` reads `progress.get()` and returns the derived value directly:

[skills/react-native-skills/rules/animation-derived-value.md:37-47]()

Note: `.get()` is used on shared values rather than `.value` for React Compiler compatibility (see [7.5]() for the React Compiler rules).

Sources: [skills/react-native-skills/rules/animation-derived-value.md:8-54](), [skills/react-native-skills/AGENTS.md:925-975]()

---

## Rule 3.3 — Use `GestureDetector` for Animated Press States

**Impact: MEDIUM** — UI thread animations, smoother press feedback.

`Pressable`'s `onPressIn`/`onPressOut` callbacks execute on the **JS thread**. When they update a `useSharedValue`, there is a round-trip from the UI thread to the JS thread and back before the animation can begin. Using `GestureDetector` with `Gesture.Tap()` runs the press callbacks as **worklets** directly on the UI thread, eliminating that round-trip.

**Thread comparison:**

```mermaid
sequenceDiagram
    participant UI as "UI Thread"
    participant JS as "JS Thread"
    participant GPU as "GPU"

    Note over UI,GPU: Pressable (onPressIn) — incorrect pattern
    UI->>JS: "onPressIn event"
    JS->>JS: "scale.value = withTiming(0.95)"
    JS->>UI: "schedule animation"
    UI->>GPU: "composite frame"

    Note over UI,GPU: GestureDetector (onBegin worklet) — correct pattern
    UI->>UI: "onBegin worklet: pressed.set(withTiming(1))"
    UI->>GPU: "composite frame (no JS hop)"
```

**Correct implementation structure using `GestureDetector`:**

The `AnimatedButton` in [skills/react-native-skills/rules/animation-gesture-detector-press.md:48-88]() demonstrates the pattern:

1. A single `useSharedValue(0)` named `pressed` stores the **state** (0 = not pressed, 1 = pressed), not the visual value.
2. `Gesture.Tap()` is constructed with `.onBegin()`, `.onFinalize()`, and `.onEnd()` handlers.
3. `.onBegin()` calls `pressed.set(withTiming(1))` — runs as a UI thread worklet.
4. `.onFinalize()` calls `pressed.set(withTiming(0))`.
5. `.onEnd()` calls `runOnJS(onPress)()` to bridge back to JS for the callback.
6. `useAnimatedStyle()` derives the visual `scale` from `pressed.get()` via `interpolate`.

**Key conventions:**

| Convention | Reason |
|------------|--------|
| Store press *state* (0/1), not visual value | Keeps shared value as ground truth |
| Use `.set()` / `.get()` (not `.value`) | React Compiler compatibility |
| Use `runOnJS()` for JS callbacks from worklets | Worklets cannot directly call JS functions |
| Use `interpolate` to map state → visual | Decouples state from visual representation |

Sources: [skills/react-native-skills/rules/animation-gesture-detector-press.md:8-96](), [skills/react-native-skills/AGENTS.md:977-1071]()

---

## Rule 4.1 — Never Track Scroll Position in `useState`

**Impact: HIGH** — prevents render thrashing during scroll.

Scroll events from `ScrollView` can fire at up to 60–120 times per second. Calling a `useState` setter inside the scroll handler triggers a full React re-render on every event, causing dropped frames and jank.

**Tracking method comparison:**

| Method | Re-renders | Use When |
|--------|-----------|----------|
| `useState` + `setScrollY` | On every scroll event | **Never** |
| `useSharedValue` + `useAnimatedScrollHandler` | Zero (UI thread only) | Scroll-driven animations |
| `useRef` + `.current` | Zero | Reading scroll position on demand (non-reactive) |

**Decision flow:**

```mermaid
flowchart TD
    Q1{"Do you need scroll\nposition for animation?"}
    Q1 -->|"Yes"| Q2{"Needs to drive\nReact re-render?"}
    Q1 -->|"No"| REF["useRef(0)\nonScroll writes to\nscrollY.current"]
    Q2 -->|"No (animate on UI thread)"| SHARED["useSharedValue(0)\nuseAnimatedScrollHandler\nAnimated.ScrollView"]
    Q2 -->|"Yes"| AVOID["Avoid — restructure\nto remove the dependency\nor use useDerivedValue"]
```

Sources: [skills/react-native-skills/AGENTS.md:1074-1158]()

---

## Source Rule Files

Each rule in this section maps to a dedicated markdown file under `skills/react-native-skills/rules/`:

| Rule | File |
|------|------|
| 3.1 | [skills/react-native-skills/rules/animation-gpu-properties.md]() |
| 3.2 | [skills/react-native-skills/rules/animation-derived-value.md]() |
| 3.3 | [skills/react-native-skills/rules/animation-gesture-detector-press.md]() |
| 4.1 | Section 4 in [skills/react-native-skills/AGENTS.md]() |

These files are compiled by the build pipeline into `skills/react-native-skills/AGENTS.md` at sections 3 and 4. For details on the build process, see [4.10]().

---

# Page: Navigation

# Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)

</details>



This page documents the Navigation category of the `react-native-skills` skill. It covers **rule 5.1: Use Native Navigators for Navigation** with an impact rating of **HIGH**. The rule governs which navigation libraries to use for stack and tab navigation in React Native and Expo applications, emphasizing native performance over JS-based implementations.

For context on how this rule fits into the broader skill, see the skill overview at [7.1](). For UI-adjacent patterns such as native modals, menus, and safe area handling, see [7.6]().

---

## Rule 5.1: Use Native Navigators for Navigation

**Impact: HIGH** — Native transitions and gestures run on the UI thread rather than the JS thread, yielding platform-appropriate behavior and smoother performance.

The core principle: prefer native navigator implementations over their JS-based equivalents. Native navigators delegate to platform APIs (`UINavigationController` on iOS, `Fragment` on Android), which brings correct system behavior—large title animations, hardware back gesture handling, accessibility integration, and proper safe area management—without custom JS implementations.

Sources: [skills/react-native-skills/rules/navigation-native-navigators.md:1-12](), [skills/react-native-skills/AGENTS.md:41-42]()

---

## Stack Navigation

**Navigator decision map — Stack Navigation:**

```mermaid
flowchart TD
    Q["Stack navigator needed?"]
    Q --> RN["Using react-navigation directly?"]
    Q --> ER["Using expo-router?"]

    RN --> WRONG_STACK["@react-navigation/stack\n(createStackNavigator)\nAVOID — JS-based"]
    RN --> CORRECT_STACK["@react-navigation/native-stack\n(createNativeStackNavigator)\nPREFERRED"]

    ER --> EXPO_STACK["expo-router Stack component\nUses native-stack by default\nPREFERRED"]
```

Sources: [skills/react-native-skills/rules/navigation-native-navigators.md:14-15](), [skills/react-native-skills/rules/navigation-native-navigators.md:22-65]()

| Scenario | Avoid | Use Instead |
|---|---|---|
| react-navigation stack | `createStackNavigator` from `@react-navigation/stack` | `createNativeStackNavigator` from `@react-navigation/native-stack` |
| expo-router stack | N/A — default `Stack` is already native | `Stack` from `expo-router` |

The `createStackNavigator` implementation animates screens entirely in JS, producing JS-thread-bound transitions. `createNativeStackNavigator` uses native `UINavigationController` / `FragmentTransaction` for GPU-composited transitions.

Sources: [skills/react-native-skills/rules/navigation-native-navigators.md:25-54]()

---

## Tab Navigation

**Navigator decision map — Tab Navigation:**

```mermaid
flowchart TD
    Q2["Tab navigator needed?"]
    Q2 --> RN2["Using react-navigation directly?"]
    Q2 --> ER2["Using expo-router?"]

    RN2 --> WRONG_TAB["@react-navigation/bottom-tabs\n(createBottomTabNavigator)\nAVOID — JS-based"]
    RN2 --> CORRECT_TAB["@bottom-tabs/react-navigation\n(createNativeBottomTabNavigator)\nPREFERRED"]

    ER2 --> EXPO_TAB["expo-router/unstable-native-tabs\n(NativeTabs)\nPREFERRED"]
```

Sources: [skills/react-native-skills/rules/navigation-native-navigators.md:17-18](), [skills/react-native-skills/rules/navigation-native-navigators.md:69-135]()

| Scenario | Avoid | Use Instead |
|---|---|---|
| react-navigation tabs | `createBottomTabNavigator` from `@react-navigation/bottom-tabs` | `createNativeBottomTabNavigator` from `@bottom-tabs/react-navigation` |
| expo-router tabs | `Tabs` from `expo-router` (JS-based) | `NativeTabs` from `expo-router/unstable-native-tabs` |

### Tab Icon Specification

Native bottom tabs require icons specified as system identifiers rather than rendering React components:

- **iOS**: `sfSymbol` property with SF Symbols names (e.g., `'house'`).
- **Android**: `md` property for Material Design icons.

In `NativeTabs` for Expo Router, icons are defined via the `NativeTabs.Trigger.Icon` component:
` <NativeTabs.Trigger.Icon sf='house.fill' md='home' />`

Sources: [skills/react-native-skills/rules/navigation-native-navigators.md:99-108](), [skills/react-native-skills/rules/navigation-native-navigators.md:126-130]()

### Safe Area Behavior with Native Tabs

When using native tabs, `contentInsetAdjustmentBehavior` is automatically enabled on the first `ScrollView` at the root of each tab screen. This ensures content scrolls correctly behind the translucent tab bar. To opt out, set `disableAutomaticContentInsets` on the `NativeTabs.Trigger`.

Sources: [skills/react-native-skills/rules/navigation-native-navigators.md:137-141]()

---

## Native Header Options

Prefer native header options over custom header components. A custom `header` prop bypasses native rendering and loses built-in features.

**Comparison table:**

| Approach | Header rendering | Large titles | Search bar | Blur/safe area |
|---|---|---|---|---|
| `header: () => <CustomHeader />` | JS/React | Manual only | Manual only | Manual only |
| Native `options` object | Native platform | Automatic (iOS) | Native (iOS) | Automatic |

**Native header options to use:**

| Option | Purpose |
|---|---|
| `title` | Screen title string |
| `headerLargeTitleEnabled` | iOS large title (collapses on scroll) |
| `headerSearchBarOptions` | Native iOS search bar in header |

Sources: [skills/react-native-skills/rules/navigation-native-navigators.md:142-173]()

---

## Why Native Navigators

```mermaid
graph LR
    subgraph "JS-based navigators"
        JS_ANIM["Transitions animated\nin JS thread"]
        JS_GESTURE["Gestures handled\nin JS thread"]
        JS_HEADER["Headers rendered\nas React components"]
    end

    subgraph "Native navigators"
        N_ANIM["Transitions via\nUINavigationController / Fragment\n(UI thread, GPU-composited)"]
        N_GESTURE["Back gesture via\nplatform gesture system"]
        N_HEADER["Headers rendered\nnatively (large titles,\nsearch bars, blur)"]
        N_A11Y["Platform accessibility\nfeatures automatic"]
        N_SAFE["Safe area + PiP\nhandled automatically"]
    end

    JS_ANIM -.->|"replace with"| N_ANIM
    JS_GESTURE -.->|"replace with"| N_GESTURE
    JS_HEADER -.->|"replace with"| N_HEADER
```

Sources: [skills/react-native-skills/rules/navigation-native-navigators.md:175-182]()

---

## Rule Source Location

This rule is defined in a single rule file and compiled into the skill's `AGENTS.md` output:

| Artifact | Path |
|---|---|
| Rule source | [skills/react-native-skills/rules/navigation-native-navigators.md]() |
| Compiled output (Section 5) | [skills/react-native-skills/AGENTS.md:41-42]() |

The rule file carries the tags `navigation`, `react-navigation`, `expo-router`, `native-stack`, and `tabs`. It is processed by the build pipeline described in [4.10]() into the final skill documentation.

Sources: [skills/react-native-skills/rules/navigation-native-navigators.md:1-6]()

---

# Page: State Management and React Compiler

# State Management and React Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/react-compiler-destructure-functions.md](skills/react-native-skills/rules/react-compiler-destructure-functions.md)
- [skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md](skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)

</details>



This page documents the **React State** (section 6), **State Architecture** (section 7), and **React Compiler** (section 8) rule categories from the `react-native-skills` skill. All six rules carry a MEDIUM priority rating. The rules cover how to structure `useState` correctly, how to define state that represents real ground truth, and two compatibility requirements when the React Compiler is enabled.

For animation and scroll state—including Reanimated shared values in the context of scroll position—see [Animation and Scroll Performance](#7.3). For navigation-related state, see [Navigation](#7.4). For the overall skill structure and rule category index, see [Skill Overview and Rule Categories](#7.1).

---

## Rule Map

The following diagram shows how the six rules in this page are organized by category and maps each rule to its source file.

**Diagram: Rules by category and source file**

```mermaid
graph TD
    subgraph "Section 6: React State (MEDIUM)"
        R61["6.1 Minimize State Variables\nand Derive Values"]
        R62["6.2 Use fallback state\ninstead of initialState"]
        R63["6.3 useState Dispatch updaters\nfor State That Depends on Current Value"]
    end

    subgraph "Section 7: State Architecture (MEDIUM)"
        R71["7.1 State Must Represent\nGround Truth"]
    end

    subgraph "Section 8: React Compiler (MEDIUM)"
        R81["8.1 Destructure Functions\nEarly in Render"]
        R82["8.2 Use .get() and .set()\nfor Reanimated Shared Values"]
    end

    R61 --> F61["react-state-minimize.md"]
    R62 --> F62["react-state-fallback.md"]
    R63 --> F63["react-state-dispatcher.md"]
    R71 --> F71["state-ground-truth.md"]
    R81 --> F81["react-compiler-destructure-functions.md"]
    R82 --> F82["react-compiler-reanimated-shared-values.md"]
```

Sources: [skills/react-native-skills/AGENTS.md:43-51]()

---

## React State Rules (Section 6)

These three rules govern how `useState` should be used in React Native components.

### 6.1 — Minimize State Variables and Derive Values

**Rule file:** [skills/react-native-skills/rules/react-state-minimize.md]() (Note: File referenced in [skills/react-native-skills/AGENTS.md:44]())

Store only the minimal source of truth in state. Any value that can be computed from existing state or props should be derived during render, not stored separately in `useState`.

Storing derived values creates two failure modes:
- **Unnecessary re-renders** — `useEffect`-based syncing fires a second render on every change.
- **State drift** — The stored derived value can go stale if the sync logic is incomplete.

| Pattern | Mechanism | Problem |
|---|---|---|
| Store `total` and `itemCount` in state, sync via `useEffect` | Two extra state variables, one `useEffect` | Sync delay; double render on `items` change |
| Compute `total` and `itemCount` inline during render | No state, no effect | Always in sync; zero extra renders |

The rule applies to any value computable from props or other state—sums, lengths, concatenations, formatted strings, boolean flags derived from data.

Sources: [skills/react-native-skills/AGENTS.md:44]()

---

### 6.2 — Use Fallback State Instead of `initialState`

**Rule file:** [skills/react-native-skills/rules/react-state-fallback.md]() (Note: File referenced in [skills/react-native-skills/AGENTS.md:45]())

Initialize `useState` with `undefined` and use nullish coalescing (`??`) to fall back to a parent prop or server value. This separates two distinct concerns:

- **State** = the user's explicit choice (absent until they interact)
- **Display value** = `_localState ?? fallbackFromParent`

**Why not `useState(defaultEnabled)`?**

Passing a default value to `useState` captures it only on mount. If the parent prop later changes (e.g., a server refetch returns a new default), the component shows a stale value. With `undefined` as initial state, the fallback expression `_enabled ?? defaultEnabled` re-evaluates on every render, automatically picking up the new parent value until the user makes a choice.

**Diagram: Fallback state data flow**

```mermaid
flowchart LR
    parent["Parent / Server Value\n(e.g. fallbackEnabled prop)"]
    localState["_enabled\nuseState(undefined)"]
    display["enabled\n_enabled ?? fallbackEnabled"]
    ui["Switch component\nvalue={enabled}"]

    parent -->|"read on every render"| display
    localState -->|"overrides when not undefined"| display
    display --> ui
    ui -->|"onValueChange → setEnabled"| localState
```

The prefix convention `_enabled` signals that `_enabled` is an internal, possibly `undefined` value that is never rendered directly.

Sources: [skills/react-native-skills/AGENTS.md:45]()

---

### 6.3 — `useState` Dispatch Updaters for State That Depends on Current Value

**Rule file:** [skills/react-native-skills/rules/react-state-dispatcher.md]() (Note: File referenced in [skills/react-native-skills/AGENTS.md:46]())

When computing the next state from the current state inside a callback, use the functional form of the setter: `setState(prev => ...)`. Reading the state variable directly inside the callback captures a stale closure.

| Scenario | Correct pattern |
|---|---|
| Next state depends on previous state (e.g., toggle, increment) | `setState(prev => prev + 1)` |
| Next state is an object; skip re-render if unchanged | `setState(prev => prev?.x === x ? prev : { x, y })` |
| Next state is a primitive; no dependency on previous | `setState(newValue)` directly |

The functional updater also enables React to batch updates correctly and, for object state, allows returning `prev` unchanged to skip the re-render entirely.

Sources: [skills/react-native-skills/AGENTS.md:46]()

---

## State Architecture (Section 7)

### 7.1 — State Must Represent Ground Truth

**Rule file:** [skills/react-native-skills/rules/state-ground-truth.md]() (Note: File referenced in [skills/react-native-skills/AGENTS.md:48]())

Both `useState` variables and Reanimated `useSharedValue` instances should store the actual *state* of something—not derived visual properties. Visual properties (scale, opacity, translateY) should be computed from state using arithmetic or `interpolate`.

**Diagram: Ground truth state vs. derived visuals**

```mermaid
flowchart LR
    subgraph "Incorrect"
        scaleShared["useSharedValue(1)\nscale = 1 or 0.95"]
        animStyle1["useAnimatedStyle\ntransform: scale.get()"]
        scaleShared --> animStyle1
    end

    subgraph "Correct"
        pressedShared["useSharedValue(0)\npressed = 0 or 1"]
        interp["interpolate(pressed.get(), [0,1], [1,0.95])"]
        animStyle2["useAnimatedStyle\ntransform: scale"]
        pressedShared --> interp --> animStyle2
    end
```

Storing the logical state (`pressed`, `isOpen`, `progress`) rather than the visual output (`scale = 0.95`) yields concrete benefits:

| Benefit | Explanation |
|---|---|
| **Single source of truth** | `pressed = 1` describes what is happening; scale is a consequence |
| **Easier to extend** | A second animation property (opacity, rotation) just adds another `interpolate` on the same shared value |
| **Debuggability** | `pressed: 1` is immediately meaningful; `scale: 0.95` requires context |
| **Reusability** | One shared value can drive multiple animated properties |

The same principle applies to React state: storing `isExpanded` as a boolean and computing `height` from it is correct; storing both `isExpanded` and `height` creates redundant state.

Sources: [skills/react-native-skills/AGENTS.md:48]()

---

## React Compiler Rules (Section 8)

These two rules apply **only when the React Compiler is enabled** in your project. The React Compiler automatically memoizes components and hooks, but it has specific constraints around how references and property accesses are tracked.

### 8.1 — Destructure Functions Early in Render

**Rule file:** [skills/react-native-skills/rules/react-compiler-destructure-functions.md:1-51]()

Destructure functions from hook return objects at the top of the component function, rather than accessing them via dot notation inside callbacks [skills/react-native-skills/rules/react-compiler-destructure-functions.md:12-14](). The React Compiler caches based on the variables captured in a closure. If a closure captures an object (e.g., `router`, `props`), the cache key is the object reference, which changes every render—breaking memoization [skills/react-native-skills/rules/react-compiler-destructure-functions.md:24-28]().

**Diagram: Cache key comparison**

```mermaid
flowchart TD
    subgraph "Incorrect: dotting inside callback"
        routerObj["const router = useRouter()\n(new object each render)"]
        callback1["handlePress closure\ncaptures: props, router"]
        cacheKey1["Cache key:\nprops (object) + router (object)\nboth change every render"]
        routerObj --> callback1 --> cacheKey1
    end

    subgraph "Correct: destructure early"
        pushFn["const { push } = useRouter()\n(stable function reference)"]
        onSaveFn["function SaveButton({ onSave })\n(destructured prop)"]
        callback2["handlePress closure\ncaptures: onSave, push"]
        cacheKey2["Cache key:\nonSave (stable) + push (stable)\nmemoization works correctly"]
        pushFn --> callback2
        onSaveFn --> callback2
        callback2 --> cacheKey2
    end
```

The rule applies to any hook that returns an object of functions: `useRouter` from `expo-router`, `useNavigation`, custom hooks, etc. Props should also be destructured in the function signature rather than accessed as `props.onSave` [skills/react-native-skills/rules/react-compiler-destructure-functions.md:39-48]().

Sources: [skills/react-native-skills/rules/react-compiler-destructure-functions.md:1-51](), [skills/react-native-skills/AGENTS.md:50]()

---

### 8.2 — Use `.get()` and `.set()` for Reanimated Shared Values

**Rule file:** [skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md:1-49]()

When the React Compiler is enabled, access Reanimated shared values via `.get()` and `.set()` instead of reading or writing `.value` directly [skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md:10-12](). The compiler cannot track property access on mutable objects; `.value` reads and writes opt the component out of compiler optimization [skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md:23-26]().

| API | React Compiler compatible | Notes |
|---|---|---|
| `count.value` (read) | ❌ | Opts out of compiler [skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md:23]() |
| `count.value = x` (write) | ❌ | Opts out of compiler [skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md:23]() |
| `count.get()` | ✅ | Explicit read, compiler-safe [skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md:39]() |
| `count.set(x)` | ✅ | Explicit write, compiler-safe [skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md:39]() |

This affects all usages of `useSharedValue` return values, including inside `useAnimatedStyle`, `useDerivedValue`, and gesture callbacks.

Sources: [skills/react-native-skills/rules/react-compiler-reanimated-shared-values.md:1-49](), [skills/react-native-skills/AGENTS.md:51]()

---

## Rule Summary

| Rule ID | Rule | Category | Applies when |
|---|---|---|---|
| 6.1 | Minimize state variables; derive values during render | React State | Always |
| 6.2 | Use `undefined` initial state with `??` fallback | React State | Always |
| 6.3 | Use `setState(prev => ...)` for state depending on current value | React State | Always |
| 7.1 | State stores logical ground truth; visuals are derived | State Architecture | Always (including `useSharedValue`) |
| 8.1 | Destructure functions at top of render scope | React Compiler | Only with React Compiler enabled |
| 8.2 | Use `.get()` / `.set()` on Reanimated shared values | React Compiler | Only with React Compiler enabled |

Sources: [skills/react-native-skills/AGENTS.md:43-51]()

---

# Page: UI Patterns

# UI Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/monorepo-native-deps-in-app.md](skills/react-native-skills/rules/monorepo-native-deps-in-app.md)
- [skills/react-native-skills/rules/monorepo-single-dependency-versions.md](skills/react-native-skills/rules/monorepo-single-dependency-versions.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)

</details>



This page documents the **User Interface** (MEDIUM), **Design System** (MEDIUM), **Monorepo** (LOW), **Third-Party Dependencies** (LOW), **JavaScript** (LOW), and **Fonts** (LOW) rule categories of the `react-native-skills` skill. These categories cover sections 9–14 in the compiled `AGENTS.md` output.

For rules about animations and scroll performance, see [7.3](). For navigation patterns, see [7.4](). For state management and React Compiler rules, see [7.5](). For the skill's top-level overview and full rule index, see [7.1]().

---

## Rule Source Files and Categories

**Source-to-category mapping diagram:**

```mermaid
graph TD
  subgraph "User Interface (MEDIUM)"
    ui_measure["ui-measure-views.md"]
    ui_styling["ui-styling.md"]
    ui_content_inset["ui-scrollview-content-inset.md"]
    ui_safe_area["ui-safe-area-scroll.md"]
    ui_expo_image["ui-expo-image.md"]
    ui_gallery["ui-image-gallery.md"]
    ui_menus["ui-menus.md"]
    ui_modals["ui-native-modals.md"]
    ui_pressable["ui-pressable.md"]
  end
  subgraph "Design System (MEDIUM)"
    ds_compound["design-system-compound-components.md"]
  end
  subgraph "Monorepo (LOW)"
    mono_native["monorepo-native-deps-in-app.md"]
    mono_versions["monorepo-single-dependency-versions.md"]
  end
  subgraph "Third-Party Dependencies (LOW)"
    imports["imports-design-system-folder.md"]
  end
  subgraph "JavaScript (LOW)"
    js_intl["js-hoist-intl.md"]
  end
  subgraph "Fonts (LOW)"
    fonts["fonts-config-plugin.md"]
  end
  subgraph "Output"
    agents["skills/react-native-skills/AGENTS.md\n(sections 9-14)"]
  end
  ui_measure & ui_styling & ui_content_inset & ui_safe_area --> agents
  ui_expo_image & ui_gallery & ui_menus & ui_modals & ui_pressable --> agents
  ds_compound & mono_native & mono_versions & imports & js_intl & fonts --> agents
```

Sources: [skills/react-native-skills/AGENTS.md:52-73]()

---

## Quick Reference

| Rule ID | Title | Impact | Key API |
|---------|-------|--------|---------|
| 9.1 | Measuring View Dimensions | MEDIUM | `useLayoutEffect`, `onLayout`, `getBoundingClientRect` |
| 9.2 | Modern React Native Styling Patterns | MEDIUM | `borderCurve`, `gap`, `boxShadow`, `experimental_backgroundImage` |
| 9.3 | Use `contentInset` for Dynamic ScrollView Spacing | LOW | `contentInset`, `scrollIndicatorInsets` |
| 9.4 | Use `contentInsetAdjustmentBehavior` for Safe Areas | MEDIUM | `contentInsetAdjustmentBehavior="automatic"` |
| 9.5 | Use `expo-image` for Optimized Images | HIGH | `Image` from `expo-image` |
| 9.6 | Use Galeria for Image Galleries and Lightbox | MEDIUM | `Galeria`, `Galeria.Image` from `@nandorojo/galeria` |
| 9.7 | Use Native Menus for Dropdowns and Context Menus | HIGH | `DropdownMenu`, `ContextMenu` from `zeego` |
| 9.8 | Use Native Modals Over JS-Based Bottom Sheets | HIGH | `<Modal presentationStyle="formSheet" />` |
| 9.9 | Use Pressable Instead of Touchable Components | LOW | `Pressable` from `react-native` or `react-native-gesture-handler` |
| 10.1 | Use Compound Components Over Polymorphic Children | MEDIUM | — |
| 11.1 | Install Native Dependencies in App Directory | CRITICAL | autolinking |
| 11.2 | Use Single Dependency Versions Across Monorepo | MEDIUM | — |
| 12.1 | Import from Design System Folder | LOW | — |
| 13.1 | Hoist Intl Formatter Creation | LOW | `Intl.NumberFormat`, `Intl.DateTimeFormat` |
| 14.1 | Load Fonts Natively at Build Time | LOW | Expo config plugin |

Sources: [skills/react-native-skills/AGENTS.md:52-73](), [skills/react-native-skills/rules/monorepo-single-dependency-versions.md:3-3]()

---

## User Interface Rules

### 9.1 — Measuring View Dimensions

Use `useLayoutEffect` for the initial synchronous measurement and `onLayout` to keep dimensions current when the view changes.

| Approach | When to Use |
|----------|------------|
| `getBoundingClientRect()` via `useLayoutEffect` | RN 0.82+; synchronous, no layout flash |
| `ref.current.measure(callback)` | Pre-RN 0.82 |
| `onLayout` event | Ongoing updates when view resizes |

For non-primitive state (e.g., a `Size` object `{ width, height }`), use a dispatch updater in `onLayout` to compare previous and next values before triggering a re-render. This avoids spurious re-renders when the dimensions haven't changed.

Sources: [skills/react-native-skills/AGENTS.md:53-53]()

---

### 9.2 — Modern React Native Styling Patterns

**Key styling conventions:**

| Pattern | Incorrect | Correct |
|---------|-----------|---------|
| Border radius | `{ borderRadius: 12 }` | `{ borderRadius: 12, borderCurve: 'continuous' }` |
| Spacing between siblings | `marginBottom` on children | `gap` on parent |
| Shadows | `shadowColor` / `elevation` | `boxShadow: '0 2px 8px rgba(0,0,0,0.1)'` |
| Gradients | Third-party `LinearGradient` | `experimental_backgroundImage: 'linear-gradient(...)'` |

`borderCurve: 'continuous'` produces smooth iOS-style "squircle" corners. The CSS string syntax for `boxShadow` is cross-platform compatible from RN 0.76+.

Sources: [skills/react-native-skills/AGENTS.md:54-54]()

---

### 9.3 — `contentInset` for Dynamic ScrollView Spacing

When bottom or top spacing may change at runtime (keyboard, toolbars), use `contentInset` instead of `contentContainerStyle` padding. `contentInset` adjusts scroll bounds without triggering layout recalculation on content.

| Prop | Effect |
|------|--------|
| `contentInset={{ bottom: offset }}` | Adjusts scroll area |
| `scrollIndicatorInsets={{ bottom: offset }}` | Keeps scroll indicator aligned |

Always pair `scrollIndicatorInsets` with `contentInset` to keep the scroll bar visually correct.

Sources: [skills/react-native-skills/AGENTS.md:55-55]()

---

### 9.4 — `contentInsetAdjustmentBehavior` for Safe Areas

Set `contentInsetAdjustmentBehavior="automatic"` on the root `ScrollView` instead of wrapping with `SafeAreaView` or computing manual insets with `useSafeAreaInsets`.

| Approach | Problem |
|----------|---------|
| `<SafeAreaView>` wrapper | Clips content; doesn't scroll behind status bar |
| `contentInsetAdjustmentBehavior="automatic"` | Native iOS handling; content scrolls behind translucent bars naturally |

This is an iOS-native behavior. The OS manages the insets, including keyboard avoidance and toolbar interactions.

Sources: [skills/react-native-skills/AGENTS.md:56-56]()

---

### 9.5 — `expo-image` for Optimized Images

Replace `Image` from `react-native` with `Image` from `expo-image`. It supports `blurhash` placeholders, transitions, and advanced caching policies.

Sources: [skills/react-native-skills/AGENTS.md:57-57]()

---

### 9.6 — Galeria for Image Galleries and Lightbox

Use `@nandorojo/galeria` for tap-to-fullscreen image galleries. It provides native shared element transitions, pinch-to-zoom, double-tap zoom, and pan-to-close without custom modal implementations.

**Component structure:**

```mermaid
graph TD
  G["Galeria\nurls={highResUrls}"]
  G --> GI1["Galeria.Image index={0}"]
  G --> GI2["Galeria.Image index={1}"]
  GI1 --> IMG1["Image from expo-image\n(low-res thumbnail)"]
  GI2 --> IMG2["Image from expo-image\n(low-res thumbnail)"]
```

Sources: [skills/react-native-skills/AGENTS.md:58-58]()

---

### 9.7 — Native Menus with Zeego

Use [zeego](https://zeego.dev) for dropdown and context menus. Native menus provide built-in accessibility and platform-consistent UX.

**Decision diagram: JS menu vs. native menu**

```mermaid
flowchart TD
  Q["Need a dropdown\nor context menu?"]
  Q --> A["Custom View + useState\n+ absolute positioning"]
  Q --> B["zeego DropdownMenu\nor ContextMenu"]
  A --> A1["No platform accessibility\nNo native animations\nManual dismiss logic"]
  B --> B1["Native UIMenu on iOS\nPopupMenu on Android\nBuilt-in a11y + animations"]
```

Sources: [skills/react-native-skills/AGENTS.md:59-59]()

---

### 9.8 — Native Modals Over JS-Based Bottom Sheets

Use React Native's built-in `Modal` component with `presentationStyle="formSheet"` instead of JS-based bottom sheet libraries. Native sheets handle gestures and keyboard avoidance automatically.

Sources: [skills/react-native-skills/AGENTS.md:60-60]()

---

### 9.9 — `Pressable` Instead of Touchable Components

Never use `TouchableOpacity` or `TouchableHighlight`. These are legacy APIs. Use `Pressable` from `react-native` or `react-native-gesture-handler` instead [skills/react-native-skills/rules/ui-pressable.md:10-11]().

| Import | Use Case |
|--------|---------|
| `Pressable` from `react-native` | General tappable elements [skills/react-native-skills/rules/ui-pressable.md:30-30]() |
| `Pressable` from `react-native-gesture-handler` | Inside scrollable lists for better gesture coordination [skills/react-native-skills/rules/ui-pressable.md:44-44]() |

Sources: [skills/react-native-skills/rules/ui-pressable.md]()

---

## Monorepo Rules

### 11.1 — Install Native Dependencies in App Directory

Impact: **CRITICAL** (autolinking fails otherwise)

In a monorepo, a package with native code must be installed in the native app's `package.json` directly [skills/react-native-skills/rules/monorepo-native-deps-in-app.md:10-11](). Autolinking only scans the app's `node_modules`—it won't find native dependencies installed in other packages [skills/react-native-skills/rules/monorepo-native-deps-in-app.md:11-12]().

```mermaid
flowchart LR
  subgraph "WRONG"
    PkgUI["packages/ui/package.json\nhas react-native-reanimated"]
    AppWrong["packages/app/package.json\nmissing react-native-reanimated"]
    Autolink1["Autolinking\nFAILS"]
    PkgUI --> AppWrong --> Autolink1
  end
  subgraph "CORRECT"
    PkgUI2["packages/ui/package.json\nhas react-native-reanimated"]
    AppCorrect["packages/app/package.json\nalso has react-native-reanimated"]
    Autolink2["Autolinking\nSUCCEEDS"]
    PkgUI2 --> AppCorrect --> Autolink2
  end
```

Sources: [skills/react-native-skills/rules/monorepo-native-deps-in-app.md]()

---

### 11.2 — Use Single Dependency Versions Across Monorepo

Impact: **MEDIUM** [skills/react-native-skills/rules/monorepo-single-dependency-versions.md:3-3]()

Use a single version of each dependency across all packages in your monorepo [skills/react-native-skills/rules/monorepo-single-dependency-versions.md:10-10](). Multiple versions cause duplicate code in bundles, runtime conflicts, and inconsistent behavior [skills/react-native-skills/rules/monorepo-single-dependency-versions.md:11-12](). Prefer exact versions over ranges [skills/react-native-skills/rules/monorepo-single-dependency-versions.md:11-11]().

**Enforcement Pattern:**
Use the root `package.json` to override versions across the workspace:
```json
// package.json (root)
{
  "pnpm": {
    "overrides": {
      "react-native-reanimated": "3.16.1"
    }
  }
}
```
[skills/react-native-skills/rules/monorepo-single-dependency-versions.md:38-45]()

Sources: [skills/react-native-skills/rules/monorepo-single-dependency-versions.md]()

---

## Component Selection Reference

This diagram maps common UI requirements to the recommended code entities:

```mermaid
flowchart TD
  A["What UI component do I need?"]
  A --> B["Tappable element"]
  A --> C["Image display"]
  A --> D["Image gallery / lightbox"]
  A --> E["Dropdown / context menu"]
  A --> F["Bottom sheet / modal"]
  A --> G["Scroll with safe area"]
  A --> H["Dynamic scroll spacing"]

  B --> B1["Pressable\nfrom react-native\nor react-native-gesture-handler"]
  B --> B2["Animated press?\nGestureDetector + Gesture.Tap\nfrom react-native-gesture-handler"]

  C --> C1["Image\nfrom expo-image"]

  D --> D1["Galeria + Galeria.Image\nfrom @nandorojo/galeria"]

  E --> E1["DropdownMenu.Root\nfrom zeego"]

  F --> F1["Modal presentationStyle=formSheet\nfrom react-native"]

  G --> G1["ScrollView\ncontentInsetAdjustmentBehavior=automatic"]

  H --> H1["ScrollView\ncontentInset + scrollIndicatorInsets"]
```

Sources: [skills/react-native-skills/AGENTS.md:52-61](), [skills/react-native-skills/rules/ui-pressable.md:10-11]()

---

# Page: composition-patterns Skill

# composition-patterns Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/AGENTS.md](skills/composition-patterns/AGENTS.md)
- [skills/composition-patterns/SKILL.md](skills/composition-patterns/SKILL.md)
- [skills/react-native-skills/SKILL.md](skills/react-native-skills/SKILL.md)

</details>



This page covers the `composition-patterns` skill: its purpose, trigger conditions, rule categories, directory layout, and how its rules are compiled into the `AGENTS.md` output that agents consume. For details on the shared build system that compiles this skill alongside `react-best-practices` and `react-native-skills`, see [Build System and Test Generation](#4.10). For broader context on the skill format itself, see [Skill Anatomy](#3.2).

---

## Purpose

The `composition-patterns` skill teaches agents to replace boolean prop proliferation with compound components, state lifting, and context-based dependency injection. It targets situations where a component accumulates boolean flags (`isThread`, `isEditing`, `isDMThread`) that double the number of possible states with each addition. The skill's core principle: **composition over conditionals**.

The skill is registered in the build system under the key `'composition-patterns'` and produces a single compiled document (`AGENTS.md`) from individual rule files in `rules/`.

Sources: [skills/composition-patterns/SKILL.md:1-13](), [skills/composition-patterns/AGENTS.md:15-18]()

---

## Trigger Conditions

The agent loads and applies this skill when any of the following are true:

| Trigger Context | Examples |
|---|---|
| Refactoring components | "This component has too many props", "clean up this component" |
| Building component libraries | "Make this reusable", "design a flexible API" |
| Designing APIs | "How should I structure this?", "review component architecture" |
| Reviewing existing code | "Is this pattern good?", "audit this component" |
| Working with React primitives | Compound components, context providers, render props |

Sources: [skills/composition-patterns/SKILL.md:24-30]()

---

## Skill Directory Layout

**Diagram: composition-patterns directory structure mapped to code entities**

```mermaid
graph TD
    ROOT["skills/composition-patterns/"]

    ROOT --> SKILL["SKILL.md\nfrontmatter: name=vercel-composition-patterns\nversion=1.0.0"]
    ROOT --> META["metadata.json\nversion · organization · date · abstract"]
    ROOT --> AGENTS["AGENTS.md\n(compiled output — do not edit directly)"]
    ROOT --> RULES["rules/"]

    RULES --> SEC["_sections.md\nsection titles · impact levels\n(build input only)"]
    RULES --> R1["architecture-avoid-boolean-props.md"]
    RULES --> R2["architecture-compound-components.md"]
    RULES --> R3["state-decouple-implementation.md"]
    RULES --> R4["state-context-interface.md"]
    RULES --> R5["state-lift-state.md"]
    RULES --> R6["patterns-explicit-variants.md"]
    RULES --> R7["patterns-children-over-render-props.md"]
    RULES --> R8["react19-no-forwardref.md"]

    META --> AGENTS
    RULES --> AGENTS
```

Sources: [skills/composition-patterns/SKILL.md:1-90](), [skills/composition-patterns/AGENTS.md:1-35](), [packages/react-best-practices-build/src/config.ts:71-85]()

---

## Rule Categories

The skill is divided into four sections. The build system maps filename prefixes to section numbers via the `sectionMap` in `config.ts`.

| # | Section | Prefix | Impact | Rule Count |
|---|---|---|---|---|
| 1 | Component Architecture | `architecture-` | HIGH | 2 |
| 2 | State Management | `state-` | MEDIUM | 3 |
| 3 | Implementation Patterns | `patterns-` | MEDIUM | 2 |
| 4 | React 19 APIs | `react19-` | MEDIUM | 1 |

The `sectionMap` entry in `config.ts` that drives this grouping:

```typescript
// From packages/react-best-practices-build/src/config.ts
architecture: 1,
state: 2,
patterns: 3,
react19: 4,
```

Sources: [packages/react-best-practices-build/src/config.ts:79-84](), [skills/composition-patterns/SKILL.md:34-39]()

---

## Build Pipeline Integration

The `composition-patterns` skill is one of three skills compiled by the `react-best-practices-build` package. The `SkillConfig` for this skill points the builder at its `rules/` directory and writes output to `AGENTS.md`.

**Diagram: build pipeline for composition-patterns**

```mermaid
flowchart LR
    CLI["tsx src/build.ts\n--skill=composition-patterns"]
    CONFIG["SKILLS[composition-patterns]\nSkillConfig in config.ts"]
    READDIR["readdir(rulesDir)\nfilter *.md\nexclude _sections.md\nsort alphabetically"]
    PARSER["parseRuleFile()\nfrontmatter: title · impact\nimpactDescription · tags"]
    SECTION["_sections.md\nsection titles · impacts"]
    META["metadata.json\nversion=1.0.0 · org=Engineering"]
    GROUP["Group by sectionMap prefix\narchitecture→1 state→2\npatterns→3 react19→4"]
    OUTPUT["skills/composition-patterns/AGENTS.md"]

    CLI --> CONFIG
    CONFIG --> READDIR
    READDIR --> PARSER
    SECTION --> GROUP
    PARSER --> GROUP
    META --> OUTPUT
    GROUP --> OUTPUT
```

Sources: [packages/react-best-practices-build/src/config.ts:71-85](), [skills/composition-patterns/AGENTS.md:1-12]()

---

## Section 1: Component Architecture (HIGH)

This section contains the two highest-priority rules that establish the foundational composition approach. For details, see [Component Architecture](#8.2).

### 1.1 — `architecture-avoid-boolean-props`
Each boolean prop doubles the number of possible states. The rule prohibits props like `isThread`, `isEditing`, and `isDMThread`, requiring replacement with distinct composed variants.

**Diagram: boolean prop proliferation vs. composition**

```mermaid
graph LR
    subgraph "Incorrect: boolean prop model"
        A["Composer\nisThread\nisDMThread\nisEditing\nisForwarding"] --> B["2^4 = 16 possible states\nmany invalid combinations"]
    end

    subgraph "Correct: composition model"
        C["ChannelComposer"] --> F["Composer.Frame\n+ Composer.Input\n+ Composer.Footer"]
        D["ThreadComposer"] --> G["Composer.Frame\n+ Composer.Input\n+ AlsoSendToChannelField\n+ Composer.Footer"]
        E["EditComposer"] --> H["Composer.Frame\n+ Composer.Input\n+ Composer.CancelEdit\n+ Composer.SaveEdit"]
    end
```

### 1.2 — `architecture-compound-components`
Complex components are exported as a plain object (`Composer`) containing sub-components like `Composer.Frame` and `Composer.Input`. These pieces share data via a `ComposerContext`.

Sources: [skills/composition-patterns/AGENTS.md:45-252]()

---

## Section 2: State Management (MEDIUM)

Three rules govern how state is isolated in provider components and exposed through a generic interface. For details, see [State Management and Context](#8.3).

### 2.1 — `state-decouple-implementation`
The provider component is the single place that knows the state implementation. UI sub-components consume only `ComposerContext`.

### 2.2 — `state-context-interface`
Defines `ComposerContextValue` as three separate interfaces: `ComposerState`, `ComposerActions`, and `ComposerMeta`. This makes the context a contract rather than an implementation.

### 2.3 — `state-lift-state`
State must be lifted into a dedicated provider so sibling components can access it, avoiding `useEffect` sync anti-patterns.

Sources: [skills/composition-patterns/AGENTS.md:263-698]()

---

## Section 3: Implementation Patterns (MEDIUM)

Documented implementation pattern rules. For details, see [Implementation Patterns](#8.4).

### 3.1 — `patterns-explicit-variants`
Rather than one component configured by boolean flags, each usage context gets its own named component like `ThreadComposer` or `EditMessageComposer`.

### 3.2 — `patterns-children-over-render-props`
Use `children` for structural composition (e.g., footers, headers). Use render props only when the parent must pass data back to the child.

Sources: [skills/composition-patterns/AGENTS.md:707-893]()

---

## Section 4: React 19 APIs (MEDIUM)

Documented React 19 API changes. For details, see [React 19 API Changes](#8.5).

### 4.1 — `react19-no-forwardref`
In React 19+, `ref` is a regular prop, making `forwardRef` obsolete. Additionally, the `use()` hook replaces `useContext()` for more flexible, conditional context consumption.

Sources: [skills/composition-patterns/AGENTS.md:896-939]()

---

## Config Entry

The `SkillConfig` object for this skill in the build system:

| Field | Value |
|---|---|
| `name` | `'composition-patterns'` |
| `title` | `'React Composition Patterns'` |
| `skillDir` | `skills/composition-patterns` |
| `outputFile` | `skills/composition-patterns/AGENTS.md` |
| `sectionMap` | `{ architecture:1, state:2, patterns:3, react19:4 }` |

Sources: [packages/react-best-practices-build/src/config.ts:71-85]()

---

## Rule Inventory

| Rule ID | File prefix | Section | Impact |
|---|---|---|---|
| 1.1 Avoid Boolean Prop Proliferation | `architecture-avoid-boolean-props` | Component Architecture | CRITICAL |
| 1.2 Use Compound Components | `architecture-compound-components` | Component Architecture | HIGH |
| 2.1 Decouple State Management from UI | `state-decouple-implementation` | State Management | MEDIUM |
| 2.2 Define Generic Context Interfaces | `state-context-interface` | State Management | MEDIUM |
| 2.3 Lift State into Provider Components | `state-lift-state` | State Management | MEDIUM |
| 3.1 Create Explicit Component Variants | `patterns-explicit-variants` | Implementation Patterns | MEDIUM |
| 3.2 Prefer Composing Children Over Render Props | `patterns-children-over-render-props` | Implementation Patterns | MEDIUM |
| 4.1 React 19 API Changes | `react19-no-forwardref` | React 19 APIs | MEDIUM |

Sources: [skills/composition-patterns/SKILL.md:43-70](), [skills/composition-patterns/AGENTS.md:22-35]()

---

# Page: Skill Overview

# Skill Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/AGENTS.md](skills/composition-patterns/AGENTS.md)
- [skills/composition-patterns/metadata.json](skills/composition-patterns/metadata.json)
- [skills/composition-patterns/rules/_template.md](skills/composition-patterns/rules/_template.md)
- [skills/composition-patterns/rules/architecture-avoid-boolean-props.md](skills/composition-patterns/rules/architecture-avoid-boolean-props.md)

</details>



This page describes the `composition-patterns` skill: its activation conditions, rule categories, rule file naming conventions, and the core design philosophy. For details on individual rules and code examples, see pages [8.2](), [8.3](), [8.4](), and [8.5](). For information on how the build system compiles these rules into `AGENTS.md`, see [4.10]().

---

## Purpose

The `composition-patterns` skill provides guidelines for structuring React components to remain maintainable as they grow. The central problem it addresses is **boolean prop proliferation**—the pattern of adding flags like `isThread`, `isEditing`, `isDMThread` to a single component to control its behavior. Each added boolean doubles the number of possible component states, creating exponential complexity that neither humans nor AI agents can reliably reason about [skills/composition-patterns/AGENTS.md:45-54]().

The skill's answer is composition: break the monolith into subcomponents that share state through context, lift that state into provider components, and create explicit named variants instead of flag-driven conditional logic [skills/composition-patterns/AGENTS.md:89-106]().

The skill is registered in the build system under the key `'composition-patterns'` [packages/react-best-practices-build/src/config.ts:71-85]().

---

## Activation Conditions

The `SKILL.md` frontmatter defines when an agent should activate this skill [skills/composition-patterns/SKILL.md:1-13]():

| Trigger Scenario | Example Task |
|---|---|
| Refactoring components with many boolean props | "Clean up this component that has 8 boolean flags" |
| Building reusable component libraries | "Create a reusable Composer component" |
| Designing flexible component APIs | "How should I structure the props for this?" |
| Reviewing component architecture | "Review the architecture of this component tree" |
| Working with compound components or context providers | "Add a new subcomponent to this compound component" |

The skill name registered in `SKILL.md` is `vercel-composition-patterns` [skills/composition-patterns/SKILL.md:2]().

---

## Rule Categories

The skill contains rules across 4 categories, defined in `_sections.md` [skills/composition-patterns/rules/_sections.md:1-30]() and indexed in `SKILL.md` [skills/composition-patterns/SKILL.md:34-39]().

| Priority | Section Number | Category | Impact | Filename Prefix |
|---|---|---|---|---|
| 1 | 1 | Component Architecture | HIGH | `architecture-` |
| 2 | 2 | State Management | MEDIUM | `state-` |
| 3 | 3 | Implementation Patterns | MEDIUM | `patterns-` |
| 4 | 4 | React 19 APIs | MEDIUM | `react19-` |

The `sectionMap` in `config.ts` maps these filename prefixes to section numbers, which the build tool uses to group and order rules [packages/react-best-practices-build/src/config.ts:79-84]():

```typescript
sectionMap: {
  architecture: 1,
  state: 2,
  patterns: 3,
  react19: 4,
}
```

---

## Skill Directory Structure

**Diagram: composition-patterns directory layout and the build pipeline**

```mermaid
graph TD
    ROOT["skills/composition-patterns/"]

    ROOT --> SKILLMD["SKILL.md\n(name: vercel-composition-patterns\ntrigger conditions, category index)"]
    ROOT --> AGENTSMD["AGENTS.md\n(compiled output, generated by build tool)"]
    ROOT --> META["metadata.json\n(version: 1.0.0, abstract)"]
    ROOT --> README["README.md"]
    ROOT --> RULES["rules/"]

    RULES --> SECTIONS["_sections.md\n(section titles, impacts, descriptions)"]
    RULES --> TEMPLATE["_template.md"]
    RULES --> R1["architecture-avoid-boolean-props.md"]
    RULES --> R2["architecture-compound-components.md"]
    RULES --> R3["state-decouple-implementation.md"]
    RULES --> R4["state-context-interface.md"]
    RULES --> R5["state-lift-state.md"]
    RULES --> R6["patterns-explicit-variants.md"]
    RULES --> R7["patterns-children-over-render-props.md"]
    RULES --> R8["react19-no-forwardref.md"]

    R1 --> AGENTSMD
    R2 --> AGENTSMD
    R3 --> AGENTSMD
    R4 --> AGENTSMD
    R5 --> AGENTSMD
    R6 --> AGENTSMD
    R7 --> AGENTSMD
    R8 --> AGENTSMD
    SECTIONS --> AGENTSMD
    META --> AGENTSMD
```

Sources: [skills/composition-patterns/SKILL.md:1-90](), [skills/composition-patterns/README.md:1-56](), [skills/composition-patterns/rules/_sections.md:1-30]()

---

## Rule Index

**Diagram: Rule IDs mapped to rule file names and categories**

```mermaid
graph LR
    subgraph ARCH["Section 1 — Component Architecture (HIGH)"]
        A1["1.1\narchitecture-avoid-boolean-props.md"]
        A2["1.2\narchitecture-compound-components.md"]
    end

    subgraph STATE["Section 2 — State Management (MEDIUM)"]
        S1["2.1\nstate-decouple-implementation.md"]
        S2["2.2\nstate-context-interface.md"]
        S3["2.3\nstate-lift-state.md"]
    end

    subgraph PATTERNS["Section 3 — Implementation Patterns (MEDIUM)"]
        P1["3.1\npatterns-explicit-variants.md"]
        P2["3.2\npatterns-children-over-render-props.md"]
    end

    subgraph REACT19["Section 4 — React 19 APIs (MEDIUM)"]
        R1["4.1\nreact19-no-forwardref.md"]
    end
```

Sources: [skills/composition-patterns/SKILL.md:42-69](), [skills/composition-patterns/AGENTS.md:22-35]()

---

## Core Philosophy

The four categories encode a single coherent design philosophy, summarized in the `README.md` [skills/composition-patterns/README.md:38-45]():

1. **Composition over configuration** — Instead of adding props, let consumers compose the pieces they need [skills/composition-patterns/AGENTS.md:148-152]().
2. **Lift your state** — State belongs in provider components, not trapped inside UI components [skills/composition-patterns/AGENTS.md:288-292]().
3. **Compose your internals** — Subcomponents access shared state via context, not through prop chains [skills/composition-patterns/AGENTS.md:148-150]().
4. **Explicit variants** — Create `ThreadComposer`, `EditMessageComposer`, and `ForwardMessageComposer` as distinct named components rather than a single `Composer` with `isThread`, `isEditing`, `isForwarding` flags [skills/composition-patterns/AGENTS.md:89-138]().

**Diagram: The boolean props problem and the composition solution**

```mermaid
graph TD
    subgraph PROBLEM["Anti-Pattern: Boolean Prop Proliferation"]
        MONO["Composer component\n(isThread, isDMThread, isEditing,\nisForwarding, showAttachments, ...)"]
        MONO --> COND["Conditional logic branches\n2^N possible states"]
        COND --> UNMAINT["Unmaintainable"]
    end

    subgraph SOLUTION["Pattern: Composition"]
        PROVIDER["ComposerProvider\n(state, actions, meta via ComposerContext)"]
        FRAME["Composer.Frame"]
        INPUT["Composer.Input"]
        FOOTER["Composer.Footer"]
        VARIANTS["Named Variants\nThreadComposer\nEditMessageComposer\nForwardMessageComposer"]

        PROVIDER --> FRAME
        FRAME --> INPUT
        FRAME --> FOOTER
        VARIANTS --> PROVIDER
    end

    PROBLEM -->|"refactor using\narchitecture- rules"| SOLUTION
```

Sources: [skills/composition-patterns/AGENTS.md:45-143](), [skills/composition-patterns/SKILL.md:15-30]()

---

## Compiled Output

The `AGENTS.md` file is the artifact that an AI agent actually reads at invocation time. It is generated by the build tool in `packages/react-best-practices-build` and contains all rules compiled inline, with frontmatter, table of contents, section headings, code examples, and references [skills/composition-patterns/AGENTS.md:1-252]().

The `SkillConfig` for this skill points `outputFile` at `skills/composition-patterns/AGENTS.md` [packages/react-best-practices-build/src/config.ts:83]().

For how the build tool parses rule files and generates this output, see [4.10]().

Sources: [skills/composition-patterns/AGENTS.md:1-252](), [packages/react-best-practices-build/src/config.ts:71-85]()

---

# Page: Component Architecture

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/metadata.json](skills/composition-patterns/metadata.json)
- [skills/composition-patterns/rules/_template.md](skills/composition-patterns/rules/_template.md)
- [skills/composition-patterns/rules/architecture-avoid-boolean-props.md](skills/composition-patterns/rules/architecture-avoid-boolean-props.md)
- [skills/composition-patterns/rules/architecture-compound-components.md](skills/composition-patterns/rules/architecture-compound-components.md)
- [skills/composition-patterns/rules/patterns-children-over-render-props.md](skills/composition-patterns/rules/patterns-children-over-render-props.md)
- [skills/composition-patterns/rules/patterns-explicit-variants.md](skills/composition-patterns/rules/patterns-explicit-variants.md)
- [skills/composition-patterns/rules/state-lift-state.md](skills/composition-patterns/rules/state-lift-state.md)

</details>



This page documents the high-priority architecture rules for the `composition-patterns` skill. These rules establish a structural foundation for React components that prioritizes flexibility and maintainability by eliminating boolean prop proliferation and adopting the compound component pattern.

## Rules in This Section

The `composition-patterns` skill organizes these architectural principles as the first category of rules.

| Rule File | Title | Impact |
|---|---|---|
| `rules/architecture-avoid-boolean-props.md` | Avoid Boolean Prop Proliferation | CRITICAL |
| `rules/architecture-compound-components.md` | Use Compound Components | HIGH |
| `rules/patterns-children-over-render-props.md` | Prefer Composing Children Over Render Props | MEDIUM |

Sources: [skills/composition-patterns/rules/architecture-avoid-boolean-props.md:1-6](), [skills/composition-patterns/rules/architecture-compound-components.md:1-6](), [skills/composition-patterns/rules/patterns-children-over-render-props.md:1-6]()

---

## Rule 1.1 — Avoid Boolean Prop Proliferation

**Impact: CRITICAL**

### The Problem: Exponential Complexity
Adding boolean flags like `isThread`, `isEditing`, or `isDMThread` to a single component creates a monolithic structure where every new prop doubles the potential state space. This leads to unmaintainable conditional logic and "impossible states" where conflicting flags are passed simultaneously.

**Antipattern (Monolithic Component):**
[skills/composition-patterns/rules/architecture-avoid-boolean-props.md:16-46]()

### The Solution: Explicit Variants
Instead of one component with many modes, create explicit variant components. Each variant is a unique, self-contained implementation that composes shared internal parts.

**Diagram: Natural Language Requirements to Code Entities**
This diagram shows how specific business requirements (Threads, Edits) map to explicit component variants rather than a single flag-driven entity.

```mermaid
graph TD
  subgraph "Natural Language Requirements"
    REQ1["'User is replying to a thread'"]
    REQ2["'User is editing an existing message'"]
  end

  subgraph "Code Entity Space: Explicit Variants"
    TC["ThreadComposer"]
    EC["EditMessageComposer"]
    FC["ForwardMessageComposer"]
  end

  subgraph "Shared Primitives (Internal)"
    FR["Composer.Frame"]
    IN["Composer.Input"]
    FT["Composer.Footer"]
  end

  REQ1 --> TC
  REQ2 --> EC
  
  TC --> FR
  TC --> IN
  TC --> FT
  
  EC --> FR
  EC --> IN
  EC --> FT
```
Sources: [skills/composition-patterns/rules/architecture-avoid-boolean-props.md:48-97](), [skills/composition-patterns/rules/patterns-explicit-variants.md:45-91]()

---

## Rule 1.2 — Use Compound Components

**Impact: HIGH**

### Implementation with ComposerContext
To enable flexible composition without "prop drilling," complex components should be structured as compound components sharing a `ComposerContext`. This allows subcomponents to access shared state, actions, and metadata directly via the `use()` hook (or `useContext`).

**Diagram: Compound Component Data Flow**
This diagram maps the `ComposerContextValue` interface to the specific subcomponents that consume it.

```mermaid
graph TD
  subgraph "Context Provider"
    CP["Composer.Provider"]
    VAL["ComposerContextValue"]
  end

  subgraph "Context Consumption"
    direction LR
    CI["Composer.Input"]
    CS["Composer.Submit"]
    CF["Composer.Formatting"]
  end

  VAL -->|"{ state, actions, meta }"| CP
  CP -.-> CI
  CP -.-> CS
  CP -.-> CF

  CI -- "reads" --> STATE["state.input"]
  CI -- "calls" --> UPD["actions.update"]
  CI -- "uses" --> REF["meta.inputRef"]
  CS -- "calls" --> SUB["actions.submit"]
```
Sources: [skills/composition-patterns/rules/architecture-compound-components.md:44-94](), [skills/composition-patterns/rules/state-lift-state.md:82-96]()

### Key Implementation Details

1.  **The Namespace**: Components are exported as a single object (e.g., `const Composer = { ... }`) to clarify their relationship [skills/composition-patterns/rules/architecture-compound-components.md:84-94]().
2.  **Dependency Injection**: The `Composer.Provider` accepts `state`, `actions`, and `meta` as props, allowing the state management logic to be decoupled from the UI structure [skills/composition-patterns/rules/architecture-compound-components.md:100-110]().
3.  **Children over Render Props**: Prefer using `children` for composition. Render props should be reserved strictly for cases where data must be passed back from a parent to a child (e.g., a list item) [skills/composition-patterns/rules/patterns-children-over-render-props.md:8-87]().

---

## Worked Example: Lifting State

When a component variant requires state that must be accessed by siblings (like a preview dialog or a submit button outside the main frame), the state should be lifted into a dedicated Provider component.

**Correct Implementation (Lifted State):**
```tsx
function ForwardMessageProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState(initialState)
  const forwardMessage = useForwardMessage()
  const inputRef = useRef(null)

  return (
    <Composer.Provider
      state={state}
      actions={{ update: setState, submit: forwardMessage }}
      meta={{ inputRef }}
    >
      {children}
    </Composer.Provider>
  )
}
```
Sources: [skills/composition-patterns/rules/state-lift-state.md:82-96]()

This pattern ensures that any component within the `ForwardMessageProvider` tree—such as a `ForwardButton`—can access `actions.submit` via `use(Composer.Context)` even if it is not visually nested inside the `Composer.Frame` [skills/composition-patterns/rules/state-lift-state.md:113-126]().

---

## Source Files
Sources:
- [skills/composition-patterns/rules/architecture-avoid-boolean-props.md]()
- [skills/composition-patterns/rules/architecture-compound-components.md]()
- [skills/composition-patterns/rules/patterns-explicit-variants.md]()
- [skills/composition-patterns/rules/patterns-children-over-render-props.md]()
- [skills/composition-patterns/rules/state-lift-state.md]()

---

# Page: State Management and Context

# State Management and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/rules/state-context-interface.md](skills/composition-patterns/rules/state-context-interface.md)
- [skills/composition-patterns/rules/state-decouple-implementation.md](skills/composition-patterns/rules/state-decouple-implementation.md)

</details>



This page documents the three MEDIUM-priority state management rules in the `composition-patterns` skill. These rules govern how shared state is structured, typed, and distributed across composed component trees using React context and provider components.

This page covers only the state layer of the composition-patterns skill. For the component architecture rules (compound components, boolean prop avoidance) that depend on this state layer, see [Component Architecture](#8.2). For the explicit variant components that consume these providers, see [Implementation Patterns](#8.4).

---

## Overview

The state rules enforce a single design principle: **providers own state; UI components consume a typed interface**. The three rules make this concrete:

| Rule | File | Impact | Core Idea |
|---|---|---|---|
| Decouple State Management from UI | `state-decouple-implementation.md` | MEDIUM | Only providers touch state hooks |
| Define Generic Context Interfaces | `state-context-interface.md` | HIGH | `state`/`actions`/`meta` contract |
| Lift State into Provider Components | `state-lift-state.md` | HIGH | Provider boundary, not visual nesting |

Sources: [skills/composition-patterns/rules/state-decouple-implementation.md:3-5](), [skills/composition-patterns/rules/state-context-interface.md:3-5]()

---

## Rule 2.1 — Decouple State Management from UI

**Source file:** [skills/composition-patterns/rules/state-decouple-implementation.md]()

The UI component tree must not call state management hooks directly. A UI component that calls `useGlobalChannelState()` or `useChannelSync()` is tightly coupled to one specific state implementation and cannot be reused with a different data source [skills/composition-patterns/rules/state-decouple-implementation.md:14-31]().

The fix is to isolate all state logic in a provider component and expose only the context interface to UI children [skills/composition-patterns/rules/state-decouple-implementation.md:34-57]().

**Wrong pattern — UI component knows about implementation details:**

```tsx
// ❌ UI calls hooks directly
function ChannelComposer({ channelId }: { channelId: string }) {
  const state = useGlobalChannelState(channelId)
  const { submit, updateInput } = useChannelSync(channelId)
  // ...
}
```
[skills/composition-patterns/rules/state-decouple-implementation.md:14-31]()

**Correct pattern — UI reads only from context:**

```tsx
// ✅ Provider handles all state management details
function ChannelProvider({ channelId, children }: Props) {
  const { state, update, submit } = useGlobalChannel(channelId)
  const inputRef = useRef(null)

  return (
    <Composer.Provider
      state={state}
      actions={{ update, submit }}
      meta={{ inputRef }}
    >
      {children}
    </Composer.Provider>
  )
}

// ✅ UI component only knows about the context interface
function ChannelComposer() {
  return (
    <Composer.Frame>
      <Composer.Input />
      <Composer.Footer>
        <Composer.Submit />
      </Composer.Footer>
    </Composer.Frame>
  )
}
```
[skills/composition-patterns/rules/state-decouple-implementation.md:34-70]()

The same `Composer.Input` works with `ForwardMessageProvider` (local `useState`) and `ChannelProvider` (global synced state) because it reads from the context interface, not from any hook directly [skills/composition-patterns/rules/state-decouple-implementation.md:82-113]().

Sources: [skills/composition-patterns/rules/state-decouple-implementation.md:10-113]()

---

## Rule 2.2 — Define Generic Context Interfaces for Dependency Injection

**Source file:** [skills/composition-patterns/rules/state-context-interface.md]()

The context value must be typed as a **generic interface** split into three named parts: `state`, `actions`, and `meta`. This interface is a contract that any provider can implement—enabling the same UI components to work with completely different state implementations [skills/composition-patterns/rules/state-context-interface.md:10-13]().

### The Three-Part Interface

**Diagram: `ComposerContextValue` interface structure**

```mermaid
classDiagram
    class "ComposerContextValue" {
        +state: ComposerState
        +actions: ComposerActions
        +meta: ComposerMeta
    }
    class "ComposerState" {
        +input: string
        +attachments: Attachment[]
        +isSubmitting: boolean
    }
    class "ComposerActions" {
        +update(updater: fn) void
        +submit() void
    }
    class "ComposerMeta" {
        +inputRef: RefObject~TextInput~
    }
    "ComposerContextValue" --> "ComposerState"
    "ComposerContextValue" --> "ComposerActions"
    "ComposerContextValue" --> "ComposerMeta"
```
Sources: [skills/composition-patterns/rules/state-context-interface.md:32-51]()

### Interface Parts

| Part | Purpose | Example members |
|---|---|---|
| `state` | Read-only snapshot of current form/component state | `input`, `attachments`, `isSubmitting` |
| `actions` | Callbacks that mutate state or trigger side effects | `update(updater)`, `submit()` |
| `meta` | Non-state refs and imperative handles | `inputRef` |

[skills/composition-patterns/rules/state-context-interface.md:32-51]()

The interface is declared once and shared by all providers:

```tsx
const ComposerContext = createContext<ComposerContextValue | null>(null)
```
[skills/composition-patterns/rules/state-context-interface.md:53]()

### Dependency Injection via Providers

**Diagram: Multiple providers, one interface, one UI tree**

```mermaid
flowchart TD
    subgraph "ContextInterface" ["Context Interface"]
        CTX["ComposerContextValue\n{ state, actions, meta }"]
    end

    subgraph "ProviderImplementations" ["Provider Implementations"]
        FMP["ForwardMessageProvider\nuseState(initialState)\nuseForwardMessage()"]
        CHP["ChannelProvider\nuseGlobalChannel(channelId)"]
    end

    subgraph "UIComponents" ["UI Components (consume interface only)"]
        CI["ComposerInput\nuse(ComposerContext)"]
        CS["ComposerSubmit\nuse(ComposerContext)"]
        FB["ForwardButton\nuse(ComposerContext)"]
        MP["MessagePreview\nuse(ComposerContext)"]
    end

    FMP -->|"implements"| CTX
    CHP -->|"implements"| CTX
    CTX -->|"consumed by"| CI
    CTX -->|"consumed by"| CS
    CTX -->|"consumed by"| FB
    CTX -->|"consumed by"| MP
```
Sources: [skills/composition-patterns/rules/state-context-interface.md:79-116](), [skills/composition-patterns/rules/state-context-interface.md:171-184]()

Because `ComposerInput` calls `use(ComposerContext)` rather than any specific hook, it works unchanged under both providers [skills/composition-patterns/rules/state-context-interface.md:59-75]():

```tsx
// Works with ForwardMessageProvider (local state)
<ForwardMessageProvider>
  <Composer.Frame>
    <Composer.Input />
    <Composer.Submit />
  </Composer.Frame>
</ForwardMessageProvider>

// Works with ChannelProvider (global synced state)
<ChannelProvider channelId="abc">
  <Composer.Frame>
    <Composer.Input />
    <Composer.Submit />
  </Composer.Frame>
</ChannelProvider>
```
Sources: [skills/composition-patterns/rules/state-context-interface.md:118-136]()

---

## Rule 2.3 — Lift State into Provider Components

**Source file:** [skills/composition-patterns/rules/state-context-interface.md]()

The provider boundary is what matters—not the visual nesting. Components that need shared state don't have to be inside the `Composer.Frame`. They just need to be within the provider [skills/composition-patterns/rules/state-context-interface.md:140-142]().

### The Provider Boundary Rule

Lifting state into a provider allows sibling components to access shared data and actions without being direct children of the UI container [skills/composition-patterns/rules/state-context-interface.md:186-188]().

**Diagram: Provider boundary vs visual nesting**

```mermaid
flowchart TD
    subgraph "ForwardMessageProviderBoundary" ["ForwardMessageProvider boundary"]
        DLG["Dialog"]
        subgraph "ComposerFrameVisual" ["Composer.Frame (visual)"]
            CI["Composer.Input\nuse(ComposerContext)"]
            CF["Composer.Footer\nuse(ComposerContext)"]
        end
        MP["MessagePreview\nuse(ComposerContext)\n(OUTSIDE Composer.Frame)"]
        DA["DialogActions"]
        subgraph "DialogActionsChildren" ["DialogActions children"]
            CB["CancelButton"]
            FB["ForwardButton\nuse(ComposerContext)\n(OUTSIDE Composer.Frame)"]
        end
    end

    DLG --> CI
    DLG --> CF
    DLG --> MP
    DLG --> DA
    DA --> CB
    DA --> FB
```
Sources: [skills/composition-patterns/rules/state-context-interface.md:144-184]()

`ForwardButton` and `MessagePreview` are not visually inside `Composer.Frame`, but they are within `ForwardMessageProvider`. That is sufficient for them to call `use(ComposerContext)` and access `actions.submit` or `state.input` respectively [skills/composition-patterns/rules/state-context-interface.md:171-184]().

---

## How the Three Rules Interact

**Diagram: Data flow from provider to UI components**

```mermaid
sequenceDiagram
    participant P as "ForwardMessageProvider"
    participant CTX as "ComposerContext"
    participant I as "Composer.Input"
    participant FB as "ForwardButton"

    P->>CTX: "Provider value={{ state, actions, meta }}"
    I->>CTX: "use(ComposerContext) -> { state, actions, meta }"
    Note over I: "calls actions.update on text change"
    I->>CTX: "actions.update(s => ({ ...s, input: text }))"
    CTX->>P: "setState triggers re-render"
    P->>CTX: "new state value published"
    FB->>CTX: "use(ComposerContext) -> { actions }"
    Note over FB: "calls actions.submit on press"
    FB->>CTX: "actions.submit()"
```
Sources: [skills/composition-patterns/rules/state-context-interface.md:59-75](), [skills/composition-patterns/rules/state-context-interface.md:81-96](), [skills/composition-patterns/rules/state-context-interface.md:171-177]()

The three rules compose into a single pattern:

1. **Define the interface** (`ComposerContextValue` with `state`/`actions`/`meta`) — Rule 2.2 [skills/composition-patterns/rules/state-context-interface.md:10-13]()
2. **Own the implementation in a provider** (`ForwardMessageProvider`, `ChannelProvider`) — Rule 2.1 [skills/composition-patterns/rules/state-decouple-implementation.md:37-57]()
3. **Consume only the interface in UI components** (`use(ComposerContext)`) — Rules 2.1 and 2.2 [skills/composition-patterns/rules/state-context-interface.md:59-75]()

Swapping `ForwardMessageProvider` for `ChannelProvider` requires zero changes to any UI component [skills/composition-patterns/rules/state-decouple-implementation.md:82-113]().

---

## Source Files

| File | Contents |
|---|---|
| [skills/composition-patterns/rules/state-decouple-implementation.md]() | Rule 2.1 source |
| [skills/composition-patterns/rules/state-context-interface.md]() | Rule 2.2 and 2.3 source, full `ComposerContextValue` definition |

---

# Page: Implementation Patterns

# Implementation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/rules/architecture-compound-components.md](skills/composition-patterns/rules/architecture-compound-components.md)
- [skills/composition-patterns/rules/patterns-children-over-render-props.md](skills/composition-patterns/rules/patterns-children-over-render-props.md)
- [skills/composition-patterns/rules/patterns-explicit-variants.md](skills/composition-patterns/rules/patterns-explicit-variants.md)
- [skills/composition-patterns/rules/state-lift-state.md](skills/composition-patterns/rules/state-lift-state.md)

</details>



This page documents the two rules in the **Implementation Patterns** category (section 3) of the `composition-patterns` skill. These rules cover concrete techniques for structuring variant components and choosing composition strategies. Both rules carry **MEDIUM** impact.

For the architectural prerequisites that make these patterns possible (compound components and context setup), see [Component Architecture](#8.2). For the state management patterns that variant components rely on, see [State Management and Context](#8.3). For React 19 API specifics (`use()`, ref-as-prop), see [React 19 API Changes](#8.5).

---

## Rules in This Category

The two rules live in the `patterns-` prefixed files under the rules directory:

| Rule ID | File | Impact | Summary |
|---|---|---|---|
| `patterns-explicit-variants` | `skills/composition-patterns/rules/patterns-explicit-variants.md` | MEDIUM | Create named variant components instead of one component with boolean modes |
| `patterns-children-over-render-props` | `skills/composition-patterns/rules/patterns-children-over-render-props.md` | MEDIUM | Use `children` for static composition; reserve render props for data passback |

Sources: [skills/composition-patterns/rules/patterns-explicit-variants.md:1-6](), [skills/composition-patterns/rules/patterns-children-over-render-props.md:1-6]()

---

## Rule 3.1 — Create Explicit Component Variants

**Rule ID:** `patterns-explicit-variants`  
**Impact:** MEDIUM — self-documenting code, no hidden conditionals

### Problem

A single component accepting multiple boolean props to alter its behavior forces callers to reason about prop combinations, and forces the implementation to contain nested conditionals. The rendered output is not apparent from the call site.

[skills/composition-patterns/rules/patterns-explicit-variants.md:14-25]()

```tsx
// Caller cannot tell what will render without reading the component implementation
<Composer
  isThread
  isEditing={false}
  channelId='abc'
  showAttachments
  showFormatting={false}
/>
```

### Solution

Create a separate named component for each meaningful variant. Each variant wraps its own provider and composes the specific `Composer.*` sub-components it needs.

[skills/composition-patterns/rules/patterns-explicit-variants.md:27-41]()

The three canonical variants from the rules are:

| Variant Component | Provider | Distinctive UI Elements |
|---|---|---|
| `ThreadComposer` | `ThreadProvider` | `AlsoSendToChannelField`, `Composer.Submit` |
| `EditMessageComposer` | `EditMessageProvider` | `Composer.CancelEdit`, `Composer.SaveEdit` |
| `ForwardMessageComposer` | `ForwardMessageProvider` | `Composer.Mentions`, placeholder text |

Sources: [skills/composition-patterns/rules/patterns-explicit-variants.md:43-91]()

### Variant Structure Diagram

**How explicit variants compose `Composer.*` sub-components**

```mermaid
graph TD
  subgraph "VariantComponents"
    TC["ThreadComposer"]
    EMC["EditMessageComposer"]
    FMC["ForwardMessageComposer"]
  end

  subgraph "Providers"
    TP["ThreadProvider"]
    EMP["EditMessageProvider"]
    FMP["ForwardMessageProvider"]
  end

  subgraph "SharedComposerSubComponents"
    CF["Composer.Frame"]
    CI["Composer.Input"]
    CFooter["Composer.Footer"]
    CFmt["Composer.Formatting"]
    CEmoji["Composer.Emojis"]
    CSub["Composer.Submit"]
    CCE["Composer.CancelEdit"]
    CSE["Composer.SaveEdit"]
    CMen["Composer.Mentions"]
  end

  subgraph "UniqueUI"
    ASCF["AlsoSendToChannelField"]
  end

  TC --> TP
  TC --> CF
  TC --> CI
  TC --> CFooter
  TC --> CFmt
  TC --> CEmoji
  TC --> CSub
  TC --> ASCF

  EMC --> EMP
  EMC --> CF
  EMC --> CI
  EMC --> CFooter
  EMC --> CFmt
  EMC --> CEmoji
  EMC --> CCE
  EMC --> CSE

  FMC --> FMP
  FMC --> CF
  FMC --> CI
  FMC --> CFooter
  FMC --> CFmt
  FMC --> CEmoji
  FMC --> CMen
```

Sources: [skills/composition-patterns/rules/patterns-explicit-variants.md:43-91]()

### Key Properties of Explicit Variants

- Each variant file makes it immediately clear which provider it uses, which UI elements it includes, and which actions are available. [skills/composition-patterns/rules/patterns-explicit-variants.md:94-98]()
- Shared sub-components (`Composer.Input`, `Composer.Footer`, etc.) work unchanged across all variants because they depend on the context interface, not on the variant. [skills/composition-patterns/rules/patterns-explicit-variants.md:40-41]()
- Impossible prop states do not exist — there are no booleans to combine. [skills/composition-patterns/rules/patterns-explicit-variants.md:100]()

---

## Rule 3.2 — Prefer Composing Children Over Render Props

**Rule ID:** `patterns-children-over-render-props`  
**Impact:** MEDIUM — cleaner composition, better readability

### Problem

Using `renderHeader`, `renderFooter`, and `renderActions` callback props requires callers to understand callback signatures, is hard to read when multiple render props are stacked, and wrapping fragments to return multiple elements is awkward.

[skills/composition-patterns/rules/patterns-children-over-render-props.md:14-49]()

```tsx
// Usage is awkward and inflexible
<Composer
  renderHeader={() => <CustomHeader />}
  renderFooter={() => (
    <>
      <Formatting />
      <Emojis />
    </>
  )}
  renderActions={() => <SubmitButton />}
/>
```

### Solution

Design container components (`ComposerFrame`, `ComposerFooter`) to accept `children: React.ReactNode`. Callers place sub-components directly inside the JSX tree.

[skills/composition-patterns/rules/patterns-children-over-render-props.md:51-74]()

Key implementations:
- `ComposerFrame({ children })` — renders a `<form>` wrapping whatever children are passed. [skills/composition-patterns/rules/patterns-children-over-render-props.md:54-56]()
- `ComposerFooter({ children })` — renders a `<footer>` wrapping its children. [skills/composition-patterns/rules/patterns-children-over-render-props.md:58-60]()

### Decision Rule: Children vs. Render Props

```mermaid
flowchart TD
  Q1["Does the parent need to pass\ndata or state DOWN to the child?"]
  RP["Use render props\ne.g. renderItem in a list"]
  Q2["Is the composition static structure\n(no data flowing back)?"]
  CH["Use children\ne.g. Composer.Footer > Composer.Submit"]

  Q1 -- "Yes" --> RP
  Q1 -- "No" --> Q2
  Q2 -- "Yes" --> CH
  Q2 -- "No" --> RP
```

Sources: [skills/composition-patterns/rules/patterns-children-over-render-props.md:76-87]()

The rule's canonical example of an appropriate render prop remains `renderItem` on a list component, where the parent must supply each item's data to the render function. [skills/composition-patterns/rules/patterns-children-over-render-props.md:80-84]()

---

## How These Rules Fit Into the Larger Pattern

The two implementation rules are the "leaf" layer of the composition-patterns skill. They depend on the infrastructure established by the earlier categories:

**Dependency chain**

```mermaid
flowchart LR
  A["Rule 1.2\nUse Compound Components\nComposerContext, Composer.*"]
  B["Rule 2.3\nLift State into Providers\nForwardMessageProvider"]
  C["Rule 3.1\nExplicit Component Variants\nThreadComposer\nEditMessageComposer"]
  D["Rule 3.2\nChildren Over Render Props\nComposerFrame children"]

  A --> C
  B --> C
  A --> D
```

- `Composer.*` sub-components (from rule 1.2) are the building blocks that explicit variants (rule 3.1) assemble. [skills/composition-patterns/rules/architecture-compound-components.md:84-94]()
- Provider components (from rule 2.3) are what each variant wraps itself in. [skills/composition-patterns/rules/state-lift-state.md:82-96]()
- `ComposerFrame` and `ComposerFooter` accepting `children` (rule 3.2) is what makes the variant assembly readable. [skills/composition-patterns/rules/patterns-children-over-render-props.md:63-73]()

Sources: [skills/composition-patterns/rules/architecture-compound-components.md:44-113](), [skills/composition-patterns/rules/state-lift-state.md:79-111](), [skills/composition-patterns/rules/patterns-explicit-variants.md:43-91](), [skills/composition-patterns/rules/patterns-children-over-render-props.md:51-74]()

---

## Source Files

| File | Role |
|---|---|
| `skills/composition-patterns/rules/patterns-explicit-variants.md` | Rule source: explicit variants |
| `skills/composition-patterns/rules/patterns-children-over-render-props.md` | Rule source: children over render props |
| `skills/composition-patterns/rules/architecture-compound-components.md` | Context for compound component structure |
| `skills/composition-patterns/rules/state-lift-state.md` | Context for state provider patterns |

---

# Page: React 19 API Changes

# React 19 API Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/composition-patterns/AGENTS.md](skills/composition-patterns/AGENTS.md)
- [skills/composition-patterns/rules/_sections.md](skills/composition-patterns/rules/_sections.md)
- [skills/composition-patterns/rules/react19-no-forwardref.md](skills/composition-patterns/rules/react19-no-forwardref.md)

</details>



This page documents the React 19 API changes covered by the `composition-patterns` skill: the removal of `forwardRef` in favor of `ref` as a plain prop, and the replacement of `useContext()` with the `use()` hook. These changes are captured in rule `react19-no-forwardref` under section 4 of the skill.

> **⚠️ React 19+ only.** The patterns on this page do not apply to React 18 or earlier. For broader composition patterns that apply to all React versions, see the rest of the skill documented in pages [8.2](), [8.3](), and [8.4]().

---

## Source Location

The rule is defined in the following files:

- **Rule source:** [skills/composition-patterns/rules/react19-no-forwardref.md:1-43]()
- **Section declaration:** [skills/composition-patterns/rules/_sections.md:26-29]()
- **Compiled output:** [skills/composition-patterns/AGENTS.md:33-34](), [skills/composition-patterns/AGENTS.md:896-940]()

---

## Rule Summary

| Rule ID | Impact | Tags |
|---|---|---|
| `react19-no-forwardref` | MEDIUM | `react19`, `refs`, `context`, `hooks` |

**Impact description:** Cleaner component definitions and more flexible context usage [skills/composition-patterns/rules/react19-no-forwardref.md:3-4]().

---

## Change 1: `ref` as a Regular Prop

In React 19, function components accept `ref` as a plain prop. The `forwardRef` higher-order component wrapper is deprecated for new code.

### Natural Language to Code Mapping: Ref Pattern
```mermaid
graph TD
    subgraph "Natural Language Space"
        R18["'Use forwardRef for child access'"]
        R19["'Pass ref as a standard prop'"]
    end

    subgraph "Code Entity Space"
        FR["forwardRef( (props, ref) => ... )"]
        RP["function Component({ ref, ...props })"]
    end

    R18 -.-> FR
    R19 -.-> RP
    FR -- "Refactor to" --> RP
```
Sources: [skills/composition-patterns/rules/react19-no-forwardref.md:12-28]()

### Before (React 18)
In previous versions, you had to wrap the component to "forward" the ref to an internal DOM node or component [skills/composition-patterns/rules/react19-no-forwardref.md:14-20]().

```tsx
const ComposerInput = forwardRef<TextInput, Props>((props, ref) => {
  return <TextInput ref={ref} {...props} />
})
```

### After (React 19)
In React 19, `ref` is simply another property in the props object [skills/composition-patterns/rules/react19-no-forwardref.md:22-28]().

```tsx
function ComposerInput({ ref, ...props }: Props & { ref?: React.Ref<TextInput> }) {
  return <TextInput ref={ref} {...props} />
}
```

---

## Change 2: `use()` Replaces `useContext()`

React 19 introduces the `use()` API. While `useContext()` still works, `use()` is the preferred method for reading context because it can be called within loops and conditional statements.

### Natural Language to Code Mapping: Context Hook
```mermaid
graph TD
    subgraph "Natural Language Space"
        UC_DESC["'Read context strictly at top level'"]
        U_DESC["'Read context conditionally'"]
    end

    subgraph "Code Entity Space"
        UC_FUNC["useContext(ComposerContext)"]
        U_FUNC["use(ComposerContext)"]
    end

    UC_DESC -.-> UC_FUNC
    U_DESC -.-> U_FUNC
    UC_FUNC -- "Migrate to" --> U_FUNC
```
Sources: [skills/composition-patterns/rules/react19-no-forwardref.md:30-42](), [skills/composition-patterns/AGENTS.md:201-207]()

### Before (React 18)
Context must be called at the top level of the component [skills/composition-patterns/rules/react19-no-forwardref.md:30-34]().

```tsx
const value = useContext(MyContext)
```

### After (React 19)
The `use()` hook is used throughout the `composition-patterns` skill examples, such as in the `ComposerInput` implementation [skills/composition-patterns/AGENTS.md:201-207]().

```tsx
function ComposerInput() {
  const {
    state,
    actions: { update },
    meta: { inputRef },
  } = use(ComposerContext) // React 19 pattern
  // ...
}
```

---

## Implementation Comparison

The following table summarizes the implementation differences between the two versions as documented in the skill rules.

| Feature | React 18 (Legacy) | React 19 (Current) |
| :--- | :--- | :--- |
| **Ref Passing** | `forwardRef((props, ref) => ...)` | `function Comp({ ref, ...props })` |
| **Context Hook** | `useContext(Context)` | `use(Context)` |
| **Conditional Hook** | Not supported | Supported via `use()` |
| **Complexity** | High (HOC wrapping) | Low (Standard props/hooks) |

Sources: [skills/composition-patterns/rules/react19-no-forwardref.md:12-42](), [skills/composition-patterns/AGENTS.md:914-938]()

## Data Flow in React 19 Composition

This diagram illustrates how the React 19 APIs facilitate data flow within a compound component structure like the `Composer` [skills/composition-patterns/AGENTS.md:224-235]().

```mermaid
sequenceDiagram
    participant P as Composer.Provider
    participant C as Composer.Input
    participant CTX as ComposerContext

    Note over P: Wraps children with Context.Provider
    P->>CTX: Provides { state, actions, meta }
    Note over C: Component renders
    C->>CTX: use(ComposerContext)
    CTX-->>C: Returns context value
    Note over C: Destructures ref from props
    C->>C: Renders <TextInput ref={ref} />
```
Sources: [skills/composition-patterns/AGENTS.md:187-214](), [skills/composition-patterns/rules/react19-no-forwardref.md:25-28]()

---

# Page: react-view-transitions Skill

# react-view-transitions Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-view-transitions.zip](skills/react-view-transitions.zip)
- [skills/react-view-transitions/AGENTS.md](skills/react-view-transitions/AGENTS.md)
- [skills/react-view-transitions/README.md](skills/react-view-transitions/README.md)
- [skills/react-view-transitions/SKILL.md](skills/react-view-transitions/SKILL.md)
- [skills/react-view-transitions/metadata.json](skills/react-view-transitions/metadata.json)
- [skills/react-view-transitions/references/implementation.md](skills/react-view-transitions/references/implementation.md)

</details>



The `react-view-transitions` skill provides a comprehensive guide for implementing smooth, native-feeling animations using React's View Transition API and the browser's native `document.startViewTransition`. It focuses on declarative animation orchestration using the `<ViewTransition>` component, `addTransitionType`, and CSS pseudo-elements, ensuring graceful degradation for unsupported browsers [skills/react-view-transitions/SKILL.md:1-12]().

### Core Animation Logic
The skill bridges the gap between React's state transitions and the browser's View Transition API. Instead of manual DOM manipulation, it utilizes React's internal handling to auto-assign `view-transition-name` and manage the transition lifecycle [skills/react-view-transitions/SKILL.md:61-70]().

#### Natural Language to Code Entity Mapping: Core API

| Concept | Code Entity | Role |
|:---|:---|:---|
| **Declaration** | `<ViewTransition>` | Component that marks a DOM subtree for transition [skills/react-view-transitions/SKILL.md:61-67](). |
| **Contextual Tagging** | `addTransitionType` | Function to label a transition (e.g., 'nav-forward') for CSS targeting [skills/react-view-transitions/SKILL.md:125-135](). |
| **Trigger (Imperative)** | `startTransition` | Wraps state changes to signal an animatable transition [skills/react-view-transitions/SKILL.md:80-81](). |
| **Trigger (Declarative)** | `Suspense` | Automatically triggers transitions when content resolves [skills/react-view-transitions/SKILL.md:103-111](). |
| **Animation Style** | `::view-transition-old` | CSS pseudo-element targeting the outgoing snapshot [skills/react-view-transitions/SKILL.md:114-121](). |

Sources: [skills/react-view-transitions/SKILL.md:61-121](), [skills/react-view-transitions/AGENTS.md:88-111]()

### System Architecture Overview

The following diagram illustrates how the React View Transition system connects user-defined components to the browser's rendering engine.

**View Transition Data Flow**
```mermaid
graph TD
  subgraph "React Space"
    A["User Action"] --> B["startTransition()"]
    B --> C["addTransitionType('nav-forward')"]
    D["<ViewTransition>"] -- "reads types" --> E["Component Props"]
    E -- "enter/exit/share" --> F["CSS Class Assignment"]
  end

  subgraph "Browser Space"
    F -- "React Internal" --> G["document.startViewTransition()"]
    G --> H["::view-transition-group"]
    H --> I["::view-transition-old"]
    H --> J["::view-transition-new"]
  end
```
Sources: [skills/react-view-transitions/SKILL.md:61-158](), [skills/react-view-transitions/AGENTS.md:88-175]()

---

### Sub-Pages

#### [9.1 Skill Overview and Core API](#)
Details the activation triggers for the skill and the technical specification of the `<ViewTransition>` component. It covers the four primary triggers: `enter`, `exit`, `update`, and `share`, and explains why standard `setState` does not trigger animations [skills/react-view-transitions/SKILL.md:57-81]().
*For details, see [Skill Overview and Core API](#9.1)*

#### [9.2 Transition Patterns](#)
Documents the five prioritized patterns for spatial communication: Shared element morphs, Suspense reveals, List identity, State changes, and Route-level transitions. It emphasizes the `default="none"` paradigm to prevent accidental animations [skills/react-view-transitions/SKILL.md:14-40]().
*For details, see [Transition Patterns](#9.2)*

#### [9.3 CSS Recipes and Animation System](#)
Provides the standardized CSS architecture for transitions, including timing variables like `--duration-enter` and specific pseudo-element selectors. It includes ready-to-use recipes for slides, fades, and morphs [skills/react-view-transitions/SKILL.md:102-121]().
*For details, see [CSS Recipes and Animation System](#9.3)*

#### [9.4 Next.js Integration](#)
Explains how to use view transitions within the Next.js App Router, including the `experimental.viewTransition` flag and the `transitionTypes` prop on `next/link` for directional navigation [skills/react-view-transitions/SKILL.md:43-47](), [skills/react-view-transitions/README.md:12-12]().
*For details, see [Next.js Integration](#9.4)*

#### [9.5 Constraints and Known Limitations](#)
Covers critical implementation rules, such as the placement of `<ViewTransition>` before DOM nodes to avoid animation suppression and handling browser compatibility [skills/react-view-transitions/SKILL.md:82-98]().
*For details, see [Constraints and Known Limitations](#9.5)*

---

### Implementation Workflow Summary

The skill mandates a specific sequence for adding transitions to an application:
1.  **Audit:** Identify triggers, Suspense boundaries, and shared elements [skills/react-view-transitions/references/implementation.md:5-29]().
2.  **Global CSS:** Inject standardized recipes and timing variables [skills/react-view-transitions/references/implementation.md:30-35]().
3.  **Isolation:** Use `viewTransitionName` to prevent persistent UI (like headers) from flashing during transitions [skills/react-view-transitions/references/implementation.md:36-47]().
4.  **Directional Logic:** Apply `addTransitionType` for spatial depth [skills/react-view-transitions/references/implementation.md:48-98]().
5.  **Reveal & Morph:** Layer Suspense and shared element transitions [skills/react-view-transitions/references/implementation.md:105-152]().

Sources: [skills/react-view-transitions/references/implementation.md:1-152](), [skills/react-view-transitions/SKILL.md:51-55]()

---

# Page: Skill Overview and Core API

# Skill Overview and Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-view-transitions.zip](skills/react-view-transitions.zip)
- [skills/react-view-transitions/AGENTS.md](skills/react-view-transitions/AGENTS.md)
- [skills/react-view-transitions/SKILL.md](skills/react-view-transitions/SKILL.md)
- [skills/react-view-transitions/references/implementation.md](skills/react-view-transitions/references/implementation.md)

</details>



The `react-view-transitions` skill enables developers to implement smooth, native-feeling animations using React's View Transition API. This skill leverages the browser's native `document.startViewTransition` mechanism through a declarative React interface, allowing for complex UI state changes—such as route transitions, shared element morphs, and list reordering—without the overhead of third-party animation libraries [skills/react-view-transitions/SKILL.md:1-12]().

## Activation and Scope

This skill activates when an agent identifies intent to:
*   Add page or route transitions [skills/react-view-transitions/SKILL.md:3-3]().
*   Create shared element animations (e.g., a thumbnail morphing into a hero image) [skills/react-view-transitions/SKILL.md:3-3]().
*   Animate the entry or exit of components (e.g., Suspense reveals) [skills/react-view-transitions/SKILL.md:3-3]().
*   Implement directional navigation (forward/back) animations [skills/react-view-transitions/SKILL.md:3-3]().
*   Integrate view transitions within Next.js App Router [skills/react-view-transitions/SKILL.md:3-3]().

### Availability
*   **Next.js:** Supported out of the box in the App Router (bundles React Canary) [skills/react-view-transitions/SKILL.md:45-45]().
*   **Standard React:** Requires `react@canary` and `react-dom@canary` [skills/react-view-transitions/SKILL.md:46-46]().
*   **Browsers:** Chromium 111+, Firefox 144+, Safari 18.2+. Unsupported browsers degrade gracefully to instant state changes [skills/react-view-transitions/SKILL.md:47-47]().

---

## The `<ViewTransition>` Component

The `<ViewTransition>` component is the primary declarative interface. React auto-assigns a unique `view-transition-name` to the element and manages the call to `document.startViewTransition` internally [skills/react-view-transitions/SKILL.md:62-69]().

### Component Props

| Prop | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Assigns a stable identity for **Shared Element Transitions**. Must be unique [skills/react-view-transitions/SKILL.md:78-78](). |
| `enter` | `string \| object` | CSS class applied when the component is first inserted during a Transition [skills/react-view-transitions/SKILL.md:75-75](). |
| `exit` | `string \| object` | CSS class applied when the component is removed during a Transition [skills/react-view-transitions/SKILL.md:76-76](). |
| `update` | `string \| object` | CSS class applied for DOM mutations inside the component [skills/react-view-transitions/SKILL.md:77-77](). |
| `share` | `string \| object` | CSS class applied when a named VT unmounts and another with the same `name` mounts [skills/react-view-transitions/SKILL.md:78-78](). |
| `default` | `"auto" \| "none"` | Sets the fallback behavior. If `"none"`, triggers are disabled unless explicitly defined [skills/react-view-transitions/SKILL.md:106-112](). |

### Critical Placement Rule
For `enter` and `exit` animations to trigger, the `<ViewTransition>` component must appear **before any DOM nodes** in its fragment [skills/react-view-transitions/SKILL.md:82-84]().

**Natural Language to Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Morph this image'"]
        B["'Slide in this new content'"]
        C["'Fade out the loading skeleton'"]
    end

    subgraph "Code Entity Space"
        A -->|Requires| A1["<ViewTransition name='...' share='morph'>"]
        B -->|Requires| B1["<ViewTransition enter='slide-in'>"]
        C -->|Requires| C1["<ViewTransition exit='fade-out'>"]
    end
    
    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
```
*Sources: [skills/react-view-transitions/SKILL.md:59-112](), [skills/react-view-transitions/AGENTS.md:88-144]()*

---

## Trigger Mechanisms

View Transitions are not triggered by standard `setState` calls. They only activate when a state change is wrapped in specific React transition primitives [skills/react-view-transitions/SKILL.md:80-80]().

| Mechanism | Use Case | Implementation |
| :--- | :--- | :--- |
| `startTransition` | Manual state updates or navigation | `startTransition(() => { setState(val); })` [skills/react-view-transitions/SKILL.md:130-134]() |
| `useDeferredValue` | Animating updates based on deferred input | `const deferred = useDeferredValue(value)` [skills/react-view-transitions/SKILL.md:80-80]() |
| `Suspense` | Animating the reveal of async data | Transitions trigger automatically when Suspense resolves [skills/react-view-transitions/SKILL.md:80-80]() |

---

## Transition Types and `addTransitionType`

The `addTransitionType` function allows developers to "tag" a transition with a specific context (e.g., `'nav-forward'`). This enables a single `<ViewTransition>` component to choose different CSS classes based on the type of navigation occurring [skills/react-view-transitions/SKILL.md:125-135]().

### Mapping Types to Classes
Props like `enter` and `exit` can accept an object mapping transition types to CSS classes. A `default` key is required when using this object syntax [skills/react-view-transitions/SKILL.md:139-160]().

```jsx
// Triggering with a type
startTransition(() => {
  addTransitionType('nav-forward');
  router.push('/detail/1');
});

// Component reacting to the type
<ViewTransition
  enter={{ 'nav-forward': 'slide-from-right', 'nav-back': 'slide-from-left', default: 'none' }}
  exit={{ 'nav-forward': 'slide-to-left', 'nav-back': 'slide-to-right', default: 'none' }}
  default="none"
>
  <PageContent />
</ViewTransition>
```
*Sources: [skills/react-view-transitions/SKILL.md:125-160](), [skills/react-view-transitions/references/implementation.md:48-77]()*

---

## Data Flow and Execution Logic

The following diagram illustrates how a user action flows through the React View Transition API to produce a browser-level animation.

**View Transition Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant App as "React Application"
    participant RVT as "<ViewTransition>"
    participant Browser as "Browser (View Transition API)"

    User->>App: Clicks Link / Trigger
    App->>App: Calls addTransitionType('nav-forward')
    App->>App: Calls startTransition(() => navigate())
    App->>RVT: Unmounts Old / Mounts New
    Note over RVT: Matches 'nav-forward' in enter/exit props
    RVT->>Browser: document.startViewTransition()
    Browser->>Browser: Captures ::view-transition-old
    App->>Browser: Renders New DOM State
    Browser->>Browser: Captures ::view-transition-new
    Browser->>Browser: Executes CSS Animations (.nav-forward)
```
*Sources: [skills/react-view-transitions/SKILL.md:69-80](), [skills/react-view-transitions/SKILL.md:125-148](), [skills/react-view-transitions/references/implementation.md:48-77]()*

---

## Core API Summary Table

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `ViewTransition` | Component for declaring transition boundaries | [skills/react-view-transitions/SKILL.md:62]() |
| `addTransitionType` | Function to categorize the current transition | [skills/react-view-transitions/SKILL.md:130]() |
| `startTransition` | React primitive required to trigger VT | [skills/react-view-transitions/SKILL.md:80]() |
| `::view-transition-*` | CSS pseudo-elements for styling snapshots | [skills/react-view-transitions/SKILL.md:114-121]() |

*Sources: [skills/react-view-transitions/SKILL.md:1-160](), [skills/react-view-transitions/references/implementation.md:1-100]()*

---

# Page: Transition Patterns

# Transition Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-view-transitions.zip](skills/react-view-transitions.zip)
- [skills/react-view-transitions/references/css-recipes.md](skills/react-view-transitions/references/css-recipes.md)
- [skills/react-view-transitions/references/implementation.md](skills/react-view-transitions/references/implementation.md)
- [skills/react-view-transitions/references/patterns.md](skills/react-view-transitions/references/patterns.md)

</details>



The `react-view-transitions` skill defines five canonical transition patterns to handle everything from simple state changes to complex multi-page shared element morphs. These patterns rely on the browser's View Transition API, orchestrated through the `<ViewTransition>` component.

## Overview of Transition Patterns

Transitions are categorized by their spatial meaning and technical implementation. They should be applied in the following priority order:

1.  **Shared Element Morphs**: Connecting the same visual entity across different views.
2.  **Suspense Reveals**: Handling the transition from loading skeletons to final content.
3.  **List Identity with Key**: Managing items entering, exiting, or moving within a collection.
4.  **State Change Enter/Exit**: Animating local component visibility.
5.  **Route-Level Transitions**: High-level directional slides (forward/back) between pages.

### Data Flow and Pattern Selection

The following diagram bridges the natural language intent to the specific code entities and props used to implement these patterns.

**Pattern Mapping: Intent to Implementation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Morph this image to the next page'"]
        B["'Fade in the content when ready'"]
        C["'Slide new items into the list'"]
        D["'Slide the whole page left'"]
    end

    subgraph "Code Entity Space (react-view-transitions)"
        A --> Morph["ViewTransition [share='morph']"]
        B --> Reveal["ViewTransition [enter='slide-up'] inside Suspense"]
        C --> List["ViewTransition [key={id}]"]
        D --> Route["addTransitionType('nav-forward') + ViewTransition [enter={types}]"]
    end

    Morph --> CSS1["::view-transition-group(.morph)"]
    Reveal --> CSS2["::view-transition-new(.slide-up)"]
    Route --> CSS3["::view-transition-new(.nav-forward)"]
```
Sources: [skills/react-view-transitions/references/implementation.md:19-26](), [skills/react-view-transitions/references/patterns.md:41-43]()

---

## 1. Shared Element Morphs

Shared element transitions (SETs) are the highest priority because they provide the strongest sense of continuity. They require a matching `name` prop on both the source and target components.

*   **Mechanism**: The browser takes a snapshot of the "old" element and the "new" element, then interpolates the size and position of the `::view-transition-group`.
*   **Implementation**: Use `share="morph"` to apply standardized motion blur and timing [skills/react-view-transitions/references/css-recipes.md:141-155]().
*   **Text Morph Technique**: Standard SETs use raster snapshots, which cause "ghosting" or blurring when text changes size (e.g., `h3` to `h1`). Use the `text-morph` recipe to hide the old snapshot and show the new text at full resolution immediately [skills/react-view-transitions/references/css-recipes.md:161-177]().

```tsx
// Source View
<ViewTransition name={`item-${id}`} share="morph" default="none">
  <Thumbnail id={id} />
</ViewTransition>

// Target View
<ViewTransition name={`item-${id}`} share="morph">
  <HeroImage id={id} />
</ViewTransition>
```
Sources: [skills/react-view-transitions/references/implementation.md:130-143](), [skills/react-view-transitions/references/patterns.md:179-180]()

---

## 2. Suspense Reveals

Suspense reveals manage the transition between a `fallback` (skeleton) and the actual `AsyncContent`.

*   **Pattern**: Wrap both the fallback and the content in `<ViewTransition>` components [skills/react-view-transitions/references/implementation.md:107-120]().
*   **Coordination**: Use `slide-down` on the skeleton and `slide-up` on the content to create a vertical "replacement" effect [skills/react-view-transitions/references/css-recipes.md:53-73]().
*   **Shared Controls**: If the skeleton and content share UI elements (like a search bar), give them the same `viewTransitionName` via the `style` prop to keep them stationary or morph them in place [skills/react-view-transitions/references/patterns.md:137-148]().

Sources: [skills/react-view-transitions/references/implementation.md:105-128](), [skills/react-view-transitions/references/patterns.md:137-148]()

---

## 3. List Identity and Keys

When rendering lists, the `key` prop determines whether a transition is an "update" (cross-fade) or an "enter/exit" (identity change).

*   **Identity Change**: Providing a unique `key` (e.g., `item.id`) to `<ViewTransition>` triggers `exit` animations for removed items and `enter` for new ones [skills/react-view-transitions/references/patterns.md:32-37]().
*   **Cross-Fade Update**: Omitting the `key` or keeping it stable while content inside changes (like switching tabs) triggers an `onUpdate` transition. This is preferred for carousels or tab panels to avoid remounting state [skills/react-view-transitions/references/patterns.md:103-113]().

Sources: [skills/react-view-transitions/references/patterns.md:32-37](), [skills/react-view-transitions/references/patterns.md:103-113]()

---

## 4. Route-Level Transitions

Route transitions handle the "big" motion when moving between pages. These are often directional (sliding left for "next", right for "back").

### The `default='none'` Paradigm
To prevent every minor state change from triggering a full-page slide, route transitions MUST use `default="none"`. The transition only fires when a specific `TransitionType` is active [skills/react-view-transitions/references/implementation.md:73-89]().

### Directional Implementation
1.  **Trigger**: Call `addTransitionType('nav-forward')` inside `startTransition` before navigating [skills/react-view-transitions/references/implementation.md:50-57]().
2.  **Mapping**: Use an object for `enter` and `exit` props to map types to CSS classes [skills/react-view-transitions/references/implementation.md:62-77]().

**Route Transition Flow**
```mermaid
sequenceDiagram
    participant User
    participant App as "startTransition"
    participant VT as "ViewTransition Component"
    participant CSS as "::view-transition-new(.nav-forward)"

    User->>App: Clicks "Next"
    App->>App: addTransitionType('nav-forward')
    App->>App: router.push('/next-page')
    App->>VT: Render new page
    VT->>VT: Match type 'nav-forward' in enter prop
    VT->>CSS: Apply .nav-forward class
    CSS->>User: Renders Slide Animation
```
Sources: [skills/react-view-transitions/references/implementation.md:50-77](), [skills/react-view-transitions/references/css-recipes.md:112-137]()

---

## 5. Persistent Element Isolation

Elements that persist across transitions (Headers, Navbars) must be isolated so they don't get captured in the page-wide snapshot and animated unnecessarily.

*   **Isolation**: Apply a manual `viewTransitionName` via CSS/Style to the persistent element [skills/react-view-transitions/references/patterns.md:117-123]().
*   **CSS Fix**: Use the `persistent-nav` recipe to set `animation: none` on the `::view-transition-group` for that name [skills/react-view-transitions/references/css-recipes.md:207-214]().
*   **Backdrop Blur**: Elements with `backdrop-filter` require a specific workaround where the `::view-transition-old` snapshot is hidden (`display: none`) to prevent a flicker during the transition [skills/react-view-transitions/references/css-recipes.md:216-227]().

Sources: [skills/react-view-transitions/references/patterns.md:117-123](), [skills/react-view-transitions/references/css-recipes.md:207-227]()

## Summary Table of Pattern Props

| Pattern | Prop | Value Strategy |
| :--- | :--- | :--- |
| **Shared Element** | `name` | Globally unique ID (e.g., `img-${id}`) |
| **Shared Element** | `share` | `"morph"` or `"text-morph"` |
| **Route/Page** | `enter`/`exit` | Object mapping types (e.g., `{ 'nav-forward': 'slide-left' }`) |
| **Suspense** | `enter`/`exit` | Simple string (e.g., `"slide-up"`) |
| **General** | `default` | Always `"none"` for targeted transitions |

Sources: [skills/react-view-transitions/references/implementation.md:84-95](), [skills/react-view-transitions/references/patterns.md:29-37](), [skills/react-view-transitions/references/css-recipes.md:157-179]()

---

# Page: CSS Recipes and Animation System

# CSS Recipes and Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-view-transitions.zip](skills/react-view-transitions.zip)
- [skills/react-view-transitions/references/css-recipes.md](skills/react-view-transitions/references/css-recipes.md)
- [skills/react-view-transitions/references/implementation.md](skills/react-view-transitions/references/implementation.md)
- [skills/react-view-transitions/references/patterns.md](skills/react-view-transitions/references/patterns.md)

</details>



The `react-view-transitions` skill provides a standardized animation system built on the browser's View Transition API. This system relies on a specific CSS pseudo-element architecture and a set of predefined timing variables and keyframe recipes to ensure consistent, high-quality motion across applications.

## CSS Pseudo-element Architecture

The View Transition API generates a temporary pseudo-element tree during a transition. The `react-view-transitions` skill targets these specific elements to control how "old" and "new" states are rendered and animated [skills/react-view-transitions/references/css-recipes.md:41-47]().

| Pseudo-element | Description |
| :--- | :--- |
| `::view-transition-group` | The container for a transition pair. Controls the overall size and position animation (morphing) [skills/react-view-transitions/references/css-recipes.md:144-146](). |
| `::view-transition-image-pair` | A container for the old and new snapshots. Useful for applying effects like blur during a morph [skills/react-view-transitions/references/css-recipes.md:148-150](). |
| `::view-transition-old` | The static snapshot of the element before the state change [skills/react-view-transitions/references/css-recipes.md:41-43](). |
| `::view-transition-new` | The live representation of the element after the state change [skills/react-view-transitions/references/css-recipes.md:44-46](). |

### Snapshot Data Flow
The following diagram illustrates how React components map to the browser's View Transition pseudo-elements during a state update.

**Component to Pseudo-element Mapping**
```mermaid
graph TD
    subgraph "React Space"
        A["<ViewTransition name='hero'>"] -- "renders" --> B["DOM Element"]
    end

    subgraph "Transition Snapshot Phase"
        B -- "Capture Old" --> C["::view-transition-old(hero)"]
        B -- "Capture New" --> D["::view-transition-new(hero)"]
    end

    subgraph "CSS Animation System"
        C -- "Apply" --> E["--duration-exit"]
        D -- "Apply" --> F["--duration-enter"]
        G["::view-transition-group(hero)"] -- "Apply" --> H["--duration-move"]
    end

    E --> I["Exit Keyframes (fade, slide)"]
    F --> J["Enter Keyframes (fade, slide)"]
    H --> K["Morph / Position Interpolation"]
```
Sources: [skills/react-view-transitions/references/css-recipes.md:9-15](), [skills/react-view-transitions/references/css-recipes.md:41-47](), [skills/react-view-transitions/references/css-recipes.md:144-146]()

## Standardized Timing Variables

The system uses a set of CSS variables to maintain consistent timing across different types of animations. These should be defined in the `:root` of the global stylesheet [skills/react-view-transitions/references/css-recipes.md:9-15]().

| Variable | Default Value | Usage |
| :--- | :--- | :--- |
| `--duration-exit` | `150ms` | Used for `::view-transition-old` elements leaving the screen. |
| `--duration-enter` | `210ms` | Used for `::view-transition-new` elements appearing. |
| `--duration-move` | `400ms` | Used for `::view-transition-group` elements morphing between positions. |

Sources: [skills/react-view-transitions/references/css-recipes.md:10-14]()

## Ready-to-use Keyframe Recipes

### Fade and Slide
The core recipes use `translate` and `opacity` to create fluid motion. Vertical slides are specifically optimized for `Suspense` reveals [skills/react-view-transitions/references/css-recipes.md:53-66]().

```css
/* Vertical Slide Up (New Content) */
::view-transition-new(.slide-up) {
  animation:
    var(--duration-enter) ease-in var(--duration-exit) both fade,
    var(--duration-move) ease-in both slide-y;
}

/* Vertical Slide Down (Old Skeleton) */
::view-transition-old(.slide-down) {
  animation:
    var(--duration-exit) ease-out both fade reverse,
    var(--duration-exit) ease-out both slide-y reverse;
}
```

### Text Morphing
Standard shared element transitions use raster snapshots, which can cause "ghosting" or blurriness when text changes size (e.g., `<h3>` to `<h1>`). The `text-morph` recipe fixes this by hiding the old snapshot and rendering the new text at full resolution immediately [skills/react-view-transitions/references/css-recipes.md:161-177]().

```css
::view-transition-group(.text-morph) {
  animation-duration: var(--duration-move);
}
::view-transition-old(.text-morph) {
  display: none;
}
::view-transition-new(.text-morph) {
  animation: none;
  object-fit: none;
  object-position: left top;
}
```

Sources: [skills/react-view-transitions/references/css-recipes.md:56-66](), [skills/react-view-transitions/references/css-recipes.md:166-177]()

## Persistent Elements and Backdrop-Blur

Elements that persist across transitions (like navigation bars) must be isolated to prevent them from being captured in the page-level snapshot, which causes flickering [skills/react-view-transitions/references/patterns.md:117-123]().

### Isolation Pattern
Assign a unique `viewTransitionName` to the persistent element and disable its group animation [skills/react-view-transitions/references/css-recipes.md:210-214]().

```css
::view-transition-group(persistent-nav) {
  animation: none;
  z-index: 100;
}
```

### Backdrop-Blur Workaround
Elements using `backdrop-filter` require a specific workaround because the browser cannot effectively snapshot blurred backgrounds. The solution is to hide the `old` snapshot entirely to avoid a "flash" of unblurred content [skills/react-view-transitions/references/css-recipes.md:216-227]().

```css
::view-transition-old(persistent-nav) {
  display: none;
}
::view-transition-new(persistent-nav) {
  animation: none;
}
```

**Animation System Entity Map**
```mermaid
graph LR
    subgraph "CSS Configuration"
        V["Timing Variables (--duration-*)"]
        K["Keyframes (@keyframes fade, slide)"]
    end

    subgraph "Skill Classes"
        F[".fade-in / .fade-out"]
        S[".slide-up / .slide-down"]
        M[".morph / .text-morph"]
        P[".persistent-nav"]
    end

    subgraph "View Transition Engine"
        V --> F
        V --> S
        K --> F
        K --> S
        M -- "Custom object-fit" --> TN["::view-transition-new"]
        P -- "display: none" --> TO["::view-transition-old"]
    end
```
Sources: [skills/react-view-transitions/references/css-recipes.md:9-15](), [skills/react-view-transitions/references/css-recipes.md:166-177](), [skills/react-view-transitions/references/css-recipes.md:221-227]()

## Accessibility: Reduced Motion
The system includes a global override to respect user preferences for reduced motion, forcing all transition durations to `0s` [skills/react-view-transitions/references/css-recipes.md:231-242]().

```css
@media (prefers-reduced-motion: reduce) {
  ::view-transition-old(*),
  ::view-transition-new(*),
  ::view-transition-group(*) {
    animation-duration: 0s !important;
    animation-delay: 0s !important;
  }
}
```

Sources: [skills/react-view-transitions/references/css-recipes.md:233-241]()

---

# Page: Next.js Integration

# Next.js Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-view-transitions/AGENTS.md](skills/react-view-transitions/AGENTS.md)
- [skills/react-view-transitions/SKILL.md](skills/react-view-transitions/SKILL.md)
- [skills/react-view-transitions/references/nextjs.md](skills/react-view-transitions/references/nextjs.md)

</details>



The `vercel-react-view-transitions` skill provides deep integration with the Next.js App Router, enabling declarative animations for route changes, data fetching reveals, and shared element morphs. While the core `<ViewTransition>` component is platform-agnostic, Next.js provides specific configuration flags and component props to bridge the gap between Server Components and the browser's View Transition API.

## Configuration and Setup

To enable view transitions for standard Next.js navigation (via `<Link>` or `router.push`), the experimental feature flag must be enabled in the project configuration.

### Enabling the Feature Flag
The `experimental.viewTransition` flag ensures that Next.js wraps route transitions in `document.startViewTransition()` automatically [skills/react-view-transitions/references/nextjs.md:5-13]().

```javascript
// next.config.js
const nextConfig = {
  experimental: { viewTransition: true },
};
module.exports = nextConfig;
```

### React Version Requirements
Next.js App Router bundles a React Canary build internally. Users should **not** install `react@canary` manually as it may conflict with the version provided by the framework [skills/react-view-transitions/SKILL.md:45-45]().

## Navigation Patterns

Next.js integration supports both declarative (via component props) and programmatic (via hooks) navigation triggers.

### The `transitionTypes` Prop
For Next.js 15+ (canary) and Next.js 16+, the `next/link` component supports a `transitionTypes` prop. This allows Server Components to define transition context without requiring `'use client'` [skills/react-view-transitions/references/nextjs.md:43-51]().

```tsx
// Server Component
import Link from 'next/link';

export default function ProductCard({ id }) {
  return (
    <Link href={`/products/${id}`} transitionTypes={['nav-forward']}>
      View Product
    </Link>
  );
}
```

### Programmatic Navigation
In Client Components, navigation can be triggered manually using `startTransition` and `addTransitionType` to maintain fine-grained control over the animation type [skills/react-view-transitions/references/nextjs.md:57-72]().

### Data Flow: Navigation to Animation
The following diagram illustrates how a Next.js navigation event resolves into a CSS-driven animation.

**Next.js Navigation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Animate going to detail page'"]
    end

    subgraph "Code Entity Space"
        LinkNode["next/link [transitionTypes]"]
        RouterPush["router.push()"]
        AddType["addTransitionType()"]
        VTComp["ViewTransition Component"]
        CSSPseudo["::view-transition-old/new"]
    end

    UserIntent --> LinkNode
    UserIntent --> RouterPush
    LinkNode -- "Sets Type" --> AddType
    RouterPush -- "Wrapped in startTransition" --> AddType
    AddType -- "Matches type map" --> VTComp
    VTComp -- "Applies class to" --> CSSPseudo
```
Sources: [skills/react-view-transitions/references/nextjs.md:43-72](), [skills/react-view-transitions/SKILL.md:125-148]()

## Structural Constraints

Integrating view transitions into a Next.js layout requires strict adherence to boundary rules to prevent suppressed animations.

### Layout vs. Page Boundaries
*   **Persistence:** Layouts persist across navigations. `enter` and `exit` triggers on a `<ViewTransition>` inside a `layout.tsx` will only fire on the initial site load, not on route changes [skills/react-view-transitions/references/nextjs.md:39-41]().
*   **Nesting Suppression:** A layout-level `<ViewTransition>` that wraps `{children}` will suppress `enter`/`exit` animations on any `<ViewTransition>` defined within a page. Page-level transitions should be preferred for route-change animations [skills/react-view-transitions/references/nextjs.md:33-37]().

### The Two-Layer Pattern
This pattern allows for simultaneous directional page slides and internal `Suspense` reveals (e.g., a skeleton sliding out while content slides in) [skills/react-view-transitions/references/nextjs.md:98-116]().

**Two-Layer Component Architecture**
```mermaid
graph TD
    subgraph "page.tsx"
        PageVT["ViewTransition (Directional)"]
        PageContent["Page Content Div"]
        SuspenseBound["Suspense Boundary"]
    end

    subgraph "loading.tsx"
        SkeletonVT["ViewTransition (Exit: slide-down)"]
    end

    PageVT --> PageContent
    PageContent --> SuspenseBound
    SuspenseBound -- "Fallback" --> SkeletonVT
    SuspenseBound -- "Resolved" --> ContentVT["ViewTransition (Enter: slide-up)"]
```
Sources: [skills/react-view-transitions/references/nextjs.md:100-128]()

## Advanced Next.js Patterns

### Same-Route Dynamic Segment Transitions
When navigating between dynamic segments (e.g., `/item/A` to `/item/B`), Next.js does not unmount the page component. To trigger animations, a `key` must be used in conjunction with `share="auto"` [skills/react-view-transitions/references/nextjs.md:154-169]().

```tsx
<ViewTransition 
  key={slug} 
  name={`item-${slug}`} 
  share="auto" 
  default="none"
>
  <Content slug={slug} />
</ViewTransition>
```

### Server-Side Filtering
For URL-param based filtering that triggers a server re-render, using `router.replace` inside a `startTransition` ensures that the resulting DOM diff is animated [skills/react-view-transitions/references/nextjs.md:76-92]().

### Shared Elements Across Routes
Shared elements function by matching the `name` prop across different routes. When the user navigates from a list to a detail page, React identifies the matching names and performs a morph transition [skills/react-view-transitions/references/nextjs.md:134-150]().

| Feature | Server Component Compatible | Client Component Required |
| :--- | :--- | :--- |
| `<ViewTransition>` | Yes [skills/react-view-transitions/references/nextjs.md:174-174]() | No |
| `<Link transitionTypes>` | Yes [skills/react-view-transitions/references/nextjs.md:175-175]() | No |
| `addTransitionType` | No | Yes [skills/react-view-transitions/references/nextjs.md:176-176]() |
| `router.push` | No | Yes [skills/react-view-transitions/references/nextjs.md:176-176]() |

Sources: [skills/react-view-transitions/references/nextjs.md:1-177](), [skills/react-view-transitions/SKILL.md:43-160]()

---

# Page: Constraints and Known Limitations

# Constraints and Known Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/react-view-transitions/AGENTS.md](skills/react-view-transitions/AGENTS.md)
- [skills/react-view-transitions/SKILL.md](skills/react-view-transitions/SKILL.md)
- [skills/react-view-transitions/references/css-recipes.md](skills/react-view-transitions/references/css-recipes.md)
- [skills/react-view-transitions/references/patterns.md](skills/react-view-transitions/references/patterns.md)

</details>



This page documents the technical constraints, known architectural limitations, and browser support considerations for the `react-view-transitions` skill. Understanding these limitations is critical for ensuring stable animations and preventing "broken" transition states where animations fail to trigger or snapshots appear distorted.

## Core Architectural Constraints

The React View Transition API relies on the browser's native `document.startViewTransition` but wraps it in a declarative component model. This abstraction introduces specific requirements for DOM structure and state management.

### Critical Placement Rule
The `<ViewTransition>` component must be placed as a direct parent of the DOM nodes it intends to animate for `enter` and `exit` triggers to function [skills/react-view-transitions/SKILL.md:82-84](). If a `<div>` or any other DOM element wraps the `<ViewTransition>` component, the enter/exit animations are suppressed because the component cannot correctly track the mounting/unmounting of the underlying snapshot [skills/react-view-transitions/SKILL.md:93-97]().

### Nested VT Suppression
When multiple `<ViewTransition>` components are nested, DOM mutations (the `update` trigger) only apply to the innermost transition [skills/react-view-transitions/SKILL.md:77-77](). This prevents "double-snapshotting" but requires developers to carefully structure component trees to ensure the correct element captures the mutation.

### Snapshot Resolution and Text Artifacts
Shared element transitions (`share` prop) take raster snapshots of the DOM elements [skills/react-view-transitions/references/css-recipes.md:159-159](). When animating text between different sizes (e.g., a small `<h3>` morphing into a large `<h1>`), the browser scales the raster snapshot, resulting in "ghosting" or pixelation artifacts [skills/react-view-transitions/references/css-recipes.md:159-159](). 

**Solution:** Use the `text-morph` recipe which hides the old snapshot and renders the new text at full resolution immediately [skills/react-view-transitions/references/css-recipes.md:161-177]().

### Component vs. DOM Entity Mapping
The following diagram illustrates how the `react-view-transitions` code entities map to the browser's snapshotting process.

**Transition Snapshot Mapping**
```mermaid
graph TD
    subgraph "React Entity Space"
        VT["ViewTransition (Component)"]
        ATT["addTransitionType (Function)"]
        ST["startTransition (Trigger)"]
    end

    subgraph "Browser DOM Space"
        OLD["::view-transition-old"]
        NEW["::view-transition-new"]
        GRP["::view-transition-group"]
    end

    ST -->|Invokes| VT
    VT -->|Generates| GRP
    ATT -->|Applies Class| GRP
    GRP -->|Contains| OLD
    GRP -->|Contains| NEW
    
    style VT stroke-width:2px
    style OLD stroke-dasharray: 5 5
    style NEW stroke-dasharray: 5 5
```
Sources: [skills/react-view-transitions/SKILL.md:59-79](), [skills/react-view-transitions/SKILL.md:114-119](), [skills/react-view-transitions/SKILL.md:127-135]()

---

## Navigation and Router Limitations

The integration between React transitions and routing (especially in Next.js) has specific constraints regarding synchronous operations and browser-level history events.

### Synchronous Navigation Incompatibility
Transitions are inherently asynchronous. Calling `router.back()` or using the browser's back button often bypasses the transition lifecycle because these actions are typically synchronous or handled directly by the browser's history stack [skills/react-view-transitions/SKILL.md:180-182]().

### Directional State Requirement
For directional animations (e.g., `nav-forward` vs `nav-back`), the application must manually track navigation depth or intent. `ViewTransition` cannot automatically detect if a user is going "back" unless `addTransitionType('nav-back')` is called within a `startTransition` block [skills/react-view-transitions/SKILL.md:127-135]().

### Persistent Layout Snapshotting
By default, persistent elements like `Header` or `Nav` are captured in the page-level transition snapshot, which can cause them to flicker or animate unnecessarily during route changes [skills/react-view-transitions/references/patterns.md:117-119]().

**Workaround:** Assign a manual `viewTransitionName` to persistent elements in CSS to isolate them from the global transition [skills/react-view-transitions/references/patterns.md:121-125]().

**Navigation Data Flow**
```mermaid
sequenceDiagram
    participant App as "React Application"
    participant Router as "Next.js Router"
    participant VT as "ViewTransition API"
    participant CSS as "CSS Pseudo-elements"

    App->>App: startTransition()
    App->>VT: addTransitionType('nav-forward')
    App->>Router: router.push('/target')
    Router->>VT: Capture Snapshot (OLD)
    Note over VT: DOM Updates to Target Route
    Router->>VT: Capture Snapshot (NEW)
    VT->>CSS: Apply .nav-forward class to ::view-transition-group
    CSS->>App: Render Animation
```
Sources: [skills/react-view-transitions/SKILL.md:130-135](), [skills/react-view-transitions/references/css-recipes.md:112-123]()

---

## Technical Constraints Summary

| Constraint | Impact | Resolution |
|:---|:---|:---|
| **DOM Nesting** | Enter/Exit animations fail | Place `<ViewTransition>` directly above target DOM nodes [skills/react-view-transitions/SKILL.md:82-98](). |
| **Back Button** | Animations are skipped | Limited support; manual `router.back()` wrapping is required [skills/react-view-transitions/SKILL.md:180-182](). |
| **Raster Snapshots** | Text looks blurry during morph | Use `text-morph` CSS recipe [skills/react-view-transitions/references/css-recipes.md:159-177](). |
| **Backdrop Blur** | Flash during transitions | Use the backdrop-blur CSS workaround [skills/react-view-transitions/references/css-recipes.md:216-228](). |
| **State Updates** | `setState` does not animate | Must wrap in `startTransition` or use `useDeferredValue` [skills/react-view-transitions/SKILL.md:80-80](). |

### Browser Support
The API is currently limited to modern evergreen browsers:
*   **Chromium:** 111+ [skills/react-view-transitions/SKILL.md:47-47]()
*   **Firefox:** 144+ [skills/react-view-transitions/SKILL.md:47-47]()
*   **Safari:** 18.2+ [skills/react-view-transitions/SKILL.md:47-47]()

Unsupported browsers will skip animations gracefully, rendering the final state immediately without error [skills/react-view-transitions/SKILL.md:12-12]().

Sources:
- [skills/react-view-transitions/SKILL.md:12-12]()
- [skills/react-view-transitions/SKILL.md:47-47]()
- [skills/react-view-transitions/SKILL.md:77-80]()
- [skills/react-view-transitions/SKILL.md:82-98]()
- [skills/react-view-transitions/SKILL.md:127-135]()
- [skills/react-view-transitions/SKILL.md:180-182]()
- [skills/react-view-transitions/references/patterns.md:117-125]()
- [skills/react-view-transitions/references/css-recipes.md:159-177]()
- [skills/react-view-transitions/references/css-recipes.md:216-228]()

---

# Page: vercel-optimize Skill

# vercel-optimize Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vercel-optimize/AGENTS.md](skills/vercel-optimize/AGENTS.md)
- [skills/vercel-optimize/README.md](skills/vercel-optimize/README.md)
- [skills/vercel-optimize/SKILL.md](skills/vercel-optimize/SKILL.md)
- [skills/vercel-optimize/lib/vercel.mjs](skills/vercel-optimize/lib/vercel.mjs)

</details>



The `vercel-optimize` skill provides an observability-first audit pipeline designed to reduce Vercel costs and improve application performance. Unlike general code reviewers, this skill prioritizes production metrics and deterministic analysis to identify high-impact optimizations grounded in actual usage data [skills/vercel-optimize/SKILL.md:10-14]().

## Skill Overview and Prerequisites

The skill activates when a user requests Vercel bill reduction, performance audits, or investigation into specific usage metrics like Function Invocations or Fast Data Transfer [skills/vercel-optimize/SKILL.md:2-5](). It follows a strict "Metrics First" doctrine, refusing to inspect source code until production signals are collected and analyzed [skills/vercel-optimize/SKILL.md:10-12]().

**Key Requirements:**
*   **Vercel CLI v53+**: Required for `vercel metrics` and `vercel contract` support [skills/vercel-optimize/lib/vercel.mjs:10-13]().
*   **Observability Plus**: Necessary for route-level metric-backed recommendations [skills/vercel-optimize/SKILL.md:26]().
*   **Framework Support**: Optimized for Next.js (App/Pages Router) and SvelteKit, with limited support for Nuxt and Astro [skills/vercel-optimize/SKILL.md:34-40]().

For details, see [Skill Overview and Prerequisites](#10.1).

## Audit Pipeline

The optimization process follows a rigid multi-stage pipeline to ensure recommendations are evidence-based and safe to implement.

1.  **Data Ingestion**: `collect-signals.mjs` gathers Vercel metrics, usage, and project configuration [skills/vercel-optimize/SKILL.md:68]().
2.  **Static Analysis**: `scan-codebase.mjs` runs non-metric scanners to find anti-patterns [skills/vercel-optimize/SKILL.md:71]().
3.  **Unification**: `merge-signals.mjs` combines metrics with code scans into a single `signals.json` [skills/vercel-optimize/SKILL.md:72]().
4.  **Gating**: `gate-investigations.mjs` uses deterministic logic to select candidates for deep-dive investigation [skills/vercel-optimize/SKILL.md:15]().
5.  **Quality Control**: The pipeline concludes with `verify-and-regen.mjs` to ensure findings are accurate and citations are valid [skills/vercel-optimize/SKILL.md:17]().

For details, see [Audit Pipeline](#10.2).

### Pipeline Flow and Code Entities

This diagram maps the natural language stages of an audit to the specific scripts and data structures in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Audit"] --> B["Data Collection"]
        B --> C["Candidate Selection"]
        C --> D["Deep Dive"]
        D --> E["Report Generation"]
    end

    subgraph "Code Entity Space"
        B1["scripts/collect-signals.mjs"]
        B2["scripts/scan-codebase.mjs"]
        C1["scripts/gate-investigations.mjs"]
        D1["scripts/deep-dive.mjs"]
        E1["lib/report.mjs"]

        B1 -->|"vercel-signals.json"| B3["scripts/merge-signals.mjs"]
        B2 -->|"codebase.json"| B3
        B3 -->|"signals.json"| C1
        C1 -->|"budget-summary.json"| D1
        D1 -->|"reconciled-candidates.json"| E1
    end

    A -.-> B1
```
Sources: [skills/vercel-optimize/SKILL.md:63-73](), [skills/vercel-optimize/SKILL.md:116-120]()

## Signal Collection and Observability Plus

The `collect-signals.mjs` script is the entry point for data. It resolves the Vercel project scope (Team vs. Personal) and verifies the presence of Observability Plus [skills/vercel-optimize/SKILL.md:77-80](). If blockers are detected—such as `no_oplus_probe` or `daily_quota_exceeded`—the skill enters a "Stop-And-Ask" workflow to inform the user of limited audit capabilities [skills/vercel-optimize/SKILL.md:103-105]().

For details, see [Signal Collection and Observability Plus](#10.3).

## Gating, Scoring, and Candidate Selection

Candidate selection is handled by `gate-investigations.mjs`, which applies deterministic thresholds to the collected signals [skills/vercel-optimize/SKILL.md:15](). It evaluates various "gate types" such as `slow_route`, `isr_overrevalidation`, and `cold_start` [skills/vercel-optimize/SKILL.md:3](). This system ensures the agent only investigates issues with high potential ROI, staying within a defined "candidate budget" to prevent context overflow.

For details, see [Gating, Scoring, and Candidate Selection](#10.4).

## Report Generation and Verification

The final output is a structured Markdown report generated via `renderReport` [skills/vercel-optimize/SKILL.md:118](). Every recommendation must include:
*   **What/Why/Fix**: Clear explanation of the issue and the proposed solution.
*   **Impact Tier & Effort**: Estimated cost/performance benefit vs. implementation difficulty.
*   **Citations**: Version-aware links from `references/docs-library.json` [skills/vercel-optimize/SKILL.md:17]().

The `grade-and-verify` step removes any claims that contradict the project's actual configuration [skills/vercel-optimize/README.md:82]().

For details, see [Report Generation and Verification](#10.5).

## Scanners and Static Analysis

Located in `lib/scanners/`, these scripts perform static analysis to find common Vercel anti-patterns that might not be immediately obvious from metrics alone. Detections include:
*   Unoptimized images and large static assets.
*   Missing cache headers or `force-dynamic` usage.
*   `turbo-force-bypass` and date-stamp usage in cache keys.

For details, see [Scanners and Static Analysis](#10.6).

### Scanner Logic Mapping

This diagram shows how static scanners interact with the codebase and contribute to the final audit.

```mermaid
graph LR
    subgraph "Scanners (lib/scanners/)"
        S1["nextjs-scanner.mjs"]
        S2["sveltekit-scanner.mjs"]
        S3["generic-platform-scanner.mjs"]
    end

    subgraph "Detection Logic"
        D1["force-dynamic check"]
        D2["cache-header check"]
        D3["image-optimization check"]
    end

    subgraph "Output"
        O1["codebase.json"]
    end

    S1 --> D1
    S1 --> D2
    S2 --> D2
    S3 --> D3
    D1 --> O1
    D2 --> O1
    D3 --> O1
```
Sources: [skills/vercel-optimize/SKILL.md:34-40](), [skills/vercel-optimize/SKILL.md:71](), [skills/vercel-optimize/README.md:42-61]()

## Playbooks and Support Topics

To handle diverse application archetypes, the skill utilizes "Playbooks" for SaaS, e-commerce, and AI applications [skills/vercel-optimize/SKILL.md:3](). These are complemented by a `support-topics` library that provides deep-dive context on complex subjects like CDN cache safety, database egress, and ISR revalidation caveats.

For details, see [Playbooks and Support Topics](#10.7).

## Voice, Citations, and Safety

The skill adheres to a specific persona defined in `references/voice.md`, emphasizing cost magnitude (e.g., "high impact") over invented exact savings [skills/vercel-optimize/README.md:83](). A redaction layer ensures sensitive tokens are never exposed in chat, and a citation system prevents "hallucinated" documentation by enforcing an allow-list of URLs [skills/vercel-optimize/SKILL.md:17-18]().

For details, see [Voice, Citations, and Safety](#10.8).

---

**Sources:**
* [skills/vercel-optimize/SKILL.md:1-120]()
* [skills/vercel-optimize/lib/vercel.mjs:1-101]()
* [skills/vercel-optimize/README.md:1-92]()
* [skills/vercel-optimize/AGENTS.md:1-49]()

---

# Page: Skill Overview and Prerequisites

# Skill Overview and Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vercel-optimize/AGENTS.md](skills/vercel-optimize/AGENTS.md)
- [skills/vercel-optimize/README.md](skills/vercel-optimize/README.md)
- [skills/vercel-optimize/SKILL.md](skills/vercel-optimize/SKILL.md)
- [skills/vercel-optimize/lib/vercel.mjs](skills/vercel-optimize/lib/vercel.mjs)

</details>



The `vercel-optimize` skill is an observability-first audit pipeline designed to reduce Vercel infrastructure costs and improve application performance. Unlike general code reviewers, this skill follows a strict "metrics-first" doctrine, ensuring that any proposed code changes are justified by production signals from the Vercel platform.

## Purpose and Scope

The skill automates the collection of Vercel metrics (Invocations, Duration, GB-hours, ISR revalidations, etc.) and maps them to specific source files within a repository. It is designed to move from high-level billing data to granular code-level recommendations.

### Activation Triggers
The skill activates when a user provides prompts related to:
*   Reducing Vercel bills or "cost optimization."
*   Investigating slow routes or expensive Serverless Functions.
*   Identifying caching opportunities or reducing Function Invocations.
*   Analyzing usage spikes in Build Minutes, Fast Data Transfer, or Edge Middleware.
*   Improving Core Web Vitals or configuring Bot Management.

Sources: [skills/vercel-optimize/SKILL.md:1-5](), [skills/vercel-optimize/AGENTS.md:5-7]()

## Supported Frameworks

`vercel-optimize` provides varying levels of support based on the framework's ability to map Vercel routes back to the filesystem.

| Framework | Status | Capabilities |
| :--- | :--- | :--- |
| **Next.js (App Router)** | Supported | Strongest route mapping, specific scanners, and playbook coverage. |
| **Next.js (Pages Router)** | Supported | Scoped to Pages Router idioms and directory structures. |
| **SvelteKit** | Supported | Route mapping for `src/routes` and framework-specific scanners. |
| **Nuxt** | Supported | Route mapping with generic platform checks; fewer framework-specific recommendations. |
| **Astro** | Limited | Basic route mapping and generic platform checks. |
| **Hono / Remix** | Blocked | Pauses and asks user permission to continue with a limited code-only audit. |

Sources: [skills/vercel-optimize/SKILL.md:34-41](), [skills/vercel-optimize/README.md:26-26]()

## Technical Prerequisites

To execute an audit, the environment must meet specific CLI and account requirements.

### Vercel CLI Requirements
*   **Version:** v53.0.0 or higher is mandatory. This version introduced the `vercel metrics`, `vercel usage`, and `vercel contract` commands required for signal collection [skills/vercel-optimize/lib/vercel.mjs:10-13]().
*   **Authentication:** An active session via `vercel login` [skills/vercel-optimize/SKILL.md:23-23]().
*   **Linkage:** The local directory must be linked to a Vercel project via `vercel link`. While `VERCEL_PROJECT_ID` can resolve some configuration, `vercel metrics` requires a linked directory to function [skills/vercel-optimize/SKILL.md:24-24]().

### Account Requirements
*   **Node.js:** v20+ [skills/vercel-optimize/SKILL.md:25-25]().
*   **Observability Plus:** Required for route-level metric-backed recommendations. Without this, the skill falls back to a "scanner-only" mode which lacks the data to prove cost impact [skills/vercel-optimize/README.md:25-28]().

## Core Doctrine: Metrics-First Investigation

The skill is governed by a strict execution flow defined in `references/doctrine.md`. This ensures the agent does not waste tokens or "guess" optimizations.

1.  **Metrics First:** Recommendations must start from Vercel production signals, not a repository-wide grep [skills/vercel-optimize/SKILL.md:14-14]().
2.  **Deterministic Gates:** The `scripts/gate-investigations.mjs` script acts as a gatekeeper. No investigation occurs unless a metric exceeds a specific threshold [skills/vercel-optimize/SKILL.md:15-15]().
3.  **Candidate-Bound Scope:** The agent is only permitted to read files explicitly named by a candidate or found in a route-local import chain [skills/vercel-optimize/SKILL.md:16-16]().
4.  **Version-Aware Citations:** Only documentation from the allow-listed `references/docs-library.json` can be cited [skills/vercel-optimize/SKILL.md:17-17]().

### System Data Flow: From CLI to Signals

The following diagram illustrates how the system transitions from the Natural Language request to the generation of a `signals.json` file using the Vercel CLI.

**Diagram: Signal Collection and Resolution**
```mermaid
graph TD
    User["User Prompt: 'optimize this project'"] --> Trigger["SKILL.md Activation"]
    Trigger --> CLI_Check["checkCliVersion() lib/vercel.mjs"]
    CLI_Check --> Auth_Check["checkAuth() lib/vercel.mjs"]
    
    subgraph "Scope Resolution Space"
        Auth_Check --> Resolve_Proj["resolveProjectId() lib/vercel.mjs"]
        Resolve_Proj --> Read_Repo["readProjectJson() - reads .vercel/repo.json"]
        Read_Repo --> Resolve_Scope["resolveCommandScope() - determines --scope slug"]
    end

    subgraph "Data Ingestion Space"
        Resolve_Scope --> Collect["collect-signals.mjs"]
        Collect --> Vercel_API["Vercel CLI: metrics, usage, contract"]
        Vercel_API --> Raw_Signals["vercel-signals.json"]
        Raw_Signals --> Merge["merge-signals.mjs"]
        Merge --> Final_Signals["signals.json (SCHEMA_VERSION 1.2)"]
    end
```
Sources: [skills/vercel-optimize/lib/vercel.mjs:13-101](), [skills/vercel-optimize/SKILL.md:63-75]()

### Code Entity Mapping: Audit Pipeline

This diagram bridges the conceptual audit stages to the specific scripts and functions that handle the transition from raw data to actionable investigation.

**Diagram: Pipeline Execution Logic**
```mermaid
graph LR
    subgraph "Signal Processing"
        S1["collect-signals.mjs"] --> S2["scan-codebase.mjs"]
        S2 --> S3["merge-signals.mjs"]
    end

    subgraph "Deterministic Gating"
        S3 --> Gate["gate-investigations.mjs"]
        Gate --> Score["Scoring Logic (lib/scoring.mjs)"]
        Score --> Budget["budget-summary output"]
    end

    subgraph "Investigation & Reporting"
        Budget --> Dive["deep-dive.mjs"]
        Dive --> Reconcile["reconcile-candidates.mjs"]
        Reconcile --> Report["renderReport()"]
    end

    style Gate stroke-width:4px
    style S1 stroke-dasharray: 5 5
```
Sources: [skills/vercel-optimize/SKILL.md:63-73](), [skills/vercel-optimize/AGENTS.md:19-23]()

---

# Page: Audit Pipeline

# Audit Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vercel-optimize-tests/test/deep-dive.test.mjs](packages/vercel-optimize-tests/test/deep-dive.test.mjs)
- [packages/vercel-optimize-tests/test/fixtures/real-cli-output/README.md](packages/vercel-optimize-tests/test/fixtures/real-cli-output/README.md)
- [skills/vercel-optimize/SKILL.md](skills/vercel-optimize/SKILL.md)
- [skills/vercel-optimize/lib/vercel.mjs](skills/vercel-optimize/lib/vercel.mjs)
- [skills/vercel-optimize/scripts/collect-signals.mjs](skills/vercel-optimize/scripts/collect-signals.mjs)
- [skills/vercel-optimize/scripts/deep-dive.mjs](skills/vercel-optimize/scripts/deep-dive.mjs)
- [skills/vercel-optimize/scripts/scan-codebase.mjs](skills/vercel-optimize/scripts/scan-codebase.mjs)

</details>



The `vercel-optimize` skill implements an observability-first optimization pipeline designed to reduce Vercel costs and improve application performance. Unlike generic code reviews, this pipeline prioritizes issues based on production signals from the Vercel CLI before performing targeted static analysis.

## Pipeline Architecture

The pipeline follows a deterministic multi-stage process to ensure that recommendations are grounded in actual metrics and verified source code.

### Data Flow Overview

The following diagram illustrates how natural language requests are transformed into specific code-level investigations through the pipeline stages.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    UserPrompt["'Why is my Vercel bill so high?'"] -- "Trigger" --> collect["collect-signals.mjs"]
    collect -- "Vercel CLI" --> VercelAPI["Vercel Metrics API"]
    VercelAPI -- "JSON Signals" --> signals["signals.json"]
    
    subgraph "Natural Language Space"
    UserPrompt
    end

    subgraph "Intermediate Space"
    signals
    gate["gate-investigations.mjs"]
    end

    subgraph "Code Entity Space"
    scanner["scan-codebase.mjs"]
    deep["deep-dive.mjs"]
    route["Route: /api/checkout"]
    file["File: src/app/api/checkout/route.ts"]
    end

    signals --> gate
    scanner -- "Static Analysis" --> signals
    gate -- "Select Candidates" --> deep
    deep -- "Targeted Queries" --> route
    route -- "Source Mapping" --> file
```
Sources: [skills/vercel-optimize/SKILL.md:61-73](), [skills/vercel-optimize/scripts/collect-signals.mjs:2-4]()

---

## Pipeline Stages

### 1. Data Ingestion & Unification
The first stage gathers the necessary context to identify optimization opportunities.

*   **`collect-signals.mjs`**: Invokes the Vercel CLI (`v53+`) to pull production metrics, usage data, and project configurations [skills/vercel-optimize/scripts/collect-signals.mjs:61-118](). It resolves the `commandScope.cliScope` to ensure queries are executed against the correct team or personal account [skills/vercel-optimize/lib/vercel.mjs:130-142]().
*   **`scan-codebase.mjs`**: Performs a broad sweep of the repository using a suite of specialized scanners in `lib/scanners/` [skills/vercel-optimize/scripts/scan-codebase.mjs:47-61](). It maps files to logical routes (e.g., `src/app/api/route.ts` -> `/api`) to allow merging with production metrics [skills/vercel-optimize/scripts/scan-codebase.mjs:166-191]().
*   **`merge-signals.mjs`**: Unifies the CLI signals and codebase findings into a single `signals.json` file (SCHEMA_VERSION 1.2) [skills/vercel-optimize/SKILL.md:72-75]().

Sources: [skills/vercel-optimize/SKILL.md:63-75](), [skills/vercel-optimize/scripts/collect-signals.mjs:27-27](), [skills/vercel-optimize/scripts/scan-codebase.mjs:17-17]()

### 2. Candidate Selection (Gating)
The pipeline uses deterministic "gates" to prevent "hallucinating" optimizations that don't have a performance or cost impact.

*   **`gate-investigations.mjs`**: Evaluates the unified signals against a budget. It identifies "toLaunch" candidates (high-impact routes) and "platform" candidates (global project settings) [skills/vercel-optimize/scripts/deep-dive.mjs:85-86]().
*   **Scoring Model**: Candidates are scored based on metrics like `latency.p95`, `function_start_type` (cold starts), and `fdt` (Fast Data Transfer) [packages/vercel-optimize-tests/test/fixtures/real-cli-output/README.md:22-30]().

Sources: [skills/vercel-optimize/SKILL.md:15-16](), [skills/vercel-optimize/scripts/deep-dive.mjs:2-4]()

### 3. Targeted Investigation
Once candidates are selected, the pipeline performs a "Deep Dive" to gather evidence.

*   **`deep-dive.mjs`**: Runs specific, high-resolution queries for each candidate. For example, if a route is flagged as slow, it queries `vercel.function_invocation.function_duration_ms` with a `groupBy` on `route` [packages/vercel-optimize-tests/test/fixtures/real-cli-output/README.md:7-8]().
*   **`specsForCandidate`**: A deterministic function that generates the exact CLI query specifications (metrics, aggregations, and filters) required for a specific investigation kind [packages/vercel-optimize-tests/test/deep-dive.test.mjs:27-42]().

**Investigation Flow Diagram**
```mermaid
sequenceDiagram
    participant G as gate-investigations.mjs
    participant D as deep-dive.mjs
    participant V as Vercel CLI (v53)
    participant S as Source Code

    G->>D: candidate: {kind: "slow_route", route: "/api/db"}
    D->>D: specsForCandidate("slow_route")
    D->>V: vercel metrics vercel.function_invocation.count --filter "route eq '/api/db'"
    V-->>D: { rows: [...] }
    D->>S: Read src/app/api/db/route.ts
    S-->>D: code content
    D->>D: mergeIntoEvidence()
```
Sources: [skills/vercel-optimize/scripts/deep-dive.mjs:93-116](), [packages/vercel-optimize-tests/test/deep-dive.test.mjs:27-36](), [packages/vercel-optimize-tests/test/fixtures/real-cli-output/README.md:1-15]()

### 4. Reconciliation & Reporting
The final stages focus on quality control and actionable output.

*   **`reconcile-candidates.mjs`**: Filters out false positives where the code might appear unoptimized but the metrics show no negative impact [skills/vercel-optimize/SKILL.md:10-18]().
*   **`prepare-investigation-brief.mjs`**: Generates the prompts for sub-agents, including an allowlist of files they are permitted to read to prevent context bloat [skills/vercel-optimize/SKILL.md:16-16]().
*   **`verify-and-regen.mjs`**: Performs a final check of the generated recommendations against the `docs-library.json` to ensure citations are accurate and version-appropriate [skills/vercel-optimize/SKILL.md:17-18]().

Sources: [skills/vercel-optimize/SKILL.md:10-18](), [skills/vercel-optimize/scripts/scan-codebase.mjs:90-94]()

---

## Key Implementation Details

### Vercel CLI Interaction
The pipeline relies heavily on `lib/vercel.mjs` for safe shell-outs using `execFile` to prevent injection [skills/vercel-optimize/lib/vercel.mjs:1-3](). It enforces a minimum version of `v53.0.0` to support the `metrics` and `usage` commands [skills/vercel-optimize/lib/vercel.mjs:10-13]().

### Workspace Resolution
In monorepos, `scan-codebase.mjs` uses `lib/workspace-resolver.mjs` to track imports that cross package boundaries. This ensures that if a route re-exports logic from a shared library, the investigator can follow the chain to the actual implementation [skills/vercel-optimize/scripts/scan-codebase.mjs:31-42]().

| Script | Responsibility | Key Output |
| :--- | :--- | :--- |
| `collect-signals.mjs` | Metric collection | `vercel-signals.json` |
| `scan-codebase.mjs` | Static analysis | `codebase.json` |
| `merge-signals.mjs` | Data unification | `signals.json` |
| `deep-dive.mjs` | Evidence gathering | `evidence.deepDive` |

Sources: [skills/vercel-optimize/lib/vercel.mjs:1-13](), [skills/vercel-optimize/scripts/scan-codebase.mjs:31-42](), [skills/vercel-optimize/SKILL.md:63-75]()

---

# Page: Signal Collection and Observability Plus

# Signal Collection and Observability Plus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vercel-optimize-tests/test/collection-command-docs.test.mjs](packages/vercel-optimize-tests/test/collection-command-docs.test.mjs)
- [packages/vercel-optimize-tests/test/fixtures/real-cli-output/contract-commitments-empty-200.txt](packages/vercel-optimize-tests/test/fixtures/real-cli-output/contract-commitments-empty-200.txt)
- [packages/vercel-optimize-tests/test/fixtures/signals.hobby.json](packages/vercel-optimize-tests/test/fixtures/signals.hobby.json)
- [packages/vercel-optimize-tests/test/infer-plan.test.mjs](packages/vercel-optimize-tests/test/infer-plan.test.mjs)
- [packages/vercel-optimize-tests/test/observability-preflight.test.mjs](packages/vercel-optimize-tests/test/observability-preflight.test.mjs)
- [packages/vercel-optimize-tests/test/oplus-diagnose.test.mjs](packages/vercel-optimize-tests/test/oplus-diagnose.test.mjs)
- [packages/vercel-optimize-tests/test/project-facts.test.mjs](packages/vercel-optimize-tests/test/project-facts.test.mjs)
- [packages/vercel-optimize-tests/test/public-release-safety.test.mjs](packages/vercel-optimize-tests/test/public-release-safety.test.mjs)
- [packages/vercel-optimize-tests/test/voice-drift.test.mjs](packages/vercel-optimize-tests/test/voice-drift.test.mjs)
- [skills/vercel-optimize/lib/scanners/turbo-force-bypass.mjs](skills/vercel-optimize/lib/scanners/turbo-force-bypass.mjs)
- [skills/vercel-optimize/lib/scanners/use-cache-date-stamp.mjs](skills/vercel-optimize/lib/scanners/use-cache-date-stamp.mjs)
- [skills/vercel-optimize/references/data-collection.md](skills/vercel-optimize/references/data-collection.md)
- [skills/vercel-optimize/references/observability-plus.md](skills/vercel-optimize/references/observability-plus.md)
- [skills/vercel-optimize/references/voice.md](skills/vercel-optimize/references/voice.md)
- [skills/vercel-optimize/scripts/collect-signals.mjs](skills/vercel-optimize/scripts/collect-signals.mjs)

</details>



The `vercel-optimize` skill relies on a data-driven pipeline to identify performance bottlenecks and cost-reduction opportunities. The primary entry point for this data ingestion is `collect-signals.mjs`, which gathers environment metadata, project configurations, and observability metrics from the Vercel platform [skills/vercel-optimize/scripts/collect-signals.mjs:1-4]().

## Overview of collect-signals.mjs

`collect-signals.mjs` is a Node.js script that serves as the ingestion layer. It probes the Vercel CLI for capabilities, resolves project and organization IDs, and queries the Vercel Metrics API [skills/vercel-optimize/scripts/collect-signals.mjs:2-4](). It is designed to degrade gracefully: if certain data (like Observability Plus metrics) is unavailable, it marks the signal as blocked rather than failing the entire execution [skills/vercel-optimize/scripts/collect-signals.mjs:4-5]().

### Data Flow and Execution Sequence

The script follows a deterministic sequence to ensure security and data integrity:
1.  **CLI & Auth Check**: Validates that Vercel CLI v53+ is installed and the user is authenticated [skills/vercel-optimize/scripts/collect-signals.mjs:61-67]().
2.  **Project Resolution**: Resolves the `projectId` and `orgId` from the environment, local `.vercel/` files, or arguments [skills/vercel-optimize/scripts/collect-signals.mjs:69-80]().
3.  **Framework Detection**: Calls `detectStack()` to identify the tech stack (e.g., Next.js, SvelteKit) [skills/vercel-optimize/scripts/collect-signals.mjs:83-85]().
4.  **Scope Verification**: Ensures the authenticated CLI session has access to the resolved project and organization [skills/vercel-optimize/scripts/collect-signals.mjs:133-139]().
5.  **Observability Preflight**: Checks if the project has Observability Plus enabled [skills/vercel-optimize/scripts/collect-signals.mjs:141-154]().
6.  **Metric Fan-out**: If usable, queries multiple metrics (duration, cache hits, etc.) over a 14-day window [skills/vercel-optimize/scripts/collect-signals.mjs:165-184]().

**Sources**: [skills/vercel-optimize/scripts/collect-signals.mjs:58-184](), [skills/vercel-optimize/references/data-collection.md:71-80]()

## The signals.json Schema (v1.2)

The output of the collection process is a unified JSON document. This schema is the "source of truth" for all downstream gating and investigation logic [skills/vercel-optimize/references/data-collection.md:15-17]().

| Field | Description |
| :--- | :--- |
| `schemaVersion` | Fixed at `1.2` for compatibility [skills/vercel-optimize/scripts/collect-signals.mjs:27](). |
| `projectIdSource` | Tracks where the ID was found (e.g., `project.json`, `env`) [skills/vercel-optimize/references/data-collection.md:28](). |
| `frameworkSupport` | Object containing `status` (`supported`, `limited`, or `unsupported`) [skills/vercel-optimize/references/data-collection.md:36-43](). |
| `observabilityPlusBlocker` | The specific code explaining why metrics are missing [skills/vercel-optimize/references/data-collection.md:49](). |
| `plan` | Inferred billing tier (`hobby`, `pro`, `enterprise`, or `uncertain`) [skills/vercel-optimize/references/data-collection.md:51](). |
| `metrics` | Key-value map of query results (e.g., `vercel.request.count`) [skills/vercel-optimize/references/data-collection.md:58](). |

**Sources**: [skills/vercel-optimize/scripts/collect-signals.mjs:27](), [skills/vercel-optimize/references/data-collection.md:19-61]()

## Observability Plus Gating and Blockers

Observability Plus provides the per-route granularity required to rank fixes by actual impact (e.g., "slowest routes" or "most expensive functions") [skills/vercel-optimize/references/observability-plus.md:5-7]().

### Blocker Codes
When metrics cannot be retrieved, `diagnoseObservabilityPlus` assigns a blocker code [packages/vercel-optimize-tests/test/oplus-diagnose.test.mjs:7]():

*   `no_oplus_probe`: The team does not expose the metrics API [skills/vercel-optimize/references/observability-plus.md:78]().
*   `payment_required`: Metrics are recognized but unusable due to subscription status [skills/vercel-optimize/references/observability-plus.md:77]().
*   `daily_quota_exceeded`: The Vercel API query limit for the day has been reached [packages/vercel-optimize-tests/test/oplus-diagnose.test.mjs:51]().
*   `forbidden`: Auth scope mismatch (CLI is on the wrong team) [skills/vercel-optimize/references/observability-plus.md:80]().
*   `no_traffic`: The project has no traffic in the `14d` window [skills/vercel-optimize/references/observability-plus.md:97]().

### diagnoseObservabilityPlus Logic
The diagnosis logic is defensive. It uses a "canary" query (`vercel.request.count`) to test access before attempting a full fan-out of slower queries [skills/vercel-optimize/scripts/collect-signals.mjs:168-174](). If any single query returns rows, the system marks the signal as `usable: true`, even if other specific metrics fail [packages/vercel-optimize-tests/test/oplus-diagnose.test.mjs:109-114]().

**Sources**: [skills/vercel-optimize/references/observability-plus.md:73-84](), [packages/vercel-optimize-tests/test/oplus-diagnose.test.mjs:9-146]()

## The Stop-And-Ask Workflow

If `signals.observabilityPlusBlocker` is present, the agent must not silently continue. It triggers a "Stop-And-Ask" workflow to let the user decide between upgrading or proceeding with limited data [skills/vercel-optimize/references/observability-plus.md:1-3]().

### Natural Language to Code Entity Mapping
This diagram illustrates how the Stop-And-Ask workflow bridges user interaction with the internal signal state.

```mermaid
graph TD
    subgraph "Natural Language Space (User Interaction)"
        U1["User: 'Run audit'"]
        U2["Agent: 'Metrics unavailable. Continue in scanner-only?'"]
        U3["User: 'Yes, scanner-only'"]
    end

    subgraph "Code Entity Space (vercel-optimize)"
        S1["collect-signals.mjs"]
        D1["diagnoseObservabilityPlus()"]
        R1["observability-plus.md (Templates)"]
        J1["signals.json (observabilityPlusBlocker)"]
    end

    U1 --> S1
    S1 --> D1
    D1 --> J1
    J1 -- "has blocker" --> R1
    R1 --> U2
    U3 -- "--continue-without-observability" --> S1
```
**Sources**: [skills/vercel-optimize/references/observability-plus.md:22-38](), [skills/vercel-optimize/scripts/collect-signals.mjs:37-40](), [packages/vercel-optimize-tests/test/oplus-diagnose.test.mjs:7]()

## Scanner-Only Fallback Mode

If the user chooses "Run scanner-only", the pipeline restarts with the `--continue-without-observability` flag [skills/vercel-optimize/references/observability-plus.md:103](). 

1.  **Metric Skip**: The collector bypasses the metric fan-out [skills/vercel-optimize/references/observability-plus.md:80]().
2.  **Static Analysis**: `scan-codebase.mjs` runs to find traffic-independent issues (e.g., unoptimized images, missing headers) [skills/vercel-optimize/references/data-collection.md:17]().
3.  **Gate Filtering**: The orchestrator filters out gates that strictly require metrics (like `slow_route` or `cold_start`) [skills/vercel-optimize/references/observability-plus.md:9-18]().
4.  **Report Annotation**: The final report includes a "Data Gap" notice, explaining that recommendations are not ranked by observed traffic [skills/vercel-optimize/references/observability-plus.md:106-108]().

### Signal Collection Architecture
The relationship between CLI commands and the final merged signal document.

```mermaid
graph LR
    subgraph "Vercel CLI Entities"
        C1["vercel whoami"]
        C2["vercel api /v9/projects"]
        C3["vercel metrics"]
        C4["vercel usage"]
    end

    subgraph "Processing Logic"
        P1["collect-signals.mjs"]
        P2["detectStack()"]
        P3["classifyFrameworkSupport()"]
    end

    subgraph "Output Artifact"
        A1["signals.json (v1.2)"]
    end

    C1 & C2 & C3 & C4 --> P1
    P2 --> P1
    P3 --> P1
    P1 --> A1
```
**Sources**: [skills/vercel-optimize/scripts/collect-signals.mjs:6-23](), [skills/vercel-optimize/references/data-collection.md:71-84](), [skills/vercel-optimize/references/data-collection.md:19-61]()

---

# Page: Gating, Scoring, and Candidate Selection

# Gating, Scoring, and Candidate Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vercel-optimize-tests/test/budget-summary.test.mjs](packages/vercel-optimize-tests/test/budget-summary.test.mjs)
- [packages/vercel-optimize-tests/test/flags-gate.test.mjs](packages/vercel-optimize-tests/test/flags-gate.test.mjs)
- [packages/vercel-optimize-tests/test/investigation-brief.test.mjs](packages/vercel-optimize-tests/test/investigation-brief.test.mjs)
- [packages/vercel-optimize-tests/test/support-topics.test.mjs](packages/vercel-optimize-tests/test/support-topics.test.mjs)
- [skills/vercel-optimize/lib/budget-summary.mjs](skills/vercel-optimize/lib/budget-summary.mjs)
- [skills/vercel-optimize/lib/gates/hard-gates.mjs](skills/vercel-optimize/lib/gates/hard-gates.mjs)
- [skills/vercel-optimize/lib/gates/index.mjs](skills/vercel-optimize/lib/gates/index.mjs)
- [skills/vercel-optimize/lib/gates/slow-route.mjs](skills/vercel-optimize/lib/gates/slow-route.mjs)
- [skills/vercel-optimize/lib/investigation-brief.mjs](skills/vercel-optimize/lib/investigation-brief.mjs)
- [skills/vercel-optimize/references/candidates.md](skills/vercel-optimize/references/candidates.md)
- [skills/vercel-optimize/references/doctrine.md](skills/vercel-optimize/references/doctrine.md)
- [skills/vercel-optimize/references/scoring.md](skills/vercel-optimize/references/scoring.md)
- [skills/vercel-optimize/scripts/budget-summary.mjs](skills/vercel-optimize/scripts/budget-summary.mjs)

</details>



The `vercel-optimize` skill employs a deterministic gating system to transform high-volume observability data into a manageable set of investigation candidates. This process ensures that the agent only investigates issues that meet specific statistical thresholds for traffic, cost, or performance impact, preventing "noisy" recommendations.

## Overview of the Gating Pipeline

The gating system is the second stage of the optimization pipeline, following signal collection. It is implemented in `gate-investigations.mjs` and is strictly deterministic—it uses pure JavaScript logic without LLM intervention to ensure reproducibility and trust [skills/vercel-optimize/references/doctrine.md:22-25]().

### Data Flow from Signals to Selection

The following diagram illustrates how `signals.json` is processed through the gate modules to produce the final investigation budget.

**Gating System Architecture**
```mermaid
graph TD
    subgraph "Input Space"
        S["signals.json"]
    end

    subgraph "Gating Logic (Code Entity Space)"
        G["gate-investigations.mjs"]
        HG["applyHardGates()"]
        GM["lib/gates/*.mjs"]
        BS["buildBudgetSummary()"]
    end

    subgraph "Selection Logic"
        PR["Priority Scoring"]
        DIV["Diversity Guardrail"]
        BDG["Candidate Budget"]
    end

    S --> G
    G --> HG
    HG --> GM
    GM --> PR
    PR --> DIV
    DIV --> BDG
    BDG --> BS
    BS --> OUT["budget-summary.mjs output"]
```
Sources: [skills/vercel-optimize/scripts/gate-investigations.mjs:1-20](), [skills/vercel-optimize/lib/gates/hard-gates.mjs:15-36](), [skills/vercel-optimize/lib/budget-summary.mjs:8-16]()

## Gate Types and Thresholds

The system utilizes 15 distinct gate types, each defined in `lib/gates/`. Each gate defines a `threshold` expression and a `gate()` function that returns `Candidate` objects [skills/vercel-optimize/references/candidates.md:7-9]().

### Core Gate Categories

| Gate ID | Threshold Logic | Scope | Primary Metric |
| :--- | :--- | :--- | :--- |
| `slow_route` | `(p95 > 500ms AND inv >= 1400) OR (p95 > 1500ms AND inv >= 250)` | Route | `fnDurationP95ByRoute` |
| `cold_start` | `coldPct > 0.4 AND total >= 1000` | Route | `function_start_type` |
| `isr_overrevalidation` | `writes/reads > 0.5 AND writes > 100` | Route | `isrReadsByRoute` / `isrWritesByRoute` |
| `external_api_slow` | `p75Ms > 2000 AND callCount >= 500` | Route | `externalApiLatency` |
| `platform_bot_protection` | `botIdEnabled=false AND (botPct >= 0.05 OR requests >= 14k/14d)` | Account | `edge-requests` |

Sources: [skills/vercel-optimize/lib/gates/slow-route.mjs:13-21](), [skills/vercel-optimize/references/candidates.md:24-64]()

### Hard Gating Logic
Before budget application, certain routes are "hard-gated" (excluded) if they are known orchestration endpoints that should not be optimized.
*   **Vercel Flags**: `/.well-known/vercel/flags` is excluded if `@vercel/flags` is detected [skills/vercel-optimize/lib/gates/hard-gates.mjs:3-9]().
*   **Vercel Workflow**: `/.well-known/workflow/*` and `/api/.well-known/workflow/*` are excluded as long-running step/flow requests are expected behavior [skills/vercel-optimize/lib/gates/hard-gates.mjs:10-13]().

Sources: [skills/vercel-optimize/lib/gates/hard-gates.mjs:15-36]()

## Scoring and Priority Model

Candidates are assigned a numeric `priority` to determine which ones enter the investigation budget first. The priority calculation varies by gate kind but generally follows the principle of `traffic × impact`.

### Internal Priority Calculation
For `slow_route` candidates, the priority is calculated as:
`priority = Math.round(p95Ms * Math.max(invocations, 1) / 1000)` [skills/vercel-optimize/lib/gates/slow-route.mjs:35-35]().

For cost-based recommendations, the internal sort key (never rendered to users) is:
`priority = currentDimensionCost × fractionReduced × confidence` [skills/vercel-optimize/references/scoring.md:87-88]().

### Impact Magnitude Framing
While internal scoring is precise, customer-facing cost impact is framed in **Magnitude Buckets** to account for traffic variance and billing fluctuations [skills/vercel-optimize/references/scoring.md:32-42]().

| Estimated Reduction | Magnitude | Customer-facing Phrase |
| :--- | :--- | :--- |
| < $5 | `negligible` | "small cost impact at current traffic" |
| $5 – $50 | `small` | "low-tens of dollars per month at current traffic" |
| $50 – $500 | `medium` | "hundreds of dollars per month at current traffic" |
| > $5,000 | `very-large` | "thousands+ of dollars per month at current traffic" |

Sources: [skills/vercel-optimize/references/scoring.md:34-40]()

## Candidate Selection and Budgeting

The `DEFAULT_MAX_CODE_CANDIDATES` is set to **6** [skills/vercel-optimize/lib/gates/index.mjs:41-42](). This budget prevents the agent from performing too many concurrent deep-dives, which would degrade performance and context quality.

### Budget Summary Workflow
The `buildBudgetSummary` function determines if the user should be asked to expand the audit scope [skills/vercel-optimize/lib/budget-summary.mjs:8-16]().

1.  **Check Skips**: If candidates were skipped due to the budget (`skippedByBudget`), the system flags `shouldAsk = true` [skills/vercel-optimize/lib/budget-summary.mjs:18-27]().
2.  **Diversity Guardrail**: Account-level "platform" recommendations (e.g., Fluid Compute, Bot Protection) are capped at **3** to ensure the report isn't dominated by platform toggles [skills/vercel-optimize/references/scoring.md:20-20]().
3.  **User Interaction**: The system generates a `chatPreview` showing what is being investigated now vs. what is gated [skills/vercel-optimize/lib/budget-summary.mjs:72-87]().

**Candidate Selection Logic**
```mermaid
graph TD
    subgraph "Candidate Pool"
        C1["Candidate A (P=5000)"]
        C2["Candidate B (P=4000)"]
        C3["Candidate C (P=100)"]
    end

    subgraph "Budgeting (budget-summary.mjs)"
        B["Max Candidates: 6"]
        L["toLaunch List"]
        G["gated List"]
    end

    C1 -->|"Priority > Threshold"| L
    C2 -->|"Priority > Threshold"| L
    C3 -->|"Budget Full"| G

    L -->|"Reported as"| R1["Investigating Now"]
    G -->|"Reported as"| R2["Skipped by Budget"]
```
Sources: [skills/vercel-optimize/lib/budget-summary.mjs:8-30](), [skills/vercel-optimize/references/scoring.md:85-90]()

## Implementation Details

### Key Files and Functions
*   **`gate-investigations.mjs`**: The main entry point for the gating script [skills/vercel-optimize/scripts/gate-investigations.mjs]().
*   **`lib/gates/index.mjs`**: Registry of all active gates and the `GATE_VERSION` (currently `1.8.0`) [skills/vercel-optimize/lib/gates/index.mjs:20-45]().
*   **`lib/budget-summary.mjs`**: Logic for building the `Audit scope` section and the "Stop-and-Ask" payload [skills/vercel-optimize/lib/budget-summary.mjs:1-70]().
*   **`withRouteShapeWarnings()`**: A utility used in gates to annotate candidates with warnings if the route mapping seems unstable [skills/vercel-optimize/lib/gates/slow-route.mjs:46-46]().

### Disqualification Logic
Gates can mark candidates as `disqualified` even if they meet the threshold. For example, `slow_route` will disqualify a route if its 5xx error rate is > 50%, as the latency likely reflects crash time rather than performance bottlenecks; these are instead handled by the `route_errors` gate [skills/vercel-optimize/lib/gates/slow-route.mjs:1-7]().

Sources: [skills/vercel-optimize/lib/gates/slow-route.mjs:42-45](), [skills/vercel-optimize/lib/gates/index.mjs:1-16]()

---

# Page: Report Generation and Verification

# Report Generation and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vercel-optimize-tests/test/grade-and-verify.test.mjs](packages/vercel-optimize-tests/test/grade-and-verify.test.mjs)
- [packages/vercel-optimize-tests/test/render-report.test.mjs](packages/vercel-optimize-tests/test/render-report.test.mjs)
- [skills/vercel-optimize/lib/extract-claims.mjs](skills/vercel-optimize/lib/extract-claims.mjs)
- [skills/vercel-optimize/lib/render-report.mjs](skills/vercel-optimize/lib/render-report.mjs)
- [skills/vercel-optimize/lib/verify-claim.mjs](skills/vercel-optimize/lib/verify-claim.mjs)
- [skills/vercel-optimize/references/playbooks/ai-application.md](skills/vercel-optimize/references/playbooks/ai-application.md)
- [skills/vercel-optimize/references/recommendations.md](skills/vercel-optimize/references/recommendations.md)
- [skills/vercel-optimize/references/verification.md](skills/vercel-optimize/references/verification.md)
- [skills/vercel-optimize/scripts/render-report.mjs](skills/vercel-optimize/scripts/render-report.mjs)

</details>



The `vercel-optimize` skill concludes its audit pipeline by transforming raw investigation data into a structured, customer-facing Markdown report. This process involves deterministic rendering, a multi-stage verification pipeline to prevent LLM hallucinations, and a quality-control "grade-and-verify" step that ensures only high-confidence recommendations reach the user.

## Report Structure and Rendering

The report is generated by `renderReport` in `skills/vercel-optimize/lib/render-report.mjs` [skills/vercel-optimize/lib/render-report.mjs:15-15](). It follows a deterministic pattern where the same inputs produce byte-identical outputs, facilitating testing and consistency [skills/vercel-optimize/lib/render-report.mjs:1-1]().

### Markdown Report Schema
The final report is organized into the following sections [packages/vercel-optimize-tests/test/render-report.test.mjs:98-112]():

| Section | Content |
| :--- | :--- |
| **Metadata** | Project name, framework stack, Vercel plan, and usage period [skills/vercel-optimize/lib/render-report.mjs:31-33](). |
| **Cost Breakdown** | Visual breakdown of billed costs by service (Function Duration, Edge Requests, etc.) [skills/vercel-optimize/lib/render-report.mjs:48-52](). |
| **Highest-impact** | A curated list of the top 5 recommendations by impact score [skills/vercel-optimize/lib/render-report.mjs:61-77](). |
| **Impact Tiers** | Recommendations grouped by High, Medium, and Low impact [skills/vercel-optimize/lib/render-report.mjs:80-95](). |
| **Detailed View** | Full implementation details, including before/after code fences [skills/vercel-optimize/lib/render-report.mjs:97-105](). |
| **Platform Recs** | Vercel platform-level settings (e.g., Fluid Compute, OIDC) [skills/vercel-optimize/lib/render-report.mjs:108-116](). |
| **Observations** | Signals discovered that are not yet "ready-to-apply" recommendations [skills/vercel-optimize/lib/render-report.mjs:120-132](). |
| **Abstentions** | Transparency section showing what was investigated but held back [skills/vercel-optimize/lib/render-report.mjs:135-163](). |

### Recommendation Schema
Each recommendation follows a strict TypeScript interface to ensure the LLM provides actionable data [skills/vercel-optimize/references/recommendations.md:16-75]():

*   **`what`**: One-line impact-lead summary (e.g., "Add Cache-Control with s-maxage to /api/products") [skills/vercel-optimize/references/recommendations.md:21-21]().
*   **`why`**: Root cause analysis citing specific codebase findings and observability counts [skills/vercel-optimize/references/recommendations.md:22-22]().
*   **`fix`**: Step-by-step implementation guide [skills/vercel-optimize/references/recommendations.md:23-23]().
*   **`impactTier`**: Categorization into `high`, `medium`, or `low` [skills/vercel-optimize/references/recommendations.md:40-40]().
*   **`effort`**: Implementation difficulty [skills/vercel-optimize/references/recommendations.md:25-25]().
*   **`citations`**: URLs from the allowed `docs-library.json` [skills/vercel-optimize/references/recommendations.md:44-44]().

**Sources:** [skills/vercel-optimize/lib/render-report.mjs:1-163](), [packages/vercel-optimize-tests/test/render-report.test.mjs:98-112](), [skills/vercel-optimize/references/recommendations.md:16-75]()

---

## Verification Pipeline

Because recommendations are generated by an LLM, the system uses mechanical verification (grep, filesystem access, and JSON checks) to catch hallucinations [skills/vercel-optimize/references/verification.md:13-17]().

### Extracting and Verifying Claims
The pipeline uses `extractClaims` [skills/vercel-optimize/lib/extract-claims.mjs:3-3]() to identify verifiable statements and `verifyClaim` [skills/vercel-optimize/lib/verify-claim.mjs:15-15]() to check them against the environment.

### Claim Types and Handlers
The system supports over 30 claim types, including:

| Claim Type | Logic |
| :--- | :--- |
| `file_exists` | Checks `fs.access` for the cited file path [skills/vercel-optimize/lib/verify-claim.mjs:79-88](). |
| `pattern_count` | Greps file for a specific pattern and matches the count [skills/vercel-optimize/lib/verify-claim.mjs:90-108](). |
| `code_snippet` | Verifies the `currentBehavior` snippet actually exists in the source [skills/vercel-optimize/references/verification.md:31-31](). |
| `citation_in_library` | Ensures URLs are in the authorized `docs-library.json` [skills/vercel-optimize/lib/verify-claim.mjs:26-26](). |
| `contradiction` | Checks if the recommendation contradicts current project settings [skills/vercel-optimize/lib/verify-claim.mjs:63-77](). |

### Verification Data Flow
This diagram illustrates how Natural Language claims in the recommendation are mapped to Code Entity Space for verification.

**Claim Verification Logic**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Output)"
        REC["Recommendation Object"]
        REC_WHY["'why' field: 'src/app/api/route.ts:22 is slow'"]
        REC_FIX["'fix' field: 'Add Cache-Control'"]
    end

    subgraph "Verification Engine"
        EXTRACT["extract-claims.mjs"]
        VERIFY["verify-claim.mjs"]
    end

    subgraph "Code Entity Space (Filesystem & Signals)"
        FS["Filesystem (src/app/api/route.ts)"]
        SIGNALS["signals.json (metrics/usage)"]
        DOCS["docs-library.json (citations)"]
    end

    REC --> EXTRACT
    EXTRACT -- "file_exists" --> VERIFY
    EXTRACT -- "citation_in_library" --> VERIFY
    
    VERIFY -- "fs.access" --> FS
    VERIFY -- "JSON lookup" --> SIGNALS
    VERIFY -- "URL check" --> DOCS
    
    VERIFY -- "Disposition: verified/failed" --> REPORT["render-report.mjs"]
```
**Sources:** [skills/vercel-optimize/lib/extract-claims.mjs:3-51](), [skills/vercel-optimize/lib/verify-claim.mjs:15-108](), [skills/vercel-optimize/references/verification.md:21-56]()

---

## Quality Control: Grade and Verify

The final quality gate is the `grade-and-verify` step. It assigns a numerical score to each recommendation based on a weighted rubric [packages/vercel-optimize-tests/test/grade-and-verify.test.mjs:14-16]().

### Grading Rubric (May 2026 Weights)
1.  **Grounding (35%)**: Does the recommendation match known findings? [packages/vercel-optimize-tests/test/grade-and-verify.test.mjs:15-15]()
2.  **Evidence (30%)**: Are there specific file:line references and metrics? [packages/vercel-optimize-tests/test/grade-and-verify.test.mjs:15-15]()
3.  **Specificity (20%)**: Is the fix precise or generic? [packages/vercel-optimize-tests/test/grade-and-verify.test.mjs:15-15]()
4.  **Actionability (15%)**: Is the tone direct and free of hedge words like "consider"? [packages/vercel-optimize-tests/test/grade-and-verify.test.mjs:16-16](), [packages/vercel-optimize-tests/test/grade-and-verify.test.mjs:47-51]()

### Quality Floor and Regen
*   **Quality Floor**: Recommendations with an overall score below **0.55** are dropped [skills/vercel-optimize/scripts/render-report.mjs:58-58]().
*   **Regen Trigger**: If the verification `passRate` (verified claims / total verifiable claims) is too low, the system may trigger a re-generation of the recommendation [skills/vercel-optimize/references/verification.md:82-84]().

### Abstention Categories
If a candidate does not result in a recommendation, it is categorized into one of two "Abstention" buckets for transparency [skills/vercel-optimize/lib/render-report.mjs:28-28]():
1.  **`needsEvidence`**: Investigated, but automated checks (verification) failed or quality was too low [skills/vercel-optimize/lib/render-report.mjs:135-138]().
2.  **`noChange`**: Investigated, and the system determined no optimization was supported or required [skills/vercel-optimize/lib/render-report.mjs:150-153]().

**Quality Control Pipeline**
```mermaid
graph LR
    subgraph "Input"
        RAW_REC["Raw Recommendation"]
    end

    subgraph "Processing"
        GRADER["grade-recommendation.mjs"]
        FLOOR["applyQualityFloor()"]
        REGEN["verify-and-regen.mjs"]
    end

    subgraph "Output"
        READY["Ready to Apply"]
        ABSTAIN["Abstentions Table"]
    end

    RAW_REC --> GRADER
    GRADER --> FLOOR
    FLOOR -- "Score >= 0.55" --> REGEN
    FLOOR -- "Score < 0.55" --> ABSTAIN
    
    REGEN -- "PassRate High" --> READY
    REGEN -- "PassRate Low" --> ABSTAIN
```
**Sources:** [skills/vercel-optimize/lib/grade-recommendation.mjs:7-7](), [packages/vercel-optimize-tests/test/grade-and-verify.test.mjs:14-86](), [skills/vercel-optimize/scripts/render-report.mjs:55-140]()

---

# Page: Scanners and Static Analysis

# Scanners and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vercel-optimize-tests/test/account-scope-grading.test.mjs](packages/vercel-optimize-tests/test/account-scope-grading.test.mjs)
- [packages/vercel-optimize-tests/test/framework-support.test.mjs](packages/vercel-optimize-tests/test/framework-support.test.mjs)
- [packages/vercel-optimize-tests/test/scan-codebase-layouts.test.mjs](packages/vercel-optimize-tests/test/scan-codebase-layouts.test.mjs)
- [skills/vercel-optimize/lib/framework-support.mjs](skills/vercel-optimize/lib/framework-support.mjs)
- [skills/vercel-optimize/lib/scanners/edge-heavy-import.mjs](skills/vercel-optimize/lib/scanners/edge-heavy-import.mjs)
- [skills/vercel-optimize/lib/scanners/large-static-asset.mjs](skills/vercel-optimize/lib/scanners/large-static-asset.mjs)
- [skills/vercel-optimize/references/scanner-patterns.md](skills/vercel-optimize/references/scanner-patterns.md)

</details>



The `vercel-optimize` skill utilizes a suite of static code scanners located in `lib/scanners/` to identify architectural anti-patterns that contribute to excessive Vercel costs or performance degradation. These scanners operate in parallel with metric-driven investigations, providing a hybrid analysis that combines real-world observability data with source code evidence.

## Overview of Scanners

Scanners are AST/grep-style tools designed to detect specific known anti-patterns. Each scanner is a self-contained module that exports `metadata` (defining its identity, severity, and billing impact) and a `scan` function.

### Key Detection Categories

| Scanner ID | Detection Target | Billing Dimension | Traffic Independent |
|:---|:---|:---|:---|
| `force-dynamic` | Use of `export const dynamic = 'force-dynamic'` | `function-duration` | No |
| `missing-cache-headers` | GET handlers or `fetch` calls without caching | `edge-requests` | No |
| `large-static-asset` | Files in `public/` exceeding 500 KB | `bandwidth` | **Yes** |
| `edge-heavy-import` | Node-only/heavy SDKs in Edge Runtime | `function-duration` | **Yes** |
| `middleware-broad-matcher` | Middleware running on static assets/images | `edge-requests` | **Yes** |
| `unoptimized-image` | Standard `<img>` tags instead of `next/image` | `bandwidth` | No |
| `turbo-force-bypass` | Disabling Turbopack/Caching in build scripts | `build-minutes` | **Yes** |
| `use-cache-date-stamp` | `'use cache'` with volatile date stamps | `function-duration` | No |

**Sources:** [skills/vercel-optimize/references/scanner-patterns.md:5-133](), [skills/vercel-optimize/lib/scanners/large-static-asset.mjs:14-30](), [skills/vercel-optimize/lib/scanners/edge-heavy-import.mjs:29-45]()

## Implementation Detail: Scanner Workflow

The static analysis phase is triggered during the `scan-codebase.mjs` execution. The system differentiates between "Traffic-Dependent" and "Traffic-Independent" findings. 

1.  **Traffic-Dependent:** Findings on routes that have no recorded traffic in the observability signals are dropped to reduce noise.
2.  **Traffic-Independent:** Critical architectural issues (like oversized assets or misconfigured middleware) are retained even if they reside on "cold" paths [skills/vercel-optimize/references/scanner-patterns.md:7-8]().

### Data Flow: From Code to Candidate

The following diagram illustrates how the `scan-codebase.mjs` script orchestrates scanners to produce candidates for the optimization report.

**Scanner Execution and Candidate Generation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Optimize my Vercel bill'"]
    end

    subgraph "Code Entity Space"
        ScanScript["scan-codebase.mjs"]
        ScannerLib["lib/scanners/*.mjs"]
        FrameworkSupport["lib/framework-support.mjs"]
        
        Scanner1["edge-heavy-import.mjs"]
        Scanner2["large-static-asset.mjs"]
        Scanner3["force-dynamic.mjs"]
        
        Output["scanner-findings.json"]
    end

    UserPrompt --> ScanScript
    ScanScript --> FrameworkSupport
    ScanScript --> ScannerLib
    
    ScannerLib --> Scanner1
    ScannerLib --> Scanner2
    ScannerLib --> Scanner3
    
    Scanner1 -- "Detects node: imports in Edge" --> Output
    Scanner2 -- "Detects >500KB in public/" --> Output
    Scanner3 -- "Detects dynamic='force-dynamic'" --> Output
```
**Sources:** [packages/vercel-optimize-tests/test/scan-codebase-layouts.test.mjs:12-14](), [skills/vercel-optimize/lib/scanners/edge-heavy-import.mjs:47-73](), [skills/vercel-optimize/lib/scanners/large-static-asset.mjs:34-56]()

## Deep Dive: Specialized Scanners

### Large Static Assets (`large-static-asset.mjs`)
This scanner performs a direct filesystem walk of the `public/` directory using `fs.stat` [skills/vercel-optimize/lib/scanners/large-static-asset.mjs:34-36](). It ignores specific extensions like `.html`, `.json`, and `.ico` [skills/vercel-optimize/lib/scanners/large-static-asset.mjs:11-12]().
*   **Threshold:** 500,000 bytes [skills/vercel-optimize/lib/scanners/large-static-asset.mjs:8]().
*   **Logic:** If a file exceeds the threshold, it records the size and path as evidence [skills/vercel-optimize/lib/scanners/large-static-asset.mjs:41-49]().

### Edge Heavy Imports (`edge-heavy-import.mjs`)
This scanner identifies imports that are incompatible with or detrimental to the Edge Runtime.
*   **Trigger:** Files named `middleware.ts` or files containing `export const runtime = 'edge'` [skills/vercel-optimize/lib/scanners/edge-heavy-import.mjs:75-81]().
*   **Heavy Patterns:** Includes `node:`, `sharp`, `@aws-sdk/`, `@prisma/client`, `puppeteer`, and `bcrypt` [skills/vercel-optimize/lib/scanners/edge-heavy-import.mjs:13-27]().
*   **Filtering:** It explicitly ignores `import type` statements as they are erased during compilation [skills/vercel-optimize/lib/scanners/edge-heavy-import.mjs:54-55]().

## Framework-Aware Context
Scanners rely on `framework-support.mjs` to understand the project structure. This ensures that route-to-file mapping is accurate for Next.js, SvelteKit, and Nuxt [skills/vercel-optimize/lib/framework-support.mjs:1-12]().

**Framework Support Classification**
```mermaid
graph LR
    subgraph "Detection Logic"
        classifyFrameworkSupport["classifyFrameworkSupport()"]
        normalizeFramework["normalizeFramework()"]
    end

    subgraph "Support Tiers"
        Supported["'supported' (Next, SvelteKit, Nuxt)"]
        Limited["'limited' (Astro)"]
        Unsupported["'unsupported' (Hono, Remix)"]
    end

    normalizeFramework --> classifyFrameworkSupport
    classifyFrameworkSupport --> Supported
    classifyFrameworkSupport --> Limited
    classifyFrameworkSupport --> Unsupported
```
**Sources:** [skills/vercel-optimize/lib/framework-support.mjs:18-60](), [packages/vercel-optimize-tests/test/framework-support.test.mjs:8-33]()

## Candidate Reconciliation
After scanners generate findings, they are merged with observability signals. If a finding is `trafficIndependent: true`, it is prioritized regardless of request volume. If not, the finding must be associated with a "hot" route identified in `signals.json` to survive the reconciliation floor [skills/vercel-optimize/references/scanner-patterns.md:7-8]().

**Sources:** [packages/vercel-optimize-tests/test/account-scope-grading.test.mjs:41-53](), [skills/vercel-optimize/lib/scanners/large-static-asset.mjs:19-21]()

---

# Page: Playbooks and Support Topics

# Playbooks and Support Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vercel-optimize-tests/test/verify-and-regen-cli.test.mjs](packages/vercel-optimize-tests/test/verify-and-regen-cli.test.mjs)
- [skills/vercel-optimize/references/playbooks/content-site.md](skills/vercel-optimize/references/playbooks/content-site.md)
- [skills/vercel-optimize/references/playbooks/ecommerce.md](skills/vercel-optimize/references/playbooks/ecommerce.md)
- [skills/vercel-optimize/references/playbooks/saas.md](skills/vercel-optimize/references/playbooks/saas.md)
- [skills/vercel-optimize/references/support-topics/build-minutes-monorepo-fanout.md](skills/vercel-optimize/references/support-topics/build-minutes-monorepo-fanout.md)
- [skills/vercel-optimize/references/support-topics/cdn-cache-auth-safety.md](skills/vercel-optimize/references/support-topics/cdn-cache-auth-safety.md)
- [skills/vercel-optimize/references/support-topics/runtime-cache-reusable-data.md](skills/vercel-optimize/references/support-topics/runtime-cache-reusable-data.md)
- [skills/vercel-optimize/references/support-topics/use-cache-remote-shared-origin-data.md](skills/vercel-optimize/references/support-topics/use-cache-remote-shared-origin-data.md)

</details>



The `vercel-optimize` skill utilizes a dual-layered knowledge system to provide context-aware optimization advice. **Playbooks** provide high-level strategic guidance based on application archetypes (e.g., SaaS vs. E-commerce), while **Support Topics** act as a reference library for specific technical scenarios and safety constraints (e.g., CDN cache safety).

## Playbook System

Playbooks categorize applications into archetypes to help the agent prioritize optimization efforts based on typical billing shapes and architectural patterns.

### Application Archetypes

| Archetype | Primary Billing Drivers | Key Optimization Patterns |
| :--- | :--- | :--- |
| **SaaS** | Function Duration | `React.cache()` deduplication, parallel data loads, `after()` for non-blocking work. |
| **E-commerce** | Edge Requests, Image Optimization | Aggressive ISR, `next/image` for product catalogs, parallelizing Stripe/checkout API calls. |
| **Content Site** | Edge Requests | Pre-rendering via `generateStaticParams`, ISR for CMS updates, self-hosted fonts. |

### Archetype Deep Dives

#### 1. SaaS (Software as a Service)
SaaS applications are characterized by authenticated, multi-tenant dashboards where traffic skews toward function duration due to per-user data fetching [skills/vercel-optimize/references/playbooks/saas.md:1-7]().
*   **Implementation:** Use `React.cache()` to deduplicate database queries within the same request tree [skills/vercel-optimize/references/playbooks/saas.md:11-11]().
*   **Data Flow:** Parallelize user, org, and billing data loads via `Promise.all` [skills/vercel-optimize/references/playbooks/saas.md:12-12]().
*   **Non-Blocking Work:** Use `after()` (Next.js 15+) or `waitUntil()` for audit trails and analytics to avoid blocking the user response [skills/vercel-optimize/references/playbooks/saas.md:14-14]().

#### 2. E-commerce
E-commerce sites focus on catalog browsing and checkout flows. Image optimization is often the most significant cost factor [skills/vercel-optimize/references/playbooks/ecommerce.md:1-7]().
*   **Catalog Strategy:** Implement aggressive ISR (60s-3600s) for product pages and mandatory `next/image` usage for all product assets [skills/vercel-optimize/references/playbooks/ecommerce.md:11-11]().
*   **Checkout Optimization:** Parallelize sequential calls to external services like Stripe or inventory management [skills/vercel-optimize/references/playbooks/ecommerce.md:12-12]().
*   **Gotchas:** Avoid `force-dynamic` on store fronts and raw `<img>` tags for product variants [skills/vercel-optimize/references/playbooks/ecommerce.md:19-20]().

#### 3. Content Sites
Documentation and blogs rely heavily on static delivery and edge caching [skills/vercel-optimize/references/playbooks/content-site.md:1-7]().
*   **Pre-rendering:** Use `generateStaticParams` (App Router) or `getStaticPaths` (Pages Router) to move rendering to build time [skills/vercel-optimize/references/playbooks/content-site.md:11-11]().
*   **Search:** Avoid rebuilding search results on every request; use a pre-generated search index like Algolia or Pagefind [skills/vercel-optimize/references/playbooks/content-site.md:21-21]().

**Sources:**
[skills/vercel-optimize/references/playbooks/saas.md:1-32](), [skills/vercel-optimize/references/playbooks/ecommerce.md:1-31](), [skills/vercel-optimize/references/playbooks/content-site.md:1-31]()

---

## Support Topics Reference Library

Support topics are structured reference files used by the `vercel-optimize` pipeline to validate candidates and generate the "Investigation Brief" for sub-agents.

### Core Reference Entities

| Topic ID | Title | Purpose |
| :--- | :--- | :--- |
| `cdn-cache-auth-safety` | CDN cache auth safety | Prevents caching of private or authenticated data [skills/vercel-optimize/references/support-topics/cdn-cache-auth-safety.md:3-5](). |
| `build-minutes-monorepo-fanout` | Build Minutes monorepo fanout | Optimizes Turborepo caching to reduce build costs [skills/vercel-optimize/references/support-topics/build-minutes-monorepo-fanout.md:3-5](). |
| `runtime-cache-reusable-data` | Runtime Cache for reusable server data | Guidance on using `@vercel/functions` runtime cache [skills/vercel-optimize/references/support-topics/runtime-cache-reusable-data.md:3-5](). |
| `use-cache-remote-shared-origin-data` | Remote cache for shared origin data | Specific guidance for Next.js 16 `'use cache: remote'` [skills/vercel-optimize/references/support-topics/use-cache-remote-shared-origin-data.md:3-6](). |

### Logic and Constraints

#### CDN Cache Safety (`cdn-cache-auth-safety`)
This topic acts as a safety gate. The agent must verify that a route is a public GET path before recommending `s-maxage` [skills/vercel-optimize/references/support-topics/cdn-cache-auth-safety.md:13-13]().
*   **Evidence:** Check `methodDistribution` and `cacheBreakdown`.
*   **Negative Constraints:** Do not recommend caching for mutations, dashboards, or responses containing `private` directives or cookies [skills/vercel-optimize/references/support-topics/cdn-cache-auth-safety.md:16-19]().

#### Build Optimization (`build-minutes-monorepo-fanout`)
Addresses high Build Minutes caused by unnecessary rebuilds in monorepos [skills/vercel-optimize/references/support-topics/build-minutes-monorepo-fanout.md:14-14]().
*   **Scanners:** Detects `turbo-force-bypass` patterns [skills/vercel-optimize/references/support-topics/build-minutes-monorepo-fanout.md:7-7]().
*   **Fixes:** Recommends caching pure build tasks, adding `outputs` to `turbo.json`, or enabling "skip-unaffected builds" in the Vercel dashboard [skills/vercel-optimize/references/support-topics/build-minutes-monorepo-fanout.md:23-23]().

### Data Flow: Support Topic Integration

The following diagram illustrates how Support Topics are used during the verification and report generation phases of the `vercel-optimize` pipeline.

**Optimization Verification Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["Agent Prompt: 'Optimize my Vercel costs'"]
    end

    subgraph "Code Entity Space"
        RECS["recommendations.json"]
        SIGNALS["signals.json"]
        VERIFY_SCRIPT["verify-and-regen.mjs"]
        TOPIC_CDN["cdn-cache-auth-safety.md"]
        TOPIC_BUILD["build-minutes-monorepo-fanout.md"]
        GRADE_REC["grade-recommendation.mjs"]
        
        RECS --> VERIFY_SCRIPT
        SIGNALS --> VERIFY_SCRIPT
        VERIFY_SCRIPT --> GRADE_REC
        GRADE_REC --> TOPIC_CDN
        GRADE_REC --> TOPIC_BUILD
        
        VERIFY_SCRIPT -->|Sanitizes| OUTPUT["Verified Report"]
    end

    PROMPT -.-> VERIFY_SCRIPT
```

**Sources:**
[skills/vercel-optimize/references/support-topics/cdn-cache-auth-safety.md:1-23](), [skills/vercel-optimize/references/support-topics/build-minutes-monorepo-fanout.md:1-24](), [packages/vercel-optimize-tests/test/verify-and-regen-cli.test.mjs:14-65]()

---

## Implementation Detail: Verification and Sanitization

The `verify-and-regen.mjs` script applies support topic logic to filter out "unsafe" recommendations.

### Semantic Safety Checks
The system performs semantic validation on claims made by the agent. For example, if a recommendation suggests `cacheLife()` in Next.js, the verifier checks if the claim about CDN header behavior is accurate [packages/vercel-optimize-tests/test/verify-and-regen-cli.test.mjs:67-108]().

### Sanitization Layer
Before presenting findings, the system runs sanitizers (e.g., `window-units`) to ensure metrics are presented consistently and safely [packages/vercel-optimize-tests/test/verify-and-regen-cli.test.mjs:110-147]().

**Verification Logic Association**
```mermaid
graph LR
    subgraph "Input Data"
        R_JSON["recommendations.json"]
        S_JSON["signals.json"]
    end

    subgraph "Logic: verify-and-regen.mjs"
        CHECK_SEMANTIC["Check Claim: semantic_safety"]
        CHECK_CACHE["Check: next_cache_life_cdn_header_semantics"]
        APPLY_SANITIZER["Apply Sanitizer: window-units"]
    end

    subgraph "Results"
        VERIFIED["Verified Recommendations"]
        WITHHELD["Withheld (Security/Safety)"]
    end

    R_JSON --> CHECK_SEMANTIC
    S_JSON --> CHECK_SEMANTIC
    CHECK_SEMANTIC --> CHECK_CACHE
    CHECK_CACHE --> APPLY_SANITIZER
    APPLY_SANITIZER --> VERIFIED
    CHECK_CACHE -->|Failure| WITHHELD
```

**Sources:**
[packages/vercel-optimize-tests/test/verify-and-regen-cli.test.mjs:16-65](), [packages/vercel-optimize-tests/test/verify-and-regen-cli.test.mjs:67-108](), [packages/vercel-optimize-tests/test/verify-and-regen-cli.test.mjs:110-147]()

---

# Page: Voice, Citations, and Safety

# Voice, Citations, and Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vercel-optimize-tests/test/citations.test.mjs](packages/vercel-optimize-tests/test/citations.test.mjs)
- [packages/vercel-optimize-tests/test/collection-command-docs.test.mjs](packages/vercel-optimize-tests/test/collection-command-docs.test.mjs)
- [packages/vercel-optimize-tests/test/observability-preflight.test.mjs](packages/vercel-optimize-tests/test/observability-preflight.test.mjs)
- [packages/vercel-optimize-tests/test/sanitizers.test.mjs](packages/vercel-optimize-tests/test/sanitizers.test.mjs)
- [packages/vercel-optimize-tests/test/vercel-redaction.test.mjs](packages/vercel-optimize-tests/test/vercel-redaction.test.mjs)
- [packages/vercel-optimize-tests/test/voice-drift.test.mjs](packages/vercel-optimize-tests/test/voice-drift.test.mjs)
- [skills/vercel-optimize/lib/display-labels.mjs](skills/vercel-optimize/lib/display-labels.mjs)
- [skills/vercel-optimize/lib/observation-safety.mjs](skills/vercel-optimize/lib/observation-safety.mjs)
- [skills/vercel-optimize/lib/project-facts.mjs](skills/vercel-optimize/lib/project-facts.mjs)
- [skills/vercel-optimize/metadata.json](skills/vercel-optimize/metadata.json)
- [skills/vercel-optimize/references/docs-library.json](skills/vercel-optimize/references/docs-library.json)
- [skills/vercel-optimize/references/observability-plus.md](skills/vercel-optimize/references/observability-plus.md)
- [skills/vercel-optimize/references/voice.md](skills/vercel-optimize/references/voice.md)

</details>



This page documents the standards and implementation details for maintaining professional communication, ensuring factual accuracy through a curated citation system, and enforcing safety boundaries within the `agent-skills` repository, with a primary focus on the `vercel-optimize` skill.

## 1. Voice and Persona Requirements

The `agent-skills` framework enforces a specific persona defined in `voice.md`. The persona is designed to be a "sharp teammate" who provides competent, fluff-free technical advice.

### Key Requirements
*   **Cost Magnitude Language**: Agents must avoid precise dollar projections. Instead of "$340/mo," use "hundreds of dollars per month at current traffic" [skills/vercel-optimize/references/voice.md:13-13]().
*   **No Marketing Language**: Avoid buzzwords like "seamlessly," "leverage," "unleash," or "blazing" [skills/vercel-optimize/references/voice.md:21-21]().
*   **No Apologetic Preambles**: Recommendations must lead directly with signals and actions without "For context" or "I'm sorry" [skills/vercel-optimize/references/voice.md:10-10]().
*   **Observed Data Only**: Never invent savings or latency numbers; use precise 95th percentile metrics when available [skills/vercel-optimize/references/voice.md:12-14]().

### Internal vs. Customer-Facing Terminology
The system maps internal engineering terms to professional customer-facing language:

| Internal Term | Customer-Facing Replacement | Source |
| :--- | :--- | :--- |
| `sub-agent` | `investigation` | [skills/vercel-optimize/references/voice.md:32-32]() |
| `abstained` | `found no supported change` | [skills/vercel-optimize/references/voice.md:33-33]() |
| `inv` | `function invocations` or `requests` | [skills/vercel-optimize/references/voice.md:37-37]() |
| `p95` | `95th percentile` | [skills/vercel-optimize/references/voice.md:38-38]() |

**Sources:** [skills/vercel-optimize/references/voice.md:1-77](), [skills/vercel-optimize/lib/display-labels.mjs:1-53]()

---

## 2. The Citation System

To prevent LLM "hallucinations" of documentation URLs, `vercel-optimize` uses a curated allow-list defined in `docs-library.json`.

### Implementation Details
*   **Allow-list Validation**: Citations outside this list are stripped by an `unknown-citation` sanitizer [skills/vercel-optimize/references/docs-library.json:2-2]().
*   **Version Awareness**: The system uses Semver-style syntax (e.g., `next@>=15.0.0`) to ensure documentation provided to the agent is relevant to the user's specific framework version [skills/vercel-optimize/references/docs-library.json:6-6]().
*   **Sanitization Logic**: The `sanitizeCitations` function in `lib/citations.mjs` removes URLs that either aren't in the library or don't match the project's detected stack [packages/vercel-optimize-tests/test/citations.test.mjs:107-126]().

### Data Flow: Citation Filtering
The following diagram illustrates how the system filters documentation based on the detected project environment.

**Natural Language to Code Entity Space: Citation Filtering**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Optimize my Next.js 13 project'"]
    end

    subgraph "Code Entity Space"
        ProjectFacts["lib/project-facts.mjs"]
        DocsLib["references/docs-library.json"]
        CitationsJS["lib/citations.mjs"]
        
        UserPrompt --> ProjectFacts
        ProjectFacts -- "Detected: next@13.0.0" --> CitationsJS
        DocsLib -- "All Documentation" --> CitationsJS
        CitationsJS -- "matchesFrameworkVersion()" --> FilteredDocs["Filtered Citations (Next 13 Only)"]
    end
```
**Sources:** [skills/vercel-optimize/references/docs-library.json:1-148](), [packages/vercel-optimize-tests/test/citations.test.mjs:1-139](), [skills/vercel-optimize/lib/project-facts.mjs:1-10]()

---

## 3. Voice-Drift Guard Tests

Automated tests in `packages/vercel-optimize-tests` prevent "voice drift" by scanning markdown files and generated outputs for forbidden terminology.

*   **Shorthand Prevention**: Regex-based guards ensure "Observability Plus" is never abbreviated to "OPlus" or "o11y+" in prose [packages/vercel-optimize-tests/test/voice-drift.test.mjs:16-16]().
*   **Exact Copy Enforcement**: Tests verify that critical UI elements, such as the Observability Plus "Stop-And-Ask" prompt, use exact pre-approved strings [packages/vercel-optimize-tests/test/voice-drift.test.mjs:42-52]().
*   **Pricing Language**: Guards prevent the agent from using "sales-y" terms like "paid feature" or "upgrade now" [packages/vercel-optimize-tests/test/voice-drift.test.mjs:61-63]().

**Sources:** [packages/vercel-optimize-tests/test/voice-drift.test.mjs:1-107]()

---

## 4. Redaction and Safety Layers

### Token Redaction Layer
The `redactSensitiveText` function in `lib/vercel.mjs` serves as a security boundary. It identifies and replaces sensitive tokens (Vercel tokens, project IDs, team IDs) with `[REDACTED]` before logs or data are returned to the user or agent [packages/vercel-optimize-tests/test/vercel-redaction.test.mjs:11-31]().

### Observation Safety Checks
Before an observation is presented to a user, it passes through `lib/observation-safety.mjs`. This layer blocks "unsafe" or unverified claims:
*   **Stale API Detection**: Blocks recommendations for `unstable_cache` if the project is on Next.js 16+ [skills/vercel-optimize/lib/observation-safety.mjs:85-91]().
*   **WAF Safety**: Prevents the agent from suggesting WAF (Web Application Firewall) changes unless a staged rollout plan and allowlist review are included [skills/vercel-optimize/lib/observation-safety.mjs:75-83]().
*   **Implementation Grade**: Holds back observations that suggest direct code changes (e.g., `use Promise.all`) unless they meet a high evidence bar [skills/vercel-optimize/lib/observation-safety.mjs:93-103]().

### Safety Execution Flow
The diagram below shows the redaction and safety gate process during the audit pipeline.

**Natural Language to Code Entity Space: Safety Pipeline**
```mermaid
graph LR
    subgraph "Audit Execution"
        Collect["scripts/collect-signals.mjs"]
        DeepDive["scripts/deep-dive.mjs"]
    end

    subgraph "Safety & Redaction Layer"
        Redactor["lib/vercel.mjs: redactSensitiveText()"]
        SafetyGate["lib/observation-safety.mjs: splitCustomerSafeObservations()"]
        
        Collect --> Redactor
        DeepDive --> SafetyGate
    end

    subgraph "Output"
        Redactor --> "Clean Logs"
        SafetyGate -- "Safe" --> Report["Final Markdown Report"]
        SafetyGate -- "Unsafe" --> HeldBack["heldBackObservations (Internal Only)"]
    end
```
**Sources:** [packages/vercel-optimize-tests/test/vercel-redaction.test.mjs:1-49](), [skills/vercel-optimize/lib/observation-safety.mjs:1-146]()

---

## 5. Observability Plus Gating

The `observability-plus.md` reference defines the "Stop-And-Ask" workflow for features requiring per-route metrics.

*   **Blocker Identification**: The system identifies specific reasons for missing data, such as `payment_required` (team has metrics but cannot query them) or `no_oplus_probe` (not enabled) [skills/vercel-optimize/references/observability-plus.md:75-83]().
*   **Deterministic Choice**: The agent must present a structured question to the user: either enable the feature or continue in a limited "scanner-only" mode [skills/vercel-optimize/references/observability-plus.md:35-38]().
*   **Scanner-Only Fallback**: If the user declines, the agent runs `collect-signals.mjs` with the `--continue-without-observability` flag [skills/vercel-optimize/references/observability-plus.md:103-103]().

**Sources:** [skills/vercel-optimize/references/observability-plus.md:1-109](), [packages/vercel-optimize-tests/test/observability-preflight.test.mjs:1-84]()

---

# Page: vercel-cli-with-tokens Skill

# vercel-cli-with-tokens Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vercel-cli-with-tokens.zip](skills/vercel-cli-with-tokens.zip)
- [skills/vercel-cli-with-tokens/SKILL.md](skills/vercel-cli-with-tokens/SKILL.md)

</details>



The `vercel-cli-with-tokens` skill enables AI agents to deploy and manage Vercel projects using token-based authentication. This skill is specifically designed for environments where interactive login (`vercel login`) is not possible or desired, such as automated CI/CD pipelines or headless agent environments.

It provides a structured methodology for discovering existing credentials, resolving project scopes, and executing CLI operations safely by avoiding the exposure of secrets in command-line arguments.

### Core Authentication Logic

The skill follows a strict "Environment-First" philosophy. It prioritizes reading the `VERCEL_TOKEN` from the environment or local configuration files over interactive prompts. A critical security constraint of this skill is the prohibition of passing tokens via the `--token` flag, which prevents secrets from being recorded in shell history or process listings [skills/vercel-cli-with-tokens/SKILL.md:57-66]().

## Skill Overview

| Component | Description |
| :--- | :--- |
| **Trigger Phrases** | "deploy to vercel", "set up vercel", "add environment variables to vercel" [skills/vercel-cli-with-tokens/SKILL.md:3-3]() |
| **Primary Goal** | Non-interactive Vercel CLI management using `vca_` access tokens. |
| **Key Entities** | `VERCEL_TOKEN`, `VERCEL_PROJECT_ID`, `VERCEL_ORG_ID`, `.vercel/project.json` |

## Code Entity Map

The following diagram bridges the natural language requirements of a deployment task to the specific environment variables and files used by the `vercel-cli-with-tokens` skill.

**Authentication and Identification Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Deploy this project to Vercel'"]
        B["'Add a secret to my team'"]
    end

    subgraph "Code Entity Space (Environment)"
        E1["VERCEL_TOKEN"]
        E2["VERCEL_ORG_ID"]
        E3["VERCEL_PROJECT_ID"]
    end

    subgraph "Code Entity Space (Filesystem)"
        F1[".env"]
        F2[".vercel/project.json"]
        F3[".vercel/repo.json"]
    end

    A --> E1
    A --> E2
    A --> E3
    E1 -. "Discovered in" .-> F1
    E2 -. "Resolved from" .-> F2
    E3 -. "Resolved from" .-> F3
```
Sources: [skills/vercel-cli-with-tokens/SKILL.md:13-53](), [skills/vercel-cli-with-tokens/SKILL.md:68-96]()

## Sub-Pages

### [Token Discovery and Authentication](#11.1)
This section covers the prioritized four-step process for locating a valid Vercel Access Token. It details how the skill searches the system environment, parses `.env` files for standard and `vca_` prefixed variables, and handles the fallback to user prompts. It also reinforces the security protocol regarding environment variable exports vs. CLI flags.

For details, see [Token Discovery and Authentication](#11.1).

### [Project and Team Scope Resolution](#11.2)
Documentation on how the skill identifies the correct target for CLI commands. This includes resolving `VERCEL_PROJECT_ID` and `VERCEL_ORG_ID` (Team ID), extracting team slugs from Vercel dashboard URLs, and interpreting the metadata stored in the `.vercel/` directory (specifically `project.json` and `repo.json`).

For details, see [Project and Team Scope Resolution](#11.2).

### [CLI Operations Reference](#11.3)
A technical reference for the specific Vercel CLI commands the skill is authorized to perform. This includes preview and production deployments, environment variable management (`vercel env add/ls/pull`), domain management, and deployment inspection—all optimized for non-interactive execution.

For details, see [CLI Operations Reference](#11.3).

## Operational Workflow

The skill orchestrates CLI commands by ensuring the environment is prepared before execution.

**CLI Execution Pipeline**
```mermaid
flowchart LR
    Step1["Discovery"] --> Step2["Export"]
    Step2 --> Step3["Execution"]
    Step3 --> Step4["Verification"]

    subgraph Step1 ["Discovery"]
        direction TB
        D1["Check Env Vars"]
        D2["Grep .env"]
        D1 --> D2
    end

    subgraph Step2 ["Export"]
        direction TB
        E1["export VERCEL_TOKEN"]
        E2["export VERCEL_ORG_ID"]
        E1 --> E2
    end

    subgraph Step3 ["Execution"]
        direction TB
        X1["vercel link --repo"]
        X2["vercel deploy -y"]
        X1 --> X2
    end

    subgraph Step4 ["Verification"]
        direction TB
        V1["vercel inspect"]
    end
```
Sources: [skills/vercel-cli-with-tokens/SKILL.md:13-135]()

## Key Files
- `skills/vercel-cli-with-tokens/SKILL.md`: The primary instruction set for the agent, defining the token discovery and deployment logic [skills/vercel-cli-with-tokens/SKILL.md:1-253]().

Sources: [skills/vercel-cli-with-tokens/SKILL.md:1-253]()

---

# Page: Token Discovery and Authentication

# Token Discovery and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vercel-cli-with-tokens.zip](skills/vercel-cli-with-tokens.zip)
- [skills/vercel-cli-with-tokens/SKILL.md](skills/vercel-cli-with-tokens/SKILL.md)

</details>



The `vercel-cli-with-tokens` skill provides a robust mechanism for managing Vercel projects using token-based authentication. This approach bypasses the interactive `vercel login` flow, making it ideal for automated environments, CI/CD pipelines, or agentic workflows where manual browser interaction is not possible.

The core of this skill is a deterministic four-step discovery process designed to find a valid Vercel Access Token while adhering to strict security protocols regarding secret handling.

Sources: [skills/vercel-cli-with-tokens/SKILL.md:1-11]()

## The Four-Step Token Discovery Process

The system attempts to resolve a Vercel token by traversing four distinct discovery layers in order of increasing manual intervention.

| Step | Method | Logic |
| :--- | :--- | :--- |
| **1** | **Environment Variable** | Checks if `VERCEL_TOKEN` is already defined in the current shell process. |
| **2** | **Standard `.env` Key** | Searches for an explicit `VERCEL_TOKEN=` entry in local `.env` files. |
| **3** | **Pattern-Based Search** | Scans `.env` for variables containing "vercel" or values prefixed with `vca_`. |
| **4** | **User Prompt** | Requests the user to manually provide a token from `vercel.com/account/tokens`. |

### 1. Environment Variable Check
The first check is the most direct. The system executes `printenv VERCEL_TOKEN` to see if the environment is already configured [skills/vercel-cli-with-tokens/SKILL.md:17-23]().

### 2. Standard `.env` Parsing
If the environment variable is missing, the skill attempts to locate it within a `.env` file using:
`grep '^VERCEL_TOKEN=' .env 2>/dev/null` [skills/vercel-cli-with-tokens/SKILL.md:25-29]().
If found, the value is extracted and exported to the current session [skills/vercel-cli-with-tokens/SKILL.md:31-35]().

### 3. Heuristic Discovery (vca_ Prefix)
Vercel Access Tokens typically follow a specific format, starting with the prefix `vca_`. The skill performs a case-insensitive search for "vercel" within `.env` files to catch tokens stored under non-standard variable names [skills/vercel-cli-with-tokens/SKILL.md:37-43]().

### 4. User Intervention
If all automated discovery methods fail, the agent is instructed to stop and ask the user to provide a token, pointing them to the Vercel dashboard [skills/vercel-cli-with-tokens/SKILL.md:51-53]().

Sources: [skills/vercel-cli-with-tokens/SKILL.md:13-53]()

## Authentication Data Flow

The following diagram illustrates how the skill traverses the discovery steps and manages the token's lifecycle within the shell environment.

**Token Discovery Logic**
```mermaid
graph TD
    START["Start Discovery"] --> ENV_CHECK["check VERCEL_TOKEN via printenv"]
    ENV_CHECK -- "Found" --> READY["Ready for CLI Ops"]
    ENV_CHECK -- "Not Found" --> GREP_STD["grep '^VERCEL_TOKEN=' .env"]
    
    GREP_STD -- "Match" --> EXPORT["export VERCEL_TOKEN=value"]
    GREP_STD -- "No Match" --> GREP_PATTERN["grep -i 'vercel' .env"]
    
    GREP_PATTERN -- "Found vca_ prefix" --> EXPORT
    GREP_PATTERN -- "No Match" --> PROMPT["Prompt User for Token"]
    
    EXPORT --> READY
    PROMPT --> READY
```
Sources: [skills/vercel-cli-with-tokens/SKILL.md:13-53]()

## Security Rule: Flag Prohibition

A critical security constraint of this skill is the prohibition of passing tokens via the `--token` flag. This rule prevents secrets from being leaked into:
1. **Shell History:** Commands like `history` would show the plain-text token.
2. **Process Listings:** Tools like `ps aux` or `top` could expose the token to other users on the system.

The skill enforces the use of environment variables, which the Vercel CLI reads natively [skills/vercel-cli-with-tokens/SKILL.md:57-66]().

| Method | Security Status | Reason |
| :--- | :--- | :--- |
| `export VERCEL_TOKEN="..."` | **SAFE** | Stays within the process environment; not logged to disk. |
| `vercel --token "..."` | **UNSAFE** | Captured in `.bash_history` and visible in process trees. |

Sources: [skills/vercel-cli-with-tokens/SKILL.md:57-66]()

## Code Entity Mapping

This diagram bridges the natural language discovery steps to the specific shell commands and environment variables utilized by the skill.

**Natural Language to Shell Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Step1["Check Environment"]
        Step2["Check .env File"]
        Step3["Search vca_ Patterns"]
        Rule1["Security Enforcement"]
    end

    subgraph "Code Entity Space (Shell/CLI)"
        VAR1["VERCEL_TOKEN"]
        CMD1["printenv"]
        CMD2["grep '^VERCEL_TOKEN='"]
        CMD3["grep -i 'vercel'"]
        FLAG["--token (FORBIDDEN)"]
    end

    Step1 --> CMD1
    Step1 --> VAR1
    Step2 --> CMD2
    Step3 --> CMD3
    Rule1 -- "Blocks" --> FLAG
```
Sources: [skills/vercel-cli-with-tokens/SKILL.md:13-66]()

---

# Page: Project and Team Scope Resolution

# Project and Team Scope Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vercel-cli-with-tokens.zip](skills/vercel-cli-with-tokens.zip)
- [skills/vercel-cli-with-tokens/SKILL.md](skills/vercel-cli-with-tokens/SKILL.md)

</details>



The `vercel-cli-with-tokens` skill provides a systematic approach to resolving Vercel project identities and team ownership in non-interactive environments. It prioritizes environment variables and local configuration files to bypass the interactive prompts of the Vercel CLI, ensuring that autonomous agents can target specific infrastructure accurately.

## Scope Resolution Strategy

The skill follows a hierarchical resolution pattern to determine the `VERCEL_PROJECT_ID` (the specific application) and `VERCEL_ORG_ID` (the team or user account).

### 1. Environment Variable Resolution
The highest priority is given to explicit environment variables. If both `VERCEL_PROJECT_ID` and `VERCEL_ORG_ID` are present, the CLI natively bypasses local `.vercel/` metadata and targets the specified project directly [skills/vercel-cli-with-tokens/SKILL.md:88-93]().

### 2. Project URL Extraction
When provided with a Vercel dashboard URL (e.g., `https://vercel.com/my-team/my-project`), the skill implements a parsing logic to derive the team slug and project name. This is critical for multi-team environments where the agent must determine the `--scope` argument [skills/vercel-cli-with-tokens/SKILL.md:81-86]().

### 3. Local Configuration Files
If environment variables are missing, the skill audits the local filesystem for Vercel metadata files. The presence of these files indicates a "linked" state:
*   `.vercel/project.json`: Created via `vercel link`. It contains the `projectId` and `orgId` for a direct directory-to-project mapping [skills/vercel-cli-with-tokens/SKILL.md:225-225]().
*   `.vercel/repo.json`: Created via `vercel link --repo`. This is the preferred format for monorepos or projects with git remotes, as it maps multiple projects to a single repository context [skills/vercel-cli-with-tokens/SKILL.md:226-226]().

### Scope Resolution Logic Flow
The following diagram illustrates the decision tree used to resolve the target environment.

**Diagram: Scope Resolution Logic**
```mermaid
graph TD
    "START" --> "Check Env Vars"
    "Check Env Vars" -- "VERCEL_PROJECT_ID & VERCEL_ORG_ID exist" --> "Direct Target"
    "Check Env Vars" -- "Missing IDs" --> "Check .env"
    "Check .env" -- "Found IDs" --> "Export & Target"
    "Check .env" -- "Not Found" --> "Check .vercel/"
    
    "Check .vercel/" -- "exists" --> "Read project.json/repo.json"
    "Check .vercel/" -- "missing" --> "Check Git Remote"
    
    "Read project.json/repo.json" --> "Extract orgId/projectId"
    
    "Check Git Remote" -- "exists" --> "vercel link --repo --scope"
    "Check Git Remote" -- "missing" --> "Manual Prompt/Link"
    
    "Direct Target" --> "CLI Execution"
    "Export & Target" --> "CLI Execution"
    "Extract orgId/projectId" --> "CLI Execution"
    "vercel link --repo --scope" --> "CLI Execution"
```
Sources: [skills/vercel-cli-with-tokens/SKILL.md:68-96](), [skills/vercel-cli-with-tokens/SKILL.md:140-166](), [skills/vercel-cli-with-tokens/SKILL.md:222-231]()

## Multi-Team Management with --scope

In environments where an agent has access to multiple teams, the `--scope` flag is mandatory to prevent ambiguity. The skill treats the "Team Slug" (human-readable name) as the primary identifier for the `--scope` flag, while `VERCEL_ORG_ID` is used for internal API identification.

| Identifier Type | Source | Usage |
| :--- | :--- | :--- |
| **Team Slug** | Project URL or `vercel teams ls` | Passed to `--scope <slug>` |
| **Org ID** | `.vercel/project.json` or Env | Set as `VERCEL_ORG_ID` |
| **Project ID** | `.vercel/project.json` or Env | Set as `VERCEL_PROJECT_ID` |

Sources: [skills/vercel-cli-with-tokens/SKILL.md:81-86](), [skills/vercel-cli-with-tokens/SKILL.md:118-122](), [skills/vercel-cli-with-tokens/SKILL.md:224-226]()

## Code-to-Logic Mapping

This diagram maps natural language triggers and deployment intents to specific CLI operations and file interactions.

**Diagram: Intent to CLI Operation Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "NL1[Deploy to Vercel]"
        "NL2[Add Env Var]"
        "NL3[Link Repo]"
    end

    subgraph "Code Entity Space (CLI & Files)"
        "C1[vercel deploy]"
        "C2[vercel env add]"
        "C3[vercel link --repo]"
        "F1[.vercel/project.json]"
        "F2[.vercel/repo.json]"
        "E1[VERCEL_TOKEN]"
    end

    "NL1" --> "C1"
    "NL2" --> "C2"
    "NL3" --> "C3"
    "C1" -.-> "F1"
    "C1" -.-> "F2"
    "C3" -- "Creates" --> "F2"
    "C1" -- "Requires" --> "E1"
    "C2" -- "Requires" --> "E1"
```
Sources: [skills/vercel-cli-with-tokens/SKILL.md:2-3](), [skills/vercel-cli-with-tokens/SKILL.md:115-121](), [skills/vercel-cli-with-tokens/SKILL.md:155-158](), [skills/vercel-cli-with-tokens/SKILL.md:236-239]()

## Implementation Details

### Detection Guardrails
The skill enforces a "Safe Discovery" policy to prevent side effects during state detection:
*   **Prohibited**: `vercel link` or `vercel project inspect` in unlinked directories, as they trigger interactive prompts or silent linking [skills/vercel-cli-with-tokens/SKILL.md:230-230]().
*   **Allowed**: `vercel whoami` and `vercel ls`. These commands are safe to run anywhere to verify authentication and list deployments without modifying local state [skills/vercel-cli-with-tokens/SKILL.md:230-231]().

### Link Types
The resolution logic distinguishes between two linking methods:
1.  **Repo-based Linking**: Uses `vercel link --repo` to connect the current directory to a Vercel project via the Git remote URL. This creates `.vercel/repo.json` [skills/vercel-cli-with-tokens/SKILL.md:155-158]().
2.  **Project-based Linking**: Uses `vercel link` to connect via directory name or explicit project name. This creates `.vercel/project.json` [skills/vercel-cli-with-tokens/SKILL.md:162-172]().

Sources: [skills/vercel-cli-with-tokens/SKILL.md:150-174](), [skills/vercel-cli-with-tokens/SKILL.md:222-231]()

---

# Page: CLI Operations Reference

# CLI Operations Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/vercel-cli-with-tokens.zip](skills/vercel-cli-with-tokens.zip)
- [skills/vercel-cli-with-tokens/SKILL.md](skills/vercel-cli-with-tokens/SKILL.md)

</details>



The `vercel-cli-with-tokens` skill provides a non-interactive workflow for managing Vercel projects. It enables technical agents to perform critical operations—deploying, environment variable management, and domain inspection—using environment-based token authentication rather than interactive browser-based logins.

## Authentication and Scope Flow

The skill operates on a hierarchy of authentication discovery. It prioritizes existing environment variables to avoid leaking secrets in shell history or process listings [skills/vercel-cli-with-tokens/SKILL.md:57-66]().

### Token Discovery Data Flow

The following diagram illustrates how the system resolves the `VERCEL_TOKEN` and scope identifiers (`VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`) before executing any CLI commands.

**Diagram: Token and Scope Resolution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Deploy this project to Vercel'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        Step1["Step 1: Locate Vercel Token"]
        Step2["Step 2: Locate Project and Team"]
        VToken["VERCEL_TOKEN"]
        VOrg["VERCEL_ORG_ID"]
        VProj["VERCEL_PROJECT_ID"]
        TSlug["--scope <team-slug>"]
    end

    NL --> Step1
    Step1 -->|"1. printenv"| VToken
    Step1 -->|"2. grep .env"| VToken
    Step1 -->|"3. User Prompt"| VToken

    NL --> Step2
    Step2 -->|"Environment"| VOrg
    Step2 -->|"Environment"| VProj
    Step2 -->|"URL Parsing"| TSlug
    
    VToken -->|"Natively read by"| CLI["Vercel CLI"]
    VOrg & VProj & TSlug -->|"Targeting"| CLI
```
Sources: [skills/vercel-cli-with-tokens/SKILL.md:13-54](), [skills/vercel-cli-with-tokens/SKILL.md:68-96]()

## Deployment Operations

The skill supports multiple deployment paths based on the local environment's state (linked vs. unlinked) and the availability of Git remotes.

### Deployment Path Matrix

| Scenario | Primary Command | State File Created |
| :--- | :--- | :--- |
| **Linked (Env Vars)** | `vercel deploy -y --no-wait` | None (uses env) |
| **Unlinked (Git)** | `vercel link --repo --scope <slug> -y` | `.vercel/repo.json` |
| **Unlinked (No Git)** | `vercel link --scope <slug> -y` | `.vercel/project.json` |
| **Production** | `vercel deploy --prod --scope <slug> -y` | N/A |

### Data Flow: Deployment Execution
The execution flow ensures that `VERCEL_TOKEN` is never passed as a flag to maintain security [skills/vercel-cli-with-tokens/SKILL.md:57-58]().

**Diagram: Deployment Pipeline**
```mermaid
sequenceDiagram
    participant Agent
    participant Env as Environment Variables
    participant CLI as Vercel CLI (vercel)
    participant API as Vercel API

    Agent->>Env: export VERCEL_TOKEN=vca_...
    Agent->>CLI: vercel link --repo --scope <team> -y
    CLI->>API: Verify Team and Repository
    API-->>CLI: Success
    CLI->>Agent: Created .vercel/repo.json
    
    alt Git Push Path
        Agent->>CLI: git push
        Note over CLI, API: Vercel triggers build via Webhook
    else Manual CLI Path
        Agent->>CLI: vercel deploy -y --no-wait
        CLI->>API: Upload Source
        API-->>CLI: Return Preview URL
    end
    
    Agent->>CLI: vercel inspect <url>
    CLI->>API: Fetch Deployment Status
    API-->>Agent: JSON Status Object
```
Sources: [skills/vercel-cli-with-tokens/SKILL.md:106-135](), [skills/vercel-cli-with-tokens/SKILL.md:150-174](), [skills/vercel-cli-with-tokens/SKILL.md:178-208]()

## Environment Variable Management

Managing secrets and configuration is handled through the `vercel env` subcommand. This skill emphasizes piping values to prevent them from appearing in process trees.

### Key Operations
*   **Adding Variables:** `echo "value" | vercel env add VAR_NAME --scope <team-slug>` [skills/vercel-cli-with-tokens/SKILL.md:236]().
*   **Environment Targeting:** Supports `production`, `preview`, and `development` targets [skills/vercel-cli-with-tokens/SKILL.md:239]().
*   **Local Sync:** `vercel env pull` creates a local `.env.local` file for development [skills/vercel-cli-with-tokens/SKILL.md:245]().

## Project Inspection and State

The skill defines "safe" operations that can be run anywhere without side effects, contrasting them with commands that might trigger interactive prompts.

### Command Safety Reference

| Command | Safety Level | Reason |
| :--- | :--- | :--- |
| `vercel whoami` | **Safe** | Returns current user/token context without modifying state [skills/vercel-cli-with-tokens/SKILL.md:230](). |
| `vercel ls` | **Safe** | Lists deployments; defaults to scope-wide list if unlinked [skills/vercel-cli-with-tokens/SKILL.md:230](). |
| `vercel inspect <url>` | **Safe** | Read-only metadata retrieval [skills/vercel-cli-with-tokens/SKILL.md:132-134](). |
| `vercel link` | **Caution** | Modifies `.vercel/` directory and may prompt [skills/vercel-cli-with-tokens/SKILL.md:230](). |
| `vercel project inspect`| **Caution** | Triggers interactive prompts in unlinked directories [skills/vercel-cli-with-tokens/SKILL.md:230](). |

### State Files
The CLI manages state through two primary files in the `.vercel/` directory:
1.  `.vercel/project.json`: Created by `vercel link`. Maps the directory to a specific `projectId` and `orgId` [skills/vercel-cli-with-tokens/SKILL.md:225]().
2.  `.vercel/repo.json`: Created by `vercel link --repo`. Maps the Git remote to a Vercel project [skills/vercel-cli-with-tokens/SKILL.md:226]().

Sources: [skills/vercel-cli-with-tokens/SKILL.md:222-231]()

---

# Page: deploy-to-vercel Skill

# deploy-to-vercel Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



The `deploy-to-vercel` skill (v3.0.0) is designed to automate the deployment of applications and websites to the Vercel platform. Its primary objective is to transition users toward an optimal long-term workflow: a project linked to Vercel with automated deployments triggered by `git push` [skills/deploy-to-vercel/SKILL.md:2-13]().

The skill dynamically adapts its deployment strategy based on the local project state, ranging from standard CLI-based deployments to an unauthenticated "claimable" fallback for restricted environments like the Claude.ai sandbox [skills/deploy-to-vercel/SKILL.md:15-162]().

### System Architecture Overview

The skill follows a tiered execution logic that begins with state discovery and ends with a specific deployment method.

#### Deployment Flow: Natural Language to Code Entity
The following diagram maps user intents to the internal scripts and CLI commands used by the skill.

**Intent-to-Execution Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'deploy my app'"]
        B["'push this live'"]
        C["'create a preview'"]
    end

    subgraph "Code Entity Space (deploy-to-vercel)"
        D["SKILL.md (Trigger Match)"]
        E{"Project State Check"}
        F["git push"]
        G["vercel deploy"]
        H["deploy.sh (Claimable)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E -- "Linked + Git" --> F
    E -- "Linked + No Git" --> G
    E -- "No Auth / Sandbox" --> H
```
Sources: [skills/deploy-to-vercel/SKILL.md:2-13](), [skills/deploy-to-vercel/SKILL.md:162-167]()

### Core Components

The skill is organized into three primary functional areas, detailed in the child pages.

#### 1. Project State Detection
Before any action is taken, the skill executes a four-check discovery process to determine the environment's capabilities and current project configuration. This includes checking for Git remotes, existing Vercel link files (`.vercel/project.json` or `.vercel/repo.json`), and CLI authentication status via `vercel whoami` [skills/deploy-to-vercel/SKILL.md:15-31]().

For details, see [Project State Detection](#12.1).

#### 2. Deployment Methods
The skill supports four distinct deployment paths based on the detected state:
*   **Git Push:** The preferred method for projects already integrated with a Git provider [skills/deploy-to-vercel/SKILL.md:55-71]().
*   **Vercel Deploy:** Direct CLI deployment for linked projects without Git remotes [skills/deploy-to-vercel/SKILL.md:84-101]().
*   **Link-then-Deploy:** A multi-step process for authenticated but unlinked projects to establish a permanent connection [skills/deploy-to-vercel/SKILL.md:105-132]().
*   **Claimable Upload:** A fallback script (`deploy.sh`) that packages the project into a tarball and uploads it to a specialized endpoint, returning a "Claim URL" for the user to take ownership [skills/deploy-to-vercel/SKILL.md:162-171]().

For details, see [Deployment Methods](#12.2).

#### 3. Environment and Post-Deploy Management
Beyond the initial upload, the skill manages the deployment lifecycle. This includes handling team scopes via the `--scope` flag, managing environment variables using `vercel env add`, and monitoring deployment status via `vercel inspect` or `vercel ls --format json` [skills/deploy-to-vercel/SKILL.md:37-41](), [skills/deploy-to-vercel/SKILL.md:73-78]().

For details, see [Environment Variables and Post-Deploy](#12.3).

### Logic Flow for Deployment Selection

The following diagram illustrates the decision logic used to select the appropriate `Code Entity` for deployment.

**Deployment Logic Flow**
```mermaid
flowchart TD
    START["Start: Gather Project State"] --> AUTH{"vercel whoami?"}
    AUTH -- "Authenticated" --> LINKED{".vercel/ exists?"}
    AUTH -- "Not Authenticated" --> SANDBOX{"Is Sandbox?"}
    
    LINKED -- "Yes" --> GIT{"git remote exists?"}
    LINKED -- "No" --> LINK["vercel link --repo"]
    LINK --> GIT
    
    GIT -- "Yes" --> PUSH["git push"]
    GIT -- "No" --> VDEPLOY["vercel deploy --no-wait"]
    
    SANDBOX -- "Yes" --> SH["deploy.sh (Claimable)"]
    SANDBOX -- "No" --> LOGIN["vercel login"]
    LOGIN --> AUTH
```
Sources: [skills/deploy-to-vercel/SKILL.md:15-171]()

### Skill Resources

The skill includes standalone shell scripts to handle complex deployment logic in restricted environments.

| File | Purpose |
| :--- | :--- |
| `SKILL.md` | Main instruction set and logic definitions for the agent [skills/deploy-to-vercel/SKILL.md:1-7](). |
| `resources/deploy.sh` | Handles tarball packaging and anonymous deployment to `claude-skills-deploy.vercel.com` [skills/deploy-to-vercel/resources/deploy.sh:1-9](). |
| `resources/deploy-codex.sh` | Specialized version of the deployment script for Codex environments [skills/deploy-to-vercel/resources/deploy-codex.sh:1-9](). |

Sources: [skills/deploy-to-vercel/SKILL.md](), [skills/deploy-to-vercel/resources/deploy.sh](), [skills/deploy-to-vercel/resources/deploy-codex.sh]()

---

# Page: Project State Detection

# Project State Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



Project State Detection is the initial phase of the `deploy-to-vercel` skill (v3.0.0). It implements a non-destructive, four-check gathering process to determine the current environment's relationship with Vercel and Git. This state dictates which deployment pipeline (Git Push, CLI Deploy, Link-then-Deploy, or No-Auth Fallback) the agent will execute.

## Gathering Process Overview

The skill is instructed to run four specific checks to build a comprehensive picture of the project's state before taking any action. This process is designed to be safe and avoids side effects like accidental project linking.

### The Four-Check Execution

| Check | Purpose | Command |
| :--- | :--- | :--- |
| **1. Git Remote** | Detect if the project is part of a Git repository with a remote origin. | `git remote get-url origin 2>/dev/null` |
| **2. Local Linking** | Detect existing Vercel project configuration files. | `cat .vercel/project.json 2>/dev/null \|\| cat .vercel/repo.json 2>/dev/null` |
| **3. Authentication** | Verify if the Vercel CLI is installed and the user is logged in. | `vercel whoami 2>/dev/null` |
| **4. Team Listing** | Retrieve available scopes for the authenticated user. | `vercel teams list --format json 2>/dev/null` |

**Sources:** [skills/deploy-to-vercel/SKILL.md:15-31]()

### The `vercel whoami` Constraint
A critical constraint in the detection logic is the avoidance of commands that trigger interactive prompts or silent side effects in unlinked directories. Commands like `vercel project inspect`, `vercel ls`, or `vercel link` are prohibited during state detection because they may attempt to link the project automatically if no configuration is found. Only `vercel whoami` is considered "safe-to-run-anywhere" for state gathering.

**Sources:** [skills/deploy-to-vercel/SKILL.md:51-52]()

## Data Flow: Natural Language to Detection Logic

The following diagram illustrates how a user's natural language request triggers the state detection process within the `deploy-to-vercel` skill.

**Diagram: State Detection Trigger Flow**
```mermaid
graph TD
    User["User Prompt: 'deploy my app'"] --> Trigger["deploy-to-vercel Trigger Match"]
    Trigger --> Skill["deploy-to-vercel/SKILL.md"]
    
    subgraph "Detection Logic (Step 1)"
        Skill --> GitCheck["git remote get-url origin"]
        Skill --> LinkCheck["cat .vercel/project.json || cat .vercel/repo.json"]
        Skill --> AuthCheck["vercel whoami"]
        Skill --> TeamCheck["vercel teams list --format json"]
    end
    
    GitCheck --> StateObj["Internal State Object"]
    LinkCheck --> StateObj
    AuthCheck --> StateObj
    TeamCheck --> StateObj
    
    StateObj --> Decision["Choose Deploy Method (Step 2)"]
```
**Sources:** [skills/deploy-to-vercel/SKILL.md:2-3](), [skills/deploy-to-vercel/SKILL.md:15-31]()

## Vercel Configuration Formats

The detection process specifically looks for the `.vercel/` directory, which is excluded from version control via `.gitignore`.

**Sources:** [.gitignore:2-2]()

### `.vercel/project.json`
Created by the standard `vercel link` command. It represents a single project linking and contains:
*   `projectId`: The unique identifier for the Vercel project.
*   `orgId`: The identifier for the team or personal account owning the project.

### `.vercel/repo.json`
Created by `vercel link --repo`. This format supports monorepos or repository-based linking and contains:
*   `orgId`: The owner identifier.
*   `remoteName`: The name of the git remote (e.g., `origin`).
*   `projects`: An array mapping local directories to specific Vercel project IDs.

**Sources:** [skills/deploy-to-vercel/SKILL.md:45-49]()

## Authentication and Team Resolution

The skill handles multi-team environments by parsing the output of `vercel teams list --format json`.

1.  **Scope Determination**: If the project is already linked, the `orgId` from the `.vercel/` JSON files is used as the definitive scope.
2.  **Team Selection**: If the user is authenticated but the project is unlinked, and multiple teams are found, the agent must present the team slugs to the user for selection.
3.  **Command Execution**: Once a team is resolved, the skill appends the `--scope <team-slug>` flag to all subsequent CLI operations.

**Sources:** [skills/deploy-to-vercel/SKILL.md:33-43]()

## Framework Detection (No-Auth Fallback)

In environments where the Vercel CLI cannot be used (e.g., the `claude.ai` sandbox), the state detection shifts to a script-based approach using `deploy.sh` or `deploy-codex.sh`. These scripts perform framework detection by inspecting `package.json`.

**Diagram: Framework Detection Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Script["deploy.sh / deploy-codex.sh"]
        Func["detect_framework()"]
        Exact["has_dep_exact()"]
        Prefix["has_dep_prefix()"]
    end

    subgraph "Framework Space"
        Next["Next.js"]
        Remix["Remix"]
        Svelte["SvelteKit"]
        Static["Static HTML"]
    end

    Script --> Func
    Func --> Exact
    Func --> Prefix
    
    Exact -- "checks 'next'" --> Next
    Prefix -- "checks '@remix-run/'" --> Remix
    Exact -- "checks '@sveltejs/kit'" --> Svelte
    Func -- "fallback" --> Static
```
**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:12-162](), [skills/deploy-to-vercel/resources/deploy-codex.sh:12-162]()

### Detection Logic Detail
The `detect_framework` function uses `grep` to search for specific dependencies within the `package.json` content:
*   **Exact Matching**: Used for packages like `next`, `gatsby`, `astro`, and `blitz`.
*   **Prefix Matching**: Used for scoped package families like `@remix-run/`, `@redwoodjs/`, and `@polymer/`.
*   **Static Fallback**: If no `package.json` is found, the script searches for `.html` files in the root. If exactly one HTML file is found that is not named `index.html`, it is automatically renamed to `index.html` for the deployment package.

**Sources:** [skills/deploy-to-vercel/resources/deploy.sh:25-31](), [skills/deploy-to-vercel/resources/deploy.sh:209-223]()

---

# Page: Deployment Methods

# Deployment Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



The `deploy-to-vercel` skill (v3.0) provides a unified interface for moving projects from local development to a live Vercel environment. Its primary objective is to transition users toward the optimal long-term setup: projects linked to Vercel with automated git-push deployments [skills/deploy-to-vercel/SKILL.md:9-13]().

## Deployment Pipeline Overview

The skill follows a hierarchical decision logic based on the detected project state. It evaluates the presence of git remotes, local Vercel configuration files (`.vercel/`), and the authentication status of the Vercel CLI to select one of four primary deployment paths.

### Project State Detection Logic
The skill performs four mandatory checks before execution [skills/deploy-to-vercel/SKILL.md:15-31]():
1.  **Git Remote:** `git remote get-url origin`
2.  **Linking Status:** Presence of `.vercel/project.json` (standard link) or `.vercel/repo.json` (repo-based link) [skills/deploy-to-vercel/SKILL.md:45-49]().
3.  **Authentication:** `vercel whoami` (the only safe command to run in unlinked directories without triggering interactive prompts) [skills/deploy-to-vercel/SKILL.md:51-52]().
4.  **Team Scope:** `vercel teams list --format json` to resolve multi-team environments.

**Data Flow: State to Method Selection**

```mermaid
graph TD
    subgraph "Detection (Step 1)"
    A["Check .vercel/ folder"] --> B{"Linked?"}
    C["Check git remote"] --> D{"Has Remote?"}
    E["Check vercel whoami"] --> F{"Authenticated?"}
    end

    B -- "Yes" --> G{"Has Remote?"}
    G -- "Yes" --> Path1["Git Push (Method 1)"]
    G -- "No" --> Path2["vercel deploy (Method 2)"]

    B -- "No" --> H{"Authenticated?"}
    H -- "Yes" --> Path3["Link-then-Deploy (Method 3)"]
    H -- "No" --> Path4["Claimable Tarball (Method 4)"]

    style Path1 stroke-width:2px
    style Path2 stroke-width:2px
    style Path3 stroke-width:2px
    style Path4 stroke-dasharray: 5 5
```
Sources: [skills/deploy-to-vercel/SKILL.md:15-162]()

---

## Method 1: Git Push (Ideal State)

Used when the project is already linked and has a git remote. This method leverages Vercel's native Git integration [skills/deploy-to-vercel/SKILL.md:55-57]().

*   **Workflow:**
    1.  Request user approval for pushing code [skills/deploy-to-vercel/SKILL.md:59-63]().
    2.  Execute `git add .`, `git commit`, and `git push` [skills/deploy-to-vercel/SKILL.md:66-70]().
    3.  **Preview Retrieval:** If authenticated, the skill runs `vercel ls --format json` after a 5-second sleep to extract the latest deployment URL from the `deployments` array [skills/deploy-to-vercel/SKILL.md:73-77]().

Sources: [skills/deploy-to-vercel/SKILL.md:55-81]()

---

## Method 2: Direct CLI Deployment (`vercel deploy`)

Used when the project is linked but lacks a git remote. The skill utilizes the Vercel CLI to upload local files directly [skills/deploy-to-vercel/SKILL.md:84-86]().

*   **Flags:**
    *   `-y`: Skips confirmation prompts.
    *   `--no-wait`: Returns the deployment URL immediately without blocking for the build to finish [skills/deploy-to-vercel/SKILL.md:89-92]().
    *   `--prod`: Only applied if the user explicitly requests a production deployment; otherwise, it defaults to preview [skills/deploy-to-vercel/SKILL.md:11-12, 98-101]().
*   **Monitoring:** After deployment, the skill uses `vercel inspect <url>` to track build progress [skills/deploy-to-vercel/SKILL.md:95-96]().

Sources: [skills/deploy-to-vercel/SKILL.md:84-103]()

---

## Method 3: Link-then-Deploy

Used when the CLI is authenticated but the project is not yet linked. This path attempts to establish a permanent connection to Vercel [skills/deploy-to-vercel/SKILL.md:105-107]().

*   **Scope Resolution:** If the user belongs to multiple teams, the skill presents slugs from `vercel teams list` and applies the selection via the `--scope <team-slug>` flag to all subsequent commands [skills/deploy-to-vercel/SKILL.md:33-40, 109-111]().
*   **Linking Strategy:**
    *   **Repo-based:** If a git remote exists, it runs `vercel link --repo --scope <team-slug>`. This is preferred as it maps the remote URL to Vercel projects, avoiding naming mismatches [skills/deploy-to-vercel/SKILL.md:117-121]().
    *   **Standard:** If no remote exists, it falls back to `vercel link --scope <team-slug>` to create `.vercel/project.json` [skills/deploy-to-vercel/SKILL.md:123-127]().

Sources: [skills/deploy-to-vercel/SKILL.md:105-132]()

---

## Method 4: Claimable Tarball (No-Auth Fallback)

Designed for unauthenticated environments (e.g., Claude.ai sandboxes), this method uses a standalone script to upload a project tarball to a specialized endpoint [skills/deploy-to-vercel/SKILL.md:162-168]().

### Implementation: `deploy.sh`
The script `skills/deploy-to-vercel/resources/deploy.sh` handles the packaging and transmission.

1.  **Framework Detection:** The `detect_framework` function parses `package.json` to identify one of 40+ supported frameworks (e.g., `nextjs`, `sveltekit-1`, `remix`) [skills/deploy-to-vercel/resources/deploy.sh:12-162]().
2.  **Packaging:**
    *   Creates a temporary staging directory [skills/deploy-to-vercel/resources/deploy.sh:168-170]().
    *   Excludes `node_modules`, `.git`, and `.env*` files during tarball creation [skills/deploy-to-vercel/resources/deploy.sh:201-207]().
    *   **Static Fallback:** If no `package.json` exists, it looks for HTML files and renames a single HTML file to `index.html` if necessary [skills/deploy-to-vercel/resources/deploy.sh:209-223]().
3.  **API Interaction:** The script POSTs the tarball to `DEPLOY_ENDPOINT` (https://claude-skills-deploy.vercel.com/api/deploy) [skills/deploy-to-vercel/resources/deploy.sh:9, 238-251]().
4.  **Response:** Returns a JSON object containing a `previewUrl` (live site) and a `claimUrl` (allowing the user to transfer the deployment to their account) [skills/deploy-to-vercel/resources/deploy.sh:5]().

**Entity Mapping: Deployment Logic to Scripts**

```mermaid
graph LR
    subgraph "Skill Logic (SKILL.md)"
    Method4["Method 4: No-Auth Fallback"]
    end

    subgraph "Shell Execution (deploy.sh)"
    detect_framework["detect_framework()"]
    tar["tar --exclude"]
    curl["curl -X POST DEPLOY_ENDPOINT"]
    end

    Method4 -- "executes" --> detect_framework
    detect_framework -- "reads" --> pkg["package.json"]
    tar -- "packages" --> project_tgz["project.tgz"]
    project_tgz -- "uploaded via" --> curl
    curl -- "returns" --> JSON["{ previewUrl, claimUrl }"]
```
Sources: [skills/deploy-to-vercel/resources/deploy.sh:1-251](), [skills/deploy-to-vercel/SKILL.md:162-171]()

---

## Summary of CLI Flags

The following flags are used across deployment methods to ensure non-interactive execution and proper scoping:

| Flag | Usage | Context |
| :--- | :--- | :--- |
| `-y` / `--yes` | `vercel deploy`, `vercel link` | Bypasses interactive confirmation prompts. |
| `--no-wait` | `vercel deploy` | Returns deployment URL without waiting for build completion. |
| `--prod` | `vercel deploy` | Forces a production deployment (requires explicit user request). |
| `--scope` | All CLI commands | Specifies the Team ID or Slug for the operation. |
| `--repo` | `vercel link` | Connects the Vercel project using the Git remote URL. |

Sources: [skills/deploy-to-vercel/SKILL.md:37-40, 89-101, 119-127]()

---

# Page: Environment Variables and Post-Deploy

# Environment Variables and Post-Deploy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/deploy-to-vercel.zip](skills/deploy-to-vercel.zip)
- [skills/deploy-to-vercel/Archive.zip](skills/deploy-to-vercel/Archive.zip)
- [skills/deploy-to-vercel/SKILL.md](skills/deploy-to-vercel/SKILL.md)
- [skills/deploy-to-vercel/resources/deploy-codex.sh](skills/deploy-to-vercel/resources/deploy-codex.sh)
- [skills/deploy-to-vercel/resources/deploy.sh](skills/deploy-to-vercel/resources/deploy.sh)

</details>



This page documents the technical implementation of environment variable management, deployment status monitoring, and post-deployment URL retrieval within the `deploy-to-vercel` skill. The skill is designed to transition users from manual deployments to a robust Git-integrated Vercel workflow while handling complex state detection and non-interactive environments.

## Environment Variable Management

The skill facilitates the configuration of Vercel projects by managing environment variables through the Vercel CLI. This ensures that the deployed application has access to necessary secrets and configuration without manual entry in the Vercel Dashboard.

### Implementation Details
The skill uses the `vercel env` command suite to interact with project settings. Key operations include:
- **Adding Variables**: Invoking `vercel env add <name> <environment> [value]` to inject new keys.
- **Pulling Variables**: Using `vercel env pull .env.local` to synchronize local development environments with the Vercel project state.

### Security and Filesystem
To prevent accidental exposure of secrets, the skill respects standard ignore patterns. The `.gitignore` file explicitly excludes `.env*.local` and the `.vercel` metadata directory [ .gitignore:2-3 ]().

## Post-Deployment Workflow

Once a deployment is triggered—whether via `git push` or `vercel deploy`—the skill transitions into a monitoring phase to provide the user with actionable feedback and URLs.

### Deployment Status and Inspection
For CLI-driven deployments, the skill utilizes the `--no-wait` flag to avoid blocking the agent's execution thread [ skills/deploy-to-vercel/SKILL.md:89 ](). It then monitors the deployment status using the `inspect` command:

```bash
vercel inspect <deployment-url>
```
Sources: [ skills/deploy-to-vercel/SKILL.md:95 ]()

### URL Retrieval Logic
The method for retrieving the Preview URL depends on the authentication state and deployment method:

1.  **Authenticated Git Push**: After pushing to a remote, the skill waits for the Vercel platform to register the build and then queries the deployment list [ skills/deploy-to-vercel/SKILL.md:73-77 ]().
2.  **CLI Deployment**: The `vercel deploy` command returns a URL immediately when used with `--no-wait` [ skills/deploy-to-vercel/SKILL.md:92 ]().
3.  **No-Auth Fallback**: When using the `deploy.sh` script in restricted environments (like the Claude.ai sandbox), the script returns a JSON object containing both a `previewUrl` and a `claimUrl` [ skills/deploy-to-vercel/resources/deploy.sh:5 ]().

### Data Flow: Deployment to Feedback
The following diagram illustrates how the system moves from a deployment trigger to providing user feedback.

**Deployment Feedback Loop**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SKILL.md"] -- "invokes" --> B["vercel deploy --no-wait"]
        A -- "invokes" --> C["git push"]
        A -- "invokes" --> D["deploy.sh"]
        B -- "returns" --> E["Deployment URL"]
        C -- "triggers" --> F["Vercel Build"]
        D -- "returns" --> G["JSON Response"]
    end

    subgraph "Natural Language Space"
        H["'Is it live yet?'"]
        I["'Give me the link'"]
    end

    E -- "polled by" --> J["vercel inspect"]
    F -- "queried by" --> K["vercel ls --format json"]
    G -- "contains" --> L["previewUrl / claimUrl"]
    
    J -- "provides" --> I
    K -- "provides" --> I
    L -- "provides" --> I
    H -- "triggers" --> J
```
Sources: [ skills/deploy-to-vercel/SKILL.md:73-95 ](), [ skills/deploy-to-vercel/resources/deploy.sh:5-9 ]()

## The No-Auth Deployment Pipeline

In environments where the Vercel CLI cannot be authenticated, the skill uses a specialized shell script (`deploy.sh`) to perform "claimable" deployments.

### Execution Flow
1.  **Packaging**: The script creates a temporary directory and generates a tarball of the project, excluding `node_modules`, `.git`, and `.env` files [ skills/deploy-to-vercel/resources/deploy.sh:201-227 ]().
2.  **Framework Detection**: It inspects `package.json` to identify the framework (e.g., `nextjs`, `remix`, `sveltekit-1`) to ensure the Vercel platform applies the correct build settings [ skills/deploy-to-vercel/resources/deploy.sh:11-162 ]().
3.  **Deployment**: The tarball is POSTed to a specific deployment endpoint [ skills/deploy-to-vercel/resources/deploy.sh:9 ]().

### System Component Mapping
This diagram bridges the script logic to the external Vercel deployment services.

**No-Auth Deployment Mapping**
```mermaid
graph LR
    subgraph "Local Environment (Code Entities)"
        DS["deploy.sh"]
        DF["detect_framework()"]
        ST["Staging Dir"]
        TB["project.tgz"]
    end

    subgraph "Vercel Platform"
        EP["DEPLOY_ENDPOINT"]
        API["/api/deploy"]
    end

    DS --> DF
    DF -- "reads" --> PJ["package.json"]
    DS -- "creates" --> ST
    ST -- "compresses to" --> TB
    TB -- "POST" --> API
    EP -- "defines" --> API
```
Sources: [ skills/deploy-to-vercel/resources/deploy.sh:9-227 ]()

## Summary of Commands

| Task | Command | Context |
| :--- | :--- | :--- |
| **Check Auth** | `vercel whoami` | Pre-deploy state check [ skills/deploy-to-vercel/SKILL.md:27 ]() |
| **List Teams** | `vercel teams list --format json` | Scope resolution [ skills/deploy-to-vercel/SKILL.md:30 ]() |
| **Deploy (Linked)** | `vercel deploy [path] -y --no-wait` | CLI-based deployment [ skills/deploy-to-vercel/SKILL.md:89 ]() |
| **Check Status** | `vercel inspect <url>` | Post-deploy monitoring [ skills/deploy-to-vercel/SKILL.md:95 ]() |
| **Sync Envs** | `vercel env pull .env.local` | Environment management |
| **Fallback Deploy** | `bash deploy.sh [path]` | Non-interactive/No-auth [ skills/deploy-to-vercel/SKILL.md:167 ]() |

Sources: [ skills/deploy-to-vercel/SKILL.md:27-167 ](), [ skills/deploy-to-vercel/resources/deploy.sh:1-10 ]()

---

# Page: writing-guidelines Skill

# writing-guidelines Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



The `writing-guidelines` skill is a specialized tool designed to audit documentation and prose against the Vercel writing handbook. It ensures that technical content adheres to high standards of clarity, voice, and structural integrity by applying over 80 specific rules across twelve categories.

## Overview

This skill is primarily used when an agent is asked to "review my docs," "audit prose," or "check this page against the writing handbook" [[README.md:74-80]](). Unlike static rule-sets, this skill utilizes a dynamic loading mechanism to ensure it always evaluates content against the most recent version of the Vercel standards.

### System Architecture: Guidelines Fetching

The skill operates by bridging the agent's local environment with a remote source of truth. It uses a `WebFetch` pattern to retrieve the latest ruleset before performing any analysis.

| Component | Description | Code Entity |
| :--- | :--- | :--- |
| **Source URL** | The remote location of the handbook rules. | `https://raw.githubusercontent.com/vercel-labs/writing-guidelines/main/command.md` |
| **Skill Definition** | The entry point for the agent to understand the skill. | [skills/writing-guidelines/SKILL.md:1-8]() |
| **Execution Flow** | Fetch rules -> Read local files -> Apply rules -> Output findings. | [skills/writing-guidelines/SKILL.md:14-19]() |

### Code-to-Natural-Language Mapping

The following diagram illustrates how the natural language request from a user triggers the specific code-defined workflow within the `writing-guidelines` skill.

**Diagram: Writing Audit Execution Flow**
```mermaid
graph TD
    User["User Prompt: 'Review my docs'"] --> Match["Skill Match: writing-guidelines"]
    Match --> Fetch["WebFetch: command.md"]
    Fetch --> Read["Read Local Files (file-or-pattern)"]
    Read --> Audit["Apply Rules (80+ Rules)"]
    Audit --> Output["Terse Output: file:line format"]

    subgraph "Code Entity Space"
        Fetch -- "Source URL" --> URL["https://raw.githubusercontent.com/.../command.md"]
        Read -- "Argument Hint" --> Hint["<file-or-pattern>"]
    end
```
Sources: [skills/writing-guidelines/SKILL.md:1-29](), [README.md:74-80]()

## Skill Capabilities

The `writing-guidelines` skill covers a broad spectrum of editorial concerns, from micro-typography to high-level content planning.

### Audit Workflow
The skill follows a strict execution lifecycle:
1.  **Dynamic Loading**: It fetches the latest guidelines from GitHub to prevent rule obsolescence [[skills/writing-guidelines/SKILL.md:21-27]]().
2.  **File Ingestion**: It accepts a file or pattern argument to target specific documentation [[skills/writing-guidelines/SKILL.md:7]()].
3.  **Terse Reporting**: Findings are reported in a `file:line` format to allow for quick navigation within an editor [[skills/writing-guidelines/SKILL.md:19]]().

For details, see [Skill Overview and Audit Workflow](#13.1).

### Rule Categories
The guidelines are organized into twelve distinct categories to provide comprehensive coverage of the writing process:
*   **Planning & Structure**: Content plans, user-shaped titles, and TL;DR sections [[README.md:84-87]]().
*   **Voice & Tone**: Active voice and the removal of "filler" words like "easy" or "simple" [[README.md:85]]().
*   **Technical Content**: Code sample limits (80 columns/25 lines), TypeScript-first examples, and unit formatting (e.g., `64 KB`) [[README.md:89-90]]().
*   **Formatting**: Typography (curly quotes, non-breaking spaces) and source formatting (blank line discipline) [[README.md:91-92]]().

For details, see [Rule Categories](#13.2).

## System Integration

The `writing-guidelines` skill is integrated into the `agent-skills` repository as an instructional skill that leverages external tool capabilities (WebFetch) to execute its logic.

**Diagram: Skill Component Relationships**
```mermaid
graph LR
    subgraph "Repository Structure"
        SKILL_MD["skills/writing-guidelines/SKILL.md"]
    end

    subgraph "External Resources"
        REMOTE_RULES["vercel-labs/writing-guidelines/main/command.md"]
    end

    subgraph "Agent Runtime"
        WF["WebFetch Tool"]
        FILE_SYSTEM["Local File System"]
    end

    SKILL_MD -- "References" --> REMOTE_RULES
    SKILL_MD -- "Triggers" --> WF
    WF -- "Downloads" --> REMOTE_RULES
    WF -- "Processes" --> FILE_SYSTEM
```
Sources: [skills/writing-guidelines/SKILL.md:1-40](), [README.md:70-96]()

---

# Page: Skill Overview and Audit Workflow

# Skill Overview and Audit Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



The `writing-guidelines` skill is a specialized instructional skill designed to review documentation, prose, and technical content against the Vercel writing handbook. Unlike static skills that bundle their rules locally, this skill utilizes a dynamic loading mechanism to ensure audits always reflect the latest standards for voice, tone, and structure.

## Activation and Triggering

The skill activates when an agent detects intent related to prose quality, documentation review, or style compliance. It is configured to respond to specific natural language triggers that signal a need for editorial oversight [skills/writing-guidelines/SKILL.md:1-3]().

| Trigger Phrase | Intent |
| :--- | :--- |
| "Review my docs" | Full audit of documentation files for style and structure. |
| "Check writing style" | Analysis of prose against voice and tone guidelines. |
| "Audit prose" | Verification of grammar, typography, and formatting. |
| "Check this page against the writing handbook" | Specific validation against the Vercel Writing Handbook. |

Sources: [skills/writing-guidelines/SKILL.md:1-8](), [README.md:74-81]()

## Dynamic Rule Loading via WebFetch

The core architectural feature of the `writing-guidelines` skill is its reliance on a remote source of truth. Rather than storing 80+ rules within the `agent-skills` repository, the skill instructs the agent to perform a dynamic fetch at runtime [skills/writing-guidelines/SKILL.md:14-19]().

### Implementation Flow
1.  **Request Initiation**: Upon matching a trigger, the agent identifies the need for the `writing-guidelines` ruleset.
2.  **WebFetch Execution**: The agent uses its internal `WebFetch` capability to retrieve the latest version of the guidelines from the GitHub source URL [skills/writing-guidelines/SKILL.md:21-27]().
3.  **Source URL**: `https://raw.githubusercontent.com/vercel-labs/writing-guidelines/main/command.md` [skills/writing-guidelines/SKILL.md:26-26]().
4.  **Rule Ingestion**: The fetched `command.md` file contains the complete logic, rule definitions, and output formatting instructions required for the audit [skills/writing-guidelines/SKILL.md:29-30]().

Sources: [skills/writing-guidelines/SKILL.md:14-30]()

## Audit Workflow and Data Flow

The workflow follows a strict sequence of file ingestion followed by rule application. The skill supports both targeted file audits and pattern-based discovery [skills/writing-guidelines/SKILL.md:31-40]().

### Process Diagram: Natural Language to Code Audit
This diagram illustrates how the system bridges the user's natural language request to the execution of the audit against specific code entities (files).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User: 'Review my docs in /docs'"]
        TriggerMatch["Trigger: writing-guidelines"]
    end

    subgraph "Skill Implementation (Code Entity Space)"
        SkillMD["SKILL.md (skills/writing-guidelines/SKILL.md)"]
        WebFetchAction["WebFetch(command.md)"]
        FileIngestion["File Reader (Ingest <file-or-pattern>)"]
    end

    subgraph "External Source of Truth"
        RemoteRules["GitHub: vercel-labs/writing-guidelines/main/command.md"]
    end

    UserRequest --> TriggerMatch
    TriggerMatch --> SkillMD
    SkillMD --> WebFetchAction
    WebFetchAction -- "GET" --> RemoteRules
    RemoteRules -- "Rules & Format" --> FileIngestion
    FileIngestion --> Output["Terse file:line Report"]
```

Sources: [skills/writing-guidelines/SKILL.md:1-40](), [README.md:70-73]()

## File Ingestion and Processing

The skill handles file selection through an `argument-hint` mechanism [skills/writing-guidelines/SKILL.md:7-7]().

1.  **Target Identification**: The agent looks for a `<file-or-pattern>` argument provided in the prompt.
2.  **Interactive Fallback**: If no files are specified, the agent is instructed to pause and ask the user which files or directories should be reviewed [skills/writing-guidelines/SKILL.md:39-39]().
3.  **Content Reading**: Once targets are identified, the agent reads the file contents into its context to prepare for the audit against the fetched rules [skills/writing-guidelines/SKILL.md:35-35]().

Sources: [skills/writing-guidelines/SKILL.md:7-39]()

## Output Format: Terse Audit Reporting

To minimize token usage and provide actionable feedback, the skill enforces a terse `file:line` output format. This format is defined within the dynamically fetched `command.md` but is strictly adhered to by the agent during the audit process [skills/writing-guidelines/SKILL.md:19-19](), [skills/writing-guidelines/SKILL.md:37-37]().

### Data Flow for Findings
The following diagram maps the transition from raw file content to the final formatted output.

```mermaid
graph LR
    subgraph "Input Entities"
        DOC["Markdown/Prose Files"]
        RULES["Fetched Rules (command.md)"]
    end

    subgraph "Processing Logic"
        Audit["Rule Application Logic"]
    end

    subgraph "Formatted Output"
        Report["file:line: issue_description"]
    end

    DOC --> Audit
    RULES --> Audit
    Audit --> Report
```

### Format Example
The agent produces findings in the following structure:
`path/to/file.md:24: Avoid using the word 'simple' as it can be exclusionary to users.`

Sources: [skills/writing-guidelines/SKILL.md:14-19](), [skills/writing-guidelines/SKILL.md:31-37]()

---

# Page: Rule Categories

# Rule Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



The `writing-guidelines` skill organizes its auditing logic into twelve distinct categories derived from the Vercel writing handbook. These categories ensure that documentation and prose are not only technically accurate but also align with specific brand voice, structural, and workflow standards [README.md:82-95]().

The skill operates by fetching these rules dynamically from a remote source [skills/writing-guidelines/SKILL.md:21-29]() and applying them to the target files.

## Category Overview

The following table describes the twelve rule categories implemented within the skill:

| Category | Focus Area | Key Requirements |
| :--- | :--- | :--- |
| **Planning** | Content Strategy | Content plans, user-shaped titles, and proper content type selection [README.md:84](). |
| **Voice and Tone** | Brand Persona | Active voice, direct address, and banning "lazy" words (e.g., "easy", "simple") [README.md:85](). |
| **Tone by Content Type** | Contextual Nuance | Specific tones for tutorials, how-tos, references, and troubleshooting [README.md:86](). |
| **Headings and Structure** | Information Architecture | Sentence case headings, descriptive subheadings, and TL;DR openings [README.md:87](). |
| **Lists** | Formatting | Proper list usage and bold/description formatting [README.md:88](). |
| **Code** | Technical Samples | Language tags, TypeScript-first, `<Steps/>` usage, and line/column limits [README.md:89](). |
| **Placeholders/Units/Numbers** | Data Formatting | `snake_case` placeholders, count-up numbers, and standardized units [README.md:90](). |
| **Typography** | Visual Prose | Curly quotes, ellipsis characters, and non-breaking spaces [README.md:91](). |
| **Source Formatting** | File Discipline | No hard-wrapping, no horizontal rules (`---`), and blank line discipline [README.md:92](). |
| **Pricing and Money Pages** | Commercial Content | Table usage and uncompromising technical detail [README.md:93](). |
| **AI Workflow** | Agent Integration | Accountability, model selection, and disclosure of AI use [README.md:94](). |
| **Review** | Quality Assurance | PR description discipline and author accountability [README.md:95](). |

**Sources:** [README.md:82-95](), [skills/writing-guidelines/SKILL.md:1-40]()

## Implementation and Data Flow

The `writing-guidelines` skill does not store these rules locally. Instead, it uses a "Remote Instruction" pattern where the agent is directed to fetch a `command.md` file that contains the full rule definitions for all twelve categories.

### Natural Language to Rule Fetching
The following diagram illustrates how a user request triggers the retrieval of the twelve rule categories and their application to local files.

**Title: Writing Guidelines Execution Flow**
```mermaid
graph TD
    User["User Prompt (e.g., 'Review my docs')"] --> Trigger["Trigger: writing-guidelines"]
    Trigger --> Fetch["WebFetch: command.md"]
    subgraph "Remote Source (GitHub)"
        Source["https://raw.githubusercontent.com/vercel-labs/writing-guidelines/main/command.md"]
    end
    Fetch -- "Retrieves Rules" --> Source
    Source -- "Rules (12 Categories)" --> AgentContext["Agent Context"]
    AgentContext --> ReadFiles["Read Target Files"]
    ReadFiles --> ApplyRules["Apply Rules (Planning, Voice, Code, etc.)"]
    ApplyRules --> Output["Output: file:line findings"]
```

**Sources:** [skills/writing-guidelines/SKILL.md:14-29](), [README.md:70-81]()

## Technical Detail by Category

### Technical & Structural Rules
Categories such as **Code**, **Typography**, and **Source Formatting** focus on the deterministic aspects of the document. The agent scans for specific patterns like hard-coded line breaks (Source Formatting) or the absence of language tags on code blocks (Code) [README.md:89-92]().

### Linguistic & Persona Rules
Categories like **Voice and Tone** and **Tone by Content Type** require the agent to perform semantic analysis. The agent checks for the "Vercel Voice"—which avoids condescending adjectives like "simple" or "quick"—and ensures the tone shifts appropriately between a high-level **Conceptual** page and a granular **Troubleshooting** guide [README.md:85-86]().

### AI Workflow and Review
Unique to this skill are the **AI Workflow** and **Review** categories. These rules govern how the agent itself should behave when generating or reviewing content, emphasizing accountability and the disclosure of AI-generated prose [README.md:94-95]().

### Data Entity Mapping
This diagram maps the natural language categories to the expected behavior of the agent as defined in the skill's metadata and instructions.

**Title: Rule Category Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        C1["Planning"]
        C2["Voice & Tone"]
        C3["Code"]
        C4["Typography"]
    end

    subgraph "Code & Execution Space"
        SKILL["SKILL.md"]
        WEB["WebFetch Action"]
        FMT["Terse Output Format"]
        SRC["command.md"]
    end

    C1 & C2 & C3 & C4 --> SKILL
    SKILL -- "invokes" --> WEB
    WEB -- "loads" --> SRC
    SRC -- "enforces" --> FMT
```

**Sources:** [skills/writing-guidelines/SKILL.md:1-8](), [skills/writing-guidelines/SKILL.md:14-19](), [README.md:82-95]()

---

# Page: Repository Reference

# Repository Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This page provides technical reference information for the `vercel-labs/agent-skills` repository. It documents the directory structure, configuration files, build artifacts, and development commands used to create, validate, and package AI agent skills.

For information about the conceptual architecture of skills, see [Agent Skills Framework](#3). For details about creating new skills, see [Creating a New Skill](#3.5). For skill-specific implementation details, see [react-best-practices Skill](#4), [vercel-deploy-claimable Skill](#5), or [vercel-optimize Skill](#10).

---

## Directory Structure

The repository is organized as a monorepo containing multiple skills, each packaged as a self-contained unit with instructions, scripts, and reference materials.

### Top-Level Organization

```
agent-skills/
├── skills/                    # Skill packages
│   ├── react-best-practices/
│   ├── react-native-skills/
│   ├── react-view-transitions/
│   ├── vercel-optimize/
│   ├── vercel-deploy-claimable/
│   ├── deploy-to-vercel/
│   ├── vercel-cli-with-tokens/
│   ├── web-design-guidelines/
│   └── writing-guidelines/
├── packages/                  # Build tooling and shared logic
├── README.md                  # Repository overview
├── package.json               # Workspace configuration
└── .gitignore                 # Git exclusions
```

Sources: [README.md:9-192](), [AGENTS.md:14-22]()

### Skill Directory Organization

Each skill follows a standardized structure to ensure consistent agent integration. Skills can be purely instructional (markdown-based) or active (containing executable scripts).

**Diagram: Skill Directory Organization**

```mermaid
graph TB
    subgraph "skill-directory-root/"
        SKILL["SKILL.md<br/>(Primary Interface)"]
        Scripts["scripts/<br/>(Executable logic)"]
        Refs["references/<br/>(Supporting docs)"]
        Lib["lib/<br/>(Shared code)"]
        
        subgraph "Instructional-Build-Pattern"
            Rules["rules/<br/>(Source markdown)"]
            Sections["_sections.md<br/>(Metadata)"]
            AGENTS["AGENTS.md<br/>(Generated output)"]
        end
        
        subgraph "Active-Skill-Pattern"
            DeploySh["scripts/deploy.sh"]
            SignalsMjs["scripts/collect-signals.mjs"]
        end
    end
    
    SKILL --> |"Triggers"| Scripts
    SKILL --> |"Links to"| Refs
    Rules --> |"Compiled into"| AGENTS
    Sections --> |"Categorizes"| Rules
```

Sources: [AGENTS.md:11-22](), [CLAUDE.md:11-22]()

### Skill Pattern Variations

The repository utilizes three primary structural patterns:

1.  **Instructional Skills**: Large rule-sets like `react-best-practices` or `react-native-skills` that use a build system to compile many small markdown files into a single `AGENTS.md` [AGENTS.md:9-22]().
2.  **Active Skills**: Skills like `vercel-deploy-claimable` or `vercel-optimize` that center around executable bash or Node.js scripts [README.md:178-184]().
3.  **Dynamic Skills**: Skills like `web-design-guidelines` and `writing-guidelines` that fetch rules from external GitHub sources at runtime [skills/writing-guidelines/SKILL.md:14-29]().

For details, see [Directory Structure](#14.1).

---

## Configuration Files

Configuration files control skill metadata, build behavior, and runtime parameters.

### Skill Metadata and Config

The framework relies on standardized metadata for discovery and execution:

*   **SKILL.md Frontmatter**: Contains the skill `name` and `description`. The description is critical for agent trigger matching [AGENTS.md:32-36]().
*   **metadata.json**: Defines versioning and organizational ownership for compiled skills [skills/react-best-practices/README.md:12-13]().
*   **_sections.md**: Used by the build system to define category headers and sorting order for instructional skills.

### Runtime Configuration

*   **.claude/settings.local.json**: Stores local configuration for deployment skills [README.md:52-80]().
*   **Environment Variables**: Skills like `vercel-cli-with-tokens` look for `VERCEL_TOKEN`, `VERCEL_PROJECT_ID`, and `VERCEL_ORG_ID` to bypass interactive prompts.

For details, see [Configuration Files](#14.2).

---

## Development Commands

The repository provides a suite of `pnpm` scripts located in the `build` package to manage the lifecycle of instructional skills.

### Command Reference

| Command | Purpose | Output |
| :--- | :--- | :--- |
| `pnpm build` | Compiles source rules into `AGENTS.md` | `AGENTS.md` |
| `pnpm validate` | Checks rules for required frontmatter and examples | Validation report |
| `pnpm extract-tests` | Generates JSON test cases from code examples | `test-cases.json` |
| `pnpm migrate` | Updates skill structures to latest framework version | Updated files |
| `pnpm dev` | Runs build and validation in watch mode | Live updates |

Sources: [skills/react-best-practices/README.md:103-108]()

**Diagram: Build Pipeline Logic**

```mermaid
graph LR
    subgraph "InputSpace"
        R["rules/*.md"]
        S["_sections.md"]
        M["metadata.json"]
    end
    
    subgraph "CodeEntitySpace"
        BC["build-all.mjs"]
        VC["validate-rules.mjs"]
        EC["extract-tests.mjs"]
    end
    
    subgraph "OutputSpace"
        A["AGENTS.md"]
        T["test-cases.json"]
    end
    
    R & S & M --> BC
    BC --> A
    A --> VC
    R --> EC
    EC --> T
```

Sources: [skills/react-best-practices/README.md:18-36](), [AGENTS.md:71-80]()

For details, see [Development Commands](#14.3).

---

# Page: Directory Structure

# Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This page documents the on-disk layout of the `vercel-labs/agent-skills` monorepo: what directories exist, what each file's role is, and how the structural patterns repeat across skills. For details on how the build system processes these files, see [Build System and Test Generation](#4.10).

---

## Top-Level Layout

The repository is organized as a monorepo with skills, shared tooling, and distribution artifacts.

**Top-Level Directory Tree**

```mermaid
graph TD
    ROOT["vercel-labs/agent-skills (root)"]
    ROOT --> SKILLS["skills/"]
    ROOT --> PKGS["packages/"]
    ROOT --> DIST["dist/ (Distribution ZIPs)"]
    ROOT --> AGENTS_MD["AGENTS.md (Authoring Guide)"]
    ROOT --> README["README.md"]
    ROOT --> CLAUDE_MD["CLAUDE.md"]

    SKILLS --> RBP["react-best-practices/"]
    SKILLS --> WDG["web-design-guidelines/"]
    SKILLS --> VDC["vercel-deploy-claimable/"]
    SKILLS --> VO["vercel-optimize/"]
    SKILLS --> RVT["react-view-transitions/"]
    SKILLS --> WG["writing-guidelines/"]
    SKILLS --> VCT["vercel-cli-with-tokens/"]
    SKILLS --> DTV["deploy-to-vercel/"]

    PKGS --> BUILD["react-best-practices-build/"]
```

Sources: [README.md:1-194](), [AGENTS.md:11-22](), [CLAUDE.md:11-22]()

| Path | Role |
|---|---|
| `skills/` | Source code and definitions for all agent skills. |
| `packages/` | Build tooling and shared libraries for skill generation. |
| `dist/` | Zip archives for distribution to various agent platforms. |
| `AGENTS.md` | Guidance for AI agents working on this repository and a guide for creating new skills. |
| `README.md` | Project overview, installation instructions, and skill registry. |

---

## The `skills/` Directory

Skills in this repository follow one of four architectural patterns based on how their logic is delivered to the agent.

**Skill Architectural Patterns**

```mermaid
graph TD
    subgraph "Pattern A: Rule-Based (Static)"
        RBP["react-best-practices/"]
        RBP --> RBP_S["SKILL.md (Entry)"]
        RBP --> RBP_A["AGENTS.md (Generated Rules)"]
        RBP --> RBP_R["rules/*.md (Source)"]
    end

    subgraph "Pattern B: Script-Based (Active)"
        VDC["vercel-deploy-claimable/"]
        VDC --> VDC_S["SKILL.md"]
        VDC --> VDC_SC["scripts/deploy.sh"]
        
        VO["vercel-optimize/"]
        VO --> VO_S["SKILL.md"]
        VO --> VO_SC["scripts/*.mjs"]
    end

    subgraph "Pattern C: Dynamic (Remote)"
        WDG["web-design-guidelines/"]
        WDG --> WDG_S["SKILL.md (Fetches remote command.md)"]
        
        WG["writing-guidelines/"]
        WG --> WG_S["SKILL.md (Fetches remote command.md)"]
    end

    subgraph "Pattern D: Instruction-Only"
        RVT["react-view-transitions/"]
        RVT --> RVT_S["SKILL.md"]
        RVT --> RVT_REF["references/*.md"]
    end
```

Sources: [AGENTS.md:11-22](), [skills/writing-guidelines/SKILL.md:14-30](), [README.md:160-184]()

### 1. Rule-Based Skills (Pattern A)
These skills (e.g., `react-best-practices`, `react-native-skills`, `composition-patterns`) use a build step to compile many individual Markdown rules into a single `AGENTS.md` file.

*   **`SKILL.md`**: The entry point containing the `name` and `description` frontmatter used for trigger matching. [AGENTS.md:30-69]()
*   **`rules/`**: Contains individual `.md` files. Files starting with `_` (like `_sections.md`) are metadata. [AGENTS.md:11-22]()
*   **`AGENTS.md`**: The generated output file that the agent actually reads to perform audits.

### 2. Script-Based Skills (Pattern B)
These skills provide active capabilities by executing local code.

*   **`vercel-deploy-claimable`**: Uses `scripts/deploy.sh` to package and upload projects. [README.md:178-184]()
*   **`vercel-optimize`**: Uses a complex pipeline of `.mjs` scripts (e.g., `collect-signals.mjs`, `scan-codebase.mjs`) to audit Vercel projects using telemetry. [README.md:11-21]()
*   **`vercel-cli-with-tokens`**: Wraps the Vercel CLI with automated token discovery.
*   **`deploy-to-vercel`**: An evolved deployment skill (v3.0) that manages Git state and project linking.

### 3. Dynamic Skills (Pattern C)
These skills (e.g., `web-design-guidelines`, `writing-guidelines`) minimize local footprint by fetching rules from a remote source at runtime.

*   **Implementation**: The `SKILL.md` instructs the agent to use `WebFetch` to retrieve a `command.md` file from a GitHub repository. [skills/writing-guidelines/SKILL.md:21-30]()

### 4. Instruction-Only Skills (Pattern D)
Skills like `react-view-transitions` provide deep architectural guidance through a primary `SKILL.md` and supporting files in a `references/` directory. [AGENTS.md:11-22]()

---

## The `packages/` Directory

This directory contains the infrastructure for maintaining the skill collection.

### `react-best-practices-build`
The primary build tool used to validate and compile Pattern A skills.

*   **`src/build.ts`**: The main entry point for the pnpm build commands.
*   **`src/config.ts`**: Contains the `SkillConfig` interface and the `SKILLS` map which defines the section structure for rules.
*   **`src/parser.ts`**: Logic for parsing the frontmatter and content of individual rule files.

Sources: [AGENTS.md:71-80](), [CLAUDE.md:71-80]()

---

## Directory Naming & File Conventions

To ensure compatibility with the `skills add` command and agent discovery, the following conventions are enforced:

| Entity | Convention | Example |
|---|---|---|
| **Skill Directory** | `kebab-case` | `vercel-deploy-claimable` |
| **Main Definition** | `SKILL.md` (Uppercase) | `SKILL.md` |
| **Scripts** | `kebab-case.sh` or `kebab-case.mjs` | `collect-signals.mjs` |
| **Reference Docs** | Located in `references/` | `references/css-recipes.md` |
| **Shared Libs** | Located in `lib/` | `lib/scanners/image-scanner.mjs` |

Sources: [AGENTS.md:24-29](), [CLAUDE.md:24-29]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/src/config.ts](packages/react-best-practices-build/src/config.ts)
- [skills/composition-patterns/metadata.json](skills/composition-patterns/metadata.json)
- [skills/composition-patterns/rules/_template.md](skills/composition-patterns/rules/_template.md)
- [skills/composition-patterns/rules/architecture-avoid-boolean-props.md](skills/composition-patterns/rules/architecture-avoid-boolean-props.md)
- [skills/react-view-transitions/README.md](skills/react-view-transitions/README.md)
- [skills/react-view-transitions/metadata.json](skills/react-view-transitions/metadata.json)

</details>



This page documents the key configuration files used in the `agent-skills` repository: the `SkillConfig` interface and `SKILLS` map in `config.ts`, the per-skill `metadata.json` structure, and the `_sections.md` convention for section metadata. These files drive the build pipeline that compiles individual rule markdown files into unified `AGENTS.md` outputs.

## Configuration File Hierarchy

The following files feed into the build pipeline for rules-based skills such as `react-best-practices`, `react-native-skills`, and `composition-patterns`.

**Configuration files and their roles in the build pipeline:**

```mermaid
graph TB
    subgraph "Build System (packages/react-best-practices-build/)"
        CONFIG_TS["src/config.ts\nSkillConfig interface\nSKILLS map\nDEFAULT_SKILL"]
        PKG_JSON["package.json\nbuild scripts"]
    end

    subgraph "Per-Skill Files (skills/<skill-name>/)"
        METADATA["metadata.json\nversion, organization\ndate, abstract, references"]
        RULE_FILES["rules/*.md\nindividual rule files\nfrontmatter + examples"]
        SKILL_MD["SKILL.md\ntrigger conditions\nquick-reference index"]
    end

    CONFIG_TS -->|"SkillConfig.rulesDir"| RULE_FILES
    CONFIG_TS -->|"SkillConfig.metadataFile"| METADATA
    CONFIG_TS -->|"SkillConfig.sectionMap"| RULE_FILES
    METADATA -->|"version + abstract"| BUILD["src/build.ts\nbuildSkill()"]
    RULE_FILES -->|"parsed by parser.ts"| BUILD
    PKG_JSON -->|"invokes"| BUILD
    BUILD -->|"SkillConfig.outputFile"| AGENTS_MD["AGENTS.md"]
```

Sources: [packages/react-best-practices-build/src/config.ts:1-86](), [packages/react-best-practices-build/src/config.ts:15-24]()

## Skill Build Configuration (config.ts)

The central configuration for the build tooling resides in `packages/react-best-practices-build/src/config.ts`. It defines the `SkillConfig` interface and the `SKILLS` map which the build script uses to locate source files and determine the output structure.

### The SkillConfig Interface

The `SkillConfig` interface defines the paths and metadata required to build a skill.

| Property | Type | Description |
|----------|------|-------------|
| `name` | `string` | Internal identifier for the skill. |
| `title` | `string` | Human-readable title used in documentation headers. |
| `description` | `string` | Brief description of the skill's target environment. |
| `skillDir` | `string` | Absolute path to the skill's root directory. |
| `rulesDir` | `string` | Path to the directory containing individual rule `.md` files. |
| `metadataFile` | `string` | Path to the `metadata.json` file. |
| `outputFile` | `string` | Path where the compiled `AGENTS.md` will be written. |
| `sectionMap` | `Record<string, number>` | Maps filename prefixes (e.g., `async`) to section order. |

Sources: [packages/react-best-practices-build/src/config.ts:15-24]()

### The SKILLS Map

The `SKILLS` object registers all skills that use the shared build system. Each entry provides the specific directory mapping for that skill.

```typescript
export const SKILLS: Record<string, SkillConfig> = {
  'react-best-practices': {
    name: 'react-best-practices',
    // ... paths ...
    sectionMap: {
      async: 1,
      bundle: 2,
      server: 3,
      // ...
    },
  },
  // ... other skills
}
```

Sources: [packages/react-best-practices-build/src/config.ts:26-86]()

## Per-Skill Metadata (metadata.json)

Each skill contains a `metadata.json` file. This file provides high-level context that is injected into the header of the generated `AGENTS.md` file.

### metadata.json Structure

| Field | Type | Description |
|-------|------|-------------|
| `version` | `string` | The semantic version of the skill. |
| `organization` | `string` | The authoring entity (e.g., "Vercel Engineering"). |
| `date` | `string` | The last update date. |
| `abstract` | `string` | A concise summary of what the skill covers. |
| `references` | `string[]` | A list of external URLs (official docs, repos) relevant to the skill. |

Sources: [skills/react-view-transitions/metadata.json:1-12](), [skills/composition-patterns/metadata.json:1-12]()

## Rule File Configuration

Individual rules are stored as separate Markdown files within a skill's `rules/` directory. They use YAML frontmatter to define metadata used during the build process.

### Rule Frontmatter Schema

```yaml
---
title: Rule Title Here
impact: MEDIUM
impactDescription: brief description of impact
tags: composition, props, architecture
---
```

Sources: [skills/composition-patterns/rules/architecture-avoid-boolean-props.md:1-6](), [skills/composition-patterns/rules/_template.md:1-6]()

### Sectioning Convention

The build system uses the `sectionMap` defined in `config.ts` to organize rules based on their filename prefixes. For example, in the `composition-patterns` skill:

*   Files starting with `architecture-` are mapped to section 1.
*   Files starting with `state-` are mapped to section 2.
*   Files starting with `patterns-` are mapped to section 3.

Sources: [packages/react-best-practices-build/src/config.ts:79-84]()

## Skill Structure and Reference Files

Skills like `react-view-transitions` follow a convention where the core `SKILL.md` is supplemented by a `references/` directory. These references are expanded during the build process into the final `AGENTS.md`.

### Directory Layout Example: react-view-transitions

```
react-view-transitions/
├── SKILL.md                  # Entry point
├── metadata.json              # Versioning and abstract
├── AGENTS.md                 # Generated output
└── references/               # Expanded during build
    ├── implementation.md
    ├── patterns.md
    └── nextjs.md
```

Sources: [skills/react-view-transitions/README.md:18-27]()

## Data Flow: From Source to Agent Context

The following diagram illustrates how configuration files bridge the gap between "Natural Language Space" (how an agent understands the skill) and "Code Entity Space" (how the skill is structured).

```mermaid
graph TD
    subgraph "Natural Language Space"
        TRIGGER["Trigger Phrases\n(e.g. 'Optimize React')"]
        ABSTRACT["Abstract\n(from metadata.json)"]
    end

    subgraph "Code Entity Space"
        SKILL_CONFIG["SkillConfig\n(config.ts)"]
        RULES_DIR["rules/*.md\n(Source Rules)"]
        BUILD_SCRIPT["build.ts\n(buildSkill function)"]
        OUTPUT_MD["AGENTS.md\n(Final Artifact)"]
    end

    TRIGGER -->|"Matches"| SKILL_CONFIG
    SKILL_CONFIG -->|"Points to"| RULES_DIR
    RULES_DIR -->|"Parsed by"| BUILD_SCRIPT
    ABSTRACT -->|"Injected by"| BUILD_SCRIPT
    BUILD_SCRIPT -->|"Writes to"| OUTPUT_MD
```

Sources: [packages/react-best-practices-build/src/config.ts:15-45](), [skills/react-view-transitions/metadata.json:5-11]()

## Summary of Configuration Files

| File | Location | Role |
|------|----------|------|
| `config.ts` | `packages/react-best-practices-build/src/` | Central registry for all skills and their directory mappings. |
| `metadata.json` | `skills/<skill-name>/` | Versioning, authoring info, and summary abstract for a specific skill. |
| `_template.md` | `skills/<skill-name>/rules/` | A reference for authors to ensure new rules follow the required frontmatter schema. |
| `SKILL.md` | `skills/<skill-name>/` | The primary entry point for the agent, defining trigger conditions. |

Sources: [packages/react-best-practices-build/src/config.ts:1-86](), [skills/composition-patterns/rules/_template.md:1-25](), [skills/react-view-transitions/README.md:19-21]()

---

# Page: Development Commands

# Development Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/package.json](packages/react-best-practices-build/package.json)
- [packages/react-best-practices-build/src/build.ts](packages/react-best-practices-build/src/build.ts)
- [packages/react-best-practices-build/src/parser.ts](packages/react-best-practices-build/src/parser.ts)
- [skills/composition-patterns/README.md](skills/composition-patterns/README.md)

</details>



This page documents the npm/pnpm commands available for developing and maintaining skills in the agent-skills repository. These commands handle building compiled artifacts, validating rule structure, and extracting test cases for LLM evaluation.

## Purpose and Scope

The development commands provide the core workflow for skill maintenance:
- **Building**: Compiling markdown rules into unified documentation (`AGENTS.md`) using a structured build pipeline.
- **Validating**: Checking rule files for structural correctness, frontmatter completeness, and required fields.
- **Testing**: Extracting code examples into structured test cases (`test-cases.json`) for evaluation.
- **Development**: Combined build and validation for iterative development.

These commands live in the `packages/react-best-practices-build` package and serve several skills including `react-best-practices`, `react-native-skills`, and `composition-patterns`.

Sources: [packages/react-best-practices-build/package.json:1-31]()

---

## Command Overview

All scripts are defined in `packages/react-best-practices-build/package.json`. They are executed with `pnpm` from within that package directory. The underlying TypeScript files are run with `tsx`.

| Script | Definition | Output | Typical Use Case |
|--------|-----------|--------|-----------------|
| `build` | `pnpm build-agents && pnpm extract-tests` | `AGENTS.md` per skill, `test-cases.json` | Default build: compile all configured skills + extract tests |
| `build-agents` | `tsx src/build.ts` | `AGENTS.md` per skill (all in `SKILLS` map) | Regenerate all `AGENTS.md` files without test extraction |
| `build-all` | `tsx src/build.ts --all` | `AGENTS.md` per skill | Explicit alias to build all skills registered in `config.ts` |
| `build-react` | `tsx src/build.ts --skill=react-best-practices` | `skills/react-best-practices/AGENTS.md` | Rebuild only the `react-best-practices` skill |
| `build-rn` | `tsx src/build.ts --skill=react-native-skills` | `skills/react-native-skills/AGENTS.md` | Rebuild only the `react-native-skills` skill |
| `build-composition` | `tsx src/build.ts --skill=composition-patterns` | `skills/composition-patterns/AGENTS.md` | Rebuild only the `composition-patterns` skill |
| `validate` | `tsx src/validate.ts` | Console errors/warnings | Check rule files for structural correctness |
| `extract-tests` | `tsx src/extract-tests.ts` | `test-cases.json` | Generate LLM evaluation test cases from code examples |
| `migrate` | `tsx src/migrate.ts` | Modified rule files | Script for rule file format changes or mass updates |
| `dev` | `pnpm build && pnpm validate` | All build outputs + validation report | Iterative development: build then validate |

Sources: [packages/react-best-practices-build/package.json:6-16]()

---

## Build System Implementation

### `build-agents` Architecture

The `src/build.ts` script is the primary entry point for compiling individual rule markdown files into the consolidated `AGENTS.md` file used by AI agents.

**Implementation Details:**
1.  **Configuration**: It uses the `SKILLS` map from `src/config.ts` to identify source directories (`rulesDir`) and output targets (`outputFile`). [packages/react-best-practices-build/src/build.ts:135-138]()
2.  **File Discovery**: It reads all `.md` files in the rules directory, excluding those starting with `_` (templates/internal) and `README.md`. [packages/react-best-practices-build/src/build.ts:140-145]()
3.  **Parsing**: Each file is processed by `parseRuleFile` in `src/parser.ts`, which extracts frontmatter, titles, impact levels, and categorized code examples (e.g., "Correct", "Incorrect"). [packages/react-best-practices-build/src/parser.ts:18-154]()
4.  **Section Management**: Rules are grouped into sections based on filename prefixes (e.g., `async-*` maps to Section 1). Section metadata (titles and descriptions) is pulled from a consolidated `_sections.md` file. [packages/react-best-practices-build/src/build.ts:158-213]()
5.  **Markdown Generation**: The `generateMarkdown` function constructs the final document, including a versioned header, table of contents with anchor links, and the detailed rule content. [packages/react-best-practices-build/src/build.ts:32-130]()

### Data Flow and Entity Mapping

The following diagram bridges the Natural Language concepts (Skills, Rules) to the Code Entities (Config, Parsers, Scripts).

**Natural Language to Code Entity Space**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Skill["Skill (e.g. React Best Practices)"]
        Rule["Individual Rule (e.g. Defer Await)"]
        Section["Rule Category (e.g. Performance)"]
    end

    subgraph "Code Entity Space"
        SkillConfig["SkillConfig (config.ts)"]
        RuleFile["RuleFile (parser.ts)"]
        BuildScript["build.ts (buildSkill function)"]
        Parser["parseRuleFile (parser.ts)"]
        Metadata["metadata.json"]
        SectionsMD["_sections.md"]
    end

    Skill -- "defined by" --> SkillConfig
    Rule -- "parsed into" --> RuleFile
    Section -- "described in" --> SectionsMD
    
    BuildScript -- "uses" --> SkillConfig
    BuildScript -- "calls" --> Parser
    Parser -- "reads" --> RuleFile
    BuildScript -- "reads" --> Metadata
    BuildScript -- "reads" --> SectionsMD
```

Sources: [packages/react-best-practices-build/src/build.ts:135-213](), [packages/react-best-practices-build/src/parser.ts:9-21]()

---

## Validation and Extraction

### `validate`

The `validate` script ensures that all rules follow the mandatory structure. It verifies:
- Frontmatter exists and contains required keys.
- Impact levels match the `ImpactLevel` type (CRITICAL, HIGH, MEDIUM, LOW).
- Rules have at least one code example.
- Filenames match the expected area prefixes defined in the `sectionMap`.

Sources: [packages/react-best-practices-build/package.json:13](), [packages/react-best-practices-build/src/parser.ts:204-220]()

### `extract-tests`

This command automates the creation of evaluation datasets. It scans the `Rule` objects for `examples` where labels are "Incorrect" and "Correct".

**Workflow:**
1.  Iterates through all rules for a skill.
2.  Identifies pairs of "Incorrect" and "Correct" code blocks.
3.  Exports them into a `test-cases.json` file, which can be used to prompt an LLM to "fix" the incorrect code and verify the output against the correct version.

Sources: [packages/react-best-practices-build/package.json:14](), [packages/react-best-practices-build/src/parser.ts:125-154]()

---

## Execution Flow

The following diagram illustrates the script execution hierarchy and how they interact with source files.

**Script Execution Hierarchy**

```mermaid
graph TB
    subgraph "pnpm Scripts"
        dev["pnpm dev"]
        build["pnpm build"]
        build_agents["pnpm build-agents"]
        extract["pnpm extract-tests"]
        validate_script["pnpm validate"]
    end

    subgraph "Source Logic"
        build_ts["src/build.ts"]
        extract_ts["src/extract-tests.ts"]
        validate_ts["src/validate.ts"]
        parser_ts["src/parser.ts"]
    end

    dev --> build
    dev --> validate_script
    build --> build_agents
    build --> extract
    
    build_agents --> build_ts
    extract --> extract_ts
    validate_script --> validate_ts
    
    build_ts --> parser_ts
    extract_ts --> parser_ts
    validate_ts --> parser_ts
```

Sources: [packages/react-best-practices-build/package.json:6-16]()

---

## Advanced Build Options

The `build.ts` script supports several CLI flags for granular control:

- `--all`: Builds every skill defined in the `SKILLS` configuration map. [packages/react-best-practices-build/src/build.ts:17]()
- `--skill=<name>`: Targets a specific skill (e.g., `--skill=react-native-skills`). [packages/react-best-practices-build/src/build.ts:15-16]()
- `--upgrade-version`: Automatically increments the semver version in `metadata.json` before building. [packages/react-best-practices-build/src/build.ts:14, 22-27]()

Sources: [packages/react-best-practices-build/src/build.ts:12-27]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/react-best-practices-build/test-cases.json](packages/react-best-practices-build/test-cases.json)
- [skills/composition-patterns/AGENTS.md](skills/composition-patterns/AGENTS.md)
- [skills/react-best-practices/AGENTS.md](skills/react-best-practices/AGENTS.md)
- [skills/react-best-practices/rules/bundle-analyzable-paths.md](skills/react-best-practices/rules/bundle-analyzable-paths.md)
- [skills/react-best-practices/rules/rendering-usetransition-loading.md](skills/react-best-practices/rules/rendering-usetransition-loading.md)
- [skills/react-best-practices/rules/server-hoist-static-io.md](skills/react-best-practices/rules/server-hoist-static-io.md)
- [skills/react-best-practices/rules/server-parallel-nested-fetching.md](skills/react-best-practices/rules/server-parallel-nested-fetching.md)
- [skills/react-native-skills/AGENTS.md](skills/react-native-skills/AGENTS.md)
- [skills/react-native-skills/rules/list-performance-item-types.md](skills/react-native-skills/rules/list-performance-item-types.md)
- [skills/react-native-skills/rules/navigation-native-navigators.md](skills/react-native-skills/rules/navigation-native-navigators.md)
- [skills/react-native-skills/rules/ui-pressable.md](skills/react-native-skills/rules/ui-pressable.md)
- [skills/react-view-transitions/AGENTS.md](skills/react-view-transitions/AGENTS.md)
- [skills/react-view-transitions/SKILL.md](skills/react-view-transitions/SKILL.md)
- [skills/vercel-optimize/SKILL.md](skills/vercel-optimize/SKILL.md)
- [skills/vercel-optimize/lib/vercel.mjs](skills/vercel-optimize/lib/vercel.mjs)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This glossary provides definitions for codebase-specific terms, architectural patterns, and domain concepts used across the `agent-skills` repository. It serves as a technical reference for engineers to understand the implementation details and data flow of various skills.

## Core Framework Terms

### Skill
A packaged set of instructions and executable scripts designed to extend an AI agent's capabilities. A skill is defined by a `SKILL.md` file containing frontmatter metadata and instructional content [README.md:1-5]().

### Active vs. Instructional Skills
*   **Instructional Skills:** Provide rules and guidelines that the agent must follow during code generation or review (e.g., `react-best-practices`, `composition-patterns`).
*   **Active Skills:** Contain executable scripts that the agent invokes to perform tasks like deployment or auditing (e.g., `vercel-deploy-claimable`, `vercel-optimize`) [README.md:11-22]().

### AGENTS.md
A generated document optimized for LLM consumption. It is compiled from individual rule files and serves as the primary context source for the agent when a skill is activated [skills/react-best-practices/AGENTS.md:1-11]().

---

## React & Next.js Performance

### Waterfall
A performance anti-pattern where asynchronous operations are executed sequentially instead of in parallel, causing unnecessary delays.
*   **Implementation:** Skills advocate for `Promise.all()` or dependency-based parallelization to eliminate these [packages/react-best-practices-build/test-cases.json:68-81]().

### RSC (React Server Components) Boundary
The point where data is serialized to be passed from a Server Component to a Client Component.
*   **Optimization:** Minimizing serialization at this boundary reduces the payload size and improves performance [skills/react-best-practices/AGENTS.md:43-43]().

### View Transition
A native browser API (`document.startViewTransition`) used to animate between DOM states.
*   **React Implementation:** The `<ViewTransition>` component wraps content to be animated. Triggers include `enter`, `exit`, `update`, and `share` [skills/react-view-transitions/SKILL.md:59-79]().

### Shared Element Transition
A specific type of view transition where an element appears to persist and transform across different UI states or routes.
*   **Code Pointer:** Uses the `name` prop on `<ViewTransition>` to identify the "same" element across transitions [skills/react-view-transitions/SKILL.md:22-22]().

---

## Vercel Optimization & Deployment

### Claimable Deployment
A deployment created without initial authentication that provides a "Claim URL." This allows a user to transfer the deployment to their own Vercel account after the agent has successfully deployed it [README.md:160-162]().

### Observability Plus (O+)
A Vercel feature providing route-level metrics. `vercel-optimize` requires this for metric-backed recommendations.
*   **Blocker Logic:** The script `collect-signals.mjs` checks for `no_oplus_probe` or `payment_required` before proceeding with an audit [skills/vercel-optimize/SKILL.md:91-105]().

### Signals
Data points collected from Vercel (metrics, usage) and the codebase (static analysis) used to identify optimization candidates.
*   **Data Flow:** `collect-signals.mjs` (Vercel data) + `scan-codebase.mjs` (Code data) -> `merge-signals.mjs` -> `signals.json` [skills/vercel-optimize/SKILL.md:63-73]().

---

## React Native Specifics

### Shared Values
Variables in `react-native-reanimated` that can be read and written to on the UI thread.
*   **Rule:** Use `.get()` and `.set()` instead of direct `.value` access to ensure compatibility with the React Compiler [skills/react-native-skills/AGENTS.md:51-51]().

### List Virtualizer
A component (like `FlashList`) that only renders items currently visible on the screen to maintain high performance in long lists [skills/react-native-skills/AGENTS.md:32-32]().

---

## Architectural Diagrams

### Mapping Natural Language to Code Entities: Optimization Pipeline
This diagram illustrates how user requests for "optimization" are routed through specific scripts and data structures.

```mermaid
graph TD
    User["User: 'Reduce my Vercel costs'"] -- Triggers --> Skill["vercel-optimize"]
    Skill -- Executes --> Collect["scripts/collect-signals.mjs"]
    Skill -- Executes --> Scan["scripts/scan-codebase.mjs"]
    Collect -- Produces --> VSignals["vercel-signals.json"]
    Scan -- Produces --> CSignals["codebase.json"]
    VSignals & CSignals -- Merged by --> Merge["scripts/merge-signals.mjs"]
    Merge -- Output --> FinalSignals["signals.json"]
    FinalSignals -- Evaluated by --> Gate["scripts/gate-investigations.mjs"]
    Gate -- Deterministic Decision --> DeepDive["scripts/deep-dive.mjs"]
```
**Sources:** [skills/vercel-optimize/SKILL.md:61-75](), [skills/vercel-optimize/SKILL.md:8-10]()

### Mapping Natural Language to Code Entities: View Transitions
This diagram shows how React component props and API calls translate to native browser behavior.

```mermaid
graph LR
    User["'Animate this list change'"] -- Agent suggests --> VTComp["ViewTransition Component"]
    VTComp -- Prop: name --> Shared["Shared Element Morph"]
    VTComp -- Prop: enter/exit --> StateChange["State Change Animation"]
    VTComp -- Internal Call --> NativeAPI["document.startViewTransition"]
    Trigger["startTransition / useDeferredValue"] -- Activates --> VTComp
    CSS["::view-transition-old / ::view-transition-new"] -- Styles --> VTComp
```
**Sources:** [skills/react-view-transitions/SKILL.md:59-80](), [skills/react-view-transitions/SKILL.md:114-121]()

---

## Glossary Table

| Term | Skill Context | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **Compound Component** | `composition-patterns` | A pattern where a parent component provides context to children to avoid prop drilling. | [skills/composition-patterns/AGENTS.md:144-152]() |
| **Barrel File** | `react-best-practices` | An `index.ts` file that re-exports multiple modules; often targeted for removal to reduce bundle size. | [skills/react-best-practices/AGENTS.md:31-31]() |
| **Static I/O Hoisting** | `react-best-practices` | Moving file/network reads to the module level so they run once at initialization. | [skills/react-best-practices/rules/server-hoist-static-io.md:8-12]() |
| **Fluid Compute** | `vercel-optimize` | A Vercel execution model where concurrent requests share instances, making module-level caching highly effective. | [skills/react-best-practices/rules/server-hoist-static-io.md:147-147]() |
| **Statically Analyzable** | `react-best-practices` | Code paths that can be determined by a bundler without executing the code. | [skills/react-best-practices/rules/bundle-analyzable-paths.md:8-12]() |
| **Native Navigator** | `react-native-skills` | Navigation components that use native platform APIs (iOS/Android) rather than JavaScript-only implementations. | [skills/react-native-skills/rules/navigation-native-navigators.md:1-5]() |

**Sources:** [skills/composition-patterns/AGENTS.md:144-235](), [skills/react-best-practices/AGENTS.md:31-31](), [skills/react-best-practices/rules/server-hoist-static-io.md:8-147](), [skills/react-best-practices/rules/bundle-analyzable-paths.md:8-12](), [skills/react-native-skills/rules/navigation-native-navigators.md:1-5]()