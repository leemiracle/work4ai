# Page: mitmproxy2swagger Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/export_har_button.png](docs/export_har_button.png)
- [docs/video.mp4](docs/video.mp4)
- [example_outputs/lisek-static.html](example_outputs/lisek-static.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page details the various methods for installing and setting up mitmproxy2swagger on your system. This tool converts captured HTTP traffic (from mitmproxy or HAR files) into OpenAPI specifications, allowing you to automatically document APIs.

For information on how to use the tool after installation, see [Usage Guide](#3).

## Prerequisites

Before installing mitmproxy2swagger, ensure your system meets the following requirements:

- Python 3.10 or higher
- pip package manager (for pip installation)
- Docker (optional, for Docker installation)

Sources: [pyproject.toml:9-10]()

## Installation Methods

### Installation Diagram

```mermaid
flowchart TD
    Start["Start Installation"] --> Decision{"Choose Installation Method"}
    Decision -->|"via pip"| PipInstall["Install via pip"]
    Decision -->|"from source"| SourceInstall["Install from source"]
    Decision -->|"via Docker"| DockerInstall["Install via Docker"]
    
    PipInstall --> PipCommand["pip install mitmproxy2swagger"]
    SourceInstall --> Clone["Clone GitHub Repository"]
    Clone --> Poetry["Install with Poetry"]
    DockerInstall --> DockerBuild["Build Docker Image"]
    
    PipCommand --> EntryPoint["Entry Point: mitmproxy2swagger.mitmproxy2swagger:main"]
    Poetry --> EntryPoint
    DockerBuild --> DockerEntryPoint["ENTRYPOINT [ \"mitmproxy2swagger\" ]"]
    DockerEntryPoint --> EntryPoint
    
    EntryPoint --> End["Installation Complete"]
```

Sources: [README.md:18-32](), [pyproject.toml:34-35](), [Dockerfile:24]()

### Using pip (Recommended)

The simplest way to install mitmproxy2swagger is using pip:

```bash
pip install mitmproxy2swagger
```

Or if you have multiple Python versions installed:

```bash
pip3 install mitmproxy2swagger
```

This installs the package from PyPI and makes the `mitmproxy2swagger` command available in your terminal.

Sources: [README.md:22-25]()

### Manual Installation from Source

For development purposes or to access the latest unreleased features:

1. Clone the repository:
   ```bash
   git clone git@github.com:alufers/mitmproxy2swagger.git
   ```

2. Navigate to the project directory:
   ```bash
   cd mitmproxy2swagger
   ```

3. If you want to develop or contribute, install with Poetry:
   ```bash
   poetry install
   ```

Sources: [README.md:26-30](), [README.md:128-140]()

### Using Docker

mitmproxy2swagger is also available as a Docker container:

1. Build the Docker image:
   ```bash
   git clone git@github.com:alufers/mitmproxy2swagger.git
   cd mitmproxy2swagger
   docker build -t mitmproxy2swagger .
   ```

2. Run the container:
   ```bash
   docker run -it -v $PWD:/app mitmproxy2swagger mitmproxy2swagger [options]
   ```

The Docker container mounts your current directory as `/app`, allowing access to local files.

Sources: [README.md:28-30](), [README.md:64-65](), [Dockerfile:1-24]()

## System Components

### Component Architecture Diagram

```mermaid
flowchart LR
    subgraph "Input Sources"
        InputMITM["mitmproxy Flow Files"]
        InputHAR["HAR Files"]
    end
    
    subgraph "Core Components"
        MitmReader["mitmproxy_capture_reader.py"]
        HarReader["har_capture_reader.py"]
        Converter["mitmproxy2swagger.py"]
        SwaggerUtil["swagger_util.py"]
    end
    
    subgraph "Output"
        OutputYAML["OpenAPI/Swagger YAML"]
    end
    
    InputMITM --> MitmReader
    InputHAR --> HarReader
    MitmReader --> Converter
    HarReader --> Converter
    Converter --> SwaggerUtil
    SwaggerUtil --> Converter
    Converter --> OutputYAML
    
    CLI["CLI Entry Point\nmitmproxy2swagger.mitmproxy2swagger:main"] --> Converter
```

Sources: [pyproject.toml:9-14](), [pyproject.toml:34-35]()

## Dependencies

mitmproxy2swagger has the following dependencies that are automatically installed:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python     | ≥ 3.10  | Runtime environment |
| mitmproxy  | ≥ 11.0.2 | Reading mitmproxy capture files |
| ruamel.yaml | ≥ 0.17.32, < 0.19.0 | YAML parsing and generation |
| json-stream | ≥ 2.3.2 | JSON stream processing |
| msgpack    | ≥ 1.0.7 | MessagePack format support |

Sources: [pyproject.toml:9-14]()

## Verifying Installation

To verify that mitmproxy2swagger has been installed correctly, run:

```bash
mitmproxy2swagger --help
```

This should display help text showing available options and commands.

## Docker Container Structure

If you're using the Docker installation method, understanding the container architecture may be helpful:

```mermaid
flowchart TD
    subgraph "Docker Container"
        BaseImage["Base Image: Python 3.12 slim-bookworm"]
        PythonEnv["Python Environment with Dependencies"]
        EntryPoint["ENTRYPOINT [ \"mitmproxy2swagger\" ]"]
        
        BaseImage --> PythonEnv
        PythonEnv --> EntryPoint
    end
    
    subgraph "Multi-stage Build Process"
        Builder["Builder Stage"]
        Final["Final Stage"]
        
        Builder -->|"Install dependencies\nBuild wheel package"| Final
        Final -->|"Copy only necessary files"| DockerContainer
    end
    
    DockerContainer --> MountPoint["/app Mount Point\n(Maps to host PWD)"]
    MountPoint --> LocalFiles["Access to Local Files\n(flows, schemas, etc.)"]
    EntryPoint --> Command["Run mitmproxy2swagger command"]
```

Sources: [Dockerfile:1-24]()

## Running mitmproxy2swagger

### Command Line Usage

Once installed, you can run mitmproxy2swagger from the command line:

```bash
mitmproxy2swagger -i <path_to_mitmproxy_flow> -o <path_to_output_schema> -p <api_prefix>
```

### Docker Usage

If using Docker:

```bash
docker run -it -v $PWD:/app mitmproxy2swagger mitmproxy2swagger -i <path_to_mitmproxy_flow> -o <path_to_output_schema> -p <api_prefix>
```

The Docker image is configured with an entry point that automatically runs the mitmproxy2swagger command.

Sources: [README.md:62-65](), [README.md:100-103](), [Dockerfile:24]()

## Development Setup

If you're contributing to mitmproxy2swagger, the project uses:

- Poetry for dependency management
- pre-commit for code formatting and linting
- pytest for unit testing

To set up a development environment:

```bash
poetry install
pre-commit install
```

To run tests:

```bash
poetry run pytest
```

For more details on the development workflow, see [Development Workflow](#5).

Sources: [README.md:128-158](), [pyproject.toml:17-28]()

## Troubleshooting

### Common Issues

1. **Python Version Errors**: Ensure you have Python 3.10 or higher installed.
   ```bash
   python --version
   ```

2. **Dependency Conflicts**: In case of conflicts, consider using a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install mitmproxy2swagger
   ```

3. **Permission Issues**: If you encounter permission errors on Linux or macOS:
   ```bash
   pip install --user mitmproxy2swagger
   ```

### HAR File Support

The tool supports both mitmproxy flow files and HAR files exported from browser DevTools. If you're using HAR files, the tool will automatically detect the format.

Sources: [README.md:112-121]()

## Next Steps

After successful installation, proceed to the [Usage Guide](#3) to learn how to use mitmproxy2swagger for converting captured traffic to OpenAPI specifications, including the [Two-Pass Workflow](#3.1) that makes the tool especially powerful.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/export_har_button.png](docs/export_har_button.png)
- [docs/video.mp4](docs/video.mp4)
- [example_outputs/lisek-static.html](example_outputs/lisek-static.html)
- [mitmproxy2swagger/mitmproxy2swagger.py](mitmproxy2swagger/mitmproxy2swagger.py)

</details>



This document explains how to use the mitmproxy2swagger tool to generate OpenAPI specifications from network traffic captures. It covers command-line options, workflow steps, and provides practical examples.

For installation instructions, see [Installation and Setup](#2).

## Basic Workflow

mitmproxy2swagger uses a unique two-pass approach to API discovery:

```mermaid
flowchart TD
    subgraph "Capture Traffic"
        A1["Record HTTP traffic with mitmproxy"]
        A2["Export HAR from browser DevTools"]
    end
    
    subgraph "First Pass"
        B["Run mitmproxy2swagger with input file"]
        C["Initial OpenAPI spec generated"]
        D["Endpoints listed in x-path-templates section"]
    end
    
    subgraph "Edit Schema"
        E["Open generated YAML file"]
        F["Remove ignore: prefix from desired endpoints"]
        G["Adjust parameter placeholders if needed"]
    end
    
    subgraph "Second Pass"
        H["Run mitmproxy2swagger again with same parameters"]
        I["Final OpenAPI spec generated"]
    end
    
    A1 --> B
    A2 --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:58-435](), [README.md:34-120]()

## Command-Line Options

```mermaid
classDiagram
    class "mitmproxy2swagger CLI" {
        Required Arguments
        --input, -i : Input mitmproxy or HAR file
        --output, -o : Output OpenAPI YAML file
        --api-prefix, -p : Base URL of the API
        
        Optional Arguments
        --examples, -e : Include example data
        --headers, -hd : Include headers
        --format, -f : Force input format (flow|har)
        --param-regex, -r : Regex for parameters
        --suppress-params, -s : Only use paths with placeholders
    }
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:59-106]()

### Required Arguments

| Argument | Short | Description |
|----------|-------|-------------|
| `--input` | `-i` | The input mitmproxy dump file or HAR file containing captured traffic |
| `--output` | `-o` | The output swagger schema file (YAML). If it exists, new endpoints will be added |
| `--api-prefix` | `-p` | The base URL of the API you're documenting (e.g., `https://api.example.com/v1`) |

### Optional Arguments

| Argument | Short | Description |
|----------|-------|-------------|
| `--examples` | `-e` | Include examples in the schema. May expose sensitive data |
| `--headers` | `-hd` | Include headers in the schema. May expose sensitive data |
| `--format` | `-f` | Override the input file format auto-detection (`flow` or `har`) |
| `--param-regex` | `-r` | Regex to match parameters in API paths (default: `[0-9]+`) |
| `--suppress-params` | `-s` | Only include API paths with parameter placeholders |

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:60-105](), [README.md:62-110]()

## Step 1: Capturing Traffic

Before using mitmproxy2swagger, you need to capture API traffic. There are two supported methods:

### Using mitmproxy

1. Start mitmproxy tool (mitmweb is recommended for its UI):
   ```
   mitmweb
   ```

2. Configure your client application to use the proxy (default port: 9999)

3. Use your application to trigger the API calls you want to document

4. Save the captured traffic to a flow file using mitmweb's "File > Save" option

Sources: [README.md:39-57]()

### Using Browser DevTools (HAR)

1. Open your browser's DevTools (F12 or Ctrl+Shift+I)

2. Go to the Network tab

3. Use your application to trigger the API calls you want to document

4. Click the "Export HAR" button in the Network tab to save the traffic

Sources: [README.md:112-120](), [docs/export_har_button.png]()

## Step 2: First Pass - Generate Initial Schema

Run mitmproxy2swagger to generate an initial OpenAPI schema:

```
mitmproxy2swagger -i <path_to_flow_or_har> -o <path_to_output_yaml> -p <api_prefix>
```

For example:
```
mitmproxy2swagger -i captured_traffic.flow -o api_spec.yaml -p https://api.example.com/v1
```

This first pass generates a schema file with an `x-path-templates` section that lists all potential API endpoints found in the captured traffic.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:140-411](), [README.md:59-70]()

## Step 3: Edit the Schema

Open the generated YAML file and locate the `x-path-templates` section:

```yaml
x-path-templates:
  # Remove the ignore: prefix to generate an endpoint with its URL
  # Lines that are closer to the top take precedence, the matching is greedy
  - ignore:/users
  - ignore:/users/{id}
  - ignore:/users/123
  - ignore:/products
  - ignore:/products/{id}
  - ignore:/products/456
```

This section lists all potential API endpoints found in the captured traffic. By default, all entries have an `ignore:` prefix, which means they won't be processed in the second pass.

To select which endpoints to include:

1. Remove the `ignore:` prefix from the endpoints you want to include
2. Keep the parameterized versions (e.g., `/users/{id}`) rather than specific instances (e.g., `/users/123`)
3. You can modify parameter names if needed (e.g., change `{id}` to `{userId}`)

For example, after editing, your `x-path-templates` section might look like:

```yaml
x-path-templates:
  # Remove the ignore: prefix to generate an endpoint with its URL
  # Lines that are closer to the top take precedence, the matching is greedy
  - /users
  - /users/{userId}
  - ignore:/users/123
  - /products
  - /products/{productId}
  - ignore:/products/456
```

Sources: [README.md:81-96](), [mitmproxy2swagger/mitmproxy2swagger.py:427-431]()

## Step 4: Second Pass - Generate Complete Documentation

Run mitmproxy2swagger again with the same parameters:

```
mitmproxy2swagger -i <path_to_flow_or_har> -o <path_to_output_yaml> -p <api_prefix>
```

For example:
```
mitmproxy2swagger -i captured_traffic.flow -o api_spec.yaml -p https://api.example.com/v1
```

In this second pass, mitmproxy2swagger will process the endpoints you selected (without the `ignore:` prefix) and generate detailed documentation including:

- Request parameters
- Request bodies
- Response schemas
- HTTP methods
- Response codes

You can optionally include examples and headers by adding the `--examples` and `--headers` flags:

```
mitmproxy2swagger -i captured_traffic.flow -o api_spec.yaml -p https://api.example.com/v1 --examples --headers
```

Sources: [README.md:97-110](), [mitmproxy2swagger/mitmproxy2swagger.py:177-333]()

## Data Processing Flow

The following diagram illustrates how mitmproxy2swagger processes HTTP traffic into OpenAPI specifications:

```mermaid
flowchart TD
    subgraph "Input"
        A["HTTP Traffic Capture"]
        A --> A1["Request URLs"]
        A --> A2["HTTP Methods"]
        A --> A3["Request Bodies"]
        A --> A4["Response Bodies"]
        A --> A5["Status Codes"]
        A --> A6["Headers"]
    end
    
    subgraph "Processing"
        B1["path_to_regex()"]
        B2["strip_query_string()"]
        B3["Extract Path Parameters"]
        B4["Detect Content Types"]
        B5["Parse JSON/MessagePack Bodies"]
        B6["Generate Schema Components"]
    end
    
    subgraph "Output"
        C1["Paths Object"]
        C2["Operations Object"]
        C3["Parameters Object"]
        C4["RequestBody Object"]
        C5["Responses Object"]
        C6["Schemas Object"]
    end
    
    A1 --> B1
    A1 --> B2
    B1 --> B3
    A2 --> C2
    A3 --> B5
    B5 --> B6
    A4 --> B5
    A5 --> C5
    A6 --> C3
    
    B3 --> C3
    B4 --> C4
    B6 --> C6
    B2 --> C1
    
    C1 --> D["OpenAPI Specification"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    C6 --> D
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:117-333]()

## Automatic Parameter Detection

mitmproxy2swagger automatically detects and suggests parameters in API paths:

```mermaid
sequenceDiagram
    participant User
    participant MPSW as "mitmproxy2swagger.py"
    participant Path as "URL Paths"
    participant Templates as "Path Templates"
    
    User->>MPSW: Run first pass
    MPSW->>Path: Extract paths from requests
    Path->>MPSW: Return unique paths
    
    loop For each path
        MPSW->>MPSW: Analyze path segments
        MPSW->>MPSW: Match segments against param_regex
        
        alt Segment matches regex
            MPSW->>Templates: Add path with parameter placeholders
            MPSW->>Templates: Add original path with ignore: prefix
        else No match
            MPSW->>Templates: Add original path with ignore: prefix
        end
    end
    
    MPSW->>User: Schema with path templates
    User->>Templates: Edit, remove ignore: prefix
    User->>MPSW: Run second pass
    MPSW->>Templates: Read selected templates
    MPSW->>MPSW: Generate detailed documentation
    MPSW->>User: Final OpenAPI spec
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:374-405]()

## Advanced Usage

### Docker Execution

If you prefer to use Docker, you can run mitmproxy2swagger without installing it directly:

```
docker run -it -v $PWD:/app mitmproxy2swagger mitmproxy2swagger -i <path_to_flow_or_har> -o <path_to_output_yaml> -p <api_prefix>
```

Make sure to mount your current directory to access the input and output files.

Sources: [README.md:64-65](), [README.md:101-102]()

### Customizing Parameter Detection

By default, mitmproxy2swagger identifies path segments that are solely digits (`[0-9]+`) as parameters. You can customize this behavior with the `-r/--param-regex` option:

```
mitmproxy2swagger -i traffic.flow -o api.yaml -p https://api.example.com -r "[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
```

This example would detect UUIDs in the path as parameters.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:94-99](), [mitmproxy2swagger/mitmproxy2swagger.py:374-396]()

### Multiple Input Files

You can run mitmproxy2swagger multiple times with different input files but the same output file to combine API documentation from multiple captures:

```
mitmproxy2swagger -i traffic1.flow -o api.yaml -p https://api.example.com
# Edit api.yaml to select endpoints
mitmproxy2swagger -i traffic1.flow -o api.yaml -p https://api.example.com
mitmproxy2swagger -i traffic2.flow -o api.yaml -p https://api.example.com
# The api.yaml file now contains endpoints from both captures
```

Sources: [README.md:66-67]()

## Supported Content Types

mitmproxy2swagger can automatically parse and document various content types:

| Content Type | Description | Code Reference |
|--------------|-------------|----------------|
| JSON | Application/JSON request/response bodies | [mitmproxy2swagger.py:236-243](), [mitmproxy2swagger.py:294-300]() |
| MessagePack | Binary data format similar to JSON | [mitmproxy2swagger.py:246-251](), [mitmproxy2swagger.py:302-308]() |
| Form Data | URL-encoded form data | [mitmproxy2swagger.py:253-271]() |

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:232-271](), [mitmproxy2swagger/mitmproxy2swagger.py:291-328]()

## Next Steps

After generating your OpenAPI specification, you can:

