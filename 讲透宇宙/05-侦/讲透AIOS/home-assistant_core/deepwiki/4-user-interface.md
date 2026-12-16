<!-- source: DeepWiki mcp.deepwiki.com · repo home-assistant/core · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/components/cast/services.py](homeassistant/components/cast/services.py)
- [homeassistant/components/frontend/__init__.py](homeassistant/components/frontend/__init__.py)
- [homeassistant/components/frontend/const.py](homeassistant/components/frontend/const.py)
- [homeassistant/components/frontend/helpers.py](homeassistant/components/frontend/helpers.py)
- [homeassistant/components/frontend/pr_download.py](homeassistant/components/frontend/pr_download.py)
- [homeassistant/components/frontend/services.py](homeassistant/components/frontend/services.py)
- [homeassistant/components/frontend/storage.py](homeassistant/components/frontend/storage.py)
- [homeassistant/components/hardware/manifest.json](homeassistant/components/hardware/manifest.json)
- [homeassistant/components/homeassistant_alerts/manifest.json](homeassistant/components/homeassistant_alerts/manifest.json)
- [homeassistant/components/iammeter/__init__.py](homeassistant/components/iammeter/__init__.py)
- [homeassistant/components/iammeter/const.py](homeassistant/components/iammeter/const.py)
- [homeassistant/components/iammeter/manifest.json](homeassistant/components/iammeter/manifest.json)
- [homeassistant/components/iammeter/sensor.py](homeassistant/components/iammeter/sensor.py)
- [homeassistant/components/iammeter/strings.json](homeassistant/components/iammeter/strings.json)
- [homeassistant/components/image_upload/__init__.py](homeassistant/components/image_upload/__init__.py)
- [homeassistant/components/intent/manifest.json](homeassistant/components/intent/manifest.json)
- [homeassistant/components/kaiterra/manifest.json](homeassistant/components/kaiterra/manifest.json)
- [homeassistant/components/lovelace/__init__.py](homeassistant/components/lovelace/__init__.py)
- [homeassistant/components/lovelace/cast.py](homeassistant/components/lovelace/cast.py)
- [homeassistant/components/lovelace/const.py](homeassistant/components/lovelace/const.py)
- [homeassistant/components/lovelace/dashboard.py](homeassistant/components/lovelace/dashboard.py)
- [homeassistant/components/lovelace/manifest.json](homeassistant/components/lovelace/manifest.json)
- [homeassistant/components/lovelace/resources.py](homeassistant/components/lovelace/resources.py)
- [homeassistant/components/lovelace/services.py](homeassistant/components/lovelace/services.py)
- [homeassistant/components/lovelace/services.yaml](homeassistant/components/lovelace/services.yaml)
- [homeassistant/components/lovelace/strings.json](homeassistant/components/lovelace/strings.json)
- [homeassistant/components/lovelace/system_health.py](homeassistant/components/lovelace/system_health.py)
- [homeassistant/components/lovelace/websocket.py](homeassistant/components/lovelace/websocket.py)
- [homeassistant/components/panel_custom/__init__.py](homeassistant/components/panel_custom/__init__.py)
- [homeassistant/components/persistent_notification/manifest.json](homeassistant/components/persistent_notification/manifest.json)
- [homeassistant/components/repairs/manifest.json](homeassistant/components/repairs/manifest.json)
- [homeassistant/components/system_log/manifest.json](homeassistant/components/system_log/manifest.json)
- [homeassistant/components/zone/manifest.json](homeassistant/components/zone/manifest.json)
- [homeassistant/helpers/collection.py](homeassistant/helpers/collection.py)
- [tests/components/frontend/conftest.py](tests/components/frontend/conftest.py)
- [tests/components/frontend/test_init.py](tests/components/frontend/test_init.py)
- [tests/components/frontend/test_pr_download.py](tests/components/frontend/test_pr_download.py)
- [tests/components/frontend/test_storage.py](tests/components/frontend/test_storage.py)
- [tests/components/image_upload/test_init.py](tests/components/image_upload/test_init.py)
- [tests/components/lovelace/test_cast.py](tests/components/lovelace/test_cast.py)
- [tests/components/lovelace/test_dashboard.py](tests/components/lovelace/test_dashboard.py)
- [tests/components/lovelace/test_init.py](tests/components/lovelace/test_init.py)
- [tests/components/lovelace/test_resources.py](tests/components/lovelace/test_resources.py)
- [tests/components/lovelace/test_system_health.py](tests/components/lovelace/test_system_health.py)
- [tests/components/panel_custom/test_init.py](tests/components/panel_custom/test_init.py)
- [tests/helpers/test_collection.py](tests/helpers/test_collection.py)

</details>



The user interface layer provides the web-based interface for interacting with Home Assistant, serving static assets, managing user interactions, handling dashboards, and processing natural language and voice commands. As a parent page, this section offers a high-level overview of the UI architecture and links to detailed child pages.

## Overview

The user interface layer enables users to:
- Access Home Assistant through web browsers and mobile apps [homeassistant/components/frontend/__init__.py:1]().
- View and control entities through customizable dashboards (`lovelace`) [homeassistant/components/lovelace/__init__.py:1]() supporting both storage and YAML modes [homeassistant/components/lovelace/__init__.py:95-100]().
- Register custom panels and extensions via `panel_custom` [homeassistant/components/panel_custom/__init__.py:1]() and upload images via `image_upload` [homeassistant/components/image_upload/__init__.py:1]().
- Interact via voice, conversation agents, and AI assistants.

