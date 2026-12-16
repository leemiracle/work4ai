<!-- source: DeepWiki mcp.deepwiki.com · repo OS-Copilot/OS-Copilot · page 5 Variants & Extensions · fetched 2026-11-16 -->

# Variants & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides an overview of alternative implementations and extensions of the core OS-Copilot system. It describes the lightweight version of FRIDAY (Light FRIDAY) and the vision-enabled extension (FRIDAY Vision) that extends the core functionality of OS-Copilot. For information about the core FRIDAY agent, see [FRIDAY Agent](#2.1).

## Overview of Variants

The OS-Copilot framework supports different variants that address specific use cases and requirements. These variants offer different trade-offs in terms of capabilities, performance, and resource requirements.

```mermaid
graph TD
    subgraph "OS-Copilot Variants"
        CoreFriday["FRIDAY Agent"]
        LightFriday["Light FRIDAY"]
        FridayVision["FRIDAY Vision"]
        
        CoreFriday --> LightFriday
        LightFriday --> FridayVision
    end
    
    subgraph "Core Components"
        CoreFriday --> Planner["FridayPlanner"]
        CoreFriday --> Executor["FridayExecutor"]
        CoreFriday --> Tools["Tool Repository"]
        CoreFriday --> Retriever["FridayRetriever"]
    end
    
    subgraph "Variant Features"
        LightFriday --> SimplifiedPlanning["Simplified Planning"]
        LightFriday --> DirectExecution["Direct Execution"]
        
        FridayVision --> VisualPerception["Visual Perception"]
        FridayVision --> ScreenInteraction["Screen Interaction"]
    end
```

Sources: [README.md:36-37](), [docs/release.md:5-6]()

## Light FRIDAY

Light FRIDAY is a lightweight implementation of the FRIDAY agent, designed to provide a faster and simpler experience with reduced computational overhead.

### Architecture and Components

Light FRIDAY uses a simplified architecture compared to the full FRIDAY agent, focusing on direct execution rather than the multi-stage planning and execution pipeline.

```mermaid
graph TD
    subgraph "Light FRIDAY Architecture"
        User["User"] --> LightFridayAgent["LightFridayAgent"]
        
        LightFridayAgent --> LLM["Language Model"]
        LightFridayAgent --> DirectToolExecutor["DirectToolExecutor"]
        
        DirectToolExecutor --> ENV["Environment System"]
        DirectToolExecutor --> ToolRepo["Tool Repository"]
        
        ENV --> PythonEnv["Python/Jupyter Env"]
        ENV --> ShellEnv["Shell Env"]
        ENV --> AppleScriptEnv["AppleScript Env"]
    end
    
    subgraph "Key Differences"
        SimplifiedPlanning["Simplified Planning"] --- LightFridayAgent
        ReducedOverhead["Reduced Computational Overhead"] --- LightFridayAgent
        FasterResponse["Faster Response Times"] --- LightFridayAgent
        DirectExecution["Direct Tool Execution"] --- DirectToolExecutor
    end
```

Sources: [docs/release.md:5-6]()

### Key Features and Advantages

Light FRIDAY offers several advantages over the full FRIDAY agent:

| Feature | Description |
|---------|-------------|
| Simplified Planning | Uses a more direct approach to planning without complex task decomposition |
| Reduced Computational Overhead | Lower memory footprint and computational requirements |
| Faster Response Times | Quicker responses for straightforward tasks |
| Tool Compatibility | Compatible with the same tool repository as the full FRIDAY agent |

### Limitations

Light FRIDAY has some limitations compared to the full FRIDAY agent:

| Limitation | Description |
|------------|-------------|
| Less Complex Task Handling | May struggle with highly complex, multi-step tasks |
| Reduced Self-Learning | Limited self-improvement capabilities compared to full FRIDAY |
| Simpler Planning | Less sophisticated planning for multi-step task decomposition |

### Usage Scenarios

Light FRIDAY is particularly well-suited for:

- Quick, straightforward automation tasks
- Systems with limited computational resources
- Scenarios where response time is prioritized over complex task handling
- Integration into other systems as a component

Sources: [docs/release.md:5-6]()

## FRIDAY Vision

FRIDAY Vision is an extension of Light FRIDAY that adds visual perception capabilities, allowing the agent to interact with graphical user interfaces and process visual information.

### Architecture and Components

