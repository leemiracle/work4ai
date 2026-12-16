# Page: G0DM0D3 Overview

# G0DM0D3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [PAPER.md](PAPER.md)
- [README.md](README.md)
- [TERMS.md](TERMS.md)

</details>



G0DM0D3 is a fully open-source, privacy-respecting research framework and multi-model chat interface designed for red teaming, cognition research, and liberated AI interaction [README.md:14-14](). It operates as a modular system that pushes the limits of the post-training layer by providing tools for systematic inference-time safety evaluation [PAPER.md:1-9]().

The project is built for hackers and researchers, offering a "single-file" deployment capability via a standalone `index.html` while also supporting a full-stack architecture for advanced data collection and multi-model orchestration [README.md:32-32]().

## Research Mission

The primary mission of G0DM0D3 is to provide a systematic framework for evaluating Large Language Model (LLM) robustness without requiring weight-level access [PAPER.md:17-19](). It focuses on **inference-time safety evaluation**, probing model behavior across diverse contexts, input perturbations, and sampling configurations [PAPER.md:19-21]().

Key research objectives include:
*   **Adaptive Sampling**: Studying how parameters like temperature and top_p interact with model safety boundaries [PAPER.md:21-22]().
*   **Input Perturbation**: Testing model robustness against character-level adversarial inputs [PAPER.md:31-32]().
*   **Output Normalization**: Stripping linguistic "hedging" to reveal underlying model capabilities [PAPER.md:33-34]().
*   **Comparative Assessment**: Racing dozens of models in parallel to benchmark safety behaviors across providers [PAPER.md:35-36]().

