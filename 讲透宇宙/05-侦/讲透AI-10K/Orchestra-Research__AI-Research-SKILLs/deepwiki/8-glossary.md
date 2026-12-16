<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/check-inventory.yml](.github/workflows/check-inventory.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [0-autoresearch-skill/SKILL.md](0-autoresearch-skill/SKILL.md)
- [0-autoresearch-skill/references/agent-continuity.md](0-autoresearch-skill/references/agent-continuity.md)
- [0-autoresearch-skill/references/progress-reporting.md](0-autoresearch-skill/references/progress-reporting.md)
- [0-autoresearch-skill/references/skill-routing.md](0-autoresearch-skill/references/skill-routing.md)
- [0-autoresearch-skill/templates/findings.md](0-autoresearch-skill/templates/findings.md)
- [0-autoresearch-skill/templates/progress-presentation.html](0-autoresearch-skill/templates/progress-presentation.html)
- [0-autoresearch-skill/templates/research-log.md](0-autoresearch-skill/templates/research-log.md)
- [0-autoresearch-skill/templates/research-state.yaml](0-autoresearch-skill/templates/research-state.yaml)
- [03-fine-tuning/unsloth/SKILL.md](03-fine-tuning/unsloth/SKILL.md)
- [05-data-processing/nemo-curator/SKILL.md](05-data-processing/nemo-curator/SKILL.md)
- [05-data-processing/ray-data/SKILL.md](05-data-processing/ray-data/SKILL.md)
- [06-post-training/grpo-rl-training/SKILL.md](06-post-training/grpo-rl-training/SKILL.md)
- [08-distributed-training/deepspeed/SKILL.md](08-distributed-training/deepspeed/SKILL.md)
- [08-distributed-training/ray-train/SKILL.md](08-distributed-training/ray-train/SKILL.md)
- [22-agent-native-research-artifact/compiler/SKILL.md](22-agent-native-research-artifact/compiler/SKILL.md)
- [22-agent-native-research-artifact/compiler/references/ara-schema.md](22-agent-native-research-artifact/compiler/references/ara-schema.md)
- [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md](22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md)
- [22-agent-native-research-artifact/compiler/references/validation-checklist.md](22-agent-native-research-artifact/compiler/references/validation-checklist.md)
- [22-agent-native-research-artifact/research-manager/SKILL.md](22-agent-native-research-artifact/research-manager/SKILL.md)
- [22-agent-native-research-artifact/research-manager/references/event-taxonomy.md](22-agent-native-research-artifact/research-manager/references/event-taxonomy.md)
- [22-agent-native-research-artifact/research-manager/references/provenance-tags.md](22-agent-native-research-artifact/research-manager/references/provenance-tags.md)
- [22-agent-native-research-artifact/research-manager/references/session-protocol.md](22-agent-native-research-artifact/research-manager/references/session-protocol.md)
- [22-agent-native-research-artifact/rigor-reviewer/SKILL.md](22-agent-native-research-artifact/rigor-reviewer/SKILL.md)
- [22-agent-native-research-artifact/rigor-reviewer/references/review-dimensions.md](22-agent-native-research-artifact/rigor-reviewer/references/review-dimensions.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [WELCOME.md](WELCOME.md)
- [demos/README.md](demos/README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/npm-package-plan.md](docs/npm-package-plan.md)
- [packages/ai-research-skills/README.md](packages/ai-research-skills/README.md)
- [packages/ai-research-skills/package-lock.json](packages/ai-research-skills/package-lock.json)
- [packages/ai-research-skills/package.json](packages/ai-research-skills/package.json)
- [packages/ai-research-skills/src/agents.js](packages/ai-research-skills/src/agents.js)
- [packages/ai-research-skills/src/ascii.js](packages/ai-research-skills/src/ascii.js)
- [packages/ai-research-skills/src/installer.js](packages/ai-research-skills/src/installer.js)
- [packages/ai-research-skills/src/prompts.js](packages/ai-research-skills/src/prompts.js)
- [scripts/check-inventory.sh](scripts/check-inventory.sh)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the AI Research Skills repository. It aims to provide a clear understanding of the terminology for developers, contributors, and users, often with pointers to relevant code or documentation.

## Core Concepts

### SKILL.md
The primary markdown file for each skill, located at `skill-name/SKILL.md` [CLAUDE.md:46-46](). It contains the main guidance for an AI agent, typically 200-500 lines long, and includes YAML frontmatter with metadata like `name`, `description`, `version`, `author`, `license`, `tags`, and optional `dependencies` [CLAUDE.md:60-74](). The `SKILL.md` acts as an overview, with detailed information progressively disclosed in `references/` files [CLAUDE.md:92-92]().

### Progressive Disclosure
A design pattern where essential information is presented first in `SKILL.md`, and more detailed or advanced content is placed in separate, linked files within the `references/` directory [CLAUDE.md:92-92](). This prevents `SKILL.md` from becoming too long (critical for performance, ideally under 500 lines [CLAUDE.md:91-91]()) and allows agents to quickly grasp the core functionality before diving into specifics. Nested references (e.g., `SKILL.md` -> `ref1.md` -> `ref2.md`) are not permitted [CLAUDE.md:108-108]().

### Canonical Storage
The central location where all AI Research Skills are stored on a user's system. By default, this is `~/.orchestra/skills/` [packages/ai-research-skills/src/installer.js:9-9](). When skills are installed globally, they are downloaded to this directory once, and then symlinks are created from agent-specific skill directories to these canonical copies [packages/ai-research-skills/README.md:106-108](). This approach eliminates duplication and simplifies updates.

### Orchestra Marketplace
A platform where AI Research Skills are distributed and made available. Skills are synced to this marketplace via a GitHub Actions workflow (`sync-skills.yml`) [README.md:130-130](). This process involves detecting changed skill folders, zipping skill contents, and uploading them with metadata extracted from the `SKILL.md` frontmatter [sync-skills.yml:19-164](). The marketplace enforces guardrails such as a file count limit per zip to ensure performance [sync-skills.yml:140-150]().

## Autonomous Research Concepts

### Two-Loop Architecture
The core operational model for the `0-autoresearch-skill` [0-autoresearch-skill/SKILL.md:60-60](). It consists of an "inner loop" for rapid, constrained experiment iterations with clear optimization targets, and an "outer loop" for periodic reflection, synthesis of results, pattern identification, and steering the overall research direction [0-autoresearch-skill/SKILL.md:68-75](). This architecture allows for both efficient execution and strategic guidance in autonomous research.

Title: "Two-Loop Architecture"
```mermaid
graph TD
    A[BOOTSTRAP] --> B{Initial Hypotheses};
    B --> C[INNER LOOP];
    C -- "Run Experiment" --> D[Measure & Record];
    D -- "Learn & Next" --> C;
    C -- "Enough Results / Stalled Progress" --> E[OUTER LOOP];
    E -- "Review Results" --> F[Find Patterns];
    F --> G[Update findings.md];
    G --> H{New Hypotheses / Direction};
    H --> C;
    E -- "Research Concluded" --> I[FINALIZE];
    I --> J[Write Paper / Archive];
```
Sources: [0-autoresearch-skill/SKILL.md:60-79]()

### `research-state.yaml`
A central YAML file used by the `autoresearch` skill to track the state of an autonomous research project [0-autoresearch-skill/SKILL.md:39-39](). It helps maintain continuity across agent operations and ensures that the agent can resume work from where it left off.

### Agent-Native Research Artifacts (ARA)
A toolchain designed to manage and validate research artifacts produced by AI agents. This includes skills like `ara-compiler`, `ara-research-manager`, and `ara-rigor-reviewer` [packages/ai-research-skills/src/prompts.js:30-30](). ARA aims to ensure rigor, provenance, and reproducibility in AI-driven research.

#### ARA Schema
A defined structure or format for research artifacts, ensuring consistency and machine-readability. This schema is crucial for the `ara-compiler` skill to validate and compile research outputs.

#### Provenance Tags
Metadata tags attached to research artifacts to track their origin, creation process, and modifications. These tags are essential for maintaining a clear audit trail and ensuring the trustworthiness of AI-generated research. The `ara-research-manager` skill is responsible for post-task provenance recording.

#### Seal Levels
A concept within ARA for indicating the level of rigor and validation applied to a research artifact. Higher seal levels imply greater confidence in the artifact's correctness and reproducibility. The `ara-rigor-reviewer` skill performs "Seal Level 2 epistemic review" [CLAUDE.md:39-39]().

## Machine Learning Concepts

### ZeRO (Zero Redundancy Optimizer)
A memory optimization technique for large-scale distributed deep learning, primarily associated with DeepSpeed. It reduces memory consumption by partitioning model states (optimizer states, gradients, and parameters) across data-parallel processes. The `deepspeed` skill provides guidance on its use [packages/ai-research-skills/src/prompts.js:16-16]().

### LoRA/QLoRA
**LoRA (Low-Rank Adaptation)** is a parameter-efficient fine-tuning (PEFT) technique that significantly reduces the number of trainable parameters by injecting small, low-rank matrices into the transformer architecture.
**QLoRA (Quantized LoRA)** extends LoRA by quantizing the base model to 4-bit precision, further reducing memory footprint while maintaining performance.
These techniques are covered by fine-tuning skills like `peft` and `unsloth` [CLAUDE.md:20-20]().

### GRPO (Generalized Reinforcement Learning with Policy Optimization)
A post-training skill for reinforcement learning with policy optimization [packages/ai-research-skills/src/prompts.js:38-38](). It is part of the `06-post-training` category, which focuses on RLHF/DPO/GRPO techniques for aligning models with human preferences [CLAUDE.md:23-23]().

### FSDP2 (Fully Sharded Data Parallel)
A distributed training strategy in PyTorch that shards model parameters, gradients, and optimizer states across GPUs, enabling the training of very large models that would otherwise not fit into a single GPU's memory. The `pytorch-fsdp2` skill provides guidance on its implementation [packages/ai-research-skills/src/prompts.js:16-16]().

### VLA (Vision-Language-Action)
Refers to models or systems that integrate vision, language, and action capabilities, often in the context of robotics or embodied AI. Skills like `Cosmos Policy`, `OpenVLA-OFT`, and `OpenPI` fall under the `18-multimodal` category and are related to VLA [CLAUDE.md:35-35]().

## System Operations

### Inventory Drift
A state where the actual set of skills in the repository or deployed to a marketplace deviates from an expected or recorded inventory. This can occur due to manual changes, failed syncs, or inconsistencies. The `check-inventory.sh` script and `check-inventory.yml` GitHub Action are designed to detect and prevent inventory drift.

### `npx @orchestra-research/ai-research-skills`
The primary command-line interface (CLI) tool for interacting with the AI Research Skills library [packages/ai-research-skills/package.json:7-8](). It provides an interactive installer, and commands for listing, updating, and uninstalling skills [packages/ai-research-skills/README.md:89-90](). This CLI can perform both global and local installations [packages/ai-research-skills/README.md:103-104]().

Title: "CLI Tool Interaction Flow"
```mermaid
graph TD
    A[User/Agent] -- "npx @orchestra-research/ai-research-skills" --> B(bin/cli.js);
    B -- "showWelcome()" --> C{Welcome Screen};
    C -- "askMainMenuAction()" --> D{Main Menu Prompt};
    D -- "Action: install" --> E{Installation Flow};
    D -- "Action: list" --> F{List Skills};
    D -- "Action: update" --> G{Update Skills};
    D -- "Action: uninstall" --> H{Uninstall Skills};
    E -- "detectAgents()" --> I{Agent Detection};
    I -- "downloadSkills()" --> J{Download to ~/.orchestra/skills/};
    J -- "createSymlinks() OR copyDirectoryContents()" --> K{Link/Copy to Agent Skills Dir};
    K -- "writeLock()" --> L{Update .lock.json};
    L -- "showSuccess()" --> M{Success Screen};

    subgraph "packages/ai-research-skills/src"
        B --> src_index_js[index.js];
        src_index_js --> src_cli_js[bin/cli.js];
        src_index_js --> src_installer_js[installer.js];
        src_index_js --> src_agents_js[agents.js];
        src_index_js --> src_prompts_js[prompts.js];
        src_index_js --> src_ascii_js[ascii.js];
    end

    src_ascii_js -- "showWelcome()" --> C;
    src_prompts_js -- "askMainMenuAction()" --> D;
    src_agents_js -- "detectAgents()" --> I;
    src_installer_js -- "downloadSkills()" --> J;
    src_installer_js -- "createSymlinks()" --> K;
    src_installer_js -- "copyDirectoryContents()" --> K;
    src_installer_js -- "writeLock()" --> L;
    src_ascii_js -- "showSuccess()" --> M;
```
Sources: [packages/ai-research-skills/package.json:7-8](), [packages/ai-research-skills/src/ascii.js:18-30](), [packages/ai-research-skills/src/prompts.js:110-125](), [packages/ai-research-skills/src/agents.js:97-119](), [packages/ai-research-skills/src/installer.js:62-127](), [packages/ai-research-skills/src/installer.js:132-170](), [packages/ai-research-skills/src/installer.js:16-22](), [packages/ai-research-skills/src/installer.js:55-57](), [packages/ai-research-skills/src/ascii.js:69-101]()

### `SUPPORTED_AGENTS`
An array defined in `packages/ai-research-skills/src/agents.js` that lists all AI coding agents the system supports [packages/ai-research-skills/src/agents.js:14-95](). Each entry includes details like `id`, `name`, `configDir`, `skillsDir`, and their local counterparts. This array is used by the `detectAgents` and `buildLocalAgentTargets` functions to find and configure skill installation paths for various agents [packages/ai-research-skills/src/agents.js:97-119](), [packages/ai-research-skills/src/agents.js:127-135]().

Title: "Agent Detection and Skill Installation"
```mermaid
graph TD
    A[User/Agent Initiates Install] --> B{detectAgents()};
    B -- "Reads SUPPORTED_AGENTS" --> C[packages/ai-research-skills/src/agents.js];
    C -- "Checks homedir() for configDir" --> D{Filesystem};
    D -- "Returns detected agents" --> B;
    B --> E{Installer Logic};
    E -- "For each detected agent" --> F{Determine skillsPath};
    F -- "Global Install" --> G[~/.orchestra/skills/];
    F -- "Local Install (--local)" --> H[project-root/.agent/skills/];
    G -- "symlinkSync()" --> I[Agent's skills directory];
    H -- "cpSync()" --> I;
    I -- "Agent discovers skills" --> J[AI Coding Agent];
```
Sources: [packages/ai-research-skills/src/agents.js:14-95](), [packages/ai-research-skills/src/agents.js:97-119](), [packages/ai-research-skills/src/agents.js:127-135](), [packages/ai-research-skills/src/installer.js:132-170](), [packages/ai-research-skills/src/installer.js:16-22]()

### Inventory Drift
A discrepancy between the expected and actual state of skills, often detected by automated checks. The `check-inventory.sh` script and `.github/workflows/check-inventory.yml` are used to guard against this.

### `marketplace.json`
A configuration file (`.claude-plugin/marketplace.json`) that defines how skills are exposed to the Claude Code marketplace [marketplace.json:1-10](). It lists categories and the individual skills within them, allowing Claude Code to discover and install them natively [marketplace.json:11-294]().