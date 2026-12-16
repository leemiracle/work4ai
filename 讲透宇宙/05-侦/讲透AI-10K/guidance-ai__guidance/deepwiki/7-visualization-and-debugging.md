<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 7 Visualization and Debugging · fetched 2026-11-19 -->

# Visualization and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/graphpaper-inline/src/App.svelte](client/graphpaper-inline/src/App.svelte)
- [client/graphpaper-inline/src/TokenGrid.svelte](client/graphpaper-inline/src/TokenGrid.svelte)
- [client/graphpaper-inline/src/stitch.ts](client/graphpaper-inline/src/stitch.ts)
- [guidance/resources/graphpaper-inline.html](guidance/resources/graphpaper-inline.html)
- [guidance/trace/_trace.py](guidance/trace/_trace.py)
- [guidance/visual/__init__.py](guidance/visual/__init__.py)
- [guidance/visual/_renderer.py](guidance/visual/_renderer.py)

</details>



This document covers the visualization and debugging system in guidance, which provides real-time interactive visualization of guidance program execution primarily within Jupyter notebooks. The system renders token-by-token generation, displays metrics, supports multimodal content, and offers debugging capabilities through interactive tooltips and trace inspection.

For information about the core execution flow that generates the data being visualized, see [Execution Flow](#2.2). For details about model backends that provide the underlying token generation, see [Model Backends](#3).

## System Architecture

The visualization system bridges Python execution in the Jupyter kernel with a JavaScript frontend running in the browser. It uses a message-passing architecture to stream real-time updates during guidance program execution.

### Overall Architecture

```mermaid
graph TB
    subgraph "Python Kernel"
        TH["TraceHandler"]
        AR["AutoRenderer"]
        JWR["JupyterWidgetRenderer"]
        SW["StitchWidget"]
    end
    
    subgraph "Message Layer"
        SQ["send_queue"]
        RQ["recv_queue"]
        EX["Exchange"]
    end
    
    subgraph "Browser Frontend"
        IH["graphpaper-inline.html"]
        AS["App.svelte"]
        TG["TokenGrid.svelte"]
        CA["CustomAudio.svelte"]
    end
    
    TH --> AR
    AR --> JWR
    JWR --> SW
    JWR --> SQ
    JWR <-- RQ
    SQ --> EX
    RQ <-- EX
    EX <--> IH
    IH --> AS
    AS --> TG
    AS --> CA
```

Sources: [guidance/visual/_renderer.py:206-550](), [client/graphpaper-inline/src/App.svelte:1-253]()

### Message Communication Flow

The system uses asynchronous message queues to communicate between Python and JavaScript:

```mermaid
sequenceDiagram
    participant GE as "Guidance Engine"
    participant TH as "TraceHandler"
    participant R as "Renderer"
    participant SQ as "send_queue"
    participant FE as "Frontend"
    
    GE->>TH: "create TraceNode"
    TH->>R: "TraceMessage"
    R->>SQ: "serialize message"
    SQ->>FE: "kernelmsg"
    FE->>R: "clientmsg (ready)"
    R->>SQ: "ClientReadyAckMessage"
    SQ->>FE: "acknowledgment"
```

Sources: [guidance/visual/_renderer.py:130-204](), [client/graphpaper-inline/src/stitch.ts:115-203]()

## Renderer System

The renderer system automatically detects the execution environment and provides appropriate visualization capabilities.

### Renderer Class Hierarchy

```mermaid
classDiagram
    class Renderer {
        <<abstract>>
        +update(message, topic)
    }
    
    class AutoRenderer {
        -_renderer: Renderer
        -_env: Environment
        +renderer_type()
    }
    
    class JupyterWidgetRenderer {
        -stitch_widget: StitchWidget
        -send_queue: Queue
        -recv_queue: Queue
        -_messages: list[GuidanceMessage]
        +has_divergence()
        +enable_debug()
        +get_debug_data()
    }
    
    class DoNothingRenderer {
    }
    
    Renderer <|-- AutoRenderer
    Renderer <|-- JupyterWidgetRenderer  
    Renderer <|-- DoNothingRenderer
    AutoRenderer --> Renderer
```

Sources: [guidance/visual/_renderer.py:50-550]()

### Environment Detection

The `AutoRenderer` automatically selects the appropriate renderer based on environment detection:

| Environment | Renderer Used | Capabilities |
|-------------|---------------|--------------|
| Jupyter Notebook (with stitch) | `JupyterWidgetRenderer` | Full interactive visualization |
| Jupyter Notebook (no stitch) | `DoNothingRenderer` | No visualization |
| Terminal/CLI | `DoNothingRenderer` | No visualization (planned) |

Sources: [guidance/visual/_renderer.py:512-550]()

## Message Types and Communication

The system uses a strongly-typed message system for communication between Python and JavaScript components.

### Core Message Types

```mermaid
classDiagram
    class GuidanceMessage {
        +message_id: number
        +class_name: string
    }
    
    class TraceMessage {
        +trace_id: number
        +parent_trace_id: number
        +node_attr: NodeAttr
    }
    
    class MetricMessage {
        +name: string
        +value: number|string|Array
        +scalar: boolean
    }
    
    class ExecutionStartedMessage {
    }
    
    class ExecutionCompletedMessage {
        +last_trace_id: number
        +is_err: boolean
    }
    
    GuidanceMessage <|-- TraceMessage
    GuidanceMessage <|-- MetricMessage
    GuidanceMessage <|-- ExecutionStartedMessage
    GuidanceMessage <|-- ExecutionCompletedMessage
```

Sources: [client/graphpaper-inline/src/stitch.ts:71-114]()

### Node Attribute Types

Node attributes represent different types of content that can be visualized:

```mermaid
classDiagram
    class NodeAttr {
        +class_name: string
    }
    
    class TextOutput {
        +value: string
        +is_input: boolean
        +is_generated: boolean
        +is_force_forwarded: boolean
        +latency_ms: number
    }
    
    class TokenOutput {
        +token: Token
        +top_k: Array~Token~
    }
    
    class ImageOutput {
        +value: string
        +format: string
        +is_input: boolean
    }
    
    class AudioOutput {
        +value: string
        +format: string
        +is_input: boolean
    }
    
    class RoleOpenerInput {
        +name: string
        +text: string
        +closer_text: string
    }
    
    NodeAttr <|-- TextOutput
    TextOutput <|-- TokenOutput
    NodeAttr <|-- ImageOutput
    NodeAttr <|-- AudioOutput
    NodeAttr <|-- RoleOpenerInput
```

Sources: [client/graphpaper-inline/src/stitch.ts:6-69](), [guidance/trace/_trace.py:14-200]()

## Frontend Visualization Components

The frontend is built using Svelte and provides interactive token-level visualization with real-time updates.

### Component Architecture

```mermaid
graph TB
    subgraph "Frontend Components"
        AS["App.svelte"]
        TG["TokenGrid.svelte"]
        TGI["TokenGridItem.svelte"]
        CA["CustomAudio.svelte"]
        CV["CustomVideo.svelte"]
        MR["MetricRecord.svelte"]
        SH["StitchHandler.svelte"]
    end
    
    AS --> TG
    AS --> MR
    AS --> SH
    TG --> TGI
    TG --> CA
    TG --> CV
```

Sources: [client/graphpaper-inline/src/App.svelte:1-253](), [client/graphpaper-inline/src/TokenGrid.svelte:1-680]()

### Token Visualization Features

The `TokenGrid` component provides rich token-level visualization:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Token Coloring | Background colors based on probability, latency, or type | `bgStyle()` function using d3 color scales |
| Token Underlining | Underline intensity based on probability/latency | `underlineStyle()` with CSS borders |
| Interactive Tooltips | Hover tooltips showing token details and top-k candidates | `longhover` custom action |
| Role Visualization | Visual grouping of tokens by conversation roles | Role tracking in component state |
| Multimodal Support | Embedded audio, video, and image content | Specialized components for each media type |

Sources: [client/graphpaper-inline/src/TokenGrid.svelte:79-508]()

### Real-time Metrics Display

The system displays real-time metrics during execution:

```mermaid
graph LR
    subgraph "Execution Metrics"
        S["status"]
        WT["wall time"]
        C["consumed"]
        TR["token reduction"]
        AL["avg latency"]
    end
    
    subgraph "Resource Metrics"
        CPU["cpu"]
        RAM["ram"]
        GPU["gpu"]
        VRAM["vram"]
    end
```

Sources: [client/graphpaper-inline/src/App.svelte:51-70]()

## Debug Capabilities

The visualization system provides comprehensive debugging capabilities for guidance program development.

### Debug Mode

The `JupyterWidgetRenderer` includes a debug mode that captures detailed message history:

```python
# Enable debug mode to capture message history
renderer.enable_debug()

# Get debug data as JSON string
debug_data = renderer.get_debug_data()

# Clear debug history
renderer.clear_debug_data()
```

Sources: [guidance/visual/_renderer.py:436-494]()

### Trace Divergence Detection

The renderer detects when execution diverges from previous paths and handles visualization updates accordingly:

```mermaid
flowchart TD
    TM["TraceMessage received"]
    HD{"has_divergence()"}
    SA["Find shared ancestor"]
    RD["Send ResetDisplayMessage"]
    RP["Replay from ancestor"]
    AM["Add message"]
    
    TM --> HD
    HD -->|true| SA
    SA --> RD
    RD --> RP
    RP --> AM
    HD -->|false| AM
```

Sources: [guidance/visual/_renderer.py:259-328]()

### Interactive Token Inspection

The frontend provides detailed token inspection through hover tooltips:

| Information | Description |
|-------------|-------------|
| Token Text | The actual token text with special character rendering |
| Probability | Token generation probability |
| Latency | Time taken to generate the token |
| Type | Input, Generated, or Force-forwarded |
| Top-k Candidates | Alternative tokens with probabilities |
| Masking Status | Whether candidates were masked during generation |

Sources: [client/graphpaper-inline/src/TokenGrid.svelte:390-508]()

## Integration with Jupyter

The system integrates deeply with Jupyter notebooks through the `stitch` widget framework and IPython event handling.

### Widget Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Creating
    Creating --> Displayed: display(widget)
    Displayed --> Observing: observe clientmsg
    Observing --> Communicating: send/receive messages
    Communicating --> Cleanup: cell completion
    Cleanup --> [*]
```

The renderer manages widget lifecycle and handles cell execution events:

Sources: [guidance/visual/_renderer.py:114-128](), [guidance/visual/_renderer.py:366-418]()

### Stitch Widget Integration

The system uses the `stitch` package to embed the frontend application:

```python
def _create_stitch_widget() -> "StitchWidget":
    from stitch import StitchWidget
    
    w = StitchWidget()
    w.initial_width = "100%"
    w.initial_height = "auto"
    w.srcdoc = _get_src_doc_template()  # Loads bundled HTML
    return w
```

Sources: [guidance/visual/_renderer.py:76-86]()

### Message Serialization

Messages are serialized for transmission between Python and JavaScript:

| Direction | Format | Handler |
|-----------|--------|---------|
| Python → JS | JSON via `kernelmsg` | `serialize_message()` |
| JS → Python | JSON via `clientmsg` | `deserialize_message()` |

Sources: [guidance/visual/_renderer.py:190-198](), [client/graphpaper-inline/src/App.svelte:174-177]()

The visualization and debugging system provides a comprehensive development experience for guidance programs, enabling real-time inspection of token generation, metrics monitoring, and interactive debugging capabilities within the familiar Jupyter notebook environment.

---

