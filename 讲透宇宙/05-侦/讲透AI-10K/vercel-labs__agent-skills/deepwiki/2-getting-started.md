<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 2 Getting Started · fetched 2026-11-19 -->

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