1. View it with tools like [Swagger UI](https://swagger.io/tools/swagger-ui/) or [Redoc](https://github.com/Redocly/redoc)
2. Import it into API management platforms
3. Generate client code using OpenAPI code generators
4. Use it as a reference for API documentation

For more advanced usage including complex data types, see [Working with Complex Data Types](#7.1).

For details on the two-pass workflow that makes mitmproxy2swagger powerful, see [Two-Pass Workflow](#3.1).

---

# Page: Two-Pass Workflow

# Two-Pass Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/export_har_button.png](docs/export_har_button.png)
- [docs/video.mp4](docs/video.mp4)
- [example_outputs/lisek-static.html](example_outputs/lisek-static.html)
- [mitmproxy2swagger/mitmproxy2swagger.py](mitmproxy2swagger/mitmproxy2swagger.py)

</details>



The Two-Pass Workflow is a core feature of mitmproxy2swagger that enables accurate and selective API documentation generation from captured network traffic. Rather than trying to guess which endpoints to include in your API specification, this approach puts you in control of what gets documented while automating the technical details extraction.

For information about available configuration options, see [Configuration Options](#3.2).

## Overview

The Two-Pass Workflow operates as follows:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "mitmproxy2swagger" as Tool
    participant "Capture File" as Flow
    participant "Swagger Schema" as Swagger
    
    User->>Tool: Run first pass with input file, API prefix
    Tool->>Flow: Read captured HTTP requests
    Flow-->>Tool: Return flows
    
    Note over Tool: First Pass Processing
    Tool->>Tool: Extract potential API paths
    Tool->>Tool: Generate path templates with "ignore:" prefix
    Tool->>Swagger: Write initial schema with x-path-templates
    
    User->>Swagger: Edit schema (remove "ignore:" prefix from desired paths)
    
    User->>Tool: Run second pass with same parameters
    Tool->>Flow: Read captured HTTP requests again
    Flow-->>Tool: Return flows
    Tool->>Swagger: Read edited schema
    
    Note over Tool: Second Pass Processing
    Tool->>Tool: For each flow matching selected paths:
    Tool->>Tool: Extract parameters, bodies, schemas
    Tool->>Swagger: Generate detailed endpoint specifications
    
    Swagger-->>User: Final OpenAPI specification
```

This approach separates the endpoint identification (first pass) from the detailed documentation generation (second pass), giving you complete control over which endpoints to include.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:59-106](), [README.md:59-110]()

## First Pass: Initial Schema Generation

The first pass analyzes captured network traffic to identify potential API endpoints.

### Path Detection Process

```mermaid
flowchart TD
    A["Captured URL (e.g., /users/123)"] --> B["Strip API Prefix"]
    B --> C["Process Path"]
    
    C --> D{"Contains numeric segments?"}
    D -- "Yes" --> E["Generate parameter suggestion (/users/{id})"]
    D -- "No" --> F["Keep original path"]
    
    E --> G["Add with 'ignore:' prefix"]
    F --> G
    
    G --> H["Add to x-path-templates section"]
    
    subgraph "Key Functions"
        I["strip_query_string"] --> J["is_param"]
        J --> K["path_to_regex"]
    end
```

When processing a URL like `/users/123/profile`:

1. The tool checks for numeric-only segments using `is_param`
2. If found, it generates a parameterized version like `/users/{id}/profile`
3. Both the original and parameterized paths are added to the schema with an `ignore:` prefix

### Output Format

After the first pass, your schema file will contain a section like this:

```yaml
x-path-templates:
  # Remove the ignore: prefix to generate an endpoint with its URL
  # Lines that are closer to the top take precedence, the matching is greedy
  - ignore:/users/{id}
  - ignore:/users/123
  - ignore:/products
  - ignore:/products/{id}/reviews
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:374-405](), [mitmproxy2swagger/mitmproxy2swagger.py:162-173]()

## Between Passes: User Editing

Your job between passes is to edit the schema file to select which endpoints to include.

### Removing the "ignore:" Prefix

Open the generated YAML file and remove the `ignore:` prefix from paths you want to include:

Before:
```yaml
x-path-templates:
  - ignore:/users/{id}
  - ignore:/users/123
  - ignore:/products
```

After:
```yaml
x-path-templates:
  - /users/{id}
  - ignore:/users/123
  - /products
```

This tells mitmproxy2swagger to generate documentation for `/users/{id}` and `/products` endpoints, but not for `/users/123`.

### Path Precedence

The order of paths in `x-path-templates` matters:
- Templates are processed from top to bottom
- The first matching template is used (greedy matching)
- More specific templates should be placed above general ones

For example, to correctly handle both user settings and general user data:
```yaml
- /users/{id}/settings  # More specific, should be first
- /users/{id}           # More general
```

Sources: [README.md:81-94](), [mitmproxy2swagger/mitmproxy2swagger.py:410-431]()

## Second Pass: Detailed Specification Generation

The second pass generates the detailed OpenAPI specification for your selected paths.

### Component Extraction

During this pass, mitmproxy2swagger:

1. Processes each captured request again
2. For each request matching a selected path template:
   - Extracts path, query, and header parameters
   - Processes request bodies (JSON, form data, or MessagePack)
   - Extracts response bodies and status codes
   - Generates appropriate schemas for each component

```mermaid
flowchart TD
    A["Captured HTTP Flow"] --> B["Match to Path Template"]
    B --> C{"Match Found?"}
    
    C -- "Yes" --> D["Extract Components"]
    C -- "No" --> Z["Ignore Flow"]
    
    D --> E["URL Parameters"]
    D --> F["Request Body"]
    D --> G["Response Details"]
    
    E --> H["Generate OpenAPI Components"]
    F --> H
    G --> H
    
    subgraph "Component Processing" 
        F --> F1["Parse JSON"]
        F --> F2["Parse MessagePack"]
        F --> F3["Parse Form Data"]
        G --> G1["Response Schema"]
        G --> G2["Status Codes"]
    end
```

The tool automatically infers data types and structures from the captured traffic, creating appropriate schema definitions.

### Generated Information

For each API endpoint, mitmproxy2swagger extracts and documents:

| Component | Source | OpenAPI Location |
|-----------|--------|------------------|
| Path Parameters | URL path segments | `parameters` array with `in: path` |
| Query Parameters | URL query string | `parameters` array with `in: query` |
| Request Body | HTTP request body | `requestBody` object |
| Response Body | HTTP response body | `responses` object keyed by status code |
| Content Types | Content-Type headers | `content` media type objects |

If you included the `--examples` flag, example request and response data will also be included.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:179-199](), [mitmproxy2swagger/mitmproxy2swagger.py:201-332]()

## Advanced Usage

### Custom Parameter Detection

By default, mitmproxy2swagger identifies numeric path segments as parameters, but you can customize this with the `--param-regex` option:

```bash
mitmproxy2swagger -i flows.mitm -o openapi.yaml -p https://api.example.com \
  --param-regex "[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
```

This example would detect UUID-format strings as parameters in path segments.

### Parameter Suppression

If you only want parameterized paths (not the original paths with specific IDs), use the `--suppress-params` flag:

```bash
mitmproxy2swagger -i flows.mitm -o openapi.yaml -p https://api.example.com --suppress-params
```

This will only include templates like `/users/{id}` in the output, not `/users/123`.

### Including Examples and Headers

To include example data and header information:

```bash
mitmproxy2swagger -i flows.mitm -o openapi.yaml -p https://api.example.com --examples --headers
```

Note: These options might include sensitive information in your API documentation.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:83-105](), [README.md:96-110]()

## Implementation Details

The two-pass workflow is implemented in the `main()` function at [mitmproxy2swagger/mitmproxy2swagger.py:59-439]().

During both passes:
1. The tool loads the capture file and processes each request
2. In the first pass, it generates path templates with the `ignore:` prefix
3. In the second pass, it checks if each request matches a selected template
4. When a match is found, it extracts detailed information and adds it to the schema

The key difference between passes is determined by which path templates exist in the schema without the `ignore:` prefix.

```python
# Simplified pseudocode of the two-pass workflow
def process_request(request, path_templates, swagger):
    url = strip_api_prefix(request.url)
    
    # Find matching template
    match = None
    for template in path_templates:
        if matches(url, template):
            match = template
            break
    
    if match:
        # Extract and add data to swagger schema
        add_parameters(swagger, match, request)
        add_request_body(swagger, match, request)
        add_response(swagger, match, request)
    else:
        # Add to new templates (first pass)
        add_to_templates(url)
```

The workflow is designed to be iterative - you can run multiple captures and merges, progressively building a complete API specification.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:179-199](), [mitmproxy2swagger/mitmproxy2swagger.py:374-431]()

## Benefits and Use Cases

The Two-Pass Workflow offers significant advantages:

1. **Selective Documentation**: You decide exactly which endpoints to include
2. **Parameter Identification**: Path parameters are correctly identified and templated
3. **Accurate Schemas**: Generated schemas reflect actual API usage
4. **Iterative Refinement**: Run multiple captures to build a complete specification
5. **Collaborative Editing**: Edit the intermediary schema file as a team

This approach is particularly valuable when:
- Documenting legacy APIs with no existing specifications
- Verifying accuracy of existing API documentation
- Exploring third-party APIs to understand their structure
- Creating client SDKs based on actual API usage

By combining automation with human judgment, mitmproxy2swagger strikes the right balance between efficiency and accuracy.

Sources: [README.md:7-14](), [mitmproxy2swagger/mitmproxy2swagger.py:410-435]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/export_har_button.png](docs/export_har_button.png)
- [docs/video.mp4](docs/video.mp4)
- [example_outputs/lisek-static.html](example_outputs/lisek-static.html)
- [mitmproxy2swagger/mitmproxy2swagger.py](mitmproxy2swagger/mitmproxy2swagger.py)

</details>



## Introduction

mitmproxy2swagger provides a range of configuration options that control how network traffic captures are converted into OpenAPI specifications. This page documents these options and explains how they affect the conversion process.

For information about the two-pass workflow that uses these options, see [Two-Pass Workflow](#3.1).

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:59-106]()

## Command-line Arguments

The tool is configured primarily through command-line arguments. Here are all available options:

| Option | Long Form | Required | Default | Description |
|--------|-----------|----------|---------|-------------|
| `-i` | `--input` | Yes | - | Input capture file path (mitmproxy flow or HAR) |
| `-o` | `--output` | Yes | - | Output OpenAPI schema file path (.yaml) |
| `-p` | `--api-prefix` | Yes | - | Base URL of the API |
| `-e` | `--examples` | No | `false` | Include examples in schema |
| `-hd` | `--headers` | No | `false` | Include headers in schema |
| `-f` | `--format` | No | Auto | Override input format (`flow`/`har`) |
| `-r` | `--param-regex` | No | `[0-9]+` | Regex for parameter detection |
| `-s` | `--suppress-params` | No | `false` | Exclude original parameter paths |

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:63-105](), [README.md:60-66](), [README.md:100-110]()

## Input Configuration Options

### Input File Types

mitmproxy2swagger supports two types of input files:

1. **mitmproxy Flow Files**: Files saved from mitmproxy or mitmweb
2. **HAR Files**: HTTP Archive files exported from browser DevTools

The tool automatically detects the file type based on content analysis.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:48-56](), [README.md:35-121]()

### Format Auto-detection

Format detection is implemented in the `detect_input_format` function, which compares heuristic scores from `har_archive_heuristic` and `mitmproxy_dump_file_huristic` to determine the most likely file type.

```mermaid
flowchart TD
    A["detect_input_format()"] --> B["har_archive_heuristic()"]
    A --> C["mitmproxy_dump_file_huristic()"]
    B --> D["Compare scores"]
    C --> D
    D --> |"HAR score higher"| E["HarCaptureReader"]
    D --> |"mitmproxy score higher"| F["MitmproxyCaptureReader"]
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:48-56]()

### Manual Format Specification

If auto-detection fails, you can use the `-f` or `--format` option to explicitly specify the input format:

```bash
# For mitmproxy flow files
mitmproxy2swagger -i capture.flow -o schema.yaml -p https://api.example.com -f flow

# For HAR files
mitmproxy2swagger -i capture.har -o schema.yaml -p https://api.example.com -f har
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:119-124](), [README.md:120-121]()

## API Path Configuration Options

### API Prefix

The API prefix (`-p`, `--api-prefix`) is a required option that specifies the base URL of the API. It serves several purposes:

1. Filters relevant requests from the capture
2. Removes the prefix from URLs to create clean paths
3. Configures the `servers` section in the OpenAPI document

For example, if your API makes requests to:
```
https://api.example.com/v1/users
https://api.example.com/v1/products
```

You would set the API prefix to `https://api.example.com/v1`.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:75](), [mitmproxy2swagger/mitmproxy2swagger.py:147-157](), [README.md:71-79]()

### Path Parameter Detection

When processing API paths, mitmproxy2swagger identifies path segments that appear to be parameters (like IDs) and suggests parameterized versions of those paths.

For example, a path like `/users/123/profile` would be automatically suggested as `/users/{id}/profile`.

```mermaid
flowchart TD
    A["Original Path:<br/>/users/123/profile"] --> B["is_param() check<br/>on each segment"]
    B --> C["Parameterize matching segments"]
    C --> D["Suggested Path:<br/>/users/{id}/profile"]
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:374-405](), [README.md:82-93]()

### Parameter Regex

The parameter detection uses a regular expression specified by the `-r` or `--param-regex` option. By default, it matches any sequence of digits (`[0-9]+`).

You can customize this to match different parameter patterns:

```bash
# Match UUIDs
mitmproxy2swagger -i capture.flow -o schema.yaml -p https://api.example.com \
  -r "[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
```

The regex pattern is compiled and used in the `is_param` function to determine if a path segment should be treated as a parameter.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:95-99](), [mitmproxy2swagger/mitmproxy2swagger.py:374-375]()

### Suppressing Original Paths

By default, both original paths (e.g., `/users/123/profile`) and parameterized paths (e.g., `/users/{id}/profile`) are included in the output.

The `-s` or `--suppress-params` option removes the original paths, keeping only the parameterized versions:

```bash
mitmproxy2swagger -i capture.flow -o schema.yaml -p https://api.example.com -s
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:100-105](), [mitmproxy2swagger/mitmproxy2swagger.py:404-405]()

## Schema Content Options

### Including Examples

The `-e` or `--examples` option adds request and response examples to the generated schema:

```bash
mitmproxy2swagger -i capture.flow -o schema.yaml -p https://api.example.com -e
```

While examples provide valuable documentation, they may contain sensitive information such as tokens, passwords, or personal data. Use this option with caution in production environments.

When enabled, examples are included in:
- `requestBody.content.<type>.example` for request bodies
- `responses.<code>.content.<type>.example` for response bodies

Examples are processed by the `limit_example_size` function to prevent excessive schema sizes.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:77-81](), [mitmproxy2swagger/mitmproxy2swagger.py:282-284](), [mitmproxy2swagger/mitmproxy2swagger.py:320-322](), [README.md:109-110]()

### Including Headers

The `-hd` or `--headers` option adds request and response headers to the schema:

```bash
mitmproxy2swagger -i capture.flow -o schema.yaml -p https://api.example.com -hd
```

Like examples, headers may contain sensitive information such as authentication tokens. When enabled, headers are included in:
- Request parameters with `in: header`
- `responses.<code>.headers` for response headers

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:82-87](), [mitmproxy2swagger/mitmproxy2swagger.py:217-229](), [mitmproxy2swagger/mitmproxy2swagger.py:324-326](), [README.md:110]()

## Command-line Options Processing Flow

The following diagram illustrates how command-line arguments are processed throughout the mitmproxy2swagger code:

```mermaid
flowchart TD
    A["main()"] --> B["parse_args()"]
    B --> C["args object"]
    
    C --> D["detect_input_format()"]
    C --> E["Process captured requests"]
    
    D --> |"args.input, args.format"| F["CaptureReader selection"]
    F --> G["captured_requests()"]
    
    G --> |"args.api_prefix"| H["Filter relevant requests"]
    H --> |"args.param_regex"| I["Detect parameters via is_param()"]
    
    I --> J["Generate path templates"]
    J --> |"args.suppress_params"| K["Filter templates"]
    
    K --> L["Build OpenAPI schema"]
    
    L --> |"args.examples"| M["Add examples"]
    L --> |"args.headers"| N["Add header parameters"]
    
    M --> O["Final OpenAPI schema"]
    N --> O
    
    O --> P["Write to args.output file"]
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:59-439]()

## Configuration Impact on Output Schema

This diagram shows which parts of the OpenAPI schema are affected by each configuration option:

```mermaid
flowchart TD
    A["OpenAPI Schema"] --> B["paths object"]
    A --> C["servers array"]
    A --> D["x-path-templates array"]
    
    B --> E["path items"]
    E --> F["operations"]
    
    F --> G["parameters array"]
    F --> H["requestBody object"]
    F --> I["responses object"]
    
    H --> J["content object"]
    I --> K["content object"]
    I --> L["headers object"]
    
    M["api_prefix option"] -->|"Configures"| C
    M -->|"Filters paths"| B
    
    N["param_regex option"] -->|"Transforms paths"| B
    N -->|"Populates"| D
    
    O["suppress_params option"] -->|"Filters"| D
    
    P["examples option"] -->|"Adds to"| J
    P -->|"Adds to"| K
    
    Q["headers option"] -->|"Adds to"| G
    Q -->|"Adds to"| L
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:138-162](), [mitmproxy2swagger/mitmproxy2swagger.py:202-332](), [mitmproxy2swagger/mitmproxy2swagger.py:410-431]()

## Example Usage Scenarios

### Basic Usage

```bash
mitmproxy2swagger -i capture.flow -o schema.yaml -p https://api.example.com
```

### Complete Configuration

```bash
mitmproxy2swagger -i capture.flow -o schema.yaml -p https://api.example.com \
  -e -hd -r "[a-zA-Z0-9]+" -s -f flow
```

### Two-Pass Workflow with Different Options

**First Pass** (identify paths):
```bash
mitmproxy2swagger -i capture.flow -o schema.yaml -p https://api.example.com
```

**Edit schema**: Remove `ignore:` prefix from paths you want to include

**Second Pass** (add details):
```bash
mitmproxy2swagger -i capture.flow -o schema.yaml -p https://api.example.com -e -hd
```

Sources: [README.md:59-110]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy2swagger/mitmproxy2swagger.py](mitmproxy2swagger/mitmproxy2swagger.py)
- [mitmproxy2swagger/swagger_util.py](mitmproxy2swagger/swagger_util.py)
- [mitmproxy2swagger/testing_util.py](mitmproxy2swagger/testing_util.py)

</details>



This document provides a technical overview of the core architecture of mitmproxy2swagger, explaining the main components, their interactions, and the system's overall design. For detailed information about the conversion process, refer to [Main Conversion Process](#4.1); for input format handling, see [Input Format Handlers](#4.2); and for schema generation details, see [Schema Generation](#4.3).

## System Overview

