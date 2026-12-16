<!-- source: DeepWiki mcp.deepwiki.com · repo Anil-matcha/Open-Generative-AI · page 4 API Client and Data Flow · fetched 2026-11-12 -->

# API Client and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StandaloneShell.js
- packages/studio/src/muapi.js
- src/components/VideoStudio.js
- src/lib/muapi.js
- src/lib/pendingJobs.js

</details>



This page provides a high-level overview of the communication layer between the frontend studios and the Muapi.ai backend. The system utilizes an asynchronous "Submit-then-Poll" pattern to handle long-running generative tasks while maintaining state across page reloads via a local persistence layer.

## MuapiClient and Request Lifecycle

Communication is centralized in the `MuapiClient` class (or the shared `muapi.js` functions in the studio package). The lifecycle of a generation request follows a strict two-step process to accommodate the time-intensive nature of AI model inference.

1.  **Submission**: The client sends a `POST` request to a specific model endpoint (e.g., `/api/v1/flux-pro`) containing the user's parameters.
2.  **Request ID Extraction**: The backend returns a `request_id`.
3.  **Polling**: The client enters a loop, querying the `/api/v1/predictions/{requestId}/result` endpoint until a terminal state (`succeeded` or `failed`) is reached.

### Communication Flow Diagram

The following diagram illustrates the interaction between the React Studio components, the `MuapiClient`, and the remote API.

**System Data Flow: Component to API**
```mermaid
sequenceDiagram
    participant UI as "Studio Component [e.g. VideoStudio.js]"
    participant Client as "MuapiClient [src/lib/muapi.js]"
    participant Storage as "pendingJobs.js"
    participant API as "Muapi.ai Backend"

    UI->>Client: "generateVideo(params)"
    Client->>API: "POST /api/v1/{endpoint}"
    API-->>Client: "200 OK (request_id)"
    Client->>UI: "onRequestId(id)"
    UI->>Storage: "savePendingJob(job)"
    
    loop Polling
        Client->>API: "GET /api/v1/predictions/{id}/result"
        API-->>Client: "200 OK (status: processing)"
    end

    API-->>Client: "200 OK (status: succeeded, outputs: [...])"
    Client->>UI: "Return normalized result"
    UI->>Storage: "removePendingJob(id)"
```
Sources: [src/lib/muapi.js:171-200](), [packages/studio/src/muapi.js:42-61](), [src/lib/pendingJobs.js:3-20]()

## Generation Methods

The client provides specialized methods for different generative modalities. These methods are responsible for mapping high-level studio parameters into the specific JSON payloads expected by the Muapi.ai inference engines.

| Method | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `generateImage` | Text-to-Image / Image-to-Image | `prompt`, `aspect_ratio`, `image_url` |
| `generateVideo` | Text-to-Video | `prompt`, `duration`, `resolution` |
| `generateI2V` | Image-to-Video | `image_url`, `prompt`, `mode` |
| `processLipSync` | Audio-driven Lip Sync | `audio_url`, `image_url` / `video_url` |
| `uploadFile` | Asset Ingestion | `File` object (Multipart/form-data) |

For detailed documentation on payload construction and output normalization for each method, see **[MuapiClient — Generation Methods](#4.1)**.

Sources: [src/lib/muapi.js:27-114](), [packages/studio/src/muapi.js:63-120]()

## Polling and State Persistence

Because AI generations can take anywhere from seconds to minutes, the frontend must handle potential interruptions like page refreshes or browser crashes. 

*   **Polling Logic**: The `pollForResult` function implements fixed-interval retries (default 2000ms), checking for terminal statuses such as `completed`, `succeeded`, or `success`.
*   **Pending Jobs**: Before polling begins, the `requestId` is saved to `localStorage` via `savePendingJob`. 
*   **Session Resumption**: Upon initialization, each studio (e.g., `VideoStudio`) calls `getPendingJobs(studioType)` to identify any tasks that were in progress. It then re-attaches polling logic to these IDs, allowing the user to see their results even if they navigated away.

For details on the polling lifecycle and the persistence implementation, see **[Polling, Pending Jobs, and Session Resumption](#4.2)**.

**Code Entity Mapping: Persistence Layer**
```mermaid
graph TD
    subgraph "Browser Storage Space"
        LS[("localStorage: muapi_pending_jobs")]
    end

    subgraph "Code Entity Space"
        SPJ["savePendingJob() [src/lib/pendingJobs.js]"]
        RPJ["removePendingJob() [src/lib/pendingJobs.js]"]
        GPJ["getPendingJobs() [src/lib/pendingJobs.js]"]
    end

    SPJ -->| "JSON.stringify" | LS
    GPJ -->| "JSON.parse" | LS
    RPJ -->| "filter & save" | LS
```
Sources: [src/lib/pendingJobs.js:1-33](), [src/lib/muapi.js:123-169](), [src/components/VideoStudio.js:6-6]()

## Next.js API Proxy Layer

To bypass CORS restrictions and secure API keys, the frontend communicates with the backend through a proxy layer. 

*   **Base URL Resolution**: In the browser, `BASE_URL` is set to `/api` to target the local Next.js routes, while Electron or SSR environments call `https://api.muapi.ai` directly.
*   **Middleware**: Next.js middleware handles routing requests from `/api/v1/*` to the upstream Muapi servers.

For details on the proxy architecture and specialized upload routes, see **[Next.js API Proxy Layer](#4.3)**.

Sources: [packages/studio/src/muapi.js:6-9](), [components/StandaloneShell.js:12-12]()

---

