<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM-6B · page 8 Resources and Assets · fetched 2026-11-19 -->

# Resources and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/english-q1-new.png](resources/english-q1-new.png)
- [resources/english-q1-old.png](resources/english-q1-old.png)
- [resources/english-q2-new.png](resources/english-q2-new.png)
- [resources/english-q2-old.png](resources/english-q2-old.png)
- [resources/english-q3-new.png](resources/english-q3-new.png)
- [resources/english-q3-old.png](resources/english-q3-old.png)
- [resources/web-demo.gif](resources/web-demo.gif)

</details>



This page documents the visual demonstrations, example outputs, and supplementary materials that showcase ChatGLM-6B's capabilities. These assets serve as concrete examples of the model's performance across different interfaces and use cases, helping users understand what to expect when deploying and using the system.

For technical implementation details of the interfaces shown in these assets, see [User Interfaces](#2). For model deployment configurations that enable these demonstrations, see [Model Deployment](#3).

## Asset Types and Organization

The ChatGLM-6B repository includes several categories of demonstration assets that illustrate the model's capabilities across different interfaces and configurations.

### Web Interface Demonstrations

The primary demonstration asset is an animated GIF showing the Gradio-based web interface in action, captured from the running `web_demo.py` implementation.

```mermaid
graph TB
    subgraph "Live_System"
        GRADIO["web_demo.py<br/>Gradio Interface"]
        MODEL["ChatGLM Model<br/>THUDM/chatglm-6b"]
        STREAM["model.stream_chat()"]
    end
    
    subgraph "Demonstration_Assets"
        WEBGIF["web-demo.gif<br/>Animated Demo"]
        SCREENSHOTS["Screenshot Gallery<br/>PNG Files"]
    end
    
    subgraph "Asset_Generation"
        CAPTURE["Screen Capture<br/>Browser Recording"]
        EDITING["Post Processing<br/>GIF Optimization"]
    end
    
    GRADIO --> STREAM
    MODEL --> STREAM
    GRADIO --> CAPTURE
    CAPTURE --> EDITING
    EDITING --> WEBGIF
    GRADIO --> SCREENSHOTS
    
    style MODEL fill:#e1f5fe
    style WEBGIF fill:#e8f5e8
```

Sources: [resources/web-demo.gif:1-405]()

### Conversation Examples Gallery

Multiple screenshot assets demonstrate the model's English language capabilities through question-answer pairs, showing both input prompts and generated responses.

```mermaid
graph LR
    subgraph "Question_Categories"
        Q1["Question 1<br/>english-q1-new.png"]
        Q2_OLD["Question 2 (Old)<br/>english-q2-old.png"]
        Q2_NEW["Question 2 (New)<br/>english-q2-new.png"]
        Q3_OLD["Question 3 (Old)<br/>english-q3-old.png"] 
        Q3_NEW["Question 3 (New)<br/>english-q3-new.png"]
    end
    
    subgraph "Version_Comparison"
        OLD_VERSION["Earlier Model<br/>Baseline Responses"]
        NEW_VERSION["Updated Model<br/>Improved Responses"]
    end
    
    subgraph "Interface_Context"
        WEB_UI["Web Interface<br/>Browser Screenshots"]
        GRADIO_ELEMENTS["Gradio Components<br/>Input/Output Areas"]
    end
    
    Q2_OLD --> OLD_VERSION
    Q3_OLD --> OLD_VERSION
    Q2_NEW --> NEW_VERSION
    Q3_NEW --> NEW_VERSION
    
    Q1 --> WEB_UI
    Q2_OLD --> WEB_UI
    Q2_NEW --> WEB_UI
    Q3_OLD --> WEB_UI
    Q3_NEW --> WEB_UI
    
    WEB_UI --> GRADIO_ELEMENTS
```

Sources: [resources/english-q1-new.png:1-16](), [resources/english-q2-old.png:1-16](), [resources/english-q2-new.png:1-16](), [resources/english-q3-old.png:1-16](), [resources/english-q3-new.png:1-16]()

## Asset Integration with Codebase

These demonstration assets directly correspond to executable components in the ChatGLM-6B codebase, providing visual evidence of system functionality.

### Web Demo Asset Mapping

The animated web demo showcases the complete user interaction flow implemented in the Gradio interface.

| Asset | Corresponding Code | Interface Elements Shown |
|-------|-------------------|-------------------------|
| `web-demo.gif` | [web_demo.py]() | Input textbox, chat history, parameter controls |
| Screenshot series | [web_demo.py]() + [web_demo2.py]() | Gradio and Streamlit interfaces |

### Model Response Capture Workflow

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant UI as "web_demo.py<br/>Interface"
    participant Model as "ChatGLM Model"
    participant Stream as "stream_chat()"
    participant Capture as "Screenshot<br/>Capture"
    
    User->>UI: "Submit question"
    UI->>Model: "tokenizer.encode()"
    Model->>Stream: "generate_response()"
    Stream->>UI: "streaming tokens"
    UI->>UI: "update chat_history"
    UI->>Capture: "visual_state"
    Capture->>Capture: "save_screenshot()"
    
    Note over User,Capture: Assets capture this complete flow
```

Sources: [web_demo.py](), [web_demo2.py]()

## Demonstration Capabilities Coverage

The asset collection comprehensively covers the major capabilities and interfaces of ChatGLM-6B.

### Interface Coverage Matrix

| Interface Type | Asset Coverage | Code References |
|---------------|----------------|-----------------|
| Gradio Web UI | ✅ `web-demo.gif` | [web_demo.py]() |
| Streamlit UI | ✅ Screenshots | [web_demo2.py]() |
| CLI Interface | ❌ Not shown | [cli_demo.py]() |
| REST API | ❌ Not shown | [api.py]() |

### Language and Task Coverage

The English question examples demonstrate specific model capabilities:

```mermaid
graph TD
    subgraph "Capability_Areas"
        QA["Question Answering<br/>Factual Responses"]
        REASON["Reasoning Tasks<br/>Multi-step Logic"]
        CONVERSE["Conversational AI<br/>Natural Dialogue"]
        EXPLAIN["Explanations<br/>Concept Clarification"]
    end
    
    subgraph "Asset_Examples"
        Q1_ASSET["english-q1-new.png<br/>Example Response"]
        Q2_ASSETS["Q2 Old/New Comparison<br/>Response Quality"]
        Q3_ASSETS["Q3 Old/New Comparison<br/>Improvement Demo"]
    end
    
    subgraph "Model_Variants"
        BASE_MODEL["ChatGLM-6B Base"]
        TUNED_MODEL["Fine-tuned Variants"]
        COMPARE["Version Comparison"]
    end
    
    QA --> Q1_ASSET
    REASON --> Q2_ASSETS
    CONVERSE --> Q3_ASSETS
    EXPLAIN --> Q2_ASSETS
    
    Q2_ASSETS --> COMPARE
    Q3_ASSETS --> COMPARE
    COMPARE --> BASE_MODEL
    COMPARE --> TUNED_MODEL
```

Sources: [resources/english-q1-new.png](), [resources/english-q2-old.png](), [resources/english-q2-new.png](), [resources/english-q3-old.png](), [resources/english-q3-new.png]()

## Asset Usage Scenarios

### Documentation and Tutorials

These assets serve multiple purposes in the ChatGLM-6B ecosystem:

1. **Quick Start Validation** - Users can compare their setup against known working examples
2. **Performance Benchmarking** - Old vs new comparisons show expected improvement patterns  
3. **Interface Familiarization** - Screenshots help users navigate the web interfaces
4. **Capability Assessment** - Examples demonstrate the model's strengths and limitations

### Integration Examples

```mermaid
graph TB
    subgraph "Development_Workflow"
        SETUP["System Setup<br/>Installation"]
        DEMO["Run web_demo.py"]
        VERIFY["Compare Output<br/>vs Assets"]
        DEPLOY["Production Deploy"]
    end
    
    subgraph "Asset_Validation"
        EXPECTED["Expected Output<br/>Screenshot Reference"]
        ACTUAL["Actual Output<br/>Browser View"]
        MATCH["Visual Validation<br/>Success Criteria"]
    end
    
    subgraph "Troubleshooting"
        MISMATCH["Output Differs<br/>from Assets"]
        DEBUG["Check Configuration<br/>Model Loading"]
        FIX["Adjust Parameters<br/>Re-test"]
    end
    
    SETUP --> DEMO
    DEMO --> ACTUAL
    EXPECTED --> MATCH
    ACTUAL --> MATCH
    MATCH -->|Pass| DEPLOY
    MATCH -->|Fail| MISMATCH
    MISMATCH --> DEBUG
    DEBUG --> FIX
    FIX --> DEMO
```

Sources: [web_demo.py](), [web_demo2.py]()

## Asset Maintenance and Updates

The demonstration assets require periodic updates to reflect model improvements and interface changes.

### Update Triggers

- **Model Version Updates** - New ChatGLM releases require fresh demonstration captures
- **Interface Modifications** - Changes to `web_demo.py` or `web_demo2.py` necessitate new screenshots
- **Performance Improvements** - Enhanced responses warrant new comparison assets
- **Bug Fixes** - Corrected outputs should replace outdated examples

### Asset Generation Process

When updating assets, maintainers should:

1. Ensure consistent testing environment matching deployment requirements
2. Use representative questions that showcase key capabilities  
3. Capture high-quality screenshots at standard resolutions
4. Document the exact model configuration and parameters used
5. Maintain version history for comparison purposes

Sources: [web_demo.py](), [web_demo2.py](), [resources/]()