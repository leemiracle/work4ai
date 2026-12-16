<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 8 Web UI · fetched 2026-11-19 -->

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/linear.py](pixelle_video/pipelines/linear.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [web/__init__.py](web/__init__.py)
- [web/app.py](web/app.py)
- [web/components/__init__.py](web/components/__init__.py)
- [web/components/faq.py](web/components/faq.py)
- [web/components/header.py](web/components/header.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)
- [web/pages/__init__.py](web/pages/__init__.py)
- [web/pipelines/base.py](web/pipelines/base.py)
- [web/pipelines/standard.py](web/pipelines/standard.py)
- [web/state/__init__.py](web/state/__init__.py)
- [web/state/session.py](web/state/session.py)

</details>



The Pixelle-Video Web UI is a multi-page **Streamlit** application designed for both high-level video creation and deep system configuration. It utilizes a modular component architecture, a robust internationalization (i18n) system, and a registry-based pipeline UI system to support diverse video generation workflows.

### Multi-Page Structure
The application entry point is defined in `web/app.py`, which uses `st.navigation` to manage the primary interface areas [web/app.py:40-58]().

| Page | Role | File |
| :--- | :--- | :--- |
| **Home** | Main generation interface for all video pipelines. | [web/pages/1_🎬_Home.py]() |
| **History** | Management of past tasks, video playback, and re-runs. | [web/pages/2_📚_History.py]() |
| **Settings** | (Sidebar/Dialog) LLM, Media API, and ComfyUI configuration. | [web/components/style_config.py]() |

### Core Layout & Registry
The generation interface follows a **Three-Column Layout** pattern implemented in `PipelineUI` subclasses [web/pipelines/standard.py:47-84](). This layout is orchestrated by a **Pipeline UI Registry** that allows the system to switch between different generation modes (e.g., Standard, Digital Human, Asset-Based) dynamically.

#### Pipeline UI Registry System
The `PipelineUI` base class defines the protocol for all generation interfaces [web/pipelines/base.py:21-40](). Concrete implementations register themselves via `register_pipeline_ui` [web/pipelines/base.py:46-49]().

```mermaid
graph TD
    subgraph "UI Registry [web/pipelines/base.py]"
        Registry["_pipeline_uis (Dict)"]
        RegFunc["register_pipeline_ui()"]
    end

    subgraph "Implementations"
        StdUI["StandardPipelineUI [web/pipelines/standard.py]"]
        DHUI["DigitalHumanPipelineUI"]
        AssetUI["AssetBasedPipelineUI"]
    end

    StdUI -- "registers" --> RegFunc
    DHUI -- "registers" --> RegFunc
    AssetUI -- "registers" --> RegFunc
    RegFunc --> Registry
    
    Registry -- "provides UI to" --> Home["Home Page [web/pages/1_🎬_Home.py]"]
```
**Sources:** [web/pipelines/base.py:1-58](), [web/pipelines/standard.py:31-88]()

---

### UI Data Flow & Service Integration
The Web UI interacts with the backend through the `PixelleVideoCore` service hub. This instance is managed within the Streamlit `session_state` and is automatically re-initialized if the underlying configuration (e.g., ComfyUI URL) changes [web/state/session.py:42-88]().

#### Service Lifecycle Diagram
This diagram shows how the Web UI entities connect to the core service classes.

```mermaid
graph LR
    subgraph "Web UI Layer"
        Session["st.session_state['pixelle_video']"]
        App["web/app.py"]
    end

    subgraph "Core Service Layer [pixelle_video/service.py]"
        Core["PixelleVideoCore"]
        LLM["LLMService"]
        Media["MediaService / APIProviderMediaService"]
    end

    App --> Session
    Session -- "Initializes/Caches" --> Core
    Core -- "dispatches to" --> LLM
    Core -- "dispatches to" --> Media
```
**Sources:** [web/state/session.py:42-88](), [pixelle_video/service.py:1-100]()

---

### Internationalization (i18n) System
The UI supports multiple languages through a JSON-based localization system. Locales are stored in `web/i18n/locales/` [web/i18n/locales/zh_CN.json:1-10]().

- **Language Detection:** Automatically detects system language on first run [web/state/session.py:24-30]().
- **Translation Utility:** The `tr()` function is used throughout the UI to fetch localized strings [web/components/header.py:27]().
- **Switching:** A language selector in the header allows hot-swapping locales, which triggers a session refresh [web/components/header.py:32-51]().

**Sources:** [web/i18n/locales/zh_CN.json:1-100](), [web/i18n/locales/en_US.json:1-100](), [web/state/session.py:31-40]()

---

### Major UI Areas

#### 1. Home Page & Generation UI
The primary workspace for creating videos. It provides inputs for topics or fixed scripts, BGM selection, and style configuration.
- **Key Components:** `render_content_input`, `render_style_config`, and `render_output_preview`.
- **For details, see [Home Page & Generation UI](#8.1).**

#### 2. History & Task Management
A dedicated page for auditing past work. It leverages the `PersistenceService` to index and retrieve metadata for every generation task.
- **Key Features:** Video playback, parameter duplication, and task deletion.
- **For details, see [History & Task Management](#8.2).**

#### 3. Settings & Configuration UI
A configuration panel for managing API keys and service connections.
- **Key Features:** Connection testing for ComfyUI/RunningHub and model discovery for API providers (DashScope, Kling, etc.).
- **For details, see [Settings & Configuration UI](#8.3).**

---
**Sources:** [web/app.py:40-62](), [web/pipelines/standard.py:13-88](), [web/state/session.py:42-88](), [web/components/faq.py:105-145]()

---

