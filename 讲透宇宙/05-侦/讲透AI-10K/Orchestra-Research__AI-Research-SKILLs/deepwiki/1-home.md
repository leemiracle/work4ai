<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · page 1 Home · fetched 2026-11-19 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/check-inventory.yml](.github/workflows/check-inventory.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [WELCOME.md](WELCOME.md)
- [demos/README.md](demos/README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/npm-package-plan.md](docs/npm-package-plan.md)
- [docs/tech-tree.svg](docs/tech-tree.svg)
- [packages/ai-research-skills/README.md](packages/ai-research-skills/README.md)
- [packages/ai-research-skills/package-lock.json](packages/ai-research-skills/package-lock.json)
- [packages/ai-research-skills/package.json](packages/ai-research-skills/package.json)
- [packages/ai-research-skills/src/agents.js](packages/ai-research-skills/src/agents.js)
- [packages/ai-research-skills/src/ascii.js](packages/ai-research-skills/src/ascii.js)
- [packages/ai-research-skills/src/installer.js](packages/ai-research-skills/src/installer.js)
- [packages/ai-research-skills/src/prompts.js](packages/ai-research-skills/src/prompts.js)
- [scripts/check-inventory.sh](scripts/check-inventory.sh)

</details>



## Purpose and Scope

This page provides a comprehensive technical overview of the AI Research Skills repository (`https://github.com/Orchestra-Research/AI-Research-SKILLs`), a library consisting of 98 expert-level documentation modules ("skills") organized across 23 categories [README.md:20-40, README.md:144-154]. It details the repository's mission, high-level architecture, distribution mechanisms via `@orchestra-research/ai-research-skills` [packages/ai-research-skills/package.json:2-3], multi-agent integration routines [packages/ai-research-skills/src/agents.js:14-95], and quality standards governing skill structure [CLAUDE.md:43-110].

---

## What is AI Research Skills?

The AI Research Skills repository provides structured documentation and orchestration tools enabling AI coding agents to autonomously conduct AI research across the full machine learning lifecycle—from initial literature surveys and hypothesis ideation to large-scale distributed training, optimization, evaluation, and academic paper writing [README.md:61-79, CLAUDE.md:5-10].

**Key Statistics**:
- **Total Skills**: 98 production-ready skills [README.md:20]
- **Categories**: 23 distinct lifecycle stages (`0-autoresearch-skill` through `22-agent-native-research-artifact`) [README.md:31-38, CLAUDE.md:17-40]
- **Supported Coding Agents**: 9 agents (`claude`, `cursor`, `codex`, `gemini`, `qwen`, `opencode`, `openclaw`, `agents`, `hermes`, `qoder`) [packages/ai-research-skills/src/agents.js:14-95]
- **Distribution Channels**: npm CLI (`npx @orchestra-research/ai-research-skills`), Claude Plugin Marketplace (`.claude-plugin/marketplace.json`), and GitHub Actions sync workflow (`sync-skills.yml`) [README.md:89-140, .github/workflows/sync-skills.yml:1-10]

Sources: [README.md:20-40](), [packages/ai-research-skills/package.json:2-49](), [packages/ai-research-skills/src/agents.js:14-95]()

---

## High-Level System Architecture

The AI Research Skills system operates across three tiers: the **Content Layer** (version-controlled markdown files and reference documentation), the **Distribution Layer** (npm CLI package and plugin marketplaces), and the **Consumption Layer** (local canonical storage and symbolic linking to coding agent runtimes).

### Architecture and Data Flow

```mermaid
graph TB
    subgraph ContentLayer["Content Layer (GitHub Repository)"]
        Repo["AI-Research-SKILLs"]
        Cats["23 Categories<br/>0-autoresearch-skill to 22-agent-native-research-artifact"]
        SkillMD["SKILL.md & references/"]
        Repo --> Cats
        Cats --> SkillMD
    end

    subgraph DistributionLayer["Distribution Layer"]
        NPM["npm Package<br/>packages/ai-research-skills/bin/cli.js"]
        MarketplaceJSON[".claude-plugin/marketplace.json"]
        SyncWorkflow[".github/workflows/sync-skills.yml"]
        
        SkillMD --> NPM
        SkillMD --> MarketplaceJSON
        SkillMD --> SyncWorkflow
    end

    subgraph ConsumptionLayer["Consumption Layer"]
        CanonicalStore["Canonical Storage<br/>~/.orchestra/skills/"]
        AgentSymlinks["Agent Symlinks<br/>~/.claude/skills/<br/>~/.cursor/skills/"]
        OrchestraAPI["Orchestra API & Supabase<br/>research-skills/orchestra/"]
        
        NPM -->|"installer.js:downloadSkills()"| CanonicalStore
        CanonicalStore -->|"installer.js:createSymlinks()"| AgentSymlinks
        MarketplaceJSON -->|"Claude Marketplace"| AgentSymlinks
        SyncWorkflow -->|"ZIP & Base64 Payload"| OrchestraAPI
    end

    Sources: [.github/workflows/sync-skills.yml:1-164](), [packages/ai-research-skills/bin/cli.js:1-8](), [packages/ai-research-skills/src/installer.js:62-170]()
```

Sources: [.github/workflows/sync-skills.yml:1-164](), [packages/ai-research-skills/bin/cli.js:1-8](), [packages/ai-research-skills/src/installer.js:62-170]()

---

## Distribution and Execution Pipelines

Skills are distributed via three parallel mechanisms designed for humans, agent runtimes, and web platforms:

### 1. npm CLI Package (`@orchestra-research/ai-research-skills`)
Implemented in Node.js (`packages/ai-research-skills`), the CLI package provides an interactive installer powered by `inquirer` [packages/ai-research-skills/package.json:44-48, packages/ai-research-skills/src/prompts.js:1-115]. 
- **Agent Detection**: `detectAgents()` probes configuration directories defined in `SUPPORTED_AGENTS` within `packages/ai-research-skills/src/agents.js` [packages/ai-research-skills/src/agents.js:14-119].
- **Canonical Installation**: `downloadSkills()` clones the repository to a temporary directory (`~/.orchestra/.temp-clone`) and populates `~/.orchestra/skills/` [packages/ai-research-skills/src/installer.js:62-127].
- **Symlink Generation**: `createSymlinks()` links canonical skills into agent skill directories (`skillsPath`), falling back to recursive directory copy (`cpSync`) on Windows systems lacking developer symlink permissions [packages/ai-research-skills/src/installer.js:132-170].

### 2. Claude Plugin Marketplace (`.claude-plugin/marketplace.json`)
Registers 23 category-based plugins for native Claude Code discovery [/.claude-plugin/marketplace.json:1-172]. Each plugin entry groups related skill directories (e.g., `./06-post-training/grpo-rl-training`), enabling direct installation via `/plugin install` [README.md:126-140, .claude-plugin/marketplace.json:70-84].

### 3. Orchestra Marketplace Sync (`sync-skills.yml`)
An automated GitHub Actions workflow [:.github/workflows/sync-skills.yml:1-164] triggered on pushes to `main`:
- Detects modified skill folders using `git diff` [:.github/workflows/sync-skills.yml:19-48].
- Compresses skill directories into ZIP archives while excluding build artifacts (`node_modules`, `__pycache__`, `.git`) [:.github/workflows/sync-skills.yml:113-131].
- Enforces a strict 200-file guardrail per skill archive [:.github/workflows/sync-skills.yml:143-150].
- Extracts frontmatter metadata (`name`, `author`) to classify contributions into official Orchestra modules or community modules before syncing to Supabase storage [:.github/workflows/sync-skills.yml:90-109, .github/workflows/sync-skills.yml:163-164].

### Code Entity to System Architecture Mapping

```mermaid
graph LR
    subgraph NaturalLanguage["System Components"]
        CLIInstaller["Interactive CLI Installer"]
        AgentProbe["Agent Detection System"]
        SyncPipeline["GitHub Actions Sync Pipeline"]
    end

    subgraph CodeSpace["Code Entities"]
        BinCLI["bin/cli.js"]
        SrcIndex["src/index.js"]
        InstallerJS["src/installer.js:downloadSkills()"]
        AgentsJS["src/agents.js:detectAgents()"]
        SyncYml[".github/workflows/sync-skills.yml"]
    end

    CLIInstaller --> BinCLI
    CLIInstaller --> SrcIndex
    CLIInstaller --> InstallerJS
    AgentProbe --> AgentsJS
    SyncPipeline --> SyncYml

    Sources: [.github/workflows/sync-skills.yml:1-25](), [packages/ai-research-skills/bin/cli.js:1-8](), [packages/ai-research-skills/src/agents.js:101-119](), [packages/ai-research-skills/src/installer.js:62-127]()
```

Sources: [.github/workflows/sync-skills.yml:1-25](), [packages/ai-research-skills/bin/cli.js:1-8](), [packages/ai-research-skills/src/agents.js:101-119](), [packages/ai-research-skills/src/installer.js:62-127]()

---

## Skills Library Organization

The 98 skills are structured into 23 categories representing sequential phases of machine learning research and engineering [README.md:24-40, README.md:144-154]:

| Category ID / Name | Skill Count | Key Frameworks / Topics |
|-------------------|-------------|-------------------------|
| `0-autoresearch-skill` | 1 | Autonomous research orchestration, two-loop architecture [README.md:148, CLAUDE.md:17] |
| `01-model-architecture` | 6 | LitGPT, Mamba, TorchTitan, Megatron, NanoGPT [packages/ai-research-skills/src/prompts.js:9] |
| `02-tokenization` | 2 | HuggingFace Tokenizers, SentencePiece [packages/ai-research-skills/src/prompts.js:10] |
| `03-fine-tuning` | 5 | Axolotl, Unsloth, Torchtune, PEFT, LLaMA-Factory [packages/ai-research-skills/src/prompts.js:11] |
| `04-mechanistic-interpretability` | 4 | TransformerLens, SAELens, NNSight, Pyvene [packages/ai-research-skills/src/prompts.js:12] |
| `05-data-processing` | 2 | NeMo Curator, Ray Data [packages/ai-research-skills/src/prompts.js:13] |
| `06-post-training` | 8 | GRPO, verl, slime, miles, torchforge, TRL, OpenRLHF, SimPO [packages/ai-research-skills/src/prompts.js:14] |
| `07-safety-alignment` | 4 | Constitutional AI, LlamaGuard, NeMo Guardrails, Prompt Guard [packages/ai-research-skills/src/prompts.js:15] |
| `08-distributed-training` | 6 | DeepSpeed, FSDP, Megatron-Core, Accelerate, Ray Train [packages/ai-research-skills/src/prompts.js:16] |
| `09-infrastructure` | 3 | Modal, SkyPilot, Lambda Labs [packages/ai-research-skills/src/prompts.js:17] |
| `10-optimization` | 6 | Flash Attention, GPTQ, AWQ, bitsandbytes, GGUF, HQQ [packages/ai-research-skills/src/prompts.js:18] |
| `11-evaluation` | 3 | lm-evaluation-harness, Inspect AI, NeMo Evaluator [packages/ai-research-skills/src/prompts.js:19] |
| `12-inference-serving` | 4 | vLLM, TensorRT-LLM, SGLang, llama.cpp [packages/ai-research-skills/src/prompts.js:20] |
| `13-mlops` | 3 | Weights & Biases, MLflow, TensorBoard [packages/ai-research-skills/src/prompts.js:21] |
| `14-agents` | 4 | LangChain, LlamaIndex, Smolagents, CrewAI [packages/ai-research-skills/src/prompts.js:22] |
| `15-rag` | 5 | Chroma, FAISS, Pinecone, Milvus, Qdrant [packages/ai-research-skills/src/prompts.js:23] |
| `16-prompt-engineering` | 4 | DSPy, Instructor, Outlines, Guidance [packages/ai-research-skills/src/prompts.js:24] |
| `17-observability` | 2 | LangSmith, Phoenix [packages/ai-research-skills/src/prompts.js:25] |
| `18-multimodal` | 7 | CLIP, Whisper, LLaVA, Qwen2-VL, Stable Diffusion, SAM [packages/ai-research-skills/src/prompts.js:26] |
| `19-emerging-techniques` | 6 | MoE, Model Merging, Speculative Decoding, Distillation, Pruning [packages/ai-research-skills/src/prompts.js:27] |
| `20-ml-paper-writing` | 1 | Academic writing, LaTeX templates (NeurIPS, ICML), Plotting [packages/ai-research-skills/src/prompts.js:28] |
| `21-research-ideation` | 2 | Research Brainstorming, Creative Thinking [packages/ai-research-skills/src/prompts.js:29] |
| `22-agent-native-research-artifact` | 3 | ARA Compiler, Research Manager, Rigor Reviewer [packages/ai-research-skills/src/prompts.js:30] |

Sources: [README.md:24-40](), [packages/ai-research-skills/src/prompts.js:7-31](), [CLAUDE.md:13-40]()

---

## Quick Navigation to Other Sections

- **User Guide**: Installation procedures (`npx @orchestra-research/ai-research-skills`, Claude plugin, manual setup), agent workflows, and demo galleries [README.md:84-142, demos/README.md:1-73].
- **System Architecture**: Detailed breakdown of canonical storage (`~/.orchestra/skills/`), multi-agent symlinking, and synchronization pipelines [packages/ai-research-skills/README.md:103-138, .github/workflows/sync-skills.yml:1-164].
- **CLI Tool Reference**: Complete reference for `packages/ai-research-skills/bin/cli.js` commands (`install`, `list`, `update`, `remove`, `detect`) and state lock files [packages/ai-research-skills/package.json:6-8, packages/ai-research-skills/README.md:31-69].
- **Skills Library**: Comprehensive documentation on all 98 skills across post-training, inference, distributed training, mechanistic interpretability, and agent-native research artifacts [CLAUDE.md:17-40].
- **Contributing**: Guidelines for authoring new skills, YAML frontmatter specifications, and quality standards (200-500 line limits, progressive disclosure) [CLAUDE.md:58-110].

Sources: [README.md:84-142](), [packages/ai-research-skills/README.md:31-69](), [CLAUDE.md:58-110]()

---

