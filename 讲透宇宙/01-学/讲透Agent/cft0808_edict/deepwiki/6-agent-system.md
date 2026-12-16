<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 6 Agent System · fetched 2026-11-13 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/bingbu/SOUL.md](agents/bingbu/SOUL.md)
- [agents/gongbu/SOUL.md](agents/gongbu/SOUL.md)
- [agents/groups/liubu.md](agents/groups/liubu.md)
- [agents/hubu/SOUL.md](agents/hubu/SOUL.md)
- [agents/libu/SOUL.md](agents/libu/SOUL.md)
- [agents/libu_hr/SOUL.md](agents/libu_hr/SOUL.md)
- [agents/menxia/SOUL.md](agents/menxia/SOUL.md)
- [agents/shangshu/SOUL.md](agents/shangshu/SOUL.md)
- [agents/taizi/SOUL.md](agents/taizi/SOUL.md)
- [agents/xingbu/SOUL.md](agents/xingbu/SOUL.md)
- [agents/zhongshu/SOUL.md](agents/zhongshu/SOUL.md)

</details>



## Purpose and Scope

This page provides a system-level overview of the 12 AI agents that implement the Three Departments and Six Ministries (三省六部) architecture in Edict. It covers agent roles, workspace structure, configuration files, permission matrix, and lifecycle management.

