<!-- source: DeepWiki mcp.deepwiki.com · repo alufers/mitmproxy2swagger · page 7 Example Use Cases · fetched 2026-11-16 -->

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

