<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ProactiveAgent · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



This document provides a comprehensive introduction to the ProactiveAgent system, its architecture, and key components. ProactiveAgent is a system designed to anticipate user requirements and proactively offer assistance without explicit requests from users. For specific setup instructions, see [Getting Started](#2), and for detailed development guidance, see [Development Guide](#6).

## Purpose and Scope

ProactiveAgent is designed to:

- Monitor user activities in real-time through environment sensing
- Detect potential opportunities to provide assistance 
- Offer relevant suggestions via toast notifications
- Learn from user feedback to improve future suggestions

The system currently focuses on three primary domains: coding, writing, and daily life activities, with the goal of providing timely, contextual assistance to enhance user productivity.

Sources: [README.md:26-26](), [README.md:42-46]()

## System Architecture

### Core Components

The ProactiveAgent system consists of several interconnected components that work together to provide proactive assistance to users.

```mermaid
graph TD
    subgraph "Core System"
        PA["ProactiveAgent"] --> RM["RewardModel"]
        PA --> ES["EnvironmentSensing"]
        ES --> AW["ActivityWatcher"]
        PA --> AT["ActionTrigger/Executor"]
    end
    
    subgraph "Training Components"
        GYM["EnvironmentGym"] --> PA
        PB["ProactiveBench"] --> RM
    end
    
    subgraph "User Interface"
        AT --> TN["ToastNotification"]
        TN --> User["User"]
        User --> ES
    end
    
    PA <--> Config["Configuration System"]
```

The diagram shows the primary components of the system:

1. **ProactiveAgent**: The central decision-making component that proposes actions based on the user's context
2. **EnvironmentSensing**: Monitors user activities and collects contextual information
3. **ActivityWatcher**: The tool used to track user interactions with applications
4. **ActionTrigger/Executor**: Executes the actions proposed by the ProactiveAgent
5. **RewardModel**: Evaluates the quality and appropriateness of the agent's proposed actions
6. **ToastNotification**: The user interface element for displaying suggestions to the user

Sources: [README.md:35-38](), [README.md:42-46]()

### Data Flow

The following diagram illustrates how data flows through the ProactiveAgent system:

```mermaid
flowchart LR
    subgraph "Data Collection"
        AW["ActivityWatcher"] --> |"User Activity Data"| ES["EnvironmentSensing"]
        KB["Keyboard Events"] --> ES
        MS["Mouse Events"] --> ES
        FS["File System Events"] --> ES
    end
    
    subgraph "Processing"
        ES --> |"Context"| PA["ProactiveAgent"]
        PA --> |"Proposed Action"| RM["RewardModel"]
        RM --> |"Evaluation"| PA
    end
    
    subgraph "Execution"
        PA --> |"Approved Action"| EX["Executor"]
        EX --> |"Toast Notification"| UI["User Interface"]
        UI --> |"User Feedback"| PA
    end
```

The data flow illustrates how:
1. User activities are captured through ActivityWatcher and various event sources
2. The EnvironmentSensing component processes these inputs to build context
3. The ProactiveAgent uses this context to propose actions
4. The RewardModel evaluates these actions
5. Approved actions are executed and presented to the user
6. User feedback is collected to improve future suggestions

Sources: [README.md:42-46](), [README.md:117-120]()

## User Interaction Model

The ProactiveAgent interacts with users through toast notifications, which present suggestions based on the current context. Users can respond to these suggestions in three ways:

```mermaid
sequenceDiagram
    participant User
    participant ES as "EnvironmentSensing"
    participant PA as "ProactiveAgent"
    participant RM as "RewardModel"
    participant TN as "ToastNotification"
    
    User->>ES: User Activity (keyboard, mouse, apps)
    ES->>PA: Context and Events
    PA->>RM: Proposed Action
    RM->>PA: Evaluation (Accept/Reject)
    
    alt Action Approved
        PA->>TN: Display Toast with Suggestion
        
        alt User Accepts
            User->>TN: Click Toast Content
            TN->>PA: Execute Action
            PA->>User: Perform Task
        else User Rejects
            User->>TN: Click Dismiss Button
            TN->>PA: Log Rejection
            PA->>PA: Learn from Feedback
        else User Ignores
            Note over User,TN: No interaction
            TN->>PA: Timeout
            PA->>PA: Reduce suggestion frequency
        end
    end
    
    loop Continuous Monitoring
        User->>ES: Ongoing Activity
        ES->>PA: Updated Context
    end
```

The user interaction flow shows:
1. The agent continuously monitors user activity through EnvironmentSensing
2. When opportunities for assistance are identified, suggestions are presented as toast notifications
3. Users can accept, reject, or ignore these suggestions
4. The system learns from this feedback to improve future suggestions

Sources: [README.md:117-120]()

## Configuration and Deployment

The ProactiveAgent system requires configuration before use, primarily through a configuration file that specifies API keys and other settings.

```mermaid
graph TD
    subgraph "Configuration"
        EC["example_config.toml"] --> |"Copy & Edit"| PT["private.toml"]
        PT --> |"API Keys & Settings"| CL["CodeLinker"]
        PT --> |"Default Model"| PA["ProactiveAgent"]
    end
    
    subgraph "Deployment"
        AW["ActivityWatcher"] --> |"Install"| PC["PC Environment"]
        BE["Browser Extension"] --> AW
        VSE["VSCode Extension"] --> AW
        PA --> |"Monitor"| AW
    end
    
    subgraph "Runtime"
        PA --> |"Execute"| TS["Tool Server"]
        TS --> |"search"| WB["Web Browser"]
        TS --> |"read"| FS["File System"]
        TS --> |"Notification"| TN["Toast Notification"]
    end
```

The configuration and deployment diagram shows:
1. The system is configured through the `private.toml` file
2. ActivityWatcher must be installed with browser and VSCode extensions
3. At runtime, the ProactiveAgent uses various tools to perform actions and present notifications to the user

Sources: [README.md:96-105](), [README.md:82-91]()

## Training and Evaluation

The ProactiveAgent system includes components for training and evaluating the agent's performance:

```mermaid
graph TD
    subgraph "Data Generation"
        ES["EnvironmentSensing"] --> |"Raw Data"| AP["Annotation Platform"]
        AP --> |"Annotated Data"| TRD["Training Data"]
        AP --> |"Test Data"| PB["ProactiveBench"]
    end
    
    subgraph "Training"
        TRD --> RMT["RewardModel Training"]
        RMT --> RM["RewardModel"]
        TRD --> GYM["EnvironmentGym"]
        GYM --> |"Simulated Environments"| PAT["ProactiveAgent Training"]
        PAT --> PA["ProactiveAgent"]
    end
    
    subgraph "Evaluation"
        PB --> |"Test Cases"| RME["RewardModel Evaluation"]
        PA --> |"Responses"| RME
        RM --> |"Scoring"| RME
        RME --> |"Metrics"| EVAL["Performance Metrics"]
    end
```

The training and evaluation pipeline illustrates:
1. Data collection and annotation process
2. Training of the RewardModel and ProactiveAgent
3. Evaluation of the agent's performance using the ProactiveBench test set

Sources: [README.md:124-147](), [README.md:62-65]()

## Evaluation Metrics

The ProactiveAgent system uses several metrics to evaluate performance:

| Metric | Description |
|--------|-------------|
| Missed-Needed (MN) | Scenarios where user needs help but agent does not provide it |
| Non-Response (NR) | Scenarios where user does not need help and agent does not provide it |
| Correct-Detection (CD) | Scenarios where user needs help and agent provides it |
| False-Alarm (FA) | Scenarios where user does not need help but agent provides it |
| Accuracy | Overall correctness of agent decisions |
| Precision | Proportion of true positives among all positive predictions |
| Recall | Proportion of true positives identified among all actual positives |
| F1-Score | Harmonic mean of precision and recall |

The current RewardModel achieves an F1 score of 0.918 on the test set, demonstrating high agreement with human annotators.

Sources: [README.md:127-147]()

## Dataset

The ProactiveAgent system is trained and evaluated on a dataset consisting of various scenarios in coding, writing, and daily life domains:

| Domain | Instances | Events |
|--------|-----------|--------|
| Coding | 46 | 2275 |
| Writing | 46 | 2354 |
| Daily Life | 44 | 2161 |
| **Total** | **136** | **6790** |

The dataset is collected using ActivityWatcher to track user activities across different scenarios, and is annotated to create training and evaluation data.

Sources: [README.md:58-61](), [README.md:62-65]()

## Conclusion

The ProactiveAgent system represents an innovative approach to proactive assistance, leveraging environment sensing, machine learning, and user feedback to provide contextual suggestions without explicit user requests. The system's modular architecture allows for continuous improvement and extension to new domains and use cases.

For more detailed information about specific components, please refer to the following pages:
- [Proactive Agent](#3.1)
- [Environment Sensing](#3.2)
- [Action Executor](#3.3)
- [Reward Model](#4.2)

---