mitmproxy2swagger is designed to transform HTTP traffic captures into OpenAPI/Swagger specifications. The system operates on a unique two-pass workflow that enables users to first identify potential API endpoints and then generate detailed schema information for selected endpoints.

```mermaid
flowchart TB
    subgraph "Input Sources"
        flow["mitmproxy Flow Files"]
        har["HAR Files"]
    end
    
    subgraph "Capture Readers"
        mitmreader["MitmproxyCaptureReader"]
        harreader["HarCaptureReader"]
    end
    
    subgraph "Core Processing"
        main["main() Function"]
        path_processing["Path Template Processing"]
        schema_generation["Schema Generation"]
    end
    
    subgraph "Utilities"
        swagger_util["swagger_util Functions"]
        progress["Progress Reporting"]
    end
    
    subgraph "Output"
        yaml["OpenAPI/Swagger YAML"]
    end
    
    flow --> mitmreader
    har --> harreader
    mitmreader --> main
    harreader --> main
    main --> path_processing
    path_processing --> schema_generation
    schema_generation --> swagger_util
    swagger_util --> schema_generation
    main --> progress
    schema_generation --> yaml
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:59-435](), [mitmproxy2swagger/swagger_util.py:1-187]()

## Core Components

The architecture consists of four main components:

1. **Main Module (`mitmproxy2swagger.py`)**: Orchestrates the entire conversion process
2. **Capture Readers**: Parse different input formats (mitmproxy flows, HAR files)
3. **Swagger Utilities (`swagger_util.py`)**: Create and manipulate OpenAPI/Swagger schemas
4. **Output Generation**: Produce the final OpenAPI specification

### Main Module

The main module is centered around the `main()` function in `mitmproxy2swagger.py`, which:

- Parses command-line arguments
- Detects input format automatically or uses specified format
- Manages the two-pass workflow
- Processes HTTP flows to extract API information
- Generates path templates and parameters
- Handles schema creation and update

```mermaid
classDiagram
    class main {
        +parse_arguments()
        +detect_input_format()
        +load_existing_swagger()
        +process_captured_requests()
        +generate_path_templates()
        +save_swagger_file()
    }
    
    class path_to_regex {
        +convert_path_template_to_regex()
    }
    
    class strip_query_string {
        +remove_query_parameters()
    }
    
    class detect_input_format {
        +determine_capture_file_type()
        +return_appropriate_reader()
    }
    
    main --> path_to_regex: uses
    main --> strip_query_string: uses
    main --> detect_input_format: uses
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:59-435](), [mitmproxy2swagger/mitmproxy2swagger.py:25-31](), [mitmproxy2swagger/mitmproxy2swagger.py:34-36](), [mitmproxy2swagger/mitmproxy2swagger.py:48-56]()

### Capture Readers

The system supports two types of input formats through dedicated reader classes:

- **MitmproxyCaptureReader**: Reads and parses mitmproxy flow files
- **HarCaptureReader**: Reads and parses HAR files

Both implement a common interface with methods like `captured_requests()`, `get_matching_url()`, and `get_request_body()`.

The format detection is handled by the `detect_input_format()` function which uses heuristics to determine the type of the input file.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:18-22](), [mitmproxy2swagger/mitmproxy2swagger.py:48-56]()

### Swagger Utilities

The `swagger_util.py` module provides essential functions for creating OpenAPI components:

| Function | Purpose |
|----------|---------|
| `path_template_to_endpoint_name()` | Generates human-readable endpoint names from path templates |
| `url_to_params()` | Extracts path and query parameters from URLs |
| `request_to_headers()` | Converts request headers to OpenAPI parameter objects |
| `response_to_headers()` | Converts response headers to OpenAPI header objects |
| `value_to_schema()` | Infers JSON Schema from values (recursive) |
| `limit_example_size()` | Limits the size of examples in the schema |

These utilities handle the complex task of inferring schemas from observed values, which is a key part of generating accurate API documentation.

Sources: [mitmproxy2swagger/swagger_util.py:20-46](), [mitmproxy2swagger/swagger_util.py:49-81](), [mitmproxy2swagger/swagger_util.py:84-110](), [mitmproxy2swagger/swagger_util.py:113-146](), [mitmproxy2swagger/swagger_util.py:169-186]()

## Two-Pass Architecture

A distinctive feature of mitmproxy2swagger is its two-pass architecture, which allows for user intervention between passes:

```mermaid
sequenceDiagram
    participant User
    participant Main as "main() Function"
    participant Reader as "Capture Reader"
    participant SchemaGen as "Schema Generation"
    
    Note over User, SchemaGen: First Pass
    User->>Main: Run with input file
    Main->>Reader: Read captured requests
    Reader-->>Main: Return HTTP flows
    Main->>SchemaGen: Extract potential paths
    Main->>User: Generate initial schema with "ignore:" prefixes
    
    Note over User, SchemaGen: User Intervention
    User->>User: Edit schema (remove "ignore:" prefixes)
    
    Note over User, SchemaGen: Second Pass
    User->>Main: Run again with same parameters
    Main->>Reader: Read captured requests
    Reader-->>Main: Return HTTP flows
    Main->>SchemaGen: Process only selected paths
    SchemaGen-->>User: Final OpenAPI specification
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:176-177](), [mitmproxy2swagger/mitmproxy2swagger.py:410-431](), [mitmproxy2swagger/testing_util.py:23-74]()

### First Pass

During the first pass:

1. The tool processes all HTTP requests that match the API prefix
2. It identifies unique path patterns and generates path templates
3. For paths with numeric segments, it suggests parameter placeholders
4. All potential paths are added to the schema under `x-path-templates` with an `ignore:` prefix
5. The initial schema is written to the output file

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:164-177](), [mitmproxy2swagger/mitmproxy2swagger.py:374-405]()

### User Intervention

After the first pass, the user edits the generated schema:

1. Removes the `ignore:` prefix from paths they want to include
2. May adjust parameter names or path structures
3. May add additional metadata to the schema

Sources: [mitmproxy2swagger/testing_util.py:49-52]()

### Second Pass

During the second pass:

1. The tool loads the edited schema
2. It processes the same HTTP flows again
3. For each path template that no longer has the `ignore:` prefix, it:
   - Extracts parameters from the URL
   - Parses request and response bodies
   - Infers schemas for request/response data
   - Adds examples if requested
   - Generates complete endpoint documentation

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:179-333]()

## Data Flow Architecture

The data flow through the system follows these steps:

```mermaid
flowchart TD
    subgraph "Input"
        A["HTTP Captures\n(Flow/HAR)"]
    end
    
    subgraph "Processing"
        B["CaptureReader.captured_requests()"]
        C["Extract URL & Method"]
        D["Match Against Templates"]
        E["Extract Parameters"]
        F["Parse Request/Response Bodies"]
        G["Generate Schemas"]
    end
    
    subgraph "Schema Components"
        H["Path Items"]
        I["Parameters"]
        J["Request Bodies"]
        K["Response Bodies"]
        L["Examples"]
    end
    
    subgraph "Output"
        M["OpenAPI YAML"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> I
    F --> G
    G --> J
    G --> K
    F --> L
    
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
```

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:178-333](), [mitmproxy2swagger/swagger_util.py:49-81](), [mitmproxy2swagger/swagger_util.py:113-146]()

### Request Processing

For each request, the system:

1. Extracts the URL and checks if it matches the API prefix
2. Strips the query string and checks if the path matches any path templates
3. If it matches, processes the request to extract:
   - Path parameters (based on path template)
   - Query parameters (from the URL)
   - Headers (if requested)
   - Request body (parsed as JSON, msgpack, or form data)
   - Response body and status code

This information is then used to update the OpenAPI specification with detailed endpoint documentation.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:179-290]()

### Schema Inference

One of the most complex parts of the system is schema inference, which is handled primarily by the `value_to_schema()` function. This function:

1. Recursively analyzes JSON/msgpack structures
2. Determines appropriate types for values
3. Handles arrays, objects, primitives, and null values
4. Detects special patterns like UUID keys and numeric keys
5. Builds OpenAPI schema components based on the analyzed data

Sources: [mitmproxy2swagger/swagger_util.py:113-146]()

## Technical Design Decisions

Several key design decisions shape the architecture:

### Automatic Format Detection

The system automatically detects input formats using heuristics, allowing it to work with different capture formats without explicit configuration.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:48-56]()

### Parameter Identification

For path segments that appear to be parameters (e.g., numeric IDs), the system suggests parameter placeholders. This is controlled by a configurable regex pattern.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:374-405]()

### Two-Pass Workflow

The two-pass workflow allows for user curation of endpoints, preventing the generation of schemas for unintended or irrelevant endpoints.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:410-431]()

### Schema Inference

Rather than requiring manual schema definition, the system infers schemas from actual request/response data, making it more practical for documenting existing APIs.

Sources: [mitmproxy2swagger/swagger_util.py:113-146]()

## Integration Points

The core components integrate with:

1. **Command-line Interface**: The main entry point for users
2. **File System**: For reading input files and writing output schemas
3. **mitmproxy/HAR Data Structures**: For parsing captured HTTP traffic
4. **ruamel.yaml**: For YAML manipulation with comment preservation
5. **msgpack**: For parsing MessagePack-encoded payloads

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:13-17](), [mitmproxy2swagger/mitmproxy2swagger.py:116-116](), [mitmproxy2swagger/mitmproxy2swagger.py:133-136]()

## Conclusion

The core architecture of mitmproxy2swagger is designed around a flexible two-pass workflow that enables accurate API documentation generation from captured HTTP traffic. By automatically inferring path templates, parameters, and schemas from actual requests and responses, it provides a practical solution for documenting APIs without requiring manual schema creation.

The clean separation between capture reading, schema generation, and output production makes the system extensible and maintainable, allowing for future enhancements and additional input/output formats.

---

# Page: Main Conversion Process

# Main Conversion Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy2swagger/mitmproxy2swagger.py](mitmproxy2swagger/mitmproxy2swagger.py)
- [mitmproxy2swagger/swagger_util.py](mitmproxy2swagger/swagger_util.py)
- [mitmproxy2swagger/testing_util.py](mitmproxy2swagger/testing_util.py)

</details>



This document explains the core conversion process that transforms captured network traffic (from mitmproxy flow files or HAR files) into OpenAPI/Swagger specifications in mitmproxy2swagger. For information about input format handlers specifically, see [Input Format Handlers](#4.2). For details on schema generation, see [Schema Generation](#4.3).

## Overview

The main conversion process in mitmproxy2swagger follows a unique two-pass workflow that enables precise control over which API endpoints are documented. The process extracts API endpoints, parameters, request/response bodies, and other metadata from captured network traffic to generate a structured OpenAPI specification.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:59-106]()

## Conversion Workflow

```mermaid
flowchart TD
    subgraph "First Pass"
        A[["main()"]] --> B["Parse arguments"]
        B --> C["Load or create swagger schema"]
        C --> D["Process captured requests"]
        D --> E["Extract potential API paths"]
        E --> F["Generate path templates with ignore: prefix"]
        F --> G["Save initial schema"]
    end
    
    subgraph "User Action"
        G --> H["User edits schema and removes ignore: prefix\nfrom paths they want to document"]
    end
    
    subgraph "Second Pass"
        H --> I["Run mitmproxy2swagger again"]
        I --> J["Process captured requests again"]
        J --> K["Extract detailed info for selected paths"]
        K --> L["Generate complete OpenAPI spec"]
    end
```

The conversion process operates in two passes, with user intervention in between. This approach allows users to control which API endpoints are documented.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:59-436](), [mitmproxy2swagger/testing_util.py:23-74]()

## Input Processing

The first step in the conversion process is reading and processing the input files. The tool automatically detects whether the input is a mitmproxy flow file or a HAR file using heuristic functions.

```mermaid
flowchart LR
    A["Input File"] --> B["detect_input_format()"]
    B --> C{"File type?"}
    C -->|"mitmproxy flow"| D["MitmproxyCaptureReader"]
    C -->|"HAR file"| E["HarCaptureReader"]
    D --> F["captured_requests()"]
    E --> F
    F --> G["HTTP Flows"]
```

The input processing stage:
1. Detects the input format using heuristics
2. Initializes the appropriate capture reader
3. Extracts HTTP flows from the input file

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:48-56](), [mitmproxy2swagger/mitmproxy2swagger.py:118-124]()

## Path and Endpoint Extraction

Once the HTTP flows are extracted, the tool processes each request to identify API endpoints and path templates.

```mermaid
flowchart TD
    A["HTTP Flow"] --> B["Extract URL matching API prefix"]
    B --> C{"URL matches\nAPI prefix?"}
    C -->|"No"| D["Skip request"]
    C -->|"Yes"| E["Extract path and method"]
    E --> F{"Path matches\nexisting template?"}
    F -->|"Yes"| G["Process endpoint details"]
    F -->|"No"| H["Add to new_path_templates"]
    
    subgraph "Path Parameter Detection"
        I["Process new_path_templates"] --> J["Check for numeric segments"]
        J --> K{"Contains numeric\nsegments?"}
        K -->|"Yes"| L["Generate parameterized path template"]
        K -->|"No"| M["Keep original path"]
        L --> N["Add with ignore: prefix"]
        M --> N
    end
```

During this stage, the tool:
1. Extracts URLs that match the specified API prefix
2. Identifies path templates (URL patterns)
3. Detects potential path parameters (numeric segments that could be IDs)
4. Generates parameterized path templates

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:178-199](), [mitmproxy2swagger/mitmproxy2swagger.py:374-406]()

## Request and Response Processing

For each identified API endpoint, the tool extracts detailed information from requests and responses.

### Parameter Extraction

Parameters are extracted from both the URL path and query string.

```mermaid
flowchart TD
    A["URL and Path Template"] --> B["url_to_params()"]
    B --> C["Extract path parameters"]
    C --> D["Extract query parameters"]
    D --> E["Generate OpenAPI parameter objects"]
```

Sources: [mitmproxy2swagger/swagger_util.py:50-81]()

### Request Body Processing

```mermaid
flowchart TD
    A["Request Body"] --> B{"Content type?"}
    B -->|"JSON"| C["Parse as JSON"]
    B -->|"MessagePack"| D["Parse as MessagePack"]
    B -->|"Form Data"| E["Parse as form data"]
    C --> F["value_to_schema()"]
    D --> F
    E --> F
    F --> G["Generate request schema"]
```

For non-GET requests, the tool attempts to parse the request body as:
1. JSON
2. MessagePack
3. Form data (application/x-www-form-urlencoded)

It then generates an appropriate schema based on the content type and structure.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:231-289](), [mitmproxy2swagger/swagger_util.py:113-146]()

### Response Body Processing

```mermaid
flowchart TD
    A["Response Body"] --> B{"Content type?"}
    B -->|"JSON"| C["Parse as JSON"]
    B -->|"MessagePack"| D["Parse as MessagePack"]
    C --> E["value_to_schema()"]
    D --> E
    E --> F["Generate response schema"]
    F --> G["Add status code and description"]
```

The response processing is similar to request processing, with the tool attempting to parse the response body and generate an appropriate schema.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:291-332](), [mitmproxy2swagger/swagger_util.py:113-146]()

## Schema Generation

The schema generation process converts the extracted information into OpenAPI/Swagger components.

### Path Template to Endpoint Name

```mermaid
flowchart LR
    A["Path Template + HTTP Method"] --> B["path_template_to_endpoint_name()"]
    B --> C["Split path into segments"]
    C --> D["Extract parameters"]
    D --> E["Identify verb segments"]
    E --> F["Generate human-readable name"]
```

The tool generates human-readable endpoint names from path templates (e.g., `POST /api/v1/things/{id}/create` becomes `POST create thing by id`).

Sources: [mitmproxy2swagger/swagger_util.py:20-46]()

### Value to Schema Conversion

The `value_to_schema()` function is crucial for converting JSON/MessagePack values to OpenAPI schemas.

```mermaid
flowchart TD
    A["JSON/MessagePack Value"] --> B{"Type?"}
    B -->|"Number"| C["number schema"]
    B -->|"Boolean"| D["boolean schema"]
    B -->|"String"| E["string schema"]
    B -->|"Array"| F["array schema"]
    B -->|"Object"| G["object schema"]
    B -->|"null"| H["nullable object schema"]
    
    F --> I["Process array items"]
    G --> J["Process object properties"]
    
    J --> K{"All keys numeric\nor UUID?"}
    K -->|"Yes"| L["additionalProperties schema"]
    K -->|"No"| M["properties schema"]
```

This function recursively processes complex data structures to generate accurate OpenAPI schemas.

Sources: [mitmproxy2swagger/swagger_util.py:113-146]()

## Output Generation

The final step is generating the OpenAPI specification in YAML format.

```mermaid
flowchart TD
    A["Processed API Data"] --> B["Create or update swagger object"]
    B --> C["Add servers information"]
    C --> D["Add paths and endpoints"]
    D --> E["Add x-path-templates with comments"]
    E --> F["Write YAML file"]
```

The tool:
1. Creates or updates a swagger object with all the processed information
2. Adds server information based on the API prefix
3. Adds paths, methods, parameters, request/response schemas
4. Adds `x-path-templates` with comments for user editing
5. Writes the final YAML file

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:410-434]()

## Key Data Structures

The following table shows the primary data structures used in the conversion process:

| Data Structure | Description | Source |
|----------------|-------------|--------|
| `swagger` | The main OpenAPI specification object | [mitmproxy2swagger.py:138-146]() |
| `path_templates` | List of API path templates | [mitmproxy2swagger.py:165-172]() |
| `new_path_templates` | Newly discovered API paths | [mitmproxy2swagger.py:175-176]() |
| `params` | OpenAPI parameter objects | [swagger_util.py:54-80]() |
| `content_to_set` | Request body content specification | [mitmproxy2swagger.py:274-284]() |
| `resp_data_to_set` | Response specification | [mitmproxy2swagger.py:311-323]() |

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:138-434](), [mitmproxy2swagger/swagger_util.py:50-81]()

## Error Handling

The conversion process includes error handling for common issues:

```mermaid
flowchart TD
    A["Process HTTP flows"] --> B{"Exception?"}
    B -->|"FlowReadException"| C["Show flow file corrupted message"]
    B -->|"ValueError"| D["Show parsing error message"]
    B -->|"No"| E["Continue processing"]
    
    C --> F["Suggest format override"]
    D --> F
    F --> G["Exit with error code"]
```

The tool handles:
1. Flow file corruption errors
2. Value parsing errors
3. Input format detection issues

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:350-372]()

## Integration with Command Line Interface

The conversion process is initiated through the command line interface, which provides various options to control the conversion.

| Option | Description | Impact on Conversion Process |
|--------|-------------|------------------------------|
| `-i/--input` | Input file path | Determines the source of HTTP flows |
| `-o/--output` | Output file path | Where the OpenAPI spec is written |
| `-p/--api-prefix` | API URL prefix | Filters which requests are processed |
| `-e/--examples` | Include examples | Adds example request/response data |
| `-hd/--headers` | Include headers | Adds header information to the spec |
| `-r/--param-regex` | Parameter regex | Controls path parameter detection |
| `-s/--suppress-params` | Suppress original paths | Only includes parameterized paths |

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:60-106]()

## Summary

The main conversion process in mitmproxy2swagger transforms captured network traffic into OpenAPI specifications through a two-pass workflow. The first pass identifies potential API endpoints, and the second pass generates detailed documentation for the endpoints selected by the user. The process involves extracting paths, methods, parameters, and request/response bodies, inferring schemas, and generating human-readable endpoint descriptions.

Sources: [mitmproxy2swagger/mitmproxy2swagger.py:59-436](), [mitmproxy2swagger/swagger_util.py:1-187]()

---

# Page: Input Format Handlers

# Input Format Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy2swagger/har_capture_reader.py](mitmproxy2swagger/har_capture_reader.py)
- [mitmproxy2swagger/mitmproxy_capture_reader.py](mitmproxy2swagger/mitmproxy_capture_reader.py)

</details>



This document details the input format handlers in mitmproxy2swagger, which enable the tool to process different capture file formats and convert them into OpenAPI specifications. For information about the main conversion process, see [Main Conversion Process](#4.1), and for schema generation details, see [Schema Generation](#4.3).

## 1. Overview of Input Format Handlers

mitmproxy2swagger supports multiple input formats through a modular system of capture readers. Each reader is responsible for parsing a specific file format and exposing a common interface that the main conversion process can use to extract HTTP flow data.

```mermaid
graph TD
    subgraph "Input Formats"
        mitmproxy["mitmproxy Flow Files (.flow)"]
        har["HAR Files (.har)"]
    end
    
    subgraph "Format Handlers"
        mitmproxy_reader["MitmproxyCaptureReader"]
        har_reader["HarCaptureReader"]
    end
    
    subgraph "Common Interface"
        wrappers["Flow Wrappers"]
        interface["Common Access Methods:
        - get_url()
        - get_method()
        - get_request_headers()
        - get_request_body()
        - get_response_body()
        - etc."]
    end
    
    mitmproxy --> mitmproxy_reader
    har --> har_reader
    
    mitmproxy_reader --> wrappers
    har_reader --> wrappers
    
    wrappers --> interface
    
    interface --> main["Main Conversion Process"]
```

Sources: [mitmproxy2swagger/mitmproxy_capture_reader.py]()), [mitmproxy2swagger/har_capture_reader.py]())

## 2. Common Interface Architecture

Both input format handlers implement a consistent interface pattern to ensure the main conversion process can work with any supported format. This abstraction creates a clean separation between format-specific parsing and the general conversion logic.

```mermaid
classDiagram
    class "CaptureReader" {
        <<interface>>
        +__init__(file_path, progress_callback)
        +captured_requests() Iterator
        +name() String
    }
    
    class "FlowWrapper" {
        <<interface>>
        +get_url() String
        +get_matching_url(prefix) String|None
        +get_method() String
        +get_request_headers() Dict
        +get_request_body() Bytes|String|None
        +get_response_status_code() Int
        +get_response_reason() String
        +get_response_headers() Dict
        +get_response_body() Bytes|String|None
    }
    
    class "MitmproxyCaptureReader" {
        +file_path String
        +progress_callback Function|None
        +captured_requests() Iterator[MitmproxyFlowWrapper]
        +name() String
    }
    
    class "HarCaptureReader" {
        +file_path String
        +progress_callback Function|None
        +captured_requests() Iterator[HarFlowWrapper]
        +name() String
    }
    
    class "MitmproxyFlowWrapper" {
        +flow HTTPFlow
        +get_url() String
        +get_matching_url(prefix) String|None
        +get_method() String
        +get_request_headers() Dict
        +get_request_body() Bytes
        +get_response_status_code() Int
        +get_response_reason() String
        +get_response_headers() Dict
        +get_response_body() Bytes
    }
    
    class "HarFlowWrapper" {
        +flow Dict
        +get_url() String
        +get_matching_url(prefix) String|None
        +get_method() String
        +get_request_headers() Dict
        +get_request_body() String|None
        +get_response_status_code() Int
        +get_response_reason() String
        +get_response_headers() Dict
        +get_response_body() String|None
    }
    
    CaptureReader <|.. MitmproxyCaptureReader
    CaptureReader <|.. HarCaptureReader
    FlowWrapper <|.. MitmproxyFlowWrapper
    FlowWrapper <|.. HarFlowWrapper
    
    MitmproxyCaptureReader ..> MitmproxyFlowWrapper : creates
    HarCaptureReader ..> HarFlowWrapper : creates
```

Sources: [mitmproxy2swagger/mitmproxy_capture_reader.py:106-130]()), [mitmproxy2swagger/har_capture_reader.py:108-123]()), [mitmproxy2swagger/mitmproxy_capture_reader.py:41-104]()), [mitmproxy2swagger/har_capture_reader.py:40-105]())

## 3. Mitmproxy Flow Reader

The Mitmproxy Flow Reader handles binary flow files created by mitmproxy, which contain detailed HTTP transaction records.

### 3.1 Mitmproxy Flow Format Detection

The system uses a heuristic function to determine if a file is likely a mitmproxy flow file:

```python
def mitmproxy_dump_file_huristic(file_path: str) -> int:
    # Returns a score indicating likelihood the file is a mitmproxy flow file
    # Higher score = higher confidence
```

The heuristic examines:
- File name (contains "flow" or "mitmproxy")
- File content characteristics (non-ASCII characters, specific byte patterns)
- Presence of mitmproxy-specific terms like "status_code" and "regular"

Sources: [mitmproxy2swagger/mitmproxy_capture_reader.py:12-38]())

### 3.2 MitmproxyCaptureReader Implementation

The `MitmproxyCaptureReader` class reads mitmproxy flow files and yields HTTP flows wrapped in `MitmproxyFlowWrapper` objects:

```mermaid
sequenceDiagram
    participant Main as "Main Conversion Process"
    participant Reader as "MitmproxyCaptureReader"
    participant FlowReader as "mitmproxy.io.FlowReader"
    participant Wrapper as "MitmproxyFlowWrapper"
    
    Main->>Reader: Create(file_path, progress_callback)
    Main->>Reader: captured_requests()
    Reader->>FlowReader: stream()
    
    loop For each flow in stream
        FlowReader-->>Reader: HTTPFlow
        Reader->>Reader: Check if flow has response
        alt Has response
            Reader->>Wrapper: Create(flow)
            Wrapper-->>Reader: MitmproxyFlowWrapper
            Reader-->>Main: Yield wrapper
        else No response
            Reader->>Reader: Log warning and continue
        end
        Reader->>Main: Report progress
    end
```

Key features:
- Uses mitmproxy's built-in `FlowReader` to parse the binary flow format
- Filters out flows without responses
- Reports progress using the callback function
- Handles corrupted flow files gracefully

Sources: [mitmproxy2swagger/mitmproxy_capture_reader.py:106-130]())

### 3.3 MitmproxyFlowWrapper Implementation

The `MitmproxyFlowWrapper` class wraps a mitmproxy HTTP flow and provides methods to access its properties:

| Method | Description | Implementation Notes |
|--------|-------------|---------------------|
| `get_url()` | Returns the request URL | Direct access to `flow.request.url` |
| `get_matching_url(prefix)` | Returns URL if it matches prefix | Handles mitmproxy quirks with IP addresses vs. hostnames |
| `get_method()` | Returns HTTP method | Direct access to `flow.request.method` |
| `get_request_headers()` | Returns request headers | Handles multi-valued headers |
| `get_request_body()` | Returns request body | Returns raw content bytes |
| `get_response_status_code()` | Returns response status code | Direct access to `flow.response.status_code` |
| `get_response_reason()` | Returns response reason | Direct access to `flow.response.reason` |
| `get_response_headers()` | Returns response headers | Handles multi-valued headers |
| `get_response_body()` | Returns response body | Returns raw content bytes |

Sources: [mitmproxy2swagger/mitmproxy_capture_reader.py:41-104]())

## 4. HAR File Reader

The HAR (HTTP Archive) File Reader handles JSON-based HAR files that contain HTTP transaction records.

### 4.1 HAR Format Detection

The system uses a heuristic function to determine if a file is likely a HAR file:

```python
def har_archive_heuristic(file_path: str) -> int:
    # Returns a score indicating likelihood the file is a HAR file
    # Higher score = higher confidence
```

The heuristic examines:
- File extension (.har)
- File content characteristics (ASCII-only, JSON structure)
- Presence of HAR-specific terms like "WebInspector", "Firefox", "entries", and "version"

Sources: [mitmproxy2swagger/har_capture_reader.py:10-37]())

### 4.2 HarCaptureReader Implementation

The `HarCaptureReader` class reads HAR files and yields HTTP flows wrapped in `HarFlowWrapper` objects:

```mermaid
sequenceDiagram
    participant Main as "Main Conversion Process"
    participant Reader as "HarCaptureReader"
    participant JsonStream as "json_stream"
    participant Wrapper as "HarFlowWrapper"
    
    Main->>Reader: Create(file_path, progress_callback)
    Main->>Reader: captured_requests()
    Reader->>JsonStream: load(file)
    
    loop For each entry in data["log"]["entries"]
        JsonStream-->>Reader: entry (dict)
        Reader->>Wrapper: Create(entry)
        Wrapper-->>Reader: HarFlowWrapper
        Reader-->>Main: Yield wrapper
        Reader->>Main: Report progress
    end
```

Key features:
- Uses `json_stream` to parse the HAR file efficiently without loading the entire file into memory
- Reports progress using the callback function
- Handles the HAR format structure where HTTP entries are in `log.entries`

Sources: [mitmproxy2swagger/har_capture_reader.py:108-123]())

### 4.3 HarFlowWrapper Implementation

The `HarFlowWrapper` class wraps a HAR entry object and provides methods to access its properties:

| Method | Description | Implementation Notes |
|--------|-------------|---------------------|
| `get_url()` | Returns the request URL | Direct access to `flow["request"]["url"]` |
| `get_matching_url(prefix)` | Returns URL if it matches prefix | Simple prefix checking |
| `get_method()` | Returns HTTP method | Direct access to `flow["request"]["method"]` |
| `get_request_headers()` | Returns request headers | Maps HAR's array of name-value pairs to a dictionary |
| `get_request_body()` | Returns request body | Extracts from `flow["request"]["postData"]["text"]` if available |
| `get_response_status_code()` | Returns response status code | Direct access to `flow["response"]["status"]` |
| `get_response_reason()` | Returns response reason | Direct access to `flow["response"]["statusText"]` |
| `get_response_headers()` | Returns response headers | Maps HAR's array of name-value pairs to a dictionary |
| `get_response_body()` | Returns response body | Handles base64 encoding if present |

Sources: [mitmproxy2swagger/har_capture_reader.py:40-105]())

## 5. Format Detection and Selection Process

When processing a capture file, mitmproxy2swagger must determine which format handler to use. This is done by running both heuristic functions and selecting the handler with the highest confidence score.

```mermaid
flowchart TD
    start["Input Capture File"]
    check_mitmproxy["Run mitmproxy_dump_file_huristic()"]
    check_har["Run har_archive_heuristic()"]
    compare["Compare Scores"]
    use_mitmproxy["Use MitmproxyCaptureReader"]
    use_har["Use HarCaptureReader"]
    
    start --> check_mitmproxy
    start --> check_har
    check_mitmproxy --> |"Score M"| compare
    check_har --> |"Score H"| compare
    
    compare --> |"M > H"| use_mitmproxy
    compare --> |"H > M"| use_har
    
    use_mitmproxy --> process["Process HTTP Flows"]
    use_har --> process
```

This approach allows the tool to automatically select the appropriate format handler without requiring the user to specify the input format explicitly.

Sources: [mitmproxy2swagger/mitmproxy_capture_reader.py:12-38]()), [mitmproxy2swagger/har_capture_reader.py:10-37]())

## 6. Summary

The input format handlers in mitmproxy2swagger follow a common interface pattern that enables the tool to support multiple capture file formats while keeping the main conversion logic format-agnostic. Each format handler consists of two main components:

1. A capture reader that reads the file and yields HTTP flow objects
2. A flow wrapper that provides a consistent interface to access HTTP flow data

Currently, mitmproxy2swagger supports two input formats:
- mitmproxy flow files (.flow)
- HAR files (.har)

This architecture makes it relatively straightforward to add support for additional input formats in the future by implementing new capture readers and flow wrappers that conform to the established interface.

---

# Page: Schema Generation

# Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy2swagger/swagger_util.py](mitmproxy2swagger/swagger_util.py)
- [mitmproxy2swagger/testing_util.py](mitmproxy2swagger/testing_util.py)

</details>



This page explains how mitmproxy2swagger transforms HTTP request and response data into structured OpenAPI/Swagger schema components. It covers the process of extracting schema information from captured traffic and converting it into valid OpenAPI specifications. For information about the input format handlers that provide this data, see [Input Format Handlers](#4.2).

## Overview of Schema Generation Process

Schema generation is a core function of mitmproxy2swagger that analyzes HTTP flows and produces structured OpenAPI components. This includes paths, operations, parameters, request bodies, and response schemas.

```mermaid
flowchart TD
    subgraph "Input Data"
        A1["HTTP Flows"]
    end
    
    subgraph "Schema Generation Process"
        B1["Extract Path Templates"]
        B2["Generate Parameters"]
        B3["Extract Request Schema"]
        B4["Extract Response Schema"] 
        B5["Create Examples"]
        
        B1 --> B2
        B1 --> B3
        B1 --> B4
        B3 --> B5
        B4 --> B5
    end
    
    subgraph "Generated Components"
        C1["Path Items"]
        C2["Operation Parameters"]
        C3["Request Body Schemas"]
        C4["Response Schemas"]
        C5["Examples"]
    end
    
    A1 --> B1
    B2 --> C2
    B3 --> C3
    B4 --> C4
    B5 --> C5
    
    C1 --> D["OpenAPI Specification"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
```

Sources: [mitmproxy2swagger/swagger_util.py:20-186]()

## Type Inference and Schema Conversion

At the heart of the schema generation is the ability to infer OpenAPI schema types from actual data values. The `value_to_schema` function recursively processes JSON values and converts them into appropriate schema objects.

```mermaid
flowchart TD
    A["value_to_schema()"] -->|"input: value"| B{"Type Check"}
    
    B -->|"is number"| C["Schema: type: number"]
    B -->|"is boolean"| D["Schema: type: boolean"]
    B -->|"is string"| E["Schema: type: string"]
    B -->|"is null"| F["Schema: type: object, nullable: true"]
    
    B -->|"is array"| G["Schema: type: array"]
    G -->|"empty array"| H["items: {}"]
    G -->|"non-empty array"| I["Recursive call on first element"]
    I --> J["items: result of recursive call"]
    
    B -->|"is object"| K{"Check keys"}
    K -->|"generic keys\n(numeric or UUID)"| L["Schema: additionalProperties"]
    L --> M["Recursive call on sample value"]
    K -->|"named keys"| N["Schema: properties: {}"]
    N --> O["Recursive calls for each property"]
    
    C --> P["Return Schema"]
    D --> P
    E --> P
    F --> P
    H --> P
    J --> P
    M --> P
    O --> P
```

Sources: [mitmproxy2swagger/swagger_util.py:113-146]()

## Path and Parameter Processing

The tool extracts parameters from URL paths and query strings, determining their types and required status.

```mermaid
flowchart LR
    A["/api/users/{id}/posts?filter=recent"] --> B["url_to_params()"]
    B --> C["Path Parameter: id"]
    B --> D["Query Parameter: filter"]
    
    C --> E["Parameter Object:\n{name: 'id', in: 'path', required: true, schema: {...}}"]
    D --> F["Parameter Object:\n{name: 'filter', in: 'query', required: false, schema: {...}}"]
    
    E --> G["OpenAPI Parameters Array"]
    F --> G
```

Sources: [mitmproxy2swagger/swagger_util.py:50-81]()

## Header Processing

HTTP headers from requests and responses are processed differently:

```mermaid
flowchart LR
    subgraph "Request Headers"
        A1["Authorization: Bearer xyz"] --> B1["request_to_headers()"]
        B1 --> C1["Parameter Objects\nwith 'in: header'"]
    end
    
    subgraph "Response Headers"
        A2["Content-Type: application/json"] --> B2["response_to_headers()"]
        B2 --> C2["Header Objects\nfor response definition"]
    end
```

Sources: [mitmproxy2swagger/swagger_util.py:84-110]()

## Endpoint Naming

The system generates human-readable operation IDs from path templates, using heuristics to extract meaningful names.

```mermaid
flowchart LR
    A["POST /api/v1/users/{id}/activate"] --> B["path_template_to_endpoint_name()"]
    B -->|"1. Extract parameters"| C["{id}"]
    B -->|"2. Identify verbs"| D["activate"]
    B -->|"3. Format name"| E["POST activate by id"]
```

Sources: [mitmproxy2swagger/swagger_util.py:20-46]()

## Example Size Limitation

To prevent excessively large OpenAPI documents, the system limits the size of example values:

```mermaid
flowchart TD
    A["Large JSON Response"] --> B["limit_example_size()"]
    B -->|"Arrays"| C["Limit to MAX_EXAMPLE_ARRAY_ELEMENTS (10)"]
    B -->|"Objects"| D["Limit to MAX_EXAMPLE_OBJECT_PROPERTIES (150)"]
    B -->|"Recursive"| E["Apply limits to nested structures"]
    C --> F["Manageable Example Size"]
    D --> F
    E --> F
```

Sources: [mitmproxy2swagger/swagger_util.py:165-186]()

## Integration with Two-Pass Workflow

Schema generation is closely integrated with the two-pass workflow of mitmproxy2swagger:

| Pass | Schema Generation Activity |
|------|---------------------------|
| First Pass | - Identify potential API paths<br>- Generate path templates<br>- Store in `x-path-templates` with `ignore:` prefix |
| User Editing | - User removes `ignore:` prefix from desired paths |
| Second Pass | - Process selected path templates<br>- Generate detailed schema components<br>- Create complete endpoint definitions with parameters, request bodies, and responses |

Sources: [mitmproxy2swagger/testing_util.py:23-74]()

## Key Utility Functions

The schema generation process relies on several utility functions in `swagger_util.py`:

| Function | Purpose | Code Location |
|----------|---------|--------------|
| `value_to_schema` | Converts JSON values to OpenAPI schemas | [mitmproxy2swagger/swagger_util.py:113-146]() |
| `url_to_params` | Extracts parameters from URLs | [mitmproxy2swagger/swagger_util.py:50-81]() |
| `path_template_to_endpoint_name` | Generates operation names | [mitmproxy2swagger/swagger_util.py:20-46]() |
| `request_to_headers` | Converts request headers to parameters | [mitmproxy2swagger/swagger_util.py:84-99]() |
| `response_to_headers` | Converts response headers to schema | [mitmproxy2swagger/swagger_util.py:102-110]() |
| `limit_example_size` | Limits example size | [mitmproxy2swagger/swagger_util.py:170-186]() |

Sources: [mitmproxy2swagger/swagger_util.py:1-186]()

## Type Detection Mechanism

The system uses a series of type checks to accurately determine schema types:

```mermaid
graph TD
    subgraph "Type Detection"
        A["Input Value"] --> B{"Type Checks"}
        B -->|"isinstance(int, float)"| C["Number"]
        B -->|"isinstance(bool)"| D["Boolean"]
        B -->|"isinstance(str)"| E["String"]
        B -->|"isinstance(list)"| F["Array"]
        B -->|"isinstance(dict)"| G["Object"]
        B -->|"value is None"| H["Null"]
        
        G -->|"Key Analysis"| I{"Key Pattern?"}
        I -->|"Numeric Keys"| J["Map with numeric keys"]
        I -->|"UUID Keys"| K["Map with UUID keys"]
        I -->|"Named Keys"| L["Standard object"]
    end
```

Sources: [mitmproxy2swagger/swagger_util.py:113-146](), [mitmproxy2swagger/swagger_util.py:149-162]()

The schema generation component is essential to the accuracy and usefulness of the generated OpenAPI specifications. It intelligently transforms raw HTTP data into structured schema components while maintaining compatibility with the OpenAPI specification format.

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python.yml](.github/workflows/python.yml)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the development workflow for contributing to the mitmproxy2swagger project. It covers setting up the development environment, using the development tools, and understanding the continuous integration process. For information about deployment and distribution, see [Deployment and Distribution](#6).

## Development Environment Setup

Setting up a development environment for mitmproxy2swagger requires a few key steps:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Poetry"]
    B --> C["Install Dependencies"]
    C --> D["Configure Pre-commit Hooks"]
    D --> E["Ready for Development"]
```

### 1. Installing Poetry

mitmproxy2swagger uses Poetry for dependency management. Poetry provides a consistent environment and simplifies package management.

To install Poetry:

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### 2. Clone Repository and Install Dependencies

Once Poetry is installed:

```bash
git clone https://github.com/alufers/mitmproxy2swagger.git
cd mitmproxy2swagger
poetry install
```

The `poetry install` command creates a virtual environment and installs all dependencies defined in the `pyproject.toml` file, including development dependencies.

### 3. Configure Pre-commit Hooks

Pre-commit hooks ensure code quality before each commit:

```bash
poetry run pre-commit install
```

Sources: [pyproject.toml:1-56]()

## Dependency Management

mitmproxy2swagger uses Poetry to manage both runtime and development dependencies.

```mermaid
flowchart TD
    subgraph "pyproject.toml"
        A["Project Metadata"] --> B["Dependencies"]
        A --> C["Dev Dependencies"]
        A --> D["Tool Configurations"]
    end
    
    subgraph "Runtime Dependencies"
        B --> E["python ^3.10"]
        B --> F["mitmproxy ^11.0.2"]
        B --> G["ruamel.yaml >=0.17.32,<0.19.0"]
        B --> H["json-stream ^2.3.2"]
        B --> I["msgpack ^1.0.7"]
    end
    
    subgraph "Development Dependencies"
        C --> J["Code Quality Tools"]
        C --> K["Testing Tools"]
    end
    
    subgraph "Code Quality Tools"
        J --> L["black ^24.10.0"]
        J --> M["isort ^5.12.0"]
        J --> N["mypy ^1.13.0"]
        J --> O["flake8 ^7.1.1"]
        J --> P["docformatter ^1.7.1"]
        J --> Q["pre-commit ^4.0.1"]
    end
    
    subgraph "Testing Tools"
        K --> R["pytest ^8.3.3"]
        K --> S["pytest-asyncio >=0.20.3,<0.25.0"]
        K --> T["pytest-cov ^6.0.0"]
        K --> U["openapi-spec-validator >=0.5.6,<0.8.0"]
    end
```

### Common Dependency Commands

| Command | Description |
|---------|-------------|
| `poetry add <package>` | Add a new runtime dependency |
| `poetry add -D <package>` | Add a new development dependency |
| `poetry update` | Update all dependencies to their latest allowed versions |
| `poetry remove <package>` | Remove a dependency |
| `poetry show` | List all installed packages |
| `poetry shell` | Activate the virtual environment |

Sources: [pyproject.toml:9-28]()

## Code Quality Tools

mitmproxy2swagger employs several code quality tools to maintain consistent, well-formatted, and type-checked code.

```mermaid
flowchart LR
    A["Developer"] --> B["Write Code"]
    B --> C["Pre-commit Hooks"]
    
    subgraph "Pre-commit Hooks"
        C --> D["black: Formatting"]
        C --> E["isort: Import Sorting"]
        C --> F["flake8: Linting"]
        C --> G["mypy: Type Checking"]
        C --> H["docformatter: Docs Formatting"]
    end
    
    D --> I["Formatted Code"]
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J["Commit"]
```

### Tool Configurations

mitmproxy2swagger has specific configurations for each code quality tool defined in the `pyproject.toml` file:

#### Black Configuration

```
[tool.black]
line-length = 88
target-version = ['py310']
```

#### isort Configuration

```
[tool.isort]
profile = "black"
```

#### mypy Configuration

```
[tool.mypy]
python_version = "3.10"
```

#### docformatter Configuration

```
[tool.docformatter]
recursive = true
wrap-summaries = 88
```

### Running Code Quality Tools Manually

While pre-commit runs these tools automatically, you can also run them manually:

| Tool | Command | Purpose |
|------|---------|---------|
| black | `poetry run black .` | Format code |
| isort | `poetry run isort .` | Sort imports |
| flake8 | `poetry run flake8` | Check for code quality issues |
| mypy | `poetry run mypy .` | Type checking |
| docformatter | `poetry run docformatter .` | Format docstrings |

Sources: [pyproject.toml:37-53]()

## Testing Framework

mitmproxy2swagger uses pytest as its testing framework with additional plugins for asyncio support and code coverage reporting.

```mermaid
flowchart TD
    A["pytest"] --> B["Test Discovery"]
    A --> C["Test Execution"]
    A --> D["Test Reporting"]
    
    subgraph "Plugins"
        E["pytest-asyncio"] --> A
        F["pytest-cov"] --> A
    end
    
    B --> G["Tests in tests/ Directory"]
    C --> H["Test Result"]
    D --> I["Coverage Report"]
    
    J["Developer"] --> K["Run Tests"]
    K --> A
    
    L["CI Pipeline"] --> M["Run Tests with Coverage"]
    M --> A
```

### Running Tests

To run all tests:

```bash
poetry run pytest
```

To run tests with coverage:

```bash
poetry run pytest --cov
```

### pytest Configuration

pytest configuration is defined in the `pyproject.toml` file:

```
[tool.pytest.ini_options]
asyncio_default_fixture_loop_scope = "function"
```

Sources: [pyproject.toml:54-55](), [.github/workflows/python.yml:35-37]()

## Continuous Integration

mitmproxy2swagger uses GitHub Actions for continuous integration. The CI pipeline automatically runs tests and linting for every push to the master branch and for all pull requests.

```mermaid
flowchart TD
    A["Developer"] --> B["Push to GitHub"]
    B --> C["GitHub Actions Workflow"]
    
    subgraph "GitHub Actions Workflow"
        C --> D["Setup Python 3.12"]
        D --> E["Install Poetry"]
        E --> F["Install Dependencies"]
        F --> G["Run Tests with Coverage"]
        G --> H["Upload Coverage to Codecov"]
    end
    
    G --> I["Tests Pass?"]
    I -->|Yes| J["Ready for Review/Merge"]
    I -->|No| K["Fix Issues"]
    K --> A
```

The workflow is defined in `.github/workflows/python.yml`. Key steps include:

1. Setting up Python 3.12
2. Installing Poetry
3. Installing project dependencies
4. Running tests with coverage reporting
5. Uploading coverage reports to Codecov

Sources: [.github/workflows/python.yml:1-40]()

## Development Best Practices

When contributing to mitmproxy2swagger, follow these best practices:

1. **Branch Strategy**:
   - Create a feature branch from master
   - Make your changes
   - Create a pull request back to master

2. **Commit Messages**:
   - Use clear, descriptive commit messages
   - Follow conventional commit format when possible

3. **Documentation**:
   - Add docstrings to new functions and classes
   - Update documentation for major changes

4. **Testing**:
   - Add tests for new features
   - Ensure existing tests pass
   - Aim for good test coverage

5. **Code Style**:
   - Let the pre-commit hooks ensure code quality
   - Follow existing patterns in the codebase

```mermaid
flowchart LR
    A["Start New Feature"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Run Tests"]
    D -->|Fail| C
    D -->|Pass| E["Run Pre-commit"]
    E -->|Fail| C
    E -->|Pass| F["Create Pull Request"]
    F --> G["CI Checks"]
    G -->|Fail| C
    G -->|Pass| H["Code Review"]
    H -->|Changes Requested| C
    H -->|Approved| I["Merge to Master"]
```

Sources: [pyproject.toml:1-56](), [.github/workflows/python.yml:1-40]()

## Summary of Development Tools

Here's a summary of the key development tools used in mitmproxy2swagger:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Poetry | Dependency management | pyproject.toml |
| Black | Code formatting | line-length=88, target=py310 |
| isort | Import sorting | profile=black |
| mypy | Type checking | python_version=3.10 |
| flake8 | Code linting | - |
| docformatter | Documentation formatting | recursive=true, wrap=88 |
| pre-commit | Git hooks | - |
| pytest | Testing | asyncio_default_fixture_loop_scope=function |
| GitHub Actions | Continuous Integration | .github/workflows/python.yml |

Sources: [pyproject.toml:1-56](), [.github/workflows/python.yml:1-40]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page details how dependencies are managed in the mitmproxy2swagger project using Poetry. It covers the structure of dependencies, version management, and workflows for adding or updating project requirements. For information about the development workflow and contributing to the project, see [Development Workflow](#5).

## Overview of Dependency Management with Poetry

mitmproxy2swagger uses Poetry as its dependency management and packaging tool. Poetry simplifies package management by handling dependencies, virtual environments, and package building in a consistent manner.

```mermaid
flowchart TD
    A["pyproject.toml"] --> B["Poetry"]
    B --> C["poetry.lock"]
    B --> D["Virtual Environment"]
    D --> E["Installed Dependencies"]
    B --> F["Package Building"]
    
    subgraph "Development Actions"
        G["poetry add"] --> A
        H["poetry update"] --> A
        H --> C
        I["poetry install"] --> D
    end
```

Sources: [pyproject.toml:1-56]()

## Project Dependencies Structure

mitmproxy2swagger organizes its dependencies into two main categories: main dependencies required for the application to run, and development dependencies needed only during development.

### Main Dependencies

These are the core dependencies required for mitmproxy2swagger to function properly:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| Python | ^3.10 | Runtime environment |
| mitmproxy | ^11.0.2 | Core functionality for reading captures |
| ruamel.yaml | >=0.17.32,<0.19.0 | YAML parsing and generation |
| json-stream | ^2.3.2 | Streaming JSON processing |
| msgpack | ^1.0.7 | MessagePack format support |

### Development Dependencies

These dependencies are used during development and testing but are not required for the application to run:

| Category | Dependencies |
|----------|-------------|
| Code Formatting | black, isort, docformatter |
| Linting | flake8, mypy |
| Testing | pytest, pytest-asyncio, pytest-cov |
| Developer Tools | pre-commit, vermin, openapi-spec-validator |

Sources: [pyproject.toml:9-28]()

## Dependency Configuration

Poetry uses the `pyproject.toml` file to define project metadata and dependencies:

```mermaid
flowchart TD
    A["pyproject.toml"] --> B["tool.poetry"]
    B --> C["metadata"]
    B --> D["dependencies"]
    B --> E["dev-dependencies"]
    B --> F["scripts"]
    B --> G["configuration"]
    
    C --> C1["name, version, description"]
    C --> C2["authors, license, readme"]
    
    D --> D1["Main/Runtime Dependencies"]
    E --> E1["Development Dependencies"]
    
    F --> F1["Command-line Script Definition"]
    G --> G1["Tool-specific Configuration"]
```

Sources: [pyproject.toml:1-56]()

## Version Constraints

mitmproxy2swagger uses several types of version constraints in its dependency specifications:

| Constraint | Example | Meaning |
|------------|---------|---------|
| Caret (^) | ^3.10 | Compatible with 3.10 up to (but not including) 4.0 |
| Greater/Equal with Upper Bound | >=0.17.32,<0.19.0 | At least 0.17.32 but less than 0.19.0 |
| Complex Range | >=0.20.3,<0.25.0 | At least 0.20.3 but less than 0.25.0 |

Sources: [pyproject.toml:9-28]()

## Dependency Lockfile

Poetry generates a `poetry.lock` file that locks all dependencies (including transitive dependencies) to specific versions, ensuring consistent installations across environments.

```mermaid
flowchart LR
    A["pyproject.toml"] --> B["Poetry Install/Update"]
    B --> C["poetry.lock"]
    C --> D["Reproducible Environment"]
    
    subgraph "Lock File Contents"
        E["Direct Dependencies"]
        F["Transitive Dependencies"]
        G["Version Hashes"]
        H["Platform-specific Requirements"]
    end
    
    C --> E
    C --> F
    C --> G
    C --> H
```

Sources: [poetry.lock:1-1973]()

## Core Dependencies and Their Roles

The diagram below illustrates the main dependencies and their roles in the mitmproxy2swagger system:

```mermaid
graph TB
    subgraph "mitmproxy2swagger"
        A["mitmproxy2swagger.py"]
        B["swagger_util.py"]
        C["mitmproxy_capture_reader.py"]
        D["har_capture_reader.py"]
    end
    
    subgraph "Core Dependencies"
        E["mitmproxy"]
        F["ruamel.yaml"]
        G["json-stream"]
        H["msgpack"]
    end
    
    E -- "Provides HTTP flow data" --> C
    F -- "YAML generation/parsing" --> A
    F -- "OpenAPI spec creation" --> B
    G -- "JSON streaming" --> A
    G -- "HAR file parsing" --> D
    H -- "Binary data serialization" --> A
```

Sources: [pyproject.toml:9-15]()

## Dependency Management Workflow

The following diagram illustrates the workflow for managing dependencies in the mitmproxy2swagger project:

```mermaid
flowchart TD
    A["Initial Setup"] --> B["poetry install"]
    B --> C["Development Environment Ready"]
    
    D["Add Dependency"] --> E["poetry add package_name"]
    E --> F["Update pyproject.toml"]
    F --> G["Update poetry.lock"]
    
    H["Update Dependency"] --> I["poetry update package_name"]
    I --> G
    
    J["Add Dev Dependency"] --> K["poetry add --group dev package_name"]
    K --> F
```

Sources: [pyproject.toml:1-56](), [poetry.lock:1-1973]()

## Virtual Environment Management

Poetry automatically manages virtual environments for the project, keeping dependencies isolated from the system Python installation:

```mermaid
flowchart LR
    A["poetry install"] --> B["Create/Update Virtual Environment"]
    B --> C["Install Dependencies from poetry.lock"]
    
    D["poetry shell"] --> E["Activate Virtual Environment"]
    E --> F["Development with Isolated Dependencies"]
    
    G["poetry run command"] --> H["Run Command in Virtual Environment"]
```

Sources: [pyproject.toml:1-56]()

## CLI Tool Configuration

mitmproxy2swagger is configured as a command-line tool through Poetry's scripts configuration:

```mermaid
flowchart LR
    A["pyproject.toml"] --> B["tool.poetry.scripts"]
    B --> C["mitmproxy2swagger = 'mitmproxy2swagger.mitmproxy2swagger:main'"]
    C --> D["CLI Entrypoint"]
    D --> E["Command: mitmproxy2swagger"]
```

Sources: [pyproject.toml:34-35]()

## Developer Tool Configuration

The project includes configuration for various development tools within the pyproject.toml file:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| black | Code formatting | line-length = 88, target-version = ['py310'] |
| isort | Import sorting | profile = "black" |
| mypy | Type checking | python_version = "3.10" |
| docformatter | Documentation formatting | recursive = true, wrap-summaries = 88 |
| pytest | Testing | asyncio_default_fixture_loop_scope = "function" |

Sources: [pyproject.toml:37-55]()

## Common Dependency Management Commands

| Command | Purpose |
|---------|---------|
| `poetry install` | Install all dependencies |
| `poetry update` | Update all dependencies to their latest versions within constraints |
| `poetry add package_name` | Add a new dependency |
| `poetry add --group dev package_name` | Add a new development dependency |
| `poetry remove package_name` | Remove a dependency |
| `poetry show` | List all installed packages |
| `poetry shell` | Activate the virtual environment |
| `poetry run command` | Run a command within the virtual environment |

Sources: [pyproject.toml:1-56]()

## Dependency Resolution Process

Poetry uses a sophisticated dependency resolver to handle complex dependency graphs:

```mermaid
flowchart TD
    A["Read Dependencies from pyproject.toml"] --> B["Check poetry.lock"]
    B -- "Lock File Exists" --> C["Compare with pyproject.toml"]
    C -- "Up to Date" --> D["Install from Lock File"]
    C -- "Out of Date" --> E["Resolve Dependencies"]
    B -- "No Lock File" --> E
    E --> F["Create/Update poetry.lock"]
    F --> D
    D --> G["Virtual Environment Updated"]
```

Sources: [poetry.lock:1-1973](), [pyproject.toml:1-56]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy2swagger/test_mitmproxy2swagger.py](mitmproxy2swagger/test_mitmproxy2swagger.py)
- [mitmproxy2swagger/test_openapi_compliance.py](mitmproxy2swagger/test_openapi_compliance.py)
- [specs.yml](specs.yml)
- [testdata/msgpack_flows](testdata/msgpack_flows)

</details>



## Overview and Purpose

The mitmproxy2swagger testing framework provides a comprehensive suite of tests to verify the functionality, reliability, and compliance of the mitmproxy2swagger tool. This page documents the structure, components, and usage of the testing framework for developers working on or extending the project.

The testing framework primarily focuses on end-to-end testing that validates the correct conversion of network traffic captures (mitmproxy flows and HAR files) into compliant OpenAPI/Swagger specifications.

For information on the core architecture of mitmproxy2swagger, see [Core Architecture](#4).

## Testing Architecture

The testing framework follows a modular approach with dedicated components for test utilities, test data, and various test cases.

### Testing Architecture Diagram

```mermaid
graph TD
    subgraph "Testing Utilities"
        A["testing_util.py"] --> A1["mitmproxy2swagger_e2e_test()"]
        A --> A2["get_nested_key()"]
    end
    
    subgraph "Test Cases"
        B["test_mitmproxy2swagger.py"] --> B1["test_mitmproxy2swagger_generates_swagger_from_har()"]
        B --> B2["test_mitmproxy2swagger_generates_swagger_from_mitmproxy_flow_file()"]
        B --> B3["test_*_with_form_data()"]
        B --> B4["test_*_with_generic_keys()"]
        B --> B5["test_*_generates_headers_for_flow_files()"]
        B --> B6["test_*_parses_msgpack_requests_and_responses()"]
        
        C["test_openapi_compliance.py"] --> C1["test_*_compliance_from_mitmproxy_flow_file()"]
        C --> C2["test_*_compliance_from_har_file_with_headers()"]
        C --> C3["test_*_compliance_from_form_data_file_with_headers()"]
        C --> C4["test_*_compliance_from_msgpack_file_with_headers()"]
        C --> C5["test_*_compliance_from_generic_keys_file_with_headers()"]
    end
    
    subgraph "Test Data"
        D["testdata/"] --> D1["test_flows"]
        D --> D2["sklep.lisek.app.har"]
        D --> D3["form_data_flows"]
        D --> D4["generic_keys_flows"]
        D --> D5["msgpack_flows"]
    end
    
    subgraph "External Validation"
        E["openapi_spec_validator"] --> E1["validate_spec()"]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A1 --> B4
    A1 --> B5
    A1 --> B6
    
    A1 --> C1
    A1 --> C2
    A1 --> C3
    A1 --> C4
    A1 --> C5
    
    D1 --> A1
    D2 --> A1
    D3 --> A1
    D4 --> A1
    D5 --> A1
    
    C1 --> E1
    C2 --> E1
    C3 --> E1
    C4 --> E1
    C5 --> E1
```

Sources: [mitmproxy2swagger/test_mitmproxy2swagger.py:1-161](), [mitmproxy2swagger/test_openapi_compliance.py:1-87]()

## Core Test Utilities

The testing framework relies on two main utility functions provided by the `testing_util` module:

1. **mitmproxy2swagger_e2e_test()**: Executes end-to-end tests by running the mitmproxy2swagger tool on specified input files with given parameters and returns the generated Swagger/OpenAPI data for validation.

2. **get_nested_key()**: Utility function to safely extract nested values from complex data structures, used for validating specific elements in the generated OpenAPI specifications.

### End-to-End Test Execution Flow

```mermaid
sequenceDiagram
    participant TestCase as "Test Case Function"
    participant Util as "mitmproxy2swagger_e2e_test()"
    participant Tool as "mitmproxy2swagger CLI"
    participant Reader as "Capture Reader"
    participant Validator as "Assertion/Validation"
    
    TestCase->>Util: Call with test data path, API prefix, options
    Util->>Tool: Execute mitmproxy2swagger with parameters
    Tool->>Reader: Read capture file (HAR/flow)
    Reader-->>Tool: Return HTTP flows
    Tool-->>Util: Generate OpenAPI specification
    Util-->>TestCase: Return specification as data structure
    TestCase->>Validator: Validate structure and content
    
    alt OpenAPI Compliance Test
        TestCase->>Validator: Call validate_spec()
        Validator-->>TestCase: Confirm OpenAPI compliance
    end
```

Sources: [mitmproxy2swagger/test_mitmproxy2swagger.py:7-11](), [mitmproxy2swagger/test_openapi_compliance.py:7-17]()

## Test Data

The testing framework uses a variety of test data files to cover different input formats and edge cases:

| Test Data File | Description | Used In |
|----------------|-------------|---------|
| `testdata/test_flows` | Basic mitmproxy flow files for standard API captures | Basic functionality tests |
| `testdata/sklep.lisek.app.har` | HAR file from a real-world web application | HAR parsing tests |
| `testdata/form_data_flows` | Flow files containing form data submissions | Form data handling tests |
| `testdata/generic_keys_flows` | Flow files with complex object structures | Generic keys handling tests |
| `testdata/msgpack_flows` | Flow files with MessagePack content | MessagePack parsing tests |

Sources: [mitmproxy2swagger/test_mitmproxy2swagger.py:22-28](), [mitmproxy2swagger/test_mitmproxy2swagger.py:37-43](), [mitmproxy2swagger/test_mitmproxy2swagger.py:57-63](), [mitmproxy2swagger/test_mitmproxy2swagger.py:130-136]()

## Functional Test Categories

The testing framework includes several categories of tests to ensure comprehensive coverage:

### 1. Input Format Tests

Tests that verify correct processing of different input formats:
- HAR file parsing tests
- Mitmproxy flow file parsing tests

These tests ensure that the tool correctly extracts API paths, methods, parameters, and other information from different capture file formats.

Sources: [mitmproxy2swagger/test_mitmproxy2swagger.py:7-32]()

### 2. Content Type Tests

Tests that verify handling of different content types:
- Form data handling tests
- Generic keys/object structure tests
- MessagePack parsing tests

These tests ensure that the tool correctly processes various request and response body formats and generates appropriate schema definitions.

Sources: [mitmproxy2swagger/test_mitmproxy2swagger.py:36-109](), [mitmproxy2swagger/test_mitmproxy2swagger.py:129-161]()

### 3. Feature-Specific Tests

Tests for specific features of the tool:
- Header inclusion tests
- Complex data structure handling tests

These tests verify that optional features like header inclusion work correctly and that complex data structures are properly represented in the generated schema.

Sources: [mitmproxy2swagger/test_mitmproxy2swagger.py:112-126]()

## OpenAPI Compliance Testing

A critical component of the testing framework is the OpenAPI compliance validation, which ensures that all generated specifications adhere to the OpenAPI standards.

### Compliance Test Execution Workflow

```mermaid
flowchart LR
    subgraph "OpenAPI Compliance Test"
        A["mitmproxy2swagger_e2e_test()"] --> B["Generate OpenAPI Spec"]
        B --> C["validate_spec()"]
        C --> D{"Valid?"}
        D -->|Yes| E["Test Passes"]
        D -->|No| F["Test Fails with Validation Error"]
    end
    
    subgraph "Validation Criteria"
        G["Schema Structure"]
        H["Required Fields"]
        I["Data Type Consistency"]
        J["Reference Resolution"]
    end
    
    C --- G
    C --- H
    C --- I
    C --- J
```

The compliance tests verify that:
- The generated specification has the correct OpenAPI structure
- All required fields are present
- Data types are consistent and valid
- References within the specification can be resolved

Sources: [mitmproxy2swagger/test_openapi_compliance.py:7-87]()

## Test Case Examples

### Basic Functionality Test

The following test verifies that the tool correctly generates an OpenAPI specification from a mitmproxy flow file:

```
test_mitmproxy2swagger_generates_swagger_from_mitmproxy_flow_file():
    - Runs mitmproxy2swagger against testdata/test_flows with httpbin.org API prefix
    - Verifies paths are generated
    - Checks exact number of paths
    - Validates response content
```

Sources: [mitmproxy2swagger/test_mitmproxy2swagger.py:21-33]()

### Complex Data Type Test

The following test verifies that the tool correctly processes MessagePack data:

```
test_mitmproxy2swagger_parses_msgpack_requests_and_responses():
    - Runs mitmproxy2swagger against testdata/msgpack_flows
    - Verifies MessagePack content types are correctly identified
    - Validates schema properties extracted from MessagePack data
    - Checks both request and response handling
```

Sources: [mitmproxy2swagger/test_mitmproxy2swagger.py:129-161]()

## Adding New Tests

To extend the testing framework with new tests, follow these guidelines:

1. **Create appropriate test data:**
   - For new formats or edge cases, create representative test data files in the `testdata/` directory
   - Ensure test data contains sufficient examples to test all aspects of the functionality

2. **Write test functions:**
   - Create a new test function in the appropriate test file
   - Use the `mitmproxy2swagger_e2e_test()` utility to run the tool against your test data
   - Add specific assertions to validate the expected output

3. **Consider compliance:**
   - For major features, add a corresponding compliance test to ensure OpenAPI standard adherence

## Test Execution

The tests can be executed using standard Python testing tools such as pytest. The project's development workflow (see [Development Workflow](#5)) includes automated test execution as part of the CI/CD pipeline.

```
# Run all tests
pytest mitmproxy2swagger/

# Run specific test file
pytest mitmproxy2swagger/test_mitmproxy2swagger.py

# Run specific test function
pytest mitmproxy2swagger/test_mitmproxy2swagger.py::test_mitmproxy2swagger_generates_swagger_from_har
```

## Conclusion

The mitmproxy2swagger testing framework provides comprehensive coverage of the tool's functionality through end-to-end tests and OpenAPI compliance validation. By testing various input formats, content types, and edge cases, it ensures that the tool generates accurate, compliant OpenAPI specifications from network traffic captures.

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.github/workflows/python.yml](.github/workflows/python.yml)

</details>



This page documents the code quality tools and practices used in the mitmproxy2swagger project to maintain consistent code style, detect potential issues, and ensure high-quality code.

For more information about the testing framework specifically, see [Testing Framework](#5.2) and for details about dependency management, see [Dependency Management](#5.1).

## Overview

mitmproxy2swagger employs a set of code quality tools to enforce standards and identify potential issues early in the development process. These tools are integrated into both the local development workflow and the continuous integration pipeline.

Sources: [.github/workflows/python.yml](), [.flake8]()

## Code Linting with Flake8

Flake8 is the primary code linting tool used in mitmproxy2swagger. Flake8 combines several Python linting tools:

- PyFlakes - Checks for logical errors in code
- pycodestyle - Enforces PEP 8 style guidelines
- McCabe complexity checker - Measures code complexity

The project uses a custom Flake8 configuration defined in the `.flake8` file:

```
[flake8]
max-line-length = 120
extend-ignore = E203,E501
```

This configuration:
- Sets the maximum line length to 120 characters (more permissive than the PEP 8 standard of 79 characters)
- Ignores E203 (whitespace before ':') and E501 (line too long) errors

Sources: [.flake8]()

## Code Quality in Continuous Integration

Code quality is enforced through GitHub Actions, which automatically run checks on code changes. The workflow is defined in `.github/workflows/python.yml` and runs on:

```yaml
on:
  push:
    branches: [master]
  pull_request:
    branches: [master]
```

The workflow includes running tests with coverage reporting and uploading results to Codecov:

```yaml
- name: Run Python tests
  run: |
    poetry run pytest --cov
- name: Upload coverage reports to Codecov
  uses: codecov/codecov-action@v3
```

Sources: [.github/workflows/python.yml:6-39]()

## Code Quality Workflow

The following diagram illustrates the code quality workflow in mitmproxy2swagger:

```mermaid
flowchart TD
    A["Developer Code Changes"] --> B["Local Quality Checks"]
    
    subgraph "Local Environment"
        B --> C["flake8 (Using .flake8 config)"]
        C --> D["pytest --cov"]
    end
    
    D --> E["Git Push"]
    
    subgraph "GitHub Actions (python.yml workflow)"
        E --> F["Checkout Code (actions/checkout@v4)"]
        F --> G["Setup Python 3.12 (actions/setup-python@v5)"]
        G --> H["Install Poetry 1.8.5 (abatilo/actions-poetry@v2)"]
        H --> I["Install Dependencies (poetry install)"]
        I --> J["Run Tests (poetry run pytest --cov)"]
        J --> K["Upload Coverage (codecov/codecov-action@v3)"]
    end
    
    K --> L["Quality Check Results"]
    L -- "Issues Found" --> M["Fix Issues"]
    M --> A
    L -- "Checks Pass" --> N["Merge Changes"]
```

This diagram shows the progression from local development to CI checks, highlighting the specific GitHub Actions steps defined in the workflow file.

Sources: [.github/workflows/python.yml:19-39]()

## Quality Tools Integration

The following diagram shows how the various code quality tools interact with the mitmproxy2swagger codebase:

```mermaid
flowchart TD
    subgraph "Python Codebase"
        A["mitmproxy2swagger.py"] 
        B["swagger_util.py"]
        C["mitmproxy_capture_reader.py"]
        D["har_capture_reader.py"]
        E["test files"]
    end
    
    subgraph "Code Quality Tools"
        F["Flake8 (.flake8 config)"]
        G["pytest with --cov flag"]
        H["Codecov"]
    end
    
    subgraph "CI/CD Pipeline"
        I["GitHub Actions (python.yml)"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    
    G --> H
    F --> I
    H --> I
    
    I --> J["Quality Status on Pull Requests"]
```

This diagram shows the relationship between source code files, test files, and the various code quality tools in the project's workflow.

Sources: [.github/workflows/python.yml](), [.flake8]()

## Best Practices for Contributors

When contributing to mitmproxy2swagger, follow these practices to maintain code quality:

1. **Run Flake8 locally**: Before submitting code, check for style issues:
   ```
   flake8 .
   ```

2. **Write tests**: All new functionality should include tests to maintain or improve coverage.

3. **Run tests with coverage**: Verify test coverage locally before submitting:
   ```
   pytest --cov
   ```

4. **Review CI results**: Check GitHub Actions results on pull requests to ensure all quality checks pass.

5. **Address all issues**: Fix any problems identified by the code quality tools before merging.

Sources: [.github/workflows/python.yml](), [.flake8]()

## Quality Metrics and Reporting

The project uses Codecov to track code coverage metrics. Coverage reports are automatically generated during test runs and uploaded to Codecov, which provides:

- Visual reports of code coverage
- Coverage trending over time
- Identification of uncovered code sections
- Coverage status on pull requests

Sources: [.github/workflows/python.yml:35-39]()

---

# Page: Deployment and Distribution

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build_docker.yml](.github/workflows/build_docker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)

</details>



This page documents how mitmproxy2swagger is packaged, released, and distributed to end users. It covers the release process, package distribution via PyPI, Docker image deployment, and the CI/CD pipeline that automates these processes. For information about installing and setting up mitmproxy2swagger, see [Installation and Setup](#2).

## Distribution Methods

mitmproxy2swagger is distributed through two primary methods:

1. **PyPI Package**: Users can install mitmproxy2swagger directly using pip
2. **Docker Image**: A containerized version is available through GitHub Container Registry

This dual distribution approach offers flexibility for different usage scenarios and environments.

```mermaid
flowchart TD
    subgraph "Source Code"
        A["mitmproxy2swagger Repository"]
    end
    
    subgraph "Distribution Channels"
        B["PyPI Package"]
        C["Docker Image"]
    end
    
    subgraph "Installation Methods"
        D["pip install mitmproxy2swagger"]
        E["docker run ghcr.io/alufers/mitmproxy2swagger"]
    end
    
    A -->|"Release Workflow"| B
    A -->|"Docker Workflow"| C
    B -->|"Python Install"| D
    C -->|"Container Run"| E
```

Sources: [.github/workflows/release.yml](), [.github/workflows/build_docker.yml](), [Dockerfile]()

## Release Process

The release process for mitmproxy2swagger is automated using GitHub Actions. New releases are initiated manually through a workflow dispatch trigger that allows specifying the type of version bump (patch, minor, major, etc.).

### Version Management

Version management follows semantic versioning principles, with version numbers tracked in the project's `pyproject.toml` file. The release workflow automatically bumps the version based on the specified release type.

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as "GitHub Actions"
    participant PyPI
    participant DockerRegistry as "GitHub Container Registry"
    
    Developer->>GitHub: Trigger release workflow
    Developer->>GitHub: Select release type (patch/minor/major)
    
    GitHub->>GitHub: Run tests and lint checks
    GitHub->>GitHub: Bump version in pyproject.toml
    GitHub->>GitHub: Build Python package
    GitHub->>GitHub: Commit changes & create tag
    GitHub->>GitHub: Push to master branch
    
    GitHub->>PyPI: Publish package to PyPI
    
    Note over GitHub,DockerRegistry: Docker image build triggered by push to master
    GitHub->>DockerRegistry: Build & push Docker image
```

Sources: [.github/workflows/release.yml:15-74]()

## PyPI Package Distribution

The Python package is built and published to PyPI using Poetry, which handles dependency management and packaging for Python projects.

### Package Building Process

1. The release workflow runs tests and linting to ensure code quality
2. Poetry bumps the version according to the specified release type
3. The package is built into distribution formats (wheel and source distribution)
4. The new version is published to PyPI using Poetry's publish command

```mermaid
flowchart LR
    A["poetry version $release-type"] --> B["poetry build"]
    B --> C["poetry publish"]
    C --> D["PyPI Repository"]
    D --> E["pip install mitmproxy2swagger"]
```

Sources: [.github/workflows/release.yml:45-74]()

## Docker Image Deployment

mitmproxy2swagger is containerized using a multi-stage Docker build process that creates a minimal and efficient image.

### Docker Image Structure

The Docker image is built using a two-stage process:

1. **Builder Stage**: Installs dependencies and builds the Python package
2. **Final Stage**: Creates a minimal runtime image with only necessary components

```mermaid
flowchart TD
    subgraph "Builder Stage"
        A["python:3.12-slim-bookworm"]
        B["Install Poetry"]
        C["Install Dependencies"]
        D["Build Package"]
    end
    
    subgraph "Final Stage"
        E["python:3.12-slim-bookworm"]
        F["Copy Virtual Environment"]
        G["Set ENTRYPOINT to mitmproxy2swagger"]
    end
    
    A --> B --> C --> D
    E --> F --> G
    D --> F
```

Sources: [Dockerfile:1-24]()

### Docker Build and Publication Process

The Docker image is automatically built and published to GitHub Container Registry (ghcr.io) whenever changes are pushed to the master branch.

```mermaid
flowchart LR
    A["Push to master branch"] --> B["build_docker.yml workflow"]
    B --> C["Build Docker image"]
    C --> D["Push to ghcr.io"]
    D --> E["ghcr.io/alufers/mitmproxy2swagger"]
```

Sources: [.github/workflows/build_docker.yml:3-46]()

## CI/CD Pipeline

The continuous integration and deployment pipeline for mitmproxy2swagger consists of several GitHub Actions workflows that automate testing, building, and releasing.

### GitHub Actions Workflows

Three primary workflows manage the CI/CD process:

1. **Python Tests**: Runs on pull requests and pushes to verify code quality
2. **Release Workflow**: Manually triggered to create and publish new releases
3. **Docker Build**: Automatically builds and pushes the Docker image on changes to master

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        A["Python Tests"]
        B["Release Workflow (release.yml)"]
        C["Docker Build (build_docker.yml)"]
    end
    
    subgraph "Triggers"
        D["Pull Requests"]
        E["Manual Workflow Dispatch"]
        F["Push to master"]
    end
    
    subgraph "Outputs"
        G["Test Results"]
        H["PyPI Package"]
        I["Docker Image"]
    end
    
    D --> A --> G
    E --> B --> H
    F --> C --> I
    B -->|"Triggers via push to master"| C
```

Sources: [.github/workflows/release.yml](), [.github/workflows/build_docker.yml]()

### Dependency Management in CI/CD

Dependencies in the CI/CD pipeline are managed in several ways:

1. **Poetry**: Primary dependency management for the Python package
2. **Dependabot**: Automatically checks for updates to dependencies and creates PRs
3. **Docker**: Manages containerized dependencies

Dependabot is configured to check for updates to both pip packages and GitHub Actions weekly, helping maintain up-to-date dependencies.

Sources: [.github/dependabot.yml:6-16]()

## Using the Distribution Methods

### Installing from PyPI

Users can install mitmproxy2swagger directly using pip:

```
pip install mitmproxy2swagger
```

After installation, the tool is available as a command-line utility:

```
mitmproxy2swagger --help
```

### Using the Docker Image

The Docker image provides a containerized environment with all dependencies pre-installed:

```
docker run --rm -v $(pwd):/app ghcr.io/alufers/mitmproxy2swagger <arguments>
```

The Docker image is configured with the following characteristics:

- Uses Python 3.12 on a slim Debian base
- Has the entry point set to the `mitmproxy2swagger` command
- Allows mounting volumes to access local files

Sources: [Dockerfile:16-24]()

## Release Cycle

The release cycle for mitmproxy2swagger follows these key steps:

1. Code changes are developed and tested locally
2. Changes are submitted via pull requests with automated tests
3. Approved changes are merged to master
4. New releases are created manually using the release workflow
5. The release workflow automatically publishes to PyPI and triggers a Docker image build

This process ensures quality control while maintaining a streamlined release process.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_docker.yml](.github/workflows/build_docker.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline used by mitmproxy2swagger. The pipeline automates testing, building, packaging, and deploying the software to ensure consistent quality and streamlined releases. For information about using the Docker container after it's deployed, see [Docker Deployment](#6.2).

## Overview

mitmproxy2swagger uses GitHub Actions for its CI/CD pipeline. The pipeline consists of three primary workflows:

1. **Continuous Integration** - Runs tests on all pushes and pull requests
2. **Release Process** - Handles versioning and package publishing to PyPI
3. **Docker Image Build** - Creates and publishes Docker images to GitHub Container Registry

```mermaid
flowchart TD
    subgraph "Triggers"
        A["Push to master branch"]
        B["Pull Request"]
        C["Manual Release Trigger"]
    end
    
    subgraph "GitHub Actions Workflows"
        D["python.yml: CI Workflow"]
        E["release.yml: Release Workflow"]
        F["build_docker.yml: Docker Build Workflow"]
    end
    
    subgraph "Artifacts & Deployment"
        G["Test Results & Coverage"]
        H["PyPI Package (mitmproxy2swagger)"]
        I["Docker Image (ghcr.io/alufers/mitmproxy2swagger)"]
    end
    
    A --> D
    A --> F
    B --> D
    C --> E
    
    D --> G
    E --> H
    F --> I
```

Sources: [.github/workflows/python.yml](), [.github/workflows/release.yml](), [.github/workflows/build_docker.yml]()

## Continuous Integration Workflow

The primary CI workflow is defined in `python.yml` and automatically runs for every push to the master branch and on pull requests targeting master.

### CI Workflow Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub"
    participant CI as "python.yml Workflow"
    participant Codecov as "Codecov.io"

    Dev->>GH: Push code or open PR
    GH->>CI: Trigger workflow
    CI->>CI: Set up Python 3.12
    CI->>CI: Install Poetry 1.8.5
    CI->>CI: Install dependencies
    CI->>CI: Run pytest with coverage
    CI->>Codecov: Upload coverage report
    CI-->>GH: Report workflow status
    GH-->>Dev: Display workflow results
```

Sources: [.github/workflows/python.yml:6-39]()

### Key Components of the CI Workflow

| Step | Description | Configuration |
|------|-------------|---------------|
| Trigger | Activated on push to master or on PRs | `on.push.branches: [master]` and `on.pull_request.branches: [master]` |
| Environment | Ubuntu with Python 3.12 | `runs-on: ubuntu-latest` and Python setup actions |
| Dependencies | Installed using Poetry | `poetry install` |
| Testing | Runs pytest with coverage measurement | `poetry run pytest --cov` |
| Reporting | Uploads coverage to Codecov | Using `codecov/codecov-action@v3` |

Sources: [.github/workflows/python.yml:6-39]()

## Release Workflow

The release workflow is defined in `release.yml` and must be manually triggered from the GitHub Actions interface. It automates the process of creating and publishing a new version of mitmproxy2swagger.

### Release Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub"
    participant Release as "release.yml Workflow"
    participant PyPI as "PyPI Registry"

    Dev->>GH: Trigger release workflow<br>with release type
    GH->>Release: Start workflow
    Note over Release: Quality verification
    Release->>Release: Run lint checks (pre-commit)
    Release->>Release: Run tests (pytest)
    Note over Release: Version management
    Release->>Release: Bump version based on release type
    Release->>Release: Build package
    Release->>Release: Commit changes and tag version
    Release->>GH: Push changes to master
    Note over Release: Publication
    Release->>PyPI: Publish package with Poetry
    Release-->>GH: Report workflow status
    GH-->>Dev: Display workflow results
```

Sources: [.github/workflows/release.yml:1-74]()

### Release Workflow Configuration

The release workflow includes several key steps:

1. **Input Selection**: The workflow dispatch requires selecting a release type (patch, minor, or major)
2. **Quality Verification**:
   - Runs code quality checks with pre-commit
   - Runs the test suite with pytest
3. **Version Management**:
   - Bumps the version in pyproject.toml according to semantic versioning rules
   - Commits and tags the new version
4. **Publication**:
   - Builds the Python package
   - Publishes the package to PyPI

Sources: [.github/workflows/release.yml:15-74]()

### Release Types

The release workflow supports the following semantic versioning increments:

| Type | Purpose | Example |
|------|---------|---------|
| patch | For backward-compatible bug fixes | 1.0.0 → 1.0.1 |
| minor | For backward-compatible new features | 1.0.0 → 1.1.0 |
| major | For incompatible API changes | 1.0.0 → 2.0.0 |

Sources: [.github/workflows/release.yml:5-13]()

## Docker Build Workflow

The Docker build workflow is defined in `build_docker.yml` and runs automatically on each push to the master branch. It builds and publishes a Docker image to GitHub Container Registry (GHCR).

### Docker Build Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub"
    participant Docker as "build_docker.yml Workflow"
    participant GHCR as "GitHub Container Registry"

    Dev->>GH: Push code to master
    GH->>Docker: Trigger workflow
    Docker->>GHCR: Log in to container registry
    Docker->>Docker: Extract metadata for tags
    Docker->>Docker: Set up Docker Buildx
    Docker->>Docker: Build Docker image
    Docker->>GHCR: Push image to registry
    Docker-->>GH: Report workflow status
    GH-->>Dev: Display workflow results
```

Sources: [.github/workflows/build_docker.yml:1-47]()

### Docker Workflow Configuration

| Step | Description | Configuration |
|------|-------------|---------------|
| Trigger | Activated on push to master | `on.push.branches: [master]` |
| Registry | GitHub Container Registry | `REGISTRY: ghcr.io` |
| Image Name | Based on repository name | `IMAGE_NAME: ${{ github.repository }}` |
| Authentication | Log in to GHCR | Using `docker/login-action` |
| Metadata | Extract metadata for Docker tags | Using `docker/metadata-action` with latest=auto |
| Build & Push | Build and push the Docker image | Using `docker/build-push-action` with `push: true` |

Sources: [.github/workflows/build_docker.yml:7-46]()

## Complete CI/CD Pipeline Flow

The complete CI/CD pipeline integrates all workflows into a comprehensive system that takes code from development to deployment:

```mermaid
graph TD
    subgraph "Development Lifecycle"
        A["Feature Development"]
        B["Code Changes"]
        C["Pull Request"]
    end
    
    subgraph "Continuous Integration"
        D["python.yml Workflow"]
        D1["Run Tests"]
        D2["Coverage Reporting"]
    end
    
    subgraph "Release Process"
        E["release.yml Workflow"]
        E1["Version Bump"]
        E2["Quality Checks"]
        E3["Build Package"]
        E4["Tag & Commit"]
    end
    
    subgraph "Continuous Deployment"
        F["build_docker.yml Workflow"]
        F1["Build Docker Image"]
        F2["Push to Container Registry"]
    end
    
    subgraph "Distribution Channels"
        G["PyPI Package"]
        H["Docker Container"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> D1
    D1 --> D2
    
    B --> E
    E --> E1
    E --> E2
    E1 --> E3
    E3 --> E4
    E4 --> G
    
    B --> F
    F --> F1
    F1 --> F2
    F2 --> H
    
    G --> I["pip install mitmproxy2swagger"]
    H --> J["docker run ghcr.io/alufers/mitmproxy2swagger"]
```

Sources: [.github/workflows/python.yml](), [.github/workflows/release.yml](), [.github/workflows/build_docker.yml]()

## Dependency Management in CI/CD

All workflows use Poetry for dependency management:

```mermaid
flowchart TD
    subgraph "Project Configuration"
        A["pyproject.toml"]
        B["poetry.lock"]
    end
    
    subgraph "CI/CD Setup Steps"
        C["Install Poetry 1.8.5"]
        D["poetry install"]
    end
    
    subgraph "Workflows"
        E["CI Workflow"]
        F["Release Workflow"]
    end
    
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
```

Key aspects:
- Poetry is installed in all workflows using the `abatilo/actions-poetry@v2` action
- Poetry version is fixed at 1.8.5 for consistent behavior across all workflows
- Dependencies are installed with `poetry install`
- The release workflow manages versioning through Poetry's built-in version commands

Sources: [.github/workflows/python.yml:28-34](), [.github/workflows/release.yml:28-34]()

## Summary

The mitmproxy2swagger CI/CD pipeline provides:

1. **Automated Testing**: Ensures code quality with each change
2. **Streamlined Releases**: Semi-automated version management and package publishing
3. **Container Deployment**: Automated Docker image builds and publishing
4. **Consistent Environments**: Uses the same dependency management across all environments

This pipeline enables developers to focus on feature development while ensuring reliable, consistent, and automated deployments of the mitmproxy2swagger tool.

Sources: [.github/workflows/python.yml](), [.github/workflows/release.yml](), [.github/workflows/build_docker.yml]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/export_har_button.png](docs/export_har_button.png)
- [docs/video.mp4](docs/video.mp4)
- [example_outputs/lisek-static.html](example_outputs/lisek-static.html)

</details>



This page explains how to run mitmproxy2swagger using Docker. Docker provides a consistent environment for running the tool without having to install dependencies directly on your host system. For installation without Docker, see [Installation and Setup](#2).

## Docker Container Architecture

The mitmproxy2swagger Docker implementation uses a multi-stage build process to create an efficient and lightweight container. The container provides all the necessary dependencies while maintaining a small image size and allowing for easy execution of the tool.

### Docker Container Structure

```mermaid
graph TD
    subgraph "Host_Machine"
        FlowFiles["mitmproxy Flow Files (.flow)"] 
        HarFiles["HAR Files (.har)"]
        OpenAPIYAML["OpenAPI YAML (.yaml)"]
    end
    
    subgraph "Docker_Container"
        EntryPoint["ENTRYPOINT mitmproxy2swagger"]
        MitmReader["mitmproxy_capture_reader.py"]
        HarReader["har_capture_reader.py"]
        CoreEngine["mitmproxy2swagger.py"]
        SwaggerUtil["swagger_util.py"]
        
        EntryPoint --> CoreEngine
        MitmReader --> CoreEngine
        HarReader --> CoreEngine
        CoreEngine --> SwaggerUtil
        SwaggerUtil --> CoreEngine
    end
    
    FlowFiles -->|"mounted volume"| MitmReader
    HarFiles -->|"mounted volume"| HarReader
    CoreEngine --> OpenAPIYAML
```

Sources: [README.md:27-30](), [Dockerfile:1-24]()

## Docker Image Build Process

The Dockerfile uses a multi-stage build approach to create an optimized container image:

```mermaid
graph TD
    subgraph "Builder_Stage"
        BuilderImage["python:3.12-slim-bookworm"]
        UVInstall["Install UV package manager"]
        PoetryInstall["Install poetry & poetry-plugin-export"]
        DepsExport["Export dependencies to requirements.txt"]
        CodeCopy["Copy source code"]
        BuildWheel["Build wheel package"]
        InstallWheel["Install wheel in /venv"]
    end
    
    subgraph "Final_Stage"
        FinalImage["python:3.12-slim-bookworm"]
        CopyVenv["Copy /venv from builder"]
        SetEnvironment["Set Python environment variables"]
        SetEntrypoint["Set ENTRYPOINT to mitmproxy2swagger"]
    end
    
    BuilderImage --> UVInstall
    UVInstall --> PoetryInstall
    PoetryInstall --> DepsExport
    DepsExport --> CodeCopy
    CodeCopy --> BuildWheel
    BuildWheel --> InstallWheel
    
    InstallWheel --> CopyVenv
    FinalImage --> CopyVenv
    CopyVenv --> SetEnvironment
    SetEnvironment --> SetEntrypoint
```

Sources: [Dockerfile:1-24]()

## Building the Docker Image

If you prefer to build the Docker image yourself instead of using a pre-built image, you can do so with the following commands:

```bash
git clone git@github.com:alufers/mitmproxy2swagger.git
cd mitmproxy2swagger
docker build -t mitmproxy2swagger .
```

This will create a local image tagged as `mitmproxy2swagger` that you can use to run the tool.

Sources: [README.md:27-30]()

## Running mitmproxy2swagger with Docker

### Usage Workflow

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker Container"
    participant CLI as "mitmproxy2swagger CLI"
    participant Reader as "CaptureReader"
    participant Core as "mitmproxy2swagger.py"
    participant Util as "swagger_util.py"
    
    User->>Docker: "docker run -v $PWD:/app mitmproxy2swagger -i flow -o schema -p prefix"
    Docker->>CLI: "Execute with input parameters"
    CLI->>Reader: "Read captured requests"
    Reader->>Core: "Return HTTP flows"
    Core->>Util: "Generate initial schema"
    Util->>Core: "Return schema with x-path-templates"
    Core->>Docker: "First pass output"
    Docker->>User: "Initial OpenAPI specification"
    
    User->>User: "Edit schema (remove ignore: prefixes)"
    User->>Docker: "docker run (second pass with same parameters)"
    Docker->>CLI: "Execute with same parameters"
    CLI->>Reader: "Read captured requests again"
    Reader->>Core: "Return HTTP flows"
    Core->>Util: "Extract params, bodies, schemas"
    Util->>Core: "Return Swagger components"
    Core->>Docker: "Final output"
    Docker->>User: "Complete OpenAPI specification"
```

Sources: [README.md:61-104]()

### First Pass

To run the first pass of mitmproxy2swagger using Docker, mount your current directory to `/app` in the container and run:

```bash
docker run -it -v $PWD:/app mitmproxy2swagger -i <path_to_mitmproxy_flow> -o <path_to_output_schema> -p <api_prefix>
```

This command will:
1. Mount your current directory to `/app` in the container
2. Run mitmproxy2swagger with the specified input, output, and API prefix
3. Generate an initial schema with `x-path-templates` section

The paths provided to `-i` and `-o` should be relative to your current directory, as they'll be accessed through the `/app` mount point inside the container.

Sources: [README.md:61-65]()

### Second Pass

After editing the schema file to remove the `ignore:` prefix from the paths you want to include, run:

```bash
docker run -it -v $PWD:/app mitmproxy2swagger -i <path_to_mitmproxy_flow> -o <path_to_output_schema> -p <api_prefix> [--examples]
```

The second pass will:
1. Read the edited schema file
2. Generate detailed endpoint descriptions for paths without the `ignore:` prefix
3. Create a complete OpenAPI specification

Optional flags like `--examples` will add example data to requests and responses. The `--headers` flag will add headers data to requests and responses.

Sources: [README.md:97-104]()

### Using with HAR Files

Docker deployment works seamlessly with HAR files as well. The command syntax remains the same, just provide a HAR file as input:

```bash
docker run -it -v $PWD:/app mitmproxy2swagger -i <path_to_har_file> -o <path_to_output_schema> -p <api_prefix>
```

mitmproxy2swagger will automatically detect the HAR file format and process it appropriately.

Sources: [README.md:112-120]()

## Environment Variables

The Docker container sets the following environment variables to optimize Python's behavior in a containerized environment:

| Environment Variable | Value | Purpose |
|---------------------|-------|---------|
| PYTHONFAULTHANDLER | 1 | Enables Python's fault handler to produce tracebacks on fatal errors |
| PYTHONHASHSEED | random | Randomizes hash values for security reasons |
| PYTHONUNBUFFERED | 1 | Forces Python to run in unbuffered mode, preventing output buffering |

These settings ensure reliable execution of the Python application within the container.

Sources: [Dockerfile:16-19]()

## Best Practices and Troubleshooting

### Volume Mounting

Always use the `-v` or `--volume` flag to mount your working directory to `/app` in the container. This allows the container to access your files:

```bash
docker run -it -v $PWD:/app mitmproxy2swagger [commands]
```

If you're working in a different directory than where your files are located, adjust the mount path accordingly:

```bash
docker run -it -v /path/to/your/files:/app mitmproxy2swagger [commands]
```

### File Permissions

If you encounter permission issues when the container writes files to your mounted volume, you can:

1. Use `chmod` to adjust permissions on your host directory before mounting
2. Run Docker with the `--user` flag to match your host user ID:

```bash
docker run -it --user $(id -u):$(id -g) -v $PWD:/app mitmproxy2swagger [commands]
```

### Container Cleanup

Docker containers can accumulate over time. Run the following commands periodically to clean up:

```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune
```

### Common Issues

If you encounter "file not found" errors, ensure:
1. The paths are relative to your mounted directory
2. The files exist within the mounted directory
3. The Docker volume is properly mounted

Sources: [README.md:61-104]()

---

# Page: Example Use Cases

# Example Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/export_har_button.png](docs/export_har_button.png)
- [docs/mitmweb_save.png](docs/mitmweb_save.png)
- [docs/video.mp4](docs/video.mp4)
- [example_outputs/lisek-out.swagger.yml](example_outputs/lisek-out.swagger.yml)
- [example_outputs/lisek-static.html](example_outputs/lisek-static.html)
- [testdata/form_data_flows](testdata/form_data_flows)
- [testdata/sklep.lisek.app.har](testdata/sklep.lisek.app.har)
- [testdata/test_flows](testdata/test_flows)

</details>



This page demonstrates practical applications of mitmproxy2swagger, showing how the tool can be used to generate OpenAPI specifications from captured network traffic in various real-world scenarios. For installation and basic usage instructions, see [Installation and Setup](#2) and [Usage Guide](#3).

## Real-World API Documentation Scenarios

Let's explore common scenarios where mitmproxy2swagger excels at generating API documentation.

### Documenting Mobile App APIs

Mobile applications often rely on undocumented APIs. Using mitmproxy2swagger, you can document these APIs through the following workflow:

```mermaid
flowchart TD
    subgraph "Mobile API Documentation Process"
        A["Setup Proxy on Mobile Device"] --> B["Route Traffic Through mitmproxy"]
        B --> C["Capture App Network Interactions"]
        C --> D["Save mitmproxy Flow"]
        D --> E["Run First Pass with mitmproxy2swagger"]
        E --> F["Edit Generated Schema"]
        F --> G["Run Second Pass"]
        G --> H["Finalize OpenAPI Documentation"]
    end
```

Sources: [README.md:38-106]()

### Documenting Web Application APIs

For web applications, you can use the browser's Developer Tools to export network traffic as HAR files:

```mermaid
flowchart TD
    subgraph "Web Application API Documentation"
        A["Navigate to Web Application"] --> B["Open Browser DevTools"]
        B --> C["Perform API Actions in Application"]
        C --> D["Export Traffic as HAR File"]
        D --> E["Process with mitmproxy2swagger"]
        E --> F["Edit Generated Schema"]
        F --> G["Run Second Pass Processing"]
        G --> H["Complete OpenAPI Specification"]
    end
```

Sources: [README.md:112-121](), [docs/export_har_button.png]()

## E-commerce API Example

The following diagram illustrates a real example of using mitmproxy2swagger to document an e-commerce API:

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant MITMProxy as "mitmproxy"
    participant MITMProxy2Swagger as "mitmproxy2swagger"
    participant OpenAPI as "OpenAPI Spec"

    User->>Browser: Visit e-commerce site
    Browser->>MITMProxy: Capture API calls (through proxy)
    User->>Browser: Interact with product catalog
    Browser->>MITMProxy: /api/products
    User->>Browser: View shopping cart
    Browser->>MITMProxy: /api/basket
    User->>Browser: Apply coupon code
    Browser->>MITMProxy: /api/basket/coupons/attach/{id}
    User->>MITMProxy: Save flows to file
    User->>MITMProxy2Swagger: First pass (-i flowfile -o swagger.yml -p /api)
    MITMProxy2Swagger->>OpenAPI: Generate initial schema with x-path-templates
    User->>OpenAPI: Edit schema (remove ignore: prefixes)
    User->>MITMProxy2Swagger: Second pass (same parameters)
    MITMProxy2Swagger->>OpenAPI: Generate complete API documentation
```

Sources: [README.md:70-93](), [testdata/sklep.lisek.app.har:9-123]()

### Example Output

A successfully processed e-commerce API might produce endpoints like these:

| Endpoint | Method | Description |
|----------|--------|-------------|
| /mobileversion | GET | Retrieves mobile app version information |
| /darkstores | GET | Lists available store locations |
| /basket | GET | Retrieves the current shopping cart |
| /basket/add | POST | Adds an item to the shopping cart |
| /basket/coupons/attach/{id} | POST | Applies a coupon to the cart |

Sources: [example_outputs/lisek-out.swagger.yml:9-109]()

## Form Data Handling Use Case

mitmproxy2swagger can extract and document form data submissions, which is useful for APIs that use form data instead of JSON.

```mermaid
flowchart TD
    subgraph "Form Data Extraction Process"
        A["Capture Form Submission"] --> B["Identify form-urlencoded Content-Type"]
        B --> C["Extract Form Parameters"]
        C --> D["Generate Parameter Schema in OpenAPI"]
        D --> E["Define Request Body Schema"]
        E --> F["Create Example Request with Form Data"]
    end
```

Consider this example of a form submission captured by mitmproxy:

```
POST /post HTTP/2
Host: httpbin.org
User-Agent: curl/8.0.1
Accept: */*
Content-Type: application/x-www-form-urlencoded
Content-Length: 27

param1=value1&param2=value2
```

mitmproxy2swagger correctly identifies this as form data and generates an appropriate schema definition.

Sources: [testdata/form_data_flows:1-134]()

## Integrating with CI/CD Pipelines

mitmproxy2swagger can be integrated into CI/CD pipelines to maintain up-to-date API documentation:

```mermaid
flowchart TD
    subgraph "CI/CD Integration"
        A["Automated Test Suite"] --> B["Run Tests with Proxy Capturing"]
        B --> C["mitmproxy Flow File"] 
        C --> D["Run mitmproxy2swagger"]
        D --> E["Compare with Existing Schema"]
        E --> F["Update API Documentation"]
        F --> G["Deploy Updated Documentation"]
    end
```

### Docker-based Workflow

For containerized environments, mitmproxy2swagger provides a Docker image:

```mermaid
flowchart TD
    subgraph "Docker Workflow"
        A["Application in Container"] --> B["mitmproxy Container"]
        B --> C["Store Flow Files in Volume"]
        C --> D["Run mitmproxy2swagger Container"]
        D --> E["Mount Volume with Flows"]
        E --> F["Generate OpenAPI Spec"]
        F --> G["Mount Output Volume"]
        G --> H["Use Generated Spec in Documentation Container"]
    end
```

Sources: [README.md:27-30](), [README.md:64-65](), [README.md:100-103]()

## Working with Complex Data Types

mitmproxy2swagger can handle complex data types, including JSON objects, arrays, and form data.

```mermaid
flowchart TD
    subgraph "Complex Data Type Handling"
        A["Capture Request/Response"] --> B["Analyze Content-Type"]
        B -->|"application/json"| C["Parse JSON Structure"]
        B -->|"application/x-www-form-urlencoded"| D["Parse Form Data"]
        B -->|"multipart/form-data"| E["Parse Multipart Data"]
        C --> F["Infer Data Types and Schemas"]
        D --> F
        E --> F
        F --> G["Generate OpenAPI Schemas"]
        G --> H["Include Examples if Specified"]
    end
```

Sources: [README.md:107-111]()

## Handling Authentication and Sensitive Data

When working with authenticated APIs, it's important to handle sensitive data carefully:

```mermaid
flowchart TD
    subgraph "Authentication Handling"
        A["Capture API with Authentication"] --> B["Run First Pass"]
        B --> C["Edit Schema to Remove Sensitive Data"]
        C --> D["Consider Token Handling"]
        D --> E["Run Second Pass WITHOUT --examples Flag"]
        E --> F["Manually Add Authentication Documentation"]
        F --> G["Secure Final OpenAPI Specification"]
    end
```

When processing sensitive APIs, avoid using the `--examples` flag to prevent tokens and personal information from being included in the generated schema.

Sources: [README.md:109-110]()

## Incremental API Documentation

One powerful approach is to document APIs incrementally:

```mermaid
flowchart TD
    subgraph "Incremental Documentation"
        A["Initial API Capture"] --> B["Generate Base Schema"]
        B --> C["Additional API Capture"]
        C --> D["Run mitmproxy2swagger with Existing Schema"]
        D --> E["Merge New Endpoints"]
        E --> F["Refine and Edit Schema"]
        F --> G["Repeat for Complete Coverage"]
    end
```

mitmproxy2swagger can be run multiple times with different flow captures, safely merging the captured data into a comprehensive API specification.

Sources: [README.md:67-68]()

## Technical Workflow Detail

This diagram illustrates the technical relationship between the captured traffic and the generated OpenAPI components:

```mermaid
flowchart LR
    subgraph "Data Transformation Flow"
        A["HTTP Request/Response Pairs"] --> B["mitmproxy_capture_reader.py / har_capture_reader.py"]
        B --> C["mitmproxy2swagger.py"]
        C --> D["Path Extraction"]
        C --> E["Parameter Detection"]
        C --> F["Schema Inference"]
        C --> G["Response Definition"]
        D & E & F & G --> H["swagger_util.py"]
        H --> I["OpenAPI YAML"]
    end
```

The data transformation process involves several key steps:

1. Request/response pairs are captured and stored in a flow file or HAR file
2. The appropriate reader parses the capture format
3. mitmproxy2swagger extracts paths, parameters, and schemas
4. swagger_util.py generates the OpenAPI components
5. The final YAML is output

Sources: [README.md:8]()

## Use Case: API Development from Scratch

For a new API under development, mitmproxy2swagger can be used to bootstrap documentation:

```mermaid
sequenceDiagram
    participant Developer
    participant API
    participant MITMProxy
    participant mitmproxy2swagger
    participant Documentation

    Developer->>API: Create initial endpoints
    Developer->>MITMProxy: Configure proxy
    Developer->>API: Test through proxy
    MITMProxy->>MITMProxy: Capture flows
    Developer->>mitmproxy2swagger: First pass processing
    mitmproxy2swagger->>Documentation: Initial schema
    Developer->>Documentation: Edit and refine paths
    Developer->>mitmproxy2swagger: Second pass processing
    mitmproxy2swagger->>Documentation: Complete schema
    Developer->>Documentation: Enhance with descriptions
    Developer->>API: Continue development
    note over Developer,Documentation: Repeat as API evolves
```

Sources: [README.md:38-111]()

## Use Case: Third-Party API Documentation

When working with third-party APIs that lack proper documentation:

```mermaid
flowchart TD
    subgraph "Documenting Third-Party APIs"
        A["Identify API Endpoints"] --> B["Capture Sample Requests/Responses"]
        B --> C["Process with mitmproxy2swagger"]
        C --> D["Select Relevant Endpoints"]
        D --> E["Generate OpenAPI Spec"]
        E --> F["Validate Against Actual API"]
        F --> G["Refine Documentation"]
        G --> H["Share with Team"]
    end
```

This approach allows developers to create accurate documentation for third-party services without relying on potentially outdated or incomplete official documentation.

Sources: [README.md:8]()

## Limitations and Edge Cases

While mitmproxy2swagger is powerful, it's important to be aware of its limitations:

1. **Comprehensive Coverage**: A single capture session may not exercise all API endpoints or parameter variations
2. **Dynamic Routes**: APIs with highly dynamic routes may require manual adjustment
3. **Non-REST APIs**: The tool is primarily designed for REST APIs; GraphQL or other API styles may require additional processing
4. **Authentication**: Stateful authentication flows might need special handling

Addressing these limitations often involves multiple capture sessions and careful editing of the generated schema.

Sources: [README.md:63-106]()

---

# Page: Working with Complex Data Types

# Working with Complex Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testdata/generic_keys_flows](testdata/generic_keys_flows)
- [testdata/generic_keys_testclient.py](testdata/generic_keys_testclient.py)
- [testdata/msgpack_testclient.py](testdata/msgpack_testclient.py)
- [testdata/testclient.py](testdata/testclient.py)

</details>



This page explains how mitmproxy2swagger handles and processes complex data types encountered in API traffic. This includes structured formats like MessagePack, JSON with dynamic keys, and other non-trivial data structures. For information about the core conversion process, see [Main Conversion Process](#4.1).

## Overview of Complex Data Type Processing

mitmproxy2swagger is designed to handle various data formats beyond simple JSON objects with static keys. The tool analyzes request and response structures to generate accurate OpenAPI schemas for:

- Binary data formats (MessagePack)
- JSON with dynamic or pattern-based keys
- Nested data structures with complex relationships

```mermaid
flowchart TD
    A["HTTP Traffic"] --> B["Content Type Detection"]
    B --> C{"Format Type"}
    C -->|"application/json"| D["JSON Parser"]
    C -->|"application/msgpack"| E["MessagePack Parser"]
    C -->|"application/x-www-form-urlencoded"| F["Form Data Parser"]
    C -->|"Other Content Types"| G["Generic Parser"]
    
    D --> H["Schema Inference Engine"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Pattern Detection"]
    I --> J["Schema Generation"]
    J --> K["OpenAPI Components"]
```

Sources: [testdata/testclient.py:7-27](), [testdata/msgpack_testclient.py:8-13]()

## MessagePack Support

MessagePack is a binary serialization format that's more efficient than JSON. mitmproxy2swagger can process MessagePack data by:

1. Detecting the `application/msgpack` content type
2. Unpacking the binary data into structured form
3. Analyzing this structure similarly to JSON
4. Generating appropriate schema components

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "mitmproxy"
    participant M2S as "mitmproxy2swagger"
    participant Parser as "msgpack Parser"
    participant Schema as "Schema Generator"
    
    Client->>Proxy: MessagePack Request
    Proxy->>M2S: Captured Flow
    M2S->>M2S: Detect content-type
    M2S->>Parser: Binary data
    Parser->>Parser: Unpack message
    Parser->>M2S: Structured data
    M2S->>Schema: Pass structure
    Schema->>M2S: OpenAPI components
    M2S->>M2S: Add to spec
```

Example in the test data shows sending MessagePack data through a proxy:

Sources: [testdata/msgpack_testclient.py:1-13](), [testdata/testclient.py:7-27]()

## Dynamic and Generic Keys

Many APIs have endpoints that return objects with dynamic keys, such as:
- Numeric IDs as property names
- UUIDs as keys
- Pattern-based keys

mitmproxy2swagger employs pattern recognition to detect such structures and generate appropriate schemas.

### Dynamic Key Detection

The tool analyzes objects with similar structures but different keys to identify patterns:

```mermaid
graph TD
    A["JSON Object"] --> B["Key Analysis"]
    B --> C{"Pattern Type"}
    
    C -->|"Numeric Keys"| D["Generate {number} Parameter"]
    C -->|"UUID Keys"| E["Generate {uuid} Parameter"]
    C -->|"Mixed Patterns"| F["Generate Generic Parameter"]
    
    D --> G["OpenAPI additionalProperties"]
    E --> G
    F --> G
```

For example, when examining an object like:

```
{
  "1234": { "data": "value" },
  "5678": { "data": "value" }
}
```

The system can generate a schema with pattern properties or additionalProperties to represent this structure in OpenAPI.

Sources: [testdata/generic_keys_testclient.py:8-45](), [testdata/generic_keys_flows:1]()

## Schema Generation Process for Complex Types

When mitmproxy2swagger encounters complex types, it follows this process:

```mermaid
flowchart TD
    A["Raw HTTP Data"] --> B["Content Detection"]
    B --> C["Structure Analysis"]
    C --> D["Field Type Inference"]
    
    D --> E{"Complex Structure?"}
    E -->|"Yes"| F["Deep Structure Analysis"]
    F --> G["Pattern Detection"]
    G --> H["Schema Component Generation"]
    
    E -->|"No"| I["Simple Type Mapping"]
    I --> H
    
    H --> J["OpenAPI Schema"]
```

For example, when processing the nested structures with UUID keys shown in the test data, the system:

1. Analyzes the overall structure
2. Identifies the UUID pattern in keys
3. Examines the common structure of values
4. Generates a schema that represents this pattern

Sources: [testdata/generic_keys_testclient.py:21-32](), [testdata/generic_keys_flows:1]()

## Content Type Mapping

mitmproxy2swagger maps different content types to appropriate OpenAPI schemas:

| Content Type | Processing Mechanism | Schema Type |
|--------------|----------------------|-------------|
| application/json | JSON parser | Object or array schema |
| application/msgpack | MessagePack unpacker | Object or array schema |
| application/x-www-form-urlencoded | Form data parser | Object schema with properties |
| multipart/form-data | Multipart parser | Object schema with properties |
| text/plain | Text parser | string schema |
| application/octet-stream | Binary parser | string schema with format: binary |

Sources: [testdata/testclient.py:7-27](), [testdata/msgpack_testclient.py:9-12]()

## Example: Processing MessagePack Data

The following example demonstrates how mitmproxy2swagger processes MessagePack data:

1. A client sends a MessagePack-encoded request
2. mitmproxy captures this traffic
3. mitmproxy2swagger detects the content type
4. MessagePack data is unpacked into structured form
5. Schema is generated based on the structure

The test client shown in the codebase demonstrates this process:

```mermaid
graph TD
    A["msgpack_data"] --> B["msgpack.packb()"]
    B --> C["HTTP Request"]
    C --> D["mitmproxy Capture"]
    D --> E["mitmproxy2swagger"]
    E --> F["Content-Type Detection"]
    F --> G["msgpack.unpackb()"]
    G --> H["Structure Analysis"]
    H --> I["Schema Generation"]
```

Sources: [testdata/msgpack_testclient.py:7-13](), [testdata/testclient.py:7-27]()

## Example: Processing Dynamic Keys

For dynamic keys in JSON structures, the process follows these steps:

1. Capture HTTP traffic with dynamic key structures
2. Analyze the pattern of keys (numeric, UUID, mixed)
3. Create an appropriate schema representation

For example, the generic_keys_testclient.py demonstrates sending data with different key types:

```mermaid
graph TD
    A["Generic Keys Data"] --> B["JSON Encode"]
    B --> C["HTTP Request"]
    C --> D["mitmproxy Capture"]
    D --> E["mitmproxy2swagger"]
    E --> F["Key Pattern Analysis"]
    F --> G["Schema with Pattern Properties"]
    
    subgraph "Key Patterns"
        P1["numeric: 1234, 5678"]
        P2["uuid: 123e4567-e89b-12d3-a456-426614174000"]
        P3["mixed: numeric + uuid"]
    end
```

Sources: [testdata/generic_keys_testclient.py:8-45](), [testdata/generic_keys_flows:1]()

## Best Practices

When working with complex data types in mitmproxy2swagger:

1. **Ensure comprehensive traffic capture**: Make sure your capture includes various instances of the same endpoint with different data structures to help the tool detect patterns

2. **Review generated schemas**: After the first pass, carefully review the schemas for complex data types and adjust as needed

3. **Manual adjustments**: For very complex patterns, you may need to manually adjust the schema during the editing phase between passes

4. **Content type headers**: Ensure your client sets the appropriate Content-Type headers in requests to help with correct detection

Sources: [testdata/testclient.py:13-14]()

## Limitations

While mitmproxy2swagger can handle many complex types, there are some limitations:

1. Very inconsistent data structures may require manual adjustments
2. Custom binary formats without standard content types may not be properly detected
3. Extremely large nested structures might be simplified in the resulting schema

For these cases, manual refinement of the generated schema is recommended between the first and second passes.