**Main Components:**

| Component | Purpose | Key Classes/Files |
|-----------|---------|------------------|
| **Frontend** | Serves web application, themes, and static assets | [homeassistant/components/frontend/__init__.py:1-133]() |
| **Lovelace** | Manages dashboard configurations and resources | [homeassistant/components/lovelace/__init__.py:1-122]() |
| **Panel Custom** | Registers custom sidebar frontend panels | [homeassistant/components/panel_custom/__init__.py:1-80]() |
| **Image Upload** | Handles image uploads and storage serving | [homeassistant/components/image_upload/__init__.py:1-64]() |

Sources: [homeassistant/components/frontend/__init__.py:1-133](), [homeassistant/components/lovelace/__init__.py:1-122](), [homeassistant/components/panel_custom/__init__.py:1-80](), [homeassistant/components/image_upload/__init__.py:1-64]()

## Architecture: Natural Language Space to Code Entity Space

The following diagram bridges the user-facing "Natural Language Space" (voice/text inputs) to the "Code Entity Space" (intent handlers, service registries, and state machines) using concrete code symbols from the codebase.

### Natural Language Processing Flow

```mermaid
graph TD
    User["UserVoiceOrTextInput"] -->|"conversation.process"| ConvProcess["async_process"]
    
    subgraph "NaturalLanguageSpace"
        ConvProcess --> AgentManager["agent_manager.py:AgentManager"]
        AgentManager --> DefaultAgent["default_agent.py:DefaultAgent"]
        DefaultAgent --> HassilRecognize["hassil.recognize_best"]
    end
    
    subgraph "CodeEntitySpace"
        HassilRecognize -->|"IntentResult"| IntentAsyncHandle["intent.async_handle"]
        IntentAsyncHandle --> IntentHandler["helpers/intent.py:IntentHandler"]
        IntentHandler -->|"ServiceCall"| ServiceRegistry["HomeAssistant.services"]
        ServiceRegistry --> StateMachine["HomeAssistant.states"]
        StateMachine --> StateChange["EVENT_STATE_CHANGED"]
    end
```
Sources: [homeassistant/components/frontend/__init__.py:1-50](), [homeassistant/helpers/collection.py:1-40]()

## Architecture: Frontend Request and Dashboard Management

The second bridging diagram maps user interface interactions, static asset requests, and WebSocket client commands to underlying backend handlers and persistence stores.

### Frontend and Dashboard Request Flow

```mermaid
graph LR
    subgraph "UserInterfaceSpace"
        Browser["WebBrowserClient"]
    end

    subgraph "CodeEntitySpace"
        HTTPView["http/__init__.py:HomeAssistantView"]
        FrontendInit["frontend/__init__.py:async_setup"]
        LovelaceInit["lovelace/__init__.py:async_setup"]
        WSHandler["lovelace/websocket.py:websocket_lovelace_config"]
        StoreHelper["helpers/storage.py:Store"]
    end

    Browser -- "GET /" --> HTTPView
    HTTPView -- "IndexView" --> FrontendInit
    Browser -- "WebSocket Commands" --> WSHandler
    WSHandler -- "LovelaceConfig.async_json" --> LovelaceInit
    LovelaceInit -- "Read/Write JSON" --> StoreHelper
```
Sources: [homeassistant/components/frontend/__init__.py:1-100](), [homeassistant/components/lovelace/__init__.py:123-175](), [homeassistant/components/lovelace/websocket.py:116-147]()

## Key Sub-Systems

### Frontend and Dashboard System
The frontend component initializes the single-page application and handles panel registration, theme storage, and static file routing [homeassistant/components/frontend/__init__.py:1-50](). Dashboards are managed via the `lovelace` component, supporting both user-interface edits (`storage` mode) and configuration files (`yaml` mode) [homeassistant/components/lovelace/__init__.py:123-140](). Additionally, the `panel_custom` integration allows developers to register custom frontend panels and web components [homeassistant/components/panel_custom/__init__.py:80-145]().

For details, see [Frontend and Dashboard System](#4.1).

Sources: [homeassistant/components/frontend/__init__.py:1-100](), [homeassistant/components/lovelace/__init__.py:123-200](), [homeassistant/components/panel_custom/__init__.py:80-145]()

### Voice, Conversation, and AI Assistants
Home Assistant provides a comprehensive voice and natural language pipeline supporting intent recognition, speech-to-text (STT), text-to-speech (TTS), and integration with large language models (LLMs). The `conversation` component manages default agents and intent routing via `hassil`, translating conversational text into actionable domain service calls.

For details, see [Voice, Conversation, and AI Assistants](#4.2).

Sources: [homeassistant/components/frontend/__init__.py:1-30]()

### AI Task, Labs, and Mobile Clients
This subsystem covers experimental and extended user-facing capabilities, including the `ai_task` component for generative AI workloads, the `labs` component for gated experimental features, and the `mobile_app` component enabling webhook communication and push notifications for companion mobile apps.

For details, see [AI Task, Labs, and Mobile Clients](#4.3).

Sources: [homeassistant/components/frontend/__init__.py:1-30]()

---

For implementation details on static assets, themes, and Lovelace dashboards, see **[Frontend and Dashboard System](#4.1)**.
For voice processing, intent handling, and LLM assistants, see **[Voice, Conversation, and AI Assistants](#4.2)**.
For AI tasks, experimental features, and mobile companion app APIs, see **[AI Task, Labs, and Mobile Clients](#4.3)**.

---

