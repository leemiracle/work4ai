<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Installing via Claude Code Plugin · fetched 2026-11-19 -->

# Installing via Claude Code Plugin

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

This document describes the installation method using the **Claude Code plugin marketplace**, which provides native integration for Claude Code users. This method enables category-level installation of skills directly through Claude Code's CLI using the `/plugin install` command.

For alternative installation methods, see:
- **Cross-agent installation**: [Installing via npm CLI](#2.1.2)
- **Custom systems**: [Manual Installation](#2.1.3)

For information on using installed skills, see [Using Skills with AI Agents](#2.2).

---

## Overview

The Claude Code plugin distribution mechanism registers the entire AI Research Skills repository as a **marketplace** in Claude Code's plugin system. The marketplace exposes 20 category-level plugins defined in [.claude-plugin/marketplace.json:1-256](), each containing multiple related skills. Users can install entire categories with a single command, and Claude Code automatically downloads and installs all skills within that category to `~/.claude/skills/`.

### Key Characteristics

| Aspect | Details |
|--------|---------|
| **Target Users** | Claude Code CLI users seeking the smoothest installation experience |
| **Installation Scope** | Category-level (install all skills in a category at once) |
| **Storage Location** | `~/.claude/skills/` (global scope) |
| **Update Mechanism** | Manual re-installation via `/plugin install` |
| **Agent Support** | Claude Code only (for other agents, use npm CLI) |
| **Skill Format** | Native SKILL.md files with no transformation |

Sources: [README.md:111-127](), [.claude-plugin/marketplace.json:1-256]()

---

## Marketplace.json Architecture

The plugin system is defined by a single JSON file that registers category-level plugins with Claude Code.

### Marketplace Structure Diagram

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Root["MarketplaceJSON"]
        Metadata["MetadataObject"]
        Owner["OwnerInfo"]
        Plugins["PluginArray"]
    end

    subgraph "CodeEntitySpace"
        MarketplaceFile[".claude-plugin/marketplace.json"]
        MetaBlock["metadata"]
        OwnerBlock["owner"]
        PluginsBlock["plugins"]
        
        MarketplaceFile --> MetaBlock
        MarketplaceFile --> OwnerBlock
        MarketplaceFile --> PluginsBlock
        
        subgraph "CategoryPlugin"
            PluginObj["plugin_object"]
            NameField["name: post-training"]
            DescField["description"]
            SourceField["source: ./"]
            SkillsField["skills: Array"]
            
            PluginObj --> NameField
            PluginObj --> DescField
            PluginObj --> SourceField
            PluginObj --> SkillsField
            
            Skill1["06-post-training/grpo-rl-training"]
            Skill2["06-post-training/miles"]
            Skill3["06-post-training/openrlhf"]
            
            SkillsField --> Skill1
            SkillsField --> Skill2
            SkillsField --> Skill3
        end
        
        PluginsBlock -.contains.-> PluginObj
    end

    Root -.mapsTo.-> MarketplaceFile
    Metadata -.mapsTo.-> MetaBlock
    Owner -.mapsTo.-> OwnerBlock
    Plugins -.mapsTo.-> PluginsBlock
```

**Mapping Logic**: Each string in the `skills` array is a relative path from the repository root to a skill directory. Claude Code resolves these paths, downloads the skill directory contents (`SKILL.md`, `references/`, scripts, etc.), and installs them to `~/.claude/skills/<skill-name>/`.

Sources: [.claude-plugin/marketplace.json:1-256]()

### Marketplace.json Field Specification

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
  "plugins": [
    {
      "name": "post-training",
      "description": "RLHF and preference alignment including TRL, GRPO, OpenRLHF...",
      "source": "./",
      "strict": false,
      "skills": [
        "./06-post-training/grpo-rl-training",
        "./06-post-training/miles",
        "./06-post-training/openrlhf",
        "./06-post-training/simpo",
        "./06-post-training/slime",
        "./06-post-training/torchforge",
        "./06-post-training/trl-fine-tuning",
        "./06-post-training/verl"
      ]
    }
  ]
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | Marketplace identifier (must be `ai-research-skills`) |
| `owner.name` | Yes | Marketplace owner display name |
| `owner.email` | Yes | Contact email for marketplace maintainer |
| `metadata.description` | Yes | High-level description of all skills in marketplace |
| `metadata.version` | Yes | Marketplace version (semantic versioning) |
| `plugins[].name` | Yes | Plugin identifier used in `/plugin install <name>` |
| `plugins[].description` | Yes | Category description including use cases |
| `plugins[].source` | Yes | Base path for skill resolution (always `"./"`) |
| `plugins[].strict` | Yes | Validation mode (always `false` for flexibility) |
| `plugins[].skills` | Yes | Array of relative paths to skill directories |

Sources: [.claude-plugin/marketplace.json:1-11](), [.claude-plugin/marketplace.json:69-84]()

---

## Installation Flow

### Adding the Marketplace

Before installing individual categories, users must register the AI Research Skills marketplace with Claude Code.

**Command**:
```bash
/plugin marketplace add orchestra-research/AI-research-SKILLs
```

**What Happens**:
1. Claude Code fetches `.claude-plugin/marketplace.json` from the GitHub repository
2. Parses the JSON structure and registers the marketplace with name `ai-research-skills`
3. Makes all 20 category plugins available for installation
4. Stores marketplace metadata in Claude Code's configuration

Sources: [README.md:116-117]()

### Installing Categories

After the marketplace is registered, users can install any of the 20 category plugins.

**Command Syntax**:
```bash
/plugin install <category-name>@ai-research-skills
```

**Examples**:
```bash
# Install all 8 post-training skills (TRL, GRPO, OpenRLHF, SimPO, verl, slime, miles, torchforge)
/plugin install post-training@ai-research-skills

# Install all 4 fine-tuning skills (Axolotl, LLaMA-Factory, PEFT, Unsloth)
/plugin install fine-tuning@ai-research-skills

# Install all 4 inference-serving skills (vLLM, TensorRT-LLM, llama.cpp, SGLang)
/plugin install inference-serving@ai-research-skills

# Install distributed training skills
/plugin install distributed-training@ai-research-skills
```

Sources: [README.md:119-124]()

### Installation Flow Diagram

```mermaid
sequenceDiagram
    participant User as "UserCommand"
    participant ClaudeCLI as "ClaudeCodeCLI"
    participant GitHub as "GitHubRepository"
    participant LocalFS as "LocalFileSystem"
    
    User->>ClaudeCLI: "/plugin install post-training@ai-research-skills"
    
    ClaudeCLI->>ClaudeCLI: "Lookup post-training in marketplace.json"
    
    ClaudeCLI->>ClaudeCLI: "Extract skills array"
    
    loop For each skill path
        ClaudeCLI->>GitHub: "Fetch skill directory"
        GitHub-->>ClaudeCLI: "Return SKILL.md and references/"
        
        ClaudeCLI->>LocalFS: "Create directory ~/.claude/skills/"
        ClaudeCLI->>LocalFS: "Write SKILL.md and references/*"
    end
    
    ClaudeCLI-->>User: "Installation complete confirmation"
```

**Step-by-Step Process**:

1. **Marketplace Lookup**: Claude Code searches the registered `ai-research-skills` marketplace for a plugin with `name: "post-training"` [.claude-plugin/marketplace.json:70-84]().

2. **Skill Path Resolution**: Extracts the `skills` array from the matched plugin, which contains relative paths to target skills [.claude-plugin/marketplace.json:75-83]().

3. **Download from GitHub**: For each path, Claude Code fetches the complete skill directory from the repository.

4. **Local Installation**: Writes each skill to `~/.claude/skills/<skill-name>/`, preserving the directory structure.

5. **Confirmation**: Displays success message with count of installed skills.

Sources: [.claude-plugin/marketplace.json:69-84](), [README.md:119-124]()

---

## File System Layout After Installation

### Directory Structure

After installing the `post-training` category, the file system layout under `~/.claude/skills/` matches the unpacked directory structure of the repository skills.

**Key Observations**:
- **Flat skill namespace**: Skills are installed with their original names (e.g., `grpo-rl-training`), not nested under category directories.
- **Complete skill contents**: Both `SKILL.md` and `references/` subdirectories are installed.
- **No duplication**: Each skill appears once, even if installed through multiple categories.

Sources: [.claude-plugin/marketplace.json:70-84]()

### Skill Discovery by Claude Code

Once installed, Claude Code automatically indexes skills in `~/.claude/skills/` and makes them available through contextual retrieval and progressive disclosure patterns.

Sources: [packages/ai-research-skills/src/agents.js:14-22]()

---

## Available Categories

The following table lists category plugins available through the Claude Code marketplace.

| Category | Plugin Name | Skill Count | Included Skills |
|----------|-------------|-------------|-----------------|
| Model Architecture | `model-architecture` | 5 | LitGPT, Mamba, NanoGPT, RWKV, TorchTitan |
| Tokenization | `tokenization` | 2 | HuggingFace Tokenizers, SentencePiece |
| Fine-Tuning | `fine-tuning` | 4 | Axolotl, LLaMA-Factory, PEFT, Unsloth |
| Mechanistic Interpretability | `mechanistic-interpretability` | 4 | TransformerLens, SAELens, NNSight, pyvene |
| Data Processing | `data-processing` | 2 | NeMo Curator, Ray Data |
| Post-Training | `post-training` | 8 | TRL, GRPO, OpenRLHF, SimPO, verl, slime, miles, torchforge |
| Safety & Alignment | `safety-alignment` | 4 | Constitutional AI, LlamaGuard, NeMo Guardrails, Prompt Guard |
| Distributed Training | `distributed-training` | 6 | DeepSpeed, PyTorch FSDP, Accelerate, Megatron-Core, Lightning, Ray Train |
| Infrastructure | `infrastructure` | 3 | Modal, Lambda Labs, SkyPilot |
| Optimization | `optimization` | 6 | Flash Attention, bitsandbytes, GPTQ, AWQ, HQQ, GGUF |
| Evaluation | `evaluation` | 3 | lm-evaluation-harness, BigCode, NeMo Evaluator |
| Inference & Serving | `inference-serving` | 4 | vLLM, TensorRT-LLM, llama.cpp, SGLang |
| MLOps | `mlops` | 3 | Weights & Biases, MLflow, TensorBoard |
| Agents | `agents` | 4 | LangChain, LlamaIndex, CrewAI, AutoGPT |
| RAG | `rag` | 5 | Chroma, FAISS, Pinecone, Qdrant, Sentence Transformers |
| Prompt Engineering | `prompt-engineering` | 4 | DSPy, Instructor, Guidance, Outlines |
| Observability | `observability` | 2 | LangSmith, Phoenix |
| Multimodal | `multimodal` | 7 | CLIP, Whisper, LLaVA, Stable Diffusion, SAM, BLIP-2, AudioCraft |
| Emerging Techniques | `emerging-techniques` | 6 | MoE Training, Model Merging, Long Context, Speculative Decoding, Distillation, Pruning |
| ML Paper Writing | `ml-paper-writing` | 1 | ML Paper Writing (LaTeX templates, citation verification) |

Sources: [.claude-plugin/marketplace.json:1-293](), [README.md:129-153]()

---

## Troubleshooting

### "Plugin not found" Error

**Symptom**: After running `/plugin install post-training@ai-research-skills`, Claude Code responds with "Plugin not found".

**Cause**: The marketplace has not been registered with Claude Code.

**Solution**:
```bash
# First, add the marketplace
/plugin marketplace add orchestra-research/AI-research-SKILLs

# Then install the plugin
/plugin install post-training@ai-research-skills
```

### Skills Not Loading in Claude Code

**Symptom**: Skills are installed but Claude Code doesn't use them in responses.

**Cause**: Claude Code may not have indexed the newly installed skills.

**Solution**:
1. Restart the Claude Code CLI.
2. Verify skills exist in `~/.claude/skills/`.
3. Check `SKILL.md` has valid YAML frontmatter.

Sources: [README.md:116-127]()

---

