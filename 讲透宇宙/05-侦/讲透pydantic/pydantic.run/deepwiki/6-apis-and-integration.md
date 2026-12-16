<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic.run · page 6 APIs and Integration · fetched 2026-11-25 -->

# APIs and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [create_sandbox_demo.html](create_sandbox_demo.html)

</details>



This document covers the external APIs and integration points available for developers who want to integrate with or embed pydantic.run in their applications. For information about the internal architecture and systems, see [System Architecture](#2).

## Overview

pydantic.run provides a simple HTTP API that allows developers to programmatically create new sandboxes with predefined code files. This enables scenarios such as:

- Creating interactive code examples for documentation
- Generating shareable Python snippets with pre-populated content
- Embedding runnable code examples in blogs, tutorials, or educational materials

## Creating Sandboxes Programmatically

The primary integration point for pydantic.run is the `/new` API endpoint, which allows you to create sandboxes with specific file content.

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "/new Endpoint" as CloudflareWorker
    participant "store.ts" as Store
    participant "R2 Storage" as Storage
    
    Client->>CloudflareWorker: GET /new with files parameter
    CloudflareWorker->>Store: Process files data
    Store->>Storage: Save files content
    Storage-->>Store: Return readKey
    Store-->>CloudflareWorker: Return readKey
    CloudflareWorker-->>Client: 302 Redirect to /readKey
```

Sources: [README.md:60-96]()

### API Endpoint

The main API endpoint is:

```
https://pydantic.run/new
```

This endpoint accepts GET requests with parameters that define the code files to be included in the sandbox.

### Request Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `files` | JSON string | Array of file objects defining the code files for the sandbox |
| `tab` | string (optional) | Name of the file tab to open by default |

Each file object in the `files` array should have the following structure:

| Property | Type | Description |
|----------|------|-------------|
| `name` | string | The name of the file |
| `content` | string | The content of the file |
| `activeIndex` | number (optional) | Indicates which file/tab is open by default (highest value wins) |

### Response Handling

The `/new` endpoint responds with a 302 redirect to the newly created sandbox URL. This means you can direct users to the endpoint URL, and they will be automatically redirected to the sandbox with your code.

If the same `files` parameter is provided in multiple requests, the system will reuse the same sandbox, ensuring consistent URLs for identical code snippets.

Sources: [README.md:60-73]()

## Code Persistence and Sandbox URL Structure

When a sandbox is created, the system generates unique identifiers:

```mermaid
graph TD
    A["Client Request"] --> B["CloudflareWorker (/new)"]
    B --> C{"store.ts Check<br/>Existing Sandbox"}
    
    C -->|"No match found"| D["Create New Sandbox"]
    D --> E["Generate readKey"]
    E --> F["Generate writeKey"]
    F --> G["Store in R2 Storage"]
    G --> H["Return readKey in URL"]
    H --> I["Store writeKey in localStorage"]
    
    C -->|"Match found"| J["Reuse Existing Sandbox"]
    J --> K["Return readKey in URL"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```

Sources: [README.md:60-73]()

### URL Structure

The resulting sandbox URL will be in the format:

```
https://pydantic.run/{readKey}
```

Where `{readKey}` is a unique identifier for the sandbox.

## Integration Example

Here's a simple example of how to create a link to a new sandbox with predefined content:

```html
<script>
  const files = [
    {
      name: 'main.py',
      content: 'print("This is an example!")',
      activeIndex: 1,
    },
    {
      name: 'another.py',
      content: 'x = 42\nprint(f"The answer is {x}")',
    },
  ]
  const redirectUrl = new URL('https://pydantic.run/new')
  redirectUrl.searchParams.append('files', JSON.stringify(files))
  
  // Create link element
  const link = document.createElement('a')
  link.href = redirectUrl.toString()
  link.textContent = 'Create sandbox'
  document.body.appendChild(link)
</script>
```

Sources: [create_sandbox_demo.html:1-17](), [README.md:74-96]()

### Tab Selection

You can use the `tab` parameter to specify which file should be selected by default when the sandbox loads. This is an alternative to using `activeIndex` in file objects and has the advantage of reusing the same sandbox URL for requests that only differ in the selected tab.

Sources: [README.md:72-73]()

## Embedding in Websites and Documentation

You can embed a pydantic.run sandbox in an iframe on your website:

```html
<iframe 
  src="https://pydantic.run/{readKey}" 
  width="100%" 
  height="500" 
  frameborder="0"
></iframe>
```

Replace `{readKey}` with the identifier of your sandbox.

## Common Use Cases

### Documentation Examples

pydantic.run is particularly useful for creating interactive code examples in documentation. For instance, to demonstrate how to use Pydantic models:

```javascript
const files = [{
  name: 'example.py',
  content: `
import pydantic

class User(pydantic.BaseModel):
    id: int
    name: str
    email: pydantic.EmailStr

user = User(id=1, name="John Doe", email="john@example.com")
print(user.model_dump_json(indent=2))
  `,
  activeIndex: 1
}]

const url = new URL('https://pydantic.run/new')
url.searchParams.append('files', JSON.stringify(files))
```

### Multi-file Examples

For more complex examples involving multiple files:

```javascript
const files = [
  {
    name: 'models.py',
    content: `
import pydantic

class Item(pydantic.BaseModel):
    name: str
    price: float
    is_offer: bool = False
    `
  },
  {
    name: 'main.py',
    content: `
from models import Item

item = Item(name="Laptop", price=999.99)
print(item.model_dump())
    `,
    activeIndex: 1
  }
]

const url = new URL('https://pydantic.run/new')
url.searchParams.append('files', JSON.stringify(files))
```

## Dependencies in Shared Code

When creating code examples, be aware that dependencies are handled in the following ways:

1. **Inferred from imports**: By default, the system will analyze import statements and install required packages.

2. **Explicit declaration**: For more control, you can use PEP 723 inline script metadata to specify dependencies:

```python
# /// script
# dependencies = ["pydantic", "email-validator"]
# ///
import pydantic

class User(pydantic.BaseModel):
    email: pydantic.EmailStr

print(User(email="user@example.com"))
```

Sources: [README.md:11-58]()

## Technical Implementation Details

The `/new` endpoint is implemented as a Cloudflare Worker that processes the request, checks for existing matching sandboxes, and interacts with Cloudflare's R2 object storage to persist the code files.

When a request is made:

1. The Cloudflare Worker parses the `files` parameter
2. It checks if a sandbox with identical content already exists
3. If found, it redirects to the existing sandbox
4. If not, it creates a new sandbox, storing the files in R2 storage
5. The user is redirected to the sandbox URL containing the read key

The storage system is designed to retain code snippets for approximately one year.

Sources: [README.md:7]()

## Limitations

- The pydantic.run API is designed for sandbox creation only; there's no public API for updating existing sandboxes without the writeKey
- Binary packages are limited to versions pre-compiled for Pyodide
- There are implicit limits on file sizes and request payload size

## Related Documentation

For more information on how the code persistence system works internally, see [Code Persistence System](#2.3).

For details on the Python execution environment, see [Python Execution System](#2.2).