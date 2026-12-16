<!-- source: DeepWiki mcp.deepwiki.com · repo RayVentura/ShortGPT · page 8 API Key Management · fetched 2026-11-17 -->

# API Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [setup.py](setup.py)
- [shortGPT/config/api_db.py](shortGPT/config/api_db.py)

</details>



This document describes the API Key Management system in ShortGPT, which handles the storage, retrieval, and configuration of API keys for various external services used throughout the application. The API Key Management system is a critical component that enables ShortGPT to interact with third-party services for content generation, voice synthesis, and media asset acquisition.

## System Overview

The API Key Management system in ShortGPT provides a centralized mechanism for managing API keys that are required for various content generation functionalities. The system supports multiple API providers and offers a flexible storage mechanism that can retrieve keys from either a database or environment variables.

```mermaid
flowchart TD
    subgraph "ShortGPT System"
        UI["UI Components"]
        Engines["Content Engines"]
        GPT["GPT Integration"]
        Voice["Voice Modules"]
        Assets["Asset Management"]
        
        subgraph "API Key Management"
            AKM["ApiKeyManager"]
            APE["ApiProvider Enum"]
            DB["TinyMongo Document Store"]
            ENV["Environment Variables"]
        end
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API"]
        Gemini["Google Gemini API"]
        ElevenLabs["ElevenLabs API"]
        Pexels["Pexels API"]
    end
    
    UI -->|"Configure keys"| AKM
    Engines -->|"Request keys"| AKM
    GPT -->|"Request keys"| AKM
    Voice -->|"Request keys"| AKM
    Assets -->|"Request keys"| AKM
    
    AKM -->|"Define providers"| APE
    AKM -->|"Store keys"| DB
    AKM -->|"Fallback lookup"| ENV
    
    AKM -->|"Authenticate"| OpenAI
    AKM -->|"Authenticate"| Gemini
    AKM -->|"Authenticate"| ElevenLabs
    AKM -->|"Authenticate"| Pexels
```

Sources: [shortGPT/config/api_db.py:6-35]()

## Supported API Providers

ShortGPT supports multiple external API providers, each serving a specific purpose in the content generation pipeline. The supported providers are enumerated in the `ApiProvider` enum class.

| API Provider | Purpose | Environment Variable |
|--------------|---------|----------------------|
| OpenAI       | Language model for content generation | OPENAI_API_KEY |
| Gemini       | Alternative language model | GEMINI_API_KEY |
| ElevenLabs   | High-quality voice synthesis | ELEVENLABS_API_KEY |
| Pexels       | Stock photo and video search | PEXELS_API_KEY |

```mermaid
classDiagram
    class ApiProvider {
        <<enum>>
        OPENAI: "OPENAI_API_KEY"
        GEMINI: "GEMINI_API_KEY"
        ELEVEN_LABS: "ELEVENLABS_API_KEY"
        PEXELS: "PEXELS_API_KEY"
    }
    
    class ContentEngines {
        ShortEngine
        VideoEngine
        TranslationEngine
    }
    
    ContentEngines --> ApiProvider: Uses
    
    class VoiceModules {
        ElevenLabsVoiceModule
        EdgeTTSVoiceModule
    }
    
    VoiceModules --> ApiProvider: Uses ElevenLabs
    
    class AssetManagement {
        AssetDatabase
        MediaAPIs
    }
    
    AssetManagement --> ApiProvider: Uses Pexels
    
    class GPTIntegration {
        llm_completion
        ContentGenerationModules
    }
    
    GPTIntegration --> ApiProvider: Uses OpenAI/Gemini
```

Sources: [shortGPT/config/api_db.py:6-11]()

## API Key Storage and Retrieval

The `ApiKeyManager` class manages API key storage and retrieval through the following process:

```mermaid
flowchart TD
    Start["API Key Request"] --> Check["Check if key exists\nin database"]
    Check -->|"Found"| ReturnDB["Return key from database"]
    Check -->|"Not found"| CheckEnv["Check environment variables"]
    CheckEnv -->|"Found"| ReturnEnv["Return key from environment"]
    CheckEnv -->|"Not found"| ReturnEmpty["Return empty string"]
    
    SetStart["Set API Key"] --> Save["Save key to database"]
    
    subgraph "get_api_key method"
        Start
        Check
        ReturnDB
        CheckEnv
        ReturnEnv
        ReturnEmpty
    end
    
    subgraph "set_api_key method"
        SetStart
        Save
    end
```

