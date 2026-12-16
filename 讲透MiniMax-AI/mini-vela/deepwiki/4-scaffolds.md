<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mini-vela · page 4 Scaffolds · fetched 2026-12-14 -->

# Scaffolds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scaffolds/__init__.py](scaffolds/__init__.py)
- [scaffolds/base.py](scaffolds/base.py)

</details>



This page describes the scaffold abstraction layer: what scaffolds are, the contract every scaffold must fulfill, how the registry and factory work, and how to add a new scaffold. For implementation details of individual scaffolds, see [Claude Code Scaffold](#4.1), [Kilo Dev Scaffold](#4.2), and [Droid Scaffold](#4.3).

---

## What Is a Scaffold?

A scaffold is an adapter between the benchmark runner and a specific AI coding agent CLI tool (e.g., `claude`, `kilocode`, `droid`). Because each CLI tool has its own:

- environment variable requirements
- configuration file format
- command-line invocation syntax

...the scaffold encapsulates all of this tool-specific knowledge behind a uniform three-method interface. The benchmark runner ([3.2](#3.2)) calls these methods without knowing which CLI is underneath.

Each scaffold corresponds to a named entry in the task instance dataset. When `benchmark_runner.py` reads `case["scaffold"]["name"]`, it passes that name to `get_scaffold()` to get the correct implementation.

Sources: [scaffolds/base.py:1-10](), [scaffolds/__init__.py:1-18]()

---

## The `BaseScaffold` Contract

All scaffolds inherit from `BaseScaffold` ([scaffolds/base.py:30-103]()) and must implement exactly three abstract methods:

**Method contract diagram:**

```mermaid
classDiagram
    class BaseScaffold {
        <<abstract>>
        +name: str
        +get_docker_env(proxy_url, model) Dict~str,str~
        +get_setup_script(proxy_url, model) str
        +build_commands(queries, system_prompt, model) List~str~
        +__repr__() str
    }
    class ClaudeCodeScaffold {
        +name = "claudecode"
        +get_docker_env()
        +get_setup_script()
        +build_commands()
    }
    class KiloDevScaffold {
        +name = "kilo-dev"
        +get_docker_env()
        +get_setup_script()
        +build_commands()
    }
    class DroidScaffold {
        +name = "droid"
        +get_docker_env()
        +get_setup_script()
        +build_commands()
    }
    BaseScaffold <|-- ClaudeCodeScaffold
    BaseScaffold <|-- KiloDevScaffold
    BaseScaffold <|-- DroidScaffold
```

Sources: [scaffolds/base.py:30-104](), [scaffolds/__init__.py:29-33]()

### Method Descriptions

| Method | Signature | Purpose | Return type |
|---|---|---|---|
| `get_docker_env` | `(proxy_url, model=None)` | Returns env vars injected into the Docker container via `docker run -e` | `Dict[str, str]` |
| `get_setup_script` | `(proxy_url, model=None)` | Returns a shell script run inside the container before task commands | `str` |
| `build_commands` | `(queries, system_prompt=None, model=None)` | Returns one shell command string per user query in `queries` | `List[str]` |

All three methods accept `proxy_url` — the address of the LiteLLM proxy running on the host, typically `http://host.docker.internal:4000`. This is passed through to point each CLI tool at the intercepting proxy rather than the real upstream API.

Sources: [scaffolds/base.py:39-100]()

#### `get_docker_env`

Returns a flat dictionary of environment variable name→value pairs. The benchmark runner passes each entry to Docker as a `-e KEY=VALUE` flag. This is how each scaffold redirects the CLI's API calls to the proxy (e.g., by overriding `ANTHROPIC_BASE_URL`).

[scaffolds/base.py:39-55]()

#### `get_setup_script`

Returns a shell script string executed inside the container as the first step. Typical uses include installing the CLI via `npm install` or `curl`, and writing tool-specific JSON configuration files to expected locations (e.g., `~/.claude/settings.json`).

[scaffolds/base.py:57-75]()

#### `build_commands`

Takes a list of `queries` (from the task instance's `user_query` field) and returns a list of shell command strings of equal length. The first command typically initializes a session; subsequent commands typically continue the same session. The `model` parameter is passed directly to the CLI via a flag.

[scaffolds/base.py:77-100]()

---

## Registry and Factory (`scaffolds/__init__.py`)

The module uses a simple dict-based registry pattern. The registry maps scaffold name strings to their classes:

```
_REGISTRY = {
    "claudecode": ClaudeCodeScaffold,
    "kilo-dev":   KiloDevScaffold,
    "droid":      DroidScaffold,
}
```

[scaffolds/__init__.py:29-33]()

**How benchmark_runner.py uses the factory:**

```mermaid
sequenceDiagram
    participant BR as "benchmark_runner.py"
    participant F as "get_scaffold() [__init__.py]"
    participant R as "_REGISTRY [__init__.py]"
    participant S as "BaseScaffold subclass"
    BR->>F: "get_scaffold(case['scaffold']['name'])"
    F->>R: "_REGISTRY.get(name)"
    R-->>F: "ScaffoldClass"
    F->>S: "ScaffoldClass() [instantiate]"
    S-->>BR: "scaffold instance"
    BR->>S: "scaffold.get_docker_env(proxy_url, model)"
    BR->>S: "scaffold.get_setup_script(proxy_url, model)"
    BR->>S: "scaffold.build_commands(queries, system_prompt, model)"
```

Sources: [scaffolds/__init__.py:36-61]()

### `get_scaffold(name: str) -> BaseScaffold`

The primary public entry point. Looks up `name` in `_REGISTRY`, instantiates the class with no arguments, and returns the instance. Raises `ValueError` if `name` is not registered, including the list of available names in the error message.

[scaffolds/__init__.py:36-61]()

### `list_scaffolds() -> list[str]`

Returns `list(_REGISTRY.keys())` — the set of all registered scaffold names. Useful for validation or help text.

[scaffolds/__init__.py:64-71]()

---

## Supported Models

`scaffolds/base.py` defines two module-level constants that are re-exported from `scaffolds/__init__.py`:

| Constant | Value |
|---|---|
| `DEFAULT_MODEL` | `"claude-sonnet-4-5-20250929"` |
| `SUPPORTED_MODELS` | See table below |

[scaffolds/base.py:15-27]()

**`SUPPORTED_MODELS` list:**

| Model name | Provider |
|---|---|
| `claude-sonnet-4-5-20250929` | Anthropic (default) |
| `claude-opus-4-5-20251101` | Anthropic |
| `claude-haiku-4-5-20251001` | Anthropic |
| `gemini-3-pro` | Google Gemini |
| `deepseek-chat` | DeepSeek |

These names correspond directly to the `model_name` entries in `proxy/litellm_config.yaml`. Passing any of these to a scaffold's methods produces a command that the proxy can route correctly.

Sources: [scaffolds/base.py:15-27]()

---

## How the Scaffold Fits into Task Execution

The following diagram traces the data flow from a task instance through the scaffold layer to a running Docker container:

```mermaid
flowchart TD
    DS["OctoBench dataset record\ncase['scaffold']['name']"]
    GS["get_scaffold(name)\n[scaffolds/__init__.py]"]
    SC["BaseScaffold instance\n(ClaudeCodeScaffold / KiloDevScaffold / DroidScaffold)"]
    ENV["get_docker_env(proxy_url, model)\n→ Dict of -e KEY=VAL flags"]
    SETUP["get_setup_script(proxy_url, model)\n→ shell script string"]
    CMDS["build_commands(queries, system_prompt, model)\n→ List of CLI invocations"]
    DR["docker run\n--env-file ...\n[setup_script && cmd1 && cmd2]"]
    PROXY["LiteLLM Proxy :4000\n[proxy/start_proxy.py]"]

    DS --> GS
    GS --> SC
    SC --> ENV
    SC --> SETUP
    SC --> CMDS
    ENV --> DR
    SETUP --> DR
    CMDS --> DR
    DR -->|"API calls intercepted"| PROXY
```

Sources: [scaffolds/__init__.py:1-84](), [scaffolds/base.py:30-104]()

---

## Adding a New Scaffold

To integrate a new AI coding agent CLI, follow these steps (no existing files need to be modified except `__init__.py`):

1. **Create a new file** in `scaffolds/`, e.g., `scaffolds/my_agent.py`.
2. **Subclass `BaseScaffold`** and implement all three abstract methods:
   - Set `name` to the string that will appear in `case["scaffold"]["name"]`.
   - `get_docker_env`: return any env vars the CLI needs (API keys, base URLs).
   - `get_setup_script`: return a shell script that installs and configures the CLI.
   - `build_commands`: return one command per query, handling first-turn vs. continuation semantics.
3. **Register the class** in `scaffolds/__init__.py` by adding an entry to `_REGISTRY`:

   ```
   _REGISTRY["my-agent"] = MyAgentScaffold
   ```

   [scaffolds/__init__.py:29-33]()

4. Optionally, add the class to `__all__` in [scaffolds/__init__.py:75-84]().

If the new CLI uses a model name not already in `SUPPORTED_MODELS`, add the name to that list in [scaffolds/base.py:15-24]() and add a corresponding entry to `proxy/litellm_config.yaml`.

Sources: [scaffolds/__init__.py:1-18](), [scaffolds/base.py:15-27]()

---

