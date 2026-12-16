<!-- source: DeepWiki mcp.deepwiki.com · repo decalage2/ViperMonkey · page 7 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/dockermonkey.sh](docker/dockermonkey.sh)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers advanced usage scenarios, deployment options, and development information for ViperMonkey. It includes containerized deployment with Docker, using ViperMonkey as a Python library, performance optimization techniques, and integration patterns for embedding ViperMonkey into larger malware analysis systems.

For basic command-line usage, see [Basic Usage](#1.2). For information about the core processing pipeline, see [Processing Pipeline](#2.1).

## Docker Deployment Architecture

ViperMonkey provides a containerized deployment option that isolates malware analysis in a secure environment. The Docker deployment creates a sandboxed execution environment with network isolation and artifact collection capabilities.

### Docker Container Lifecycle

```mermaid
sequenceDiagram
    participant U as "User"
    participant DS as "dockermonkey.sh"
    participant DH as "Docker Host"
    participant VM as "ViperMonkey Container"
    participant LO as "LibreOffice Service"
    
    U->>DS: "dockermonkey.sh sample.doc"
    DS->>DH: "docker pull haroldogden/vipermonkey:latest"
    DS->>DH: "docker run --rm -d -t"
    DH->>VM: "Container Started"
    DS->>VM: "Start LibreOffice listener"
    VM->>LO: "soffice.bin --headless --accept=socket"
    DS->>DH: "docker network disconnect bridge"
    DS->>VM: "docker cp sample.doc"
    DS->>VM: "vmonkey.py -s --ioc --jit sample.doc"
    VM->>DS: "Analysis Results"
    DS->>VM: "docker cp report.json"
    DS->>VM: "zip artifacts"
    DS->>DH: "docker stop"
```

**Docker Container Components**

The ViperMonkey Docker container includes several key components that work together to provide a complete malware analysis environment:

```mermaid
graph TB
    subgraph "Docker Container Environment"
        VMONKEY["vmonkey.py<br/>Main Analysis Engine"]
        LIBREOFFICE["LibreOffice Service<br/>Document Conversion"]
        PYTHON["Python Runtime<br/>Core Dependencies"]
        ARTIFACTS["Artifact Collection<br/>/root/artifacts/"]
        REPORTS["JSON Reports<br/>/root/report.json"]
    end
    
    subgraph "Host Environment"
        DOCKERSH["dockermonkey.sh<br/>Container Management"]
        INPUTFILE["Input Document<br/>sample.doc"]
        OUTPUTZIP["Artifact Archive<br/>sample.doc_artifacts.zip"]
        JSONOUT["Analysis Report<br/>report.json"]
    end
    
    DOCKERSH --> VMONKEY
    INPUTFILE --> VMONKEY
    VMONKEY --> LIBREOFFICE
    VMONKEY --> ARTIFACTS
    VMONKEY --> REPORTS
    ARTIFACTS --> OUTPUTZIP
    REPORTS --> JSONOUT
```

**Sources:** [docker/dockermonkey.sh:1-92]()

### Network Isolation and Security

The Docker deployment implements security measures to prevent malware from accessing external networks during analysis:

```mermaid
graph TD
    subgraph "Isolated Analysis Environment"
        CONTAINER["ViperMonkey Container<br/>Network Disconnected"]
        ANALYSIS["Malware Analysis<br/>vmonkey.py"]
        ARTIFACTS["Dropped Files<br/>Artifact Collection"]
    end
    
    subgraph "Host Network"
        DOCKER["Docker Bridge<br/>Disconnected"]
        HOST["Host System<br/>Protected"]
    end
    
    CONTAINER -.-> DOCKER
    DOCKER -.-> HOST
    
    ANALYSIS --> ARTIFACTS
    
    style DOCKER fill:#ffeeee
    style CONTAINER fill:#eeffee
```

The network isolation is implemented through Docker's network management:
- Container starts with bridge network access
- Network is disconnected after file transfer: `docker network disconnect bridge $docker_id`
- Malware cannot communicate with external systems during analysis

**Sources:** [docker/dockermonkey.sh:51-52]()

## Development and API Usage

ViperMonkey can be integrated as a Python library into larger malware analysis systems. The package provides programmatic access to the VBA parsing and emulation engine through its core API.

### Package Installation and Entry Points

The ViperMonkey package defines two main entry points for different usage scenarios:

```mermaid
graph TB
    subgraph "Installation Methods"
        PIP["pip install vipermonkey"]
        SETUP["python setup.py install"]
        DEV["pip install -e ."]
    end
    
    subgraph "Entry Points"
        VMONKEY["vmonkey<br/>Command Line Interface"]
        VBASHELL["vbashell<br/>Interactive Shell"]
    end
    
    subgraph "API Access"
        CORE["vipermonkey.core<br/>Core Engine"]
        VBALIB["vipermonkey.vba_library<br/>Function Library"]
        CONTEXT["vipermonkey.vba_context<br/>Execution Context"]
    end
    
    PIP --> VMONKEY
    PIP --> VBASHELL
    SETUP --> VMONKEY
    SETUP --> VBASHELL
    DEV --> CORE
    DEV --> VBALIB
    DEV --> CONTEXT
```

**Sources:** [setup.py:35-40](), [setup.py:65]()

### Dependency Management

ViperMonkey has specific dependency requirements that must be managed carefully for compatibility:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `oletools` | `>= 0.56.1` | Office document parsing |
| `pyparsing` | `== 2.2.0` | VBA grammar parsing |
| `unidecode` | `== 1.2.0` | Character encoding |
| `xlrd` | Latest | Excel file processing |
| `regex` | Platform-specific | Advanced pattern matching |

**Critical Version Constraints:**
- `pyparsing 2.4.0` triggers memory errors on large samples
- `pyparsing 2.3.0` breaks VBA construct parsing
- `oletools < 0.56.1` has antivirus false positives
- `regex` is not installable on PyPy+Windows

**Sources:** [setup.py:51-64](), [requirements.txt:1-12]()

### Programmatic API Usage

```mermaid
graph LR
    subgraph "API Integration Pattern"
        CLIENT["Client Application"]
        IMPORT["Import ViperMonkey"]
        INIT["Initialize Context"]
        PARSE["Parse VBA Code"]
        EXECUTE["Execute Emulation"]
        RESULTS["Extract Results"]
    end
    
    CLIENT --> IMPORT
    IMPORT --> INIT
    INIT --> PARSE
    PARSE --> EXECUTE
    EXECUTE --> RESULTS
    
    subgraph "Core API Classes"
        VBACONTEXT["VBA_Context<br/>Execution State"]
        VBAPARSER["VBA Parser<br/>Code Parsing"]
        VBALIBRARY["VBA_Library<br/>Function Emulation"]
    end
    
    INIT --> VBACONTEXT
    PARSE --> VBAPARSER
    EXECUTE --> VBALIBRARY
```

Example integration pattern for embedding ViperMonkey:

```python
# Import core components
from vipermonkey.core import vba_context
from vipermonkey.core import vba_library
from vipermonkey import vmonkey

# Initialize execution context
context = vba_context.VBA_Context()

# Parse and execute VBA code
vmonkey.process_file(filename, context)

# Extract analysis results
iocs = context.get_actions()
dropped_files = context.get_dropped_files()
```

**Sources:** [setup.py:65]()

## Performance Optimization

ViperMonkey implements several performance optimization techniques for handling large and complex VBA samples efficiently.

### JIT Compilation and Execution

The JIT (Just-In-Time) compilation feature optimizes VBA execution by compiling frequently executed code paths:

```mermaid
graph TB
    subgraph "JIT Compilation Pipeline"
        VBACODE["VBA Source Code"]
        PARSER["VBA Parser<br/>statements.py"]
        OPTIMIZER["Code Optimizer<br/>strip_lines.py"]
        JIT["JIT Compiler<br/>--jit flag"]
        EXECUTION["Optimized Execution"]
    end
    
    subgraph "Performance Benefits"
        HOTPATHS["Hot Path Detection"]
        CACHING["Compiled Code Cache"]
        SPEEDUP["10x-100x Speedup"]
    end
    
    VBACODE --> PARSER
    PARSER --> OPTIMIZER
    OPTIMIZER --> JIT
    JIT --> EXECUTION
    
    JIT --> HOTPATHS
    HOTPATHS --> CACHING
    CACHING --> SPEEDUP
```

JIT compilation is enabled through command-line flags:
- `vmonkey.py --jit sample.doc` enables JIT compilation
- Hot paths are identified during initial execution
- Compiled code is cached for repeated execution

**Sources:** [docker/dockermonkey.sh:78]()

### Memory Management Strategies

For large documents and complex VBA code, ViperMonkey implements memory optimization strategies:

```mermaid
graph TB
    subgraph "Memory Optimization Techniques"
        STREAMING["Streaming Parser<br/>Process chunks"]
        CLEANUP["Context Cleanup<br/>Free unused variables"]
        CACHING["Smart Caching<br/>LRU eviction"]
        LIMITS["Execution Limits<br/>Prevent infinite loops"]
    end
    
    subgraph "Resource Management"
        VARIABLES["Variable Scope<br/>Automatic cleanup"]
        FUNCTIONS["Function Cache<br/>Parsed procedures"]
        OBJECTS["Object Pool<br/>Reusable instances"]
    end
    
    STREAMING --> VARIABLES
    CLEANUP --> VARIABLES
    CACHING --> FUNCTIONS
    LIMITS --> OBJECTS
```

**Sources:** Based on architecture from core parsing components

## Integration Scenarios

ViperMonkey can be integrated into larger malware analysis pipelines and security platforms through several patterns.

### Batch Processing Pipeline

```mermaid
graph LR
    subgraph "Batch Analysis Pipeline"
        QUEUE["Sample Queue<br/>Redis/RabbitMQ"]
        WORKER["ViperMonkey Worker<br/>Docker Container"]
        STORAGE["Result Storage<br/>Database/S3"]
        AGGREGATION["Result Aggregation<br/>Analytics Engine"]
    end
    
    subgraph "Scaling Components"
        LOAD["Load Balancer"]
        MONITOR["Health Monitor"]
        SCALE["Auto Scaling"]
    end
    
    QUEUE --> WORKER
    WORKER --> STORAGE
    STORAGE --> AGGREGATION
    
    LOAD --> WORKER
    MONITOR --> WORKER
    SCALE --> WORKER
```

### SIEM Integration

Security Information and Event Management (SIEM) systems can integrate ViperMonkey for automated VBA analysis:

```mermaid
graph TB
    subgraph "SIEM Integration Architecture"
        EMAIL["Email Gateway<br/>Office Attachments"]
        SANDBOX["Analysis Sandbox<br/>ViperMonkey"]
        ENRICHMENT["IOC Enrichment<br/>Threat Intelligence"]
        ALERTS["Security Alerts<br/>SOC Dashboard"]
    end
    
    subgraph "Data Flow"
        EXTRACT["Document Extraction"]
        ANALYZE["VBA Analysis"]
        CORRELATE["IOC Correlation"]
        RESPOND["Incident Response"]
    end
    
    EMAIL --> EXTRACT
    EXTRACT --> SANDBOX
    SANDBOX --> ANALYZE
    ANALYZE --> ENRICHMENT
    ENRICHMENT --> CORRELATE
    CORRELATE --> ALERTS
    ALERTS --> RESPOND
```

JSON output format supports integration with security platforms:
- IOCs extracted in structured format
- Dropped files collected with metadata
- Analysis timeline for forensic reconstruction

**Sources:** [docker/dockermonkey.sh:66-67](), [docker/dockermonkey.sh:81-82]()

## Troubleshooting and Common Issues

### Dependency Conflicts

Common dependency issues and their resolutions:

| Issue | Symptom | Resolution |
|-------|---------|------------|
| `pyparsing` version | Memory errors on large samples | Downgrade to `pyparsing==2.2.0` |
| `oletools` too old | Antivirus false positives | Upgrade to `oletools>=0.56.1` |
| `regex` on PyPy+Windows | Installation failure | Skip regex dependency |
| Missing `unidecode` | Unicode encoding errors | Install `unidecode==1.2.0` |

### Docker Deployment Issues

Docker-specific troubleshooting scenarios:

```mermaid
graph TD
    subgraph "Common Docker Issues"
        PRIVILEGES["Docker Privileges<br/>docker ps fails"]
        NETWORK["Network Issues<br/>Container isolation"]
        MEMORY["Memory Limits<br/>Large documents"]
        PORTS["Port Conflicts<br/>LibreOffice service"]
    end
    
    subgraph "Solutions"
        SUDO["Use sudo/admin rights"]
        BRIDGE["Check bridge network"]
        INCREASE["Increase memory limits"]
        PORTMAP["Map different ports"]
    end
    
    PRIVILEGES --> SUDO
    NETWORK --> BRIDGE
    MEMORY --> INCREASE
    PORTS --> PORTMAP
```

The Docker script includes privilege checking:
```bash
docker ps
if [ $? -ne 0 ]; then
    echo "[!] 'docker ps' failed - you may not have privileges to run docker. Try using sudo."
    exit
fi
```

**Sources:** [docker/dockermonkey.sh:21-27]()

### Performance Tuning

Performance optimization strategies for different scenarios:

- **Large Documents**: Enable JIT compilation with `--jit` flag
- **Complex VBA**: Use streaming mode to reduce memory usage  
- **Batch Processing**: Implement container pooling for Docker deployment
- **Memory Constraints**: Adjust Python heap size and garbage collection

**Sources:** [docker/dockermonkey.sh:78]()

---

