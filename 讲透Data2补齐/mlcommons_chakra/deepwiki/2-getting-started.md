<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [README.md](README.md)
- [USER_GUIDE.md](USER_GUIDE.md)
- [setup.py](setup.py)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)

</details>



This page provides installation instructions, system requirements, and basic usage workflows for new users of Chakra. It covers the essential steps to install Chakra and its dependencies, and demonstrates the core workflow for processing execution traces. For detailed documentation of specific components, see [Core Processing Components](#3). For comprehensive command-line tool references, see [Command Line Tools](#4).

## Purpose and Scope

Chakra is an execution trace processing framework that converts AI/ML workload traces from various sources into a unified protobuf format for analysis and simulation. This page covers:

- System requirements and dependencies
- Installation procedures for Chakra and required external libraries
- Basic workflow from raw traces to processed outputs
- Quick start examples using command-line tools

## System Requirements

Chakra requires Python 3.10+ and depends on several external research projects and standard libraries. The framework integrates with Facebook Research projects and provides interfaces to simulators like ASTRA-sim.

### Dependency Overview

```mermaid
graph TD
    subgraph "Core Dependencies"
        A["Python 3.10+"]
        B["pip package manager"]
    end
    
    subgraph "External Research Projects"
        C["PARAM<br/>facebookresearch/param<br/>et_replay module"]
        D["HolisticTraceAnalysis<br/>facebookresearch/HTA<br/>trace analysis"]
    end
    
    subgraph "Chakra Package"
        E["chakra<br/>main package"]
        F["protobuf support<br/>gRPC components"]
    end
    
    subgraph "Command Line Tools"
        G["chakra_trace_link"]
        H["chakra_converter"] 
        I["chakra_visualizer"]
        J["chakra_jsonizer"]
        K["chakra_timeline_visualizer"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
```

Sources: [USER_GUIDE.md:1-56](), [.github/workflows/end_to_end_tests.yml:16-36](), [setup.py:1-21]()

## Installation Process

### Step 1: Create Virtual Environment

Create and activate a Python virtual environment to isolate Chakra dependencies:

```bash
# Create virtual environment
python3 -m venv chakra_env

# Activate virtual environment
source chakra_env/bin/activate
```

### Step 2: Install Chakra Package

Install Chakra using pip from source or GitHub:

```bash
# Install from source (if in repository directory)
pip install .

# Install latest from GitHub
pip install https://github.com/mlcommons/chakra/archive/refs/heads/main.zip

# Install specific revision
pip install https://github.com/mlcommons/chakra/archive/ae7c671db702eb1384015bb2618dc753eed787f2.zip
```

### Step 3: Install PARAM Dependency

PARAM provides essential execution trace replay components that Chakra imports:

```bash
git clone git@github.com:facebookresearch/param.git
cd param/et_replay
git checkout 7b19f586dd8b267333114992833a0d7e0d601630
pip install .
```

### Step 4: Install Holistic Trace Analysis

HTA is required for the trace linking functionality:

```bash
git clone https://github.com/facebookresearch/HolisticTraceAnalysis.git
cd HolisticTraceAnalysis
git checkout d731cc2e2249976c97129d409a83bd53d93051f6
git submodule update --init
pip install -r requirements.txt
pip install -e .
```

### Installation Verification

Verify installation by testing command availability:

```bash
# Test commands (should show help/usage messages)
chakra_trace_link
chakra_converter
chakra_visualizer
chakra_jsonizer
chakra_timeline_visualizer
```

Sources: [USER_GUIDE.md:3-56](), [.github/workflows/end_to_end_tests.yml:18-36]()

## Basic Workflow Overview

Chakra processes execution traces through a standardized pipeline that converts various input formats into a unified protobuf representation.

### Core Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input_Traces"
        A["PyTorch Host Trace<br/>CPU operations<br/>.json format"]
        B["Kineto Device Trace<br/>GPU operations<br/>.json format"]
    end
    
    subgraph "Processing_Commands"
        C["chakra_trace_link<br/>ChakraHostTraceLoader<br/>ChakraDeviceTraceLoader"]
        D["chakra_converter<br/>PyTorchConverter<br/>dependency analysis"]
    end
    
    subgraph "Output_Formats"
        E["Linked Trace<br/>merged JSON<br/>host + device"]
        F["Chakra Protobuf<br/>et_def.proto<br/>simulation ready"]
    end
    
    subgraph "Analysis_Tools"
        G["chakra_visualizer<br/>graph visualization"]
        H["chakra_jsonizer<br/>readable JSON"]
        I["chakra_timeline_visualizer<br/>chrome tracing"]
    end
    
    A --> C
    B --> C
    C --> E
    E --> D
    D --> F
    F --> G
    F --> H
    F --> I
```

Sources: [USER_GUIDE.md:58-136](), [src/trace_link/chakra_host_trace_loader.py:12-57]()

## Quick Start Example

This example demonstrates the complete workflow from raw traces to analysis outputs.

### Step 1: Link Host and Device Traces

Merge CPU and GPU execution traces using `chakra_trace_link`:

```bash
chakra_trace_link \
    --chakra-host-trace /path/to/host_trace.json \
    --chakra-device-trace /path/to/device_trace.json \
    --rank 0 \
    --output-file /path/to/linked_trace.json
```

### Step 2: Convert to Protobuf Format

Convert the linked trace to Chakra's protobuf format using `chakra_converter`:

```bash
chakra_converter PyTorch \
    --input /path/to/linked_trace.json \
    --output /path/to/chakra_trace.protobuf
```

### Step 3: Generate Analysis Outputs

Create various analysis and visualization outputs:

```bash
# Generate readable JSON
chakra_jsonizer \
    --input_filename /path/to/chakra_trace.protobuf \
    --output_filename /path/to/readable_trace.json

# Generate graph visualization
chakra_visualizer \
    --input_filename /path/to/chakra_trace.protobuf \
    --output_filename /path/to/trace_graph.pdf

# Generate timeline visualization
chakra_timeline_visualizer \
    --input_filename /path/to/simulation_output.csv \
    --output_filename /path/to/timeline.json \
    --num_npus 4 \
    --npu_frequency 1.5GHz
```

### File Format Flow

| Stage | Input Format | Output Format | Purpose |
|-------|--------------|---------------|---------|
| Raw Traces | PyTorch JSON + Kineto JSON | - | Separate CPU/GPU traces |
| Trace Linking | PyTorch JSON + Kineto JSON | Merged JSON | Combined execution trace |
| Conversion | Merged JSON | Protobuf | Standardized simulation format |
| Analysis | Protobuf | JSON/PDF/DOT/GraphML | Human-readable outputs |

Sources: [USER_GUIDE.md:61-78](), [USER_GUIDE.md:100-133]()

## Command-Line Tools Overview

Chakra provides six primary command-line tools for different stages of trace processing:

### Core Processing Tools

- **`chakra_trace_link`**: Merges host and device execution traces
- **`chakra_converter`**: Converts merged traces to protobuf format

### Analysis and Visualization Tools

- **`chakra_visualizer`**: Generates graph visualizations (PDF, DOT, GraphML)
- **`chakra_jsonizer`**: Converts protobuf traces to readable JSON
- **`chakra_timeline_visualizer`**: Creates timeline visualizations for Chrome Tracing
- **`chakra_generator`**: Generates synthetic execution traces

For detailed usage of each tool, see [Command Line Tools](#4).

Sources: [USER_GUIDE.md:57-136](), [.github/workflows/end_to_end_tests.yml:38-56]()

## Next Steps

After completing the installation and basic workflow:

1. **Explore Core Components**: Learn about the underlying systems in [Core Processing Components](#3)
2. **Master Command-Line Tools**: Reference detailed usage in [Command Line Tools](#4)
3. **Understand Data Structures**: Study key classes in [Data Structures and Models](#5)
4. **Development Setup**: For contributing, see [Developer Guide](#6)
5. **API Integration**: For programmatic usage, see [API Reference](#7)

## Troubleshooting

### Common Installation Issues

- **Virtual Environment**: Always use a Python 3.10+ virtual environment to avoid dependency conflicts
- **Git Submodules**: Ensure HTA submodules are properly initialized with `git submodule update --init`
- **Specific Revisions**: Use the exact commit hashes specified in the installation steps for compatibility

### Verification Commands

Test individual components after installation:

```bash
# Test Python imports
python -c "from chakra.src.trace_link.chakra_host_trace_loader import ChakraHostTraceLoader"
python -c "from et_replay.execution_trace import Node"
python -c "import hta"

# Test command availability
which chakra_trace_link
which chakra_converter
```

Sources: [USER_GUIDE.md:50-55](), [tests/trace_link/test_chakra_host_trace_loader.py:1-6]()

---