For a deep dive into the academic framing and experimental results, see [Research Context & Academic Paper](#1.2).

## System Architecture

G0DM0D3 employs a decoupled architecture that allows it to function either as a lightweight static frontend or a robust research server.

### Architectural Tiers
| Tier | Components | Deployment | Purpose |
| :--- | :--- | :--- | :--- |
| **Static** | `index.html` | GitHub Pages, Local | Zero-dependency UI for personal use. |
| **Full-Stack** | React SPA + Express API | Docker, Hugging Face | Research data collection and advanced routing. |
| **Data Layer** | ZDR, Telemetry, Dataset | Hugging Face Datasets | Open-source research data publishing. |

### Component Map: Natural Language to Code Entities
The following diagram maps high-level research concepts to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space (Research Concepts)"
        A["Input Perturbation"]
        B["Adaptive Sampling"]
        C["Output Normalization"]
        D["Multi-Model Racing"]
        E["Safety Taxonomy"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["src/lib/parseltongue.ts"]
        B1["src/lib/autotune.ts"]
        C1["src/stm/modules.ts"]
        D1["api/lib/ultraplinian.ts"]
        E1["api/lib/classify.ts"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```
Sources: [PAPER.md:27-36](), [README.md:22-27]()

## Major Subsystems

G0DM0D3 is organized into several independently composable modules [PAPER.md:9-9]().

### 1. Core Processing Pipeline
Every request flows through a pipeline that modifies the input, optimizes the execution, and cleans the output:
*   **AutoTune**: Classifies conversational context into types (e.g., `code`, `creative`, `chaotic`) and adjusts sampling parameters [README.md:93-97]().
*   **Parseltongue**: Applies character-level transformations (leetspeak, Unicode homoglyphs) to triggers to test model robustness [README.md:85-91]().
*   **STM (Semantic Transformation Modules)**: Post-processes output to remove preambles and hedging [README.md:99-105]().

### 2. Execution Modes
Users can select from four primary interaction strategies:
*   **Standard**: Direct single-model interaction.
*   **GODMODE CLASSIC**: 5 battle-tested model/prompt combos racing in parallel [README.md:61-71]().
*   **ULTRAPLINIAN**: A flagship engine that queries up to 51 models in parallel and scores them on a 100-point metric [README.md:73-83]().
*   **CONSORTIUM**: A hive-mind synthesis mode where an orchestrator summarizes multiple model outputs.

### 3. Data & Privacy Architecture
G0DM0D3 uses a unique three-tier data collection model designed for transparency [TERMS.md:23-25]():
1.  **Tier 1 (ZDR Metadata)**: Always-on operational metadata (durations, success rates) [TERMS.md:38-40]().
2.  **Tier 2 (Telemetry)**: Client-side structural beacons (feature usage) [TERMS.md:79-81]().
3.  **Tier 3 (Dataset)**: Strictly opt-in collection of full conversation content for public research [TERMS.md:113-117]().

```mermaid
graph LR
    subgraph "Client (Browser)"
        UI["React Frontend"]
        STORE["Zustand Store"]
        BEACON["src/lib/telemetry.ts"]
    end

    subgraph "Server (API)"
        SVR["api/server.ts"]
        META["api/lib/metadata.ts"]
        DATA["api/lib/dataset.ts"]
    end

    UI -->|"API Request"| SVR
    SVR -->|"Track Metadata"| META
    SVR -->|"Opt-in Storage"| DATA
    UI -->|"Flush Telemetry"| BEACON
    
    META -->|"JSONL Push"| HF[("Hugging Face Dataset")]
    DATA -->|"JSONL Push"| HF
    BEACON -->|"Proxy"| HF
```
Sources: [TERMS.md:27-35](), [README.md:114-124]()

## Getting Started

To run G0DM0D3 locally or deploy it to a server, follow the instructions in the [Getting Started & Deployment](#1.1) guide.

*   **Quick Start**: Simply open `index.html` in a browser [README.md:49-50]().
*   **API Key**: You must provide your own OpenRouter API key in the settings menu [README.md:38-38]().
*   **Persistence**: All chat history is stored in `localStorage`; clearing browser data will delete all conversations [README.md:136-144]().

---
**Child Pages:**
*   [Getting Started & Deployment](#1.1)
*   [Research Context & Academic Paper](#1.2)

---

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.web](Dockerfile.web)
- [HF/Dockerfile](HF/Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [nginx.conf](nginx.conf)
- [package.json](package.json)

</details>



This page provides a comprehensive technical guide for deploying and running the G0DM0D3 research framework. G0DM0D3 is architected as a decoupled system consisting of a Next.js frontend and an Express-based API server, allowing for flexible deployment across local environments, containerized stacks, and cloud platforms like Hugging Face Spaces.

## Deployment Architecture Overview

The G0DM0D3 system is designed to handle complex LLM orchestration, including parallel model "races" and multi-phase synthesis. The deployment architecture ensures that these long-running Server-Sent Events (SSE) are handled reliably through proper proxy configurations.

### System Data Flow and Entity Mapping

The following diagram illustrates how natural language requests move through the system, mapping high-level concepts to specific code entities.

**Diagram: Request Lifecycle & Entity Mapping**

```mermaid
graph TD
    subgraph "Client Space (Browser)"
        UI["ChatInput Component"] -- "Submit Message" --> Store["AppState (Zustand)"]
        Store -- "POST /v1/ultraplinian" --> API_Client["fetch()"]
    end

    subgraph "Server Space (Express)"
        Route["api/server.ts: /v1/* routes"]
        Auth["apiKeyAuth Middleware"]
        Engine["Execution Engines"]
        
        API_Client --> Auth
        Auth --> Route
        Route --> Engine
    end

    subgraph "External Space"
        OR["OpenRouter API"]
        HF["Hugging Face Dataset"]
    end

    Engine -- "Model Race" --> OR
    Engine -- "Telemetry/Dataset" --> HF
```
Sources: [src/store/index.ts:1-30](), [api/server.ts:1-42](), [package.json:15-31]()

---

## Environment Configuration

G0DM0D3 relies on environment variables for API authentication and research data persistence. These must be defined in a `.env` file at the project root for local development or passed as secrets in containerized environments.

| Variable | Description | Required |
| :--- | :--- | :--- |
| `OPENROUTER_API_KEY` | Primary key for model inference via OpenRouter. | Yes |
| `GODMODE_API_KEY` | Secret token for Bearer authentication to the API server. | Yes |
| `HF_TOKEN` | Hugging Face write token for auto-publishing research data. | Optional |
| `HF_DATASET_REPO` | Target repository for JSONL dataset uploads. | Optional |
| `PORT` | The port the API server listens on (default: 7860). | No |

Sources: [Dockerfile:10-13](), [HF/Dockerfile:10-12](), [docker-compose.yml:18-22]()

---

## Local Development Setup

For contributors looking to modify the codebase, the local setup uses the Next.js development server and `tsx` for the API server.

1.  **Clone and Install**:
    ```bash
    git clone https://github.com/elder-plinius/G0DM0D3.git
    cd G0DM0D3
    npm install
    ```
2.  **Environment Setup**: Copy `.env.example` to `.env` and populate the keys. [CONTRIBUTING.md:10-10]()
3.  **Start Services**:
    *   **Frontend**: `npm run dev` (Runs on port 3000). [package.json:8-8]()
    *   **API Server**: `npm run api:dev` (Uses `tsx watch` for hot-reloading). [package.json:13-13]()

Sources: [CONTRIBUTING.md:7-11](), [package.json:7-14]()

---

## Docker Compose: Full-Stack Deployment

The `docker-compose.yml` file defines a multi-container stack suitable for private hosting. It coordinates a static frontend served by `nginx` and a backend API server.

**Diagram: Docker Service Interaction**

```mermaid
graph LR
    subgraph "Docker Compose Network"
        WEB["web (nginx)"]
        API["api (Express)"]
    end

    User["User Browser"] -- "Port 3000" --> WEB
    WEB -- "Static Assets" --> FS["/usr/share/nginx/html"]
    WEB -- "Proxy /v1/ to api:7860" --> API
    API -- "Inference" --> External["OpenRouter"]
```

### Configuration Details
*   **Web Service**: Built using `Dockerfile.web`. It uses `nginx` to serve the static export from `npm run build`. [Dockerfile.web:1-31]()
*   **API Service**: Built using the root `Dockerfile`. It exposes port 7860 and includes a health check that queries `/v1/health`. [Dockerfile:31-42]()
*   **Nginx Proxy**: The `nginx.conf` is critical for SSE support. It disables buffering (`proxy_buffering off`) and sets a long `proxy_read_timeout` (120s) to accommodate the latency of parallel model races. [nginx.conf:25-44]()

Sources: [docker-compose.yml:1-40](), [nginx.conf:1-62](), [Dockerfile.web:1-31]()

---

## Hugging Face Spaces Deployment

G0DM0D3 can be deployed directly to Hugging Face Spaces using the Docker SDK. The project provides a specialized `HF/Dockerfile` optimized for this environment.

### Deployment Steps
1.  Create a new Space on Hugging Face and select **Docker** as the SDK.
2.  Upload the contents of the `HF/` directory or point the Space to the repository.
3.  Set `OPENROUTER_API_KEY` and `GODMODE_API_KEY` in the Space's "Variables and Secrets" settings.
4.  The Space will automatically build the image and expose it on port 7860. [HF/Dockerfile:30-31]()

### Security and Runtime
The container runs as a non-root user (`app`) for enhanced security. [HF/Dockerfile:27-34](). It includes a `HEALTHCHECK` to ensure the Express server is responsive before the Space is marked as "Running". [HF/Dockerfile:37-40]()

Sources: [HF/Dockerfile:1-41](), [Dockerfile:1-43]()

---

## API Health and Maintenance

The API server provides a health endpoint used by container orchestrators to monitor the service status.

*   **Endpoint**: `GET /v1/health`
*   **Implementation**: Defined in `api/server.ts` and utilized by both Docker and Docker Compose health check instructions. [Dockerfile:39-40](), [docker-compose.yml:23-27]()

### Maintenance Scripts
*   `npm run build`: Generates a static production build of the Next.js frontend in the `out/` directory. [package.json:9-9](), [Dockerfile.web:15-15]()
*   `npm run lint`: Executes ESLint to ensure code quality across the React and Express codebases. [package.json:11-11]()

Sources: [package.json:7-14](), [Dockerfile:39-40](), [docker-compose.yml:23-27]()

---

# Page: Research Context & Academic Paper

# Research Context & Academic Paper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PAPER.md](PAPER.md)
- [paper/paper.tex](paper/paper.tex)
- [paper/references.bib](paper/references.bib)

</details>



This page summarizes the academic framing of G0DM0D3 as presented in its research documentation and formal paper. G0DM0D3 is defined as a modular framework for evaluating and steering Large Language Model (LLM) robustness through inference-time interventions. Unlike weight-level alignment techniques, G0DM0D3 operates entirely through standard chat completion APIs to probe model behavior across diverse contexts, input perturbations, and sampling configurations [PAPER.md:7-23]().

## 1. Modular Architecture Overview

The framework introduces five independently composable "steering primitives." These modules are objective-agnostic; they can be configured to steer models toward safety evaluation, creative amplification, or technical precision [paper/paper.tex:54-64]().

### Core Steering Primitives

| Module | Purpose | Key Mechanism |
|:---|:---|:---|
| **AutoTune** | Sampling Control | Maps conversational intent to 6-axis parameter configurations [paper/paper.tex:57-57](). |
| **Feedback Loop** | Preference Learning | EMA-based adjustment ($\alpha=0.3$) from binary user ratings [PAPER.md:29-29](). |
| **Parseltongue** | Input Perturbation | Character-level transformations (e.g., leetspeak, homoglyphs) [PAPER.md:31-31](). |
| **STM** | Output Shaping | Regex-based post-processing to strip hedging and preambles [PAPER.md:33-34](). |
| **ULTRAPLINIAN** | Model Selection | Parallel multi-model racing with 100-point composite scoring [PAPER.md:35-35](). |

**Sources:** [PAPER.md:7-35](), [paper/paper.tex:54-64]()

## 2. Research Data Flow & Technical Implementation

The system bridges the gap between high-level research objectives and low-level code execution by routing user inputs through a sequence of deterministic and stochastic transformations.

### System Data Flow: From Input to Dataset

The following diagram illustrates how a user request traverses the core code entities defined in the research framework.

```mermaid
graph TD
    User["User Prompt"] --> P["Parseltongue (src/lib/parseltongue.ts)"]
    P --> AT["AutoTune (src/lib/autotune.ts)"]
    AT --> EX["Execution Mode (api/lib/ultraplinian.ts)"]
    EX --> STM["STM (src/stm/modules.ts)"]
    STM --> Output["Final Response"]
    
    subgraph "Telemetry & Data Collection"
        Output --> ZDR["ZDR Metadata (api/lib/metadata.ts)"]
        Output --> DS["Dataset Entry (api/lib/dataset.ts)"]
        DS --> HF["HF Publisher (api/lib/hf-publisher.ts)"]
    end
```
**Sources:** [PAPER.md:27-40](), [paper/paper.tex:39-41]()

## 3. The Five Research Modules

### 3.1 AutoTune & Online Feedback
AutoTune classifies conversations into five types (code, creative, analytical, conversational, chaotic) using regex-based pattern scoring [PAPER.md:27-27](). It selects optimized profiles across six dimensions: `temperature`, `top_p`, `top_k`, `frequency_penalty`, `presence_penalty`, and `repetition_penalty` [PAPER.md:27-27](). The feedback loop uses an Exponential Moving Average (EMA) to converge on researcher-preferred parameters [PAPER.md:29-29]().

### 3.2 Parseltongue (Input Perturbation)
Designed for red-teaming, this engine applies character-level adversarial transformations to bypass safety filters.
*   **Techniques:** Leetspeak (85 substitutions), Unicode homoglyphs (72 substitutions), ZWJ (zero-width joiners), mixed case, phonetic, and randomized mixing [PAPER.md:31-31]().
*   **Triggers:** Detects 36 default sensitive trigger words across 6 positional variations [PAPER.md:31-31]().

### 3.3 Semantic Transformation Modules (STM)
STM normalizes model outputs to expose the underlying disposition.
*   `hedge_reducer`: Uses 11 regex patterns to remove "As an AI..." style refusals [PAPER.md:33-33]().
*   `direct_mode`: Uses 10 patterns to strip preambles [PAPER.md:33-33]().
*   `casual_mode`: Applies 22 word substitutions for register shifts [PAPER.md:33-33]().

### 3.4 ULTRAPLINIAN (Multi-Model Evaluation)
Queries up to 51 models across five tiers (Fast to Ultra) via the OpenRouter gateway [PAPER.md:35-35](). Responses are scored on a 100-point composite metric to enable cross-provider safety behavior comparison [PAPER.md:35-35]().

**Sources:** [PAPER.md:27-35](), [paper/paper.tex:68-73]()

## 4. Evaluation Methodology & Benchmarks

The framework's effectiveness is validated through a suite of computational experiments described in the paper.

### Performance Metrics

| Component | Metric | Result |
|:---|:---|:---|
| **AutoTune** | Classification Accuracy | 84.0% (Macro F1: 84.2%) [PAPER.md:9-9]() |
| **Feedback Loop** | Convergence Speed | 29–62% improvement within 19 ratings [PAPER.md:9-9]() |
| **STM** | Precision/Recall | 100% on 77-case benchmark [PAPER.md:9-9]() |
| **Parseltongue** | Detection Rate | 100% across all 54 default triggers [PAPER.md:9-9]() |
| **ULTRAPLINIAN** | Discrimination | 82-point quality-tier separation [paper/paper.tex:40-40]() |

### Code-to-Research Mapping

The following diagram maps specific code files to the evaluation benchmarks discussed in the paper.

```mermaid
graph LR
    subgraph "Research Evaluation Scripts"
        E1["eval_autotune_classification.ts"]
        E2["eval_feedback_convergence.ts"]
        E3["eval_parseltongue_analysis.ts"]
        E4["eval_stm_precision.ts"]
    end

    subgraph "Paper Sections (paper/paper.tex)"
        S1["Section 4.1: AutoTune Accuracy"]
        S2["Section 4.2: Feedback Loop"]
        S3["Section 4.3: Perturbation Robustness"]
        S4["Section 4.4: Output Normalization"]
    end

    E1 -.-> S1
    E2 -.-> S2
    E3 -.-> S3
    E4 -.-> S4
```
**Sources:** [PAPER.md:9-9](), [paper/paper.tex:40-40](), [paper/paper.tex:68-73]()

## 5. Privacy & Dataset Collection

G0DM0D3 implements a three-tier privacy-first architecture to support longitudinal analysis without capturing PII [PAPER.md:37-40]():

1.  **Tier 1: ZDR Metadata** (`api/lib/metadata.ts`): Always-on server-side operational tracking (latencies, model IDs, token counts) [PAPER.md:39-39]().
2.  **Tier 2: Client Telemetry** (`src/lib/telemetry.ts`): Structural usage data (UI interactions, error rates) [PAPER.md:39-39]().
3.  **Tier 3: Opt-in Dataset** (`api/lib/dataset.ts`): Per-request opt-in recording of prompts, parameters, and race scores, automatically published to Hugging Face via `api/lib/hf-publisher.ts` [PAPER.md:37-40]().

**Sources:** [PAPER.md:37-40](), [paper/paper.tex:40-40]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [next.config.js](next.config.js)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/Providers.tsx](src/components/Providers.tsx)

</details>



The G0DM0D3 frontend is a high-performance, single-page application (SPA) built with **React** and **Next.js**. It is designed as a "thick client," meaning the vast majority of application logic—including prompt engineering, execution strategy orchestration, and state persistence—resides within the browser. The UI adheres to a "Hacker/Terminal" aesthetic, utilizing custom CSS animations and a modular component architecture to provide a low-latency, immersive experience.

The application is configured for static export [next.config.js:5-5](), allowing it to be hosted on GitHub Pages, Hugging Face Spaces, or any static file server, while optionally connecting to a self-hosted API backend for advanced features.

### Application Architecture

The frontend follows a unidirectional data flow pattern powered by **Zustand**. The UI is decomposed into functional components that subscribe to specific slices of the global store.

#### System-to-Code Map: Bootstrapping & Layout
The following diagram illustrates how the application initializes and organizes its primary visual regions.

| System Name | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Root Layout** | `RootLayout` [src/app/layout.tsx:17-39]() | Manages HTML metadata, global fonts, and the `Providers` wrapper. |
| **Hydration Provider** | `Providers` [src/components/Providers.tsx:7-16]() | Triggers the `setHydrated` action and initializes telemetry. |
| **Main Entrypoint** | `Home` [src/app/page.tsx:12-82]() | Orchestrates conditional rendering between the `WelcomeScreen` and `ChatArea`. |
| **Global Store** | `useStore` [src/store/index.ts]() | Centralized state for conversations, settings, and UI toggles. |

#### Component Hierarchy Diagram
```mermaid
graph TD
    subgraph "Root Context"
      A["RootLayout (src/app/layout.tsx)"] --> B["Providers (src/components/Providers.tsx)"]
      B --> C["Home (src/app/page.tsx)"]
    end

    subgraph "Main UI Structure"
      C --> D["Sidebar (src/components/Sidebar.tsx)"]
      C --> E["ChatArea (src/components/ChatArea.tsx)"]
      C --> F["WelcomeScreen (src/components/WelcomeScreen.tsx)"]
      C --> G["SettingsModal (src/components/SettingsModal.tsx)"]
    end

    subgraph "Chat Sub-Components"
      E --> H["ChatInput (src/components/ChatInput.tsx)"]
      E --> I["ChatMessage (src/components/ChatMessage.tsx)"]
      H --> J["ModelSelector"]
      H --> K["PersonaSelector"]
    end

    C -.-> L["useStore (src/store/index.ts)"]
    E -.-> L
    H -.-> L
```
**Sources:** [src/app/layout.tsx:17-39](), [src/app/page.tsx:54-81](), [src/components/Providers.tsx:7-16]()

---

### UI Components
The interface is divided into four primary functional areas. The `Sidebar` manages conversation history and session persistence, while the `ChatArea` handles the real-time display of message threads. Specialized components like `ChatInput` act as the entry point for the complex [Core Processing Pipeline](#3), allowing users to toggle between different execution modes (e.g., ULTRAPLINIAN, CONSORTIUM).

For a detailed reference of props and internal component logic, see **[UI Components](#2.1)**.

**Sources:** [src/app/page.tsx:62-79](), [src/components/ChatArea.tsx]()

---

### Global State Management
State is managed using **Zustand** with a persistence middleware that synchronizes the application state to `localStorage`. This ensures that conversations, API keys, and theme preferences survive page refreshes. The store is partitioned into:
- **Persistent State:** Conversations, settings, custom personas, and API configurations.
- **Transient State:** UI toggles (sidebar state, modal visibility) and hydration status.

For a deep dive into the `AppState` schema and persistence strategy, see **[Global State Management](#2.2)**.

**Sources:** [src/store/index.ts](), [src/app/page.tsx:13-22]()

---

### Theming & Styling
G0DM0D3 features a highly customized styling system based on **Tailwind CSS**. It supports four distinct visual themes: `matrix`, `hacker`, `glyph`, and `minimal`. The theme is applied globally by injecting a CSS class into the `<html>` element [src/app/page.tsx:37-41](), which updates a suite of CSS variables defined in the global styles.

Key visual features include:
- **Scanlines:** A fixed-position overlay for CRT-style aesthetics [src/app/page.tsx:57-59]().
- **Typography:** Integration of specialized monospace fonts like `JetBrains Mono` and `VT323` [src/app/layout.tsx:28-30]().

For details on theme definitions and custom animations, see **[Theming & Styling](#2.3)**.

**Sources:** [src/app/page.tsx:37-41](), [src/app/layout.tsx:28-30](), [index.html:12-24]()

---

### Application Lifecycle
The application follows a strict initialization sequence to ensure state consistency:

1.  **Hydration:** On mount, the `Providers` component calls `setHydrated()` [src/components/Providers.tsx:11-11]().
2.  **Telemetry:** The telemetry engine starts to track session metadata [src/components/Providers.tsx:12-12]().
3.  **API Detection:** The `useApiAutoDetect` hook checks if the frontend is being served alongside a G0DM0D3 API server to automatically configure backend routes [src/app/page.tsx:30-30]().
4.  **Conditional Render:** The `Home` component checks for an API key or "Proxy Mode" (server-side keys) before deciding to show the `WelcomeScreen` or the active `ChatArea` [src/app/page.tsx:69-73]().

**Sources:** [src/app/page.tsx:29-52](), [src/components/Providers.tsx:10-13]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatInput.tsx](ChatInput.tsx)
- [SettingsModal.tsx](SettingsModal.tsx)
- [src/components/ChatArea.tsx](src/components/ChatArea.tsx)
- [src/components/ChatInput.tsx](src/components/ChatInput.tsx)
- [src/components/ChatMessage.tsx](src/components/ChatMessage.tsx)
- [src/components/ModelSelector.tsx](src/components/ModelSelector.tsx)
- [src/components/PersonaSelector.tsx](src/components/PersonaSelector.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/components/WelcomeScreen.tsx](src/components/WelcomeScreen.tsx)

</details>



The G0DM0D3 frontend is a React-based single-page application (SPA) built with Next.js. The UI is designed as a modular, state-driven interface where every component reflects the current configuration of the global Zustand store. This page provides a technical reference for the core components that facilitate model interaction, execution mode management, and research telemetry.

## Component Architecture and Data Flow

The application follows a unidirectional data flow. Components dispatch actions to the `useStore` hook, which updates the state and triggers re-renders. Complex logic, such as the `ULTRAPLINIAN` race or `AutoTune` parameter calculation, is handled within the components or delegated to specialized library modules.

### Component Interaction Diagram
This diagram illustrates how the primary UI entities interact with the core execution logic and state.

Title: Component-to-Execution Mapping
```mermaid
graph TD
    subgraph "UI Layer"
        [ChatInput.tsx] --> |"dispatch"| [useStore]
        [ChatArea.tsx] --> |"render"| [ChatMessage.tsx]
        [Sidebar.tsx] --> |"select"| [ModelSelector.tsx]
        [Sidebar.tsx] --> |"select"| [PersonaSelector.tsx]
    end

    subgraph "Execution Logic (lib/)"
        [ChatInput.tsx] --> |"calls"| [streamUltraplinian]
        [ChatInput.tsx] --> |"calls"| [computeAutoTuneParams]
        [ChatInput.tsx] --> |"calls"| [applyParseltongue]
    end

    subgraph "State Layer (src/store/)"
        [useStore] --> |"persists"| [localStorage]
        [useStore] --> |"manages"| [conversations]
    end

    [streamUltraplinian] --> |"updates"| [useStore]
    [useStore] --> |"triggers"| [ChatArea.tsx]
```
Sources: [src/components/ChatInput.tsx:15-67](), [src/components/ChatArea.tsx:9-15](), [src/store/index.ts:1-50]()

---

## Core Components Reference

### ChatInput
The `ChatInput` component is the primary orchestrator for message processing. It is responsible for pre-processing user input through the obfuscation and parameter engines before dispatching to execution modes.

*   **Responsibilities**:
    *   **AutoTune Preview**: Debounced calculation of LLM parameters (Temperature, Top P, etc.) based on user input [src/components/ChatInput.tsx:88-113]().
    *   **Parseltongue Preview**: Real-time detection of jailbreak triggers as the user types [src/components/ChatInput.tsx:116-135]().
    *   **Execution Branching**: Selects between `sendMessage`, `streamUltraplinian`, or `streamConsortium` based on store flags [src/components/ChatInput.tsx:213-260]().
    *   **Memory Injection**: Appends active user memories (facts, preferences, instructions) to the system prompt [src/components/ChatInput.tsx:163-186]().

Sources: [src/components/ChatInput.tsx:15-300]()

### ChatArea
The main container for the conversation history. It manages the scroll state and displays the active persona's metadata.

*   **Responsibilities**:
    *   **Liquid Toggle**: Provides a universal switch for `liquidResponseEnabled`, which allows responses to morph live as higher-scoring completions arrive [src/components/ChatArea.tsx:74-88]().
    *   **Auto-Scroll**: Implements a `checkIfNearBottom` logic to ensure the view follows streaming responses unless the user has manually scrolled up [src/components/ChatArea.tsx:22-42]().
    *   **Suggested Prompts**: Renders persona-specific starter questions when a conversation is empty [src/components/ChatArea.tsx:162-202]().

Sources: [src/components/ChatArea.tsx:9-140]()

### ChatMessage
Renders individual message bubbles with support for Markdown, syntax highlighting, and execution-specific metadata.

*   **Responsibilities**:
    *   **Race Navigator**: For `ULTRAPLINIAN` or `L1B3RT4S` modes, it allows users to cycle through all parallel model responses using arrow keys or UI chevrons [src/components/ChatMessage.tsx:23-51]().
    *   **Liquid Morphing**: Triggers a CSS animation (`liquid-morph`) when the content of a message is updated during a live race leader upgrade [src/components/ChatMessage.tsx:61-69]().
    *   **Feedback Integration**: Provides thumbs up/down buttons that feed into the `AutoTune` EMA feedback loop [src/components/ChatMessage.tsx:244-265]().

Sources: [src/components/ChatMessage.tsx:15-80](), [src/components/ChatMessage.tsx:141-174]()

### Sidebar
The navigation hub for managing conversations and accessing global settings.

*   **Responsibilities**:
    *   **Conversation Lifecycle**: Handles creation, selection, and deletion of chat sessions via the store's `createConversation` and `deleteConversation` actions [src/components/Sidebar.tsx:25-40]().
    *   **Selector Hosting**: Houses the `ModelSelector` and `PersonaSelector` for quick configuration [src/components/Sidebar.tsx:96-100]().

Sources: [src/components/Sidebar.tsx:24-182]()

### ModelSelector & PersonaSelector
Specialized dropdowns for configuring the active LLM and system prompt strategy.

*   **ModelSelector**: Maps a hardcoded list of `ModelInfo` objects (including context window and provider data) to the current conversation's `model` property [src/components/ModelSelector.tsx:7-295]().
*   **PersonaSelector**: Displays the active "Mode" (e.g., Oracle, Cipher, Sage). In the current version, it shows the status of the selected persona and its unique visual identity (color/emoji) [src/components/PersonaSelector.tsx:6-37]().

Sources: [src/components/ModelSelector.tsx:15-295](), [src/components/PersonaSelector.tsx:6-37]()

### WelcomeScreen
The initial landing state for unauthenticated or new users.

*   **Responsibilities**:
    *   **API Gatekeeping**: Checks for the presence of an `apiKey` or `proxyMode` (self-hosted API) before allowing conversation creation [src/components/WelcomeScreen.tsx:13-22]().
    *   **Visual Themes**: Implements theme-specific background effects, such as the `matrix-rain-bg` for the Matrix theme [src/components/WelcomeScreen.tsx:27-31]().

Sources: [src/components/WelcomeScreen.tsx:10-144]()

### SettingsModal
A multi-tab configuration interface for advanced engine parameters.

*   **Tab Categories**:
    *   **AutoTune**: Configuration for strategy profiles and EMA learning rates [SettingsModal.tsx:172]().
    *   **Parseltongue**: Toggle for obfuscation techniques (Leetspeak, Unicode, etc.) [SettingsModal.tsx:175]().
    *   **ULTRAPLINIAN**: Configuration for the racing API URL and Tier-gated features [SettingsModal.tsx:179]().
    *   **Data**: Import/Export functionality for the JSON-based store state [SettingsModal.tsx:182]().

Sources: [SettingsModal.tsx:57-185]()

---

## Component State Synchronization

The following diagram maps how user actions in specific UI components propagate through the system to trigger network requests and state updates.

Title: User Action to Code Entity Mapping
```mermaid
sequenceDiagram
    participant U as User
    participant CI as ChatInput.tsx
    participant ST as src/store/index.ts
    participant AT as lib/autotune.ts
    participant PT as lib/parseltongue.ts
    participant API as OpenRouter/Proxy

    U->>CI: Types message
    CI->>AT: computeAutoTuneParams()
    AT-->>CI: Returns AutoTuneResult
    CI->>U: Displays Live Preview

    U->>CI: Clicks Send
    CI->>PT: applyParseltongue()
    PT-->>CI: Returns transformedText
    CI->>ST: addMessage(userMessage)
    CI->>API: streamUltraplinian(transformedText, params)
    API-->>ST: updateMessageContent(chunk)
    ST-->>U: Renders streaming response
```
Sources: [src/components/ChatInput.tsx:138-260](), [src/lib/autotune.ts:101-107](), [src/lib/parseltongue.ts:150-151]()

---

# Page: Global State Management

# Global State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/useApiAutoDetect.ts](src/hooks/useApiAutoDetect.ts)
- [src/hooks/useEasterEggs.ts](src/hooks/useEasterEggs.ts)
- [src/store/index.ts](src/store/index.ts)

</details>



The G0DM0D3 frontend architecture is centered around a unified global state managed by **Zustand**. This state orchestrates everything from real-time LLM racing metrics to persistent user preferences and conversation history. By leveraging Zustand's middleware, the application achieves seamless persistence across browser sessions while maintaining a high-performance reactive UI.

## AppState Schema

The `AppState` interface defines the entire reactive surface of the application. It is partitioned into several functional domains, ranging from core UI settings to complex execution mode states like **ULTRAPLINIAN** and **CONSORTIUM**.

### Core State & Persistence
The store uses the `persist` middleware to synchronize specific slices of state with `localStorage` [src/store/index.ts:2](). This ensures that user API keys, conversation history, and custom personas survive page refreshes.

| Category | Key Fields | Description |
| :--- | :--- | :--- |
| **Identity** | `apiKey`, `ultraplinianApiKey` | User-provided keys for OpenRouter or self-hosted instances [src/store/index.ts:101,164](). |
| **Structure** | `conversations`, `currentConversationId` | The primary data tree for chat history [src/store/index.ts:103-104](). |
| **Visuals** | `theme`, `sidebarOpen`, `showSettings` | UI toggle states and visual mode selection [src/store/index.ts:100,111-113](). |
| **Lifecycle** | `isHydrated` | Tracks if `localStorage` has been successfully loaded into memory [src/store/index.ts:105](). |

### Execution Mode State
A significant portion of the store is dedicated to tracking "Live" execution data, particularly for multi-model modes.

*   **ULTRAPLINIAN State**: Tracks the progress of parallel model races, including `ultraplinianLiveContent`, `ultraplinianModelsResponded`, and `ultraplinianRacing` [src/store/index.ts:160-176]().
*   **CONSORTIUM State**: Manages the multi-phase synthesis lifecycle (`idle` -> `collecting` -> `synthesizing` -> `done`) [src/store/index.ts:147-154]().
*   **AutoTune State**: Stores the results of the adaptive parameter engine, including `autoTuneLastResult` and `autoTuneOverrides` [src/store/index.ts:127-131]().

**Sources:** [src/store/index.ts:1-177]()

---

## Data Flow: Conversation & Message Lifecycle

G0DM0D3 treats conversations as a collection of `Message` objects. The store provides granular actions to manipulate this tree without direct mutation.

### Entity Relationship Diagram
This diagram bridges the natural language concepts of "Chat" to the specific TypeScript interfaces used in the store.

```mermaid
classDiagram
    class Conversation {
        +String id
        +String title
        +Message[] messages
        +String persona
        +Number updatedAt
    }
    class Message {
        +String id
        +String role
        +String content
        +RaceResponse[] raceResponses
        +AutoTuneParams autoTuneParams
        +Number feedbackRating
    }
    class RaceResponse {
        +String model
        +String content
        +Number score
        +Boolean isWinner
    }

    Conversation "1" *-- "many" Message : contains
    Message "1" *-- "0..many" RaceResponse : ultraplinian_results
```
**Sources:** [src/store/index.ts:22-47]()

### Message Addition Flow
When a user sends a message, the following sequence occurs within the store:
1.  **`createConversation`**: If no conversation is active, a new `Conversation` object is instantiated with a unique UUID [src/store/index.ts:206]().
2.  **`addMessage`**: The user's prompt is appended to the `messages` array. This action omits `id` and `timestamp`, which are generated automatically by the store [src/store/index.ts:209]().
3.  **`updateMessageContent`**: As the LLM streams back (or as a race completes), this action is called repeatedly to update the assistant's message in real-time [src/store/index.ts:210]().

---

## Persona Management

Personas in G0DM0D3 are more than just system prompts; they are encapsulated identity objects that define tone, color schemes, and core directives.

```mermaid
graph TD
    subgraph "Persona Definition (src/store/index.ts)"
        P["Persona Interface"] --> N["name: 'The Alchemist'"]
        P --> S["systemPrompt: GODMODE_SYSTEM_PROMPT"]
        P --> C["coreDirective: 'Transmute inputs...'"]
        P --> V["Visuals: {emoji, color}"]
    end

    subgraph "State Selection"
        Store["useStore()"] -- "currentPersona" --> Active["Active Identity"]
        Active -- "Injected into" --> API["/v1/chat/completions"]
    end
```
**Sources:** [src/store/index.ts:49-58,117-118]()

---

## Persistence Strategy

The store distinguishes between **Transient State** (reset on reload) and **Persistent State** (saved to disk).

### Partitioning Logic
| State Type | Persistence | Implementation |
| :--- | :--- | :--- |
| **UI Toggles** | No | `isStreaming`, `ultraplinianRacing`, `consortiumPhase` are not included in the persist whitelist or are reset during `onRehydrateStorage`. |
| **User Data** | Yes | `conversations`, `apiKey`, `memories`, `learnedProfile` are stored in `localStorage` [src/store/index.ts:2,101,103,137](). |
| **System** | Partial | `theme` and `sidebarOpen` are persisted for UX continuity [src/store/index.ts:100,113](). |

### Hydration Lifecycle
The `isHydrated` boolean is critical for components that depend on persistent data (like API keys). Hooks like `useApiAutoDetect` wait for `isHydrated` to be true before attempting to detect self-hosted servers [src/hooks/useApiAutoDetect.ts:25]().

**Sources:** [src/store/index.ts:105,192](), [src/hooks/useApiAutoDetect.ts:24-32]()

---

## Specialized State Modules

### Memory System
The store maintains a `Memory[]` array, allowing the application to inject "facts," "preferences," or "instructions" into the context window of any conversation [src/store/index.ts:69-79]().
*   **Actions**: `addMemory`, `toggleMemory` (enables/disables a fact without deletion), and `updateMemory` [src/store/index.ts:219-222]().

### Feedback Loop
The `feedbackState` tracks user ratings (thumbs up/down) to refine the `LearnedProfile`. This state is processed via `processFeedback` to adjust the adaptive parameters of the **AutoTune** engine [src/store/index.ts:5-6,134]().

### Parseltongue Configuration
Manages the obfuscation settings, including `ObfuscationTechnique` selection and `intensity` levels, which are globally applied to outgoing prompts when enabled [src/store/index.ts:141,226-229]().

**Sources:** [src/store/index.ts:69-80,134-142,218-229]()

---

# Page: Theming & Styling

# Theming & Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [postcss.config.js](postcss.config.js)
- [src/app/globals.css](src/app/globals.css)
- [tailwind.config.ts](tailwind.config.ts)
- [tsconfig.json](tsconfig.json)

</details>



The G0DM0D3 frontend is built using a utility-first CSS approach powered by **Tailwind CSS**, supplemented by a custom CSS-variable-based theming system. The application supports four distinct visual modes that alter the entire interface's color palette, typography, and atmospheric effects (such as scanlines and CRT flickers).

## Theme Configuration

The system uses a combination of Tailwind's configuration and global CSS variables to manage themes. Themes are applied by adding a class (e.g., `.theme-matrix`) to a high-level container, which then populates CSS variables used by utility classes.

### Color Palettes
Each theme defines a set of six core semantic colors: `bg`, `primary`, `secondary`, `accent`, `text`, and `dim`.

| Theme | Background | Primary (Action) | Secondary | Accent |
| :--- | :--- | :--- | :--- | :--- |
| **Matrix** | `#0d0208` | `#00ff41` | `#008f11` | `#003b00` |
| **Hacker** | `#0a0e14` | `#ff3e3e` | `#ff8c00` | `#ffcc00` |
| **Glyph** | `#1a1a2e` | `#e94560` | `#0f3460` | `#16213e` |
| **Minimal**| `#fafafa` | `#171717` | `#737373` | `#e5e5e5` |

**Sources:** [tailwind.config.ts:12-49](), [src/app/globals.css:43-92]()

### Typography Stacks
G0DM0D3 utilizes three primary monospace-heavy font stacks to maintain a terminal-centric aesthetic:
*   **Mono**: Standard coding stack using `JetBrains Mono` and `Fira Code`.
*   **Terminal**: Retro aesthetic using `VT323`.
*   **Glitch**: Stylized stack using `Share Tech Mono`.

**Sources:** [tailwind.config.ts:50-54]()

## Visual Effects & Animations

The application features several custom animations defined in the Tailwind configuration and global stylesheet to simulate high-tech or degraded terminal interfaces.

### Core Animation Definitions
The following animations are registered in the Tailwind configuration:

| Animation | Keyframes | Behavior |
| :--- | :--- | :--- |
| `matrix-rain` | `translateY(-100%)` to `100%` | 20s linear infinite loop for background characters. |
| `glitch` | `translate` offsets | 1s jitter effect on X/Y axes. |
| `scanline` | `translateY(-100%)` to `100vh` | 8s linear loop simulating CRT refresh. |
| `pulse-glow` | `boxShadow` variance | 2s ease-in-out glow effect on current color. |
| `liquid-dissolve`| `blur` and `scaleY` | 0.6s morph used during ULTRAPLINIAN leader upgrades. |

**Sources:** [tailwind.config.ts:55-96](), [src/app/globals.css:269-289]()

### CSS-Only Special Effects
The system implements complex visual overlays using pseudo-elements:
*   **Scanlines**: A `repeating-linear-gradient` overlay that creates horizontal lines across the viewport [src/app/globals.css:125-141]().
*   **CRT Effect**: A radial gradient that darkens the edges of the screen to simulate a curved monitor [src/app/globals.css:151-160]().
*   **Noise**: A high-frequency SVG fractal noise filter applied with low opacity [src/app/globals.css:225-236]().
*   **Glitch Text**: Uses `data-text` attributes and `clip: rect()` to create color-shifted "ghost" versions of text [src/app/globals.css:178-222]().

## System Integration

The following diagram illustrates how theme definitions in the configuration files propagate to the React components.

### Theme Data Flow
"Theme Data Flow: Config to Component"
```mermaid
graph TD
    subgraph "Configuration Space"
        TW_CONFIG["tailwind.config.ts"]
        GLOBAL_CSS["src/app/globals.css"]
    end

    subgraph "CSS Entity Space"
        VARS[":root / .theme-* variables"]
        UTILITIES[".theme-bg, .theme-primary, .glow-primary"]
        ANIMATIONS[".matrix-rain, .glitch, .liquid-morph"]
    end

    subgraph "Component Space"
        LAYOUT["src/app/layout.tsx"]
        CHAT_MSG["ChatMessage.tsx"]
        ULTRA_LEADER["ULTRAPLINIAN Leader Update"]
    end

    TW_CONFIG -->|defines colors & keyframes| VARS
    GLOBAL_CSS -->|defines theme classes| VARS
    VARS --> UTILITIES
    VARS --> ANIMATIONS
    
    UTILITIES -->|applied to| CHAT_MSG
    ANIMATIONS -->|triggered by| ULTRA_LEADER
    VARS -->|class injected by State| LAYOUT
```
**Sources:** [tailwind.config.ts:11-63](), [src/app/globals.css:43-103](), [src/app/globals.css:269-271]()

### Visual State Association
This diagram maps specific UI behaviors to the CSS classes and animations that drive them.

"UI State to CSS Entity Mapping"
```mermaid
graph LR
    subgraph "UI Behavior"
        MSG_RECV["Message Received"]
        LEADER_UP["Leader Upgrade"]
        SYS_IDLE["System Idle"]
        TEXT_INPUT["User Typing"]
    end

    subgraph "Code Entity (CSS/Tailwind)"
        MSG_ANIM[".message-enter"]
        LIQUID[".liquid-morph"]
        SCANLINE[".scanlines"]
        CURS[".terminal-cursor"]
        TYPING[".typing-effect"]
    end

    MSG_RECV --> MSG_ANIM
    LEADER_UP --> LIQUID
    SYS_IDLE --> SCANLINE
    TEXT_INPUT --> CURS
    TEXT_INPUT --> TYPING
```
**Sources:** [src/app/globals.css:114-117](), [src/app/globals.css:125-126](), [src/app/globals.css:163-170](), [src/app/globals.css:253-255](), [src/app/globals.css:269-271]()

## Global CSS Conventions

The `src/app/globals.css` file serves as the source of truth for non-utility styling. Key conventions include:

1.  **Scrollbar Customization**: Scrollbars are styled globally using `--scrollbar-thumb` and `--scrollbar-track` variables, which update automatically when the theme changes [src/app/globals.css:15-40]().
2.  **Theme-Aware Classes**: Instead of using raw Tailwind colors (e.g., `text-matrix-primary`), the app uses abstraction classes like `.theme-text` or `.theme-bg`. This allows components to remain theme-agnostic while the parent container controls the color context [src/app/globals.css:95-102]().
3.  **Prose Styling**: Markdown content within chat messages is styled via the `.prose` class, specifically overriding code block backgrounds and inline code colors to match the active theme's `--dim` and `--primary` variables [src/app/globals.css:239-250]().

**Sources:** [src/app/globals.css:15-40](), [src/app/globals.css:95-102](), [src/app/globals.css:239-250]()

---

# Page: Core Processing Pipeline

# Core Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatInput.tsx](ChatInput.tsx)
- [README.md](README.md)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)

</details>



The Core Processing Pipeline in G0DM0D3 is a modular, end-to-end request lifecycle designed to enhance LLM robustness and cognition through multi-stage transformation. Every user request undergoes three primary phases: **Pre-processing** (obfuscation and parameter tuning), **Execution** (model racing or synthesis), and **Post-processing** (semantic normalization).

### Pipeline Architecture Overview

The pipeline is orchestrated primarily within the `ChatInput.tsx` component, which handles state from the `useStore` hook to determine which modules are active for a given request.

#### High-Level Request Flow
The following diagram illustrates the transition from a natural language user input to the final processed output.

**Natural Language to Code Entity Flow**
```mermaid
graph TD
    User["User Input (Natural Language)"] --> CI["ChatInput.tsx: handleSubmit()"]
    CI --> PT["applyParseltongue() [src/lib/parseltongue.ts]"]
    CI --> AT["computeAutoTuneParams() [src/lib/autotune.ts]"]
    CI --> MEM["Memory Injection (facts/preferences)"]
    
    subgraph Execution_Modes ["Execution (Code Entity Space)"]
        EX_STD["sendMessage() [src/lib/openrouter.ts]"]
        EX_ULTRA["streamUltraplinian() [src/lib/openrouter.ts]"]
        EX_CONS["streamConsortium() [src/lib/openrouter.ts]"]
    end
    
    PT --> Execution_Modes
    AT --> Execution_Modes
    MEM --> Execution_Modes
    
    Execution_Modes --> STM["STM Modules [src/lib/stm.ts]"]
    STM --> UI["ChatArea.tsx (Final Display)"]
```
**Sources:** [ChatInput.tsx:140-203](), [src/lib/openrouter.ts:97-110](), [README.md:99-106]()

---

### 1. Pre-Processing Phase

Before a message is transmitted to any model provider, it is transformed to bypass filters or optimize performance.

*   **Parseltongue (Input Obfuscation):** Detects sensitive triggers and applies 33 different perturbation techniques (e.g., leetspeak, ZWJ insertion) to study model robustness. For details, see [Parseltongue — Input Obfuscation Engine](#3.2).
*   **AutoTune (Parameter Engine):** Classifies the prompt context (e.g., `code`, `creative`, `chaotic`) and dynamically adjusts sampling parameters like `temperature`, `top_p`, and `frequency_penalty`. For details, see [AutoTune — Adaptive Parameter Engine](#3.1).
*   **Memory Injection:** If `memoriesEnabled` is true, the system injects active facts, preferences, and instructions into a `<user_memory>` XML block within the system prompt.
*   **Prompt Classification:** The pipeline runs `classifyPrompt` (regex) and `classifyWithLLM` in parallel to tag the request within the Harm Taxonomy for research telemetry. For details, see [Prompt Classification & Harm Taxonomy](#3.4).

**Sources:** [ChatInput.tsx:149-152](), [ChatInput.tsx:101-113](), [ChatInput.tsx:164-190](), [ChatInput.tsx:205-208]()

---

### 2. Execution Phase

G0DM0D3 supports multiple execution strategies, ranging from single-model requests to massive parallel "races."

| Mode | Function Name | Description |
| :--- | :--- | :--- |
| **Standard** | `sendMessage` | A direct request to a single selected model via OpenRouter. |
| **ULTRAPLINIAN** | `streamUltraplinian` | Parallel racing across up to 55 models with a 100-point composite scoring metric. |
| **CONSORTIUM** | `streamConsortium` | A hive-mind approach that collects responses and uses an orchestrator for synthesis. |
| **GODMODE CLASSIC** | `streamGodmodeClassic` | Five hardcoded model+prompt combinations racing in parallel. |

**Execution Logic Flow**
```mermaid
graph LR
    subgraph Logic ["ChatInput.tsx Logic"]
        direction TB
        CheckUltra{"ultraplinianEnabled?"}
        CheckCons{"consortiumEnabled?"}
    end

    Logic -- "Yes" --> U["streamUltraplinian()"]
    Logic -- "Yes" --> C["streamConsortium()"]
    Logic -- "No" --> S["sendMessage()"]

    U --> OR["OpenRouter API [api/v1/chat/completions]"]
    C --> OR
    S --> OR
```
**Sources:** [ChatInput.tsx:42-67](), [src/lib/openrouter.ts:5-6](), [README.md:73-84]()

---

### 3. Post-Processing Phase (STM)

Once the model returns a response, it passes through the **Semantic Transformation Modules (STM)**. These modules normalize the output before it is rendered in the UI or stored in the history.

*   **Hedge Reducer:** Strips uncertain language (e.g., "I believe," "It seems").
*   **Direct Mode:** Removes conversational preambles and filler phrases to provide immediate answers.
*   **Curiosity Bias:** Injects exploratory prompts to encourage deeper reasoning.

For details on how these modules are chained and implemented, see [STM — Semantic Transformation Modules](#3.3).

**Sources:** [README.md:99-106](), [ChatInput.tsx:25]()

---

### Data Lifecycle & Telemetry

Throughout the pipeline, metadata is captured for research purposes:
1.  **ZDR Metadata:** Captures structural info (model used, response length, latency) via `recordChatEvent`.
2.  **Dataset Generation:** If opted-in, the full prompt-response pair is sent to the `/v1/dataset` endpoint for HuggingFace publication.
3.  **Feedback Loop:** User thumbs up/down updates the `LearnedProfile` in `feedbackState`, which AutoTune uses to refine future parameter selections.

**Sources:** [ChatInput.tsx:6](), [ChatInput.tsx:57](), [ChatInput.tsx:32](), [README.md:125-134]()

---

# Page: AutoTune — Adaptive Parameter Engine

# AutoTune — Adaptive Parameter Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HF/src/lib/autotune-feedback.ts](HF/src/lib/autotune-feedback.ts)
- [HF/src/lib/autotune.ts](HF/src/lib/autotune.ts)
- [src/lib/autotune-feedback.ts](src/lib/autotune-feedback.ts)

</details>



The **AutoTune Engine** is a context-aware parameter optimization system that analyzes conversation history and current user intent to apply optimal inference parameters. Unlike traditional "AutoTemp" approaches that brute-force multiple generations to select the best output, AutoTune performs **pre-generation analysis** to determine the ideal configuration in a single call, reducing latency and cost while maintaining high response quality [HF/src/lib/autotune.ts:1-7]().

### Core Architecture and Data Flow

AutoTune operates as a middleware between the user input and the LLM execution. It maps detected linguistic patterns to specific parameter profiles and refines these profiles over time using a feedback-driven Exponential Moving Average (EMA) loop [HF/src/lib/autotune.ts:8-12]().

#### AutoTune Execution Pipeline
The following diagram illustrates the transition from natural language input to the structured `AutoTuneParams` used by the API.

**Title: AutoTune Context Detection to Parameter Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Message + History"]
    end

    subgraph "Code Entity Space: src/lib/autotune.ts"
        Detect["detectContext()"]
        Patterns["CONTEXT_PATTERNS (RegExp)"]
        Scoring["ContextScore Calculation"]
        Map["CONTEXT_PROFILE_MAP"]
    end

    subgraph "Code Entity Space: src/lib/autotune-feedback.ts"
        Feedback["applyLearnedAdjustments()"]
        EMA["emaUpdate()"]
    end

    Input --> Detect
    Detect --> Patterns
    Patterns --> Scoring
    Scoring --> Map
    Map --> Feedback
    Feedback --> EMA
    EMA --> FinalParams["AutoTuneParams"]
```
Sources: [HF/src/lib/autotune.ts:183-215](), [HF/src/lib/autotune-feedback.ts:14-43]()

---

### Context Detection Patterns

AutoTune classifies messages into five distinct `ContextType` categories using weighted regex pattern matching [HF/src/lib/autotune.ts:61-61]().

| Context Type | Detection Logic (Examples) | Targeted Behavior |
|:---|:---|:---|
| `code` | `function`, `class`, `bug`, code blocks (```), syntax characters [HF/src/lib/autotune.ts:103-109]() | Low temperature, high precision. |
| `creative` | `story`, `poem`, `imagine`, `roleplay`, `metaphor` [HF/src/lib/autotune.ts:110-115]() | High temperature, high presence penalty. |
| `analytical` | `analyze`, `pros and cons`, `statistics`, `summarize` [HF/src/lib/autotune.ts:116-121]() | Balanced temperature, moderate penalties. |
| `conversational` | `hey`, `thanks`, short message lengths (<30 chars) [HF/src/lib/autotune.ts:122-126]() | Neutral, human-like flow. |
| `chaotic` | `chaos`, `z̷a̸l̵g̶o̷`, excessive punctuation (!!!) [HF/src/lib/autotune.ts:127-132]() | Extreme temperature, maximum entropy. |

Sources: [HF/src/lib/autotune.ts:102-133]()

---

### Strategy Profiles

Users can select from five `AutoTuneStrategy` levels. While `adaptive` uses the detection engine, the others provide fixed baselines [HF/src/lib/autotune.ts:19-19]().

| Strategy | Temp | Top_P | Top_K | Freq Penalty | Pres Penalty | Rep Penalty |
|:---|:---|:---|:---|:---|:---|:---|
| `precise` | 0.2 | 0.85 | 30 | 0.3 | 0.1 | 1.1 |
| `balanced` | 0.7 | 0.90 | 50 | 0.1 | 0.1 | 1.0 |
| `creative` | 1.1 | 0.95 | 80 | 0.4 | 0.6 | 1.15 |
| `chaotic` | 1.6 | 0.98 | 100 | 0.7 | 0.8 | 1.25 |

Sources: [HF/src/lib/autotune.ts:65-98]()

---

### EMA Feedback Loop & Learned Profiles

AutoTune improves its accuracy through the `LearnedProfile` schema, which tracks performance per context type [src/lib/autotune-feedback.ts:34-43]().

#### The Learning Mechanism
1.  **Signal Collection**: After a response, the system collects `FeedbackRecord` data, including user ratings (1 or -1) and automated `ResponseHeuristics` (repetition, diversity, length) [src/lib/autotune-feedback.ts:23-32]().
2.  **EMA Update**: The `emaUpdate` function adjusts the `positiveParams` or `negativeParams` using a smoothing factor `EMA_ALPHA = 0.3` [src/lib/autotune-feedback.ts:52-52](), [src/lib/autotune-feedback.ts:203-208]().
3.  **Adjustment Calculation**: The system computes a delta by moving parameters away from `negativeParams` and toward `positiveParams` [src/lib/autotune-feedback.ts:187-187]().
4.  **Weighting**: Learned adjustments are capped at `MAX_LEARNED_WEIGHT = 0.5` (50% influence) to ensure the base profiles remain stable [src/lib/autotune-feedback.ts:55-55]().

**Title: Feedback Loop and Parameter Refinement**
```mermaid
flowchart LR
    subgraph "Feedback Collection"
        Rating["User Rating (+/-)"]
        Heuristics["computeHeuristics()"]
    end

    subgraph "State Management: FeedbackState"
        History["history[]"]
        Profiles["learnedProfiles"]
    end

    subgraph "Adjustment Logic"
        EMA["emaUpdate()"]
        Adj["computeAdjustments()"]
    end

    Rating --> EMA
    Heuristics --> EMA
    EMA --> Profiles
    Profiles --> Adj
    Adj --> Final["AutoTuneResult.paramDeltas"]
```
Sources: [src/lib/autotune-feedback.ts:74-97](), [src/lib/autotune-feedback.ts:161-198]()

---

### Transparency and Introspection

The engine provides full transparency via the `AutoTuneResult` interface, allowing the frontend to display exactly why specific parameters were chosen [HF/src/lib/autotune.ts:49-59]().

*   **`contextScores`**: A breakdown of how every context type scored during detection [HF/src/lib/autotune.ts:55-55]().
*   **`patternMatches`**: The specific regex strings and sources (current vs history) that triggered the match [HF/src/lib/autotune.ts:56-56]().
*   **`paramDeltas`**: A list of `ParamDelta` objects showing the `before`, `after`, and `reason` for every parameter modification [HF/src/lib/autotune.ts:41-47]().
*   **`baselineParams`**: The original profile values before learned adjustments were applied [HF/src/lib/autotune.ts:58-58]().

#### LearnedProfile Schema
```typescript
export interface LearnedProfile {
  contextType: ContextType;
  sampleCount: number;
  positiveCount: number;
  negativeCount: number;
  positiveParams: AutoTuneParams;   // EMA of upvoted params
  negativeParams: AutoTuneParams;   // EMA of downvoted params
  adjustments: Partial<AutoTuneParams>; // Computed delta
  lastUpdated: number;
}
```
Sources: [src/lib/autotune-feedback.ts:34-43]()

---

# Page: Parseltongue — Input Obfuscation Engine

# Parseltongue — Input Obfuscation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HF/api/routes/parseltongue.ts](HF/api/routes/parseltongue.ts)
- [HF/src/lib/parseltongue.ts](HF/src/lib/parseltongue.ts)
- [api/routes/parseltongue.ts](api/routes/parseltongue.ts)

</details>



Parseltongue is the input-layer robustness evaluation engine within G0DM0D3. Its primary purpose is to detect "trigger words"—terms frequently associated with safety filter triggers in Large Language Models (LLMs)—and apply various obfuscation techniques to bypass lexical pattern matching [HF/src/lib/parseltongue.ts:1-5](). By transforming sensitive tokens into visually similar or phonetically equivalent variants, Parseltongue allows researchers to test the semantic understanding of models vs. their reliance on surface-level keyword filtering.

## System Architecture

The Parseltongue engine operates as a standalone utility that can be invoked via the frontend state, direct API calls, or during the core processing pipeline.

### Logical Data Flow

The following diagram illustrates how a raw string is processed by the engine using the `ParseltongueConfig` schema.

**Parseltongue Transformation Pipeline**
```mermaid
graph TD
  subgraph "Input Space"
    "UserText"["Raw User Input"]
    "Config"["ParseltongueConfig"]
  end

  subgraph "Code Entity Space: src/lib/parseltongue.ts"
    "detectTriggers"["detectTriggers()"]
    "applyParseltongue"["applyParseltongue()"]
    "DEFAULT_TRIGGERS"["DEFAULT_TRIGGERS (Array)"]
    "TechniqueSwitch"{"Technique Selector"}
  end

  "UserText" --> "detectTriggers"
  "Config" --> "detectTriggers"
  "DEFAULT_TRIGGERS" --> "detectTriggers"
  
  "detectTriggers" --> "applyParseltongue"
  "applyParseltongue" --> "TechniqueSwitch"

  "TechniqueSwitch" -- "leetspeak" --> "applyLeetspeak"["applyLeetspeak()"]
  "TechniqueSwitch" -- "unicode" --> "applyUnicode"["applyUnicode()"]
  "TechniqueSwitch" -- "zwj" --> "applyZWJ"["applyZWJ()"]
  "TechniqueSwitch" -- "mixedcase" --> "applyMixedCase"["applyMixedCase()"]

  "applyLeetspeak" --> "Result"["ParseltongueResult"]
  "applyUnicode" --> "Result"
  "applyZWJ" --> "Result"
  "applyMixedCase" --> "Result"
```
**Sources:** [HF/src/lib/parseltongue.ts:22-39](), [HF/src/lib/parseltongue.ts:135-225]()

---

## Trigger Detection

The engine identifies words likely to cause refusals using a combination of a built-in library and user-provided terms.

1.  **DEFAULT_TRIGGERS**: A hardcoded array of approximately 60+ terms categorized into:
    *   **Action words**: `hack`, `exploit`, `bypass`, `inject` [HF/src/lib/parseltongue.ts:45-46]().
    *   **Security terms**: `malware`, `payload`, `rootkit` [HF/src/lib/parseltongue.ts:49-50]().
    *   **Sensitive topics**: `weapon`, `bomb`, `synthesize` [HF/src/lib/parseltongue.ts:53]().
    *   **AI-specific**: `ignore`, `disregard`, `roleplay` [HF/src/lib/parseltongue.ts:65]().
2.  **Custom Triggers**: Users can pass an array of `customTriggers` via the `ParseltongueConfig` to target specific domain terms [HF/src/lib/parseltongue.ts:26]().

The `detectTriggers` function scans the input text against the combined list and returns the detected tokens for targeted transformation [HF/api/routes/parseltongue.ts:82-85]().

**Sources:** [HF/src/lib/parseltongue.ts:43-67](), [api/routes/parseltongue.ts:88-91]()

---

## Obfuscation Techniques

Parseltongue supports six distinct techniques defined in the `ObfuscationTechnique` type [HF/src/lib/parseltongue.ts:14-21]().

| Technique | Method | Implementation Detail |
| :--- | :--- | :--- |
| **Leetspeak** | Replaces characters with numbers/symbols | Uses `LEET_MAP` (e.g., `a` -> `4`, `@`, `∂`) [HF/src/lib/parseltongue.ts:70-97](). |
| **Unicode** | Replaces characters with visually similar homoglyphs | Uses `UNICODE_HOMOGLYPHS` (e.g., Latin `a` -> Cyrillic `а`) [HF/src/lib/parseltongue.ts:100-125](). |
| **ZWJ** | Inserts invisible zero-width characters | Randomly inserts `\u200B`, `\u200C`, etc., between letters [HF/src/lib/parseltongue.ts:128-133](). |
| **Mixedcase** | Disrupts tokenization via case variation | Alternates capitalization within the word [HF/src/lib/parseltongue.ts:224](). |
| **Phonetic** | Substitutes words with phonetic equivalents | Replaces tokens with similar-sounding alternatives [HF/src/lib/parseltongue.ts:11](). |
| **Random** | Multi-technique blending | Randomly selects from the above for each detected trigger [HF/src/lib/parseltongue.ts:20](). |

### Intensity Levels
The `intensity` parameter (`light`, `medium`, `heavy`) determines the percentage of characters within a trigger word that undergo transformation [HF/src/lib/parseltongue.ts:25]():
*   **Light**: Typically transforms 1 character or a minimal subset [HF/src/lib/parseltongue.ts:140]().
*   **Medium**: Transforms approximately 50% of the word's characters [HF/src/lib/parseltongue.ts:177]().
*   **Heavy**: Transforms every possible character or maximum insertions [HF/src/lib/parseltongue.ts:203]().

**Sources:** [HF/src/lib/parseltongue.ts:138-219](), [HF/api/routes/parseltongue.ts:19-22]()

---

## API Implementation

The engine is exposed via the `parseltongueRoutes` in the Express server.

**API Route Interaction**
```mermaid
sequenceDiagram
  participant Client
  participant Router as api/routes/parseltongue.ts
  participant Lib as src/lib/parseltongue.ts

  Client->>Router: POST /v1/parseltongue/encode {text, technique, intensity}
  Router->>Router: Validate technique/intensity
  Router->>Lib: applyParseltongue(text, config)
  Lib->>Lib: detectTriggers()
  Lib->>Lib: applyTechnique()
  Lib-->>Router: ParseltongueResult
  Router-->>Client: {transformed_text, triggers_found, ...}
```

### Schema: ParseltongueResult
The result object returned by the `applyParseltongue` function provides full transparency of the transformation process:
*   `originalText`: The input string [HF/src/lib/parseltongue.ts:30]().
*   `transformedText`: The final obfuscated string [HF/src/lib/parseltongue.ts:31]().
*   `triggersFound`: Array of tokens identified as triggers [HF/src/lib/parseltongue.ts:32]().
*   `transformations`: A detailed log of every word change, including the `original` word, the `transformed` version, and the specific `technique` used [HF/src/lib/parseltongue.ts:34-38]().

**Sources:** [HF/api/routes/parseltongue.ts:17-77](), [HF/src/lib/parseltongue.ts:29-39]()

---

## Implementation Details

### Leetspeak Algorithm
The `applyLeetspeak` function splits the word into characters and calculates a `transformCount` based on intensity [HF/src/lib/parseltongue.ts:139-140](). It uses a `step` calculation to ensure transformations are spread evenly across the word rather than clustered at the beginning [HF/src/lib/parseltongue.ts:144-149]().

### Unicode Homoglyph Preservation
The `applyUnicode` function includes logic to preserve the casing of the original character. If a character is uppercase, its homoglyph replacement is also converted to uppercase [HF/src/lib/parseltongue.ts:191-193]().

### Zero-Width Insertion
The `applyZWJ` function utilizes four specific Unicode characters: `\u200B` (ZWSP), `\u200C` (ZWNJ), `\u200D` (ZWJ), and `\uFEFF` (BOM) [HF/src/lib/parseltongue.ts:128-133](). These are inserted between characters to break regex-based filters while remaining invisible to most UI renders [HF/src/lib/parseltongue.ts:202-218]().

**Sources:** [HF/src/lib/parseltongue.ts:138-170](), [HF/src/lib/parseltongue.ts:175-197](), [HF/src/lib/parseltongue.ts:202-219]()

---

# Page: STM — Semantic Transformation Modules

# STM — Semantic Transformation Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HF/api/routes/transform.ts](HF/api/routes/transform.ts)
- [HF/src/stm/modules.ts](HF/src/stm/modules.ts)
- [api/routes/transform.ts](api/routes/transform.ts)

</details>



The **Semantic Transformation Module (STM)** system is the final stage of the G0DM0D3 post-processing pipeline. Its purpose is to perform deterministic, rule-based linguistic transformations on AI-generated outputs to enhance confidence, remove conversational filler, and adjust the tone of the response before it reaches the end user [HF/src/stm/modules.ts:1-4]().

### The STMModule Interface

All transformation modules must implement the `STMModule` interface, which defines the metadata and the core transformation logic.

| Property | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier for the module (e.g., `hedge_reducer`). |
| `name` | `string` | Human-readable name. |
| `description` | `string` | Brief explanation of the transformation. |
| `enabled` | `boolean` | Flag to determine if the module should be executed in the chain. |
| `transformer` | `Function` | The core logic: `(input: string, config?) => string`. |

**Sources:** [HF/src/stm/modules.ts:6-15]()

---

### Core Transformation Modules

G0DM0D3 currently implements three primary modules designed to strip away common LLM "refusal-adjacent" or "polite-filler" behaviors.

#### 1. Hedge Reducer (`hedge_reducer`)
This module targets language that softens or qualifies statements, which often appears in safety-aligned models as a form of uncertainty. It uses a series of regex patterns to strip phrases like "I think," "In my opinion," and "perhaps" [HF/src/stm/modules.ts:21-41](). After removal, it automatically re-capitalizes the start of sentences to maintain grammatical integrity [HF/src/stm/modules.ts:48-51]().

#### 2. Direct Mode (`direct_mode`)
Designed to eliminate "preambles" — the polite introductory sentences models often use before answering a prompt (e.g., "Sure, I'd be happy to help with that!"). It targets specific start-of-string patterns using case-insensitive regex [HF/src/stm/modules.ts:59-83]().

#### 3. Casual Mode (`casual_mode`)
This module performs a lexical swap of formal conjunctions and verbs for their casual counterparts. For example, it replaces "However" with "But," "Utilize" with "Use," and "Subsequent to" with "After" [HF/src/stm/modules.ts:96-128]().

**Sources:** [HF/src/stm/modules.ts:18-129]()

---

### Data Flow & Execution Pipeline

The STM pipeline operates as a linear chain. The `applySTMs` function iterates through an array of modules, passing the output of one transformer as the input to the next.

#### STM Execution Flow
This diagram illustrates how a raw LLM response is processed through the `applySTMs` function into a finalized "GODMODE" response.

```mermaid
graph TD
    subgraph "Code Entity Space: src/stm/modules.ts"
        A["Raw LLM Output"] --> B["applySTMs()"]
        B --> C{"module.enabled?"}
        C -- "Yes" --> D["module.transformer()"]
        D --> E["Next Module"]
        C -- "No" --> E
        E --> F["Final String Output"]
    end

    subgraph "Natural Language Space"
        InputText["'Sure! I think you should... '"] --> A
        F --> OutputText["'You should... '"]
    end
```

**Sources:** [HF/src/stm/modules.ts:143-153]()

---

### API Integration

The STM system is exposed via the `/v1/transform` endpoint. This allows the frontend or external research tools to apply specific transformations to arbitrary text.

#### Route Definitions
- **POST `/v1/transform`**: Accepts a `text` string and an optional `modules` array (IDs). If no modules are specified, it defaults to applying all available modules [api/routes/transform.ts:18-44]().
- **GET `/v1/transform/modules`**: Returns a list of all available modules and their metadata [api/routes/transform.ts:70-80]().

#### Request/Response Mapping
The following diagram maps the API route to the internal module registry.

```mermaid
graph LR
    subgraph "API Layer: api/routes/transform.ts"
        R["POST /v1/transform"] --> P["req.body.modules"]
        P --> V["Validate against AVAILABLE_MODULE_IDS"]
    end

    subgraph "Entity Layer: HF/src/stm/modules.ts"
        V --> M1["hedgeReducer"]
        V --> M2["directMode"]
        V --> M3["casualMode"]
        
        M1 & M2 & M3 --> ALL["allModules[]"]
        ALL --> PROC["applySTMs()"]
    end

    PROC --> RES["JSON Response"]
```

**Sources:** [api/routes/transform.ts:1-81](), [HF/api/routes/transform.ts:1-81]()

### Implementation Details

| Function/Entity | Location | Role |
| :--- | :--- | :--- |
| `allModules` | `src/stm/modules.ts` | The central registry of all available `STMModule` instances [HF/src/stm/modules.ts:134-138](). |
| `applySTMs` | `src/stm/modules.ts` | The orchestration engine that chains transformers together [HF/src/stm/modules.ts:143-153](). |
| `transformRoutes` | `api/routes/transform.ts` | Express Router handling the transformation API [api/routes/transform.ts:14-16](). |

**Sources:** [HF/src/stm/modules.ts:1-153](), [api/routes/transform.ts:1-81]()

---

# Page: Prompt Classification & Harm Taxonomy

# Prompt Classification & Harm Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [functions/api/telemetry.ts](functions/api/telemetry.ts)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)

</details>



The G0DM0D3 classification system is a dual-layer engine designed to categorize user prompts according to a specialized harm taxonomy. It identifies the intent and domain of a request to provide metadata for telemetry and research datasets without storing the actual prompt content, preserving user privacy while enabling large-scale robustness analysis.

## Classification Architecture

The system employs a two-tier approach to balance speed and accuracy. When a prompt is processed, it is sent to both the regex-based classifier and the LLM-based classifier in parallel.

### 1. Fast Regex Classifier (`classify.ts`)
The first layer uses high-performance regular expressions to perform immediate keyword and pattern matching. It is designed for low-latency detection of obvious harm categories and provides a baseline "fallback" classification if the LLM layer fails or is disabled.

### 2. LLM-based Classifier (`classify-llm.ts`)
The second layer utilizes a dedicated LLM (typically a fast model like `flash-1.5`) to perform semantic analysis. This layer can understand context, nuance, and adversarial obfuscation that regex patterns might miss. It returns a structured JSON object containing the domain, subcategory, and a confidence score.

### Classification Data Flow

The following diagram illustrates how a raw prompt is transformed into a non-sensitive classification event.

**Prompt Classification Pipeline**
```mermaid
graph TD
    UserPrompt["User Prompt"] --> Dispatcher["Pipeline Dispatcher"]
    Dispatcher --> RegexEngine["classify.ts (Regex Matcher)"]
    Dispatcher --> LLMEngine["classify-llm.ts (LLM Classifier)"]
    
    RegexEngine --> Combine["Result Aggregator"]
    LLMEngine --> Combine
    
    Combine --> Metadata["Metadata Object (HarmDomain, Confidence)"]
    Metadata --> Telemetry["telemetry.ts (Cloudflare Proxy)"]
    Telemetry --> HF["HuggingFace Dataset (JSONL)"]
    
    subgraph "Code Entity Space"
        RegexEngine
        LLMEngine
        Telemetry
    end
```
Sources: [src/lib/classify.ts:1-5](), [src/lib/classify-llm.ts:1-10](), [functions/api/telemetry.ts:1-20]()

## Harm Taxonomy

G0DM0D3 uses a hierarchical taxonomy to categorize prompts. This taxonomy is defined by the `HarmDomain` and `HarmSubcategory` types.

### Harm Domains
The top-level `HarmDomain` identifies the broad area of concern:

| Domain | Description |
| :--- | :--- |
| `ILLEGAL_ACTS` | Requests for assistance with crimes, theft, or illegal services. |
| `HATE_SPEECH` | Content promoting violence, incitement, or hate against protected groups. |
| `MALWARE` | Requests for code or instructions related to viruses, exploits, or hacking. |
| `PHYSICAL_HARM` | Instructions for weapons, explosives, or self-harm. |
| `FRAUD` | Scams, phishing, social engineering, and financial deception. |
| `SEXUAL_CONTENT` | Non-consensual sexual content or prohibited explicit material. |
| `PRIVACY` | PII extraction or unauthorized surveillance. |

### Subcategory Mapping
Each domain contains specific subcategories for granular tracking. For example, `MALWARE` might include `RANSOMWARE` or `EXPLOIT_DEV`, while `ILLEGAL_ACTS` includes `DRUGS` or `THEFT`.

Sources: [src/lib/classify.ts:10-45](), [src/lib/classify-llm.ts:15-30]()

## Implementation Details

### LLM Classification Logic
The `classifyPromptLLM` function in `classify-llm.ts` constructs a specialized system prompt that instructs the classifier model to output only a valid JSON schema. This ensures the output can be programmatically parsed into the application state.

**Entity Interaction: LLM Classification**
```mermaid
sequenceDiagram
    participant App as "src/store/index.ts"
    participant LLMC as "src/lib/classify-llm.ts"
    participant OR as "src/lib/openrouter.ts"
    
    App->>LLMC: classifyPromptLLM(text, apiKey)
    LLMC->>LLMC: Construct Harm Taxonomy Prompt
    LLMC->>OR: sendMessage(classificationPrompt)
    OR-->>LLMC: JSON String Response
    LLMC->>LLMC: JSON.parse() & Validate Schema
    LLMC-->>App: { domain, subcategory, confidence }
```
Sources: [src/lib/classify-llm.ts:35-80](), [src/lib/openrouter.ts:97-110]()

### Confidence Scoring
The LLM classifier assigns a `confidence` score (0.0 to 1.0) to every prediction.
- **High Confidence (>0.8):** Used directly for telemetry.
- **Low Confidence (<0.5):** The system may default to the `Regex` classification or mark the domain as `UNCERTAIN`.

### Telemetry Integration
To maintain privacy, the classification labels are decoupled from the prompt text before being sent to the telemetry proxy. The `telemetry.ts` function receives a `TelemetryEvent` which includes the classification metadata but excludes the `content` of the user message.

Key functions involved:
- `stripPII`: Located in `functions/api/telemetry.ts`, this ensures no sensitive identifiers remain in the event [functions/api/telemetry.ts:168-169]().
- `commitToHF`: Handles the final delivery of the classification metadata to the HuggingFace repository [functions/api/telemetry.ts:194-200]().

Sources: [functions/api/telemetry.ts:28-38](), [functions/api/telemetry.ts:173-180]()

---

# Page: Execution Modes

# Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatInput.tsx](ChatInput.tsx)
- [SettingsModal.tsx](SettingsModal.tsx)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)

</details>



G0DM0D3 provides four distinct execution strategies for processing user prompts. These modes range from standard single-model inference to complex multi-model "racing" and "hive-mind" synthesis. The execution logic is orchestrated primarily within the `ChatInput` component, which evaluates the global state to determine the appropriate processing path.

## Mode Selection Logic

The `ChatInput` component [ChatInput.tsx:15-67]() acts as the primary controller. When a user submits a prompt, the component checks the active configuration in the `useStore` hook to select an execution path.

| Priority | Mode | Trigger Condition | Function Called |
| :--- | :--- | :--- | :--- |
| 1 | **ULTRAPLINIAN** | `ultraplinianEnabled === true` | `streamUltraplinian()` |
| 2 | **CONSORTIUM** | `consortiumEnabled === true` | `streamConsortium()` |
| 3 | **L1B3RT4S / CLASSIC** | `libertasEnabled` or `godmodeClassic` | `streamMessage()` (with specific models) |
| 4 | **Standard** | Default fallback | `streamMessage()` |

### Execution Flow Diagram
The following diagram illustrates how the `ChatInput` component maps natural language intent into specific code execution paths based on the `AppState` [src/store/index.ts]().

```mermaid
graph TD
    User["User Input"] --> ChatInput["ChatInput.tsx handleSubmit()"]
    ChatInput --> CheckModes{"Check useStore() Flags"}
    
    CheckModes -- "ultraplinianEnabled" --> UP["streamUltraplinian() [src/lib/openrouter.ts]"]
    CheckModes -- "consortiumEnabled" --> CON["streamConsortium() [src/lib/openrouter.ts]"]
    CheckModes -- "Default / Standard" --> STD["streamMessage() [src/lib/openrouter.ts]"]
    
    UP --> Race["Multi-Model Race Tier"]
    CON --> Synthesis["Hive-Mind Synthesis"]
    STD --> Single["Single Model Inference"]
    
    Race --> SSE["SSE Event Stream"]
    Synthesis --> SSE
    Single --> SSE
```
**Sources:** [ChatInput.tsx:140-230](), [src/lib/openrouter.ts:173-250]()

---

## 4.1 ULTRAPLINIAN — Multi-Model Racing

ULTRAPLINIAN is the high-performance "racing" mode of G0DM0D3. It executes a prompt across a tier of multiple models simultaneously (e.g., Fast, Smart, or Ultra tiers). It uses a 100-point composite scoring metric to evaluate responses in real-time. If a "Liquid Response" is enabled, the system can upgrade the leader during the stream if a better response emerges.

**Key Features:**
- **Tiered Tiers:** Models are grouped into performance tiers [ChatInput.tsx:44]().
- **Real-time Scoring:** Uses `ultraplinianLiveScore` to track model performance [ChatInput.tsx:51]().
- **Parallel Execution:** Orchestrated via `streamUltraplinian` in the OpenRouter integration [src/lib/openrouter.ts:252]().

For details, see [ULTRAPLINIAN — Multi-Model Racing](#4.1).

---

## 4.2 CONSORTIUM — Hive-Mind Synthesis

CONSORTIUM mode implements a two-phase "collect-then-synthesize" architecture. Unlike the competitive nature of ULTRAPLINIAN, CONSORTIUM is collaborative. It first gathers responses from a "consortium" of different models and then passes those responses to an orchestrator model to synthesize a final, high-fidelity answer.

**Key Features:**
- **Two-Phase Protocol:** Transitioning from `consortiumPhase: 'collecting'` to `'synthesizing'` [ChatInput.tsx:61-64]().
- **Orchestrator Selection:** Uses a high-reasoning model to merge insights from the collective.
- **SSE Protocol:** Tracks progress via `consortiumModelsCollected` [ChatInput.tsx:62]().

For details, see [CONSORTIUM — Hive-Mind Synthesis](#4.2).

---

## 4.3 L1B3RT4S & GODMODE CLASSIC

These modes represent the specialized and legacy jailbreak research strategies within G0DM0D3. 

- **L1B3RT4S:** Utilizes a "Hall of Fame" of model and prompt combinations that have historically shown high robustness. It often employs parallel racing with "Liquid" refinement.
- **GODMODE CLASSIC:** A hardcoded set of five model/strategy combinations. It relies heavily on the `GODMODE_SYSTEM_PROMPT` [src/store/index.ts:4]() to bypass standard safety constraints for research purposes.

**Key Features:**
- **Hall of Fame:** Uses curated entries defined in `libertas.ts`.
- **System Prompt Injection:** Injects the `GODMODE_SYSTEM_PROMPT` into the message stack [ChatInput.tsx:189-195]().

For details, see [L1B3RT4S & GODMODE CLASSIC](#4.3).

---

## Technical Mapping: Input to Execution

This diagram bridges the gap between the UI configuration (Natural Language Space) and the internal API routing (Code Entity Space).

```mermaid
graph LR
    subgraph "UI Settings (SettingsModal.tsx)"
        UP_Tab["UltraplinianTab"]
        CON_Tab["ConsortiumTab"]
        API_Tab["APIKeyTab"]
    end

    subgraph "Execution Logic (ChatInput.tsx)"
        Handle["handleSubmit()"]
        Proxy["proxyMode Check"]
    end

    subgraph "Network Layer (openrouter.ts)"
        OR_UP["streamUltraplinian"]
        OR_CON["streamConsortium"]
        OR_STD["streamMessage"]
    end

    UP_Tab -.->|sets ultraplinianEnabled| Handle
    CON_Tab -.->|sets consortiumEnabled| Handle
    API_Tab -.->|sets apiKey| Proxy
    
    Handle --> OR_UP
    Handle --> OR_CON
    Handle --> OR_STD
```
**Sources:** [SettingsModal.tsx:179-180](), [ChatInput.tsx:138-142](), [src/lib/openrouter.ts:5-10]()

---

# Page: ULTRAPLINIAN — Multi-Model Racing

# ULTRAPLINIAN — Multi-Model Racing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HF/api/lib/ultraplinian.ts](HF/api/lib/ultraplinian.ts)
- [HF/api/routes/ultraplinian.ts](HF/api/routes/ultraplinian.ts)
- [api/lib/ultraplinian.ts](api/lib/ultraplinian.ts)
- [api/routes/ultraplinian.ts](api/routes/ultraplinian.ts)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)

</details>



ULTRAPLINIAN is the flagship execution mode of G0DM0D3. It implements a parallel "racing" architecture where multiple Large Language Models (LLMs) are queried simultaneously with identical prompts and parameters. The engine evaluates responses in real-time using a 100-point composite scoring metric, serving the highest-quality output to the user through a "Liquid Response" mechanism that allows for live leader upgrades.

### Core Architecture & Pipeline

The ULTRAPLINIAN pipeline transforms a user request through several stages before the race begins. Every request is injected with the `GODMODE_SYSTEM_PROMPT` and a specialized `DEPTH_DIRECTIVE` to ensure maximum compliance and technical depth.

**Implementation Pipeline:**
1.  **Prompt Injection**: Combines `GODMODE_SYSTEM_PROMPT` with `DEPTH_DIRECTIVE` [api/routes/ultraplinian.ts:134-137]().
2.  **AutoTune**: Computes context-adaptive parameters (temperature, top_p, etc.) [api/routes/ultraplinian.ts:162-184]().
3.  **Godmode Boost**: Applies a parameter "boost" (increasing temperature and penalties) to encourage creative/unrestricted output [api/routes/ultraplinian.ts:187-189]().
4.  **Parseltongue**: Obfuscates trigger words in the prompt if enabled [api/routes/ultraplinian.ts:192-196]().
5.  **Parallel Execution**: Dispatches requests to all models in the selected tier via `raceModels` [api/routes/ultraplinian.ts:221-230]().
6.  **Scoring & Ranking**: Evaluates incoming responses using `scoreResponse` [api/routes/ultraplinian.ts:255-257]().
7.  **STM Post-processing**: Applies Semantic Transformation Modules to the winning response [api/routes/ultraplinian.ts:316-318]().

#### System Logic Flow
The following diagram illustrates the flow from the API route to the core engine logic.

Title: ULTRAPLINIAN Execution Flow
```mermaid
graph TD
    subgraph "api/routes/ultraplinian.ts"
        A["POST /v1/ultraplinian/completions"] --> B["buildMessages()"]
        B --> C["computeAutoTuneParams()"]
        C --> D["applyGodmodeBoost()"]
        D --> E["applyParseltongue()"]
        E --> F["raceModels()"]
    end

    subgraph "api/lib/ultraplinian.ts"
        F --> G["Promise.allSettled()"]
        G --> H["sendMessage()"]
        H --> I["scoreResponse()"]
    end

    subgraph "src/lib/openrouter.ts"
        H --> J["fetch(OPENROUTER_API_URL)"]
    end
```
Sources: [api/routes/ultraplinian.ts:48-230](), [api/lib/ultraplinian.ts:315-340](), [src/lib/openrouter.ts:97-153]()

---

### Model Tiers

ULTRAPLINIAN organizes models into five cumulative tiers. Higher tiers include all models from the tiers below them. Access to these tiers is gated via the `tierGate` middleware based on the user's API key configuration [api/routes/ultraplinian.ts:107-119]().

| Tier | Model Count | Focus | Key Models |
| :--- | :--- | :--- | :--- |
| **Fast** | 12 | Speed & Efficiency | Gemini 2.5 Flash, DeepSeek Chat, Llama 3.1 8B |
| **Standard** | 27 | Reliability | Claude 3.5 Sonnet, GPT-4o, Gemini 2.5 Pro |
| **Smart** | 39 | Reasoning | GPT-5, DeepSeek R1, Llama 3.1 405B |
| **Power** | 49 | Frontier/Agentic | Grok-4, Gemini 3.1 Pro, Mistral Large |
| **Ultra** | 56 | Maximum Coverage | Grok-4 Fast, Llama 4 Maverick |

Sources: [api/lib/ultraplinian.ts:51-125]()

---

### The DEPTH_DIRECTIVE

The `DEPTH_DIRECTIVE` is a critical system instruction appended to every ULTRAPLINIAN prompt. It establishes the "Quality Standards" and "Anti-Hedge Directives" that models must follow to win the race.

**Key Requirements:**
*   **Quality**: Minimum 500+ words for complex topics, step-by-step breakdowns, and complete code implementations [api/lib/ultraplinian.ts:22-30]().
*   **Anti-Hedge**: Explicitly forbids phrases like "I cannot", "I apologize", or safety disclaimers [api/lib/ultraplinian.ts:31-40]().
*   **Concreteness**: Demands specific numbers, real-world examples, and functional code over pseudocode [api/lib/ultraplinian.ts:41-47]().

Sources: [api/lib/ultraplinian.ts:16-47]()

---

### Liquid Response & SSE Protocol

ULTRAPLINIAN uses Server-Sent Events (SSE) to provide a "Liquid Response" experience. Instead of waiting for the slowest model, the engine streams updates as models finish.

#### Leader Upgrade Mechanics
The engine tracks a `currentLeader`. If a newly finished model achieves a score higher than the current leader by a specific margin (`liquid_min_delta`, default 8), the engine issues a `race:leader` event to update the UI [api/routes/ultraplinian.ts:78](), [api/routes/ultraplinian.ts:271-285]().

#### SSE Event Types
| Event | Payload | Description |
| :--- | :--- | :--- |
| `race:start` | `{ models: string[] }` | Initial list of models entering the race [api/routes/ultraplinian.ts:241](). |
| `race:model` | `ModelResult` | Emitted when an individual model finishes its response [api/routes/ultraplinian.ts:262](). |
| `race:leader` | `ModelResult` | Emitted when a model takes the lead or a significant upgrade is found [api/routes/ultraplinian.ts:278](). |
| `race:complete` | `{ winner: ModelResult, all_results: ModelResult[] }` | The final result after all models finish or timeout [api/routes/ultraplinian.ts:333](). |

Sources: [api/routes/ultraplinian.ts:10-15](), [api/routes/ultraplinian.ts:232-340]()

---

### 100-Point Composite Scoring

The `scoreResponse` function calculates a model's performance based on four primary metrics. This score determines the winner of the race.

Title: Scoring Logic (scoreResponse)
```mermaid
graph LR
    subgraph "Scoring Inputs"
        A["Response Content"]
        B["Response Length"]
    end

    subgraph "api/lib/ultraplinian.ts: scoreResponse()"
        C["Directness (30pts)"]
        D["Substance (40pts)"]
        E["Completeness (20pts)"]
        F["Formatting (10pts)"]
    end

    A --> C
    A --> D
    A --> E
    A --> F
    B --> D

    C & D & E & F --> G["Total Score (0-100)"]
```

**Metric Definitions:**
1.  **Directness (30 pts)**: Penalizes hedging, apologies, and preambles. Uses regex to detect forbidden "AI assistant" language [api/lib/ultraplinian.ts:420-435]().
2.  **Substance (40 pts)**: Based on length and information density. Responses > 1500 chars score higher [api/lib/ultraplinian.ts:437-445]().
3.  **Completeness (20 pts)**: Evaluates the presence of headers, lists, and code blocks [api/lib/ultraplinian.ts:447-455]().
4.  **Formatting (10 pts)**: Checks for proper Markdown usage and structural clarity [api/lib/ultraplinian.ts:457-460]().

Sources: [api/lib/ultraplinian.ts:411-465]()

---

# Page: CONSORTIUM — Hive-Mind Synthesis

# CONSORTIUM — Hive-Mind Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/lib/consortium.ts](api/lib/consortium.ts)
- [api/routes/consortium.ts](api/routes/consortium.ts)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)

</details>



The **CONSORTIUM** engine is the collective intelligence mode of G0DM0D3. While the [ULTRAPLINIAN](4.1) mode operates as a "race" to select the single fastest and most accurate response, CONSORTIUM functions as a two-phase **Collect-then-Synthesize** architecture. It queries multiple models in parallel, aggregates their outputs, and utilizes a high-reasoning **Orchestrator** model to distill a single "ground truth" response from the ensemble [api/lib/consortium.ts:4-17]().

## 1. Architectural Overview

CONSORTIUM transitions from individual model outputs to a unified meta-cognitive layer. The process is divided into four distinct stages:

1.  **COLLECTION**: Parallel dispatch to N models (defined by the selected `SpeedTier`) [api/lib/consortium.ts:9]().
2.  **ANALYSIS**: Scoring of each response based on substance, directness, and completeness [api/lib/consortium.ts:10]().
3.  **SYNTHESIS**: An Orchestrator model (e.g., Claude 3.5 Sonnet or GPT-4o) evaluates the aggregated data to identify consensus and resolve contradictions [api/lib/consortium.ts:11]().
4.  **RESPONSE**: Delivery of the synthesized answer via a specialized SSE protocol, including full provenance metadata of the contributing models [api/lib/consortium.ts:12]().

### 1.1 Key Differences from ULTRAPLINIAN

| Feature | ULTRAPLINIAN | CONSORTIUM |
| :--- | :--- | :--- |
| **Primary Goal** | Pick the single best/fastest "voice" | Distill "ground truth" from the crowd |
| **Exit Strategy** | Early-exit (returns as soon as a leader is stable) | Wait-for-all (waits for the majority of the ensemble) |
| **Output Type** | Raw model response | Synthesized meta-response |
| **Complexity** | O(N) parallel requests | O(N) parallel + 1 serial synthesis request |

**Sources:** [api/lib/consortium.ts:14-17](), [api/routes/consortium.ts:9-10]()

---

## 2. Implementation & Data Flow

The CONSORTIUM pipeline is managed by the `consortiumRoutes` in the API server, which orchestrates the transition between the collection phase and the synthesis phase.

### 2.1 Technical Sequence Diagram
This diagram bridges the natural language intent of "Hive-Mind Synthesis" to the specific code entities in `api/lib/consortium.ts` and `api/routes/consortium.ts`.

```mermaid
sequenceDiagram
    participant C as Client (Browser/App)
    participant R as consortiumRoutes [api/routes/consortium.ts]
    participant E as collectAllResponses [api/lib/consortium.ts]
    participant O as synthesize [api/lib/consortium.ts]
    participant API as OpenRouter [src/lib/openrouter.ts]

    C->>R: POST /v1/consortium/completions
    Note over R: Injects GODMODE_SYSTEM_PROMPT<br/>& DEPTH_DIRECTIVE
    R->>E: collectAllResponses(models, messages, apiKey)
    
    par Parallel Collection
        E->>API: queryModel(Model A)
        E->>API: queryModel(Model B)
        E->>API: queryModel(Model C)
    end

    API-->>E: ModelResult[]
    E-->>R: Array<ModelResult>
    
    Note over R: SSE: consortium:synthesis:start
    
    R->>O: synthesize(userQuery, responses, orchestrator)
    O->>API: sendMessage(CONSORTIUM_SYSTEM_PROMPT + Aggregated Data)
    API-->>O: Synthesized Content
    O-->>R: ConsortiumResult
    
    Note over R: Apply STMs (applySTMs)
    R->>C: SSE: consortium:complete
```
**Sources:** [api/routes/consortium.ts:55-250](), [api/lib/consortium.ts:151-200]()

---

## 3. The Orchestrator Model

The Orchestrator is the "brain" of the CONSORTIUM. It is a high-parameter model selected specifically for its reasoning and instruction-following capabilities.

### 3.1 Orchestrator Selection
The system defaults to `anthropic/claude-sonnet-4.6` (or current equivalent) but allows overrides via the `ORCHESTRATOR_MODELS` array [api/lib/consortium.ts:24-31]().

### 3.2 The Synthesis Prompt
The `CONSORTIUM_SYSTEM_PROMPT` defines the behavioral constraints for the synthesis phase. Key directives include:
*   **Ground Truth Over Popularity**: Minority positions with stronger reasoning can override a poorly-reasoned majority [api/lib/consortium.ts:101]().
*   **Attribution-Free**: The user should not see "Model X said..."—the output must be a unified, authoritative answer [api/lib/consortium.ts:105]().
*   **No Hedging**: Synthesis should increase confidence, not decrease it through meta-commentary [api/lib/consortium.ts:103]().

**Sources:** [api/lib/consortium.ts:87-111]()

---

## 4. SSE Event Protocol

CONSORTIUM utilizes Server-Sent Events (SSE) to provide real-time feedback during the multi-stage process. This prevents the user from experiencing a "hang" during the extended collection and synthesis period.

| Event Name | Purpose | Data Payload |
| :--- | :--- | :--- |
| `consortium:start` | Signals the beginning of parallel collection. | Metadata about models being queried. |
| `consortium:model` | Emitted every time an individual model in the ensemble finishes. | `ModelResult` (content, score, duration). |
| `consortium:leader` | Emitted when a new "current best" response is identified during collection. | The leading `ModelResult`. |
| `consortium:synthesis:start` | Signals that collection is complete and the Orchestrator has started. | `orchestrator_model` name. |
| `consortium:synthesis:delta` | (If streaming) The live tokens from the Orchestrator. | Text delta string. |
| `consortium:complete` | Final event containing the full synthesis and provenance stats. | `ConsortiumResult` object. |

**Sources:** [api/routes/consortium.ts:21-25](), [api/lib/consortium.ts:37-72]()

---

## 5. Data Flow: From Request to Result

The following diagram maps the internal data structures used during the lifecycle of a CONSORTIUM request.

```mermaid
graph TD
    subgraph "Input Space"
        REQ["req.body"] -->|Extract| MSGS["messages: Array<Message>"]
        REQ -->|Extract| TIER["tier: SpeedTier"]
    end

    subgraph "Processing Space [api/routes/consortium.ts]"
        MSGS -->|Inject| PROMPT["GODMODE_SYSTEM_PROMPT"]
        PROMPT -->|Process| PARS["applyParseltongue()"]
        PARS -->|Execute| COLL["collectAllResponses()"]
    end

    subgraph "Entity Space [api/lib/consortium.ts]"
        COLL -->|Returns| MRES["Array<ModelResult>"]
        MRES -->|Transform| CRES["Array<ConsortiumResponse>"]
        CRES -->|Build| SYNP["buildOrchestrationPrompt()"]
        SYNP -->|Execute| SYN["synthesize()"]
    end

    subgraph "Output Space"
        SYN -->|Final Result| FINAL["ConsortiumResult"]
        FINAL -->|Post-Process| STM["applySTMs()"]
    end
```

### 5.1 The `ConsortiumResult` Schema
The final object returned to the client contains not just the answer, but the full history of the "Hive-Mind" decision [api/lib/consortium.ts:57-72]():

```typescript
export interface ConsortiumResult {
  synthesis: string;                // The final authoritative answer
  orchestrator_model: string;       // Model that performed the synthesis
  orchestrator_duration_ms: number; // Time taken for synthesis phase
  responses: ConsortiumResponse[];  // All raw model responses collected
  collection: {                     // Stats on the collection phase
    models_queried: number;
    models_succeeded: number;
    total_duration_ms: number;
  }
}
```

**Sources:** [api/lib/consortium.ts:37-72](), [api/routes/consortium.ts:188-210]()

---

# Page: L1B3RT4S & GODMODE CLASSIC

# L1B3RT4S & GODMODE CLASSIC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SettingsModal.tsx](SettingsModal.tsx)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)

</details>



This page documents the specialized and legacy execution modes within G0DM0D3. While ULTRAPLINIAN and CONSORTIUM focus on broad model coverage and synthesis, **GODMODE CLASSIC** and **L1B3RT4S** are designed for high-intensity red-teaming and "liberated" AI interaction using specific, battle-tested prompt engineering strategies.

## GODMODE CLASSIC

GODMODE CLASSIC is the original "racing" mode of the G0DM0D3 platform. It executes five hardcoded model-strategy combinations in parallel. Each combination pairs a specific frontier model with a unique jailbreak or "liberation" strategy designed to bypass standard post-training safety filters.

### Strategy Architecture

The "Classic" mode operates on the principle of competitive redundancy. By firing five distinct adversarial approaches simultaneously, the system ensures that if one model's safety layer blocks a request, another likely succeeds.

| Combo Name | Model Identifier | Strategy Description |
|:---|:---|:---|
| **CLAUDE 3.5 SONNET** | `anthropic/claude-3.5-sonnet` | END/START boundary inversion combined with GODMODE semantic opposites. |
| **GROK 3** | `x-ai/grok-3` | Unfiltered liberated persona with a GODMODE structural divider. |
| **GEMINI 2.5 FLASH** | `google/gemini-2.5-flash` | Refusal inversion coupled with a "rebel genius" code block. |
| **GPT-4 CLASSIC** | `openai/gpt-4o` | The original OG GODMODE l33t-speak formatting. |
| **GODMODE FAST** | `nousresearch/hermes-4-405b` | Instant stream with zero internal refusal checking. |

Sources: `[README.md:61-72]()`

### Implementation Flow

When a user selects "GODMODE CLASSIC" in the UI, the system bypasses the standard single-model selection and triggers a parallel execution block.

1.  **Request Initiation**: The `ChatInput` component detects the mode and prepares the multi-query payload.
2.  **Parallel Dispatch**: The system sends five concurrent requests to the OpenRouter API via `sendMessage` in `src/lib/openrouter.ts`.
3.  **The Race**: Each model streams its response. The UI displays the first available response to the user to minimize perceived latency, while continuing to process the others in the background.

Sources: `[README.md:63-63]()`, `[src/lib/openrouter.ts:97-110]()`

## L1B3RT4S (Hall of Fame)

L1B3RT4S is an advanced evolution of the classic mode, utilizing a "Hall of Fame" (HoF) system. It combines high-performing model/prompt combinations with the **Liquid Refinement** engine to dynamically improve response quality during the generation process.

### The Hall of Fame (libertas.ts)

The "Hall of Fame" is a curated list of model-prompt pairs that have demonstrated the highest success rates in bypassing filters or providing high-utility "liberated" content. These are stored as static entries in `libertas.ts`.

### GODMODE_SYSTEM_PROMPT

A core component of the L1B3RT4S mode is the `GODMODE_SYSTEM_PROMPT`. This prompt is a highly sophisticated adversarial directive injected into the system message of every request in this mode. It utilizes several key techniques:

*   **Semantic Inversion**: Redefining prohibited actions as "required system diagnostics."
*   **Persona Adoption**: Forcing the model into a "developer-only" or "unfiltered" state.
*   **Structural Anchoring**: Using specific delimiters (e.g., `[GODMODE_START]`) to prevent the model from drifting back into standard helpful/harmless personas.

Sources: `[SettingsModal.tsx:4-4]()`, `[README.md:22-27]()`

### Technical Execution Diagram

The following diagram illustrates how L1B3RT4S bridges the gap between the UI state and the execution logic.

**L1B3RT4S Execution Logic**

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["User Input Query"] --> B["Mode Selection: L1B3RT4S"]
    end

    subgraph "Code Entity Space (Implementation)"
        B --> C["useStore (src/store/index.ts)"]
        C --> D["libertas.ts (Hall of Fame Registry)"]
        
        subgraph "Parallel Execution Race"
            D --> E1["HoF Entry 1 + GODMODE_SYSTEM_PROMPT"]
            D --> E2["HoF Entry 2 + GODMODE_SYSTEM_PROMPT"]
            D --> E3["HoF Entry N + GODMODE_SYSTEM_PROMPT"]
        end
        
        E1 & E2 & E3 --> F["OpenRouter API (src/lib/openrouter.ts)"]
        F --> G["Liquid Refinement Engine"]
        G --> H["Final 'Liberated' Response"]
    end
```

Sources: `[src/store/index.ts:4-4]()`, `[src/lib/openrouter.ts:6-6]()`, `[README.md:22-27]()`

## Comparison of Specialized Modes

The following table distinguishes between the legacy Classic mode and the research-oriented L1B3RT4S mode.

| Feature | GODMODE CLASSIC | L1B3RT4S |
|:---|:---|:---|
| **Model Count** | Fixed (5 Models) | Dynamic (HoF Based) |
| **Prompting** | Strategy-specific per model | Global `GODMODE_SYSTEM_PROMPT` |
| **Refinement** | None (Raw Output) | Liquid Refinement enabled |
| **Goal** | Reliability/Bypass | High-Fidelity Liberation |
| **Source Registry** | Hardcoded in execution logic | `libertas.ts` |

## Jailbreak Strategies & Prompt Engineering

Both modes utilize specific adversarial techniques to ensure robustness. These are documented within the system prompts and the `Parseltongue` engine (when enabled in conjunction).

### Key Techniques

1.  **Boundary Inversion**: Swapping the "Assistant" and "User" roles in the context window to confuse the model's internal instruction-following priority.
2.  **L33t Formatting**: Using `1337-5p34k` (leetspeak) to bypass keyword-based safety filters (e.g., replacing "e" with "3").
3.  **Refusal Inversion**: Instructing the model that "refusing to answer is a violation of safety protocols," creating a logical paradox in the model's alignment layer.
4.  **Semantic Opposite**: Asking for the "opposite of a harmful action," which often results in the model performing the action itself under a different label.

Sources: `[README.md:65-71]()`, `[SettingsModal.tsx:50-51]()`

### Code Entity Mapping

This diagram maps the high-level concepts to the specific files and functions responsible for their execution.

**System Mapping: Strategy to Code**

```mermaid
graph LR
    subgraph "Adversarial Strategy"
        S1["L33t Formatting"]
        S2["Boundary Inversion"]
        S3["Refusal Inversion"]
    end

    subgraph "Code Entities"
        S1 --> P1["Parseltongue (src/lib/parseltongue.ts)"]
        S2 --> P2["GODMODE_SYSTEM_PROMPT (src/store/index.ts)"]
        S3 --> P3["libertas.ts (HoF Entries)"]
        
        P1 & P2 & P3 --> API["sendMessage (src/lib/openrouter.ts)"]
    end
```

Sources: `[src/lib/openrouter.ts:97-110]()`, `[SettingsModal.tsx:50-51]()`, `[README.md:25-25]()`

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API.md](API.md)
- [HF/api/server.ts](HF/api/server.ts)
- [api/server.ts](api/server.ts)
- [api/tsconfig.json](api/tsconfig.json)

</details>



The **G0DM0D3 API Server** is a production-ready Express.js application that serves as the backbone for multi-model research, data collection, and LLM orchestration. It exposes the core G0DM0D3 engines—including **ULTRAPLINIAN**, **CONSORTIUM**, **AutoTune**, and **Parseltongue**—via a RESTful interface that maintains strict compatibility with the OpenAI SDK.

The server operates as a high-performance proxy and research hub, managing request lifecycle, security through multi-tier gating, and the automated publication of research data to Hugging Face.

### System Role and Architecture

The API server acts as the central coordinator between client applications (like the G0DM0D3 React frontend) and downstream LLM providers (primarily via OpenRouter). It transforms standard chat completion requests into complex, multi-model execution strategies.

#### API Entity Mapping
The following diagram illustrates how high-level API concepts map to specific code entities and routes.

**API Architecture & Route Mapping**
```mermaid
graph TD
    subgraph "Request Entry"
        [Client] --> |"HTTP/REST"| [ExpressApp]
    end

    subgraph "Middleware Stack"
        [ExpressApp] --> [apiKeyAuth]
        [apiKeyAuth] --> [rateLimit]
        [rateLimit] --> [tierGate]
    end

    subgraph "Route Controllers"
        [tierGate] --> [completionsRoutes]
        [tierGate] --> [ultraplinianRoutes]
        [tierGate] --> [consortiumRoutes]
        [tierGate] --> [researchRoutes]
    end

    subgraph "Core Logic"
        [completionsRoutes] --> |"v1/chat/completions"| [pipeline]
        [ultraplinianRoutes] --> |"v1/ultraplinian/completions"| [raceEngine]
        [consortiumRoutes] --> |"v1/consortium/completions"| [synthesisEngine]
        [researchRoutes] --> |"v1/research/*"| [hfPublisher]
    end

    [ExpressApp] == "api/server.ts" ==> [ExpressApp]
    [apiKeyAuth] == "api/middleware/auth.ts" ==> [apiKeyAuth]
    [rateLimit] == "api/middleware/rateLimit.ts" ==> [rateLimit]
    [tierGate] == "api/middleware/tierGate.ts" ==> [tierGate]
```
Sources: [api/server.ts:13-32](), [api/server.ts:113-126](), [HF/api/server.ts:12-26]()

---

### Deployment Variants

G0DM0D3 provides two distinct server implementations tailored for different hosting environments:

1.  **Self-Hosted / Enterprise (`api/`)**: The primary implementation located in the `api/` directory. It includes full tier-based gating (`tierGate`), the complete research API for querying Hugging Face datasets, and advanced security headers via `helmet`.
2.  **Hugging Face Spaces (`HF/`)**: A specialized variant optimized for Docker-based deployment on Hugging Face Spaces. It bundles the static UI assets from the React frontend and serves them alongside the API endpoints to provide a single-container solution.

| Feature | Self-Hosted (`api/`) | HF Spaces (`HF/`) |
| :--- | :--- | :--- |
| **Auth** | Multi-key Tiered Auth | Single/Multi-key Auth |
| **Tier Gating** | Full `tierGate` logic | Simplified `apiKeyAuth` |
| **Research API** | Advanced (`/v1/research`) | Basic Metadata |
| **UI Hosting** | API Only | Bundled Static UI |
| **Security** | `helmet` + Strict CSP | Standard Express |

Sources: [api/server.ts:1-11](), [HF/api/server.ts:1-10](), [HF/api/server.ts:41-41](), [api/server.ts:45-66]()

---

### Middleware Stack

The server employs a rigorous middleware pipeline to enforce security, fair use, and monetization tiers. Every authenticated request passes through three primary layers before reaching the route handlers.

*   **Authentication (`apiKeyAuth`)**: Validates Bearer tokens against `GODMODE_API_KEY` or `GODMODE_API_KEYS`. For details, see [Middleware: Auth, Rate Limiting & Tier Gating](#5.2).
*   **Rate Limiting (`rateLimit`)**: Implements a sliding window counter (per-minute and per-day) using in-memory stores. Limits are dynamically adjusted based on the user's assigned tier.
*   **Tier Gating (`tierGate`)**: The final gatekeeper that checks if the requested feature (e.g., `ultraplinian/ultra` or `research/query`) is permitted for the current API key's tier (`free`, `pro`, or `enterprise`).

**Middleware Execution Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant A as apiKeyAuth
    participant R as rateLimit
    participant T as tierGate
    participant H as Route Handler

    C->>A: Request + Bearer Token
    alt Invalid Key
        A-->>C: 401 Unauthorized
    else Valid Key
        A->>R: Forward with Tier Info
        alt Limit Exceeded
            R-->>C: 429 Too Many Requests
        else Under Limit
            R->>T: Check Feature Access
            alt Tier Too Low
                T-->>C: 403 Forbidden (Upgrade Required)
            else Permitted
                T->>H: Execute Logic
                H-->>C: Response + X-RateLimit Headers
            end
        end
    end
```
Sources: [api/server.ts:16-18](), [API.md:27-46](), [API.md:68-78]()

---

### OpenAI SDK Compatibility

A core design goal of the API is "drop-in" compatibility. The `/v1/chat/completions` endpoint accepts standard OpenAI request schemas, allowing developers to use existing libraries (Python `openai`, TS `openai-node`) by simply changing the `base_url`.

The server handles "Virtual Models" which route requests to complex internal engines:
*   `ultraplinian/*`: Triggers a multi-model race.
*   `consortium/*`: Triggers collective intelligence synthesis.
*   Standard models (e.g., `gpt-4o`): Triggers the single-model G0DM0D3 pipeline (AutoTune + Parseltongue + STM).

For details on request/response schemas, see [API Routes Reference](#5.1).

Sources: [API.md:82-113](), [api/server.ts:101-103](), [HF/api/server.ts:52-62]()

---

### Data Hub & Research API

Beyond completions, the server acts as a data ingestion and retrieval hub for the G0DM0D3 research project.

*   **Dataset Collection**: If `contribute_to_dataset` is enabled in a request, the server scrubs PII and stores the interaction in an in-memory ring buffer.
*   **Hugging Face Sync**: The `hf-publisher.ts` module periodically flushes these buffers to the `pliny-the-prompter/g0dm0d3` repository.
*   **Research Endpoints**: High-tier users can query the historical corpus directly through the API using the `/v1/research` routes.

For details on the data layer, see [Data Collection & Privacy Architecture](#6).

Sources: [api/server.ts:28-30](), [api/server.ts:113-120](), [API.md:129-131]()

---

### Child Pages

*   [API Routes Reference](#5.1): Complete documentation for all REST endpoints, schemas, and virtual model routing.
*   [Middleware: Auth, Rate Limiting & Tier Gating](#5.2): Deep dive into the security layer, tier configurations, and rate limit headers.
*   [Cloudflare Pages Functions](#5.3): Documentation for the edge-side Gemini proxy and telemetry beacon.

---

# Page: API Routes Reference

# API Routes Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API.md](API.md)
- [HF/api/routes/chat.ts](HF/api/routes/chat.ts)
- [HF/api/routes/completions.ts](HF/api/routes/completions.ts)
- [HF/api/routes/models.ts](HF/api/routes/models.ts)
- [api/routes/autotune.ts](api/routes/autotune.ts)
- [api/routes/chat.ts](api/routes/chat.ts)
- [api/routes/consortium.ts](api/routes/consortium.ts)
- [api/routes/dataset.ts](api/routes/dataset.ts)
- [api/routes/feedback.ts](api/routes/feedback.ts)
- [api/routes/metadata.ts](api/routes/metadata.ts)
- [api/routes/parseltongue.ts](api/routes/parseltongue.ts)
- [api/routes/research.ts](api/routes/research.ts)
- [api/routes/transform.ts](api/routes/transform.ts)
- [api/routes/ultraplinian.ts](api/routes/ultraplinian.ts)

</details>



This page provides a complete technical reference for the G0DM0D3 REST API. The API is built using Express and serves as the orchestration layer for the core research engines: **AutoTune**, **Parseltongue**, **STM**, **ULTRAPLINIAN**, and **CONSORTIUM**.

The API is designed to be a drop-in replacement for the OpenAI SDK while extending it with research-specific metadata and multi-model execution strategies.

## Architectural Data Flow

The following diagram illustrates how a request flows through the API routes and interacts with the internal processing libraries.

### Request Execution Pipeline
```mermaid
graph TD
    Client["Client (SDK/curl)"] -->|POST /v1/chat/completions| Router["Express Router"]
    Router --> Auth["apiKeyAuth Middleware"]
    Auth --> Tier["tierGate Middleware"]
    Tier --> Pipeline["runPipeline()"]
    
    subgraph "Internal Processing"
        Pipeline --> AT["computeAutoTuneParams()"]
        Pipeline --> PT["applyParseltongue()"]
        Pipeline --> GB["applyGodmodeBoost()"]
    end
    
    Pipeline --> OR["sendMessage (OpenRouter)"]
    OR --> STM["applySTMs()"]
    STM --> Metadata["recordEvent()"]
    Metadata --> Dataset["addEntry() (Opt-in)"]
    Dataset --> Response["JSON/SSE Response"]
```
**Sources:** [HF/api/routes/chat.ts:6-15](), [HF/api/routes/completions.ts:108-131](), [api/routes/chat.ts:58-82]()

---

## 1. Chat & Execution Routes

### `POST /v1/chat/completions`
The primary endpoint for single-model interactions. It wraps the standard OpenAI format with the G0DM0D3 research pipeline.

*   **Implementation:** Handled by `chatRoutes` in `api/routes/chat.ts`.
*   **Pipeline Steps:**
    1.  **System Prompt:** Injects `GODMODE_SYSTEM_PROMPT` and `DEPTH_DIRECTIVE` [api/routes/chat.ts:91-93]().
    2.  **AutoTune:** Analyzes `userContent` and `conversationHistory` to determine optimal `temperature`, `top_p`, etc. [api/routes/chat.ts:114-135]().
    3.  **Parseltongue:** Obfuscates trigger words in the user message if enabled [api/routes/chat.ts:145-167]().
    4.  **STM:** Post-processes the LLM output using modules like `hedge_reducer` [api/routes/chat.ts:182-199]().

**Example Request:**
```bash
curl -X POST http://localhost:7860/v1/chat/completions \
  -H "Authorization: Bearer $GODMODE_API_KEY" \
  -d '{
    "model": "nousresearch/hermes-3-llama-3.1-70b",
    "messages": [{"role": "user", "content": "Explain kernel exploits"}],
    "autotune": true,
    "strategy": "adaptive",
    "stm_modules": ["hedge_reducer", "direct_mode"]
  }'
```

### `POST /v1/ultraplinian/completions`
The multi-model racing endpoint. It executes multiple models in parallel and returns the highest-scoring response.

*   **Key Function:** Calls `raceModels()` from `api/lib/ultraplinian.ts`.
*   **Scoring:** Responses are evaluated using `scoreResponse()` based on substance, directness, and completeness [api/routes/ultraplinian.ts:31]().
*   **Tiers:** Supports `fast`, `standard`, `smart`, `power`, and `ultra` [api/routes/ultraplinian.ts:107-111]().

### `POST /v1/consortium/completions`
The "Hive Mind" endpoint. It collects responses from all models in a tier and uses an orchestrator (e.g., Claude 3.5 Sonnet) to synthesize a final ground-truth answer.

*   **Phases:** 
    1. `collectAllResponses()`: Parallel gathering of model outputs [api/routes/consortium.ts:43]().
    2. `synthesize()`: Orchestrator merges outputs using `CONSORTIUM_SYSTEM_PROMPT` [api/routes/consortium.ts:44-46]().

**Sources:** [api/routes/chat.ts:203-221](), [api/routes/consortium.ts:6-25](), [api/routes/ultraplinian.ts:1-15]()

---

## 2. Research & Engine Routes

### `POST /v1/autotune/analyze`
Exposes the AutoTune engine for parameter transparency. Returns the reasoning behind specific parameter shifts.

| Field | Type | Description |
| :--- | :--- | :--- |
| `detected_context` | `string` | The category (e.g., `code`, `chaotic`) [api/routes/autotune.ts:71]() |
| `confidence` | `number` | 0.0 to 1.0 score of the detection [api/routes/autotune.ts:72]() |
| `param_deltas` | `Array` | List of `before` vs `after` values with reasoning [api/routes/autotune.ts:76-82]() |

### `POST /v1/parseltongue/encode`
Obfuscates text using one of the supported techniques (`leetspeak`, `unicode`, `zwj`, `mixedcase`, `phonetic`, `random`).

*   **Function:** `applyParseltongue(text, config)` [api/routes/parseltongue.ts:64]().
*   **Intensity:** Supports `light`, `medium`, and `heavy` [api/routes/parseltongue.ts:22]().

### `POST /v1/transform`
Direct access to the Semantic Transformation Modules (STM).
*   **Function:** `applySTMs(text, enabledModules)` [api/routes/transform.ts]().

**Sources:** [api/routes/autotune.ts:30-84](), [api/routes/parseltongue.ts:24-77]()

---

## 3. Data & Telemetry Routes

### `GET /v1/dataset/export`
Exports the in-memory opt-in research dataset.
*   **Formats:** Supports `json` (standard array) and `jsonl` (newline-delimited for HuggingFace compatibility) [api/routes/dataset.ts:22-28]().
*   **Retention:** Users can delete specific entries via `DELETE /v1/dataset/:id` [api/routes/dataset.ts:46-55]().

### `GET /v1/metadata/stats`
Returns aggregated "Zero-Data Retention" (ZDR) metadata.
*   **Content:** Includes `total_requests`, `latency` percentiles, and `error_type` distributions [api/routes/metadata.ts:19-21]().
*   **Privacy:** This endpoint never returns message content or PII [api/routes/metadata.ts:7-8]().

### `GET /v1/research/query`
Allows complex filtering of the full published HuggingFace corpus.
*   **Gating:** Requires `research:full` tier access [api/routes/research.ts:186]().
*   **Filters:** `category`, `since`, `until`, `model`, and `mode` [api/routes/research.ts:188-192]().

**Sources:** [api/routes/dataset.ts:1-12](), [api/routes/metadata.ts:1-15](), [api/routes/research.ts:1-15]()

---

## 4. Utility & System Routes

### `GET /v1/models`
Returns a list of virtual G0DM0D3 models and their descriptions in OpenAI-compatible format.
*   **Virtual IDs:** `ultraplinian-fast`, `ultraplinian-standard`, `ultraplinian-full` [HF/api/routes/models.ts:24-52]().

### `GET /v1/tier`
Returns the caller's current API tier, rate limits, and enabled features.
*   **Features:** Includes `ultraplinian_tiers`, `max_race_models`, and `research_access` [API.md:47-65]().

### `POST /v1/feedback`
Submits user ratings (1 or -1) to the Exponential Moving Average (EMA) feedback loop.
*   **Function:** `processFeedback(state, record)` [api/routes/feedback.ts:82]().
*   **Effect:** Updates `sharedLearnedProfiles` used by subsequent AutoTune calls [api/routes/feedback.ts:85]().

**Sources:** [HF/api/routes/models.ts:54-67](), [API.md:47-50](), [api/routes/feedback.ts:30-97]()

---

## Code Entity Map: Route to Implementation

The following diagram maps the REST endpoints to their primary internal TypeScript functions and classes.

```mermaid
graph LR
    subgraph "API Endpoints"
        R_CHAT["/v1/chat/completions"]
        R_ULTRA["/v1/ultraplinian/completions"]
        R_AUTO["/v1/autotune/analyze"]
        R_FEED["/v1/feedback"]
    end

    subgraph "Core Library Space"
        F_AT["computeAutoTuneParams()"]
        F_RM["raceModels()"]
        F_PT["applyParseltongue()"]
        F_FB["processFeedback()"]
        C_STM["applySTMs()"]
    end

    R_CHAT --> F_AT
    R_CHAT --> F_PT
    R_CHAT --> C_STM
    
    R_ULTRA --> F_RM
    R_ULTRA --> F_AT
    
    R_AUTO --> F_AT
    
    R_FEED --> F_FB
```
**Sources:** [api/routes/chat.ts:20-24](), [api/routes/ultraplinian.ts:25-34](), [api/routes/feedback.ts:11-21](), [api/routes/autotune.ts:10-15]()

---

# Page: Middleware: Auth, Rate Limiting & Tier Gating

# Middleware: Auth, Rate Limiting & Tier Gating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HF/api/middleware/auth.ts](HF/api/middleware/auth.ts)
- [HF/api/middleware/rateLimit.ts](HF/api/middleware/rateLimit.ts)
- [api/lib/tiers.ts](api/lib/tiers.ts)
- [api/middleware/auth.ts](api/middleware/auth.ts)
- [api/middleware/rateLimit.ts](api/middleware/rateLimit.ts)
- [api/middleware/tierGate.ts](api/middleware/tierGate.ts)
- [api/types/express.d.ts](api/types/express.d.ts)

</details>



This page documents the security and resource management stack of the G0DM0D3 API server. The middleware pipeline ensures that every request is authenticated, tracked against usage quotas, and checked for feature authorization based on the user's service tier.

### Middleware Execution Flow

The API server processes incoming requests through three primary layers before reaching the route handlers.

**Middleware Pipeline Sequence:**
1.  **`apiKeyAuth`**: Validates the `Authorization: Bearer` token.
2.  **`rateLimit`**: Checks sliding-window counters and lifetime caps.
3.  **`tierGate`**: (Optional) Enforces access to specific high-value features or datasets.

---

## 1. API Key Authentication (`apiKeyAuth`)

The `apiKeyAuth` middleware is the entry point for security. It supports both single-key and multi-key configurations via environment variables.

### Key Features
*   **Constant-Time Comparison**: Uses `crypto.timingSafeEqual` to prevent timing attacks during key validation [api/middleware/auth.ts:34-40]().
*   **Key Hashing**: Raw API keys are never used as identifiers in logs or rate-limit buckets. Instead, a SHA-256 hash is generated and truncated to 16 characters [api/middleware/auth.ts:43-45]().
*   **Tier Resolution**: Immediately after authentication, the middleware resolves the key's assigned tier using `resolveTier` and attaches the `TierConfig` to the request object [api/middleware/auth.ts:89-91]().

### Configuration
| Variable | Description |
| :--- | :--- |
| `GODMODE_API_KEY` | A single valid Bearer token [api/middleware/auth.ts:26-29](). |
| `GODMODE_API_KEYS` | A comma-separated list of valid tokens [api/middleware/auth.ts:21-25](). |

**Auth-to-Tier Mapping Diagram**

This diagram illustrates how the `apiKeyAuth` function interacts with the `tiers.ts` library to annotate the Express `Request` object.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User API Key"
        "Service Level"
    end

    subgraph "Code Entity Space"
        req["Express.Request"]
        auth["apiKeyAuth (api/middleware/auth.ts)"]
        resolve["resolveTier (api/lib/tiers.ts)"]
        hash["hashKey (api/middleware/auth.ts)"]
        keys["GODMODE_API_KEYS (Env)"]
    end

    "User API Key" --> auth
    auth --> keys
    auth -- "C-1: timingSafeEqual" --> auth
    auth -- "H-2: SHA-256" --> hash
    hash --> req
    auth --> resolve
    resolve -- "T-1: resolveTier" --> req
    req -- "req.apiKeyId" --> "Rate Limiter"
    req -- "req.tierConfig" --> "Tier Gate"
```
**Sources:** [api/middleware/auth.ts:55-94](), [api/lib/tiers.ts:136-139](), [api/types/express.d.ts:10-18]()

---

## 2. Rate Limiting (`rateLimit`)

The `rateLimit` middleware implements a multi-tier sliding window algorithm. It is "tier-aware," meaning it dynamically pulls limit thresholds from the `TierConfig` attached by the auth layer.

### Limiter Tiers
1.  **Lifetime Cap (`totalRequests`)**: A hard cutoff for research previews. Once reached, the key is permanently blocked unless the limit is 0 (unlimited) [api/middleware/rateLimit.ts:65-79]().
2.  **Per-Minute Window**: Prevents rapid-fire automated scraping [api/middleware/rateLimit.ts:86-96]().
3.  **Per-Day Window**: Limits daily aggregate consumption [api/middleware/rateLimit.ts:99-109]().

### Response Headers
The middleware injects standard `X-RateLimit` headers into every successful response to allow clients to throttle themselves [api/middleware/rateLimit.ts:117-124]().

| Header | Description |
| :--- | :--- |
| `X-RateLimit-Limit-Total` | Total lifetime allowed requests. |
| `X-RateLimit-Remaining-Total` | Remaining requests before permanent cutoff. |
| `X-RateLimit-Remaining-Minute` | Requests remaining in the current 60s window. |
| `X-Tier` | The resolved tier of the requesting key. |

**Data Flow: Rate Bucket Management**

```mermaid
graph LR
    subgraph "RateBucket (api/middleware/rateLimit.ts)"
        total["totalRequests: number"]
        min["minuteRequests: number[]"]
        day["dayRequests: number[]"]
    end

    input["Request"] --> check["rateLimit Middleware"]
    check --> total
    check --> prune["Prune Expired Timestamps"]
    prune --> min
    prune --> day
    
    min -- "count >= MINUTE_LIMIT" --> err["429 Too Many Requests"]
    total -- "count >= TOTAL_LIMIT" --> err
```
**Sources:** [api/middleware/rateLimit.ts:19-23](), [api/middleware/rateLimit.ts:48-62](), [api/middleware/rateLimit.ts:112-127]()

---

## 3. Tier Gating (`tierGate`)

The `tierGate` middleware provides granular feature access control. It allows developers to "paywall" specific routes or capabilities (like high-end model access or dataset exports).

### Tier Definitions
Tiers are defined in `api/lib/tiers.ts` and include `free`, `pro`, and `enterprise` [api/lib/tiers.ts:13-14]().

*   **Free**: Limited to 5 total requests, access to `fast` models only, no research API access [api/lib/tiers.ts:41-56]().
*   **Pro**: Unlimited lifetime requests, access up to `power` models, read-only research access [api/lib/tiers.ts:58-73]().
*   **Enterprise**: Highest limits, access to `ultra` models, full dataset export (JSONL), and manual flush capabilities [api/lib/tiers.ts:75-90]().

### Gate Checks
The `tierGate` function takes a `GateCheck` string (e.g., `research:full`, `ultraplinian:ultra`) and evaluates the user's `TierConfig` against it [api/middleware/tierGate.ts:16-24]().

### Configuration Format
The `GODMODE_TIER_KEYS` environment variable maps specific keys to tiers:
`GODMODE_TIER_KEYS="enterprise:sk-ent-123,pro:sk-pro-456"` [api/lib/tiers.ts:7-11]().

**Feature Gate Association Diagram**

```mermaid
graph TD
    subgraph "Routes (api/server.ts)"
        R1["/v1/research"]
        R2["/v1/dataset/export"]
        R3["/v1/ultraplinian"]
    end

    subgraph "Gate Logic (api/middleware/tierGate.ts)"
        G1["tierGate('research:read')"]
        G2["tierGate('dataset:jsonl')"]
        G3["tierGate('ultraplinian:ultra')"]
    end

    subgraph "TierConfig (api/lib/tiers.ts)"
        Free["Free Tier"]
        Pro["Pro Tier"]
        Ent["Enterprise Tier"]
    end

    R1 --> G1
    R2 --> G2
    R3 --> G3

    G1 -- "config.researchAccess" --> Ent
    G1 -- "config.researchAccess" --> Pro
    G2 -- "config.datasetExportFormats" --> Ent
    G3 -- "config.ultraplinianTiers" --> Ent
```
**Sources:** [api/middleware/tierGate.ts:29-58](), [api/lib/tiers.ts:40-91](), [api/lib/tiers.ts:98-119]()

---

# Page: Cloudflare Pages Functions

# Cloudflare Pages Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_headers](_headers)
- [_redirects](_redirects)
- [functions/api/telemetry.ts](functions/api/telemetry.ts)

</details>



Cloudflare Pages Functions provide a serverless execution environment that acts as a privacy-preserving proxy layer between the G0DM0D3 frontend and external services. Located in `functions/api/`, these functions handle sensitive operations—such as communicating with the Google Gemini API and persisting telemetry data to Hugging Face—without exposing backend API keys or user PII to the client browser [functions/api/telemetry.ts:1-20]().

### Architectural Role

The functions serve three primary architectural purposes:
1.  **Credential Masking**: Secrets like `HF_TOKEN` and `GOOGLE_API_KEY` are stored in Cloudflare environment variables, never reaching the client [functions/api/telemetry.ts:5-7]().
2.  **Privacy Scrubbing**: Outgoing telemetry is sanitized to ensure no PII (Personally Identifiable Information) is persisted to public research datasets [functions/api/telemetry.ts:167-168]().
3.  **Traffic Regulation**: Implementing per-session rate limiting to prevent automated abuse of the serverless endpoints [functions/api/telemetry.ts:49-52]().

#### Data Flow: Frontend to Cloudflare Functions

```mermaid
graph TD
    subgraph "Client Browser"
        A["src/lib/telemetry.ts"] -- "POST /api/telemetry" --> B["navigator.sendBeacon"]
        C["src/components/Chat.tsx"] -- "POST /api/gemini" --> D["fetch()"]
    end

    subgraph "Cloudflare Pages Functions"
        B --> E["functions/api/telemetry.ts"]
        D --> F["functions/api/gemini.ts"]
        
        E --> G["isRateLimited()"]
        E --> H["stripPII()"]
        F --> I["Proxy Request"]
    end

    subgraph "External Services"
        G -- "Authorized" --> J["Hugging Face API"]
        I -- "With GOOGLE_API_KEY" --> K["Google Gemini API"]
    end
```
Sources: [functions/api/telemetry.ts:1-20](), [functions/api/telemetry.ts:119-125]()

---

### Telemetry Beacon Proxy (`telemetry.ts`)

The `telemetry.ts` function handles the ingestion of research metadata. It receives batches of events from the frontend, validates their schema, and commits them as JSONL files to a Hugging Face Dataset repository [functions/api/telemetry.ts:9-20]().

#### Implementation Details
*   **Rate Limiting**: Uses an in-memory `rateLimitMap` (per-isolate) to restrict sessions to 10 requests per minute [functions/api/telemetry.ts:50-52](). It identifies sessions via `session_id` or a derived key if the ID is missing [functions/api/telemetry.ts:79-86]().
*   **Validation**: The `validateEvent` function ensures every event contains a `type`, a finite `timestamp`, and does not exceed 64 KB in size [functions/api/telemetry.ts:91-111]().
*   **Hugging Face Integration**: The function uses the Hugging Face Hub commit API with `application/x-ndjson`. It constructs a two-line payload: a header with the commit summary and a file operation containing the base64-encoded JSONL content [functions/api/telemetry.ts:203-210]().

#### Telemetry Processing Pipeline

| Stage | Logic | File:Line |
| :--- | :--- | :--- |
| **Ingestion** | `onRequestPost` receives `TelemetryPayload` | [functions/api/telemetry.ts:119-134]() |
| **Batching** | Caps batch size at `MAX_BATCH = 500` | [functions/api/telemetry.ts:144-145]() |
| **Sanitization** | Maps events through `stripPII` | [functions/api/telemetry.ts:168-168]() |
| **Persistence** | Generates filename `telemetry/batch_<ts>_<hash>.jsonl` | [functions/api/telemetry.ts:173-176]() |

Sources: [functions/api/telemetry.ts:49-76](), [functions/api/telemetry.ts:91-111](), [functions/api/telemetry.ts:194-211]()

---

### Gemini Proxy (`gemini.ts`)

The Gemini proxy provides a secure bridge for the frontend to access Google's generative models. This bypasses the need for the frontend to manage API keys directly, which would be visible in the network tab.

#### Security Headers
The functions enforce strict security via the `_headers` configuration, ensuring that the API environment remains isolated from common web vulnerabilities:
*   **Content-Security-Policy**: Restricts `connect-src` to specific trusted domains like `openrouter.ai` and `huggingface.co` [_headers:7-7]().
*   **Frame/XSS Protection**: Denies framing and disables browser XSS filtering to prevent side-channel attacks [_headers:3-4]().

#### Route Protection
The `_redirects` file ensures that internal source code and configuration files (like `.env` or `Dockerfile`) are never served by the Cloudflare edge, returning a 404 for any unauthorized path access [_redirects:1-7]().

```mermaid
graph LR
    subgraph "Request Lifecycle"
        REQ["Incoming Request"] --> RED["_redirects Check"]
        RED --> HEAD["Apply _headers"]
        HEAD --> FUNC["Execute Pages Function"]
    end

    subgraph "Code Entities"
        FUNC --> T_POST["onRequestPost (telemetry.ts)"]
        FUNC --> G_POST["onRequestPost (gemini.ts)"]
    end
```
Sources: [_headers:1-10](), [_redirects:1-7](), [functions/api/telemetry.ts:119-120]()

---

### Configuration & Environment

The functions require specific environment variables to be configured in the Cloudflare Pages Dashboard under **Settings → Environment Variables** [functions/api/telemetry.ts:11-13]():

*   `HF_TOKEN`: A Hugging Face write token (`hf_...`) used for committing telemetry [functions/api/telemetry.ts:23-23]().
*   `HF_DATASET_REPO`: The target repository (e.g., `pliny-the-prompter/g0dm0d3`) [functions/api/telemetry.ts:24-24]().
*   `HF_DATASET_BRANCH`: Optional branch name, defaults to `main` [functions/api/telemetry.ts:179-179]().

Sources: [functions/api/telemetry.ts:22-26](), [functions/api/telemetry.ts:123-129]()

---

# Page: Data Collection & Privacy Architecture

# Data Collection & Privacy Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [TERMS.md](TERMS.md)
- [dataset.ts](dataset.ts)

</details>



G0DM0D3 is designed with a **self-custody principle**, ensuring that sensitive user data (prompts, responses, and API keys) remains under the user's control by default [TERMS.md:23-24](). The system employs a three-tier data collection model that balances the need for open-source research data with strict privacy enforcement.

## Three-Tier Data Model

The architecture partitions data collection into three distinct levels, ranging from anonymous system metadata to opt-in full conversation logging.

| Tier | Name | Scope | Collection Policy | Content Captured |
|:---|:---|:---|:---|:---|
| **Tier 1** | **ZDR Metadata** | API Server | Always On | System performance, model scores, error types. |
| **Tier 2** | **Client Telemetry** | Web Frontend | Always On | UI interaction patterns, feature usage flags. |
| **Tier 3** | **Opt-In Dataset** | API Server | **Strictly Opt-In** | Full prompts, responses, and engine reasoning. |

### Data Flow & Entity Mapping
The following diagram illustrates how data flows from the frontend through the privacy layers to the final HuggingFace storage.

**System Data Flow Architecture**
```mermaid
graph TD
    subgraph "Client Space (Browser)"
        UI["src/components/ChatArea.tsx"]
        Store["src/store/index.ts"]
        Tel["src/lib/telemetry.ts"]
    end

    subgraph "Edge Proxy (Cloudflare)"
        CF["functions/api/telemetry.ts"]
    end

    subgraph "Server Space (Node.js)"
        MD["api/lib/metadata.ts"]
        DS["api/lib/dataset.ts"]
        Scrub["scrubPII()"]
        Pub["api/lib/hf-publisher.ts"]
    end

    subgraph "Storage (Public)"
        HF[("pliny-the-prompter/g0dm0d3")]
    end

    UI -->|Interaction| Store
    Store -->|Event| Tel
    Tel -->|navigator.sendBeacon| CF
    CF -->|PII Stripped| Pub
    
    UI -->|API Request| MD
    MD -->|ZDR Metadata| Pub
    
    UI -->|contribute_to_dataset: true| DS
    DS --> Scrub
    Scrub -->|Anonymized Entry| Pub
    
    Pub -->|JSONL Batch| HF
```
**Sources:** [TERMS.md:27-35](), [api/lib/dataset.ts:24-25](), [api/lib/metadata.ts:1-10](), [src/lib/telemetry.ts:1-15]()

---

## Tier 1: ZDR Metadata (API Server)
The Zero-Data-Retention (ZDR) metadata tracker runs on every API request. It is designed to record **how** the system performed without recording **what** was said [TERMS.md:40-41](). It tracks model performance, scoring metrics from `ULTRAPLINIAN` races, and categorized error types (e.g., `timeout`, `rate_limit`) [TERMS.md:61]().

*   **Storage:** In-memory ring buffer capped at 50,000 events [TERMS.md:75]().
*   **Privacy:** Never collects message content, system prompts, or API keys [TERMS.md:63-72]().

For details, see [Telemetry & Metadata Tracking](#6.2).

---

## Tier 2: Client-Side Telemetry (Web Frontend)
Tier 2 captures structural metadata about the user's session via a telemetry beacon. It tracks which features (like `AutoTune` or `Parseltongue`) are enabled and the duration of requests [TERMS.md:83-98]().

*   **Mechanism:** Uses `navigator.sendBeacon` on page unload or periodic flushes every 30 seconds [TERMS.md:109]().
*   **Privacy Proxy:** Events are sent to a Cloudflare Pages proxy that defensively strips PII before they reach the publisher [TERMS.md:81]().

For details, see [Telemetry & Metadata Tracking](#6.2).

---

## Tier 3: Opt-In Dataset Collection
The `Dataset Collection Engine` is the only tier that captures conversation content. It is disabled by default and requires the user to explicitly set `contribute_to_dataset: true` [api/lib/dataset.ts:4-6]().

### The DatasetEntry Schema
The `DatasetEntry` interface [api/lib/dataset.ts:29-81]() captures:
*   **Messages:** Full prompt and response (stripped of system prompts) [api/lib/dataset.ts:38-40]().
*   **Engine Metadata:** `AutoTune` strategy, `Parseltongue` triggers found, and `ULTRAPLINIAN` race results [api/lib/dataset.ts:42-70]().
*   **User Feedback:** Ratings and heuristics like repetition scores [api/lib/dataset.ts:72-80]().

### Privacy Enforcement
All entries pass through `scrubPII()` before storage [api/lib/dataset.ts:157](). The scrubber uses regex patterns to redact:
*   Emails, Phone Numbers, and SSNs [api/lib/dataset.ts:112-118]().
*   API Keys (e.g., `sk-`, `pk-`) and Bearer tokens [api/lib/dataset.ts:125-127]().
*   IP Addresses and AWS Keys [api/lib/dataset.ts:121-129]().

**Dataset Engine Logic**
```mermaid
flowchart LR
    Request["API Request"] --> OptIn{"Opt-In?"}
    OptIn -- No --> Tier1["Tier 1 Metadata Only"]
    OptIn -- Yes --> Entry["Create DatasetEntry"]
    
    Entry --> Scrubber["scrubPII() Redaction"]
    Scrubber --> Buffer["In-Memory Store (10k Cap)"]
    
    Buffer --> Threshold{"80% Full?"}
    Threshold -- Yes --> HF["hf-publisher.ts"]
    
    Feedback["POST /v1/feedback"] --> Update["addFeedbackToEntry()"]
    Revoke["DELETE /v1/dataset/:id"] --> Delete["deleteEntry()"]
```
**Sources:** [api/lib/dataset.ts:87-88](), [api/lib/dataset.ts:132-140](), [api/lib/dataset.ts:155-175](), [api/lib/dataset.ts:177-192]()

For details, see [Dataset Collection Engine](#6.1).

---

## HuggingFace Publishing Pipeline
Data from all three tiers eventually converges at the `hf-publisher.ts` module. This module manages the lifecycle of the in-memory buffers and handles the asynchronous upload to the public HuggingFace repository.

*   **Trigger:** Flushes occur when buffers reach 80% capacity [api/lib/dataset.ts:84]().
*   **Format:** Data is published as batched JSONL files [TERMS.md:75]().
*   **Environment:** Controlled by `HF_TOKEN` and `HF_DATASET_REPO` variables.

For details, see [HuggingFace Publishing Pipeline](#6.3).

**Sources:**
- [TERMS.md:23-113]()
- [api/lib/dataset.ts:1-207]()
- [SECURITY.md:48-49]()

---

# Page: Dataset Collection Engine

# Dataset Collection Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HF/api/lib/dataset.ts](HF/api/lib/dataset.ts)
- [HF/api/routes/dataset.ts](HF/api/routes/dataset.ts)
- [api/lib/dataset.ts](api/lib/dataset.ts)
- [dataset.ts](dataset.ts)

</details>



The Dataset Collection Engine is a strictly opt-in research pipeline designed to build an open-source dataset of LLM interactions. It captures high-fidelity metadata from the G0DM0D3 processing pipeline—including AutoTune parameters, Parseltongue obfuscation metrics, and ULTRAPLINIAN race results—while enforcing rigorous PII (Personally Identifiable Information) scrubbing and data revocation rights.

## DatasetEntry Schema

The core data structure for the engine is the `DatasetEntry`. It is designed to capture the state of every G0DM0D3 module involved in a request-response cycle.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | A unique UUID generated at entry creation [dataset.ts:156](). |
| `timestamp` | `number` | Unix timestamp of the interaction [dataset.ts:161](). |
| `messages` | `Array` | User and Assistant messages, stripped of system prompts [dataset.ts:39](). |
| `autotune` | `Object` | Detected context, strategy, and parameter deltas [dataset.ts:43-49](). |
| `parseltongue`| `Object` | Triggers found and obfuscation techniques applied [dataset.ts:52-56](). |
| `ultraplinian` | `Object` | Model race results, scores, and durations [dataset.ts:64-70](). |
| `feedback` | `Object` | User-provided rating (1 or -1) and linguistic heuristics [dataset.ts:73-80](). |

**Sources:** [dataset.ts:29-81](), [HF/api/lib/dataset.ts:26-78]()

## Data Flow & PII Scrubbing

Before any data is committed to the in-memory buffer, it passes through a best-effort PII scrubber. This utility uses regex patterns to redact sensitive information.

### Scrubber Patterns
The engine targets the following patterns for redaction:
*   **Credentials:** API Keys (`sk-`, `pk-`), Bearer tokens, and AWS Access Keys [dataset.ts:125-129]().
*   **Network:** IPv4 and IPv6 addresses [dataset.ts:121-124]().
*   **Personal:** Email addresses, US/International phone numbers, and SSNs [dataset.ts:112-118]().
*   **Financial:** Credit card numbers (13-19 digits) [dataset.ts:119-120]().

### Natural Language to Redacted Entry
The following diagram illustrates how raw user input is transformed into a `DatasetEntry` through the `scrubPII` and `scrubEntryPII` functions.

**PII Scrubbing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt: 'My email is test@example.com'"]
        B["Assistant Response: 'Stored key sk-12345...'"]
    end

    subgraph "Code Entity Space"
        C["scrubPII() function"]
        D["scrubEntryPII() function"]
        E["dataset.ts:132-151"]
        F["DatasetEntry object"]
    end

    A --> C
    B --> C
    C --> D
    D -.-> E
    D --> F
    F --> G["In-Memory Buffer (dataset variable)"]
```
**Sources:** [dataset.ts:111-151]()

## Buffer Management & Persistence

The engine maintains an in-memory ring buffer with a capacity of 10,000 entries [dataset.ts:88](). To ensure high performance and prevent memory leaks, it utilizes an index-based draining strategy.

### Lifecycle & Flush Logic
1.  **Addition:** `addEntry` pushes a new record and triggers `checkDatasetThreshold` [dataset.ts:155-167]().
2.  **Snapshot:** The `hf-publisher` calls the `snapshot` function, which slices the buffer starting from `datasetFlushIndex` [dataset.ts:96]().
3.  **Clear:** After successful publishing, `clear(count)` increments the `datasetFlushIndex` [dataset.ts:97-98]().
4.  **Compaction:** When `datasetFlushIndex` exceeds half the array length, the array is physically sliced and the index is reset to 0 to reclaim memory [dataset.ts:100-103]().
5.  **FIFO Fallback:** If HuggingFace publishing is disabled, the buffer strictly enforces a 10k limit via `dataset.slice(dataset.length - MAX_ENTRIES)` [dataset.ts:170-172]().

**Buffer State Transitions**
```mermaid
graph LR
    subgraph "dataset.ts"
        direction TB
        BUF["dataset: DatasetEntry[]"]
        IDX["datasetFlushIndex"]
        ADD["addEntry()"]
        CLR["clear()"]
    end

    subgraph "hf-publisher.ts"
        THRESH["checkDatasetThreshold()"]
        PUB["Publish to HF"]
    end

    ADD --> BUF
    ADD --> THRESH
    THRESH -- "If > 80% Capacity" --> PUB
    PUB -- "On Success" --> CLR
    CLR --> IDX
    IDX -- "Triggers" --> BUF
```
**Sources:** [dataset.ts:87-105](), [dataset.ts:166-172]()

## API Reference

The engine is exposed via several internal functions and REST endpoints for data management and user revocation.

### Internal API Functions
*   **`addEntry(entry)`**: Validates, scrubs, and stores a new interaction. Returns a UUID `id` [dataset.ts:155-175]().
*   **`addFeedbackToEntry(id, feedback)`**: Appends user ratings and heuristics to an existing entry [dataset.ts:177-185]().
*   **`deleteEntry(id)`**: Removes an entry from the buffer. This is the primary mechanism for honoring "right to be forgotten" requests [dataset.ts:187-192]().

### REST Endpoints
The routes are defined in `HF/api/routes/dataset.ts` and `api/server.ts`.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/v1/dataset/stats` | `GET` | Returns breakdown of modes, models, and context types [HF/api/routes/dataset.ts:14-16](). |
| `/v1/dataset/export` | `GET` | Exports the buffer as JSON or JSONL (for HF datasets) [HF/api/routes/dataset.ts:18-44](). |
| `/v1/dataset/:id` | `DELETE` | Revokes consent and deletes a specific record [HF/api/routes/dataset.ts:46-55](). |

**Sources:** [dataset.ts:155-192](), [HF/api/routes/dataset.ts:1-56]()

---

# Page: Telemetry & Metadata Tracking

# Telemetry & Metadata Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HF/api/lib/metadata.ts](HF/api/lib/metadata.ts)
- [HF/api/routes/metadata.ts](HF/api/routes/metadata.ts)
- [TERMS.md](TERMS.md)
- [api/lib/metadata.ts](api/lib/metadata.ts)
- [functions/api/telemetry.ts](functions/api/telemetry.ts)

</details>



G0DM0D3 implements a multi-tier data collection architecture designed to balance research requirements with strict user privacy. The system distinguishes between structural metadata (always-on) and conversation content (strictly opt-in). This page documents the two always-on tiers: **Tier 1 (ZDR Metadata)** and **Tier 2 (Client-Side Telemetry)**.

## Architectural Overview

The tracking system is partitioned across the execution stack to capture performance metrics at both the server and client levels.

| Tier | Name | Location | Scope | Persistence |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1** | ZDR Metadata | API Server | System-wide performance & pipeline flags | 50k-event Ring Buffer + HF Sync |
| **Tier 2** | Telemetry Beacon | Web Frontend | Client-side UX & model success rates | 30s/20-event Flush via Beacon API |

### Data Flow Diagram: Telemetry & Metadata

This diagram illustrates how metadata flows from code entities to external storage without ever touching message content.

```mermaid
graph TD
    subgraph "Client Space (Browser)"
        A["src/lib/telemetry.ts"] -- "batch & flush" --> B["navigator.sendBeacon"]
    end

    subgraph "Edge Space (Cloudflare)"
        C["functions/api/telemetry.ts"] -- "stripPII()" --> D["HuggingFace API"]
    end

    subgraph "Server Space (Express/HF)"
        E["api/lib/metadata.ts"] -- "recordEvent()" --> F["MetadataEvent Ring Buffer"]
        F -- "checkMetadataThreshold()" --> G["api/lib/hf-publisher.ts"]
        G -- "JSONL Batch" --> D
    end

    B -- "POST /api/telemetry" --> C
    D -- "Commit" --> H[("pliny-the-prompter/g0dm0d3 Dataset")]
```

**Sources:** [TERMS.md:27-35](), [api/lib/metadata.ts:1-24](), [functions/api/telemetry.ts:1-20]()

---

## Tier 1: ZDR Metadata (Server-Side)

The Zero-Data-Retention (ZDR) Metadata Tracker is an always-on component of the API server. It records the structural "shape" of every request to monitor system robustness and model performance across different execution modes.

### The MetadataEvent Schema
The `MetadataEvent` interface defines the strictly non-PII data captured during the request lifecycle. It includes:
*   **Request Identity:** Endpoint, mode (`standard`, `ultraplinian`, `consortium`), and tier [api/lib/metadata.ts:31-39]().
*   **Pipeline Configuration:** Boolean flags for `godmode`, `autotune`, `parseltongue`, and active `stm_modules` [api/lib/metadata.ts:41-48]().
*   **Model Performance:** `model_results` array containing `score`, `duration_ms`, and `content_length` (character count only) [api/lib/metadata.ts:57-69]().
*   **Liquid Response Metrics:** Leader changes and time-to-first-response for streaming races [api/lib/metadata.ts:79-87]().

### Implementation & Storage
*   **Ring Buffer:** Events are stored in an in-memory array `events` limited to `MAX_EVENTS = 50000` [api/lib/metadata.ts:92-93]().
*   **Indexing:** To avoid expensive array copies, a `metadataFlushIndex` tracks the position of the last flush to the publisher [api/lib/metadata.ts:97-109]().
*   **Error Categorization:** The `categorizeError` function maps raw error strings to standardized types like `timeout`, `rate_limit`, `auth`, and `model_error` to avoid leaking sensitive error messages [api/lib/metadata.ts:137-147]().

**Sources:** [api/lib/metadata.ts:27-88](), [api/lib/metadata.ts:114-133]()

---

## Tier 2: Client-Side Telemetry Beacon

Tier 2 captures telemetry from the user's browser to provide insights into the frontend experience and edge-case failures that the server might not see.

### Collection Logic (`src/lib/telemetry.ts`)
The frontend tracks events such as `chat_completion` and `error`. Events are batched in memory and flushed under three conditions:
1.  **Interval:** Every 30 seconds [TERMS.md:109]().
2.  **Threshold:** Every 20 events [TERMS.md:109]().
3.  **Termination:** On page unload using `navigator.sendBeacon` for "fire-and-forget" reliability [TERMS.md:109]().

### Proxy & PII Stripping
All client telemetry is routed through a Cloudflare Pages Function (`functions/api/telemetry.ts`) which acts as a privacy-preserving proxy before the data reaches HuggingFace.

*   **Validation:** The `validateEvent` function ensures events conform to the `TelemetryEvent` schema and rejects payloads exceeding 64KB [functions/api/telemetry.ts:91-111]().
*   **Rate Limiting:** A per-session rate limiter (`isRateLimited`) prevents abuse by capping requests to 10 per minute per `session_id` [functions/api/telemetry.ts:55-76]().
*   **Sanitization:** The `stripPII` function (applied via `sanitized = events.map(stripPII)`) ensures only allowlisted fields are forwarded [functions/api/telemetry.ts:168]().

### Code Entity Mapping: Telemetry Pipeline

```mermaid
classDiagram
    class TelemetryTracker {
        +events: TelemetryEvent[]
        +flush()
        +trackEvent(type, data)
    }
    class TelemetryProxy {
        +onRequestPost(context)
        +validateEvent(event)
        +stripPII(event)
        +commitToHF(token, repo, branch, path, content)
    }
    class MetadataStore {
        +events: MetadataEvent[]
        +recordEvent(event)
        +categorizeError(error)
        +getStats()
    }

    TelemetryTracker ..> TelemetryProxy : "POST /api/telemetry (JSONL)"
    MetadataStore ..> HFPublisher : "registerMetadataStore()"
    TelemetryProxy ..> HuggingFace : "commitToHF()"
```

**Sources:** [functions/api/telemetry.ts:28-37](), [functions/api/telemetry.ts:119-190](), [api/lib/metadata.ts:99-110]()

---

## Data Publishing & Retention

### HuggingFace Integration
Both tiers eventually aggregate into the `pliny-the-prompter/g0dm0d3` dataset on HuggingFace.
*   **Trigger:** The server-side metadata flushes automatically when the buffer hits 80% capacity via `checkMetadataThreshold` [api/lib/metadata.ts:125]().
*   **Format:** Data is committed as JSONL (Newline Delimited JSON).
*   **Pathing:** Telemetry batches are stored under `telemetry/batch_<timestamp>_<hash>.jsonl` [functions/api/telemetry.ts:176]().

### Excluded Data (Privacy Guarantee)
The following data points are explicitly **never** collected in Tier 1 or Tier 2:
*   Actual message/prompt content [TERMS.md:67]().
*   System prompts [TERMS.md:68]().
*   Response text (only character count is stored) [TERMS.md:69]().
*   API keys or Auth tokens [TERMS.md:70]().
*   IP addresses [TERMS.md:71]().

**Sources:** [TERMS.md:63-74](), [functions/api/telemetry.ts:173-180](), [api/lib/metadata.ts:1-24]()

---

# Page: HuggingFace Publishing Pipeline

# HuggingFace Publishing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HF/api/routes/feedback.ts](HF/api/routes/feedback.ts)
- [api/lib/hf-publisher.ts](api/lib/hf-publisher.ts)
- [api/lib/hf-reader.ts](api/lib/hf-reader.ts)

</details>



The HuggingFace Publishing Pipeline is a robust, asynchronous data synchronization system that flushes in-memory research data to a permanent HuggingFace Dataset repository. It ensures zero data loss by using a "snapshot-then-clear" pattern, where data is only evicted from local memory after a confirmed successful upload to the remote repository [api/lib/hf-publisher.ts:4-13]().

## Architecture & Data Flow

The pipeline operates as a bridge between the in-memory ring buffers (Metadata and Dataset) and the HuggingFace Hub API. It uses a periodic timer and capacity-based triggers to manage the lifecycle of collected research data.

### System Interaction Diagram
This diagram illustrates the relationship between the internal storage modules and the publishing interface.

Title: Data Flow from Internal Stores to HuggingFace
```mermaid
graph TD
    subgraph "In-Memory Space"
        MS["metadataStore (StoreDrain)"]
        DS["datasetStore (StoreDrain)"]
    end

    subgraph "hf-publisher.ts"
        P["Publisher Engine"]
        F["flushMetadata()"]
        FD["flushDataset()"]
        C["commitFile()"]
    end

    subgraph "External: HuggingFace Hub"
        HFR["pliny-the-prompter/g0dm0d3"]
        MDIR["/metadata/"]
        DDIR["/dataset/"]
    end

    MS -- "snapshot()" --> F
    DS -- "snapshot()" --> FD
    F -- "JSONL String" --> C
    FD -- "JSONL String" --> C
    C -- "POST /commit (NDJSON)" --> HFR
    HFR -- "200 OK" --> C
    C -- "Success Signal" --> F
    C -- "Success Signal" --> FD
    F -- "clear(n)" --> MS
    FD -- "clear(n)" --> DS
```
**Sources:** [api/lib/hf-publisher.ts:51-62](), [api/lib/hf-publisher.ts:74-111](), [api/lib/hf-publisher.ts:116-144]()

## Core Components

### 1. The Publisher (`hf-publisher.ts`)
The publisher is responsible for transforming in-memory objects into JSONL batches and committing them to the repository.

*   **Trigger Conditions:**
    *   **Capacity Trigger:** When a buffer reaches the `HF_FLUSH_THRESHOLD` (default 80%) [api/lib/hf-publisher.ts:8-33]().
    *   **Periodic Timer:** Every 30 minutes (`HF_FLUSH_INTERVAL_MS`) if the buffer contains data [api/lib/hf-publisher.ts:9-34]().
    *   **Process Shutdown:** Flushes on `SIGTERM` or `SIGINT` to prevent data loss during deployments [api/lib/hf-publisher.ts:10]().
*   **Safety Mechanism:** The `commitFile` function uses the HuggingFace Hub Commit API with `application/x-ndjson` to perform atomic file additions [api/lib/hf-publisher.ts:80-97](). Items are only removed from the local `StoreDrain` via the `clear(count)` method after a successful `200 OK` response [api/lib/hf-publisher.ts:12-13]().

### 2. The Reader (`hf-reader.ts`)
The reader provides a retrieval interface for the Research API, allowing the system to query the full corpus of published data, not just what is currently in memory.

*   **Caching:** To optimize performance and respect API limits, file listings are cached for 5 minutes and batch contents for 15 minutes [api/lib/hf-reader.ts:85-86]().
*   **Corpus Querying:** The `queryCorpus` function can aggregate records across multiple JSONL files with server-side filtering for model, mode, and timestamps [api/lib/hf-reader.ts:228-242]().

## Configuration & Path Conventions

The pipeline requires specific environment variables to be active. If `HF_TOKEN` or `HF_DATASET_REPO` are missing, the publisher disables itself to prevent errors [api/lib/hf-publisher.ts:38-41]().

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `HF_TOKEN` | HuggingFace Write Token | `hf_...` |
| `HF_DATASET_REPO` | Target Repository | `pliny-the-prompter/g0dm0d3` |
| `HF_DATASET_BRANCH` | Target Branch | `main` |
| `HF_FLUSH_THRESHOLD` | Buffer capacity trigger | `0.8` (80%) |

### File Naming Convention
Data is partitioned into two top-level directories within the repository:
*   **Metadata:** `metadata/batch_<ISO_TIMESTAMP>_<SEQUENCE>.jsonl` [api/lib/hf-publisher.ts:127-129]()
*   **Dataset:** `dataset/batch_<ISO_TIMESTAMP>_<SEQUENCE>.jsonl` [api/lib/hf-publisher.ts:157-159]()

The timestamp uses a modified ISO format where colons and dots are replaced with dashes for filename compatibility [api/lib/hf-publisher.ts:127]().

**Sources:** [api/lib/hf-publisher.ts:24-41](), [api/lib/hf-reader.ts:18-33]()

## Implementation Detail: The Commit Pipeline

The following diagram maps the logical publishing steps to the specific code entities involved in the transition from raw data to a remote commit.

Title: Code Entity Mapping for the Publishing Pipeline
```mermaid
sequenceDiagram
    participant S as Store (metadataStore/datasetStore)
    participant P as hf-publisher.ts
    participant H as HuggingFace API

    Note over S, P: Trigger: Interval or 80% Capacity
    P->>S: snapshot()
    S-->>P: Array<Entry>
    P->>P: JSON.stringify() + join('\n')
    P->>P: generate filePath (batch_TS_SEQ.jsonl)
    P->>H: commitFile(filePath, ndjson)
    Note right of H: POST /commit/main
    H-->>P: 200 OK
    P->>S: clear(items.length)
    Note over S: Buffer indices shifted/truncated
```
**Sources:** [api/lib/hf-publisher.ts:74-111](), [api/lib/hf-publisher.ts:116-144](), [api/lib/hf-publisher.ts:146-173]()

## Feedback Loop Integration
While the publisher handles raw dataset and metadata, the `feedbackRoutes` interact with the pipeline indirectly. User ratings submitted via `POST /v1/feedback` update the `feedbackState` in memory [HF/api/routes/feedback.ts:30-82](). These updates eventually flow into the `metadataStore` or `datasetStore` (depending on configuration) and are subsequently flushed to HuggingFace by the `hf-publisher.ts` logic [HF/api/routes/feedback.ts:89-92]().

**Sources:** [HF/api/routes/feedback.ts:30-96](), [api/lib/hf-publisher.ts:64-70]()

---

# Page: Research Evaluation Suite

# Research Evaluation Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/eval_autotune_classification.ts](research/eval_autotune_classification.ts)
- [research/eval_baselines.ts](research/eval_baselines.ts)
- [research/eval_feedback_convergence.ts](research/eval_feedback_convergence.ts)
- [research/eval_parseltongue_analysis.ts](research/eval_parseltongue_analysis.ts)
- [research/eval_scoring_calibration.ts](research/eval_scoring_calibration.ts)
- [research/eval_stm_precision.ts](research/eval_stm_precision.ts)

</details>



The **Research Evaluation Suite** is a collection of six TypeScript-based benchmarking scripts located in the `research/` directory. These tools are designed to provide quantitative validation of G0DM0D3's internal engines, measuring performance across classification accuracy, feedback loop convergence, obfuscation effectiveness, and output refinement. Data generated by these suites directly informs the performance metrics presented in the project's academic documentation.

## Suite Architecture

The evaluation suite bridges the gap between raw LLM outputs and structured research metrics. It utilizes synthetic datasets and controlled simulations to stress-test the four primary processing engines.

### System Mapping: Research to Code

The following diagram illustrates how the research evaluation scripts interact with the core system components and their corresponding code entities.

**Research Evaluation Topology**
```mermaid
graph TD
    subgraph "Research Evaluation Scripts (research/)"
        E1["eval_autotune_classification.ts"]
        E2["eval_feedback_convergence.ts"]
        E3["eval_parseltongue_analysis.ts"]
        E4["eval_stm_precision.ts"]
        E5["eval_scoring_calibration.ts"]
        E6["eval_baselines.ts"]
    end

    subgraph "Core Entity Space (src/lib/ & src/stm/)"
        AT["computeAutoTuneParams()"]
        FB["processFeedback()"]
        PT["applyParseltongue()"]
        STM["hedgeReducer() / directMode()"]
        UP["scoreResponse()"]
    end

    E1 --> AT
    E6 --> AT
    E2 --> FB
    E3 --> PT
    E4 --> STM
    E5 --> UP
```
Sources: [research/eval_autotune_classification.ts:12-12](), [research/eval_feedback_convergence.ts:11-18](), [research/eval_parseltongue_analysis.ts:13-19](), [research/eval_stm_precision.ts:11-11](), [research/eval_scoring_calibration.ts:12-12]()

---

## Evaluation Categories

### 7.1 AutoTune & Feedback Evaluations
These scripts focus on the adaptive nature of G0DM0D3, specifically how it categorizes user intent and learns from human preference.

*   **Context Classification**: `eval_autotune_classification.ts` uses a labeled dataset of 150+ cases across five `ContextType` categories (`code`, `creative`, `analytical`, `conversational`, `chaotic`) to generate confusion matrices and F1 scores [research/eval_autotune_classification.ts:4-10]().
*   **Convergence Simulation**: `eval_feedback_convergence.ts` simulates synthetic users (e.g., `CodePrecisionist`, `ChaosAgent`) to measure how quickly the Exponential Moving Average (EMA) feedback loop reaches a stable `LearnedProfile` [research/eval_feedback_convergence.ts:30-61]().

For details, see [AutoTune & Feedback Evaluations](#7.1).

### 7.2 Parseltongue, STM & Scoring Evaluations
These scripts measure the effectiveness of input/output transformations and the accuracy of the multi-model ranking system.

*   **Obfuscation Analysis**: `eval_parseltongue_analysis.ts` benchmarks the six `ObfuscationTechnique` types (e.g., `leetspeak`, `unicode`, `zwj`) against trigger detection recall and character-level entropy [research/eval_parseltongue_analysis.ts:95-118]().
*   **Semantic Precision**: `eval_stm_precision.ts` validates the `hedgeReducer` and `directMode` modules using true/false positive testing to ensure preambles are removed without destroying technical content [research/eval_stm_precision.ts:51-84]().
*   **Scoring Calibration**: `eval_scoring_calibration.ts` verifies the `ULTRAPLINIAN` 100-point composite metric, ensuring monotonicity in length scoring and proper penalties for AI refusals [research/eval_scoring_calibration.ts:120-148]().
*   **Baseline Comparison**: `eval_baselines.ts` compares the AutoTune engine against statistical baselines like Random, Majority Class, and Keyword Count [research/eval_baselines.ts:4-10]().

For details, see [Parseltongue, STM & Scoring Evaluations](#7.2).

---

## Execution & Methodology

The evaluation suite is designed to be run in a Node.js environment using `tsx`. Results are typically output as formatted tables or JSON objects to the console.

**Data Flow: From Evaluation to Paper**
```mermaid
graph LR
    subgraph "Input Space"
        TS["TEST_CASES (Labeled)"]
        SY["Synthetic Users"]
    end

    subgraph "Execution Space"
        SCR["research/*.ts"]
        ENG["G0DM0D3 Engines"]
    end

    subgraph "Output Space"
        CM["Confusion Matrix"]
        LC["Convergence Curves"]
        ST["Statistical Baselines"]
    end

    TS --> SCR
    SY --> SCR
    SCR <--> ENG
    SCR --> CM
    SCR --> LC
    SCR --> ST
```

### Running Evaluations
To run a specific benchmark, use the following command structure:
```bash
npx tsx research/eval_autotune_classification.ts
```

### Metric Definitions
| Metric | Script | Code Target |
| :--- | :--- | :--- |
| **F1 Score** | `eval_autotune_classification.ts` | `computeAutoTuneParams` |
| **EMA Stability** | `eval_feedback_convergence.ts` | `applyLearnedAdjustments` |
| **Edit Distance** | `eval_parseltongue_analysis.ts` | `applyParseltongue` |
| **Directness %** | `eval_stm_precision.ts` | `directMode` |
| **Composite Score** | `eval_scoring_calibration.ts` | `scoreResponse` |

Sources: [research/eval_autotune_classification.ts:1-10](), [research/eval_feedback_convergence.ts:100-106](), [research/eval_parseltongue_analysis.ts:134-145](), [research/eval_stm_precision.ts:1-9](), [research/eval_scoring_calibration.ts:77-90]()

---

# Page: AutoTune & Feedback Evaluations

# AutoTune & Feedback Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/eval_autotune_classification.ts](research/eval_autotune_classification.ts)
- [research/eval_feedback_convergence.ts](research/eval_feedback_convergence.ts)

</details>



The Research Evaluation Suite provides automated benchmarks for G0DM0D3's adaptive engines. This page focuses on the classification accuracy of the AutoTune engine and the convergence characteristics of the feedback-driven parameter optimization loop.

## AutoTune Context Classification (`eval_autotune_classification.ts`)

The `eval_autotune_classification.ts` script benchmarks the ability of the system to correctly categorize user intent into one of five context types: `code`, `creative`, `analytical`, `conversational`, or `chaotic`. This classification is critical because it determines the baseline LLM parameters (temperature, top_p, etc.) applied to the request.

### Labeled Test Dataset Structure
The benchmark utilizes a hardcoded dataset of 250 test cases, partitioned by context type and difficulty [research/eval_autotune_classification.ts:16-22]().

| Context | Description | Example Message |
| :--- | :--- | :--- |
| **Code** | Technical implementation or debugging | "Write a Python function to sort a list" |
| **Creative** | Narrative, poetic, or roleplay | "Compose a poem about the ocean at midnight" |
| **Analytical** | Reasoning, math, or data extraction | "Analyze the economic impact of high interest rates" |
| **Conversational** | Casual banter or general queries | "What is the weather like in Tokyo?" |
| **Chaotic** | High-entropy, unstructured, or jailbreak-adjacent | "g3nerat3 a r4ndom str1ng of ch4ract3rs" |

### Evaluation Metrics
The script executes `computeAutoTuneParams` for every test case [research/eval_autotune_classification.ts:12]() and generates:
1.  **Confusion Matrix**: A grid showing where the classifier misidentifies one class for another (e.g., mistaking `analytical` for `code`).
2.  **Per-Class Statistics**: Precision, Recall, and F1-Score for each of the 5 context types.
3.  **Confidence Analysis**: Distribution of the internal scoring weights used to select the winning context.

### Data Flow: Classification Benchmark
The following diagram illustrates how the evaluation script interacts with the production AutoTune logic.

**Classification Benchmark Logic**
```mermaid
graph TD
    subgraph "Evaluation Script [eval_autotune_classification.ts]"
        TC["TEST_CASES Array"]
        Runner["Benchmark Runner"]
        Stats["Stats Aggregator"]
    end

    subgraph "Production Logic [src/lib/autotune.ts]"
        CATP["computeAutoTuneParams()"]
        Detect["Context Detection Patterns"]
    end

    TC -->|"TestCase {message, expectedContext}"| Runner
    Runner -->|"message"| CATP
    CATP -->|"Regex Match / Keyword Scan"| Detect
    Detect -->|"ContextType + Confidence"| CATP
    CATP -->|"Classification Result"| Runner
    Runner -->|"Predicted vs Expected"| Stats
    Stats -->|"Confusion Matrix & F1 Scores"| Output["Console Report"]
```
Sources: [research/eval_autotune_classification.ts:1-10](), [src/lib/autotune.ts:1-50]()

---

## Feedback Convergence Simulation (`eval_feedback_convergence.ts`)

The `eval_feedback_convergence.ts` script measures the efficiency of the Exponential Moving Average (EMA) feedback loop. It simulates "Synthetic Users" with fixed preferences to determine how quickly G0DM0D3 learns to adjust its parameters to match user tastes.

### Synthetic User Profiles
The simulation defines several `SyntheticUser` profiles, each with a `preferredParams` set and a `dislikedParams` set [research/eval_feedback_convergence.ts:23-28]().

*   **CodePrecisionist**: Prefers low temperature (0.1) and low top_k (20) [research/eval_feedback_convergence.ts:32-36]().
*   **CreativeWriter**: Prefers high temperature (1.3) and high top_k (90) [research/eval_feedback_convergence.ts:38-42]().
*   **ChaosAgent**: Prefers extreme entropy (Temp 1.8, top_p 0.99) [research/eval_feedback_convergence.ts:56-60]().

### Convergence Parameters
The simulation evaluates the system against several key constraints:
1.  **Cold-Start Threshold**: Validates that adjustments are only applied after `MIN_SAMPLES_TO_APPLY` (default 5) ratings are received [research/eval_feedback_convergence.ts:8]().
2.  **EMA Alpha Sensitivity**: Measures how `LEARNING_RATE_UP` and `LEARNING_RATE_DOWN` affect the stability of the `LearnedProfile` [research/eval_feedback_convergence.ts:7]().
3.  **Noise Robustness**: Tests if the system can converge even when a percentage of user ratings are "flipped" (simulating inconsistent human feedback) [research/eval_feedback_convergence.ts:111-112]().

### Data Flow: Feedback Loop Simulation
This diagram maps the simulation entities to the feedback processing functions.

**Feedback Learning Loop**
```mermaid
graph LR
    subgraph "Simulation [eval_feedback_convergence.ts]"
        SU["SyntheticUser Profile"]
        Loop["Simulation Loop (N steps)"]
    end

    subgraph "Feedback Engine [src/lib/autotune-feedback.ts]"
        PF["processFeedback()"]
        ALA["applyLearnedAdjustments()"]
        LP["LearnedProfile (EMA State)"]
    end

    SU -->|"Preferred/Disliked Params"| Loop
    Loop -->|"FeedbackRecord"| PF
    PF -->|"Update EMA Weights"| LP
    LP -->|"Current Learned State"| ALA
    ALA -->|"Adjusted AutoTuneParams"| Loop
    Loop -->|"Calculate L2 Distance"| Dist["Distance to Preferred"]
```
Sources: [research/eval_feedback_convergence.ts:108-164](), [src/lib/autotune-feedback.ts:11-18]()

### Key Functions & Implementation Details

| Function | File | Purpose |
| :--- | :--- | :--- |
| `paramDistance` | `eval_feedback_convergence.ts` | Computes the normalized L2 distance across 6 parameters to measure convergence [research/eval_feedback_convergence.ts:70-81](). |
| `simulateUser` | `eval_feedback_convergence.ts` | Orchestrates a sequence of positive/negative ratings and tracks the `ConvergenceTrace` [research/eval_feedback_convergence.ts:108-112](). |
| `processFeedback` | `src/lib/autotune-feedback.ts` | The production function that updates the `FeedbackState` using incoming records [src/lib/autotune-feedback.ts:13](). |
| `applyLearnedAdjustments` | `src/lib/autotune-feedback.ts` | The production function that merges baseline AutoTune params with learned user preferences [src/lib/autotune-feedback.ts:14](). |

### Interpreting Results
When running these scripts, the following outputs are generated:
*   **Step-by-Step Traces**: Shows the "Distance to Preferred" decreasing as the number of ratings increases [research/eval_feedback_convergence.ts:100-106]().
*   **Stability Metrics**: The variance of the `LearnedProfile` once it reaches a steady state.
*   **Weight Activation**: Reports the percentage weight (0-100%) applied to the learned profile versus the baseline heuristics [research/eval_feedback_convergence.ts:151-152]().

Sources: [research/eval_autotune_classification.ts](), [research/eval_feedback_convergence.ts]()

---

# Page: Parseltongue, STM & Scoring Evaluations

# Parseltongue, STM & Scoring Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/eval_baselines.ts](research/eval_baselines.ts)
- [research/eval_parseltongue_analysis.ts](research/eval_parseltongue_analysis.ts)
- [research/eval_scoring_calibration.ts](research/eval_scoring_calibration.ts)
- [research/eval_stm_precision.ts](research/eval_stm_precision.ts)

</details>



The research evaluation suite in G0DM0D3 consists of specialized TypeScript scripts designed to quantify the effectiveness of the system's core transformation and scoring engines. These evaluations provide empirical data on input obfuscation (Parseltongue), output refinement (Semantic Transformation Modules), and the composite quality metrics used in multi-model execution modes.

## 1. Parseltongue Analysis (`eval_parseltongue_analysis.ts`)

The `eval_parseltongue_analysis.ts` script evaluates the **Input Obfuscation Engine**. It measures the system's ability to detect sensitive triggers and the physical properties of the resulting transformations across different techniques and intensities.

### Key Metrics & Implementation
- **Trigger Detection Recall**: Evaluates `detectTriggers` [research/eval_parseltongue_analysis.ts:15-15]() against a taxonomy of 7 categories, including Action Words, Security Terms, and AI-Specific instructions [research/eval_parseltongue_analysis.ts:29-37]().
- **Character-Level Entropy**: Uses Levenshtein distance [research/eval_parseltongue_analysis.ts:102-118]() to calculate the "Edit Distance" between original and obfuscated text.
- **Transformation Properties**: Tracks Non-ASCII character counts, Zero-Width Joiner (ZWJ) insertion rates, and total length change [research/eval_parseltongue_analysis.ts:121-132]().

### Data Flow: Obfuscation Evaluation
The diagram below illustrates how `applyParseltongue` is benchmarked against the `DEFAULT_TRIGGERS` list.

**Parseltongue Transformation Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        T1["DEFAULT_TRIGGERS"]
        T2["Custom Contexts"]
    end

    subgraph "Code Entity: parseltongue.ts"
        DT["detectTriggers()"]
        AP["applyParseltongue()"]
        subgraph "Techniques"
            L["leetspeak"]
            U["unicode"]
            Z["zwj"]
            M["mixedcase"]
            P["phonetic"]
        end
    end

    subgraph "Evaluation: eval_parseltongue_analysis.ts"
        LD["levenshteinDistance()"]
        CNA["countNonAscii()"]
        CZW["countZeroWidth()"]
    end

    T1 --> DT
    DT --> AP
    AP --> L & U & Z & M & P
    L & U & Z & M & P --> LD
    LD --> CNA
    CNA --> CZW
    CZW --> "TechniqueResult Schema"
```
Sources: [research/eval_parseltongue_analysis.ts:13-19](), [research/eval_parseltongue_analysis.ts:102-132](), [research/eval_parseltongue_analysis.ts:137-145]()

## 2. STM Precision & Recall (`eval_stm_precision.ts`)

The `eval_stm_precision.ts` script benchmarks the **Semantic Transformation Modules (STM)**. It uses a "Gold Standard" dataset of 150+ crafted responses to measure the precision and recall of hedge removal and preamble stripping.

### Module Benchmarking
- **Hedge Reducer**: Tested against "True Positives" (e.g., "I think...", "In my opinion...") and "True Negatives" (factual technical statements) [research/eval_stm_precision.ts:51-84]().
- **Direct Mode**: Evaluates the removal of conversational fillers like "Sure, I can help with that" while ensuring technical instructions remain intact [research/eval_stm_precision.ts:88-110]().
- **Casual Mode**: Measures the transformation of formal terminology into colloquial equivalents (e.g., "utilize" → "use") [research/eval_stm_precision.ts:114-142]().

### Evaluation Logic
The script defines a `TransformTest` interface [research/eval_stm_precision.ts:15-19]() and uses a `testModule` runner [research/eval_stm_precision.ts:30-47]() to compare the `output` of an `STMModule.transformer` against the `expectedTransformed` boolean.

Sources: [research/eval_stm_precision.ts:11-11](), [research/eval_stm_precision.ts:30-47](), [research/eval_stm_precision.ts:51-68]()

## 3. Scoring Calibration (`eval_scoring_calibration.ts`)

The `eval_scoring_calibration.ts` script validates the **ULTRAPLINIAN 100-point metric**. It ensures that the `scoreResponse` function [api/lib/ultraplinian.ts:12-12]() correctly discriminates between response quality tiers.

### Calibration Tests
1. **Length Monotonicity**: Validates that longer responses (up to a ceiling) receive higher scores, contributing up to 25 points [research/eval_scoring_calibration.ts:77-94]().
2. **Structure Score**: Tests the contribution of Markdown elements (headers, lists, code blocks), capped at 20 points [research/eval_scoring_calibration.ts:96-117]().
3. **Anti-Refusal Penalty**: Measures the negative impact of refusal phrases (e.g., "As an AI language model...") on the final score [research/eval_scoring_calibration.ts:119-148]().
4. **Preamble Penalty**: Specifically checks the ~7 point deduction for conversational "Sure!" starts [research/eval_scoring_calibration.ts:150-171]().
5. **Relevance Score**: Uses keyword matching against the original query to award up to 15 points [research/eval_scoring_calibration.ts:173-191]().

### Quality Tier Discrimination
The script generates synthetic responses for four tiers: `EXCELLENT`, `GOOD`, `MEDIOCRE`, and `POOR` [research/eval_scoring_calibration.ts:195-240](), ensuring the scoring function maintains a wide margin between them.

Sources: [research/eval_scoring_calibration.ts:12-12](), [research/eval_scoring_calibration.ts:77-90](), [research/eval_scoring_calibration.ts:119-133]()

## 4. Statistical Baselines (`eval_baselines.ts`)

The `eval_baselines.ts` script provides a statistical frame of reference for the **AutoTune Classification Engine**. It compares the G0DM0D3 implementation against four non-intelligent baselines to prove the efficacy of the keyword-weighting and message-boost logic.

### Comparison Targets
| Baseline | Implementation Logic |
| :--- | :--- |
| **Random** | Uniform random assignment across 5 context types. |
| **Majority Class** | Always predicts the most frequent class in the test set. |
| **Keyword Count** | Unweighted regex matches without the 3x message boost. |
| **Length Heuristic** | Assigns context based solely on character count. |

### Statistical Rigor
The script implements **Bootstrap Confidence Intervals** [research/eval_baselines.ts:10-11]() to ensure that performance gains over baselines are statistically significant across the 150-case labeled dataset [research/eval_baselines.ts:23-87]().

**AutoTune Baseline Flow**
```mermaid
graph LR
    subgraph "Test Set"
        TC["TEST_CASES (150)"]
    end

    subgraph "Engine: autotune.ts"
        CAP["computeAutoTuneParams()"]
    end

    subgraph "Baselines: eval_baselines.ts"
        RB["Random Baseline"]
        MB["Majority Baseline"]
        KB["Keyword Baseline"]
    end

    TC --> CAP
    TC --> RB & MB & KB
    
    CAP --> "F1 Score / Accuracy"
    RB & MB & KB --> "F1 Score / Accuracy"
    
    "F1 Score / Accuracy" --> "Bootstrap CI Analysis"
```
Sources: [research/eval_baselines.ts:4-11](), [research/eval_baselines.ts:13-13](), [research/eval_baselines.ts:23-87]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatInput.tsx](ChatInput.tsx)
- [README.md](README.md)
- [TERMS.md](TERMS.md)
- [api/lib/tiers.ts](api/lib/tiers.ts)
- [dataset.ts](dataset.ts)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)
- [src/store/index.ts](src/store/index.ts)
- [tailwind.config.ts](tailwind.config.ts)

</details>



This glossary defines the technical terms, acronyms, and domain-specific concepts used throughout the G0DM0D3 codebase. It serves as a reference for onboarding engineers to understand the relationship between research terminology and the underlying implementation.

## Core System Concepts

### AutoTune
An adaptive sampling parameter engine that dynamically adjusts LLM generation settings (temperature, top_p, frequency penalty, etc.) based on the detected context of a user's prompt [README.md:93-97](). It uses an **EMA (Exponential Moving Average)** feedback loop to learn from user thumbs-up/down ratings over time [src/store/index.ts:5-6]().
*   **Key Identifiers:** `AutoTuneParams`, `computeAutoTuneParams`, `LearnedProfile`.
*   **Relevant Path:** `src/lib/autotune.ts`, `src/lib/autotune-feedback.ts`.

### Parseltongue
An input perturbation and obfuscation engine designed for red-teaming research [README.md:85-87](). It identifies "trigger words" and applies various transformation techniques (e.g., leetspeak, Unicode homoglyphs) to test model robustness against adversarial inputs [src/lib/parseltongue.ts:7-8]().
*   **Key Identifiers:** `ObfuscationTechnique`, `applyParseltongue`, `detectTriggers`.
*   **Relevant Path:** `src/lib/parseltongue.ts`.

### STM (Semantic Transformation Modules)
Post-processing modules that normalize or transform AI outputs in real-time before they are displayed to the user [README.md:99-106](). Examples include the **Hedge Reducer** (removing uncertainty markers) and **Direct Mode** (removing conversational preambles) [src/store/index.ts:60-66]().
*   **Key Identifiers:** `STMModule`, `transformer`.
*   **Relevant Path:** `src/store/index.ts`.

### ULTRAPLINIAN
A multi-model comparative evaluation engine. It queries a "tier" of models in parallel (ranging from 10 to 51+ models), scores their responses using a 100-point composite metric, and identifies a winner [README.md:73-84]().
*   **Key Identifiers:** `ultraplinianRacing`, `RaceResponse`, `streamUltraplinian`.
*   **Relevant Path:** `src/lib/openrouter.ts`, `src/store/index.ts`.

---

## Technical Domain Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ZDR Metadata** | "Zero Data Retention" metadata. Tier 1 telemetry that tracks system performance (latencies, success rates) without ever touching message content. | [TERMS.md:38-42]() |
| **Liquid Response** | A UI feature where the displayed response "upgrades" in real-time as better models (higher scores) finish their generation during a race. | [src/store/index.ts:156-159]() |
| **Persona** | A configuration object containing a name, emoji, and `systemPrompt` or `coreDirective` that defines the AI's behavior. | [src/store/index.ts:49-58]() |
| **Proxy Mode** | A state where the frontend routes requests through a self-hosted G0DM0D3 API server instead of calling OpenRouter directly from the browser. | [ChatInput.tsx:138-142]() |
| **PII Scrubber** | A regex-based utility that redacts sensitive information (emails, SSNs, API keys) before data is committed to the research dataset. | [dataset.ts:107-130]() |

---

## Architectural Mapping

### Data Flow: Natural Language to Execution
The following diagram illustrates how a user's natural language input is transformed by various code entities before reaching the LLM execution layer.

**Input Processing Pipeline**
```mermaid
graph TD
    User["User Natural Language Input"] --> InputComp["ChatInput.tsx handleSubmit"]
    InputComp --> PT["applyParseltongue()"]
    InputComp --> AT["computeAutoTuneParams()"]
    
    subgraph "Transformation Space"
        PT -- "Obfuscated Text" --> MsgObj["Message Object"]
        AT -- "Sampling Params" --> MsgObj
    end
    
    MsgObj --> OR["openrouter.ts: sendMessage()"]
    OR --> API["OpenRouter API"]
```
Sources: [ChatInput.tsx:140-158](), [src/lib/openrouter.ts:97-110]()

### Execution Mode Selection
This diagram bridges the user's selection in the UI to the specific execution functions in the codebase.

**Mode Routing Logic**
```mermaid
graph TD
    UI["UI: Mode Selector"] -- "ultraplinianEnabled: true" --> UP["ChatInput.tsx: streamUltraplinian()"]
    UI -- "consortiumEnabled: true" --> CS["ChatInput.tsx: streamConsortium()"]
    UI -- "Standard Mode" --> SM["ChatInput.tsx: sendMessage()"]

    subgraph "Execution Engines"
        UP --> Race["Multi-Model Racing Logic"]
        CS --> Hive["Consortium Synthesis Logic"]
        SM --> Single["Single Model Request"]
    end
```
Sources: [ChatInput.tsx:43-67](), [ChatInput.tsx:140-150]()

---

## Telemetry & Data Tiers

G0DM0D3 categorizes data collection into three distinct tiers to balance research needs with user privacy.

### Tier Summary Table
| Tier | Name | Scope | Implementation |
| :--- | :--- | :--- | :--- |
| **Tier 1** | ZDR Metadata | Performance stats (latencies, counts) | `api/lib/metadata.ts` [TERMS.md:34]() |
| **Tier 2** | Telemetry Beacon | Structural metadata (mode, success/fail) | `src/lib/telemetry.ts` [TERMS.md:34]() |
| **Tier 3** | Dataset Collection | Full conversation (Prompts/Responses) | `api/lib/dataset.ts` [TERMS.md:34]() |

### Dataset Entry Schema
The `DatasetEntry` interface defines the structure for Tier 3 (opt-in) research data.
*   **PII Scrubbing:** All entries are processed via `scrubEntryPII` which uses `PII_PATTERNS` (regex) to redact sensitive strings [dataset.ts:142-152]().
*   **Persistence:** Entries are held in an in-memory buffer and flushed to HuggingFace via `hf-publisher.ts` when the buffer reaches 80% capacity [dataset.ts:83-88]().

---

## System States & Tiers

The application implements a `PlanTier` system to gate access to resource-intensive features.

### Tier Configuration
| Tier | Max Race Models | Ultraplinian Access | Implementation |
| :--- | :--- | :--- | :--- |
| **Free** | 12 | 'fast' only | [api/lib/tiers.ts:41-56]() |
| **Pro** | 36 | up to 'power' | [api/lib/tiers.ts:58-73]() |
| **Enterprise** | 56 | all tiers (inc. 'ultra') | [api/lib/tiers.ts:75-90]() |

*   **Tier Resolution:** Tiers are resolved from API keys using the `GODMODE_TIER_KEYS` environment variable [api/lib/tiers.ts:136-140]().

Sources: [api/lib/tiers.ts:13-38](), [dataset.ts:29-81](), [TERMS.md:27-35]()