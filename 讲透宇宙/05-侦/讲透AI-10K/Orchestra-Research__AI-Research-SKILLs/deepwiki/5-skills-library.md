<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · page 5 Skills Library · fetched 2026-11-19 -->

# Skills Library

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
- [packages/ai-research-skills/README.md](packages/ai-research-skills/README.md)
- [packages/ai-research-skills/package-lock.json](packages/ai-research-skills/package-lock.json)
- [packages/ai-research-skills/package.json](packages/ai-research-skills/package.json)
- [packages/ai-research-skills/src/agents.js](packages/ai-research-skills/src/agents.js)
- [packages/ai-research-skills/src/ascii.js](packages/ai-research-skills/src/ascii.js)
- [packages/ai-research-skills/src/installer.js](packages/ai-research-skills/src/installer.js)
- [packages/ai-research-skills/src/prompts.js](packages/ai-research-skills/src/prompts.js)
- [scripts/check-inventory.sh](scripts/check-inventory.sh)

</details>



This page serves as a comprehensive guide to the AI Research Skills Library, detailing the organization, categories, and key features of the skills available. The library provides a collection of expert-level guidance and tools designed to empower AI agents in autonomously conducting AI research across the entire lifecycle.

The skills are organized into numbered categories, reflecting the progression of the AI research workflow from foundational concepts to deployment and documentation. This page offers a high-level overview, with detailed information available in its child pages.

