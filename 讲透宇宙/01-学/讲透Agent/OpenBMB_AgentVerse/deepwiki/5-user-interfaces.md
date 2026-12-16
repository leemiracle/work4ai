<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/AgentVerse · page 5 User Interfaces · fetched 2026-11-13 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README_simulation_cases.md](README_simulation_cases.md)
- [README_tasksolving_cases.md](README_tasksolving_cases.md)
- [agentverse/agents/simulation_agent/conversation.py](agentverse/agents/simulation_agent/conversation.py)
- [agentverse/agentverse.py](agentverse/agentverse.py)
- [agentverse/demo.py](agentverse/demo.py)
- [agentverse/gui.py](agentverse/gui.py)
- [agentverse/tasks/simulation/sde_team/readme.md](agentverse/tasks/simulation/sde_team/readme.md)
- [imgs/db_diag/-1.png](imgs/db_diag/-1.png)
- [imgs/db_diag/speaking.png](imgs/db_diag/speaking.png)
- [imgs/sde/1.png](imgs/sde/1.png)
- [imgs/sde/2.png](imgs/sde/2.png)
- [imgs/sde/speaking.png](imgs/sde/speaking.png)
- [requirements_local.txt](requirements_local.txt)
- [setup.py](setup.py)

</details>



This page provides documentation on the different user interfaces available for interacting with AgentVerse. We'll cover both the Command Line Interface (CLI) and the Graphical User Interface (GUI) options, explaining how to use them for running simulations and task-solving scenarios.

