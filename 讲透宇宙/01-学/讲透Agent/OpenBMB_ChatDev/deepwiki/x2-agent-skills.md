<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page Agent Skills · fetched 2026-11-13 -->

# Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/greeting-demo/SKILL.md](.agents/skills/greeting-demo/SKILL.md)
- [.agents/skills/python-scratchpad/SKILL.md](.agents/skills/python-scratchpad/SKILL.md)
- [.agents/skills/python-scratchpad/references/examples.md](.agents/skills/python-scratchpad/references/examples.md)
- [.agents/skills/rest-api-caller/SKILL.md](.agents/skills/rest-api-caller/SKILL.md)
- [.agents/skills/rest-api-caller/references/examples.md](.agents/skills/rest-api-caller/references/examples.md)
- [entity/configs/node/skills.py](entity/configs/node/skills.py)
- [runtime/node/agent/skills/manager.py](runtime/node/agent/skills/manager.py)
- [yaml_instance/skills.yaml](yaml_instance/skills.yaml)

</details>



Agent Skills in ChatDev provide a mechanism for agents to discover and utilize specialized capabilities defined in external Markdown files. This system allows for modular, reusable, and context-aware behaviors that agents can activate to perform specific tasks, often involving tool usage or structured responses. This page details the skill manager, the configuration schema for skills, the structure of skill packages, and how they are used within workflows.

## Skill Manager

The `AgentSkillManager` class [runtime/node/agent/skills/manager.py:113-131]() is responsible for discovering, loading, and managing agent skills. It scans a predefined directory (`.agents/skills`) for skill definitions, parses their metadata, and provides methods for agents to access and activate these skills.

### Skill Discovery

Skills are discovered by iterating through subdirectories within the `DEFAULT_SKILLS_ROOT` (`.agents/skills`) [runtime/node/agent/skills/manager.py:135-144](). Each subdirectory is expected to contain a `SKILL.md` file [runtime/node/agent/skills/manager.py:137](). The `parse_skill_file` function [runtime/node/agent/skills/manager.py:33-63]() extracts metadata from the YAML frontmatter of these `SKILL.md` files.

The `discover()` method [runtime/node/agent/skills/manager.py:132-144]() performs this scan and caches the results. It can be filtered by an `allow` list of skill names [runtime/node/agent/skills/manager.py:138]() and checks for compatibility based on available tools [runtime/node/agent/skills/manager.py:140]().

### Skill Metadata

Each skill is represented by a `SkillMetadata` dataclass [runtime/node/agent/skills/manager.py:22-31](), which encapsulates:
- `name`: The unique identifier for the skill.
- `description`: A brief explanation of the skill's purpose.
- `skill_dir`: The path to the skill's directory.
- `skill_file`: The path to the `SKILL.md` file.
- `frontmatter`: The parsed YAML frontmatter.
- `allowed_tools`: A tuple of tool names that the skill is allowed to use.
- `compatibility`: A mapping of compatibility requirements.

### Skill Activation

When an agent decides to use a skill, it calls `activate_skill(skill_name)` [runtime/node/agent/skills/manager.py:173-178](). This method retrieves the `SkillMetadata` and reads the content of the `SKILL.md` file, caching it for subsequent access. The content of the `SKILL.md` file, including its instructions and rules, is then provided to the agent to guide its behavior.

```mermaid
graph TD
    subgraph "Agent Skill Manager"
        A[AgentSkillManager] --> B{discover()};
        B --> C{DEFAULT_SKILLS_ROOT (.agents/skills)};
        C -- Iterates directories --> D[Skill Directory];
        D -- Contains --> E[SKILL.md];
        E -- parse_skill_file() --> F[SkillMetadata];
        F -- Filtered by 'allow' list --> G[Cached Skills (by name)];
        A --> H{activate_skill(skill_name)};
        H -- Retrieves --> F;
        H -- Reads content --> E;
        H -- Caches content --> I[Skill Content Cache];
    end
    subgraph "SKILL.md Structure"
        J[SKILL.md] -- "YAML Frontmatter" --> K{name, description, allowed-tools, compatibility};
        J -- "Markdown Content" --> L[Instructions, Rules, Examples];
    end
    G -- Provides metadata --> AgentNodeExecutor;
    I -- Provides content --> AgentNodeExecutor;
```
**Diagram: Agent Skill Manager Overview**
Sources: [runtime/node/agent/skills/manager.py:1-309](), [entity/configs/node/skills.py:20-21]()

