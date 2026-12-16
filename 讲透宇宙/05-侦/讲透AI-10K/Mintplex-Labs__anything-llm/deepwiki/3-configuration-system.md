<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 3 Configuration System · fetched 2026-11-19 -->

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

The configuration system implements a dual-layer architecture where settings can originate from environment variables or database storage, with a unified validation and update mechanism. The core logic resides in `server/utils/helpers/updateENV.js`, which bridges the gap between the `process.env` runtime and persistent storage.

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

**Sources:** [server/utils/helpers/updateENV.js:4-263](), [server/models/systemSettings.js:37-109](), [server/utils/helpers/index.js:83-127]()

---

## KEY_MAPPING Registry

The `KEY_MAPPING` object is the central registry that defines all configurable settings in AnythingLLM. Each key maps to an environment variable and includes validation rules and lifecycle hooks. It handles everything from LLM API keys to specialized model parameters like `AnthropicCacheControl` [server/utils/helpers/updateENV.js:4-85]().

### KEY_MAPPING Structure

| Property | Type | Purpose |
|----------|------|---------|
| `envKey` | string | The environment variable name (e.g., `LLM_PROVIDER`) |
| `checks` | array | Validation functions to run on the value (e.g., `isNotEmpty`, `validOpenAIKey`) |
| `preUpdate` | array | Functions to execute before updating the value |
| `postUpdate` | array | Functions to execute after updating the value (e.g., `handleVectorStoreReset`) |

**Sources:** [server/utils/helpers/updateENV.js:4-48]()

---

## SystemSettings Model

The `SystemSettings` model handles settings that are primarily stored in the database rather than environment variables. It categorizes fields into `protectedFields` (e.g., `multi_user_mode`), `publicFields` (e.g., `footer_data`), and `supportedFields` [server/models/systemSettings.js:37-109]().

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

**Sources:** [server/models/systemSettings.js:37-109](), [server/utils/helpers/updateENV.js:4-263]()

---

## Provider Selection

The configuration system dynamically instantiates provider classes based on environment variable settings using factory functions in `server/utils/helpers/index.js`. This allows AnythingLLM to support 40+ LLM providers [server/utils/helpers/customModels.js:17-81]() seamlessly.

### getLLMProvider Implementation

The `getVectorDbClass` function and custom model discovery in `getCustomModels` act as primary entry points for obtaining provider instances and fetching available models based on active configuration [server/utils/helpers/index.js:87-127](), [server/utils/helpers/customModels.js:83-212]().

**Sources:** [server/utils/helpers/index.js:87-127](), [server/utils/helpers/customModels.js:17-212]()

---

## Frontend Settings Interface

The frontend provides a comprehensive settings UI that interacts with the configuration system through the `System` model. The `AVAILABLE_LLM_PROVIDERS`, `EMBEDDERS`, and `VECTOR_DBS` constants in the frontend map UI components and descriptions to the configuration keys used by the backend [frontend/src/pages/GeneralSettings/LLMPreference/index.jsx:107-129](), [frontend/src/pages/GeneralSettings/EmbeddingPreference/index.jsx:45-149](), [frontend/src/pages/GeneralSettings/VectorDatabase/index.jsx:36-112]().

### System Model API Methods

The frontend communicates configuration changes via HTTP requests handled by API endpoints and the system settings model layer.

**Sources:** [frontend/src/pages/GeneralSettings/LLMPreference/index.jsx:107-129](), [frontend/src/pages/GeneralSettings/EmbeddingPreference/index.jsx:45-149](), [frontend/src/pages/GeneralSettings/VectorDatabase/index.jsx:124-151]()

---

## Child Pages

For more technical details on specific areas of the configuration system, see:
- [Configuration Architecture](#3.1) — Detailed look at `updateENV`, `KEY_MAPPING`, and dual-persistence.
- [Provider Configuration](#3.2) — Runtime selection and discovery of LLMs, Embedders, and Vector DBs.
- [Settings Validation and Lifecycle](#3.3) — The validation rule system and pre/post update hooks.
- [Frontend Settings Interface](#3.4) — Settings UI components and the frontend `System` model.

---

