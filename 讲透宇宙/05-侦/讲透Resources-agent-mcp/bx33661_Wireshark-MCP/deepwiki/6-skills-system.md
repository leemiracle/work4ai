<!-- source: DeepWiki mcp.deepwiki.com · repo bx33661/Wireshark-MCP · page 6 Skills System · fetched 2026-11-16 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/prompts/wireshark-traffic-analysis.prompt.md](.github/prompts/wireshark-traffic-analysis.prompt.md)
- [CLAUDE.md](CLAUDE.md)
- [scripts/sync_skills.py](scripts/sync_skills.py)
- [skills/manifest.json](skills/manifest.json)
- [skills/wireshark-traffic-analysis/SKILL.md](skills/wireshark-traffic-analysis/SKILL.md)
- [skills/wireshark-traffic-analysis/references/evidence-rubric.md](skills/wireshark-traffic-analysis/references/evidence-rubric.md)
- [skills/wireshark-traffic-analysis/references/playbooks.md](skills/wireshark-traffic-analysis/references/playbooks.md)
- [skills/wireshark-traffic-analysis/references/report-template.md](skills/wireshark-traffic-analysis/references/report-template.md)
- [src/wireshark_mcp/mcp_app.py](src/wireshark_mcp/mcp_app.py)
- [tests/test_skill_distribution.py](tests/test_skill_distribution.py)

</details>



The Skills System provides a structured framework for AI agents (such as Claude and GitHub Copilot) to perform professional-grade packet analysis. While the MCP tools provide the raw capability to interact with `tshark`, the Skills System encodes the domain expertise required to interpret that data, manage investigation workflows, and produce defensible reports.

## Overview of Skills

A "Skill" in this repository is a collection of Markdown-based documentation and rulesets designed to be ingested by LLMs as a "System Prompt" or "Project Knowledge." The primary skill, `wireshark-traffic-analysis`, guides the agent through the transition from raw packet data to structured network intelligence [skills/wireshark-traffic-analysis/SKILL.md:6-9]().

### Core Components
The system is organized into a canonical directory structure that is mirrored across various agent environments:

| Component | Purpose |
| :--- | :--- |
| `SKILL.md` | The entry point containing core workflow rules and analysis logic [skills/wireshark-traffic-analysis/SKILL.md:26-41](). |
| `playbooks.md` | Specific step-by-step procedures for Triage, Security, IR, and Troubleshooting [skills/wireshark-traffic-analysis/references/playbooks.md:1-11](). |
| `evidence-rubric.md` | Guidelines for assigning confidence labels (`confirmed`, `likely`, etc.) to findings [skills/wireshark-traffic-analysis/references/evidence-rubric.md:11-19](). |
| `report-template.md` | A standardized Markdown structure for final analysis delivery [skills/wireshark-traffic-analysis/references/report-template.md:5-49](). |

For details on the content of these files, see [Wireshark Traffic Analysis Skill](#6.1).

**Sources:** [skills/wireshark-traffic-analysis/SKILL.md:1-41](), [skills/wireshark-traffic-analysis/references/playbooks.md:1-11]()

---

## Skill Distribution Architecture

To ensure that different AI agents (Claude Desktop, GitHub Copilot, etc.) have access to the same canonical logic, the repository employs a synchronization pipeline. The source of truth resides in the `skills/` directory, which is then mirrored to hidden configuration directories used by specific tools.

### Natural Language to Code Mapping

The following diagram illustrates how high-level analysis concepts in the Skills System map to specific implementation entities in the codebase.

**Diagram: Skill-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Skills)"
        A["SKILL.md (Workflow)"]
        B["playbooks.md (Procedures)"]
        C["evidence-rubric.md (Confidence)"]
    end

    subgraph "Code Entity Space (Implementation)"
        D["wireshark_quick_analysis (Tool)"]
        E["wireshark_open_file (Entrypoint)"]
        F["ToolRegistry.register (Discovery)"]
        G["WiresharkMCP (FastMCP Subclass)"]
    end

    A -- "Invokes" --> E
    B -- "Sequences" --> D
    A -- "Guided by" --> G
    B -- "Uses" --> F
```
**Sources:** [skills/wireshark-traffic-analysis/SKILL.md:28-35](), [skills/wireshark-traffic-analysis/references/playbooks.md:18-24](), [src/wireshark_mcp/mcp_app.py:127-130]()

---

## Sync Pipeline (`sync_skills.py`)

The `scripts/sync_skills.py` utility is the backbone of the skill distribution system. It automates the mirroring of the `wireshark-traffic-analysis` directory and generates a `manifest.json` that tracks the location of skills across the project [scripts/sync_skills.py:10-14]().

### Distribution Flow
The pipeline ensures that changes made to the canonical skill are reflected in:
1.  `.github/skills/`: For GitHub Copilot and GitHub-native integrations [scripts/sync_skills.py:12]().
2.  `.claude/skills/`: For Claude Desktop and Claude Dev environments [scripts/sync_skills.py:13]().
3.  `wireshark_mcp/skills/`: For inclusion in the PyPI distribution package [skills/manifest.json:19]().

**Diagram: Sync Pipeline Flow**
```mermaid
graph LR
    subgraph "Source of Truth"
        SRC["/skills/wireshark-traffic-analysis/"]
    end

    subgraph "Automation"
        SYNC["sync_skills.py"]
        TEST["test_skill_distribution.py"]
    end

    subgraph "Destinations"
        GH[".github/skills/"]
        CL[".claude/skills/"]
        PKG["wireshark_mcp/skills/"]
    end

    SRC --> SYNC
    SYNC --> GH
    SYNC --> CL
    SYNC --> PKG
    SYNC -- "Generates" --> MAN["manifest.json"]
    TEST -- "Validates" --> MAN
    TEST -- "Verifies Mirror" --> GH
    TEST -- "Verifies Mirror" --> CL
```
**Sources:** [scripts/sync_skills.py:60-72](), [tests/test_skill_distribution.py:21-29](), [skills/manifest.json:4-11]()

For details on the manifest schema and bit-for-bit validation, see [Skill Distribution and Sync Pipeline](#6.2).

---

## Integration Points

The Skills System is integrated into the developer and agent experience via several entry points:

*   **Claude Repository Guide**: `CLAUDE.md` directs the agent to load the skill from the mirrored `.claude/` path [CLAUDE.md:1-3]().
*   **Copilot Instructions**: `.github/copilot-instructions.md` provides global context to Copilot, prioritizing the mirrored skill files [ .github/copilot-instructions.md:1-3]().
*   **MCP Prompts**: The system includes pre-defined prompts (e.g., `security_audit`, `incident_response`) that reference the skill logic to bootstrap an investigation [skills/wireshark-traffic-analysis/SKILL.md:97-105]().

**Sources:** [CLAUDE.md:1-12](), [.github/copilot-instructions.md:1-13](), [skills/wireshark-traffic-analysis/SKILL.md:97-105]()

---