When retrieving an API key, the system follows this hierarchy:
1. First, check if the key exists in the TinyMongo database
2. If not found, check for the key in the environment variables
3. If still not found, return an empty string

This dual-storage approach allows for flexibility in deployment scenarios, supporting both interactive user configurations and environment-based setups.

Sources: [shortGPT/config/api_db.py:13-35]()

## Implementation Details

The API Key Management system is implemented in the `api_db.py` file and consists of two main classes:

### ApiProvider Enum

The `ApiProvider` enum defines constants for the supported API providers, mapping each provider to its corresponding environment variable name.

```python
class ApiProvider(enum.Enum):
    OPENAI = "OPENAI_API_KEY"
    GEMINI = "GEMINI_API_KEY"
    ELEVEN_LABS = "ELEVENLABS_API_KEY"
    PEXELS = "PEXELS_API_KEY"
```

This enum allows for type-safe references to API providers throughout the codebase.

### ApiKeyManager Class

The `ApiKeyManager` class handles the storage and retrieval of API keys:

```mermaid
classDiagram
    class ApiKeyManager {
        +api_key_doc_manager: TinyMongoDocument
        +get_api_key(key: str|ApiProvider): str
        +set_api_key(key: str|ApiProvider, value: str)
    }
    
    class TinyMongoDocument {
        +_get(key): value
        +_save(document): bool
    }
    
    ApiKeyManager --> TinyMongoDocument: Uses
```

The class provides two main methods:

- `get_api_key(key)`: Retrieves an API key for the specified provider
- `set_api_key(key, value)`: Stores an API key for the specified provider

Both methods accept either a string or an `ApiProvider` enum value as the key parameter, providing flexibility in how the API is used.

Sources: [shortGPT/config/api_db.py:13-35]()

## Database Integration

The API Key Manager uses TinyMongo for persistent storage of API keys. TinyMongo is a MongoDB-like interface to TinyDB, a lightweight document-oriented database.

```python
api_key_doc_manager = TinyMongoDocument("api_db", "api_keys", "key_doc", create=True)
```

The `TinyMongoDocument` class is initialized with:
- Database name: "api_db"
- Collection name: "api_keys"
- Document ID: "key_doc"
- Create flag: True (creates the document if it doesn't exist)

This ensures that API keys persist across application restarts and can be managed through the application's user interface.

Sources: [shortGPT/config/api_db.py:14]()

## Environment Variable Integration

In addition to database storage, the API Key Manager also supports retrieving keys from environment variables. This is particularly useful for:

- Deployment in containerized environments like Docker
- CI/CD pipelines where secrets are injected as environment variables
- Development and testing scenarios

The system loads environment variables from a `.env` file using the `python-dotenv` library:

```python
from dotenv import load_dotenv
load_dotenv('./.env')
```

This allows users to configure API keys through either the application's UI or by setting environment variables, providing flexibility for different deployment scenarios.

Sources: [shortGPT/config/api_db.py:4-5]()

## Usage in ShortGPT Components

Various components throughout ShortGPT use the API Key Manager to retrieve API keys when interacting with external services. For example:

- Content engines use OpenAI or Gemini API keys for generating scripts and content
- Voice modules use ElevenLabs API keys for high-quality voice synthesis
- Asset management components use Pexels API keys for sourcing stock media

To retrieve an API key in code, components call the `get_api_key` method with the appropriate API provider:

```python
from shortGPT.config.api_db import ApiKeyManager, ApiProvider

# Get OpenAI API key
openai_key = ApiKeyManager.get_api_key(ApiProvider.OPENAI)

# Get ElevenLabs API key
elevenlabs_key = ApiKeyManager.get_api_key(ApiProvider.ELEVEN_LABS)
```

Sources: [shortGPT/config/api_db.py:13-32]()

## Security Considerations

API keys are sensitive credentials that provide access to paid services. The ShortGPT API Key Management system takes several approaches to secure these credentials:

1. Database storage is used to avoid hardcoding keys in source code
2. Environment variables provide an alternative secure storage mechanism
3. Keys are accessed through a consistent interface, allowing for future security enhancements

Nevertheless, users should be aware that API keys stored in the local database are not encrypted. For production deployments, consider using:

- Environment variables with appropriate access controls
- Secret management services if available in your deployment environment
- Regular rotation of API keys

## Conclusion

The API Key Management system in ShortGPT provides a flexible and consistent way to handle credentials for external services. By supporting both database storage and environment variables, it accommodates various deployment scenarios while maintaining a clean interface for the rest of the application.

For related information on configuration, see [Configuration UI](#7.4).

---

