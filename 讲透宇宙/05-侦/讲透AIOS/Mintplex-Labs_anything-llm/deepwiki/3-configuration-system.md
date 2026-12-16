<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 3 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.env.example](docker/.env.example)
- [frontend/src/pages/GeneralSettings/EmbeddingPreference/index.jsx](frontend/src/pages/GeneralSettings/EmbeddingPreference/index.jsx)
- [frontend/src/pages/GeneralSettings/LLMPreference/index.jsx](frontend/src/pages/GeneralSettings/LLMPreference/index.jsx)
- [frontend/src/pages/GeneralSettings/VectorDatabase/index.jsx](frontend/src/pages/GeneralSettings/VectorDatabase/index.jsx)
- [frontend/src/pages/OnboardingFlow/Steps/DataHandling/index.jsx](frontend/src/pages/OnboardingFlow/Steps/DataHandling/index.jsx)
- [frontend/src/pages/OnboardingFlow/Steps/LLMPreference/index.jsx](frontend/src/pages/OnboardingFlow/Steps/LLMPreference/index.jsx)
- [server/.env.example](server/.env.example)
- [server/models/systemSettings.js](server/models/systemSettings.js)
- [server/utils/helpers/customModels.js](server/utils/helpers/customModels.js)
- [server/utils/helpers/index.js](server/utils/helpers/index.js)
- [server/utils/helpers/updateENV.js](server/utils/helpers/updateENV.js)

</details>



The Configuration System manages all runtime configuration for AnythingLLM, providing a centralized mechanism for validating, storing, and retrieving settings across LLM providers, vector databases, embedding engines, and system preferences. This system implements dual persistence (environment variables and database) with comprehensive validation rules and lifecycle hooks.

For information about specific provider integrations, see [LLM Provider System](#5) and [Vector Database System](#6). For user authentication and access control settings, see [Authentication System](#4.1) and [Multi-User Management](#4.2).

---

## Architecture Overview

The configuration system implements a dual-layer architecture where settings can originate from environment variables or database storage, with a unified validation and update mechanism. The core logic resides in `server/utils/helpers/updateENV.js`, which bridges the gap between the `process.env` runtime and the persistent storage.

### Configuration System Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENVFile[".env File"]
        ENVExample[".env.example"]
        DBTable["system_settings Table"]
        UIInput["Frontend Settings UI"]

        ENVFile --> ENVExample
        DBTable -- "Prisma" --> SystemSettingsModel["SystemSettings Model"]
        UIInput -- "System.updateSystem()" --> UpdateENV["updateENV()"]
    end
    
    subgraph "Core Configuration Manager"
        UpdateENV -- "Uses" --> KeyMapping["KEY_MAPPING Registry"]
        KeyMapping -- "Validation" --> Checks["checks[]"]
        KeyMapping -- "Hooks" --> PreUpdate["preUpdate[]"]
        KeyMapping -- "Hooks" --> PostUpdate["postUpdate[]"]
        UpdateENV -- "Persistence" --> DumpENV["dumpENV()"]
    end
    
    subgraph "Provider Selection"
        GetLLM["getLLMProvider()"]
        GetVectorDB["getVectorDbClass()"]
        GetEmbedder["getEmbeddingEngineByName()"]
    end
    
    subgraph "Runtime Instances"
        LLMInstance["LLM Provider Instance"]
        VectorInstance["Vector DB Instance"]
EmbedderInstance["Embedder Instance"]
    end
    
    SystemSettingsModel --> GetLLM
    UpdateENV --> KeyMapping
    KeyMapping --> SystemSettingsModel
    
    UpdateENV --> DumpENV
    DumpENV --> ENVFile
    
    GetLLM --> LLMInstance
    GetVectorDB --> VectorInstance
    GetEmbedder --> EmbedderInstance
```

**Sources:** [server/utils/helpers/updateENV.js:4-836](), [server/models/systemSettings.js:36-318](), [server/utils/helpers/index.js:84-309]()

---

## KEY_MAPPING Registry

The `KEY_MAPPING` object is the central registry that defines all configurable settings in AnythingLLM. Each key maps to an environment variable and includes validation rules and lifecycle hooks. It handles everything from LLM API keys to specialized model parameters like `AnthropicCacheControl` [server/utils/helpers/updateENV.js:63-71]().

### KEY_MAPPING Structure

| Property | Type | Purpose |
|----------|------|---------|
| `envKey` | string | The environment variable name (e.g., `LLM_PROVIDER`) |
| `checks` | array | Validation functions to run on the value (e.g., `isNotEmpty`) |
| `preUpdate` | array | Functions to execute before updating the value |
| `postUpdate` | array | Functions to execute after updating the value (e.g., `handleVectorStoreReset`) |

**Sources:** [server/utils/helpers/updateENV.js:4-836]()

---

## SystemSettings Model

The `SystemSettings` model handles settings that are primarily stored in the database rather than environment variables. It categorizes fields into `protectedFields` (e.g., `multi_user_mode`), `publicFields` (e.g., `custom_app_name`), and `supportedFields` [server/models/systemSettings.js:40-107]().

### Configuration Classes Diagram

```mermaid
classDiagram
    class SystemSettings {
        +protectedFields: Array
        +publicFields: Array
        +supportedFields: Array
        +currentSettings()
        +get(label)
        +updateSettings(updates)
        +isOnboardingComplete()
    }
    class updateENV {
        +KEY_MAPPING: Object
        +updateENV(newENVs)
        +dumpENV()
    }
    class SystemAPI {
        +GET /ping
        +GET /setup-complete
        +POST /onboarding
    }
    SystemAPI ..> SystemSettings : Calls
    SystemAPI ..> updateENV : Calls
```

**Sources:** [server/models/systemSettings.js:36-107](), [server/endpoints/system.js:78-124](), [server/utils/helpers/updateENV.js:1172-1228]()

---

## Provider Selection

The configuration system dynamically instantiates provider classes based on environment variable settings using factory functions in `server/utils/helpers/index.js`. This allows AnythingLLM to support 40+ LLM providers [server/utils/helpers/customModels.js:18-75]() seamlessly.

### getLLMProvider Implementation

The `getLLMProvider` function is the primary entry point for obtaining an LLM instance based on current configuration. It automatically resolves the selected provider and attaches the appropriate embedding engine [server/utils/helpers/index.js:136-251]().

**Sources:** [server/utils/helpers/index.js:136-251](), [server/utils/helpers/customModels.js:77-192]()

---

## Frontend Settings Interface

The frontend provides a comprehensive settings UI that interacts with the configuration system through the `System` model. The `AVAILABLE_LLM_PROVIDERS` constant in the frontend maps UI components and descriptions to the configuration keys used by the backend [frontend/src/pages/GeneralSettings/LLMPreference/index.jsx:104-407]().

### System Model API Methods

The `System` model in `frontend/src/models/system.js` provides frontend-to-backend communication for configuration management, including onboarding checks and token management [frontend/src/models/system.js:8-212]().

**Sources:** [frontend/src/models/system.js:8-212](), [frontend/src/pages/GeneralSettings/LLMPreference/index.jsx:104-407]()

---

## Child Pages

For more technical details on specific areas of the configuration system, see:
- [Configuration Architecture](#3.1) — Detailed look at `updateENV`, `KEY_MAPPING`, and dual-persistence.
- [Provider Configuration](#3.2) — Runtime selection and discovery of LLMs, Embedders, and Vector DBs.
- [Settings Validation and Lifecycle](#3.3) — The validation rule system and pre/post update hooks.
- [Frontend Settings Interface](#3.4) — Settings UI components and the frontend `System` model.

---

