<!-- source: DeepWiki mcp.deepwiki.com · repo HaD0Yun/CozyClay · page 7 AI Video Generation · fetched 2026-11-12 -->

# AI Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/generation/client.js
- src/generation/session.js
- src/generation/shot-spec.js
- src/generation/use-generation.js
- src/shot.js
- test/generation/verify-session.mjs
- test/generation/verify-shot-spec.mjs
- tools/generation/bridge.mjs
- tools/generation/providers/runway.mjs

</details>



The AI Video Generation system in CozyClay provides a bridge between the 3D scene blocking environment and high-end video generation models. It translates 3D geometry (camera positions, subject framing, and focal lengths) into natural language cinematic prompts and handles the asynchronous lifecycle of remote generation tasks.

### Pipeline Overview

The generation pipeline follows a structured flow from the 3D viewport to a final video result:
1.  **Geometry Analysis**: `deriveShot` analyzes the spatial relationship between the camera and subjects to determine cinematic labels (e.g., "Medium Close-up", "Low Angle") [src/shot.js:67-123]().
2.  **Spec Compilation**: The system compiles a `ShotSpec` containing the prompt, visual conditioning (start/end frames), and provider-specific parameters [src/generation/shot-spec.js:17-40]().
3.  **Bridge Handoff**: The `client.js` layer communicates with a local node sidecar (`bridge.mjs`) which manages authentication and API calls to providers like Runway or Kling [tools/generation/bridge.mjs:61-125]().
4.  **Session Management**: `runGeneration` manages the polling loop, exponential backoff, and cancellation [src/generation/session.js:5-47]().

### Geometry to Language Mapping

The following diagram illustrates how raw 3D scene data is transformed into the `ShotSpec` used by AI models.

**Scene Geometry to Shot Specification**
```mermaid
graph TD
    subgraph "Natural Language Space (Prompting)"
        P["Prompt String"]
        SL["Slate Line"]
    end

    subgraph "Code Entity Space (Scene Logic)"
        DS["deriveShot()"]
        CP["composePrompt()"]
        CSS["compileShotSpec()"]
        PT["PRIME_SET"]
        LT["LEVEL_TABLE"]
        ST["SIZE_TABLE"]
    end

    Camera["cameraPos (x,y,z)"] --> DS
    Subject["subject (x,z,rot)"] --> DS
    FOV["fovRad"] --> DS

    DS --> LT
    DS --> ST
    DS --> PT

    LT -->|"cinematic label"| CP
    ST -->|"framing size"| CP
    PT -->|"focalMm"| CP

    CP --> P
    CP --> SL
    P --> CSS
    CSS -->|"ShotSpec Object"| Bridge["Generation Bridge"]
```
Sources: [src/shot.js:26-56](), [src/shot.js:67-123](), [src/generation/shot-spec.js:17-40]()

---

### System Components

#### Shot Spec and Prompt Composition
The system uses pure math to derive film vocabulary from geometry. It calculates the `screenFraction` (subject height vs. visible frame height) to select framing labels from `SIZE_TABLE` [src/shot.js:35-43](). It also snaps arbitrary FOV values to the `PRIME_SET` (14mm, 35mm, 50mm, etc.) to match the training data of image models [src/shot.js:26-31]().

For details, see [Shot Spec and Prompt Composition](#7.1).

#### Generation Session and Client
The `useGeneration` React hook provides the primary interface for components, managing a state machine that transitions through `validating`, `submitting`, `processing`, and `succeeded` [src/generation/use-generation.js:8-55](). The underlying `runGeneration` function handles the network lifecycle, including `AbortSignal` cancellation for active jobs [src/generation/session.js:5-47]().

For details, see [Generation Session and Client](#7.2).

#### Video Provider Integrations
CozyClay uses a sidecar bridge (`tools/generation/bridge.mjs`) to interact with external AI APIs. This keeps sensitive API keys (like `RUNWAYML_API_SECRET`) on the server/local machine rather than the browser [tools/generation/providers/runway.mjs:62-63](). The bridge supports multiple models including Runway Gen-4 Turbo, Seedance 2.0, and Google Veo 3.1 [tools/generation/providers/runway.mjs:4-9]().

For details, see [Video Provider Integrations](#7.3).

#### Result Modal and Export
Once a generation is successful, the `ResultModal` handles the handoff. It coordinates the export of the "Blocking Frame" (the 3D viewport capture) to use as a `startFrame` for image-to-video conditioning [src/generation/use-generation.js:38-50](). It also manages the download workflow for the final MP4 [tools/generation/bridge.mjs:98-107]().

For details, see [Result Modal and Export](#7.4).

---

### Generation Lifecycle

The following diagram maps the communication between the UI, the Generation Client, and the Bridge Sidecar.

**Generation Session Lifecycle**
```mermaid
sequenceDiagram
    participant UI as "useGeneration (React)"
    participant Session as "runGeneration (session.js)"
    participant Client as "client.js"
    participant Bridge as "bridge.mjs (Node.js)"
    participant Provider as "Runway/Kling API"

    UI->>Session: start(input)
    Session->>Client: validateGeneration(spec)
    Client->>Bridge: POST /generation/validate
    Bridge-->>Session: 200 OK (verdict)

    Session->>Client: submitGeneration(spec)
    Client->>Bridge: POST /generation/jobs
    Bridge->>Provider: API Submit
    Provider-->>Bridge: Task ID
    Bridge-->>Session: 202 Accepted (Job ID)

    loop Polling
        Session->>Client: getGenerationJob(id)
        Client->>Bridge: GET /generation/jobs/:id
        Bridge->>Provider: API Poll
        Provider-->>Bridge: Status (processing/succeeded)
        Bridge-->>Session: Job Object
    end

    Session-->>UI: Job Succeeded
```
Sources: [src/generation/session.js:20-39](), [src/generation/client.js:42-56](), [tools/generation/bridge.mjs:63-125](), [tools/generation/providers/runway.mjs:81-89]()

---

