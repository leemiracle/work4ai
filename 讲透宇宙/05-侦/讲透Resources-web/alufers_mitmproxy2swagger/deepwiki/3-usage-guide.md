<!-- source: DeepWiki mcp.deepwiki.com · repo alufers/mitmproxy2swagger · page 3 Usage Guide · fetched 2026-11-16 -->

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