For installation instructions, refer to [Installation](#2.1). For guidelines on contributing new skills, see [Contributing](#6). Detailed information on the structure and format of individual skills can be found in [Skills Structure and Format](#3.2).

---

## Library Overview

The AI Research Skills Library comprises **98 skills** distributed across **23 categories**. These categories are numbered sequentially (0-22) to represent the stages of the AI research lifecycle, from foundational elements to deployment and autonomous research orchestration.

### Skills by Lifecycle Stage

```mermaid
graph LR
    Autoresearch["Autoresearch<br/>(Category 0)<br/>1 skill"]
    Foundation["Foundation Stage<br/>(Categories 01-05)<br/>19 skills"]
    Training["Training & Alignment Stage<br/>(Categories 06-08)<br/>18 skills"]
    Deployment["Deployment & Optimization Stage<br/>(Categories 09-12)<br/>16 skills"]
    Applications["Applications & Advanced Techniques<br/>(Categories 13-19)<br/>37 skills"]
    Documentation["Documentation & Ideation<br/>(Categories 20-22)<br/>6 skills"]
    
    Autoresearch --> Foundation
    Foundation --> Training
    Training --> Deployment
    Deployment --> Applications
    Applications --> Documentation
```

Sources: [README.md:20-42](), [README.md:146-153](), [.claude-plugin/marketplace.json:11-255](), [packages/ai-research-skills/src/prompts.js:7-30]()

---

## Category Organization

Skills are organized into categories using a numbering scheme that reflects the AI research workflow. Each category contains one or more related skills addressing a specific stage of the ML lifecycle.

### Category Numbering System

| Prefix | Stage | Categories | Purpose |
|--------|-------|------------|---------|
| `0` | Autoresearch | Autoresearch | Orchestrates the entire research workflow |
| `01-05` | Foundation | Model Architecture, Tokenization, Fine-Tuning, Mechanistic Interpretability, Data Processing | Core building blocks and initial model development |
| `06-08` | Training & Alignment | Post-Training, Safety & Alignment, Distributed Training | Advanced training, alignment, and scaling |
| `09-12` | Deployment & Optimization | Infrastructure, Optimization, Evaluation, Inference Serving | Production deployment, performance tuning, and validation |
| `13-19` | Applications & Advanced Techniques | MLOps, Agents, RAG, Prompt Engineering, Observability, Multimodal, Emerging Techniques | Building intelligent systems and exploring new methods |
| `20-22` | Documentation & Ideation | ML Paper Writing, Research Ideation, Agent-Native Research Artifact | Publishing research, generating new ideas, and managing research artifacts |

For a detailed explanation of how skills are organized, see [Skills Organization](#5.1).

Sources: [README.md:146-153](), [CLAUDE.md:17-39](), [.claude-plugin/marketplace.json:11-255](), [packages/ai-research-skills/src/prompts.js:7-30]()

---

## All 23 Categories

The following table provides a complete reference of all categories, their skill counts, and example skills. For detailed descriptions of each category's purpose, see [Category Guide](#5.2).

| # | Category | Skills | Key Skills |
|---|----------|--------|-----------|
| 0 | Autoresearch | 1 | Autonomous research orchestration |
| 01 | Model Architecture | 5 | LitGPT, Mamba, TorchTitan, NanoGPT, RWKV |
| 02 | Tokenization | 2 | HuggingFace Tokenizers, SentencePiece |
| 03 | Fine-Tuning | 4 | Axolotl, Unsloth, PEFT, LLaMA-Factory |
| 04 | Mechanistic Interpretability | 4 | TransformerLens, SAELens, pyvene, nnsight |
| 05 | Data Processing | 2 | NeMo Curator, Ray Data |
| 06 | Post-Training | 8 | VERL, GRPO, TRL, OpenRLHF, SimPO, SLIME, MILES, Torchforge |
| 07 | Safety & Alignment | 4 | NeMo Guardrails, LlamaGuard, Constitutional AI, Prompt Guard |
| 08 | Distributed Training | 6 | DeepSpeed, FSDP2, Accelerate, Megatron-Core, Lightning, Ray Train |
| 09 | Infrastructure | 3 | Modal, SkyPilot, Lambda Labs |
| 10 | Optimization | 7 | Flash Attention, bitsandbytes, GPTQ, AWQ, HQQ, GGUF, ML Training Recipes |
| 11 | Evaluation | 3 | NeMo Evaluator, lm-evaluation-harness, BigCode |
| 12 | Inference & Serving | 4 | vLLM, TensorRT-LLM, SGLang, llama.cpp |
| 13 | MLOps | 4 | Weights & Biases, MLflow, TensorBoard, SwanLab |
| 14 | Agents | 5 | LangChain, LlamaIndex, CrewAI, AutoGPT, A-Evolve |
| 15 | RAG | 5 | Chroma, FAISS, Pinecone, Qdrant, Sentence Transformers |
| 16 | Prompt Engineering | 4 | DSPy, Instructor, Guidance, Outlines |
| 17 | Observability | 2 | LangSmith, Phoenix |
| 18 | Multimodal | 10 | CLIP, Whisper, LLaVA, Stable Diffusion, SAM, BLIP-2, AudioCraft, Cosmos Policy, OpenPI, OpenVLA-OFT |
| 19 | Emerging Techniques | 6 | MoE Training, Model Merging, Long Context, Speculative Decoding, Knowledge Distillation, Model Pruning |
| 20 | ML Paper Writing | 4 | ML Paper Writing, Systems Paper Writing, Academic Plotting, Conference Talks |
| 21 | Research Ideation | 2 | Research Brainstorming, Creative Thinking |
| 22 | Agent-Native Research Artifact | 3 | ARA Compiler, ARA Research Manager, ARA Rigor Reviewer |

**Note:** Skills marked with ⭐ in the child page [Featured Skills](#5.3) represent the critical path for AI researchers and receive the most comprehensive documentation.

Sources: [README.md:146-153](), [CLAUDE.md:17-39](), [.claude-plugin/marketplace.json:11-255](), [packages/ai-research-skills/src/prompts.js:7-30]()

---

## Skill Directory Structure

Every skill in the library follows a standardized directory structure to ensure consistency and ease of use across all AI coding agents.

### Standard Skill Layout

```mermaid
graph TB
    SkillRoot["skill-name/"]
    
    SkillMD["SKILL.md<br/>(200-600 lines)"]
    Frontmatter["YAML Frontmatter<br/>name, description, version<br/>author, license, tags, dependencies"]
    Body["Markdown Body<br/>When to use, Quick start<br/>Core concepts, Workflows<br/>Common issues, Links"]
    
    Refs["references/<br/>(300KB+ target)"]
    RefReadme["README.md<br/>(from official docs)"]
    RefAPI["api.md<br/>(API reference)"]
    RefTutorials["tutorials.md<br/>(step-by-step guides)"]
    RefIssues["issues.md<br/>(real GitHub issues & solutions)"]
    RefReleases["releases.md<br/>(version history)"]
    
    Scripts["scripts/<br/>(optional helper scripts)"]
    Templates["templates/<br/>(optional code templates)"]
    Examples["examples/<br/>(optional example implementations)"]
    Assets["assets/<br/>(optional images/media)"]
    
    SkillRoot --> SkillMD
    SkillRoot --> Refs
    SkillRoot --> Scripts
    SkillRoot --> Templates
    SkillRoot --> Examples
    SkillRoot --> Assets
    
    SkillMD --> Frontmatter
    SkillMD --> Body
    
    Refs --> RefReadme
    Refs --> RefAPI
    Refs --> RefTutorials
    Refs --> RefIssues
    Refs --> RefReleases
```

Sources: [CLAUDE.md:44-56]()

### YAML Frontmatter Structure

Every `SKILL.md` file begins with YAML frontmatter containing required fields. This metadata is crucial for skill discovery, classification, and integration with various agent platforms.

```yaml
---
name: serving-llms-with-vllm
description: "Provides guidance for high-throughput LLM inference with vLLM's PagedAttention. Use when serving models in production with latency/throughput requirements."
version: 1.2.0
author: Orchestra Research
license: MIT
tags: [Inference, Serving, vLLM, PagedAttention, Production]
dependencies: [vllm>=0.6.0, torch>=2.1.0]
---
```

**Field Specifications:**
- `name`: kebab-case, gerund form preferred (e.g., `grpo-rl-training`, `serving-llms`).
- `description`: Third-person, includes WHAT it does and WHEN to use it (maximum 1024 characters).
- `version`: Semantic versioning (MAJOR.MINOR.PATCH).
- `author`: "Orchestra Research" for official skills, or the contributor's name for community skills.
- `license`: Typically "MIT".
- `tags`: Title Case for words, UPPERCASE for acronyms (e.g., GRPO, TRL, RLHF).
- `dependencies`: Optional, package names with version constraints (e.g., `transformers>=4.47.0`).

For a complete specification of the YAML frontmatter, see [YAML Frontmatter Specification](#6.2.4).

Sources: [CLAUDE.md:58-78]()

### Progressive Disclosure Pattern

Skills implement a two-tier documentation structure to optimize for agent context windows while providing comprehensive information.

1.  **SKILL.md (200-600 lines)**: Serves as a navigation hub and quick reference.
    *   YAML frontmatter for metadata.
    *   "When to use this skill" guidance.
    *   Quick start examples.
    *   Core concepts and principles.
    *   Common workflows with checklists.
    *   Links to more detailed references (one level deep).

2.  **`references/` directory (300KB+ target)**: Contains deep documentation for advanced topics.
    *   `README.md` often sourced from official repository documentation.
    *   API reference documentation (`api.md`).
    *   Step-by-step tutorials (`tutorials.md`).
    *   Real GitHub issues with solutions (`issues.md`).
    *   Release history and breaking changes (`releases.md`).

This pattern prevents context window bloat for agents while ensuring access to comprehensive documentation when needed.

Sources: [CLAUDE.md:80-88]()

---

## Skill Organization Patterns

The repository employs two primary organizational patterns based on whether a category contains multiple skills or is itself a standalone skill.

### Pattern 1: Multi-Skill Category

Most categories (e.g., `01-model-architecture`, `06-post-training`) contain multiple skills, each residing in its own subdirectory within the category folder.

```mermaid
graph TD
    Category["06-post-training/"]
    SkillA["verl/"]
    SkillB["slime/"]
    SkillC["grpo-rl-training/"]
    SkillD["trl-fine-tuning/"]

    Category --> SkillA
    Category --> SkillB
    Category --> SkillC
    Category --> SkillD

    SkillA --> SKILL_MD_A["SKILL.md"]
    SkillA --> References_A["references/"]
    SkillB --> SKILL_MD_B["SKILL.md"]
    SkillB --> References_B["references/"]
    SkillC --> SKILL_MD_C["SKILL.md"]
    SkillC --> References_C["references/"]
    SkillD --> SKILL_MD_D["SKILL.md"]
    SkillD --> References_D["references/"]
```

Sources: [CLAUDE.md:23-24]()

### Pattern 2: Standalone Skill Category

Some categories, particularly those representing a single, broad skill (e.g., `0-autoresearch-skill`, `20-ml-paper-writing`), have the `SKILL.md` file directly within the category directory.

```mermaid
graph TD
    Category["20-ml-paper-writing/"]
    SKILL_MD["SKILL.md"]
    References["references/"]
    Templates["templates/"]

    Category --> SKILL_MD
    Category --> References
    Category --> Templates

    References --> README_Ref["README.md"]
    References --> NeurIPS_Ref["neurips_template.md"]
    Templates --> NeurIPS_Temp["neurips.tex"]
```

Sources: [CLAUDE.md:17](), [CLAUDE.md:37]()

---

## Quality Standards

Skills in the library adhere to rigorous quality standards, drawing from Anthropic's official best practices for Claude Code skills.

### Core Requirements

| Requirement | Standard | Validation Method |
|:------------|:---------|:------------------|
| YAML Frontmatter | All required fields present and correctly formatted | Automated parsing and schema validation |
| `SKILL.md` Size | 200-600 lines (max 600) | `wc -l SKILL.md` |
| Progressive Disclosure | References exactly one level deep; no nested references | Manual review, automated path checks |
| Code Blocks | All code snippets include language tags (e.g., ` ```python `) | `grep -A 1 '```'` |
| Workflows | Complex tasks include step-by-step checklists | Manual review |
| Documentation Size | `references/` directory contains 300KB+ of content | `du -sh references/` |
| Conciseness | Avoid over-explaining basics; assume agent intelligence | Manual review |

Sources: [CLAUDE.md:80-90]()

### Gold Standard Criteria

Skills achieving "gold standard" status (often marked with ⭐ in documentation) meet additional criteria:

*   **2-3 complete workflows** with step-by-step, copy-paste checklists.
*   **Comprehensive reference files** for advanced topics, one level deep from `SKILL.md`.
*   **Feedback loops** (validate → fix → repeat) for quality-critical operations.
*   **Consistent terminology** throughout all documentation.
*   **Concrete input/output examples** for all code snippets.
*   **Real GitHub issues** with solutions (when available).
*   **300KB+ documentation** from official sources within the `references/` directory.

An example of a gold standard skill can be found at [06-post-training/grpo-rl-training/SKILL.md]().

Sources: [CLAUDE.md:91-101]()

---

## Featured Skills by Use Case

The library highlights featured skills (marked with ⭐ in their respective child pages) that represent the critical path for AI researchers. These skills receive the most comprehensive documentation and are prioritized for updates. For a deep dive into these skills, see [Featured Skills](#5.3).

### Critical Path Workflow

```mermaid
graph LR
    Ideation["Research Ideation<br/>(Category 21)"]
    DataProc["Data Processing<br/>(Category 05)"]
    PostTrain["Post-Training & Alignment<br/>(Category 06)"]
    Eval["Evaluation & Benchmarking<br/>(Category 11)"]
    Inference["Inference & Serving<br/>(Category 12)"]
    PaperWrite["ML Paper Writing<br/>(Category 20)"]
    Autoresearch["Autoresearch Orchestration<br/>(Category 0)"]
    
    Ideation --> DataProc
    DataProc --> PostTrain
    PostTrain --> Eval
    Eval --> Inference
    Inference --> PaperWrite
    PaperWrite --> Autoresearch
    Autoresearch --> Ideation
```

This diagram illustrates a common research workflow, emphasizing the iterative nature of AI research orchestrated by the `Autoresearch` skill.

Sources: [README.md:63-68](), [packages/ai-research-skills/src/prompts.js:8-30]()

### Use Case to Skill Mapping

| Use Case | Recommended Skills | Category |
|:---------|:-------------------|:---------|
| Orchestrate autonomous research | `0-autoresearch-skill` | 0 Autoresearch |
| Fine-tune Llama 3 with custom data | Axolotl, Unsloth, PEFT | 03 Fine-Tuning |
| Align model with human feedback | VERL, GRPO, TRL | 06 Post-Training |
| Scale training to 100+ GPUs | DeepSpeed, FSDP2, Megatron-Core | 08 Distributed Training |
| Optimize inference latency | vLLM, TensorRT-LLM, Flash Attention | 10 Optimization, 12 Inference & Serving |
| Benchmark model on MMLU/GSM8K | NeMo Evaluator, lm-evaluation-harness | 11 Evaluation |
| Build RAG application | Chroma, FAISS, Sentence Transformers | 15 RAG |
| Implement content moderation | LlamaGuard, NeMo Guardrails, Constitutional AI | 07 Safety & Alignment |
| Write NeurIPS paper | ML Paper Writing, Academic Plotting | 20 ML Paper Writing |
| Generate new research ideas | Research Brainstorming, Creative Thinking | 21 Research Ideation |

Sources: [README.md:146-153](), [packages/ai-research-skills/src/prompts.js:8-30]()

---

## Skills Distribution Analysis

### Skills by Category (Descending Order)

```mermaid
graph LR
    Cat18["18 Multimodal<br/>10 skills"]
    Cat06["06 Post-Training<br/>8 skills"]
    Cat10["10 Optimization<br/>7 skills"]
    Cat08["08 Distributed Training<br/>6 skills"]
    Cat19["19 Emerging Techniques<br/>6 skills"]
    Cat01["01 Model Architecture<br/>5 skills"]
    Cat14["14 Agents<br/>5 skills"]
    Cat15["15 RAG<br/>5 skills"]
    
    Cat18 --> Cat06
    Cat06 --> Cat10
    Cat10 --> Cat08
    Cat08 --> Cat19
    Cat19 --> Cat01
    Cat01 --> Cat14
    Cat14 --> Cat15
```

**Largest Categories:**
*   **Multimodal (10 skills)**: Covers a broad spectrum including vision (CLIP, LLaVA, Stable Diffusion, SAM, BLIP-2, Cosmos Policy, OpenPI, OpenVLA-OFT), speech (Whisper), and audio (AudioCraft).
*   **Post-Training (8 skills)**: Reflects the complexity and variety of RLHF/DPO/GRPO workflows and frameworks (VERL, SLIME, MILES, Torchforge, TRL, OpenRLHF, SimPO, GRPO).
*   **Optimization (7 skills)**: Includes various quantization methods (GPTQ, AWQ, HQQ, GGUF, bitsandbytes) and performance enhancers like Flash Attention, plus general ML Training Recipes.

**Smallest Categories:**
*   **Autoresearch (1 skill)**: A single, central orchestration skill.
*   **Tokenization (2 skills)**: Focuses on essential tokenizers (HuggingFace, SentencePiece).
*   **Data Processing (2 skills)**: Core frameworks for data curation (Ray Data, NeMo Curator).
*   **Observability (2 skills)**: Primary tools for LLM observability (LangSmith, Phoenix).
*   **Research Ideation (2 skills)**: Skills for generating new research directions.

Sources: [README.md:146-153](), [CLAUDE.md:17-39](), [.claude-plugin/marketplace.json:11-255](), [packages/ai-research-skills/src/prompts.js:7-30]()

---

## Marketplace Integration

Skills in this library are automatically synced to the Orchestra Research marketplace upon merging to the `main` branch. The `author` field in the YAML frontmatter of each `SKILL.md` file determines its classification as either an "Orchestra" (official) or "Community" skill.

### Author-Based Classification Workflow

```mermaid
graph TD
    Commit["Commit merged to main"]
    Workflow[".github/workflows/sync-skills.yml"]
    Extract["Extract YAML frontmatter from SKILL.md"]
    
    AuthorCheck{"author field<br/>contains 'Orchestra Research'?"}
    
    OfficialSkill["Official Skill<br/>(source: orchestra)"]
    CommunitySkill["Community Skill<br/>(source: community)"]
    
    ZipSkill["Create ZIP archive of skill folder"]
    UploadAPI["Upload ZIP and metadata to<br/>Orchestra API: /api/admin/sync-github-skill"]
    Marketplace["Orchestra Research Marketplace"]
    
    Commit --> Workflow
    Workflow --> Extract
    Extract --> AuthorCheck
    AuthorCheck -- Yes --> OfficialSkill
    AuthorCheck -- No --> CommunitySkill
    OfficialSkill --> ZipSkill
    CommunitySkill --> ZipSkill
    ZipSkill --> UploadAPI
    UploadAPI --> Marketplace
```

**Official Skills:**
```yaml
author: Orchestra Research  # Contains "Orchestra Research"
```

**Community Skills:**
```yaml
author: Jane Doe  # Does NOT contain "Orchestra Research"
```

This automated process ensures that skills are promptly available in the marketplace, categorized correctly, and accessible to a wider audience.

Sources: [.github/workflows/sync-skills.yml:1-219](), [CLAUDE.md:93-106]()

---

## Child Pages

This section provides links to detailed documentation for subsections of the skills library:

*   [Skills Organization](#5.1) — How skills are organized by numbered categories (0 through 22) following the ML lifecycle from foundation to deployment.
*   [Category Guide](#5.2) — Overview of all 23 categories with skill counts and examples, including uncovered categories: tokenization, infrastructure, RAG, observability, prompt engineering, research ideation.
*   [Featured Skills](#5.3) — Deep dive into the most important skills marked with ⭐ that represent the critical path for AI researchers; links to per-domain child pages.
    *   [Post-Training and Alignment](#5.3.1) — RLHF/RLAIF skills: VERL, GRPO, TRL, SLIME, MILES, SimPO, OpenRLHF, TorchForge.
    *   [Inference and Serving](#5.3.2) — vLLM as the inference standard plus TensorRT-LLM, SGLang, llama.cpp, and quantization/optimization skills (bitsandbytes, AWQ, GPTQ, GGUF, HQQ, FlashAttention).
    *   [Safety and Alignment](#5.3.3) — NeMo Guardrails runtime safety, LlamaGuard moderation, Prompt Guard, and Constitutional AI.
    *   [Evaluation and Benchmarking](#5.3.4) — NeMo Evaluator, lm-evaluation-harness, and bigcode-evaluation-harness for LLM benchmarking.
    *   [Distributed Training](#5.3.5) — DeepSpeed ZeRO, PyTorch FSDP2, Megatron-Core, Ray Train, Lightning, and Accelerate for large-scale training.
    *   [ML Paper Writing](#5.3.6) — Academic writing workflows: ml-paper-writing, systems-paper-writing, academic plotting, conference talks, citation verification, LaTeX templates.
    *   [Data Processing and Curation](#5.3.7) — Ray Data and NeMo Curator for scalable data processing, plus tokenization skills.
    *   [Model Architecture and Emerging Techniques](#5.3.8) — LitGPT, nanoGPT, Mamba, RWKV, TorchTitan plus model merging, distillation, pruning, MoE, long context, speculative decoding.
    *   [Interpretability, MLOps and Observability](#5.3.9) — TransformerLens, nnsight, pyvene, SAELens; plus MLflow, W&B, TensorBoard, SwanLab, LangSmith, Phoenix.
    *   [Agents, RAG and Prompt Engineering](#5.3.10) — LangChain, LlamaIndex, CrewAI, AutoGPT, A-Evolve; vector stores (FAISS, Chroma, Qdrant, Pinecone); DSPy, Guidance, Outlines, Instructor.
    *   [Multimodal and Robotics (VLA)](#5.3.11) — Cosmos Policy, OpenVLA-OFT, OpenPI robot policy skills plus CLIP, LLaVA, Whisper, Stable Diffusion, SAM, AudioCraft.
*   [Autonomous Research Skills](#5.4) — Overview of the agent-driven research meta-skills: autoresearch orchestration, research ideation, and the Agent-Native Research Artifact toolchain; links to child pages.
    *   [Autoresearch Orchestration Skill](#5.4.1) — The `0-autoresearch-skill`: two-loop architecture, `research-state.yaml`, agent continuity (`/loop`, `cron`), skill routing, progress reporting templates.
    *   [Agent-Native Research Artifacts (ARA)](#5.4.2) — `ara-compiler`, `ara-research-manager`, `ara-rigor-reviewer`: ARA schema, provenance tags, exploration tree, seal levels.
    *   [Research Ideation Skills](#5.4.3) — `brainstorming-research-ideas` and `creative-thinking-for-research` skills and how they feed the autoresearch loop.

---

## Summary Statistics

| Metric | Value | Details |
|:-------|:------|:--------|
| **Total Skills** | 98 | Across 23 categories |
| **Average Lines/SKILL.md** | 200-600 lines | Main guidance document |
| **Total Documentation** | Varies | SKILL.md + `references/` (300KB+ target per skill) |
| **Categories** | 23 | Numbered 0-22, lifecycle-ordered |
| **Largest Category** | Multimodal | 10 skills |
| **Distribution Channels** | 3 | Claude marketplace, npm CLI, direct download |

Sources: [README.md:20-42](), [CLAUDE.md:17-39](), [packages/ai-research-skills/src/prompts.js:7-30]()

---

