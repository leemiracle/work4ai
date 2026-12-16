<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · page 5 Command Line Tools · fetched 2026-11-22 -->

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [USER_GUIDE.md](USER_GUIDE.md)
- [pyproject.toml](pyproject.toml)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)

</details>



This page provides an overview of Chakra's command-line interface tools that form the primary user interface for trace processing, analysis, and visualization. These tools implement the core workflows for converting, linking, generating, and visualizing execution traces from AI/ML workloads.

For detailed usage instructions for specific tools, see [chakra_trace_link](#4.1), [chakra_converter](#4.2), [chakra_generator](#4.3), and [Visualization Tools](#4.4). For information about the underlying processing components these tools utilize, see [Core Processing Components](#3).

## Available Command Line Tools

Chakra provides six main command-line tools that cover the complete trace processing pipeline:

| Tool | Purpose | Input Format | Output Format |
|------|---------|--------------|---------------|
| `chakra_trace_link` | Links host CPU traces with device GPU traces | Chakra host trace + Kineto device trace | Enhanced JSON trace |
| `chakra_converter` | Converts traces to standard protobuf format | JSON traces or text descriptions | Chakra protobuf trace |
| `chakra_generator` | Generates synthetic execution traces | Configuration parameters | Synthetic protobuf trace |
| `chakra_jsonizer` | Converts protobuf traces to human-readable JSON | Chakra protobuf trace | JSON representation |
| `chakra_timeline_visualizer` | Creates timeline visualizations | Chakra protobuf trace | Chrome Tracing JSON |
| `chakra_visualizer` | Generates execution graph visualizations | Chakra protobuf trace | PDF/DOT/GraphML files |

**Source:** [pyproject.toml:40-46]()

## Command Line Tool Architecture

The following diagram shows how the command-line tools map to their underlying implementation modules:

```mermaid
graph TD
    subgraph "CLI Entry Points"
        A["chakra_trace_link"]
        B["chakra_converter"] 
        C["chakra_generator"]
        D["chakra_jsonizer"]
        E["chakra_timeline_visualizer"]
        F["chakra_visualizer"]
    end
    
    subgraph "Implementation Modules"
        A1["chakra.src.trace_link.trace_link:main"]
        B1["chakra.src.converter.converter:main"]
        C1["chakra.src.generator.generator:main"]
        D1["chakra.src.jsonizer.jsonizer:main"]
        E1["chakra.src.timeline_visualizer.timeline_visualizer:main"]
        F1["chakra.src.visualizer.visualizer:main"]
    end
    
    subgraph "Core Processing Classes"
        A2["TraceLinker"]
        B2["PyTorchConverter"]
        B3["TextConverter"]
        C2["SyntheticGenerator"]
        D2["JsonConverter"]
        E2["TimelineVisualizer"]
        F2["GraphVisualizer"]
    end
    
    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    
    A1 --> A2
    B1 --> B2
    B1 --> B3
    C1 --> C2
    D1 --> D2
    E1 --> E2
    F1 --> F2
```

**Sources:** [pyproject.toml:40-46]()

## Typical Processing Workflow

The command-line tools are typically used in sequence to process execution traces through the complete Chakra pipeline:

```mermaid
flowchart LR
    subgraph "Input Sources"
        A["PyTorch Host Traces<br/>(CPU operations)"]
        B["Kineto Device Traces<br/>(GPU timeline)"]
        C["Text Model Descriptions<br/>(ASTRA-sim format)"]
    end
    
    subgraph "Stage 1: Linking"
        D["chakra_trace_link<br/>--chakra-host-trace<br/>--chakra-device-trace<br/>--output-file"]
    end
    
    subgraph "Stage 2: Conversion"  
        E["chakra_converter<br/>--input-file<br/>--output-file<br/>--input-type"]
    end
    
    subgraph "Stage 3: Analysis & Visualization"
        F["chakra_jsonizer<br/>(Human readable)"]
        G["chakra_timeline_visualizer<br/>(Chrome Tracing)"]
        H["chakra_visualizer<br/>(Graph diagrams)"]
    end
    
    subgraph "Alternative: Synthetic Generation"
        I["chakra_generator<br/>--output-file<br/>--num-dims<br/>--num-passes"]
    end
    
    A --> D
    B --> D
    C --> E
    D --> E
    E --> F
    E --> G
    E --> H
    I --> F
    I --> G
    I --> H
```

**Sources:** [src/trace_link/trace_link.py:8-19](), [pyproject.toml:40-46]()

## Tool Implementation Structure

The following diagram shows the package structure and how command-line tools are organized within the codebase:

```mermaid
graph TD
    subgraph "chakra.src Package Structure"
        A["chakra.src.trace_link"]
        B["chakra.src.converter"]
        C["chakra.src.generator"]
        D["chakra.src.jsonizer"]
        E["chakra.src.timeline_visualizer"]
        F["chakra.src.visualizer"]
    end
    
    subgraph "Setup Configuration"
        G["pyproject.toml<br/>[project.scripts]"]
        H["setuptools.package-dir"]
    end
    
    subgraph "External Dependencies"
        I["protobuf==5.*"]
        J["graphviz"]
        K["networkx"]
        L["pydot"]
        M["HolisticTraceAnalysis"]
    end
    
    G --> A
    G --> B
    G --> C
    G --> D
    G --> E
    G --> F
    
    H --> A
    H --> B
    H --> C
    H --> D
    H --> E
    H --> F
    
    I --> B
    I --> C
    I --> D
    J --> F
    K --> F
    L --> F
    M --> A
```

**Sources:** [pyproject.toml:27-35](), [pyproject.toml:14-20]()

## Tool Categories and Use Cases

### Trace Processing Tools

- **`chakra_trace_link`**: Merges CPU execution traces with GPU timeline traces to create complete execution views
- **`chakra_converter`**: Standardizes various trace formats into the unified Chakra protobuf format

### Generation Tools  

- **`chakra_generator`**: Creates synthetic execution traces for testing and simulation purposes

### Analysis and Visualization Tools

- **`chakra_jsonizer`**: Converts binary protobuf traces to human-readable JSON format for inspection
- **`chakra_timeline_visualizer`**: Generates timeline visualizations compatible with Chrome Tracing viewer
- **`chakra_visualizer`**: Creates execution graph diagrams in multiple formats (PDF, DOT, GraphML)

## Common Arguments and Patterns

All command-line tools follow consistent argument patterns:

- **Input specification**: `--input-file`, `--chakra-host-trace`, `--chakra-device-trace`
- **Output specification**: `--output-file`, `--output-format` 
- **Processing options**: `--rank`, `--input-type`, `--log-level`
- **Visualization options**: `--num-nodes`, `--num-dims`

The tools use `argparse.ArgumentParser` for command-line interface implementation and support standard logging configuration through `--log-level` arguments.

**Sources:** [src/trace_link/trace_link.py:8-44]()

---

