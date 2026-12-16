<!-- source: DeepWiki mcp.deepwiki.com · repo weirdmachine64/GhidraGPT · page 5 Configuration & Persistence · fetched 2026-11-16 -->

# Configuration & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/config/ConfigurationManager.java](src/main/java/ghidragpt/config/ConfigurationManager.java)
- [src/main/java/ghidragpt/ui/ConfigurationPanel.java](src/main/java/ghidragpt/ui/ConfigurationPanel.java)

</details>



GhidraGPT manages its operational state and sensitive credentials through a dedicated persistence layer. The system is designed to store user preferences, API endpoint configurations, and LLM parameters across Ghidra sessions. Configuration is centralized in the `ghidragpt.config` package, primarily managed by the `ConfigurationManager` class.

Settings are stored in a standard Java properties format within the user's home directory. To provide a baseline level of security for sensitive credentials, the plugin implements a lightweight obfuscation mechanism for API keys rather than storing them in plaintext.

### Persistence Architecture

The following diagram illustrates the relationship between the UI components, the management logic, and the filesystem.

**Configuration Data Flow**
```mermaid
graph TD
    subgraph "UI Space"
        [ConfigurationPanel] -- "set/get" --> [ConfigurationManager]
    end

    subgraph "Code Entity Space: ghidragpt.config"
        [ConfigurationManager] -- "obfuscates" --> [XOR_Logic]
        [ConfigurationManager] -- "serializes" --> [java.util.Properties]
    end

    subgraph "Filesystem Space"
        [java.util.Properties] -- "writes to" --> [config.properties]
        [config.properties] -- "stored in" --> [".ghidragpt/"]
    end

    style [config.properties] stroke-dasharray: 5 5
```
**Sources:**
- [src/main/java/ghidragpt/config/ConfigurationManager.java:14-36]()
- [src/main/java/ghidragpt/ui/ConfigurationPanel.java:154-170]()

---

### Configuration Storage and Lifecycle

GhidraGPT utilizes a hidden directory in the user's home folder (`~/.ghidragpt`) to store its settings [src/main/java/ghidragpt/config/ConfigurationManager.java:16-17](). The primary storage file is `config.properties`.

The `ConfigurationManager` handles the full lifecycle of these settings:
*   **Initialization**: On startup, it ensures the directory exists and loads existing properties or applies defaults (e.g., defaulting to `GPT-4` and the `OPENAI` provider) [src/main/java/ghidragpt/config/ConfigurationManager.java:41-70]().
*   **Provider Validation**: The system implements logic to determine if the plugin is "ready." For instance, the `OLLAMA` provider does not require an API key, whereas `OPENAI_COMPATIBLE` requires a key, a model, and a custom URL [src/main/java/ghidragpt/config/ConfigurationManager.java:179-194]().
*   **Parameter Management**: It maintains default values for LLM execution, such as `maxTokens`, `temperature`, and `timeoutSeconds`, which are synchronized with the `APIClient` defaults [src/main/java/ghidragpt/config/ConfigurationManager.java:151-174]().

For details, see [ConfigurationManager: Settings Lifecycle](#5.1).

**Sources:**
- [src/main/java/ghidragpt/config/ConfigurationManager.java:16-24]()
- [src/main/java/ghidragpt/config/ConfigurationManager.java:179-194]()

---

### API Key Obfuscation

To prevent API keys from being immediately readable in the `config.properties` file, GhidraGPT employs an XOR-based obfuscation scheme. When a user saves their configuration, the `setApiKey` method passes the raw string through an encryption routine before writing it to the `api.key.encrypted` property [src/main/java/ghidragpt/config/ConfigurationManager.java:107-113]().

**Obfuscation Logic Overview**
```mermaid
sequenceDiagram
    participant U as ConfigurationPanel
    participant M as ConfigurationManager
    participant F as config.properties

    U->>M: setApiKey("sk-123...")
    M->>M: encryptApiKey(plainText)
    Note over M: XOR with XOR_KEY + Hex Encode
    M->>F: Store as api.key.encrypted
    F-->>M: Load encrypted string
    M->>M: decryptApiKey(cipherText)
    M->>U: return "sk-123..."
```

The process uses a static `XOR_KEY` [src/main/java/ghidragpt/config/ConfigurationManager.java:27]() to transform the bytes of the API key. While this is not cryptographically secure against a determined attacker with access to the source code, it protects the key from casual observation or accidental exposure of the configuration file.

For details, see [API Key Obfuscation](#5.2).

**Sources:**
- [src/main/java/ghidragpt/config/ConfigurationManager.java:27-27]()
- [src/main/java/ghidragpt/config/ConfigurationManager.java:94-113]()

---

### Summary of Configuration Properties

The following table maps the internal property keys to their roles in the system:

| Property Key | Class Reference | Description |
| :--- | :--- | :--- |
| `api.provider` | `PROVIDER_PROPERTY` | The LLM service provider (OpenAI, Ollama, etc.) |
| `api.key.encrypted` | `API_KEY_ENCRYPTED_PROPERTY` | The XOR-obfuscated API credential |
| `api.model` | `MODEL_PROPERTY` | The specific LLM model ID to target |
| `api.custom.url` | `CUSTOM_API_URL_PROPERTY` | Base URL for OpenAI-compatible local endpoints |
| `api.max.tokens` | `MAX_TOKENS_PROPERTY` | Maximum response length limit |
| `api.temperature` | `TEMPERATURE_PROPERTY` | Controls randomness of LLM output |

**Sources:**
- [src/main/java/ghidragpt/config/ConfigurationManager.java:18-24]()

---