## Skills Configuration Schema

Agent skills are configured within the agent node's definition in a workflow YAML file. The `AgentSkillsConfig` dataclass [entity/configs/node/skills.py:120-122]() defines the structure for enabling and allowing specific skills for an agent.

```python
@dataclass
class AgentSkillsConfig(BaseConfig):
    enabled: bool = False
    allow: List[str] = field(default_factory=list)
```
Sources: [entity/configs/node/skills.py:120-122]()

- `enabled`: A boolean flag to enable or disable skill discovery and usage for the agent [entity/configs/node/skills.py:125-133]().
- `allow`: An optional list of skill names that the agent is permitted to use [entity/configs/node/skills.py:134-142](). If this list is empty, all discovered skills are allowed.

The `AgentSkillSelectionConfig` [entity/configs/node/skills.py:67-70]() is used internally to represent individual skill selections, primarily for UI generation and validation. It includes a `name` field [entity/configs/node/skills.py:71-77]() which is populated with discovered skill names. The `field_specs()` method [entity/configs/node/skills.py:89-116]() dynamically populates the `enum` and `enum_options` for the `name` field with the names and descriptions of skills found in the `DEFAULT_SKILLS_ROOT` [entity/configs/node/skills.py:95-100](). This allows the frontend to present a dropdown of available skills.

```mermaid
graph TD
    subgraph "Agent Configuration"
        A[Agent Node Config] --> B[skills: AgentSkillsConfig];
        B --> C{enabled: bool};
        B --> D[allow: List<AgentSkillSelectionConfig>];
    end
    subgraph "AgentSkillSelectionConfig"
        D --> E[name: str];
        E -- "Dynamically populated by _discover_default_skills()" --> F[Discovered Skill Names];
    end
    subgraph "Skill Discovery Process"
        F -- "Scans" --> G[DEFAULT_SKILLS_ROOT (.agents/skills)];
        G -- "Finds" --> H[SKILL.md files];
        H -- "_parse_frontmatter()" --> I[Skill Name & Description];
    end
```
**Diagram: Agent Skills Configuration Flow**
Sources: [entity/configs/node/skills.py:120-122](), [entity/configs/node/skills.py:67-70](), [entity/configs/node/skills.py:89-116](), [entity/configs/node/skills.py:22-45]()

## `.agents/skills` SKILL.md Packages

Skill packages are directories located under `.agents/skills`. Each directory represents a single skill and must contain a `SKILL.md` file. This Markdown file defines the skill's metadata in a YAML frontmatter block and provides detailed instructions for the agent in its Markdown content.

### `SKILL.md` Structure

A `SKILL.md` file begins with a YAML frontmatter block, delimited by `---`, followed by Markdown content.

```markdown
---
name: <skill-name>
description: <brief-description>
allowed-tools: <space-separated-list-of-tools> # Optional
compatibility: <key-value-pairs> # Optional
---

# Skill Title

Detailed instructions, rules, and examples for the agent.
```

- **`name`**: (Required) The unique name of the skill. This must match the skill directory's name [runtime/node/agent/skills/manager.py:47-50]().
- **`description`**: (Required) A short description of what the skill does [runtime/node/agent/skills/manager.py:43-46]().
- **`allowed-tools`**: (Optional) A space-separated list of tool names that this skill is permitted to use [runtime/node/agent/skills/manager.py:52](). This helps in guiding the agent's tool selection.
- **`compatibility`**: (Optional) A mapping of key-value pairs for compatibility checks [runtime/node/agent/skills/manager.py:53]().

The Markdown content following the frontmatter provides the agent with detailed instructions, rules, and examples on how to effectively use the skill. This content is read and provided to the agent when the skill is activated.

### Example Skill Packages

ChatDev includes several built-in skill packages:

