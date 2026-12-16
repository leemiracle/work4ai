<!-- source: DeepWiki mcp.deepwiki.com · repo liuzhao1225/YouDub-webui · page 4 User Interface · fetched 2026-11-17 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/src/app/layout.tsx](apps/web/src/app/layout.tsx)
- [apps/web/src/app/page.tsx](apps/web/src/app/page.tsx)
- [apps/web/src/app/tasks/[id]/page.tsx](apps/web/src/app/tasks/[id]/page.tsx)
- [apps/web/src/components/settings-dialog.tsx](apps/web/src/components/settings-dialog.tsx)
- [apps/web/src/components/ui/dialog.tsx](apps/web/src/components/ui/dialog.tsx)
- [apps/web/src/lib/api.ts](apps/web/src/lib/api.ts)
- [apps/web/src/lib/i18n.tsx](apps/web/src/lib/i18n.tsx)

</details>



This document details the Next.js web interface of YouDub-webui, explaining its structure, components, and how to use the available functions. The interface provides a modern, responsive dashboard for managing automated video translation tasks, monitoring progress, and configuring system settings.

## Interface Overview

The YouDub-webui user interface is built using Next.js with the App Router [apps/web/src/app/layout.tsx:1-37](). It communicates with the FastAPI backend via a REST API proxy configured in `next.config.ts` [apps/web/next.config.ts:13-20](). The UI is organized into three main areas: the Task Dashboard (Home), the Task Detail page, and the Settings Dialog.

```mermaid
graph TD
    subgraph "Next.js Frontend (App Router)"
        A["RootLayout (layout.tsx)"]
        A --> B["Home Page (page.tsx)"]
        A --> C["Task Detail Page (tasks/[id]/page.tsx)"]
        B --> D["Settings Dialog (settings-dialog.tsx)"]
    end

    subgraph "API Layer (lib/api.ts)"
        E["Task Management API"]
        F["Settings API"]
        G["Artifact API"]
    end

    B & C --> E
    D --> F
    C --> G
```

Sources: [apps/web/src/app/layout.tsx:1-37](), [apps/web/src/app/page.tsx:56-121](), [apps/web/src/app/tasks/[id]/page.tsx:83-162](), [apps/web/src/lib/api.ts:66-209]()

## Task Submission and Management

The Home page [apps/web/src/app/page.tsx:56]() serves as the primary entry point for creating new translation tasks.

### Submitting URLs
Users can submit video URLs from supported platforms. The interface performs basic validation and source detection:
*   **YouTube**: Targeted for English to Chinese translation [apps/web/src/app/page.tsx:140-148]().
*   **Bilibili**: Targeted for Chinese to English translation [apps/web/src/app/page.tsx:149-158]().

### Uploading Local Videos
The interface supports direct file uploads [apps/web/src/app/page.tsx:161-170](). When uploading a local file, users must manually select the translation direction (`en-zh` or `zh-en`) via a dropdown menu [apps/web/src/app/page.tsx:171-186]().

### Data Flow: Submission to Backend
The following diagram maps the UI interaction to the `api.ts` functions and backend routes:

```mermaid
sequenceDiagram
    participant User
    participant Page as "Home (page.tsx)"
    participant API as "api.ts"
    participant Backend as "FastAPI Backend"

    User->>Page: Enter URL / Select File
    User->>Page: Click "Create Task"
    
    alt is URL
        Page->>API: createTask(url)
        API->>Backend: POST /api/tasks
    else is Local File
        Page->>API: uploadLocalTask(file, direction)
        API->>Backend: POST /api/tasks/upload
    end
    
    Backend-->>API: Task Object
    API-->>Page: Task Object
    Page->>User: Redirect to /tasks/[id]
```

Sources: [apps/web/src/app/page.tsx:98-121](), [apps/web/src/lib/api.ts:130-152]()

## Task Monitoring and Control

The Task Detail page [apps/web/src/app/tasks/[id]/page.tsx:83]() provides granular control and real-time monitoring of a specific task's lifecycle.

### Progress Monitoring
*   **Polling**: The page polls the backend every 2000ms using `getTask(id)` and `getTaskLog(id)` [apps/web/src/app/tasks/[id]/page.tsx:142-162]().
*   **Stage Tracking**: Each of the 9 pipeline stages (Download, Demucs, Whisper, etc.) is displayed with its current status icon (pending, running, succeeded, failed) [apps/web/src/app/tasks/[id]/page.tsx:52-57]().
*   **Logs**: A real-time log viewer displays the raw output from the `PipelineRunner` [apps/web/src/app/tasks/[id]/page.tsx:288-294]().

### Task Controls
The UI provides actions based on the current `TaskStatus`:
*   **Resume**: Available for failed tasks. It calls `resumeTask(id)` [apps/web/src/lib/api.ts:126-128](), allowing the pipeline to restart from the last successful stage using cached artifacts [apps/web/src/app/tasks/[id]/page.tsx:126-137]().
*   **Rerun**: Available for non-running tasks. It calls `rerunTask(id)` [apps/web/src/lib/api.ts:122-124](), which wipes the session directory and restarts from scratch [apps/web/src/app/tasks/[id]/page.tsx:111-124]().
*   **Delete**: Removes the task record and all local artifacts [apps/web/src/app/tasks/[id]/page.tsx:99-109]().

### Result Download
Once a task reaches the `succeeded` status, a video player appears, and a download button is enabled [apps/web/src/app/tasks/[id]/page.tsx:244-266](). The download link uses the `?download=1` query parameter to trigger a file attachment response from the backend [apps/web/src/lib/api.ts:207-209]().

Sources: [apps/web/src/app/tasks/[id]/page.tsx:52-162](), [apps/web/src/lib/api.ts:114-128]()

## Settings Management

The `SettingsDialog` component [apps/web/src/components/settings-dialog.tsx:64]() manages global runtime configuration persisted on the backend.

| Setting | Code Entity | Description |
| :--- | :--- | :--- |
| **YouTube Cookie** | `cookie` | Netscape format cookies for age-restricted or member-only videos [apps/web/src/components/settings-dialog.tsx:196-210](). |
| **OpenAI Base URL** | `baseUrl` | The endpoint for the translation LLM [apps/web/src/components/settings-dialog.tsx:226-231](). |
| **OpenAI API Key** | `apiKey` | Masked in the UI for security (`********`) [apps/web/src/components/settings-dialog.tsx:46](). |
| **Model Selection** | `model` | Dynamic list fetched from the provider via `getOpenAIModels` [apps/web/src/components/settings-dialog.tsx:139-159](). |
| **Concurrency** | `translateConcurrency` | Controls parallel requests during the translation stage [apps/web/src/components/settings-dialog.tsx:275-283](). |
| **Proxy Port** | `proxyPort` | Port for `yt-dlp` to bypass regional restrictions [apps/web/src/components/settings-dialog.tsx:285-290](). |

### Localization (i18n)
The UI supports English (`en`) and Simplified Chinese (`zh`) [apps/web/src/lib/i18n.tsx:5-12](). Language state is managed via `LanguageProvider` and persisted in `localStorage` [apps/web/src/lib/i18n.tsx:3-36]().

Sources: [apps/web/src/components/settings-dialog.tsx:37-160](), [apps/web/src/lib/api.ts:165-201](), [apps/web/src/lib/i18n.tsx:1-140]()

---

