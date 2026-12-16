<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ProactiveAgent · page 3 Core Components · fetched 2026-11-22 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/README.md](agent/README.md)
- [agent/README_zh.md](agent/README_zh.md)

</details>



This page provides an overview of the main components that make up the ProactiveAgent system, explaining their purposes, implementations, and how they interact with each other. For detailed instructions on installing and configuring the system, see [Getting Started](#2). For in-depth explanations of specific components, see their dedicated pages: [Proactive Agent](#3.1), [Environment Sensing](#3.2), [Action Executor](#3.3), and [User Interaction](#3.4).

## Component Overview

The ProactiveAgent system consists of four core components that work together to monitor user activities, identify potential assistance opportunities, and provide proactive suggestions.

```mermaid
graph TD
    subgraph "Core Components"
        PA["ProactiveAgent\n(agent/ragent.py)"] --> RM["RewardModel\n(eval/reward.py)"]
        PA --> ES["EnvironmentSensing\n(agent/ActionListener.py)"]
        ES --> AW["ActivityWatcher\n(monitors user activities)"]
        PA --> AT["ActionTrigger/Executor\n(agent/toast.py)"]
    end
    
    subgraph "Data Sources"
        KM["Keyboard/Mouse Events\n(pynput)"] --> ES
        CB["Chrome Browser\n(aw-watcher-web)"] --> ES
        VS["VSCode\n(aw-watcher-vscode)"] --> ES
        WB["Window Bucket\n(monitors app focus)"] --> ES
        AF["AFK Bucket\n(monitors user presence)"] --> ES
    end
    
    subgraph "User Interaction"
        AT --> TN["Toast Notifications"]
        TN --> User["User"]
        User --> KM
    end
    
    PA --- CF["Configuration\n(private.toml)"]
```

Sources: [agent/README.md:7-27](agent/README.md), [README.md:33-47]()

The diagram above shows the four main components of the ProactiveAgent system and their relationships:

1. **ProactiveAgent**: The central component that analyzes user context and determines when to offer assistance
2. **Environment Sensing**: Monitors user activities through ActivityWatcher and various data sources
3. **Reward Model**: Evaluates proposed actions to determine if they would be helpful to the user
4. **Action Executor**: Implements the execution of approved actions, primarily through toast notifications

## Environment Sensing

The Environment Sensing component is responsible for collecting and processing data about user activities and the environment. It relies heavily on ActivityWatcher, which integrates with various applications to gather relevant information.

```mermaid
graph TD
    subgraph "ActivityWatcher"
        AW["ActivityWatcher\n(Main App)"] --- WB["aw-watcher-windows\n(Window Bucket)"]
        AW --- AF["aw-watcher-afk\n(AFK Bucket)"]
        AW --- WE["aw-watcher-web\n(Web Bucket)"]
        AW --- VS["aw-watcher-vscode\n(VSCode Bucket)"]
    end
    
    subgraph "ActionListener Implementation"
        AL["ActionListener\n(agent/ActionListener.py)"]
        WB --> AL
        AF --> AL
        WE --> AL
        VS --> AL
        
        KM["Keyboard/Mouse Events\n(pynput)"] --> AL
        
        AL --> FD["Filter Data\n(Focus on Chrome/VSCode)"]
        FD --> AG["Aggregate Events"]
        AG --> CT["Create Context"]
    end
    
    CT --> PA["ProactiveAgent"]
```

Sources: [agent/README.md:11-26](), [README.md:83-91]()

The Environment Sensing component collects data from four main sources:

1. **Keyboard and Mouse Events**: Captured using the `pynput` library to track user inputs
2. **Browser Activities**: Collected through a Chrome extension that monitors tabs, HTML content, and browsing activity
3. **VSCode Activities**: Collected through a VSCode extension that tracks workspace information, coding language, and current files
4. **Window Focus**: Tracks which application the user is actively using
5. **User Presence**: Detects if the user is actively using the computer or is away from keyboard (AFK)

The data is processed by the `ActionListener` class, which filters out periods when the user is not focusing on Chrome or VSCode and aggregates the necessary information to provide context to the Proactive Agent.

## Proactive Agent

The Proactive Agent is the central component that determines when and how to assist the user. It receives context from the Environment Sensing component and uses it to decide when to offer help.

```mermaid
sequenceDiagram
    participant ES as "EnvironmentSensing\n(ActionListener)"
    participant PA as "ProactiveAgent\n(ragent.py)"
    participant RM as "RewardModel\n(reward.py)"
    participant AT as "ActionTrigger\n(toast.py)"
    
    ES->>PA: Provide context (user activities)
    PA->>PA: Analyze context
    PA->>RM: Propose action
    RM->>PA: Evaluate action (accept/reject)
    
    alt Action Approved
        PA->>AT: Execute action
        AT->>User: Display toast notification
        
        alt User Accepts
            User->>AT: Click toast content
            AT->>PA: Execute action
            PA->>User: Perform task
        else User Rejects
            User->>AT: Click dismiss button
            AT->>PA: Log rejection
        else User Ignores
            AT->>PA: Timeout notification
        end
    end
```

Sources: [agent/README.md:28-52](), [README.md:31-42](), [README.md:116-121]()

The Proactive Agent operates on a cycle determined by the `--interval` parameter (default 15 seconds), during which it:

1. Receives context from the Environment Sensing component
2. Analyzes the context to identify potential assistance opportunities
3. Proposes actions to the Reward Model for evaluation
4. Executes approved actions through the Action Trigger/Executor
5. Processes user feedback to improve future suggestions

## Action Executor

The Action Executor implements the execution of actions approved by the Proactive Agent and Reward Model. In the current implementation, this primarily involves displaying toast notifications to the user.

```mermaid
graph TD
    subgraph "ActionExecutor"
        AT["ActionTrigger\n(agent/toast.py)"]
        AT --> TN["Toast Notifications"]
        TN --> TL["Toast Library\n(plyer/win-toast)"]
        
        TN --> ACC["Accept"]
        TN --> REJ["Reject"]
        TN --> IGN["Ignore"]
        
        ACC --> EX["Execute Action"]
        REJ --> LG["Log Rejection"]
        IGN --> TI["Timeout"]
        
        EX --> FB["Process Feedback"]
        LG --> FB
        TI --> FB
    end
    
    FB --> PA["ProactiveAgent"]
```

Sources: [README.md:116-121]()

The Action Executor provides three options for user interaction:

1. **Accept**: User clicks on the toast body (Windows) or button (MacOS) to accept the proposal
2. **Reject**: User clicks on the dismiss button to reject the proposal
3. **Ignore**: User does nothing, and the toast disappears after a timeout

The feedback from these interactions is used to improve future suggestions by the Proactive Agent.

## Reward Model

The Reward Model evaluates proposed actions to determine if they would be helpful to the user in the current context. It acts as a filter to prevent unhelpful or inappropriate suggestions.

```mermaid
graph TD
    subgraph "RewardModel"
        RM["RewardModel\n(eval/reward.py)"]
        
        PA["ProactiveAgent"] --> |"Proposed Action"| RM
        CT["Context\n(from EnvironmentSensing)"] --> RM
        
        RM --> EV["Evaluate Action"]
        EV --> |"Score"| TH["Threshold Check"]
        
        TH --> |"Accept"| AP["Approve Action"]
        TH --> |"Reject"| RJ["Reject Action"]
        
        AP --> AT["ActionTrigger"]
        RJ --> PA
    end
```

Sources: [README.md:127-148]()

The Reward Model serves several important functions:

1. **Quality Control**: Ensures that suggestions are relevant and helpful
2. **False Alarm Reduction**: Prevents excessive or inappropriate notifications
3. **Feedback Integration**: Learns from user interactions to improve future evaluations

The model has been trained on annotated data and achieves a 0.918 F1 score on the test set, indicating high agreement with human judgments about when assistance is needed.

## Configuration System

The Configuration System allows users to customize the behavior of the ProactiveAgent system through a configuration file.

```mermaid
graph TD
    subgraph "Configuration"
        EC["example_config.toml"] --> |"Copy & Edit"| PT["private.toml"]
        
        PT --> |"API Keys"| LLM["LLM Configuration"]
        PT --> |"Settings"| AW["ActivityWatcher Settings"]
        PT --> |"Model"| DM["Default Model"]
        
        LLM --> PA["ProactiveAgent"]
        AW --> ES["EnvironmentSensing"]
        DM --> PA
    end
```

Sources: [agent/README.md:31-37](), [README.md:96-104]()

The configuration system involves:

1. Copying the template file `example_config.toml` to `private.toml`
2. Editing the configuration to include API keys for LLM services
3. Setting the `default_completion_model` to the desired model (recommended: `activeagent`)
4. Configuring ActivityWatcher settings

## Data Flow

The following diagram illustrates how data flows through the ProactiveAgent system:

```mermaid
flowchart LR
    subgraph "Data Collection"
        KE["Keyboard Events\n(pynput)"] --> ES["EnvironmentSensing\n(ActionListener)"]
        ME["Mouse Events\n(pynput)"] --> ES
        CB["Chrome Activity\n(aw-watcher-web)"] --> ES
        VS["VSCode Activity\n(aw-watcher-vscode)"] --> ES
        AK["AFK Status\n(aw-watcher-afk)"] --> ES
        WF["Window Focus\n(aw-watcher-windows)"] --> ES
    end
    
    subgraph "Processing"
        ES --> |"Context"| PA["ProactiveAgent\n(ragent.py)"]
        PA --> |"Proposed Action"| RM["RewardModel\n(reward.py)"]
        RM --> |"Evaluation"| PA
    end
    
    subgraph "Execution"
        PA --> |"Approved Action"| EX["Executor\n(toast.py)"]
        EX --> |"Toast Notification"| UI["User Interface"]
        UI --> |"User Feedback"| PA
    end
```

Sources: [agent/README.md:11-26](), [README.md:116-121]()

The data flow in the ProactiveAgent system can be summarized as follows:

1. Various data sources provide information about user activities and environment
2. The Environment Sensing component processes this data to create context
3. The Proactive Agent analyzes the context and proposes actions
4. The Reward Model evaluates the proposed actions
5. Approved actions are executed through the Action Executor
6. User feedback is collected and used to improve future suggestions

---

