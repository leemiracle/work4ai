<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Quality Standards · fetched 2026-11-19 -->

# Quality Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-inventory.yml](.github/workflows/check-inventory.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [WELCOME.md](WELCOME.md)
- [demos/README.md](demos/README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/SKILL_CREATION_GUIDE.md](docs/SKILL_CREATION_GUIDE.md)
- [docs/SKILL_TEMPLATE.md](docs/SKILL_TEMPLATE.md)
- [docs/npm-package-plan.md](docs/npm-package-plan.md)
- [scripts/check-inventory.sh](scripts/check-inventory.sh)

</details>



## Purpose and Scope

This document defines the mandatory quality requirements and recommended best practices for AI research skills in the repository. All contributions must meet the eight core requirements to be accepted; gold standard criteria represent the target quality level for comprehensive skills.

For information about the overall skill creation process, see [Skill Creation Guide](#6.2). For specific structural requirements, see [Skill Structure Requirements](#6.2.2). For YAML frontmatter details, see [YAML Frontmatter Specification](#6.2.4).

---

## Eight Core Requirements

All skills **must** meet these requirements or the contribution will be rejected:

### Core Requirements Overview

```mermaid
graph TB
    Submission[Skill Submission]

    Submission --> R1[1. Valid YAML Frontmatter]
    Submission --> R2[2. Size Constraints]
    Submission --> R3[3. Progressive Disclosure]
    Submission --> R4[4. Workflows with Checklists]
    Submission --> R5[5. When to Use Guidance]
    Submission --> R6[6. Common Issues Section]
    Submission --> R7[7. Concise Content]
    Submission --> R8[8. Code Language Detection]

    R1 --> V1{Valid?}
    R2 --> V2{Valid?}
    R3 --> V3{Valid?}
    R4 --> V4{Valid?}
    R5 --> V5{Valid?}
    R6 --> V6{Valid?}
    R7 --> V7{Valid?}
    R8 --> V8{Valid?}

    V1 -->|No| Reject[Reject Submission]
    V2 -->|No| Reject
    V3 -->|No| Reject
    V4 -->|No| Reject
    V5 -->|No| Reject
    V6 -->|No| Reject
    V7 -->|No| Reject
    V8 -->|No| Reject

    V1 -->|Yes| Pass
    V2 -->|Yes| Pass
    V3 -->|Yes| Pass
    V4 -->|Yes| Pass
    V5 -->|Yes| Pass
    V6 -->|Yes| Pass
    V7 -->|Yes| Pass
    V8 -->|Yes| Pass[All Requirements Met]

    Pass --> Review[Manual Review]
```

Sources: [CLAUDE.md:84-92]()

---

### 1. Valid YAML Frontmatter

**Requirement**: SKILL.md must include properly formatted YAML frontmatter with:
- `name` field: gerund form (e.g., "serving-llms", "processing-pdfs")
- `description` field: third person, includes **what** AND **when** to use
- All seven required fields present: `name`, `description`, `version`, `author`, `license`, `tags`, `dependencies`

**Example - Correct Format**:
```yaml
---
name: serving-llms
description: Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs or optimizing inference latency/throughput.
version: 1.0.0
author: Orchestra Research
license: MIT
tags: [Inference, Serving, vLLM, PagedAttention, Production Deployment]
dependencies: [vllm>=0.2.0, torch>=2.0.0]
---
```

**Invalid Examples**:
- First-person description: ❌ "I can help you serve LLMs"
- Missing when to use: ❌ "Serves LLMs with high throughput"
- Vague name: ❌ "helper", "utils", "tools"
- Quoted values: ❌ `name: "serving-llms"` (should be unquoted)

Sources: [CLAUDE.md:77-82](), [CONTRIBUTING.md:85](), [docs/SKILL_CREATION_GUIDE.md:126-138]()

---

### 2. Size Constraints

**Requirement**: SKILL.md body must be **200-300 lines** in practice, with a hard maximum of **500 lines**.

| Metric | Minimum | Target | Maximum |
|--------|---------|--------|---------|
| SKILL.md body | N/A | 200-300 lines | 500 lines |
| References total | 100KB | 300KB+ | No limit |
| References depth | N/A | 1 level | 1 level (enforced) |

**Rationale**: The context window is a shared resource. Concise SKILL.md files load faster and leave room for conversation history, system prompts, and other skills.

**Validation Command**:
```bash
# Check SKILL.md line count
wc -l 06-post-training/verl/SKILL.md

# Check references total size
du -sh 06-post-training/verl/references/
```

Sources: [CLAUDE.md:86](), [CONTRIBUTING.md:86](), [docs/SKILL_CREATION_GUIDE.md:49-53]()

---

### 3. Progressive Disclosure

**Requirement**: SKILL.md serves as an overview that points to detailed materials in separate reference files. References must be **exactly one level deep** from SKILL.md.

#### Progressive Disclosure Pattern

```mermaid
graph LR
    User[User Query]
    SKILL[SKILL.md<br/>200-300 lines<br/>Overview Only]

    User --> SKILL

    SKILL --> R1[references/api-guide.md<br/>API Details]
    SKILL --> R2[references/tutorials.md<br/>Step-by-Step]
    SKILL --> R3[references/issues.md<br/>GitHub Issues]
    SKILL --> R4[references/releases.md<br/>Version History]
    SKILL --> R5[references/file_structure.md<br/>Codebase Nav]

    R1 -.-> Load1[Load Only When Needed]
    R2 -.-> Load2[Load Only When Needed]
    R3 -.-> Load3[Load Only When Needed]
    R4 -.-> Load4[Load Only When Needed]
    R5 -.-> Load5[Load Only When Needed]
```

**Valid Structure**:
```
skill-name/
├── SKILL.md              # 200-300 lines, links to references
├── references/
│   ├── api-reference.md  # ONE level deep ✅
│   ├── tutorials.md      # ONE level deep ✅
│   └── troubleshooting.md # ONE level deep ✅
└── scripts/
    └── helper.py
```

**Invalid Structure** (nested references):
```
skill-name/
├── SKILL.md
└── references/
    ├── advanced.md       # Links to details.md ❌
    └── details.md        # Two levels deep ❌
```

Sources: [CLAUDE.md:87](), [docs/SKILL_CREATION_GUIDE.md:49-65]()

---

### 4. Workflows with Checklists

**Requirement**: Complex multi-step tasks must include copy-paste checklists that users can track progress against.

**Example - Correct Format**:
````markdown
## Deployment Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Configure environment variables
- [ ] Step 2: Validate configuration
- [ ] Step 3: Deploy to staging
- [ ] Step 4: Run smoke tests
- [ ] Step 5: Deploy to production
```

**Step 1: Configure environment variables**

Edit `.env.production` with required values:
```bash
VLLM_MODEL_PATH=/models/llama-3.1-8b
VLLM_TENSOR_PARALLEL_SIZE=4
VLLM_MAX_MODEL_LEN=8192
```

**Step 2: Validate configuration**

Run validation script:
```bash
python scripts/validate_config.py .env.production
# If errors: fix → validate again → continue
```

[Continue with remaining steps...]
````

**Pattern**: Checklist → Detailed Steps → Validation → Iteration

Sources: [CLAUDE.md:88](), [docs/SKILL_CREATION_GUIDE.md:67-102]()

---

### 5. When to Use vs Alternatives

**Requirement**: Skills must clearly state when to use this tool versus alternatives.

**Example - Correct Format**:
```markdown
## When to Use vs Alternatives

**Use vLLM when:**
- Deploying production LLM APIs with >10 QPS
- Optimizing GPU memory with PagedAttention
- Serving models >7B parameters efficiently

**Use TensorRT-LLM instead when:**
- Maximum inference speed is critical (lower latency than vLLM)
- Deploying on NVIDIA GPUs exclusively
- Using FP8 quantization for A100/H100

**Use llama.cpp instead when:**
- Deploying on CPU-only systems
- Minimal dependencies required
- Running on edge devices or constrained environments
```

**Invalid Example**:
```markdown
## When to Use

Use this tool for LLM inference.
```
(Too vague, no alternatives mentioned)

Sources: [CLAUDE.md:89](), [CONTRIBUTING.md:89](), [docs/SKILL_CREATION_GUIDE.md:481-493]()

---

### 6. Common Issues Section

**Requirement**: Include troubleshooting guidance for frequent problems with concrete solutions.

**Example - Correct Format**:
```markdown
## Common Issues

**Issue: CUDA out of memory error**

Reduce `max_model_len` or increase `tensor_parallel_size`:
```python
from vllm import LLM

llm = LLM(
    model="meta-llama/Llama-3.1-8B",
    tensor_parallel_size=4,  # Increase from 2 to 4
    max_model_len=4096       # Reduce from 8192
)
```

**Issue: Low throughput (<5 QPS)**

Check batch size and enable continuous batching:
```bash
vllm serve meta-llama/Llama-3.1-8B \
    --max-num-batched-tokens 8192 \
    --enable-chunked-prefill
```

**Issue: Model fails to load**

Verify model path and format:
```bash
# Check model exists
ls -lh /models/llama-3.1-8b/

# Verify HuggingFace format
ls /models/llama-3.1-8b/config.json
```
```

Sources: [CLAUDE.md:90](), [CONTRIBUTING.md:90](), [docs/SKILL_CREATION_GUIDE.md:523]()

---

### 7. Concise Content

**Requirement**: Assume Claude is smart. Don't over-explain basics that Claude already knows.

#### Conciseness Comparison

| Category | ❌ Over-Explained (150 tokens) | ✅ Concise (30 tokens) |
|----------|-------------------------------|----------------------|
| **PDF Processing** | "PDF (Portable Document Format) files are a common file format that contains text, images, and other content. To extract text from a PDF, you'll need to use a library. There are many libraries available, but we recommend pdfplumber because it's easy to use..." | "Use pdfplumber for text extraction:<br/>`import pdfplumber`<br/>`with pdfplumber.open('file.pdf') as pdf:`<br/>&nbsp;&nbsp;`text = pdf.pages[0].extract_text()`" |

**Assume Claude Knows**:
- What PDFs, APIs, databases are
- How libraries and imports work
- Common programming concepts (loops, functions, classes)
- Standard ML/AI terminology (training, inference, embeddings)
- Basic Unix commands (ls, cd, cat)

**Only Explain**:
- Domain-specific concepts unique to this tool
- Non-obvious gotchas or pitfalls
- Best practices from community experience

Sources: [CLAUDE.md:91](), [CONTRIBUTING.md:91](), [docs/SKILL_CREATION_GUIDE.md:10-44]()

---

### 8. Code Language Detection

**Requirement**: All code blocks must specify the language for proper syntax highlighting.

**Valid Code Blocks**:
````markdown
```python
from transformers import AutoModel
model = AutoModel.from_pretrained("gpt2")
```

```bash
python train.py --config config.yaml
```

```yaml
name: training-config
batch_size: 32
```

```json
{
  "model": "llama-3.1-8b",
  "max_tokens": 2048
}
```
````

**Invalid Code Block**:
````markdown
```
from transformers import AutoModel
model = AutoModel.from_pretrained("gpt2")
```
````
(Missing language identifier)

**Validation Command**:
```bash
# Check for code blocks without language
grep -A 1 '```$' 06-post-training/verl/SKILL.md
```

Sources: [CLAUDE.md:92](), [CONTRIBUTING.md:92](), [CONTRIBUTING.md:315-333]()

---

## Gold Standard Criteria

These represent the target quality level for comprehensive, production-ready skills. While not mandatory, skills meeting these criteria are highlighted as exemplars.

### Gold Standard Components

```mermaid
graph TB
    subgraph "Gold Standard Skill"
        Core[Core Requirements<br/>✅ All 8 Met]

        Core --> Size[SKILL.md Size<br/>200-300 lines]
        Core --> Workflows[2-3 Complete Workflows<br/>with Checklists]
        Core --> Refs[Reference Files<br/>Advanced Topics]
        Core --> Feedback[Feedback Loops<br/>Validate → Fix → Repeat]
        Core --> Terms[Consistent Terminology]
        Core --> Examples[Concrete Examples<br/>Input/Output Pairs]
        Core --> Troubleshoot[Clear Troubleshooting<br/>Common Issues + Solutions]
        Core --> DocSize[References Total<br/>300KB+ Target]
    end

    Size --> GoldBadge[Gold Standard Badge ⭐]
    Workflows --> GoldBadge
    Refs --> GoldBadge
    Feedback --> GoldBadge
    Terms --> GoldBadge
    Examples --> GoldBadge
    Troubleshoot --> GoldBadge
    DocSize --> GoldBadge
```

Sources: [CLAUDE.md:94-101](), [CONTRIBUTING.md:94-102]()

---

### 1. SKILL.md: 200-300 Lines

**Target**: Focused, actionable guidance in 200-300 lines (not just meeting the 500-line limit).

**Example**: `06-post-training/grpo-rl-training/SKILL.md` at 569 lines is acceptable but not ideal. Better to split advanced content into `references/advanced-techniques.md`.

Sources: [CLAUDE.md:95](), [CONTRIBUTING.md:95]()

---

### 2. 2-3 Complete Workflows

**Target**: Multiple end-to-end workflows covering different use cases.

**Example Structure**:
```markdown
## Common Workflows

### Workflow 1: Basic RLHF Training with PPO
[Complete checklist and steps for standard PPO training]

### Workflow 2: DPO Training for Alignment
[Complete checklist and steps for DPO preference learning]

### Workflow 3: GRPO Training for Reasoning
[Complete checklist and steps for reasoning-focused training]
```

Each workflow should include:
- Copy-paste checklist
- Step-by-step instructions
- Code examples for each step
- Validation/verification steps

Sources: [CLAUDE.md:96](), [CONTRIBUTING.md:96]()

---

### 3. Reference Files for Advanced Topics

**Target**: Deep-dive documents linked from SKILL.md for complex features.

**Example File Organization**:
```
06-post-training/trl-fine-tuning/
├── SKILL.md (280 lines)
└── references/
    ├── ppo_training.md        # PPO algorithm details
    ├── dpo_training.md        # DPO algorithm details
    ├── reward_modeling.md     # Reward model training
    ├── distributed_setup.md   # Multi-GPU configuration
    └── hyperparameters.md     # Parameter tuning guide
```

Sources: [CLAUDE.md:97](), [CONTRIBUTING.md:97]()

---

### 4. Feedback Loops

**Target**: Quality-critical operations include validate → fix → repeat patterns.

**Example - Configuration Validation Loop**:
```markdown
## Configuration Setup

1. Create configuration file:
```yaml
model: meta-llama/Llama-3.1-8B
ppo:
  learning_rate: 1.41e-5
  batch_size: 32
```

2. **Validate configuration**:
```bash
python scripts/validate_config.py config.yaml
```

3. **If validation fails**:
   - Review error messages carefully
   - Fix issues in `config.yaml`
   - **Run validation again**
   - Repeat until validation passes

4. **Only proceed when validation passes**

5. Start training:
```bash
python train_ppo.py --config config.yaml
```
```

**Pattern**: Operation → Validate → Fix (if needed) → Validate Again → Continue

Sources: [CLAUDE.md:98](), [CONTRIBUTING.md:98](), [docs/SKILL_CREATION_GUIDE.md:104-119]()

---

### 5. Consistent Terminology

**Target**: Use one term consistently throughout all documentation.

| Concept | ✅ Consistent | ❌ Inconsistent |
|---------|--------------|----------------|
| API Endpoint | Always "API endpoint" | Mix of "endpoint", "URL", "route", "path" |
| Model Parameters | Always "parameters" | Mix of "parameters", "weights", "variables" |
| Training Step | Always "step" | Mix of "step", "iteration", "batch" |
| GPU Device | Always "GPU" | Mix of "GPU", "device", "accelerator", "card" |

**Validation**: Search for synonyms and standardize:
```bash
# Check for inconsistent terminology
grep -i "endpoint\|url\|route\|path" SKILL.md
```

Sources: [CLAUDE.md:99](), [CONTRIBUTING.md:99](), [docs/SKILL_CREATION_GUIDE.md:324-336]()

---

### 6. Concrete Examples (Input/Output Pairs)

**Target**: Provide real examples showing expected input and output, not abstract descriptions.

**Example - Commit Message Generation**:
````markdown
## Commit Message Format

Generate commit messages following these examples:

**Example 1:**
Input: Added user authentication with JWT tokens
Output:
```
feat(auth): implement JWT-based authentication

Add login endpoint and token validation middleware
```

**Example 2:**
Input: Fixed bug where dates displayed incorrectly in reports
Output:
```
fix(reports): correct date formatting in timezone conversion

Use UTC timestamps consistently across report generation
```

Follow this style: type(scope): brief description, then detailed explanation.
````

Sources: [CLAUDE.md:100](), [CONTRIBUTING.md:100](), [docs/SKILL_CREATION_GUIDE.md:362-390]()

---

### 7. Clear Troubleshooting Guide

**Target**: Comprehensive troubleshooting section with actionable solutions.

**Example - Production-Quality Troubleshooting**:
```markdown
## Common Issues

### Performance Issues

**Issue: Low throughput (<10 QPS)**

1. Check batch size configuration:
```python
# Increase max_num_batched-tokens
vllm serve model --max-num-batched-tokens 16384
```

2. Enable continuous batching:
```python
llm = LLM(model="...", enable_chunked_prefill=True)
```

3. Monitor GPU utilization:
```bash
nvidia-smi dmon -s u -d 1
# Should see >80% GPU utilization
```

**Issue: High latency (>2s per request)**

1. Reduce `max_model_len`:
```python
llm = LLM(model="...", max_model_len=4096)  # Down from 8192
```

2. Check for CPU bottleneck:
```bash
htop
# CPU usage should be <50% during inference
```

### Memory Issues

**Issue: CUDA out of memory (OOM)**

1. Calculate memory requirements:
```
Required Memory = Model Size × (1 + KV Cache + Activation)
8B model: ~16GB + 8GB KV cache = 24GB minimum
```

2. Solutions in order of preference:
   - Increase `tensor_parallel_size`: 2 → 4 GPUs
   - Reduce `max_model_len`: 8192 → 4096
   - Enable quantization: `--quantization awq`

3. Verify available memory:
```bash
nvidia-smi --query-gpu=memory.total,memory.used --format=csv
```
```

Sources: [CLAUDE.md:101](), [CONTRIBUTING.md:101]()

---

### 8. Documentation Size Target: 300KB+

**Target**: References should contain at least 300KB of comprehensive documentation.

**Size Breakdown Example**:
```
06-post-training/verl/references/
├── README.md              (25KB)  - Overview and setup
├── api_reference.md       (80KB)  - Complete API docs
├── tutorials.md           (45KB)  - Step-by-step guides
├── issues.md             (120KB)  - Real GitHub issues
├── releases.md            (35KB)  - Version history
└── file_structure.md      (15KB)  - Codebase navigation
Total: 320KB ✅
```

**Validation Command**:
```bash
# Check total size
du -sh 06-post-training/verl/references/
# Target: 300KB+ (307200 bytes)

# Check individual file sizes
du -h 06-post-training/verl/references/*
```

**Content Sources for 300KB+ Target**:
1. Official documentation scraping
2. GitHub issues and discussions
3. Release notes and changelogs
4. Real-world examples from community
5. Performance benchmarks
6. API reference documentation

Sources: [CONTRIBUTING.md:338-340]()

---

## Quality Validation Process

### Automated Validation Workflow

```mermaid
graph TB
    Start[Skill Submission]

    Start --> FileCheck[Check File Structure]
    FileCheck --> YAMLCheck[Validate YAML Frontmatter]
    YAMLCheck --> SizeCheck[Check Size Constraints]
    SizeCheck --> CodeCheck[Validate Code Blocks]
    CodeCheck --> RefCheck[Check Reference Depth]
    CodeCheck --> FileCountGuardrail[File Count Guardrail]

    FileCheck -->|Invalid| AutoFail[Automated Validation Failed]
    YAMLCheck -->|Invalid| AutoFail
    SizeCheck -->|Invalid| AutoFail
    CodeCheck -->|Invalid| AutoFail
    RefCheck -->|Invalid| AutoFail
    FileCountGuardrail -->|Invalid| AutoFail

    RefCheck -->|Valid| ManualReview[Manual Review]
    FileCountGuardrail -->|Valid| ManualReview

    ManualReview --> ContentCheck[Check Content Quality]
    ManualReview --> WorkflowCheck[Verify Workflows]
    ManualReview --> ExampleCheck[Verify Examples]
    ManualReview --> TroubleshootCheck[Verify Troubleshooting]

    ContentCheck --> FinalDecision{All Checks Pass?}
    WorkflowCheck --> FinalDecision
    ExampleCheck --> FinalDecision
    TroubleshootCheck --> FinalDecision

    FinalDecision -->|No| RequestChanges[Request Changes]
    FinalDecision -->|Yes| CheckGold{Gold Standard?}

    RequestChanges --> Feedback[Provide Feedback]
    Feedback --> Start

    CheckGold -->|Yes| GoldMerge[Merge with ⭐ Badge]
    CheckGold -->|No| StandardMerge[Merge as Standard Skill]
```

Sources: [CONTRIBUTING.md:442-463]()

---

### Validation Commands

**Check SKILL.md Size**:
```bash
# Line count (target: 200-300, max: 500)
wc -l XX-category/skill-name/SKILL.md

# Character count
wc -c XX-category/skill-name/SKILL.md
```

**Check References Size**:
```bash
# Total size (target: 300KB+)
du -sh XX-category/skill-name/references/

# Individual files
du -h XX-category/skill-name/references/*
```

**Validate YAML Frontmatter**:
```bash
# Extract and validate YAML
python -c "import yaml; yaml.safe_load(open('SKILL.md').read().split('---')[1])"
```

**Check Code Block Language Tags**:
```bash
# Find code blocks without language
grep -n '```$' XX-category/skill-name/SKILL.md
```

**Verify Reference Depth**:
```bash
# Check for nested references (should find none)
find XX-category/skill-name/references/ -name "*.md" -exec grep -l "\[.*\](.*\.md)" {} \;
```

**Validate marketplace.json**:
```bash
# Check JSON syntax
python3 -c "import json; json.load(open('.claude-plugin/marketplace.json'))"
```

Sources: [CONTRIBUTING.md:363-382]()

---

## Quality Enforcement in CI/CD

### GitHub Actions Validation

The quality standards are enforced through automated checks in the CI/CD pipeline:

```mermaid
graph LR
    PR[Pull Request]

    PR --> Trigger[Trigger GitHub Actions]

    Trigger --> Check1[File Structure Validation]
    Trigger --> Check2[YAML Frontmatter Check]
    Trigger --> Check3[Size Constraint Check]
    Trigger --> Check4[Code Block Language Check]
    Trigger --> Check5[Marketplace JSON Check]
    Trigger --> Check6[File Count Guardrail]

    Check1 --> Status1{Pass?}
    Check2 --> Status2{Pass?}
    Check3 --> Status3{Pass?}
    Check4 --> Status4{Pass?}
    Check5 --> Status5{Pass?}
    Check6 --> Status6{Pass?}

    Status1 -->|No| Block[Block Merge]
    Status2 -->|No| Block
    Status3 -->|No| Block
    Status4 -->|No| Block
    Status5 -->|No| Block
    Status6 -->|No| Block

    Status1 -->|Yes| AllPass
    Status2 -->|Yes| AllPass
    Status3 -->|Yes| AllPass
    Status4 -->|Yes| AllPass
    Status5 -->|Yes| AllPass
    Status6 -->|Yes| AllPass[All Automated Checks Pass]

    AllPass --> ManualReview[Manual Review Required]
```

**Automated Checks** (implemented in `.github/workflows/sync-skills.yml` and `.github/workflows/check-inventory.yml`):
1. File structure validation
2. YAML frontmatter parsing
3. Documentation size check
4. Code block language detection
5. `marketplace.json` validation
6. File count guardrail (max 200 files per skill zip)

**Manual Review Checks** (by maintainers):
- Content quality and accuracy
- Workflow completeness
- Example clarity
- Troubleshooting usefulness
- Proper categorization
- License compliance

Sources: [.github/workflows/sync-skills.yml:140-150](), [.github/workflows/check-inventory.yml:1-31](), [CONTRIBUTING.md:442-463]()

---

## NOT Acceptable

The following patterns will result in automatic rejection:

### Structural Issues

| Issue | Example | Impact |
|-------|---------|--------|
| **SKILL.md >500 lines** | 650-line monolithic file | Context window bloat, poor UX |
| **Over-explaining basics** | "PDFs are a file format that..." | Wastes tokens Claude already knows |
| **First-person descriptions** | "I can help you..." | Wrong voice, not skill-focused |
| **Vague skill names** | "helper", "utils", "tools" | Poor discoverability |
| **Nested references** | SKILL.md → ref1.md → ref2.md | Breaks progressive disclosure |
| **Generic templates** | Links to README/CHANGELOG only | No actionable guidance |
| **Missing workflows** | No checklists for complex tasks | Poor user experience |
| **Time-sensitive info** | "Use before August 2025..." | Becomes outdated |
| **Too many files in skill zip** | >200 files (e.g., `node_modules`, `__pycache__`) | Marketplace rejection, bloat |

Sources: [CLAUDE.md:103-110](), [CONTRIBUTING.md:103-112](), [.github/workflows/sync-skills.yml:140-150]()

---

### Content Quality Issues

**Missing Language Tags**:
````markdown
❌ Bad:
```
python train.py
```

✅ Good:
```bash
python train.py
```
````

**First-Person Description**:
```yaml
❌ Bad:
description: I can help you serve LLMs efficiently

✅ Good:
description: Serves LLMs with high throughput using vLLM. Use when deploying production APIs.
```

**Over-Explained Basics**:
````markdown
❌ Bad (150 tokens):
"To install packages in Python, you use a tool called pip, which is the
Python package manager. First, make sure you have Python installed on your
system. Then, open a terminal or command prompt..."

✅ Good (10 tokens):
Install dependencies:
```bash
pip install vllm torch transformers
```
````

**Missing When-to-Use Guidance**:
```markdown
❌ Bad:
"This tool processes PDFs."

✅ Good:
"Use this when extracting text from PDFs. For scanned PDFs, use OCR tools instead."
```

Sources: [CLAUDE.md:103-110](), [CONTRIBUTING.md:103-112](), [docs/SKILL_CREATION_GUIDE.md:338-360]()

---

## Quality Checklist

Use this checklist before submitting a skill:

### Core Requirements Checklist

```markdown
## Core Requirements (Mandatory)
- [ ] YAML frontmatter with all 7 fields present
- [ ] Name in gerund form (e.g., "serving-llms")
- [ ] Description includes WHAT and WHEN
- [ ] Description in third person (not "I can...")
- [ ] SKILL.md body <500 lines (target: 200-300)
- [ ] References are one level deep (no nesting)
- [ ] Complex workflows have copy-paste checklists
- [ ] "When to use vs alternatives" section present
- [ ] "Common issues" section with solutions
- [ ] Content assumes Claude is smart (no over-explaining)
- [ ] All code blocks have language tags
- [ ] Total files in skill directory (excluding hidden/build artifacts) < 200

## Gold Standard (Recommended)
- [ ] SKILL.md is 200-300 lines (not just <500)
- [ ] 2-3 complete workflows with checklists
- [ ] References total 300KB+ documentation
- [ ] Feedback loops for quality-critical operations
- [ ] Consistent terminology throughout
- [ ] Concrete examples with input/output pairs
- [ ] Comprehensive troubleshooting guide

## Structural Quality
- [ ] No Windows-style paths (use forward slashes)
- [ ] No time-sensitive information
- [ ] Validation steps for critical operations
- [ ] Clear error handling patterns
- [ ] No "magic numbers" (values are justified)
```

Sources: [CONTRIBUTING.md:189-196](), [docs/SKILL_CREATION_GUIDE.md:516-547]()

---

## Gold Standard Examples

These skills exemplify the quality standards:

### 06-post-training/grpo-rl-training/

**Quality Metrics**:
- Lines: 569 (acceptable, though could be split)
- Workflows: 10+ code examples with explanations
- Troubleshooting: Comprehensive issues + solutions
- Common pitfalls: Documented with fixes
- Performance tips: Included
- Rating: ⭐⭐⭐⭐⭐

**Exemplary Features**:
1. Complete implementation workflow with checklist
2. Multiple training examples (PPO, DPO, GRPO)
3. Clear troubleshooting for CUDA OOM, convergence issues
4. Performance optimization guidance
5. When-to-use vs alternatives (TRL, OpenRLHF)

Sources: [CONTRIBUTING.md:388-396](), [demos/README.md:46-71]()

---

### 03-fine-tuning/axolotl/

**Quality Metrics**:
- Lines: 151 (optimal range)
- Configuration: Real YAML examples
- Guidance: When-to-use section present
- Rating: Good (could add more workflows)

**Strong Points**:
1. Concrete configuration examples
2. Clear use case guidance
3. Concise without sacrificing clarity

**Improvement Opportunities**:
1. Add 1-2 more workflows with checklists
2. Expand troubleshooting section
3. Add input/output examples

Sources: [CONTRIBUTING.md:398-402]()

---

### 08-distributed-training/deepspeed/

**Quality Metrics**:
- Lines: 132 (optimal range)
- Content: ZeRO optimization patterns
- Examples: Configuration samples
- Rating: Good (needs more troubleshooting)

**Strong Points**:
1. Clear ZeRO stage explanations
2. Configuration examples for each stage
3. Good foundation content

**Improvement Opportunities**:
1. Add troubleshooting section for OOM errors
2. Include validation feedback loops
3. Add performance comparison examples

Sources: [CONTRIBUTING.md:404-407]()

---

## Size Limit Justification

### Context Window Economics

```mermaid
graph TB
    Context[32K Context Window<br/>Shared Resource]

    Context --> System[System Prompts<br/>~2K tokens]
    Context --> History[Conversation History<br/>Variable 5-10K]
    Context --> Skills[Multiple Skills<br/>3-5 skills × size]
    Context --> Working[Working Memory<br/>5K tokens]

    Skills --> Skill1[Skill 1: 500 lines<br/>~1.5K tokens]
    Skills --> Skill2[Skill 2: 300 lines<br/>~0.9K tokens]
    Skills --> Skill3[Skill 3: 200 lines<br/>~0.6K tokens]

    System --> Usage[Total Usage<br/>Monitor for Overflow]
    History --> Usage
    Skills --> Usage
    Working --> Usage

    Usage --> Check{<32K?}
    Check -->|No| Problem[Context Overflow<br/>Oldest Content Dropped]
    Check -->|Yes| Good[Efficient Operation]
```

**Token Cost Calculation**:
- Average: 3 tokens per line
- 500-line SKILL.md ≈ 1,500 tokens
- 200-line SKILL.md ≈ 600 tokens
- **Savings**: 900 tokens per skill with progressive disclosure

**Multi-Skill Scenario**:
- User loads 5 skills simultaneously
- 500-line skills: 5 × 1,500 = 7,500 tokens
- 200-line skills: 5 × 600 = 3,000 tokens
- **Total savings**: 4,500 tokens (14% of 32K context)

This saved space allows:
- Longer conversation history
- More skills loaded simultaneously
- Better working memory for complex tasks

Sources: [docs/SKILL_CREATION_GUIDE.md:10-20]()

---

## Review Process Timeline

| Stage | Duration | Responsibility | Checks |
|-------|----------|---------------|--------|
| **Automated Checks** | <5 minutes | GitHub Actions | File structure, YAML, size, code blocks, JSON, file count |
| **Initial Review** | 24-48 hours | Maintainers | Content quality, workflows, examples |
| **Feedback Loop** | Variable | Contributor | Address review comments, iterate |
| **Final Review** | 12-24 hours | Maintainers | Verify fixes, final approval |
| **Merge** | <1 hour | Automated | Deploy to marketplace, npm publish |

**Total Timeline**: 2-4 days for standard skills, 1-2 weeks for complex gold standard skills requiring multiple iterations.

Sources: [CONTRIBUTING.md:454-463]()

---

