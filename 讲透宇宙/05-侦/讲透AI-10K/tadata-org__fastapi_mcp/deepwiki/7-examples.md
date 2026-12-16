<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 7 Examples · fetched 2026-11-19 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [examples/03_custom_exposed_endpoints_example.py](examples/03_custom_exposed_endpoints_example.py)
- [examples/04_separate_server_example.py](examples/04_separate_server_example.py)
- [examples/README.md](examples/README.md)
- [examples/shared/apps/items.py](examples/shared/apps/items.py)

</details>



This page provides an overview of the practical code examples included with fastapi-mcp. These examples demonstrate common integration patterns, deployment strategies, and configuration options. Each example is a working Python script that can be executed directly to see fastapi-mcp in action.

For detailed code walkthroughs of specific categories:
- Basic integration patterns: see [Basic Usage Examples](#7.1)
- Authentication and authorization patterns: see [Authentication Examples](#7.2)
- Endpoint filtering and customization: see [Filtering and Customization Examples](#7.3)

For architectural patterns and deployment strategies, see [Deployment Patterns](#4).

---

## Example Repository Structure

All examples are located in the `examples/` directory and share common components to minimize duplication. The structure separates reusable FastAPI applications from the example scripts themselves.

**File Structure Diagram**

```mermaid
graph TB
    subgraph "examples/"
        README["README.md<br/>(Example index)"]
        
        subgraph "Example Scripts"
            EX01["01_basic_usage_example.py"]
            EX02["02_full_schema_description_example.py"]
            EX03["03_custom_exposed_endpoints_example.py"]
            EX04["04_separate_server_example.py"]
            EX05["05_reregister_tools_example.py"]
            EX06["06_custom_mcp_router_example.py"]
            EX07["07_configure_http_timeout_example.py"]
        end
        
        subgraph "shared/"
            subgraph "shared/apps/"
                ItemsApp["items.py<br/>(Sample FastAPI app)"]
            end
            Setup["setup.py<br/>(Logging utilities)"]
        end
    end
    
    EX01 --> ItemsApp
    EX01 --> Setup
    EX02 --> ItemsApp
    EX02 --> Setup
    EX03 --> ItemsApp
    EX03 --> Setup
    EX04 --> ItemsApp
    EX04 --> Setup
    EX05 --> ItemsApp
    EX05 --> Setup
    EX06 --> ItemsApp
    EX06 --> Setup
    EX07 --> ItemsApp
    EX07 --> Setup
    
    style ItemsApp fill:#e1f5ff
    style Setup fill:#fff4e1
```

Sources: [examples/README.md:1-12](), [examples/04_separate_server_example.py:1-35](), [examples/03_custom_exposed_endpoints_example.py:1-72](), [examples/shared/apps/items.py:1-126]()

---

## Shared Components

All examples utilize common components to ensure consistency and demonstrate realistic FastAPI applications.

### Items API Application

The shared Items API (`examples/shared/apps/items.py`) provides a complete CRUD API for managing items. This FastAPI application includes:

| Endpoint | Method | Operation ID | Tags | Purpose |
|----------|--------|--------------|------|---------|
| `/items/` | GET | `list_items` | `items` | List all items with pagination |
| `/items/{item_id}` | GET | `get_item` | `items` | Retrieve a specific item |
| `/items/` | POST | `create_item` | `items` | Create a new item |
| `/items/{item_id}` | PUT | `update_item` | `items` | Update an existing item |
| `/items/{item_id}` | DELETE | `delete_item` | `items` | Delete an item |
| `/items/search/` | GET | `search_items` | `search` | Search items with filters |

The API includes pre-populated sample data with 5 items (hammer, screwdriver, wrench, saw, drill) to enable immediate testing.

**Data Model**

The `Item` model defined in [examples/shared/apps/items.py:13-18]() includes:
- `id`: integer identifier
- `name`: item name (string)
- `description`: optional description
- `price`: floating-point price
- `tags`: list of string tags

Sources: [examples/shared/apps/items.py:10-126]()

---

## Example Categories and Progression

The examples are numbered to suggest a learning progression from basic to advanced usage patterns.

**Example Progression Flow**

```mermaid
graph LR
    subgraph "Basic Concepts"
        E01["01_basic_usage_example.py<br/>Same-app deployment"]
        E02["02_full_schema_description_example.py<br/>Response schema config"]
    end
    
    subgraph "Filtering & Selection"
        E03["03_custom_exposed_endpoints_example.py<br/>Operation and tag filtering"]
    end
    
    subgraph "Deployment Patterns"
        E04["04_separate_server_example.py<br/>Separate-app deployment"]
        E05["05_reregister_tools_example.py<br/>Dynamic route registration"]
    end
    
    subgraph "Advanced Configuration"
        E06["06_custom_mcp_router_example.py<br/>Custom routing config"]
        E07["07_configure_http_timeout_example.py<br/>HTTP client customization"]
    end
    
    E01 --> E02
    E02 --> E03
    E03 --> E04
    E04 --> E05
    E05 --> E06
    E06 --> E07
    
    E01 -.->|"Core concept"| E04
    E02 -.->|"Config pattern"| E07
    E03 -.->|"Filtering logic"| E05
```

Sources: [examples/README.md:1-12]()

### Basic Usage (Examples 01-02)

These examples demonstrate fundamental integration patterns:

- **Example 01**: Minimal integration using `FastApiMCP` class with same-app deployment via `mount_http()`
- **Example 02**: Customizing response schemas with `include_response_schemas` and `include_response_schema_description` parameters

See [Basic Usage Examples](#7.1) for detailed walkthroughs.

### Endpoint Filtering (Example 03)

Example 03 demonstrates all filtering mechanisms available in `FastApiMCP`:

| Filter Type | Parameter | Example Usage |
|-------------|-----------|---------------|
| Include operations | `include_operations` | `["get_item", "list_items"]` |
| Exclude operations | `exclude_operations` | `["create_item", "update_item", "delete_item"]` |
| Include tags | `include_tags` | `["items"]` |
| Exclude tags | `exclude_tags` | `["search"]` |
| Combined filters | Multiple parameters | Operations OR tags (greedy matching) |

The example creates five separate `FastApiMCP` instances with different filter configurations mounted at different paths: `/include-operations-mcp`, `/exclude-operations-mcp`, `/include-tags-mcp`, `/exclude-tags-mcp`, and `/combined-include-mcp`.

**Filtering Rules** (from [examples/03_custom_exposed_endpoints_example.py:3-8]()):
- Cannot combine `include_operations` with `exclude_operations`
- Cannot combine `include_tags` with `exclude_tags`
- Can combine operation filtering with tag filtering
- When combining filters, uses greedy matching (endpoints matching either criteria are included)

See [Filtering and Customization Examples](#7.3) for more details.

Sources: [examples/03_custom_exposed_endpoints_example.py:1-72]()

### Deployment Patterns (Examples 04-05)

These examples showcase different architectural approaches:

**Example 04: Separate Server Deployment**

Demonstrates creating an MCP server from one FastAPI app and mounting it to a different app. This pattern is useful when:
- The MCP server needs different operational characteristics (scaling, monitoring)
- The original API should remain unexposed to MCP clients
- Separate security boundaries are required

**Deployment Architecture**

```mermaid
graph LR
    subgraph "Original API"
        ItemsApp["items.py<br/>FastAPI(app)<br/>Port 8001"]
    end
    
    subgraph "MCP Server Process"
        MCPApp["FastAPI(mcp_app)<br/>Port 8000"]
        MCP["FastApiMCP(app)"]
    end
    
    subgraph "Clients"
        LLM["LLM/MCP Client"]
    end
    
    ItemsApp -.->|"Source only<br/>(not running)"| MCP
    MCP -->|"mount_http()"| MCPApp
    LLM -->|"HTTP requests"| MCPApp
    MCPApp -->|"Internal ASGI calls"| ItemsApp
    
    style MCPApp fill:#e1f5ff
    style ItemsApp fill:#fff4e1
```

The key pattern shown in [examples/04_separate_server_example.py:21-26]() is:
1. Create `FastApiMCP` instance from the original app
2. Create a separate `FastAPI()` instance for the MCP server
3. Mount MCP to the separate app using `mount_http(mcp_app)`
4. Run only the MCP app, leaving the original API unexposed

**Example 05: Dynamic Route Registration**

Demonstrates using `setup_server()` to register routes added after `FastApiMCP` initialization. This pattern supports:
- Late-binding route registration
- Dynamic API composition
- Plugin architectures

See [Dynamic Route Registration](#4.3) for the complete pattern.

Sources: [examples/04_separate_server_example.py:1-35](), [examples/README.md:8-9]()

### Advanced Configuration (Examples 06-07)

**Example 06: Custom MCP Router**

Demonstrates advanced routing configuration for the MCP endpoints, including custom path prefixes and route parameters.

**Example 07: HTTP Timeout Configuration**

Shows how to customize the HTTP client used for internal FastAPI communication. This is important when:
- Endpoints have long processing times
- Custom transport behavior is needed
- Specific timeout policies are required

See [HTTP Client Configuration](#3.4) for configuration details.

Sources: [examples/README.md:10-11]()

---

## Common Patterns in Examples

Several patterns appear consistently across examples:

### Initialization Pattern

```python
from fastapi_mcp import FastApiMCP
from examples.shared.apps.items import app

mcp = FastApiMCP(app, name="Custom Name")
```

All examples import the shared `app` from `examples.shared.apps.items` and create a `FastApiMCP` instance.

### Mounting Pattern

Examples demonstrate two mounting approaches:

**Same-App Mounting** (Examples 01-03, 05-07):
```python
mcp.mount_http()  # Mounts to the same app used for initialization
```

**Separate-App Mounting** (Example 04):
```python
mcp_app = FastAPI()
mcp.mount_http(mcp_app)  # Mounts to a different app
```

### Logging Setup

All examples call `setup_logging()` from [examples/shared/setup.py]() to configure consistent logging output for demonstration purposes.

Sources: [examples/04_separate_server_example.py:8-26](), [examples/03_custom_exposed_endpoints_example.py:10-60]()

---

## Running the Examples

Each example can be executed directly as a standalone script:

```bash
# Navigate to the repository root
cd fastapi_mcp

# Run any example
python -m examples.01_basic_usage_example

# Or with uvicorn explicitly
uvicorn examples.01_basic_usage_example:app --reload
```

The examples include conditional execution blocks using `if __name__ == "__main__"` that automatically start uvicorn when run directly. Default configuration:
- Host: `0.0.0.0` (all interfaces)
- Port: `8000`

After starting an example, the MCP server is available at:
- HTTP transport: `http://localhost:8000/mcp` (default)
- SSE transport: `http://localhost:8000/sse` (if mounted)

Testing examples with an MCP client is covered in [Using with MCP Clients](#6).

Sources: [examples/04_separate_server_example.py:31-34](), [examples/03_custom_exposed_endpoints_example.py:62-71](), [CONTRIBUTING.md:41-57]()

---