#### `python-scratchpad`
This skill enables agents to use Python for calculations, data transformations, and script-based validation.
- **`SKILL.md`**: [.agents/skills/python-scratchpad/SKILL.md]()
  - `name`: `python-scratchpad`
  - `description`: "Use the existing Python execution tools as a scratchpad for calculations, data transformation, and quick script-based validation."
  - `allowed-tools`: `execute_code` [.agents/skills/python-scratchpad/SKILL.md:4]()
  - Instructions emphasize using `execute_code` for short, task-specific Python scripts.
- **`references/examples.md`**: [.agents/skills/python-scratchpad/references/examples.md]()
  - Provides examples for summing numbers, JSON transformation, word counting, and regex testing using Python.

#### `greeting-demo`
A simple skill for demonstration purposes, showing how an agent can activate a skill and follow specific output formatting rules.
- **`SKILL.md`**: [.agents/skills/greeting-demo/SKILL.md]()
  - `name`: `greeting-demo`
  - `description`: "Greet the user in a distinctive, easy-to-verify format for skill activation demos."
  - Instructions specify a unique prefix (`GREETING-SKILL-ACTIVE:`) for the greeting [.agents/skills/greeting-demo/SKILL.md:12]().

#### `rest-api-caller`
This skill allows agents to call REST APIs, parse JSON responses, and report relevant fields.
- **`SKILL.md`**: [.agents/skills/rest-api-caller/SKILL.md]()
  - `name`: `rest-api-caller`
  - `description`: "Call REST APIs from Python, parse JSON responses, and report the useful fields back to the user."
  - `allowed-tools`: `execute_code` [.agents/skills/rest-api-caller/SKILL.md:4]()
  - Instructions guide the agent on using `requests` library, handling authentication, and parsing responses.
- **`references/examples.md`**: [.agents/skills/rest-api-caller/references/examples.md]()
  - Provides Python code examples for public GET requests, authenticated GET requests with bearer tokens, and GET requests with query parameters.

## `skills.yaml` Usage

The `yaml_instance/skills.yaml` [yaml_instance/skills.yaml:1-39]() workflow demonstrates how to integrate skills into an agent's configuration. In this example, an agent named `Qwerty` is configured to use skills.

```yaml
    - id: Qwerty
      type: agent
      config:
        name: gpt-4o
        provider: openai
        role: Use any available tools or skills - notify if none are available
        # ... other agent config ...
        tooling:
          - type: function
            config:
              tools:
                - name: code_executor:All # Agent has access to code execution
        # ... other agent config ...
        skills:
          enabled: true
          allow:
            - name: python-scratchpad
            - name: rest-api-caller
```
Sources: [yaml_instance/skills.yaml:8-31]()

- The `skills` block within the agent's `config` enables skill usage [yaml_instance/skills.yaml:27]().
- The `allow` list specifies which skills the agent is permitted to use. In this case, `python-scratchpad` and `rest-api-caller` are explicitly allowed [yaml_instance/skills.yaml:29-30]().
- The agent is also configured with the `code_executor:All` tool [yaml_instance/skills.yaml:21](), which is a prerequisite for skills like `python-scratchpad` and `rest-api-caller` that rely on code execution.

When this workflow is executed, the `Qwerty` agent will have access to the instructions and capabilities defined in the `python-scratchpad` and `rest-api-caller` skills, allowing it to dynamically decide when to activate them based on the task at hand.

```mermaid
graph TD
    A[Workflow YAML (skills.yaml)] --> B[Agent Node Configuration];
    B --> C[Agent Config];
    C --> D[skills: AgentSkillsConfig];
    D -- "enabled: true" --> E[Skill Manager Activation];
    D -- "allow: [python-scratchpad, rest-api-caller]" --> F[Allowed Skills Filter];
    C --> G[tooling: code_executor:All];
    E --> H[AgentSkillManager.discover()];
    F --> H;
    H -- "Discovered & Allowed" --> I[Available Skills for Agent];
    I -- "Agent decides to use skill" --> J[AgentSkillManager.activate_skill(skill_name)];
    J -- "Provides SKILL.md content" --> K[Agent's Context/Prompt];
    K -- "Agent uses instructions & tools" --> L[Task Execution];
```
**Diagram: `skills.yaml` Workflow and Agent Interaction**
Sources: [yaml_instance/skills.yaml:1-39](), [runtime/node/agent/skills/manager.py:132-144](), [runtime/node/agent/skills/manager.py:173-178]()

---

