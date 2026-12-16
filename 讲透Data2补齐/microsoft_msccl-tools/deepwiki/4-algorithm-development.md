<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl-tools · page 4 Algorithm Development · fetched 2026-11-22 -->

# Algorithm Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mscclang/allgather_a100_pcie.py](examples/mscclang/allgather_a100_pcie.py)
- [examples/mscclang/allgather_allpairs.py](examples/mscclang/allgather_allpairs.py)
- [examples/mscclang/allreduce_a100_ncv4.py](examples/mscclang/allreduce_a100_ncv4.py)
- [examples/mscclang/allreduce_a100_pcie_hierarchical.py](examples/mscclang/allreduce_a100_pcie_hierarchical.py)
- [msccl/autosynth/ndv4_plans.py](msccl/autosynth/ndv4_plans.py)
- [msccl/autosynth/registry.py](msccl/autosynth/registry.py)

</details>



This document covers the process of creating new collective communication algorithms using MSCCL-tools. It explains the two primary development approaches: writing algorithms directly with MSCCLang and registering synthesis plans for automated algorithm generation. For detailed tutorials on MSCCLang programming, see [Writing Algorithms with MSCCLang](#4.1). For information about registering custom synthesis plans, see [Registering Custom Synthesis Plans](#4.2). For hardware-specific optimization techniques, see [Hardware-Specific Implementations](#4.3).

## Development Approaches

MSCCL-tools provides two complementary methods for algorithm development, each serving different use cases and developer preferences.

### Algorithm Development Methods

```mermaid
graph TB
    subgraph "Developer Input"
        MANUAL["Manual Algorithm<br/>MSCCLang Code"]
        AUTO["Automated Synthesis<br/>Plan Registration"]
    end
    
    subgraph "MSCCLang Programming"
        MSCCLPROG["MSCCLProgram Context"]
        COLLECTIVE["Collective Types<br/>AllReduce, AllGather, AllToAll"]
        TOPOLOGY["Topology Definition<br/>fully_connected, custom"]
        OPERATIONS["Data Operations<br/>chunk(), copy(), reduce()"]
    end
    
    subgraph "Registration System"
        REG_MSCCL["@register_msccl_program"]
        REG_SYNTH["@register_synthesis_plan"]
        REGISTRY["synthesis_plans Registry"]
        METADATA["Plan Metadata<br/>machines, sizes, protocol"]
    end
    
    subgraph "Code Generation"
        XML_GEN["XML Generation<br/>NCCL-compatible output"]
        TEMP_FILES["Temporary Files<br/>Algorithm storage"]
        ENV_CONFIG["Environment Setup<br/>MSCCL_CONFIG"]
    end
    
    MANUAL --> MSCCLPROG
    MSCCLPROG --> COLLECTIVE
    MSCCLPROG --> TOPOLOGY
    MSCCLPROG --> OPERATIONS
    
    MANUAL --> REG_MSCCL
    AUTO --> REG_SYNTH
    
    REG_MSCCL --> REGISTRY
    REG_SYNTH --> REGISTRY
    REGISTRY --> METADATA
    
    OPERATIONS --> XML_GEN
    REGISTRY --> XML_GEN
    XML_GEN --> TEMP_FILES
    TEMP_FILES --> ENV_CONFIG
```

**Sources:** [msccl/autosynth/registry.py:65-99](), [examples/mscclang/allgather_allpairs.py:15-26](), [examples/mscclang/allreduce_a100_ncv4.py:14-38]()

### Direct MSCCLang Programming

Direct programming involves writing algorithms using the MSCCLang domain-specific language within a `MSCCLProgram` context manager. This approach provides full control over algorithm implementation details.

| Aspect | Description | Code Entity |
|--------|-------------|-------------|
| Context Manager | Program definition wrapper | `MSCCLProgram` |
| Data References | Memory chunk manipulation | `chunk()` function |
| Operations | Data movement and reduction | `copy()`, `reduce()` methods |
| Output Generation | Algorithm compilation | `XML()`, `Check()` functions |

### Synthesis Plan Registration

Synthesis plans enable automated algorithm generation by registering functions that can produce algorithms for different machine configurations and data sizes.

| Decorator | Purpose | Target Function |
|-----------|---------|-----------------|
| `@register_msccl_program` | Register complete MSCCLang implementations | Algorithm functions |
| `@register_synthesis_plan` | Register automated synthesis functions | Generation functions |

**Sources:** [msccl/autosynth/registry.py:49-62](), [msccl/autosynth/registry.py:65-99]()

## Development Workflow

The typical algorithm development workflow follows a structured pattern from initial implementation to integration with the AutoSynth system.

### Development Process Flow

```mermaid
flowchart TD
    subgraph "Development Phase"
        IDENTIFY["Identify Algorithm<br/>Requirements"]
        CHOOSE["Choose Development<br/>Method"]
        IMPLEMENT["Implement Algorithm<br/>MSCCLang or Synthesis"]
    end
    
    subgraph "Implementation Details"
        TOPOLOGY_DEF["Define Topology<br/>fully_connected(), custom"]
        COLLECTIVE_DEF["Define Collective<br/>AllReduce, AllGather, etc."]
        ALGORITHM_LOGIC["Implement Logic<br/>chunk(), copy(), reduce()"]
        PARAMETERS["Set Parameters<br/>instances, protocol, chunk_factor"]
    end
    
    subgraph "Registration Process"
        DECORATOR["Apply Decorator<br/>@register_msccl_program"]
        METADATA_SET["Set Metadata<br/>machines, sizes, protocol"]
        PRIORITY["Set Priority<br/>Algorithm selection order"]
    end
    
    subgraph "Integration"
        REGISTRY_ADD["Add to Registry<br/>synthesis_plans"]
        AUTOSYNTH["AutoSynth Selection<br/>Automatic algorithm choice"]
        NCCL_DEPLOY["NCCL Deployment<br/>XML generation"]
    end
    
    IDENTIFY --> CHOOSE
    CHOOSE --> IMPLEMENT
    
    IMPLEMENT --> TOPOLOGY_DEF
    TOPOLOGY_DEF --> COLLECTIVE_DEF
    COLLECTIVE_DEF --> ALGORITHM_LOGIC
    ALGORITHM_LOGIC --> PARAMETERS
    
    PARAMETERS --> DECORATOR
    DECORATOR --> METADATA_SET
    METADATA_SET --> PRIORITY
    
    PRIORITY --> REGISTRY_ADD
    REGISTRY_ADD --> AUTOSYNTH
    AUTOSYNTH --> NCCL_DEPLOY
```

**Sources:** [msccl/autosynth/ndv4_plans.py:12-51](), [examples/mscclang/allgather_allpairs.py:10-27]()

## Registration Mechanisms

The registration system provides a unified interface for integrating algorithms into the MSCCL-tools ecosystem, enabling automatic algorithm selection based on runtime requirements.

### Registry Architecture

```mermaid
graph TB
    subgraph "Decorator Functions"
        REG_MSCCL["register_msccl_program()<br/>Complete algorithm registration"]
        REG_SYNTH["register_synthesis_plan()<br/>Synthesis function registration"]
        REG_EF["register_ef_file()<br/>External file registration"]
    end
    
    subgraph "Registry Storage"
        SYNTHESIS_PLANS["synthesis_plans<br/>defaultdict(list)"]
        ENTRY_TUPLE["Entry Tuple<br/>(desc, fun, machines, sizes, protocol, priority)"]
        KEY_STRUCTURE["Key Structure<br/>(collective, machine_type)"]
    end
    
    subgraph "Metadata Processing"
        SIZE_PARSING["Size Parsing<br/>humanfriendly.parse_size()"]
        MACHINE_FILTER["Machine Filter<br/>lambda functions"]
        PROTOCOL_SPEC["Protocol Specification<br/>Simple, LL, LL128"]
        PRIORITY_ORDER["Priority Ordering<br/>Selection precedence"]
    end
    
    subgraph "Runtime Integration"
        TEMP_FILE_GEN["Temporary File Generation<br/>tempfile.mkstemp()"]
        XML_OUTPUT["XML Output<br/>NCCL-compatible format"]
        CLEANUP["Cleanup Registration<br/>atexit.register()"]
    end
    
    REG_MSCCL --> SYNTHESIS_PLANS
    REG_SYNTH --> SYNTHESIS_PLANS
    REG_EF --> SYNTHESIS_PLANS
    
    SYNTHESIS_PLANS --> ENTRY_TUPLE
    SYNTHESIS_PLANS --> KEY_STRUCTURE
    
    ENTRY_TUPLE --> SIZE_PARSING
    ENTRY_TUPLE --> MACHINE_FILTER
    ENTRY_TUPLE --> PROTOCOL_SPEC
    ENTRY_TUPLE --> PRIORITY_ORDER
    
    REG_MSCCL --> TEMP_FILE_GEN
    TEMP_FILE_GEN --> XML_OUTPUT
    XML_OUTPUT --> CLEANUP
```

**Sources:** [msccl/autosynth/registry.py:18-40](), [msccl/autosynth/registry.py:65-99]()

### Parameter Specifications

Algorithm registration requires specific metadata to enable proper selection by the AutoSynth engine:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `collective` | string | Operation type | `'allreduce'`, `'allgather'` |
| `machine_type` | string/list | Hardware target | `'ndv4'`, `['ndv2', 'ndv4']` |
| `machines` | lambda | Node count filter | `lambda x: x == 8` |
| `sizes` | tuple | Data size range | `('1MB', '32MB')` |
| `protocol` | string | NCCL protocol | `'Simple'`, `'LL'`, `'LL128'` |
| `priority` | int | Selection precedence | `0` (default), higher values = higher priority |

### Size Range Processing

The registry system automatically processes size specifications using `humanfriendly.parse_size()` to convert human-readable formats into byte values for comparison:

- String formats: `'1KB'`, `'1MB'`, `'1GB'`
- Numeric values: Direct byte counts
- Open ranges: `None` for upper bound means infinity
- Default range: `(0, math.inf)` when `sizes=None`

**Sources:** [msccl/autosynth/registry.py:22-32]()

## Integration Points

Algorithm development connects with multiple system components to provide seamless integration with the broader MSCCL-tools ecosystem.

### System Integration Flow

```mermaid
sequenceDiagram
    participant DEV as "Algorithm Developer"
    participant REG as "Registry System"
    participant AUTOSYNTH as "AutoSynth Engine"
    participant TEMP as "Temporary Files"
    participant NCCL as "NCCL Runtime"
    
    DEV->>REG: "@register_msccl_program decorator"
    REG->>REG: "_register_ef_provider()"
    REG->>REG: "synthesis_plans[(collective, machine_type)].append()"
    
    Note over AUTOSYNTH: Runtime algorithm selection
    AUTOSYNTH->>REG: "Query plans for requirements"
    REG->>AUTOSYNTH: "Return matching plan functions"
    AUTOSYNTH->>REG: "Execute selected plan.function()"
    
    REG->>TEMP: "Create temporary XML file"
    REG->>TEMP: "tempfile.mkstemp()"
    REG->>TEMP: "Write algorithm XML content"
    TEMP->>AUTOSYNTH: "Return XML file path"
    
    AUTOSYNTH->>NCCL: "Set MSCCL_CONFIG environment"
    AUTOSYNTH->>NCCL: "Configure NCCL_ALGO settings"
```

**Sources:** [msccl/autosynth/registry.py:84-94](), [msccl/autosynth/registry.py:34-39]()

The algorithm development process seamlessly integrates with the AutoSynth engine through the registry system, enabling automatic algorithm selection and deployment without requiring manual intervention from end users. This design separates algorithm implementation concerns from deployment logistics, allowing developers to focus on optimization while the system handles integration complexities.

---

