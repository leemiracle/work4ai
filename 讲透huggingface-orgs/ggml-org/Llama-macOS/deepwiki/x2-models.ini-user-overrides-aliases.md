<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-macOS · extra page models.ini, User Overrides & Aliases · fetched 2026-11-18 -->

# models.ini, User Overrides & Aliases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Models/ModelIdParser.swift](Llama/Models/ModelIdParser.swift)
- [Llama/Server/LlamaServer.swift](Llama/Server/LlamaServer.swift)
- [Llama/Server/ModelAliases.swift](Llama/Server/ModelAliases.swift)
- [Llama/Server/UserModelOverrides.swift](Llama/Server/UserModelOverrides.swift)
- [Llama/Settings/AliasesSettingsView.swift](Llama/Settings/AliasesSettingsView.swift)

</details>



The purpose and scope of this subsystem are to manage the configuration bridge between the auto-generated `models.ini` required by `llama-server`, user-provided overrides (`models.user.ini`), and stable API model routing via `ModelAliases`. Because `models.ini` is completely regenerated from a cache scan on every app launch, user customizations require an persistent escape hatch that survives restarts while integrating cleanly with memory budgeting and process management.

---

## 1. Configuration File Architecture: `models.ini` vs. `models.user.ini`

The app builds a dynamic configuration file (`models.ini`) upon scanning the local model cache. Because hand-written modifications directly inside `models.ini` are lost during this regeneration cycle, the application introduces a sibling persistence file named `models.user.ini` located in the user's home configuration directory [Llama/Server/UserModelOverrides.swift:4-37]().

### Precedence and Merging Strategy
Precedence between the generated configuration and user overrides is strictly flat: any key present in `models.user.ini` overrides the app-generated value, including safety-critical parameters such as context size (`ctx-size`) [Llama/Server/UserModelOverrides.swift:11-15](). This design avoids silent no-ops, ensuring that if a user specifies an incompatible parameter, the resulting server error is explicit and self-inflicted rather than masked by internal heuristics.

```
[Natural Language Space]                    [Code Entity Space]
User Configuration Edit          -------->  UserModelOverrides.configDir (~/.config/llama)
Generated Cache Scan             -------->  LlamaServer initialization pipeline
Flat Key-Value Precedence        -------->  UserModelOverrides.Section / UserModelOverrides.current
```

**Sources:**
- `Llama/Server/UserModelOverrides.swift:4-37`

---

## 2. User Overrides & Preset Rejection Recovery (`UserModelOverrides`)

The `UserModelOverrides` enum coordinates parsing, template seeding, and runtime recovery when the `llama-server` process rejects a malformed configuration file [Llama/Server/UserModelOverrides.swift:16-161]().

### Template Seeding and Structure
When `models.user.ini` is absent, the app automatically seeds a commented template containing usage examples and documentation via `seedTemplateIfNeeded()` [Llama/Server/UserModelOverrides.swift:89-114](). The internal `Section` struct tracks key-value pairs while preserving line order to support manual diffing and hand-editing [Llama/Server/UserModelOverrides.swift:39-71]().

```swift
// Example internal representation of an override section
struct Section {
  var name: String
  var pairs: [(key: String, value: String)]
  mutating func set(_ key: String, _ value: String)
  mutating func remove(_ key: String)
  func serialized() -> String
}
```[Llama/Server/UserModelOverrides.swift:44-71]()

### Preset Rejection Mechanics
Because `llama-server` treats an unrecognized configuration option as fatal for the entire preset file, a single user typo can prevent all models from loading [Llama/Server/UserModelOverrides.swift:157-161](). When a preset rejection occurs, the server temporarily suspends overrides, strips or isolates the failing key, and retries the launch sequence.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserEditsConfigFile"] --> B["LaunchServerWithOverrides"]
    end
    subgraph "CodeEntitySpace"
        B --> C["LlamaServer.startProcess"]
        C --> D{"DetectPresetRejection"}
        D -- "Yes" --> E["UserModelOverrides.suspendOverrides"]
        D -- "No" --> F["ServerRunningNormally"]
        E --> C
    end
```

**Sources:**
- `Llama/Server/UserModelOverrides.swift:16-161`

---

## 3. Model Aliases and Validation (`ModelAliases`, `AliasesSettingsView`)

Model aliases allow API clients to pass a stable string (e.g. `"code"` or `"chat"`) as the `"model"` parameter in requests, which the router maps dynamically to a specific GGUF file on the host machine [Llama/Server/ModelAliases.swift:4-14](). Because mapping choices depend on local hardware constraints (such as available VRAM/RAM), aliases are stored locally within `UserSettings.modelAliases` and are never synced across machines [Llama/Server/ModelAliases.swift:8-10]().

### Validation Rules and Constraints
To prevent ambiguity and parsing errors within `llama-server`, alias names are strictly validated against specific structural constraints [Llama/Server/ModelAliases.swift:33-64]():
- Must consist exclusively of lowercase letters, digits, dots (`.`), underscores (`_`), or dashes (`-`) [Llama/Server/ModelAliases.swift:40]().
- Cannot collide with existing model IDs, generated section names, or other active aliases [Llama/Server/ModelAliases.swift:53-62]().

### Conflict Resolution Pipeline
If a user introduces a conflicting alias via `models.user.ini`, `ModelAliases.removeConflicts(from:)` scans all active sections, strips offending values, and logs errors to prevent server crash loops [Llama/Server/ModelAliases.swift:83-125]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserAddsAliasInSettings"] --> B["ValidateAliasString"]
    end
    subgraph "CodeEntitySpace"
        B --> C["ModelAliases.validationError"]
        C --> D["UserSettings.modelAliases"]
        D --> E["ModelAliases.apply(to:)"]
        E --> F["ModelAliases.removeConflicts"]
    end
```

### UI Integration
The user interface is exposed through `AliasesSettingsView`, which provides interactive pickers (`ModelPicker`) for installed models, dynamic warnings for uninstalled backing models, and modal sheets (`AddAliasSheet`) for creating new mappings [Llama/Settings/AliasesSettingsView.swift:13-185]().

**Sources:**
- `Llama/Server/ModelAliases.swift:1-125`
- `Llama/Settings/AliasesSettingsView.swift:13-185`

---

## 4. Summary of Key Code Entities

| Entity Name | File Path | Primary Role |
| :--- | :--- | :--- |
| `UserModelOverrides` | `Llama/Server/UserModelOverrides.swift` | Manages `models.user.ini` parsing, template seeding, and override suspension. |
| `ModelAliases` | `Llama/Server/ModelAliases.swift` | Validates, injects, and resolves alias keys for model routing. |
| `AliasesSettingsView` | `Llama/Settings/AliasesSettingsView.swift` | SwiftUI settings tab for managing model aliases and bindings. |
| `ModelIdParser` | `Llama/Models/ModelIdParser.swift` | Decomposes model IDs into displayable components, orgs, parameters, and quants. |
| `LlamaServer` | `Llama/Server/LlamaServer.swift` | Manages binary process lifecycle, port availability, and bind addresses. |

**Sources:**
- `Llama/Server/UserModelOverrides.swift:1-161`
- `Llama/Server/ModelAliases.swift:1-125`
- `Llama/Settings/AliasesSettingsView.swift:1-185`
- `Llama/Models/ModelIdParser.swift:1-146`
- `Llama/Server/LlamaServer.swift:1-154`

---

