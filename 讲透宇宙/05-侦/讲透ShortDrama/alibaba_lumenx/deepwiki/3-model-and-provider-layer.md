<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · page 3 Model and Provider Layer · fetched 2026-11-12 -->

# Model and Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/model_catalog/families/gpt-image.yaml
- config/model_catalog/families/kling.yaml
- config/model_catalog/families/pixverse.yaml
- config/model_catalog/families/qwen.yaml
- config/model_catalog/families/seedance.yaml
- config/model_catalog/families/vidu.yaml
- frontend/src/__tests__/video-params.test.ts
- src/config.py
- src/utils/__init__.py
- src/utils/model_catalog.py
- src/utils/provider_media.py
- src/utils/provider_registry.py
- tests/test_local_only_flow.py
- tests/test_provider_media.py
- tests/test_provider_registry.py

</details>



LumenX is designed to be flexible, abstracting away the complexities of interacting with various AI models and providers. This layer defines a declarative model catalog, a Python-based provider registry, and a system for resolving endpoints and credentials. This architecture allows LumenX to seamlessly integrate new AI capabilities and switch between providers based on configuration or environmental variables.

This page provides a high-level overview of these components. For detailed information on each aspect, please refer to the linked child pages.

## Model Catalog

The Model Catalog is the central source of truth for all AI models supported by LumenX. It is defined declaratively using YAML files located under `config/model_catalog/families/` [config/model_catalog/families/kling.yaml:1-123](). Each YAML file describes a "model family" (e.g., Kling, Vidu, Qwen) and lists the specific models within that family, their capabilities (e.g., T2I, I2V, R2V), supported backends, and parameters.

The catalog also includes `catalog.meta.yaml` for global defaults and metadata. Build scripts process these YAML definitions into a `model_catalog.json` file [src/utils/model_catalog.py:26]() used by the backend and a `modelCatalog.json` file [src/utils/model_catalog.py:28]() for the frontend. The frontend uses helpers to resolve model selection groups, visibility surfaces, and legacy ID aliases, ensuring a consistent user experience across different models and providers.

