<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/ml-intern · page 4 CLI Interface · fetched 2026-11-19 -->

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/main.py](agent/main.py)

</details>



The `ml-intern` command-line interface provides a high-fidelity terminal environment for interacting with the ML agent. It is designed to mirror the capabilities of the web interface while leveraging terminal-specific visual systems for real-time feedback, system monitoring, and aesthetic "hacker-style" UI elements.

### Interaction Modes

The CLI supports two primary modes of operation defined in `agent/main.py` [agent/main.py:1-7]():

1.  **Interactive Mode**: A persistent chat session using `prompt_toolkit` for rich input, history, and slash commands. It features a warm gold palette and CRT-style animations [agent/main.py:5-5]().
2.  **Headless Mode**: A single-shot execution mode where a query is passed as a command-line argument, allowing for scriptable agent interactions [agent/main.py:6-7]().

The interface utilizes a producer-consumer pattern where user inputs are converted into `Submission` objects [agent/main.py:223-228]() and placed in a `submission_queue`. The `submission_loop` [agent/main.py:27-27]() processes these while an `event_queue` streams updates back to the UI.

For details on entrypoints, queues, and slash commands, see **[CLI Entrypoints and Interaction Modes](#4.1)**.

### Visual System and Terminal Display

The CLI features a sophisticated rendering pipeline powered by the `rich` library [agent/utils/terminal_display.py:8-12](). This system includes:

*   **CRT Boot Sequence**: An aesthetic initialization routine including a particle-based logo animation (`run_particle_logo`) and a simulated hardware boot sequence [agent/utils/terminal_display.py:96-129]().
*   **Live Dashboards**: The `SubAgentDisplayManager` class provides a real-time, live-updating region that tracks sub-agent progress, tool usage, token counts, and execution time [agent/utils/terminal_display.py:191-231]().
*   **Typewriter Rendering**: Tool names and Markdown responses are rendered with a typewriter effect to simulate streaming LLM output and terminal telemetry [agent/utils/terminal_display.py:166-180]().
*   **Thinking Shimmer**: An animated ANSI-based shimmer effect (`_ThinkingShimmer`) that sweeps a bright gradient across the text while the agent is generating [agent/main.py:243-251]().

For details on the rendering pipeline and visual components, see **[Terminal Display and Visual System](#4.2)**.

### System Flow: Input to Execution

The following diagram illustrates how a CLI command moves from the terminal prompt into the core agent logic and back to the display.

**CLI Request Flow**
```mermaid
graph TD
    User["User Terminal"] -- "Text Input / Slash Command" --> PromptSession["prompt_toolkit.PromptSession"]
    PromptSession -- "Submission" --> SubQueue["submission_queue (asyncio.Queue)"]
    
    subgraph "agent/main.py"
        MainLoop["submission_loop()"]
        Dispatcher["process_submission()"]
    end
    
    SubQueue --> MainLoop
    MainLoop --> Dispatcher
    Dispatcher -- "OpType.CHAT" --> AgentLoop["agent.core.agent_loop.Handlers.run_agent"]
    
    subgraph "agent/utils/terminal_display.py"
        UI["Terminal Display System"]
    end
    
    AgentLoop -- "Event (Stream/Tool/Error)" --> EventQueue["event_queue (asyncio.Queue)"]
    EventQueue --> UI
    UI -- "Rich Rendering" --> User
```
Sources: [agent/main.py:27-33](), [agent/main.py:223-228](), [agent/utils/terminal_display.py:83-90]()

### CLI Entity Mapping

This diagram maps high-level CLI concepts to their specific code implementations and data structures.

**CLI Component Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Input["User Commands"]
        Visuals["Visual Feedback"]
        Auth["Authentication"]
    end

    subgraph "Code_Entity_Space"
        Input --> Slash["Slash Commands (/undo, /model, /yolo)"]
        Slash --> Main["agent/main.py"]
        
        Visuals --> Display["SubAgentDisplayManager"]
        Visuals --> Shimmer["_ThinkingShimmer"]
        Display --> TermUtils["agent/utils/terminal_display.py"]
        Shimmer --> Main
        
        Auth --> TokenFlow["_prompt_and_save_hf_token"]
        TokenFlow --> HFHub["huggingface_hub.login"]
    end
```
Sources: [agent/main.py:170-211](), [agent/main.py:243-251](), [agent/utils/terminal_display.py:191-200]()

### Key Components

| Component | File | Responsibility |
| :--- | :--- | :--- |
| `submission_loop` | `agent/main.py` | Orchestrates the lifecycle of a user request from input to completion via the dispatcher [agent/main.py:27-27](). |
| `SubAgentDisplayManager` | `agent/utils/terminal_display.py` | Manages multiple concurrent sub-agent displays with rolling tool-call logs [agent/utils/terminal_display.py:191-203](). |
| `_ThinkingShimmer` | `agent/main.py` | Animated shiny/shimmer thinking indicator that uses warm gold highlights [agent/main.py:243-251](). |
| `print_banner` | `agent/utils/terminal_display.py` | Triggers the particle logo and CRT boot sequence with system info [agent/utils/terminal_display.py:96-106](). |
| `print_tool_call` | `agent/utils/terminal_display.py` | CRT-style typewriter output for tool names and arguments [agent/utils/terminal_display.py:166-179](). |
| `CLI_CONFIG_PATH` | `agent/main.py` | Path to the default CLI configuration file [agent/main.py:61-61](). |

Sources: [agent/main.py:61-61](), [agent/main.py:243-251](), [agent/utils/terminal_display.py:96-106](), [agent/utils/terminal_display.py:166-179](), [agent/utils/terminal_display.py:191-203]()

---

