<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Claude Plugin Marketplace · fetched 2026-11-19 -->

# Claude Plugin Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [README.md](README.md)
- [packages/ai-research-skills/README.md](packages/ai-research-skills/README.md)
- [packages/ai-research-skills/package-lock.json](packages/ai-research-skills/package-lock.json)
- [packages/ai-research-skills/package.json](packages/ai-research-skills/package.json)
- [packages/ai-research-skills/src/agents.js](packages/ai-research-skills/src/agents.js)
- [packages/ai-research-skills/src/ascii.js](packages/ai-research-skills/src/ascii.js)
- [packages/ai-research-skills/src/installer.js](packages/ai-research-skills/src/installer.js)
- [packages/ai-research-skills/src/prompts.js](packages/ai-research-skills/src/prompts.js)

</details>



## Purpose and Scope

This document describes the Claude Code plugin marketplace integration for the AI Research Skills repository, implemented through the [`.claude-plugin/marketplace.json`]() manifest file [.claude-plugin/marketplace.json:1-10](). This integration enables Claude Code users to install skills directly using native `/plugin` commands, providing category-based discovery and installation without requiring external tools.

For cross-agent installation using the npm CLI, see [npm CLI Package](#3.3.1). For automated sync to the Orchestra marketplace, see [Orchestra Marketplace Sync](#3.3.3). For the overall distribution architecture, see [Distribution System](#3.3).

Sources: [.claude-plugin/marketplace.json:1-10](), [README.md:126-142]()

---

## Marketplace Manifest Structure

The [`.claude-plugin/marketplace.json`]() file serves as the registry that enables Claude Code to discover and install skills from the repository [.claude-plugin/marketplace.json:1-10](). It defines category-based plugins, each containing multiple related skills.

### Root Schema

```json
{
  "name": "ai-research-skills",
  "owner": {
    "name": "Orchestra Research",
    "email": "zechen@orchestra-research.com"
  },
  "metadata": {
    "description": "Comprehensive library of 98 AI research engineering skills...",
    "version": "1.2.0"
  },
  "plugins": [...]
}
```

**Key Fields**:
- `name`: Unique identifier for the marketplace (`ai-research-skills`) [.claude-plugin/marketplace.json:2-2]()
- `owner`: Contact information for marketplace maintainer [.claude-plugin/marketplace.json:3-6]()
- `metadata.version`: Marketplace version using semantic versioning [.claude-plugin/marketplace.json:7-10]()
- `plugins`: Array of category-based plugin definitions [.claude-plugin/marketplace.json:11-12]()

Sources: [.claude-plugin/marketplace.json:1-10]()

### Plugin Definition Schema

Each plugin in the `plugins` array represents one category of skills [.claude-plugin/marketplace.json:11-24]():

```json
{
  "name": "post-training",
  "description": "RLHF and preference alignment including TRL, GRPO, OpenRLHF, SimPO, verl, slime, miles, and torchforge...",
  "source": "./",
  "strict": false,
  "skills": [
    "./06-post-training/grpo-rl-training",
    "./06-post-training/miles",
    "./06-post-training/openrlhf"
  ]
}
```

**Field Specifications**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Plugin identifier (kebab-case, matches category name) [.claude-plugin/marketplace.json:13-13]() |
| `description` | string | Yes | What skills are included and when to use them [.claude-plugin/marketplace.json:14-14]() |
| `source` | string | Yes | Base path (always `"./"` for root directory) [.claude-plugin/marketplace.json:15-15]() |
| `strict` | boolean | Yes | Always `false` for flexible skill loading [.claude-plugin/marketplace.json:16-16]() |
| `skills` | array | Yes | Relative paths to skill directories from repo root [.claude-plugin/marketplace.json:17-23]() |

Sources: [.claude-plugin/marketplace.json:11-24]()

---

## Plugin Installation Workflow

### Marketplace Registration and Skill Installation

```mermaid
graph TB
    subgraph "GitHubRepository"
        MarketplaceJSON["marketplace.json"]
        SkillDirs["06-post-training/grpo-rl-training"]
    end
    
    subgraph "ClaudeCodeClient"
        User["User"]
        ClaudeCLI["ClaudeCodeCLI"]
        SkillsDir["~/.claude/skills/"]
    end
    
    User -->|"/plugin marketplace add"| ClaudeCLI
    ClaudeCLI -->|"Fetch"| MarketplaceJSON
    MarketplaceJSON -->|"Register plugins"| ClaudeCLI
    
    User -->|"/plugin install post-training@ai-research-skills"| ClaudeCLI
    ClaudeCLI -->|"Resolve skills[]"| MarketplaceJSON
    MarketplaceJSON -.->|"Path lookup"| SkillDirs
    ClaudeCLI -->|"Download files"| SkillsDir
    SkillsDir -->|"Active context"| User
```
*Figure: Claude Plugin Marketplace Installation Flow mapping user commands to repository entities like `marketplace.json` and `~/.claude/skills/`.*

Sources: [.claude-plugin/marketplace.json:1-10](), [README.md:126-142]()

### Installation Steps

**Step 1: Marketplace Registration**
```bash
/plugin marketplace add orchestra-research/AI-research-SKILLs
```
- Claude Code fetches [`.claude-plugin/marketplace.json`]() from GitHub [.claude-plugin/marketplace.json:1-10]()
- Registers category plugins with Claude Code's local plugin registry
- Stores marketplace metadata in `~/.claude/` configuration

**Step 2: Browse Available Plugins**
```bash
/plugin list marketplace:ai-research-skills
```
- Displays category-based plugins
- Shows descriptions and skill counts per plugin

**Step 3: Install Plugin**
```bash
/plugin install post-training@ai-research-skills
```
- Claude Code reads `skills[]` array for `post-training` plugin [.claude-plugin/marketplace.json:70-83]()
- Resolves relative skill paths (e.g., `./06-post-training/grpo-rl-training`)
- Downloads each skill directory (`SKILL.md` + `references/`)
- Installs to `~/.claude/skills/`

**Step 4: Skill Usage**
- Claude Code loads skills from `~/.claude/skills/` into context
- Skills become active during relevant queries and code generation

Sources: [README.md:126-142](), [.claude-plugin/marketplace.json:70-83]()

---

## Complete Plugin Catalog

The marketplace defines 23 category plugins matching the core repository layout:

| Category # | Plugin Name | Skills Count | Primary Use Cases |
|-----------|-------------|--------------|-------------------|
| 01 | `model-architecture` | 5 | LLM architectures: LitGPT, Mamba, TorchTitan [.claude-plugin/marketplace.json:13-24]() |
| 02 | `tokenization` | 2 | Custom tokenizers: HuggingFace, SentencePiece [.claude-plugin/marketplace.json:26-34]() |
| 03 | `fine-tuning` | 4 | LoRA/QLoRA: Axolotl, Unsloth, PEFT [.claude-plugin/marketplace.json:36-46]() |
| 04 | `mechanistic-interpretability` | 4 | Circuit analysis: TransformerLens, SAELens [.claude-plugin/marketplace.json:48-58]() |
| 05 | `data-processing` | 2 | Data curation: NeMo Curator, Ray Data [.claude-plugin/marketplace.json:60-68]() |
| 06 | `post-training` | 8 | RLHF/RLAIF: TRL, GRPO, verl, slime [.claude-plugin/marketplace.json:70-84]() |
| 07 | `safety-alignment` | 4 | Safety filters: NeMo Guardrails, LlamaGuard [.claude-plugin/marketplace.json:86-96]() |
| 08 | `distributed-training` | 6 | Multi-GPU: DeepSpeed, FSDP2, Megatron-Core [.claude-plugin/marketplace.json:98-110]() |
| 09 | `infrastructure` | 3 | GPU cloud: Modal, SkyPilot, Lambda Labs [.claude-plugin/marketplace.json:112-121]() |
| 10 | `optimization` | 6 | Quantization: Flash Attention, GPTQ, AWQ [.claude-plugin/marketplace.json:123-136]() |
| 11 | `evaluation` | 3 | Benchmarking: NeMo Evaluator, lm-eval-harness [.claude-plugin/marketplace.json:138-147]() |
| 12 | `inference-serving` | 4 | Production serving: vLLM, TensorRT-LLM [.claude-plugin/marketplace.json:149-159]() |
| 13 | `mlops` | 3 | Experiment tracking: W&B, MLflow [.claude-plugin/marketplace.json:161-170]() |

Sources: [.claude-plugin/marketplace.json:1-170](), [README.md:144-154]()

---

## File System Integration

### Directory Structure Mapping

```mermaid
graph LR
subgraph "RepositoryFiles"
    Repo["AI-research-SKILLs"]
    Cat06["06-post-training/"]
    GRPO["grpo-rl-training/"]
end

subgraph "Manifest"
    PluginJSON["marketplace.json"]
    PluginDef["plugin:post-training"]
    PluginDef -->|"/skills[]"| GRPO
end

subgraph "FileSystem"
    ClaudeSkills["~/.claude/skills/"]
    InstalledSkill["grpo-rl-training/SKILL.md"]
    ClaudeSkills --> InstalledSkill
end

Repo --> Cat06
Cat06 --> GRPO
PluginJSON --> PluginDef
PluginDef -.->|"Resolves path"| Repo
ClaudeSkills -.->|"Downloads contents"| GRPO
```
*Figure: Path Resolution mapping `marketplace.json` entries to local target directories (`~/.claude/skills/`).*

Sources: [.claude-plugin/marketplace.json:70-83]()

### Installation Behavior

When a plugin is installed via Claude Code, the client:
1. Reads skill paths from the `skills[]` array in [`.claude-plugin/marketplace.json`]().
2. Resolves relative paths from the repository root (e.g., `./06-post-training/grpo-rl-training`).
3. Downloads entire skill directories including `SKILL.md` and `references/`.
4. Writes files directly to `~/.claude/skills/` without symlinks.

Sources: [.claude-plugin/marketplace.json:70-83]()

---

## Distribution Mechanism Comparison

```mermaid
graph TB
subgraph "Mechanisms"
    ClaudePlugin["marketplace.json"]
    NPMCLI["packages/ai-research-skills/"]
end

subgraph "Storage"
    DirectCopy["~/.claude/skills/"]
    CanonicalStore["~/.orchestra/skills/"]
    Symlinks["Symlinks to agents"]
    CanonicalStore --> Symlinks
end

subgraph "Commands"
    PluginCmd["/plugin install"]
    NPXCmd["npx @orchestra-research/ai-research-skills"]
end

ClaudePlugin --> DirectCopy
NPMCLI --> CanonicalStore
PluginCmd --> ClaudePlugin
NPXCmd --> NPMCLI
```
*Figure: Comparison of Claude Plugin vs npm CLI storage architectures (`~/.claude/skills/` vs `~/.orchestra/skills/`).*

Sources: [README.md:84-142](), [packages/ai-research-skills/package.json:1-10]()

### Feature Comparison

| Feature | Claude Plugin | npm CLI |
|---------|--------------|---------|
| **Command** | `/plugin install` | `npx @orchestra-research/ai-research-skills` |
| **Agent Support** | Claude Code only | 9 verified agents |
| **Storage Pattern** | Full copy in `~/.claude/skills/` | Canonical storage (`~/.orchestra/skills/`) + symlinks |
| **Updates** | Manual reinstall | `npx ... update` |

Sources: [README.md:84-142](), [packages/ai-research-skills/src/agents.js:14-95]()

---

## Technical Implementation Details

### Path Resolution and Metadata

The `skills[]` array inside [`.claude-plugin/marketplace.json`]() uses relative paths pointing directly to skill directories:
```json
"skills": [
  "./06-post-training/grpo-rl-training",
  "./06-post-training/miles"
]
```
Claude Code reads the YAML frontmatter inside each installed skill's `SKILL.md` file to parse metadata such as title, version, and dependencies, making them available to the context window.

Sources: [.claude-plugin/marketplace.json:74-82]()

---

## Related Documentation

- **npm CLI Package** ([#3.3.1]()): Cross-agent installation with canonical storage
- **Orchestra Marketplace Sync** ([#3.3.3]()): Automated GitHub Actions workflow
- **Distribution System Overview** ([#3.3]()): High-level architecture

---

