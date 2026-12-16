<!-- source: DeepWiki mcp.deepwiki.com · repo alufers/mitmproxy2swagger · page 1 mitmproxy2swagger Overview · fetched 2026-11-16 -->

# mitmproxy2swagger Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/export_har_button.png](docs/export_har_button.png)
- [docs/video.mp4](docs/video.mp4)
- [example_outputs/lisek-static.html](example_outputs/lisek-static.html)
- [pyproject.toml](pyproject.toml)

</details>



mitmproxy2swagger is a tool that automatically converts HTTP traffic captures into OpenAPI 3.0 specifications. It enables developers to reverse-engineer REST APIs by capturing real network traffic and transforming it into structured, standardized API documentation.

## Purpose and Key Features

mitmproxy2swagger bridges the gap between observed API behavior and formal documentation by:

- Converting mitmproxy traffic captures to OpenAPI 3.0 specifications
- Supporting HAR files exported from browser DevTools as input
- Employing a unique two-pass workflow that gives users control over endpoint selection
- Inferring data types and structures from actual request/response data
- Generating complete API specifications with paths, methods, parameters, and schemas

For detailed usage instructions, see [Usage Guide](#3) and [Two-Pass Workflow](#3.1).

## System Architecture

```mermaid
graph TD
    subgraph "Input Sources"
        A1["mitmproxy Flow Files"]
        A2["HAR Files"]
    end
    
    subgraph "mitmproxy2swagger Core" 
        B1["mitmproxy_capture_reader.py"]
        B2["har_capture_reader.py"]
        B3["mitmproxy2swagger.py"]
        B4["swagger_util.py"]
        
        B1 --> B3
        B2 --> B3
        B3 --> B4
        B4 --> B3
    end
    
    subgraph "Output"
        C1["OpenAPI/Swagger YAML"]
    end
    
    A1 --> B1
    A2 --> B2
    B3 --> C1
    
    subgraph "Usage Methods"
        D1["CLI Command"]
        D2["Docker Container"]
    end
    
    D1 --> B3
    D2 --> B3
```

Sources: [pyproject.toml:34-35](), [README.md:7-8]()

The system consists of four main components:
1. **Input Capture Readers** - Process different capture file formats
2. **Core Converter** - Handles the conversion logic and orchestrates the process
3. **Schema Utilities** - Provides functions for schema generation and manipulation
4. **Command-line Interface** - Exposes the functionality to users

## Two-Pass Workflow

One of mitmproxy2swagger's key innovations is its two-pass workflow:

```mermaid
sequenceDiagram
    participant User
    participant Tool as "mitmproxy2swagger"
    participant Reader as "Capture Reader"
    participant Util as "swagger_util.py"
    participant Schema as "YAML Schema"
    
    Note over User: "First Pass"
    User->>Tool: Run with input file and API prefix
    Tool->>Reader: Read captured requests
    Reader-->>Tool: Return HTTP flows
    Tool->>Tool: Extract potential API paths
    Tool->>Schema: Generate initial schema with ignore: prefixes
    
    Note over User: "User Editing"
    User->>Schema: Edit schema (remove ignore: prefixes)
    
    Note over User: "Second Pass"
    User->>Tool: Run again with same parameters
    Tool->>Reader: Read captured requests
    Reader-->>Tool: Return HTTP flows
    Tool->>Schema: Read edited schema
    loop For each selected path
        Tool->>Util: Extract params, bodies, schemas
        Util-->>Tool: Return Swagger components
        Tool->>Schema: Add endpoint descriptions
    end
    
    Schema-->>User: Final OpenAPI specification
```

Sources: [README.md:59-109]()

### Process Details:

1. **First Pass**:
   - Analyzes captured traffic to identify all potential API endpoints
   - Generates an initial schema with all endpoints prefixed with "ignore:"
   - Example: `ignore:/users/{id}` and `ignore:/users/123`

2. **User Editing**:
   - User edits the schema file to select which endpoints to include
   - Removes the "ignore:" prefix from desired endpoints
   - Can adjust parameterized paths (e.g., change `/users/123` to `/users/{id}`)

3. **Second Pass**:
   - Re-processes the traffic with the edited schema
   - Generates detailed endpoint descriptions only for selected paths
   - Creates request/response schemas based on observed data

## Data Transformation Flow

```mermaid
graph TD
    subgraph "Input Data"
        A1["HTTP Request"]
        A2["HTTP Response"]
    end
    
    subgraph "Extraction & Analysis"
        B1["Extract URL & Method"]
        B2["Extract Parameters"]
        B3["Parse Request Body"]
        B4["Parse Response Body"]
        B5["Infer Data Types"]
    end
    
    subgraph "OpenAPI Generation"
        C1["Path Items"]
        C2["Parameters"]
        C3["Request Schema"]
        C4["Response Schema"]
        C5["Examples (Optional)"]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> B4
    
    B3 --> B5
    B4 --> B5
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B4 --> C4
    B5 --> C3
    B5 --> C4
    A1 --> C5
    A2 --> C5
    
    C1 --> D["OpenAPI 3.0 Specification"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
```

Sources: [README.md:82-107]()

This diagram illustrates how mitmproxy2swagger transforms HTTP traffic into OpenAPI specifications:

1. **Extract API Structure** - URLs, methods, and parameters are extracted from requests
2. **Parse Content** - Request and response bodies are analyzed
3. **Generate Schemas** - Data structures and types are inferred from content
4. **Create Specification** - Components are assembled into a complete OpenAPI document

## Input Formats

mitmproxy2swagger supports two input formats:

| Format | Source | Description | How to Obtain |
|--------|--------|-------------|--------------|
| mitmproxy Flow | mitmproxy/mitmweb | Binary format containing HTTP transaction details | Save traffic from mitmproxy/mitmweb |
| HAR | Browser DevTools | JSON format with HTTP Archive data | Export from browser network tab |

Sources: [README.md:36-56](), [README.md:112-120]()

## Installation and Usage

### Installation Options

```mermaid
graph TD
    A["Installation Methods"]
    
    A --> B["pip install mitmproxy2swagger"]
    A --> C["git clone + Docker build"]
    
    B --> D["CLI Command"]
    C --> E["Docker Container"]
    
    D --> F["mitmproxy2swagger command"]
    E --> G["docker run mitmproxy2swagger"]
```

Sources: [README.md:18-32](), [pyproject.toml:34-35]()

### Basic Command Usage

```
mitmproxy2swagger -i <path_to_capture_file> -o <path_to_output_schema> -p <api_prefix>
```

Key parameters:
- `-i`: Input file (mitmproxy flow or HAR file)
- `-o`: Output schema file path
- `-p`: API prefix (base URL of the API to reverse-engineer)
- `--examples`: (Optional) Add example data to the specification
- `--headers`: (Optional) Include header information in the specification

Sources: [README.md:63-65](), [README.md:100-103]()

## Development and Project Structure

mitmproxy2swagger uses:

- **Poetry** for dependency management
- **Pre-commit** for code formatting and linting
- **Pytest** for unit testing

The project follows modern Python development practices with a clean structure organized around the core conversion process.

Sources: [pyproject.toml:9-30](), [README.md:128-164]()

## Summary

mitmproxy2swagger provides a powerful, automated way to create OpenAPI specifications from captured HTTP traffic. Its unique two-pass workflow gives users control over which endpoints to include, while its intelligent schema inference capabilities produce detailed API documentation with minimal manual intervention.

This tool is particularly valuable for:
- Documenting undocumented or poorly documented APIs
- Verifying API behavior against specifications
- Creating specifications for testing and development
- Generating client code through OpenAPI code generators

---

