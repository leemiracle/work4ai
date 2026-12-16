<!-- source: DeepWiki mcp.deepwiki.com · repo ShishirPatil/gorilla · page 6 Agent Arena · fetched 2026-11-19 -->

# Agent Arena

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-arena/README.md](agent-arena/README.md)
- [agent-arena/client/.gitignore](agent-arena/client/.gitignore)
- [agent-arena/client/ThemeContext.js](agent-arena/client/ThemeContext.js)
- [agent-arena/client/package-lock.json](agent-arena/client/package-lock.json)
- [agent-arena/client/public/favicon.ico](agent-arena/client/public/favicon.ico)
- [agent-arena/client/public/light-theme.css](agent-arena/client/public/light-theme.css)
- [agent-arena/client/public/logo512.png](agent-arena/client/public/logo512.png)
- [agent-arena/client/public/manifest.json](agent-arena/client/public/manifest.json)
- [agent-arena/client/src/components/AgentDropdown.js](agent-arena/client/src/components/AgentDropdown.js)
- [agent-arena/client/src/components/CodeEditor.js](agent-arena/client/src/components/CodeEditor.js)
- [agent-arena/client/src/components/Leaderboard.js](agent-arena/client/src/components/Leaderboard.js)

</details>



**Agent Arena** is a benchmarking and evaluation platform within the Gorilla ecosystem designed for head-to-head comparisons of language model agents [agent-arena/README.md:1-4](). It provides a web-based interface where users can interact with different agents, observe their execution across various frameworks and tools, and contribute to a global leaderboard through a voting-based ELO rating system [agent-arena/README.md:3-4]().

### Platform Overview

The platform is divided into a React-based interactive frontend and an evaluation backend that processes "battle" datasets to calculate rankings [agent-arena/README.md:5-32](). 

#### Key Capabilities:
*   **Head-to-Head Comparison**: Compare two agents side-by-side on the same prompt [agent-arena/README.md:3-4]().
*   **Live Execution**: Run agent code in real-time and stream the output back to the UI [agent-arena/client/src/components/CodeEditor.js:197-229]().
*   **Multi-Domain Evaluation**: Rankings are categorized into domains such as Search Engines, Simple Math, Knowledge Bases, and Code Interpreters [agent-arena/client/src/components/Leaderboard.js:123-127]().

### System Architecture

The following diagram illustrates the relationship between the UI components and the data entities defined in the codebase.

**Agent Arena: UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Interface)"
        UI["Web Interface"]
        VOTE["User Vote"]
        LB_UI["Leaderboard View"]
    end

    subgraph "Code Entity Space (React Components)"
        App["App.js"]
        AD["AgentDropdown.js"]
        CE["CodeEditor.js"]
        LB["Leaderboard.js"]
    end

    subgraph "Backend & Data"
        API["/api/jobs/create"]
        RATINGS["agent_ratings_V0.json"]
        ELO["Agent_Arena_Elo_Rating.ipynb"]
    end

    UI --> App
    App --> AD
    App --> CE
    App --> LB
    
    CE -- "POST code & agentId" --> API
    VOTE -- "Updates" --> RATINGS
    RATINGS -- "Input to" --> ELO
    ELO -- "Calculates" --> LB_UI
```
**Sources:** [agent-arena/README.md:5-48](), [agent-arena/client/src/components/CodeEditor.js:182-195](), [agent-arena/client/src/components/AgentDropdown.js:5-16]()

### Frontend Interface
The frontend is a React application utilizing `react-bootstrap` for styling and `react-ace` for code interaction [agent-arena/client/package-lock.json:10-39](). It manages state for theme (light/dark mode) and handles complex tasks like streaming job output via `EventSource` [agent-arena/client/ThemeContext.js:7-33](), [agent-arena/client/src/components/CodeEditor.js:197-201]().

For detailed documentation on the UI components, state management, and development setup, see **[Agent Arena Frontend](#6.1)**.

### Evaluation and Leaderboard
The core of Agent Arena is its ranking system, which uses the **Bradley-Terry model** to derive ELO ratings from over 2,000 recorded agent battles [agent-arena/README.md:34-52](). The system evaluates not just the agents as a whole, but also the subcomponents:
*   **Models**: OpenAI, Anthropic, Google, Meta, etc. [agent-arena/client/src/components/Leaderboard.js:43-50]()
*   **Tools**: Google Search, Wolfram Alpha, Python REPL, etc. [agent-arena/client/src/components/Leaderboard.js:26-30]()
*   **Frameworks**: LangChain, LlamaIndex, CrewAI, etc. [agent-arena/client/src/components/Leaderboard.js:33-40]()

For details on the statistical models, dataset structure, and rating calculations, see **[Agent Arena Evaluation and ELO Ratings](#6.2)**.

### Data Flow and Rating Pipeline

The rating system bridges user interactions (votes) with mathematical models to produce the leaderboard standings.

**Rating Generation Pipeline**
```mermaid
graph LR
    subgraph "Execution & Interaction"
        Prompt["User Prompt"]
        AgentA["Agent A Output"]
        AgentB["Agent B Output"]
    end

    subgraph "Data Storage"
        V0["agent_ratings_V0.json"]
        ToolR["toolratings_V0.json"]
    end

    subgraph "Statistical Processing"
        BT["Bradley-Terry Model"]
        ELO["ELO Algorithm"]
    end

    Prompt --> AgentA
    Prompt --> AgentB
    AgentA & AgentB --> V0
    V0 --> BT
    BT --> ELO
    ToolR --> ELO
    ELO --> Leaderboard["Leaderboard Display"]
```
**Sources:** [agent-arena/README.md:34-56](), [agent-arena/client/src/components/Leaderboard.js:122-151]()

### Key Files
| File Path | Description |
|-----------|-------------|
| `agent-arena/README.md` | General overview and evaluation instructions [1-96]() |
| `agent-arena/client/src/components/` | Directory containing core UI components like `CodeEditor.js` and `Leaderboard.js` [7-79]() |
| `agent-arena/evaluation/` | Contains Jupyter notebooks and JSON datasets for ELO calculation [32-48]() |
| `agent-arena/client/ThemeContext.js` | Manages global UI theme state [1-40]() |

**Sources:** [agent-arena/README.md:1-96](), [agent-arena/client/ThemeContext.js:1-40]()

---

