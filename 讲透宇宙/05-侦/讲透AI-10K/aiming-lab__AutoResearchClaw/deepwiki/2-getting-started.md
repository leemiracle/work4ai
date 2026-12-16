<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [docs/README_CN.md](docs/README_CN.md)
- [researchclaw/cli.py](researchclaw/cli.py)
- [researchclaw/health.py](researchclaw/health.py)
- [researchclaw/wizard/quickstart.py](researchclaw/wizard/quickstart.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)
- [tests/test_rc_health.py](tests/test_rc_health.py)

</details>



This page provides a high-level guide to installing AutoResearchClaw and running your first autonomous research pipeline. It covers the minimum setup required to execute a complete end-to-end run—from a research topic to a conference-ready LaTeX paper.

For detailed installation instructions, see [Installation](#2.1). For comprehensive configuration documentation, see [Configuration System](#2.2). For all CLI commands and options, see [Command-Line Interface](#2.3).

---

## Prerequisites

Before installing AutoResearchClaw, ensure your environment meets the following requirements:

| Requirement | Minimum | Recommended | Purpose |
|-------------|---------|-------------|---------|
| **Operating System** | macOS / Linux / WSL2 | Ubuntu 22.04+ | Pipeline execution environment |
| **Python** | 3.11+ | 3.11 or 3.12 | Core runtime [researchclaw/health.py:61-84]() |
| **Node.js/npm** | Optional | Required for OpenCode | Powers "Beast Mode" multi-file code generation [researchclaw/cli.py:45-47]() [researchclaw/cli.py:104-111]() |
| **Disk Space** | 500 MB | 2 GB+ | Repository + artifacts per run |
| **Memory** | 4 GB | 16 GB+ | LLM client and experiment execution [config.researchclaw.example.yaml:82-82]() |
| **Network** | Required | Stable connection | LLM API + literature APIs (arXiv, Semantic Scholar) |
| **LLM API Key** | **Required** | OpenAI/Anthropic | Pipeline uses LLM at all 23 stages [config.researchclaw.example.yaml:41-42]() |

**LLM Model Recommendations**: The pipeline quality depends heavily on the model used. GPT-4o or Claude 3.5 Sonnet are recommended as primary models [config.researchclaw.example.yaml:43-43]().

**Sources**: [researchclaw/health.py:61-84](), [researchclaw/cli.py:45-111](), [config.researchclaw.example.yaml:37-84]()

---

## Quick Start Workflow

The complete workflow from installation to final paper involves four main steps. The `QuickStartWizard` can automate the configuration generation process [researchclaw/wizard/quickstart.py:11-12]().

### Workflow Diagram: Installation to First Run

```mermaid
graph TB
    Start["User with research topic"]
    
    subgraph "Step 1: Installation"
        Clone["git clone repository"]
        Venv["python3 -m venv .venv"]
        Activate["source .venv/bin/activate"]
        Install["pip install -e ."]
        OpenCode["researchclaw setup (Optional: Install OpenCode)"]
    end
    
    subgraph "Step 2: Configuration"
        Init["researchclaw init (Creates config.arc.yaml)"]
        Wizard["QuickStartWizard (Interactive setup)"]
        EditLLM["Edit config.arc.yaml:<br/>provider, api_key, primary_model"]
        Validate["researchclaw validate"]
    end
    
    subgraph "Step 3: Execution"
        RunCmd["researchclaw run<br/>--topic 'Research idea'<br/>--auto-approve"]
        Pipeline["23-stage pipeline executes"]
        Stages["Stage 1 to 23"]
    end
    
    subgraph "Step 4: View Results"
        ArtifactDir["artifacts/rc-YYYYMMDD-HHMMSS/"]
        Deliverables["paper.tex, references.bib,<br/>code/, charts/"]
    end
    
    Start --> Clone
    Clone --> Venv
    Venv --> Activate
    Activate --> Install
    Install --> OpenCode
    
    OpenCode --> Init
    Init --> Wizard
    Wizard --> EditLLM
    EditLLM --> Validate
    
    Validate --> RunCmd
    RunCmd --> Pipeline
    Pipeline --> Stages
    Stages --> ArtifactDir
    
    ArtifactDir --> Deliverables
```

**Sources**: [researchclaw/cli.py:150-170](), [researchclaw/wizard/quickstart.py:14-99](), [README.md:91-97]()

---

## Installation

### Basic Installation Steps

```bash
# Clone the repository
git clone https://github.com/aiming-lab/AutoResearchClaw.git
cd AutoResearchClaw

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate       # macOS / Linux

# Install core dependencies
pip install -e .

# Optional: Install OpenCode for complex code generation
researchclaw setup
```

The `pip install -e .` command installs the package in development mode. The `setup` command assists in installing global Node.js tools like `opencode-ai` via `npm` [researchclaw/cli.py:59-64]().

For detailed installation instructions including optional dependencies for specialized domain agents (Biology, Physics, Statistics), see [Installation](#2.1).

**Sources**: [README.md:91-97](), [researchclaw/cli.py:50-77]()

---

## Configuration

### Configuration System Overview

AutoResearchClaw uses a hierarchical configuration system. The `RCConfig` class serves as the root container for specialized sub-configs [researchclaw/config.py:17-22]().

```mermaid
graph TB
    subgraph "Configuration Files"
        ExampleYAML["config.researchclaw.example.yaml"]
        ArcYAML["config.arc.yaml (Recommended)"]
        FallbackYAML["config.yaml (Fallback)"]
    end
    
    subgraph "Code Entities"
        RCConfig["RCConfig (Root)"]
        LlmConfig["LlmConfig (Provider/Model)"]
        ResearchConfig["ResearchConfig (Topic/Quality)"]
        ExperimentConfig["ExperimentConfig (Execution Mode)"]
    end
    
    subgraph "Execution Modes"
        Sandbox["Sandbox Mode (Local)"]
        Docker["Docker Mode (Isolated)"]
        SSH["SSH Remote (GPU Servers)"]
    end
    
    ExampleYAML -.->|"researchclaw init"| ArcYAML
    ArcYAML --> RCConfig
    FallbackYAML --> RCConfig
    
    RCConfig --> LlmConfig
    RCConfig --> ResearchConfig
    RCConfig --> ExperimentConfig
    
    ExperimentConfig --> Sandbox
    ExperimentConfig --> Docker
    ExperimentConfig --> SSH
```

### Minimal Configuration Example

The `llm` and `project` sections are the primary requirements. Use `researchclaw init` to create a local config from the template [researchclaw/cli.py:143-143]():

```yaml
# config.arc.yaml
project:
  name: "my-research"
  mode: "full-auto"

llm:
  provider: "openai-compatible"
  api_key_env: "OPENAI_API_KEY" 
  primary_model: "gpt-4o"
```

The configuration is validated using `researchclaw validate` to ensure all required fields are present [researchclaw/health.py:100-149]() [researchclaw/cli.py:193-193]().

For complete documentation on all configuration sections, see [Configuration System](#2.2).

**Sources**: [config.researchclaw.example.yaml:1-62](), [researchclaw/health.py:100-149](), [researchclaw/wizard/quickstart.py:23-85]()

---

## Running Your First Pipeline

### Basic Execution

To start a fully autonomous run, use the `run` command. By default, the system respects "Human-in-the-Loop" (HITL) gates at stages 5, 9, and 20 [config.researchclaw.example.yaml:64-64](). Use `--auto-approve` to bypass these for a zero-touch run [researchclaw/cli.py:165-165]().

```bash
# Start a new run
researchclaw run --topic "Impact of LLMs on Software Engineering" --auto-approve

# Run in Co-Pilot mode for interactive guidance
researchclaw run --topic "Your idea" --mode co-pilot
```

### CLI Commands

The `researchclaw` CLI provides several utilities for managing the research lifecycle [researchclaw/cli.py:1-24]():

| Command | Purpose |
|---------|---------|
| `run` | Execute the 23-stage research pipeline [researchclaw/cli.py:156-156]() |
| `validate` | Verify config structure and syntax [researchclaw/cli.py:185-185]() |
| `doctor` | Comprehensive environment check (Python, YAML, LLM connectivity) [researchclaw/cli.py:23-23]() |
| `init` | Initialize a local `config.arc.yaml` from the example template [researchclaw/cli.py:143-143]() |

For a full list of commands and flags, see [Command-Line Interface](#2.3).

**Sources**: [researchclaw/cli.py:156-209](), [config.researchclaw.example.yaml:64-67](), [README.md:91-97]()

---

## Viewing Results

### Output Artifacts

AutoResearchClaw generates a timestamped directory for every run (e.g., `rc-20260519-120000-abcd12`) [researchclaw/cli.py:150-153](). Key deliverables are consolidated in the output directory:

- `paper.tex`: Conference-ready LaTeX targeting formats like NeurIPS, ICLR, or ICML [config.researchclaw.example.yaml:82-85]().
- `references.bib`: BibTeX references collected during literature discovery.
- `code/`: The experiment code generated by `CodeAgent` or `OpenCode` [config.researchclaw.example.yaml:110-120]().
- `charts/`: Visualizations generated by the `figure_agent` [config.researchclaw.example.yaml:178-195]().

### Stage Execution Flow

The pipeline progresses through distinct phases, moving from ideation to final verification.

```mermaid
graph LR
    subgraph "Scoping & Discovery"
        S1["Stage 1: Topic Init"] --> S6["Stage 6: Knowledge Ext"]
    end
    subgraph "Synthesis & Design"
        S7["Stage 7: Synthesis"] --> S9["Stage 9: Design Gate"]
    end
    subgraph "Execution & Decision"
        S10["Stage 10: Code Gen"] --> S13["Stage 13: Refinement"]
        S13 --> S15["Stage 15: Decision"]
    end
    subgraph "Writing & Finalization"
        S16["Stage 16: Outline"] --> S23["Stage 23: Citation Verify"]
    end
    
    S6 --> S7
    S9 --> S10
    S15 --> S16
```

**Sources**: [researchclaw/cli.py:150-153](), [config.researchclaw.example.yaml:64-64](), [config.researchclaw.example.yaml:178-195]()

---

## Next Steps

1. **Detailed Installation**: Review [Installation](#2.1) for Docker and specialized domain agents.
2. **Configuration Deep Dive**: Customize your pipeline in the [Configuration System](#2.2).
3. **Command Reference**: Learn advanced flags in the [Command-Line Interface](#2.3).
4. **Understand the Pipeline**: See [The 23-Stage Pipeline](#3) to learn how the system handles literature, experiments, and writing.

---

