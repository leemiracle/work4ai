<!-- source: DeepWiki mcp.deepwiki.com · repo alufers/mitmproxy2swagger · page 4 Core Architecture · fetched 2026-11-16 -->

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

