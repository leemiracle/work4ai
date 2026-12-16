<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 4 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/cli.mdx](docs/guides/cli.mdx)
- [docs/guides/overview.mdx](docs/guides/overview.mdx)
- [docs/sdk/configuration.mdx](docs/sdk/configuration.mdx)
- [mobilerun/config_example.yaml](mobilerun/config_example.yaml)
- [mobilerun/config_manager/config_manager.py](mobilerun/config_manager/config_manager.py)
- [mobilerun/config_manager/loader.py](mobilerun/config_manager/loader.py)
- [mobilerun/tools/driver/__init__.py](mobilerun/tools/driver/__init__.py)
- [mobilerun/tools/driver/visual_remote.py](mobilerun/tools/driver/visual_remote.py)
- [mobilerun/tools/helpers/__init__.py](mobilerun/tools/helpers/__init__.py)

</details>



The Mobilerun configuration system is a multi-layered hierarchy designed to manage agent behavior, LLM provider settings, device connections, and security credentials. It utilizes a versioned YAML structure with support for environment variable overrides and automatic migrations.

### Configuration Hierarchy

Mobilerun resolves configuration through a specific order of precedence, managed by the `ConfigLoader` [mobilerun/config_manager/loader.py:22-25]().

1.  **CLI Flags**: Explicit arguments passed to `mobilerun run` (e.g., `--reasoning`, `--provider`).
2.  **Explicit Path**: A config file path provided via the `--config` flag or the `config_path` argument in `MobileConfig.load()`.
3.  **Environment Variables**: `MOBILERUN_CONFIG` (or the legacy `DROIDRUN_CONFIG`) [mobilerun/config_manager/loader.py:48-57]().
4.  **User Config**: The default user-level file located at `~/.config/mobilerun/config.yaml` [mobilerun/config_manager/loader.py:33-34]().
5.  **Package Defaults**: If no file is found, Mobilerun initializes a default configuration [mobilerun/config_manager/loader.py:88-92]().

#### Configuration Flow
The following diagram illustrates how the `ConfigLoader` interacts with the `MobileConfig` dataclass and external files to provide settings to the `MobileAgent`.

**Diagram: Configuration Loading Pipeline**
```mermaid
graph TD
    subgraph "Filesystem Space"
        YAML["config.yaml"]
        ENV[".env / Shell Vars"]
    end

    subgraph "Code Entity Space"
        CL["ConfigLoader"]
        MC["MobileConfig"]
        LLMP["LLMProfile"]
        MA["MobileAgent"]
    end

    CL -- "1. reads" --> YAML
    CL -- "2. migrates" --> CL
    CL -- "3. instantiates" --> MC
    MC -- "contains" --> LLMP
    MA -- "consumes" --> MC
    LLMP -- "resolves keys from" --> ENV
```
Sources: [mobilerun/config_manager/loader.py:37-64](), [mobilerun/config_manager/config_manager.py:205-212](), [docs/sdk/configuration.mdx:15-19]()

---

### Core Configuration Classes

The system is built around the `MobileConfig` dataclass, which aggregates several specialized sub-configs.

| Class | Purpose | Key Fields |
| :--- | :--- | :--- |
| `MobileConfig` | Root container for all settings. | `agent`, `llm_profiles`, `device`, `tools` |
| `AgentConfig` | Global agent behavior settings. | `max_steps`, `reasoning`, `vision_only` |
| `LLMProfile` | Provider-specific model settings. | `provider`, `model`, `temperature`, `api_key_source` |
| `DeviceConfig` | Hardware and driver settings. | `serial`, `platform`, `control_backend`, `use_tcp` |
| `ToolsConfig` | Tool availability and constraints. | `disabled_tools`, `stealth` |
| `TracingConfig` | Observability and telemetry. | `enabled`, `provider` (phoenix/langfuse) |

For a full field reference, see **[MobileConfig Schema and YAML Reference](#4.1)**.

Sources: [mobilerun/config_manager/config_manager.py:15-209](), [docs/sdk/configuration.mdx:50-192]()

---

### LLM Profiles and Credential Management

Mobilerun uses `LLMProfile` objects to decouple agent roles from specific providers. This allows a `ManagerAgent` to use one provider (e.g., Anthropic) while the `ExecutorAgent` uses another (e.g., Google Gemini) [mobilerun/config_example.yaml:70-115]().

#### Key Resolution
API keys are resolved via the `api_key_source` field, which can be set to `auto`, `env`, or `file` [mobilerun/config_manager/config_manager.py:22]().
*   **OAuth Support**: For providers like GoogleGenAI or Anthropic using OAuth, the `auth_mode` is set to `oauth`, and credentials are managed via specialized files rather than simple API keys [mobilerun/config_manager/config_manager.py:46-47]().

#### Secret Management
For sensitive data used *within* tasks (e.g., login passwords), Mobilerun provides a `CredentialManager` interface. This allows agents to use the `type_secret` tool without exposing the actual plaintext in logs or traces.

For details on managing keys and secrets, see **[Credential and Secret Management](#4.2)**.

Sources: [mobilerun/config_manager/config_manager.py:16-73](), [mobilerun/config_example.yaml:185-190]()

---

### CLI Overrides and Dynamic Configuration

The CLI provides a convenient way to override `config.yaml` settings for a single execution.

**Diagram: CLI to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (CLI)"
        CMD["mobilerun run 'task'"]
        FLAG_R["--reasoning"]
        FLAG_V["--vision-only"]
        FLAG_P["--provider OpenAI"]
    end

    subgraph "Code Entity Space"
        AC["AgentConfig.reasoning"]
        AC_VO["AgentConfig.vision_only"]
        LLM["LLMProfile.provider"]
    end

    FLAG_R --> AC
    FLAG_V --> AC_VO
    FLAG_P --> LLM
```
Sources: [docs/guides/cli.mdx:39-55](), [mobilerun/config_manager/config_manager.py:110-123]()

### Related Pages
*   **[MobileConfig Schema and YAML Reference](#4.1)**: Exhaustive list of all YAML keys and their Python dataclass equivalents.
*   **[Credential and Secret Management](#4.2)**: Detailed guide on `credentials.yaml`, OAuth flows, and the `CredentialManager`.

---