For detailed documentation of individual agents, see:
- Agent workspace structure and SOUL.md format: [Agent Architecture Overview](#6.1)
- Specific agent protocols: [Taizi (太子) — Crown Prince Triage Agent](#6.2), [Zhongshu (中书省) — Planning Department](#6.3), [Menxia (门下省) — Review Department](#6.4), [Shangshu (尚书省) — Dispatch Department](#6.5), [Six Ministries (六部) — Execution Agents](#6.6), [Zaochao (早朝官) — Daily Briefing Agent](#6.7)
- Skills management: [Skills Architecture](#8.1)
- Installation and registration process: [Installation Process (install.sh)](#11.1)

---

## The 12 Agents

Edict implements a hierarchical agent system based on the Tang Dynasty administrative structure. Each agent is a specialized OpenClaw agent with a dedicated workspace, personality file (`SOUL.md`), and skill set.

### Agent Roster

| Role | Agent ID | Chinese Name | Primary Responsibility | Department |
|------|----------|--------------|------------------------|------------|
| **Crown Prince** | `taizi` | 太子 | Message triage and intent detection | Triage Layer |
| **Central Secretariat** | `zhongshu` | 中书省 | Planning and task decomposition | Three Departments |
| **Chancellery** | `menxia` | 门下省 | Review and approval with veto power | Three Departments |
| **Dept of State Affairs** | `shangshu` | 尚书省 | Dispatch coordination and aggregation | Three Departments |
| **Ministry of Revenue** | `hubu` | 户部 | Data processing and financial analysis | Six Ministries |
| **Ministry of Rites** | `libu` | 礼部 | Documentation and technical writing | Six Ministries |
| **Ministry of War** | `bingbu` | 兵部 | Engineering implementation and architecture | Six Ministries |
| **Ministry of Justice** | `xingbu` | 刑部 | Quality assurance and testing | Six Ministries |
| **Ministry of Works** | `gongbu` | 工部 | Infrastructure and CI/CD | Six Ministries |
| **Ministry of Personnel** | `libu_hr` | 吏部 | Agent management and HR | Six Ministries |
| **Morning Briefing** | `zaochao` | 早朝官 | News aggregation and daily briefing | Support |

**Sources:** [agents/taizi/SOUL.md:1-10](), [agents/shangshu/SOUL.md:17-24](), [agents/bingbu/SOUL.md:1-12]()

---

## Agent Hierarchy and Workflow

The following diagram shows the complete agent hierarchy and task flow path through the system, bridging Natural Language intent to the Code Execution space:

### System Interaction Diagram

```mermaid
graph TD
    USER["👑 Emperor/User<br/>(Feishu/Telegram)"]
    
    subgraph TriageLayer ["Triage Layer (Natural Language Space)"]
        TAIZI["太子 taizi<br/>taizi/SOUL.md<br/>Triage & Task Creation"]
    end

    subgraph ThreeDepartments ["Three Departments (Coordination Space)"]
        ZHONGSHU["中书省 zhongshu<br/>zhongshu/SOUL.md<br/>Planning"]
        MENXIA["门下省 menxia<br/>menxia/SOUL.md<br/>Review & Veto"]
        SHANGSHU["尚书省 shangshu<br/>shangshu/SOUL.md<br/>Dispatch"]
    end

    subgraph SixMinistries ["Six Ministries (Code Entity Space)"]
        BINGBU["兵部 bingbu<br/>Engineering Implementation"]
        GONGBU["工部 gongbu<br/>Infrastructure/DevOps"]
        XINGBU["刑部 xingbu<br/>QA/Testing"]
        HUBU["户部 hubu<br/>Data/Finance"]
        LIBU["礼部 libu<br/>Docs/UI"]
        LIBU_HR["吏部 libu_hr<br/>Agent Mgmt"]
    end
    
    USER -->|"Natural Language Command"| TAIZI
    TAIZI -->|"python3 kanban_update.py create"| ZHONGSHU
    ZHONGSHU -->|"subagent call"| MENXIA
    MENXIA --"封驳 Reject"--> ZHONGSHU
    MENXIA --"准奏 Approve"--> SHANGSHU
    SHANGSHU -->|"Dispatch Subtasks"| BINGBU & GONGBU & XINGBU & HUBU & LIBU & LIBU_HR
    BINGBU & GONGBU & XINGBU & HUBU & LIBU & LIBU_HR -->|"Update Kanban State"| SHANGSHU
    SHANGSHU -->|"Final Result"| ZHONGSHU
    ZHONGSHU -->|"python3 kanban_update.py done"| TAIZI
    TAIZI -->|"Feishu Reply"| USER
```

**Sources:** [agents/taizi/SOUL.md:5-10](), [agents/zhongshu/SOUL.md:24-68](), [agents/shangshu/SOUL.md:9-41]()

---

## Agent Architecture Components

### Workspace Directory Structure

Each agent has an independent workspace at `~/.openclaw/workspace-<agent-id>/`. The workspace contains configuration files, personality definitions, skills, and runtime data.

```mermaid
graph TB
    subgraph Workspace ["~/.openclaw/workspace-bingbu/"]
        SOUL["SOUL.md<br/>Personality & Protocols"]
        SKILLS["skills/<br/>Agent Capabilities"]
        DATA_LINK["data/ → symlink<br/>edict/data/"]
        SCRIPT_LINK["scripts/ → symlink<br/>edict/scripts/"]
        SESSIONS["sessions/<br/>sessions.json"]
    end
    
    subgraph Codebase ["Project Repository (edict/)"]
        SCRIPTS_DIR["scripts/kanban_update.py<br/>sync_agent_config.py"]
        DATA_DIR["data/kanban.json<br/>officials_stats.json"]
    end

    DATA_LINK -.->|"Points to"| DATA_DIR
    SCRIPT_LINK -.->|"Points to"| SCRIPTS_DIR
    
    SOUL ---|"Role Definition"| BINGBU_ROLE["Engineering & Architecture"]
```

**Sources:** [agents/zhongshu/SOUL.md:9-15](), [agents/bingbu/SOUL.md:24-27]()

### SOUL.md Personality Files

Each agent's behavior is defined by a `SOUL.md` file. During installation, these are deployed to the corresponding workspace directories.

**Key SOUL.md Sections:**

| Section | Purpose | Reference |
|---------|---------|-----------|
| **Core Workflow** | Mandatory sequential steps (e.g., 4 steps for Zhongshu) | [agents/zhongshu/SOUL.md:24-68]() |
| **Subagent Protocol** | Rules for calling other agents and returning results | [agents/shangshu/SOUL.md:3-5]() |
| **Kanban Operations** | Mandatory `python3 scripts/kanban_update.py` commands | [agents/bingbu/SOUL.md:24-46]() |
| **Progress Reporting** | Mandatory `progress` updates for real-time visibility | [agents/zhongshu/SOUL.md:103-138]() |
| **Tone & Style** | Personality traits (e.g., "Engineering-oriented" for Bingbu) | [agents/bingbu/SOUL.md:94-95]() |

**Sources:** [agents/zhongshu/SOUL.md:1-156](), [agents/bingbu/SOUL.md:1-96]()

---

## Agent Communication and Workflow Patterns

### Subagent Calling Pattern
Agents in Edict primarily communicate via **subagent calls**. Unlike standard session messaging, a subagent call is a synchronous request where the caller waits for the callee to return a result.

- **Zhongshu** calls **Menxia** for review [agents/zhongshu/SOUL.md:43-51]()
- **Zhongshu** calls **Shangshu** for execution [agents/zhongshu/SOUL.md:53-61]()
- **Shangshu** calls **Six Ministries** for specific tasks [agents/shangshu/SOUL.md:26-33]()

### The Progress Reporting Requirement
To ensure visibility on the Dashboard (军机处), every agent is strictly required to report their internal state using the `progress` command.

```bash
# Example from Bingbu (Ministry of War)
python3 scripts/kanban_update.py progress JJC-xxx "正在分析代码结构，确定修改方案" "分析需求🔄|设计方案|编码实现|测试验证|提交成果"
```

**Sources:** [agents/bingbu/SOUL.md:55-76](), [agents/zhongshu/SOUL.md:103-138]()

---

## Agent Summary Table

| Agent ID | Call Type | Key Commands | Veto Power |
|----------|-----------|--------------|------------|
| `taizi` | Main | `kanban_update.py create` | No |
| `zhongshu` | Main | `kanban_update.py state/flow` | No |
| `menxia` | Subagent | `kanban_update.py state` | **Yes** (封驳) |
| `shangshu` | Subagent | `kanban_update.py done` | No |
| `liubu`* | Subagent | `kanban_update.py progress` | No |

*\*liubu refers to the six execution ministries (bingbu, gongbu, etc.)*

**Sources:** [agents/menxia/SOUL.md:57-87](), [agents/groups/liubu.md:1-37]()

---

## Agent Lifecycle and Registration

### Installation Process
The system is initialized by registering agents into the OpenClaw environment and linking shared resources.

1. **Workspace Provisioning:** Creating `~/.openclaw/workspace-<id>` for each of the 12 agents.
2. **SOUL Deployment:** Copying `agents/<id>/SOUL.md` to the workspace.
3. **Resource Symlinking:** Linking the central `edict/scripts` and `edict/data` to every workspace to allow `kanban_update.py` to function across all agents. [agents/zhongshu/SOUL.md:9-15]()
4. **Permission Enforcement:** Configuring the communication matrix in `openclaw.json` to prevent unauthorized lateral communication between ministries. [agents/bingbu/SOUL.md:51-52]()

**Sources:** [agents/zhongshu/SOUL.md:71-82](), [agents/groups/liubu.md:40-44]()

---