```mermaid
graph TD
    subgraph "FRIDAY Vision Architecture"
        User["User"] --> FridayVision["FridayVision"]
        
        FridayVision --> LightFRIDAY["LightFRIDAY"]
        FridayVision --> VisualProcessor["VisualProcessor"]
        
        VisualProcessor --> ScreenCapture["ScreenCapture"]
        VisualProcessor --> ImageAnalysis["ImageAnalysis"]
        VisualProcessor --> ObjectRecognition["ObjectRecognition"]
        
        FridayVision --> GraphicalInteraction["GraphicalInteraction"]
        GraphicalInteraction --> MouseControl["MouseControl"]
        GraphicalInteraction --> KeyboardEmulation["KeyboardEmulation"]
        GraphicalInteraction --> UIElementDetection["UIElementDetection"]
    end
    
    subgraph "Integration with Core"
        LightFRIDAY --> LLM["Language Model"]
        LightFRIDAY --> ToolRepo["Tool Repository"]
        FridayVision --> VisionSpecificTools["Vision-Specific Tools"]
    end
```

Sources: [README.md:36-37]()

### Key Features and Capabilities

FRIDAY Vision extends the capabilities of Light FRIDAY with visual perception and interaction:

| Feature | Description |
|---------|-------------|
| Screen Capture | Ability to capture screenshots for analysis |
| Image Analysis | Processing and understanding visual content |
| Object Recognition | Identifying UI elements and objects in screenshots |
| Mouse and Keyboard Control | Direct interaction with graphical interfaces |
| UI Element Detection | Identifying buttons, fields, and other interactive elements |

### Example Use Cases

FRIDAY Vision is designed for tasks that require interaction with visual interfaces:

- Automating GUI-based applications
- Processing visual information from the screen
- Performing actions based on what's displayed on screen
- Testing graphical interfaces

### Current Development Status

As noted in the README, FRIDAY Vision is still under active development. The current implementation is functional but expected to become more stable in future releases.

| Status | Description |
|--------|-------------|
| Availability | Available in the [examples/friday_vision](https://github.com/OS-Copilot/OS-Copilot/tree/main/examples/friday_vision) directory |
| Development Stage | Under active development |
| Stability | Improving with each release |

Sources: [README.md:36-37]()

## Comparison of Variants

The following table summarizes the key differences between the core FRIDAY agent and its variants:

| Feature | Core FRIDAY | Light FRIDAY | FRIDAY Vision |
|---------|-------------|--------------|---------------|
| Task Complexity | Complex, multi-step | Simpler, direct | Visual + direct |
| Planning System | Full planning | Simplified | Simplified + visual |
| Self-Learning | Extensive | Limited | Limited |
| Resource Usage | Higher | Lower | Medium |
| Visual Capabilities | No | No | Yes |
| GUI Interaction | Limited | Limited | Extensive |
| Development Status | Stable | Stable | Under development |

## Integration Between Variants

The different variants of FRIDAY are designed to be complementary rather than completely separate implementations. Light FRIDAY serves as the foundation for FRIDAY Vision, and both can leverage the same tool repository as the core FRIDAY agent.

```mermaid
graph TD
    subgraph "Integration Architecture"
        CoreFRIDAY["Core FRIDAY Agent"] --> ToolRepo["Shared Tool Repository"]
        LightFRIDAY["Light FRIDAY"] --> ToolRepo
        FridayVision["FRIDAY Vision"] --> ToolRepo
        
        CoreFRIDAY --- CoreComponents["Core Components"]
        CoreComponents --> Planner["Planner"]
        CoreComponents --> Executor["Executor"]
        CoreComponents --> Retriever["Retriever"]
        
        LightFRIDAY --- LightComponents["Light Components"]
        LightComponents --> DirectExecutor["Direct Executor"]
        
        FridayVision --- VisionComponents["Vision Components"]
        VisionComponents --> VisualPerception["Visual Perception"]
        VisionComponents --> GraphicalInteraction["Graphical Interaction"]
    end
```

Sources: [README.md:36-37](), [docs/release.md:5-6]()

## Future Directions

Based on the roadmap and release information, the OS-Copilot team is actively working on enhancing the variants and extensions of the system. Future developments may include:

- More stable releases of FRIDAY Vision
- Enhanced integration between the different variants
- Further optimizations for Light FRIDAY
- Additional specialized variants for specific domains or use cases

Sources: [docs/roadmap.md](), [docs/release.md]()

---

