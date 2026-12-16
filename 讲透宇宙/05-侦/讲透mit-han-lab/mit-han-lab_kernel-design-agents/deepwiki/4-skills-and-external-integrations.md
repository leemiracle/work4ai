<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/kernel-design-agents · page 4 Skills and External Integrations · fetched 2026-11-19 -->

# Skills and External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



The Kernel Design Agents (KDA) framework extends the capabilities of the Claude Code environment through a modular **Skills** architecture. These skills allow the agent to interact with specialized external tools—such as hardware profilers and domain-specific knowledge bases—that are essential for optimizing high-performance CUDA kernels.

By linking these skills into the agent's environment, the agent gains the ability to execute complex terminal commands, parse hardware-specific report formats, and query curated optimization strategies without manual human intervention.

### The Skills Framework

KDA utilizes the Claude Code skill system, which allows the agent to discover and use tools located in the `~/.claude/skills` directory. The repository bundles these capabilities as Git submodules to ensure version consistency across different research environments.

#### Interaction Model
The agent transitions from "Natural Language Space" (interpreting the Task Contract) to "Code Entity Space" (executing tools) by invoking specific skill commands.

| Component | Role | Code Entity / Path |
| :--- | :--- | :--- |
| **NCU Profiling** | Collects hardware metrics from GPU kernels. | `skills/ncu-report-skill` |
| **KernelWiki** | Provides a RAG-capable domain knowledge base. | `skills/KernelWiki` |
| **Humanize** | Converts natural language drafts to executable plans. | `PolyArch/humanize` |

**Sources:**
- [.gitmodules:1-6]()
- [README.md:23-32]()

---

### External Integrations Overview

#### 4.1 ncu-report-skill: NCU Profiling Integration
The `ncu-report-skill` is a critical integration that allows the agent to interface with **NVIDIA Nsight Compute (NCU)**. Performance-sensitive kernel development requires more than just execution time; it requires deep visibility into memory throughput, compute utilization, and occupancy. This skill enables the agent to:
1. Trigger NCU profiling runs on specific kernel implementations.
2. Parse the resulting `.ncu-rep` files into a human-readable (and agent-readable) format.
3. Use the profiling evidence to make data-driven decisions during the **Promotion** phase of the workflow.

For details, see [ncu-report-skill: NCU Profiling Integration](#4.1).

**Sources:**
- [.gitmodules:4-6]()
- [README.md:25-25]()

#### 4.2 KernelWiki: Domain Knowledge Skill
`KernelWiki` serves as the agent's specialized library for GPU optimization. While general-purpose LLMs have broad coding knowledge, they often lack the specific, high-frequency updates or niche optimization tricks required for SOTA (State-of-the-Art) kernel performance. This skill provides:
- Curated documentation on CUDA optimization patterns.
- Hardware-specific constraints and architectural details.
- A searchable reference that the agent queries during the **Research and Drafting** phase.

For details, see [KernelWiki: Domain Knowledge Skill](#4.2).

**Sources:**
- [.gitmodules:1-3]()
- [README.md:26-26]()

#### 4.3 Humanize Plugin
Unlike the submodules which provide domain-specific data, the `humanize` plugin (developed by PolyArch) is a workflow-enhancement tool. It bridges the gap between the agent's initial brainstorming and execution.
- **Input:** `docs/draft.md` (A high-level natural language description of the proposed optimization).
- **Output:** `docs/plan.md` (An executable, structured plan that the agent can follow step-by-step).
- **Installation:** This is installed via the Claude Code `/plugin` marketplace rather than a Git link.

For details, see [Humanize Plugin](#4.3).

**Sources:**
- [README.md:34-39]()
- [README.md:47-48]()

---

### System Architecture: From Prompt to Skill

The following diagram illustrates how the agent moves from the instructions provided in `prompts/basic-flow.md` to utilizing external skills in the implementation workspace.

**Workflow Integration Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["prompts/basic-flow.md"] --> B["Task Contract"]
        B --> C["docs/draft.md"]
    end

    subgraph "Claude Code Environment"
        D["Skill Discovery (~/.claude/skills)"]
        E["/plugin marketplace"]
    end

    subgraph "Code Entity Space (External Tools)"
        C -->|"/plugin: humanize"| F["docs/plan.md"]
        F -->|"/skill: ncu-report-skill"| G["profile/*.ncu-rep"]
        F -->|"/skill: KernelWiki"| H["Optimization Reference"]
    end

    G --> I["candidates.jsonl"]
    H --> C
```

**Sources:**
- [README.md:23-39]()
- [README.md:46-50]()
- [README.md:58-68]()

### Integration Setup
To enable these capabilities, the submodules must be initialized and symlinked into the standard Claude Code configuration path.

```bash
# Initialize submodules
git submodule update --init --recursive

# Link skills to Claude Code environment
mkdir -p ~/.claude/skills
ln -s "$(pwd)/skills/ncu-report-skill" ~/.claude/skills/ncu-report-skill
ln -s "$(pwd)/skills/KernelWiki" ~/.claude/skills/KernelWiki
```

**Sources:**
- [README.md:19-26]()

---

