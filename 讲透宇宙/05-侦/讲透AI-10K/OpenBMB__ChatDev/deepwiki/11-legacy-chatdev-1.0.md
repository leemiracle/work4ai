<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 11 Legacy: ChatDev 1.0 · fetched 2026-11-19 -->

# Legacy: ChatDev 1.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides comprehensive documentation of **ChatDev 1.0**, the original multi-agent system for automated software development. ChatDev 1.0 represents the foundational implementation of communicative agent collaboration, operating as a "Virtual Software Company" with specialized agent roles.

ChatDev 1.0 is preserved in the [`chatdev1.0`](https://github.com/OpenBMB/ChatDev/tree/chatdev1.0) branch for maintenance and historical reference. This page explains its architecture, agent roles, phase system, and differences from ChatDev 2.0.

**Related Pages:**
- For the modern platform architecture, see [Overview](#1)
- For evolutionary context, see [Evolution from ChatDev 1.0](#1.2)
- For migration guidance to the new system, see [Migration to ChatDev 2.0](#11.4)
- For multi-domain capabilities introduced in 2.0, see [Domain-Specific Workflows](#8)

**Sources:** [README.md:1-308](), [README-zh.md:1-306]()

---

## What is ChatDev 1.0

ChatDev 1.0 is a specialized multi-agent system designed exclusively for **automated software development**. Unlike ChatDev 2.0's zero-code, multi-domain platform, ChatDev 1.0 implements a fixed workflow with hardcoded agents that collaborate to produce working software from natural language descriptions.

### Core Characteristics

| Aspect | ChatDev 1.0 Implementation |
|--------|---------------------------|
| **Architecture** | Fixed, hardcoded agent roles and phases |
| **Domain Focus** | Software development only |
| **Workflow Structure** | Sequential chain of phases |
| **User Interface** | Command-line execution with `run.py` |
| **Configuration** | Limited to `ChatChainConfig.json` parameters |
| **Agent Roles** | CEO, CTO, Programmer, Designer, Tester, Reviewer (fixed) |
| **Extensibility** | New phases/roles require code modification |

### Key Features Introduced

ChatDev 1.0 pioneered several concepts that influenced later research:

1.  **Communicative Agent Collaboration**: Agents interact through natural language exchanges
2.  **Role-Based Specialization**: Each agent has expertise in a specific domain (design, coding, testing)
3.  **Phase-Based Workflow**: Development proceeds through distinct stages
4.  **Memory Sharing**: Agents maintain shared context throughout the development process
5.  **Human-in-the-Loop Options**: Modes for human review and Git integration

**Sources:** [README.md:22-24](), [README-zh.md:22-24]()

---

## Virtual Software Company Model

ChatDev 1.0 operates on the metaphor of a **Virtual Software Company**, where LLM-powered agents assume traditional software company roles and participate in specialized "functional seminars" (phases) to complete development tasks. For details, see [Virtual Software Company Model](#11.1).

### Architectural Metaphor

```mermaid
graph TB
    subgraph "Virtual Software Company Structure"
        CEO["CEO<br/>(Chief Executive Officer)<br/>Strategic Decision Making"]
        CTO["CTO<br/>(Chief Technology Officer)<br/>Technical Architecture"]
        PROG["Programmer<br/>Code Implementation"]
        DES["Designer<br/>UI/UX Design & Assets"]
        TEST["Tester<br/>Quality Assurance"]
        REV["Reviewer<br/>Code Review & Feedback"]
    end
    
    subgraph "Functional Seminars (Phases)"
        DEMAND["Demand Analysis<br/>Requirements Gathering"]
        DESIGN["Designing<br/>System Architecture"]
        CODING["Coding<br/>Implementation"]
        TESTING["Testing<br/>QA & Bug Fixing"]
        ENVIRON["EnvironmentDoc<br/>Setup Instructions"]
        MANUAL["Manual<br/>User Documentation"]
    end
    
    subgraph "Shared Resources"
        MEMORY["Shared Memory<br/>Development Context"]
        CODE_BASE["Code Repository<br/>Generated Software"]
    end
    
    CEO --> DEMAND
    CEO --> DESIGN
    CTO --> DESIGN
    CTO --> CODING
    PROG --> CODING
    DES --> DESIGN
    TEST --> TESTING
    REV --> CODING
    REV --> TESTING
    
    DEMAND --> DESIGN
    DESIGN --> CODING
    CODING --> TESTING
    TESTING --> ENVIRON
    ENVIRON --> MANUAL
    
    DEMAND -.-> MEMORY
    DESIGN -.-> MEMORY
    CODING -.-> MEMORY
    TESTING -.-> MEMORY
    
    CODING --> CODE_BASE
    TESTING --> CODE_BASE
```

**Diagram: Virtual Software Company Organization**

This organizational structure mirrors real-world software companies, where executives (CEO/CTO) make strategic decisions, specialists (Programmer/Designer) implement features, and quality assurance roles (Tester/Reviewer) ensure correctness.

**Sources:** [README.md:22-24](), [README-zh.md:22-24]()

---

## Fixed Architecture Overview

ChatDev 1.0's architecture is **monolithic and prescriptive**, with all agent roles and phases hardcoded into the system. This contrasts sharply with ChatDev 2.0's configuration-driven approach.

### System Components

```mermaid
graph TB
    subgraph "Entry Point"
        RUN_PY["run.py<br/>CLI Entry Point<br/>--task --config flags"]
    end
    
    subgraph "Configuration Layer"
        CHAIN_CONFIG["ChatChainConfig.json<br/>Phase definitions<br/>Agent assignments"]
        ROLE_CONFIG["RoleConfig.json<br/>Agent prompts<br/>Behavioral rules"]
        PHASE_CONFIG["PhaseConfig.json<br/>Phase parameters<br/>Iteration limits"]
    end
    
    subgraph "Core Orchestration"
        CHAT_CHAIN["ChatChain<br/>Sequential phase executor<br/>Fixed workflow logic"]
        PHASE_MGR["Phase Manager<br/>Phase instantiation<br/>Agent coordination"]
    end
    
    subgraph "Communication Layer"
        CHAT_ENV["ChatEnv<br/>Shared memory<br/>Context management"]
        AGENT_COMM["Agent Communication<br/>Message passing<br/>Turn-taking protocol"]
    end
    
    subgraph "Agent Implementation"
        AGENT_BASE["Agent Base Class<br/>Role definition<br/>LLM integration"]
        AGENT_INSTANCES["Agent Instances<br/>CEO, CTO, Programmer,<br/>Designer, Tester, Reviewer"]
    end
    
    subgraph "Output Artifacts"
        WAREHOUSE["WareHouse/<br/>Generated software<br/>Documentation"]
        LOGS["Logs<br/>Development history<br/>Agent conversations"]
    end
    
    RUN_PY --> CHAIN_CONFIG
    RUN_PY --> CHAT_CHAIN
    
    CHAIN_CONFIG --> PHASE_MGR
    ROLE_CONFIG --> AGENT_BASE
    PHASE_CONFIG --> PHASE_MGR
    
    CHAT_CHAIN --> PHASE_MGR
    PHASE_MGR --> AGENT_COMM
    AGENT_COMM --> CHAT_ENV
    
    AGENT_BASE --> AGENT_INSTANCES
    AGENT_INSTANCES --> AGENT_COMM
    
    CHAT_ENV --> WAREHOUSE
    CHAT_ENV --> LOGS
```

**Diagram: ChatDev 1.0 Component Architecture**

### Execution Flow

The typical execution flow follows this pattern:

1.  User invokes `run.py --task "description" --config "mode"`
2.  System loads configuration files (`ChatChainConfig.json`, `RoleConfig.json`, `PhaseConfig.json`)
3.  `ChatChain` instantiates phases in sequential order
4.  For each phase:
    -   Appropriate agents are assigned based on `ChatChainConfig.json`
    -   Agents communicate through the `ChatEnv` shared memory
    -   Phase continues until completion criteria are met (fixed iteration count or termination condition)
5.  Generated code and documentation are saved to `WareHouse/[project_name]_[timestamp]/`

**Sources:** [README.md:64-97](), [README-zh.md:64-97]()

---

## Agent Roles and Communication

ChatDev 1.0 defines six fixed agent roles, each with specific responsibilities and behavioral patterns encoded in `RoleConfig.json`. For details, see [Agent Roles](#11.2).

### Agent Role Specifications

| Agent Role | Primary Responsibilities | Key Phases Involved |
|:----------|:-------------------------|:--------------------|
| **CEO** (Chief Executive Officer) | • Strategic decision making<br/>• Requirements interpretation<br/>• Project scoping | Demand Analysis, Designing |
| **CTO** (Chief Technology Officer) | • Technical architecture<br/>• Technology stack selection<br/>• System design validation | Designing, Coding |
| **Programmer** | • Code implementation<br/>• Bug fixing<br/>• Version control (Git mode) | Coding, Testing |
| **Designer** | • User interface design<br/>• Visual asset creation (Art mode)<br/>• UX considerations | Designing |
| **Tester** | • Test case generation<br/>• Bug detection<br/>• Quality assurance | Testing |
| **Reviewer** | • Code review<br/>• Feedback provision<br/>• Human-in-the-loop interaction (Human mode) | Coding, Testing |

### Communication Protocol

```mermaid
sequenceDiagram
    participant User
    participant ChatChain as "ChatChain<br/>(Orchestrator)"
    participant Phase as "Phase Instance<br/>(e.g., Coding)"
    participant Agent1 as "Agent 1<br/>(e.g., CTO)"
    participant Agent2 as "Agent 2<br/>(e.g., Programmer)"
    participant ChatEnv as "ChatEnv<br/>(Shared Memory)"
    
    User->>ChatChain: run.py --task "Build calculator"
    ChatChain->>Phase: Initialize Coding phase
    Phase->>ChatEnv: Load context from previous phases
    
    loop Until phase completion
        Phase->>Agent1: Request action (with context)
        Agent1->>ChatEnv: Read current state
        Agent1->>Agent1: Generate response via LLM
        Agent1->>ChatEnv: Write message/artifact
        Agent1->>Phase: Return response
        
        Phase->>Agent2: Request action (with Agent1's output)
        Agent2->>ChatEnv: Read Agent1's message
        Agent2->>Agent2: Generate response via LLM
        Agent2->>ChatEnv: Write code/feedback
        Agent2->>Phase: Return response
        
        Phase->>Phase: Check completion criteria
    end
    
    Phase->>ChatEnv: Finalize phase artifacts
    ChatEnv->>ChatChain: Phase completed
    ChatChain->>User: Move to next phase / Complete
```

**Diagram: Agent Communication Flow**

### Communication Characteristics

-   **Turn-Based**: Agents take turns in a predefined order (configured in `ChatChainConfig.json`)
-   **Context-Aware**: Each agent receives the full conversation history through `ChatEnv`
-   **Role-Constrained**: Agent prompts include role descriptions that guide response generation
-   **Stateful**: The shared `ChatEnv` maintains all code, documentation, and conversation state

**Sources:** [README.md:75-84](), [README-zh.md:75-84]()

---

## Sequential Phase System

ChatDev 1.0 processes software development through a **fixed sequence of phases**, each representing a stage in the software development lifecycle. For details, see [Phase System](#11.3).

### Default Phase Chain

```mermaid
graph LR
    START["User Task Input"] --> DEMAND["Phase 1:<br/>Demand Analysis"]
    DEMAND --> DESIGN["Phase 2:<br/>Designing"]
    DESIGN --> CODING["Phase 3:<br/>Coding"]
    CODING --> CODECOMPLETE["Code Complete Check"]
    CODECOMPLETE --> CODEREVIEW["Phase 4:<br/>CodeReviewComment"]
    CODEREVIEW --> CODEREVIEW_MOD["Phase 5:<br/>CodeReviewModification"]
    CODEREVIEW_MOD --> TESTING["Phase 6:<br/>Testing"]
    TESTING --> TESTMOD["Phase 7:<br/>TestErrorSummary<br/>TestModification"]
    TESTMOD --> ENVIRON["Phase 8:<br/>EnvironmentDoc"]
    ENVIRON --> MANUAL["Phase 9:<br/>Manual"]
    MANUAL --> END["Software Delivered<br/>WareHouse/output"]
    
    style START fill:#f9f9f9
    style END fill:#f9f9f9
    style CODECOMPLETE fill:#fff4e1
```

**Diagram: Sequential Phase Execution Pipeline**

### Phase Descriptions

#### 1. Demand Analysis
-   **Agents**: CEO, CPO (Chief Product Officer)
-   **Purpose**: Analyze user requirements, clarify ambiguities, define project scope
-   **Artifacts**: Requirements specification, modality decision (CLI/GUI/Web)

#### 2. Designing
-   **Agents**: CEO, CTO, Designer
-   **Purpose**: Create system architecture, design UI/UX, plan component structure
-   **Artifacts**: System design document, file structure, UI mockups

#### 3. Coding
-   **Agents**: CTO, Programmer
-   **Purpose**: Implement the software according to design specifications
-   **Artifacts**: Source code files (Python, JavaScript, HTML, CSS, etc.)

#### 4. CodeReviewComment
-   **Agents**: Reviewer, Programmer
-   **Purpose**: Identify code issues, suggest improvements, ensure best practices
-   **Artifacts**: Review comments, issue list

#### 5. CodeReviewModification
-   **Agents**: Programmer
-   **Purpose**: Address review comments, fix identified issues
-   **Artifacts**: Updated source code

#### 6. Testing
-   **Agents**: Tester, Programmer
-   **Purpose**: Generate test cases, execute tests, identify bugs
-   **Artifacts**: Test files, bug reports

#### 7. TestErrorSummary & TestModification
-   **Agents**: Programmer, Tester
-   **Purpose**: Analyze test failures, fix bugs, re-run tests
-   **Artifacts**: Fixed code, passing tests

#### 8. EnvironmentDoc
-   **Agents**: CTO, Programmer
-   **Purpose**: Document environment setup, dependencies, installation steps
-   **Artifacts**: `requirements.txt`, setup instructions

#### 9. Manual
-   **Agents**: CTO, Programmer
-   **Purpose**: Create user manual and usage documentation
-   **Artifacts**: User manual, README

### Phase Configuration Structure

Each phase is defined in `ChatChainConfig.json` with this structure:

```
{
  "phase_name": {
    "assistant_role": "Programmer",
    "user_role": "CTO",
    "phase_prompt": "...",
    "max_turns": 3,
    "need_reflect": false
  }
}
```

**Sources:** [README.md:22-24](), [README-zh.md:22-24]()

---

## Comparison: ChatDev 1.0 vs. 2.0

Understanding the differences between versions is crucial for migration and historical context.

### Architectural Comparison

```mermaid
graph TB
    subgraph "ChatDev 1.0 Architecture"
        V1_USER["User<br/>run.py CLI"]
        V1_CONFIG["ChatChainConfig.json<br/>RoleConfig.json<br/>PhaseConfig.json"]
        V1_CHAIN["ChatChain<br/>Fixed Sequential Logic"]
        V1_PHASES["Hardcoded Phases<br/>Design → Code → Test → Doc"]
        V1_AGENTS["Fixed Agents<br/>CEO, CTO, Programmer,<br/>Designer, Tester, Reviewer"]
        V1_OUTPUT["WareHouse/<br/>Generated Software Only"]
        
        V1_USER --> V1_CONFIG
        V1_CONFIG --> V1_CHAIN
        V1_CHAIN --> V1_PHASES
        V1_PHASES --> V1_AGENTS
        V1_AGENTS --> V1_OUTPUT
    end
    
    subgraph "ChatDev 2.0 Architecture"
        V2_USER["User<br/>Web Console or SDK"]
        V2_CONFIG["YAML Workflows<br/>.env Variables"]
        V2_WORKFLOW["Workflow Engine<br/>DAG Orchestration"]
        V2_NODES["Configurable Nodes<br/>User-Defined Topology"]
        V2_AGENTS["Dynamic Agents<br/>Role Defined in YAML"]
        V2_OUTPUT["Multi-Domain Outputs<br/>Software, Charts, 3D, Videos, etc."]
        
        V2_USER --> V2_CONFIG
        V2_CONFIG --> V2_WORKFLOW
        V2_WORKFLOW --> V2_NODES
        V2_NODES --> V2_AGENTS
        V2_AGENTS --> V2_OUTPUT
    end
```

**Diagram: Architectural Evolution from 1.0 to 2.0**

### Feature Comparison Table

| Feature | ChatDev 1.0 | ChatDev 2.0 (DevAll) |
|:--------|:------------|:---------------------|
| **Configuration Format** | JSON files (`ChatChainConfig.json`) | YAML workflows (`yaml_instance/*.yaml`) |
| **Workflow Topology** | Fixed sequential chain | Arbitrary DAG defined in YAML |
| **Agent Roles** | 6 hardcoded roles | Unlimited user-defined roles |
| **Supported Domains** | Software development only | Data viz, 3D, games, research, video, software |
| **User Interface** | Command-line (`run.py`) | Web Console (Vue 3) + Python SDK |
| **Extensibility** | Requires code modification | YAML configuration + custom tools in `functions/` |
| **Tool Integration** | Limited to built-in capabilities | Custom tools via `@tool` decorator |
| **Memory System** | `ChatEnv` shared memory | Advanced memory backends (configurable) |
| **Execution Model** | Synchronous phase-by-phase | Asynchronous node execution with context flow |
| **Output Format** | Software projects in `WareHouse/` | Domain-specific artifacts (code, images, videos, etc.) |
| **Version Control** | Git mode (optional) | Not built-in (can be added via custom tools) |
| **Human Interaction** | Human-Agent-Interaction mode | Human-in-the-loop via Web Console |
| **Visualization** | Post-execution log viewer | Real-time workflow canvas and log streaming |

### Code Structure Comparison

| Aspect | ChatDev 1.0 Location | ChatDev 2.0 Location |
|:-------|:--------------------|:---------------------|
| Entry point | `run.py` | `server_main.py` (API) or `runtime.sdk.run_workflow` |
| Configuration | `ChatChainConfig.json`, `RoleConfig.json`, `PhaseConfig.json` | `yaml_instance/*.yaml`, `.env` |
| Agent definitions | Hardcoded in role classes | Defined in YAML node configurations |
| Phase/Node logic | `Phase` classes in codebase | `workflow/` orchestration engine |
| Shared memory | `ChatEnv` class | `runtime/` memory management |
| Output storage | `WareHouse/` directory | Workflow-specific output handling |

**Sources:** [README.md:1-308](), [README-zh.md:1-306]()

---

## Accessing Legacy Code

ChatDev 1.0 is maintained in a separate branch for historical reference and continued use.

### Branch Structure

```mermaid
graph LR
    MAIN["main branch<br/>ChatDev 2.0 (DevAll)<br/>Zero-code platform"]
    LEGACY["chatdev1.0 branch<br/>ChatDev 1.0<br/>Virtual Software Company"]
    MACNET["macnet branch<br/>MacNet Research<br/>DAG topology (2024)"]
    PUPPET["puppeteer branch<br/>Puppeteer Research<br/>RL orchestration (2025)"]
    
    MAIN -.->|"Historical reference"| LEGACY
    LEGACY -.->|"Informed evolution"| MAIN
    MACNET -.->|"DAG concepts"| MAIN
    PUPPET -.->|"RL concepts"| MAIN
```

**Diagram: Repository Branch Structure**

### How to Access ChatDev 1.0

To use or study ChatDev 1.0:

```bash
# Clone the repository
git clone https://github.com/OpenBMB/ChatDev.git
cd ChatDev

# Switch to legacy branch
git checkout chatdev1.0

# Follow ChatDev 1.0 installation instructions
# (typically Python dependencies in requirements.txt)
```

### Legacy Documentation

The `chatdev1.0` branch contains its own documentation:
-   **README**: Original usage instructions
-   **wiki.md**: Comprehensive guide to features (Git mode, Human mode, Art mode, etc.)
-   **WareHouse/**: Example generated projects
-   **online_log/**: Execution log examples

**Key Features Available in ChatDev 1.0:**

1.  **Basic Mode**: Standard software development
2.  **Git Mode**: Version control integration (`"git_management": "True"`)
3.  **Human Mode**: Human-in-the-loop review (`--config "Human"`)
4.  **Art Mode**: Designer agent generates images (`--config "Art"`)
5.  **Incremental Mode**: Develop on existing code (`--config "incremental" --path "[dir]"`)

**Sources:** [README.md:16](), [README-zh.md:16](), [README.md:65-97](), [README-zh.md:64-96]()

---

## Research Context and Publications

ChatDev 1.0 established the foundational paradigm for multi-agent collaboration in software development. Several research papers document its design and capabilities.

### Core ChatDev Paper

**Title**: "ChatDev: Communicative Agents for Software Development"  
**Authors**: Chen Qian, Wei Liu, Hongzhang Liu, et al.  
**Published**: 2023  
**arXiv**: [2307.07924](https://arxiv.org/abs/2307.07924)

**Key Contributions:**
-   Virtual software company metaphor for multi-agent systems
-   Phase-based sequential workflow for software development
-   Role specialization and communicative collaboration
-   Demonstration of end-to-end software generation from natural language

### Related Research (Informed ChatDev Evolution)

#### Experiential Co-Learning (ECL)
**arXiv**: [2312.17025](https://arxiv.org/abs/2312.17025) (2023)

-   Agents learn from past errors through shortcut-oriented experiences
-   Integrated into ChatDev 1.0 as an optional module
-   Reduces repetitive mistakes across development sessions

#### MacNet (Multi-Agent Collaboration Networks)
**arXiv**: [2406.07155](https://arxiv.org/abs/2406.07155) (2024)

-   Generalizes ChatDev's chain topology to arbitrary DAGs
-   Supports 1000+ agents without context overflow
-   Available in `macnet` branch, influenced ChatDev 2.0's workflow engine

#### Iterative Experience Refinement (IER)
**arXiv**: [2405.04219](https://arxiv.org/abs/2405.04219) (2024)

-   Enhanced learning approach for instructor-assistant agent pairs
-   Efficient task adaptation through experience propagation

#### Puppeteer
**arXiv**: [2505.19591](https://arxiv.org/abs/2505.19591) (2025)

-   RL-based central orchestrator for dynamic agent activation
-   Context-aware reasoning path construction
-   Influenced ChatDev 2.0's orchestration design

### Citation

To cite ChatDev 1.0 in academic work:

```bibtex
@article{chatdev,
    title = {ChatDev: Communicative Agents for Software Development},
    author = {Chen Qian and Wei Liu and Hongzhang Liu and Nuo Chen and Yufan Dang and Jiahao Li and Cheng Yang and Weize Chen and Yusheng Su and Xin Cong and Juyuan Xu and Dahai Li and Zhiyuan Liu and Maosong Sun},
    journal = {arXiv preprint arXiv:2307.07924},
    url = {https://arxiv.org/abs/2307.07924},
    year = {2023}
}
```

**Sources:** [README.md:263-303](), [README-zh.md:262-301]()

---

## Migration Considerations

Migrating from ChatDev 1.0 to ChatDev 2.0 requires understanding the conceptual and structural differences. For details, see [Migration to ChatDev 2.0](#11.4).

### Key Migration Challenges

| Migration Aspect | Consideration |
|:----------------|:--------------|
| **Workflow Topology** | ChatDev 1.0's linear chain must be converted to ChatDev 2.0's DAG node structure |
| **Agent Roles** | Fixed roles (CEO, CTO, etc.) must be redefined as YAML node configurations |
| **Phase Logic** | Phase completion criteria need to be expressed as context flow conditions |
| **Configuration** | JSON configs must be converted to YAML workflow definitions |
| **Custom Extensions** | Code modifications must be replaced with custom tools in `functions/` |
| **Memory Persistence** | `ChatEnv` state must be mapped to ChatDev 2.0's memory system |

### Migration Strategy

```mermaid
graph TB
    V1_WORKFLOW["ChatDev 1.0<br/>Existing Workflow"]
    
    subgraph "Analysis Phase"
        ANALYZE_PHASES["Identify Phases<br/>Extract from ChatChainConfig.json"]
        ANALYZE_AGENTS["Map Agent Roles<br/>Extract from RoleConfig.json"]
        ANALYZE_DEPS["Identify Dependencies<br/>Phase ordering, data flow"]
    end
    
    subgraph "Design Phase"
        DESIGN_NODES["Design Node Graph<br/>Convert phases to nodes"]
        DESIGN_CONTEXT["Define Context Flow<br/>Map data dependencies"]
        DESIGN_ROLES["Define Agent Roles<br/>Convert to YAML role definitions"]
    end
    
    subgraph "Implementation Phase"
        CREATE_YAML["Create YAML Workflow<br/>yaml_instance/custom.yaml"]
        ADD_TOOLS["Add Custom Tools<br/>functions/ if needed"]
        CONFIG_ENV["Configure Environment<br/>.env variables"]
    end
    
    subgraph "Validation Phase"
        TEST_WORKFLOW["Test Workflow<br/>Compare outputs with 1.0"]
        ITERATE["Iterate and Refine<br/>Adjust node parameters"]
    end
    
    V1_WORKFLOW --> ANALYZE_PHASES
    V1_WORKFLOW --> ANALYZE_AGENTS
    V1_WORKFLOW --> ANALYZE_DEPS
    
    ANALYZE_PHASES --> DESIGN_NODES
    ANALYZE_AGENTS --> DESIGN_ROLES
    ANALYZE_DEPS --> DESIGN_CONTEXT
    
    DESIGN_NODES --> CREATE_YAML
    DESIGN_ROLES --> CREATE_YAML
    DESIGN_CONTEXT --> CREATE_YAML
    
    CREATE_YAML --> ADD_TOOLS
    ADD_TOOLS --> CONFIG_ENV
    CONFIG_ENV --> TEST_WORKFLOW
    TEST_WORKFLOW --> ITERATE
    ITERATE -.-> CREATE_YAML
```

**Diagram: Migration Process from ChatDev 1.0 to 2.0**

### Example: Recreating ChatDev 1.0 in 2.0

ChatDev 2.0 includes `ChatDev_v1.yaml` that **recreates the ChatDev 1.0 workflow** using the new system:

**ChatDev 1.0 Original Structure:**
```
run.py --task "Build calculator" --config "Default"
  ↓
DemandAnalysis → Designing → Coding → CodeReview → Testing → Documentation
  (Fixed in ChatChainConfig.json)
```

**ChatDev 2.0 Equivalent:**
```yaml
# yaml_instance/ChatDev_v1.yaml
nodes:
  - id: demand_analysis
    type: agent_node
    agent_role: "CEO and Product Manager"
    # ... parameters
  
  - id: designing
    type: agent_node
    agent_role: "CTO and Architect"
    # ... parameters
  
  - id: coding
    type: agent_node
    agent_role: "Programmer"
    # ... parameters

context_flow:
  - source: demand_analysis
    target: designing
  - source: designing
    target: coding
  # ...
```

**Usage:**
```python
from runtime.sdk import run_workflow

result = run_workflow(
    yaml_file="yaml_instance/ChatDev_v1.yaml",
    task_prompt="Build a calculator application"
)
```

This demonstrates how ChatDev 1.0's fixed workflow can be expressed as a configurable YAML workflow in 2.0.

**Sources:** [README.md:202-203](), [README-zh.md:200-201]()

---

## When to Use ChatDev 1.0

Despite the availability of ChatDev 2.0, there are scenarios where ChatDev 1.0 may be appropriate:

### Use ChatDev 1.0 When:

1.  **Reproducing Research Results**: Academic work citing the original ChatDev paper
2.  **Software-Only Projects**: No need for multi-domain capabilities
3.  **Established Workflows**: Existing integrations or customizations built on 1.0
4.  **Simpler Setup**: Prefer JSON configuration over YAML + web stack
5.  **Historical Study**: Learning about the evolution of multi-agent systems

### Use ChatDev 2.0 When:

1.  **Multi-Domain Tasks**: Data visualization, 3D generation, research, etc.
2.  **Custom Workflows**: Need non-sequential agent collaboration patterns
3.  **Visual Design**: Prefer drag-and-drop workflow construction
4.  **Extensibility**: Frequently add new tools or integrations
5.  **Production Deployment**: Need API access, monitoring, and real-time feedback

### Maintenance Status

-   **ChatDev 1.0** (`chatdev1.0` branch): Maintenance mode, critical bug fixes only
-   **ChatDev 2.0** (`main` branch): Active development, new features, community support

**Sources:** [README.md:26](), [README-zh.md:26]()

---

## Summary

ChatDev 1.0 established the foundational paradigm for communicative agent collaboration in software development. Its Virtual Software Company model, with specialized agents (CEO, CTO, Programmer, Designer, Tester, Reviewer) operating in sequential phases (Design → Coding → Testing → Documentation), demonstrated the feasibility of LLM-powered autonomous software development.

**Key Takeaways:**

-   **Historical Significance**: ChatDev 1.0 pioneered role-based multi-agent collaboration for software development
-   **Fixed Architecture**: Hardcoded agents and sequential phases optimized for software projects
-   **Research Foundation**: Informed subsequent research (MacNet, IER, Puppeteer) that shaped ChatDev 2.0
-   **Legacy Access**: Available in `chatdev1.0` branch for continued use and study
-   **Migration Path**: ChatDev 2.0 provides `ChatDev_v1.yaml` as a reference for migration

For new projects, ChatDev 2.0 is recommended due to its flexibility, multi-domain support, and modern architecture. However, ChatDev 1.0 remains valuable for understanding the evolution of multi-agent systems and for specific use cases where its simpler, software-focused model is appropriate.

**Related Documentation:**
-   For ChatDev 2.0 architecture, see [System Architecture Overview](#1.4)
-   For workflow configuration in 2.0, see [YAML Configuration Format](#6.1)
-   For detailed migration steps, see [Migration to ChatDev 2.0](#11.4)

**Sources:** [README.md:1-308](), [README-zh.md:1-306]()

---