For implementation details of specific simulations, see [Built-in Simulations](#4.2).
For information about the task-solving framework, see [Task-Solving Architecture](#3.1).

## Command Line Interface

AgentVerse provides several command-line tools for running simulations and task-solving scenarios. These commands are registered as entry points when you install the AgentVerse package.

### Available Commands

| Command | Purpose |
|---------|---------|
| `agentverse-simulation` | Run simulation scenarios from the command line |
| `agentverse-tasksolving` | Run task-solving scenarios from the command line |
| `agentverse-simulation-gui` | Launch the graphical interface for simulations |
| `agentverse-benchmark` | Run benchmark tests for AgentVerse |

These commands are defined in the package's entry points:

Sources: [setup.py:49-54]()

### Command Usage

#### Simulation CLI

The simulation CLI allows you to run multi-agent simulations defined in the tasks directory:

```bash
agentverse-simulation --task simulation/[task_name]
```

Where `[task_name]` is one of the available simulation scenarios such as:
- `nlp_classroom_9players`
- `prisoner_dilemma`
- `sde_team/sde_team_2players`
- `db_diag`

#### Task-Solving CLI

The task-solving CLI allows you to run collaborative problem-solving scenarios with multiple agents:

```bash
agentverse-tasksolving --task tasksolving/[task_name]
```

Where `[task_name]` is one of the available task-solving scenarios such as:
- `brainstorming`

#### Simulation GUI

The simulation GUI command launches a graphical interface for running and visualizing simulations:

```bash
agentverse-simulation-gui --task simulation/[task_name]
```

Sources: [setup.py:49-54]()

## Graphical User Interface

AgentVerse provides a graphical user interface built with the Gradio framework, which allows for interactive visualization of agent simulations and collaborative task-solving.

### GUI Architecture Diagram

```mermaid
graph TD
    User["User"]
    GUIClass["GUI Class"]
    ChatbotMode["Chatbot Mode for Task-Solving"]
    SimulationMode["Simulation Mode with Visualization"]
    GradioFramework["Gradio Framework"]
    BackendInterface["Backend Interface\n(Simulation/TaskSolving)"]
    AgentVerseCore["AgentVerse Core"]
    
    User --> GUIClass
    GUIClass --> ChatbotMode
    GUIClass --> SimulationMode
    ChatbotMode --> GradioFramework
    SimulationMode --> GradioFramework
    ChatbotMode --> BackendInterface
    SimulationMode --> BackendInterface
    BackendInterface --> AgentVerseCore
    GradioFramework --> User
```

Sources: [agentverse/gui.py:31-45](), [agentverse/gui.py:425-562]()

### GUI Implementation

The GUI is implemented through the `GUI` class, which manages:

1. **Backend Integration**: Connects to either the `Simulation` or `TaskSolving` backend
2. **State Management**: Tracks messages, turns remaining, and agent states
3. **Visualization**: Renders images representing the environment and agent interactions
4. **User Input Handling**: Processes user inputs and forwards them to the backend

The GUI initializes with a specific task:

```python
class GUI:
    def __init__(self, task: str, tasks_dir: str, ui_kwargs: Dict[str, str]):
        self.task = task
        # Initialize appropriate backend
        if task == "tasksolving/brainstorming":
            self.backend = TaskSolving.from_task(task, tasks_dir)
        else:
            self.backend = Simulation.from_task(task, tasks_dir)
```

Sources: [agentverse/gui.py:31-58]()

### GUI Modes

The GUI supports two primary modes of operation:

1. **Chatbot Mode**: Used for task-solving scenarios like brainstorming, presenting a simple chat interface where users can interact with multiple agents.

2. **Simulation Mode**: Used for visualization-heavy simulations like the NLP classroom, prisoner's dilemma, and software development scenarios. This mode displays images representing the environment and agents, along with text output showing agent conversations.

#### Mode Selection Logic

```mermaid
flowchart TD
    Start["Launch GUI"] --> TaskCheck{"Task Type?"}
    TaskCheck -->|"tasksolving/brainstorming"| ChatbotMode["Initialize Chatbot Interface"]
    TaskCheck -->|"Other tasks"| SimulationMode["Initialize Simulation Interface\nwith visualization"]
    ChatbotMode --> GradioBlocks["Create Gradio Blocks UI"]
    SimulationMode --> GradioBlocks
    GradioBlocks --> Launch["Launch UI Server"]
```

Sources: [agentverse/gui.py:425-564]()

### GUI-Backend Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant GUI as "GUI (agentverse/gui.py)"
    participant Backend as "AgentVerse Backend"
    
    User->>GUI: Launch simulation/task
    GUI->>Backend: Initialize Backend (Backend.from_task())
    Backend->>GUI: Return agent configuration
    
    User->>GUI: Click "Next" button
    GUI->>Backend: Request next step (Backend.next())
    Backend->>GUI: Return messages
    GUI->>GUI: Format messages & generate image
    GUI->>User: Update visualization
    
    opt User Input Enabled
        User->>GUI: Submit message
        GUI->>Backend: Forward user message (Backend.submit())
        Backend->>GUI: Return updated state
        GUI->>User: Update visualization
    end
    
    opt Autoplay Enabled
        GUI->>Backend: Automatic step requests
        Backend->>GUI: Stream of responses
        GUI->>User: Continuous updates
    end
```

Sources: [agentverse/gui.py:308-329](), [agentverse/gui.py:415-423](), [agentverse/gui.py:82-108]()

### Simulation Visualization

For simulation mode, the GUI visualizes the environment and agents using predefined images. Different simulations have different visualization styles:

- **NLP Classroom**: Shows a classroom with professor and students
- **Prisoner Dilemma**: Shows prisoners and police officers
- **SDE Team**: Shows software development team members
- **Database Diagnosis**: Shows database administrators

The visualization system uses OpenCV to manipulate images based on agent states and messages:

```python
def gen_img(self, data: List[Dict]):
    # Create appropriate background based on simulation type
    if self.task == "simulation/prisoner_dilemma":
        background = cv2.imread(f"{IMG_PATH}/prison/case_1.png")
    elif self.task == "simulation/db_diag":
        background = cv2.imread(f"{IMG_PATH}/db_diag/background.png")
    # ...
    
    # Add indicators for speaking agents
    for agent in agents_with_messages:
        img = cv2.imread(f"{IMG_PATH}/speaking.png", cv2.IMREAD_UNCHANGED)
        cover_img(background, img, (agent_position))
```

Sources: [agentverse/gui.py:194-273]()

### Available Simulations with GUI Support

| Simulation | Description | Launch Command |
|------------|-------------|----------------|
| NLP Classroom | Interactive classroom with professor and students | `agentverse-simulation-gui --task simulation/nlp_classroom_9players` |
| Prisoner Dilemma | Classical game theory scenario | `agentverse-simulation-gui --task simulation/prisoner_dilemma` |
| Software Design | Software development team collaboration | `agentverse-simulation-gui --task simulation/sde_team/sde_team_2players` |
| Database Administrator | Database diagnosis scenario | `agentverse-simulation-gui --task simulation/db_diag` |

Sources: [README_simulation_cases.md:10-47]()

### Example: Running the SDE Team Simulation

The Software Design Environment (SDE) simulation provides a collaborative coding environment with multiple agents:

```bash
agentverse-simulation-gui --task simulation/sde_team/sde_team_2players
```

This launches a simulation with:
- Code Writer: Implements code based on provided requirements
- Code Tester: Tests the code against unit tests
- Code Reviewer: Provides feedback on the implementation

The GUI visualizes the interaction between these agents and shows their messages in a conversation format.

Sources: [README_simulation_cases.md:29-37](), [agentverse/tasks/simulation/sde_team/readme.md:22-41]()

## UI Configuration and Customization

### GUI Configuration Parameters

When launching the GUI, you can customize its behavior using various parameters:

```python
gui = GUI(
    task="simulation/my_task", 
    tasks_dir="path/to/tasks", 
    ui_kwargs={
        "server_name": "0.0.0.0",
        "server_port": 7860,
        "share": True
    }
)
gui.launch()
```

These parameters are passed to Gradio's `launch()` method:

```python
demo.queue(concurrency_count=5, max_size=20).launch(**self.ui_kwargs)
```

Sources: [agentverse/gui.py:564]()

### UI Controls

The simulation mode GUI provides several controls:

- **Reset**: Resets the simulation to its initial state
- **Next**: Advances the simulation by one step
- **Start Autoplay**: Automatically advances the simulation
- **Stop Autoplay**: Stops the automatic advancement
- **Submit** (for interactive simulations): Allows user input

```python
reset_btn = gr.Button("Reset")
next_btn = gr.Button("Next", interactive=False)
stop_autoplay_btn = gr.Button("Stop Autoplay", interactive=False)
start_autoplay_btn = gr.Button("Start Autoplay", interactive=False)
```

Sources: [agentverse/gui.py:448-456]()

## Local Development and Requirements

AgentVerse UI components require the following key dependencies:

- **Gradio**: For creating the web-based GUI
- **OpenCV**: For image manipulation in visualizations
- **Optional Model Workers**: For running local language models

The package provides optional requirements for running local language models:

```
fschat[model_worker,webui]==0.2.30
```

Sources: [requirements_local.txt:1]()

---