For details on the structure of the YAML files, validation, and frontend integration, see [Model Catalog](#3.1).

Sources:
- [config/model_catalog/families/kling.yaml]()
- [src/utils/model_catalog.py]()

## Provider Adapters

The `src/models` directory houses the Python provider adapters, which are responsible for translating LumenX's internal requests into provider-specific API calls. The `base.py` module defines the abstract interfaces that all adapters must implement, ensuring a consistent contract for different AI services. A factory pattern in `factory.py` dispatches requests to the appropriate adapter based on the resolved provider and model.

These adapters handle various modalities (Text-to-Image, Image-to-Image, Text-to-Video, Image-to-Video, Reference-to-Video), manage asynchronous polling for long-running generation tasks, and process media references. Examples include adapters for WanX, MuleRouter, Kling, Vidu, Doubao, and Qwen-VL.

For an in-depth look at the base abstractions, the dispatch mechanism, and specific adapter implementations, see [Provider Adapters](#3.2).

Sources:
- [config/model_catalog/families/kling.yaml]()
- [config/model_catalog/families/pixverse.yaml]()
- [config/model_catalog/families/vidu.yaml]()
- [src/utils/provider_registry.py]()
- [tests/test_provider_registry.py]()

## Provider Registry, Media Refs and Endpoints

The `src/utils/provider_registry.py` module is crucial for dynamically determining which backend (e.g., "dashscope", "vendor", "mulerouter") should handle a request for a given model [src/utils/provider_registry.py:7](). It uses `ProviderFamilyConfig` objects [src/utils/provider_registry.py:11]() to store information about model families, including their default backend, environment variable keys for overrides, supported modalities, and credential sources [src/utils/provider_registry.py:65-275](). The `ProviderRegistry` class [src/utils/provider_registry.py:22]() resolves the appropriate backend based on the model name and environment variables [src/utils/provider_registry.py:53-63]().

The `src/utils/provider_media.py` module handles the complex task of resolving media references (images, audio, video) for different providers and their specific input requirements. This includes converting local file paths to data URIs, uploading to OSS and generating signed URLs, or passing remote URLs directly [src/utils/provider_media.py:108-180](). The `src/utils/media_refs.py` module classifies media reference types (e.g., local path, remote URL, data URI, OSS object key) [src/utils/provider_media.py:9-15]().

Credential resolution and endpoint overrides are managed through environment variables and the `ProviderFamilyConfig` definitions, allowing for flexible deployment and configuration.

### Provider Resolution Flow

The following diagram illustrates how a model request is routed to the correct provider backend and how media inputs are resolved:

```mermaid
graph TD
    A[Model Request] --> B{Resolve Provider Backend};
    B -- "Model Name" --> C[ProviderRegistry.get_family_config()];
    C -- "Family Config" --> D[ProviderRegistry.resolve_backend()];
    D -- "Backend (e.g., 'dashscope', 'vendor')" --> E[Provider Adapter (e.g., WanXAdapter, KlingAdapter)];
    E -- "Media Input (e.g., 'uploads/image.png')" --> F{Resolve Media Input};
    F -- "Media Ref Type (e.g., 'MEDIA_REF_LOCAL_PATH')" --> G[provider_media.resolve_media_input()];
    G -- "OSS Uploader Configured?" --> H{Yes};
    H -- "Upload & Sign URL" --> I[OSSImageUploader.upload_file() & .sign_url_for_api()];
    I -- "Signed URL" --> J[ResolvedMediaInput];
    G -- "OSS Uploader Not Configured?" --> K{No};
    K -- "DashScope Image?" --> L{Yes};
    L -- "Encode as Data URI" --> M[base64.b64encode()];
    M -- "Data URI" --> J;
    L -- "DashScope Non-Image?" --> N{Yes};
    N -- "Temp URL Resolver?" --> O{Yes};
    O -- "Generate Temp URL" --> P[dashscope_temp_url_resolver()];
    P -- "Temp URL + Header" --> J;
    O -- "Temp URL Resolver?" --> Q{No};
    Q -- "Error: Missing OSS/Resolver" --> R[ValueError];
    K -- "Vendor Kling Image?" --> S{Yes};
    S -- "Encode as Base64" --> T[base64.b64encode()];
    T -- "Base64 String" --> J;
    K -- "Vendor Vidu Image?" --> U{Yes};
    U -- "Error: Requires URL-compatible source" --> V[ValueError];
    J --> W[Provider API Call];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#fcf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#ffc,stroke:#333,stroke-width:2px
    style J fill:#dfd,stroke:#333,stroke-width:2px
    style K fill:#faa,stroke:#333,stroke-width:2px
    style L fill:#afa,stroke:#333,stroke-width:2px
    style M fill:#ffc,stroke:#333,stroke-width:2px
    style N fill:#afa,stroke:#333,stroke-width:2px
    style O fill:#afa,stroke:#333,stroke-width:2px
    style P fill:#ffc,stroke:#333,stroke-width:2px
    style Q fill:#faa,stroke:#333,stroke-width:2px
    style R fill:#fcc,stroke:#333,stroke-width:2px
    style S fill:#afa,stroke:#333,stroke-width:2px
    style T fill:#ffc,stroke:#333,stroke-width:2px
    style U fill:#afa,stroke:#333,stroke-width:2px
    style V fill:#fcc,stroke:#333,stroke-width:2px
    style W fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Provider and Media Resolution Flow**

Sources:
- [src/utils/provider_registry.py]()
- [src/utils/provider_media.py]()
- [tests/test_provider_registry.py]()
- [tests/test_provider_media.py]()

## OSS Storage Integration

LumenX integrates with Object Storage Service (OSS) for efficient handling of large media files, especially when interacting with AI providers that require URL-based inputs. The `src/utils/oss_utils.py` module contains the `OSSImageUploader` class, which is initialized as a singleton based on environment variables.

This utility handles uploading local files to OSS, generating signed URLs for temporary access (with configurable display vs. API TTLs), and recursively signing URLs within API responses to ensure frontend access. It also provides a local-only fallback mechanism if OSS is not configured. Maintenance scripts in the `scripts/` directory assist with OSS-related tasks.

For a detailed explanation of the OSS integration, including configuration, upload mechanisms, and URL signing, see [OSS Storage Integration](#3.4).

Sources:
- [src/utils/provider_media.py]()
- [tests/test_provider_media.py]()

---

