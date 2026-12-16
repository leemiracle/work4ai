<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl-tools · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/requirements_sccl_init.txt](examples/requirements_sccl_init.txt)
- [examples/sccl_init.py](examples/sccl_init.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides installation instructions, dependency setup, and basic usage examples for MSCCL-tools. It covers the essential steps to begin using the `msccl.init()` interface for automatic algorithm synthesis and basic collective communication operations.

For detailed algorithm development using MSCCLang, see [MSCCLang Programming Language](#3.2). For registering custom synthesis plans, see [Registering Custom Synthesis Plans](#4.2). For command-line tool usage, see [Command Line Interface](#3.4).

## Installation

MSCCL-tools is distributed as a Python package that can be installed via pip or from source. The package provides both the `msccl` Python library and the `msccl` command-line tool.

### Package Installation

Install the package directly from the repository:

```bash
pip install git+https://github.com/microsoft/msccl-tools
```

Or install from a local clone:

```bash
git clone https://github.com/microsoft/msccl-tools
cd msccl-tools
pip install -e .
```

The package configuration in [setup.py:6-28]() defines the core installation requirements and entry points. The installation creates:
- The `msccl` Python package for programmatic access
- The `msccl` command-line tool via console script entry point
- Additional shell scripts for specific launchers

Sources: [setup.py:1-29]()

## Dependencies

### Core Dependencies

MSCCL-tools requires several key dependencies that are automatically installed:

| Dependency | Purpose | Version Requirement |
|------------|---------|-------------------|
| `z3-solver` | SMT solving for synthesis algorithms | Latest |
| `argcomplete` | Command-line argument completion | Latest |
| `lxml` | XML processing for MSCCL-IR output | Latest |
| `humanfriendly` | User-friendly output formatting | Latest |
| `tabulate` | Table formatting for reports | Latest |
| `igraph` | Graph analysis for topologies | Latest |

For Python versions prior to 3.7, the `dataclasses` backport is automatically included.

### Development Dependencies

Additional dependencies for development and testing are specified in [requirements.txt:1-11]():

- `pytest` - Testing framework
- `pytest-cov` - Coverage reporting  
- `pytest-xdist` - Parallel test execution

### Optional Dependencies

For extended functionality, additional packages may be installed:

```bash
pip install git+https://github.com/parasailteam/msccl-presynth
```

This provides pre-synthesized algorithm libraries for common collective operations.

Sources: [setup.py:18-26](), [requirements.txt:1-11](), [examples/requirements_sccl_init.txt:1]()

## Basic Usage with msccl.init()

The primary interface for using MSCCL-tools is the `msccl.init()` function, which automatically selects and configures collective communication algorithms based on your requirements.

### Basic Initialization Flow

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Init as "msccl.init()"
    participant AutoSynth as "AutoSynth Engine"
    participant Registry as "synthesis_plans Registry"
    participant Env as "Environment"
    
    User->>Init: "msccl.init('ndv4', 8, ('alltoall', '1MB'))"
    Init->>AutoSynth: "select_plans(machine_type, machines, requirements)"
    AutoSynth->>Registry: "query registered plans"
    Registry->>AutoSynth: "matching synthesis plans"
    AutoSynth->>AutoSynth: "execute plan.function()"
    AutoSynth->>Env: "set MSCCL_CONFIG environment variable"
    AutoSynth->>Env: "update NCCL_ALGO settings"
    AutoSynth->>Init: "configuration complete"
    Init->>User: "ready for collective operations"
```

### Simple Example

The most basic usage pattern selects algorithms for a specific machine type and collective operation:

```python
import msccl
msccl.init('ndv4', 9, (msccl.Collective.alltoall, '1GB'))
```

This call:
1. Targets NDv4 hardware architecture
2. Configures for 9 machines
3. Optimizes for AllToAll collective operations with 1GB message sizes

### Multiple Collective Requirements

You can specify requirements for multiple collective operations simultaneously:

```python
msccl.init('ndv2', 3,
    (msccl.Collective.alltoall, '1GB'),
    (msccl.Collective.allgather, (128, '1KB')))
```

This configures algorithms for both AllToAll operations at 1GB and AllGather operations in the range 128 bytes to 1KB.

### Size Range Specifications

Message sizes can be specified in several formats:

| Format | Description | Example |
|--------|-------------|---------|
| Single size | Exact size optimization | `'1MB'` |
| Range tuple | Size range (min, max) | `('1KB', '1MB')` |
| Open range | From size to infinity | `('2KB', None)` |
| Byte count | Raw byte specification | `(128, '1KB')` |

Sources: [examples/sccl_init.py:16-31](), [examples/sccl_init.py:49-56]()

## Environment Configuration

When `msccl.init()` successfully selects algorithms, it configures the environment for NCCL integration:

### Environment Variables Set

```mermaid
graph TD
    subgraph "msccl.init() Output"
        TEMP["Temporary XML Files<br/>Algorithm Definitions"]
        CONFIG["MSCCL_CONFIG<br/>Path to XML Algorithm"]
        NCCL["NCCL_ALGO<br/>Algorithm Selection"]
    end
    
    subgraph "NCCL Runtime Integration"
        NCCL_LIB["NCCL Library"]
        GPU_EXEC["GPU Execution"]
    end
    
    CONFIG --> NCCL_LIB
    NCCL --> NCCL_LIB
    TEMP --> NCCL_LIB
    NCCL_LIB --> GPU_EXEC
```

The environment variables can be inspected after initialization:

```python
import os
print(f"MSCCL_CONFIG = {os.environ['MSCCL_CONFIG']}")
```

### XML Algorithm Output

The selected algorithms are written as XML files in MSCCL-IR format. These files contain the complete algorithm specification including:
- Chunk operations and dependencies
- Channel assignments
- Threadblock policies
- Protocol specifications

Sources: [examples/sccl_init.py:6-14]()

## Registering Custom Plans

For advanced usage, custom synthesis plans can be registered before calling `msccl.init()`:

```python
from msccl.autosynth.registry import register_synthesis_plan

@register_synthesis_plan(msccl.Collective.alltoall, 'ndv9000', 
                        lambda m: m == 1, ('1MB', None))
def custom_alltoall(machines):
    return """<algo name="custom" nchunksperloop="2" nchannels="1">
    <!-- Custom algorithm XML -->
    </algo>"""

msccl.init('ndv9000', 1, (msccl.Collective.alltoall, '2MB'))
```

This pattern allows extending MSCCL-tools with hardware-specific or application-specific optimizations.

Sources: [examples/sccl_init.py:34-46]()

## External Library Integration

MSCCL-tools supports loading additional synthesis plans from external libraries:

```python
import msccl_presynth  # Load additional pre-synthesized algorithms
msccl.init('ndv2', 3, (msccl.Collective.alltoall, '1GB'))
```

This extends the available algorithm library with community-contributed or vendor-specific optimizations.

Sources: [examples/sccl_init.py:24-31]()

## Next Steps

After completing basic setup:

- For algorithm development using MSCCLang, see [Writing Algorithms with MSCCLang](#4.1)
- For understanding the underlying synthesis system, see [msccl.init() and AutoSynth Engine](#3.1)
- For command-line tool usage, see [Command Line Interface](#3.4)
- For working examples of collective communication patterns, see [Collective Communication Patterns](#5.1)

Sources: [examples/sccl_init.py:1-88]()

---

