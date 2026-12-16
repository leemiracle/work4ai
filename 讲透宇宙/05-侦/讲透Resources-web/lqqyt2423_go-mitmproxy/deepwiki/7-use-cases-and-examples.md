<!-- source: DeepWiki mcp.deepwiki.com · repo lqqyt2423/go-mitmproxy · page 7 Use Cases and Examples · fetched 2026-11-16 -->

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [addon/maplocal.go](addon/maplocal.go)
- [addon/mapremote.go](addon/mapremote.go)
- [addon/mapremote_test.go](addon/mapremote_test.go)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)

</details>



This page describes common use cases and practical examples for go-mitmproxy. It demonstrates how to use the tool for various scenarios including traffic inspection, request/response modification, API testing, and security analysis. For information about developing custom extensions, see [Creating Custom Addons](#3.3).

## Overview of Common Use Cases

Go-mitmproxy can be used in various scenarios where HTTP/HTTPS traffic inspection or modification is required. The following table summarizes the most common use cases:

| Use Case | Description | Key Features Used |
|----------|-------------|-------------------|
| Traffic Inspection | View and analyze HTTP/HTTPS traffic | Web Interface, Dumper Addon |
| API Testing & Debugging | Inspect and troubleshoot API interactions | Breakpoints, Request/Response Inspection |
| API Mocking | Simulate API responses without real endpoints | Map Local Addon |
| Traffic Redirection | Redirect requests to different servers | Map Remote Addon |
| Security Analysis | Inspect encrypted traffic for vulnerabilities | TLS Interception, Response Analysis |
| Content Modification | Modify requests/responses on the fly | Custom Addons |

Sources: [README.md:5-14]()

## Traffic Inspection

One of the most basic use cases for go-mitmproxy is inspecting HTTP and HTTPS traffic between clients and servers.

### Setting Up for Traffic Inspection

1. Start go-mitmproxy:
   ```bash
   go-mitmproxy
   ```

2. Configure your client (browser, mobile app, etc.) to use the proxy:
   - Proxy address: localhost:9080 (default)

3. Access the web interface at http://localhost:9081 to view traffic

### Web Interface for Traffic Analysis

The web interface allows you to:
- View detailed information of HTTP/HTTPS requests
- See formatted previews of JSON requests/responses
- View response body in binary mode when needed
- Use advanced filtering rules for complex searches
- Apply request breakpoints to intercept and modify traffic

**Diagram: Traffic Inspection Setup**

```mermaid
flowchart LR
    Client["Client\n(Browser/App)"]
    Proxy["go-mitmproxy\n(port 9080)"]
    WebUI["Web Interface\n(port 9081)"]
    Server["Target Server"]
    
    Client -->|"HTTP/HTTPS\nRequests"| Proxy
    Proxy -->|"Modified\nRequests"| Server
    Server -->|"Responses"| Proxy
    Proxy -->|"Modified\nResponses"| Client
    Proxy <-->|"Real-time\nMonitoring"| WebUI
    User -->|"View/Control"| WebUI
```

Sources: [README.md:155-165]()

### Example: Using Filter Expressions

The web interface supports complex filtering expressions to help you find specific requests:

| Filter Expression | Description |
|-------------------|-------------|
| `~m POST` | Show only POST requests |
| `~d example.com` | Show only requests to example.com |
| `~c 200` | Show only requests with status code 200 |
| `~h "Content-Type: application/json"` | Show only requests with JSON content type |
| `~b "error"` | Show only responses containing "error" in the body |

## Request and Response Modification

### Using Map Remote for Request Redirection

The Map Remote feature allows you to redirect requests from one destination to another without modifying your client application.

**Diagram: Map Remote Operation**

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "go-mitmproxy"
    participant OriginalServer as "Original Server\n(example.com)"
    participant NewServer as "New Server\n(test-server.com)"
    
    Client->>Proxy: GET https://example.com/api/resource
    
    Note over Proxy: Map Remote Rule:<br/>From: example.com/api/*<br/>To: test-server.com/test-api
    
    Proxy->>NewServer: GET https://test-server.com/test-api/resource
    NewServer->>Proxy: Response
    Proxy->>Client: Response
```

Sources: [addon/mapremote.go:1-135](), [addon/mapremote_test.go:1-236]()

### Example Map Remote Configuration

Create a JSON file (e.g., `map_remote.json`) with the following structure:

```json
{
  "Enable": true,
  "Items": [
    {
      "From": {
        "Protocol": "https",
        "Host": "example.com",
        "Method": ["GET", "POST"],
        "Path": "/api/*"
      },
      "To": {
        "Protocol": "https",
        "Host": "test-server.com",
        "Path": "/test-api"
      },
      "Enable": true
    }
  ]
}
```

Then start go-mitmproxy with this configuration:

```bash
go-mitmproxy -map_remote map_remote.json
```

This will redirect all GET and POST requests from `https://example.com/api/*` to `https://test-server.com/test-api/*` while preserving the rest of the path.

The MapRemote feature supports several path mapping rules:
1. Direct path mapping:
   - From `/hello` to `/world` → `/hello` becomes `/world`
2. Wildcard path mapping with `/*`:
   - From `/hello/*` to `/world` → `/hello/abc` becomes `/world/abc`

Sources: [addon/mapremote.go:15-43]()

### Using Map Local for Serving Local Content

The Map Local feature allows you to serve local files instead of making requests to a server, which is useful for mocking API responses or replacing remote resources.

**Diagram: Map Local Operation**

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "go-mitmproxy"
    participant LocalFS as "Local Filesystem"
    participant Server as "Original Server\n(never contacted)"
    
    Client->>Proxy: GET https://api.example.com/users
    
    Note over Proxy: Map Local Rule:<br/>From: api.example.com/users<br/>To: /path/to/mock/users.json
    
    Proxy->>LocalFS: Read /path/to/mock/users.json
    LocalFS->>Proxy: File content
    Proxy->>Client: Response with local file content
    
    Note over Server: Server is never contacted
```

Sources: [addon/maplocal.go:1-143]()

### Example Map Local Configuration

Create a JSON file (e.g., `map_local.json`) with the following structure:

```json
{
  "Enable": true,
  "Items": [
    {
      "From": {
        "Protocol": "https",
        "Host": "api.example.com",
        "Method": ["GET"],
        "Path": "/users"
      },
      "To": {
        "Path": "/path/to/mock/users.json"
      },
      "Enable": true
    },
    {
      "From": {
        "Protocol": "https",
        "Host": "api.example.com",
        "Path": "/assets/*"
      },
      "To": {
        "Path": "/path/to/local/assets"
      },
      "Enable": true
    }
  ]
}
```

Then start go-mitmproxy with this configuration:

```bash
go-mitmproxy -map_local map_local.json
```

This will:
1. Serve `/path/to/mock/users.json` when a request is made to `https://api.example.com/users`
2. For requests to `https://api.example.com/assets/*`, serve corresponding files from the `/path/to/local/assets` directory

Sources: [addon/maplocal.go:94-142]()

## API Testing and Debugging

### Testing Application API Interactions

Go-mitmproxy is particularly useful for testing how applications interact with APIs, especially when direct access to application code is limited or debugging is challenging.

**Diagram: API Testing Workflow**

```mermaid
flowchart TD
    subgraph "Testing Environment"
        App["Application\nUnder Test"]
        Proxy["go-mitmproxy"]
        API["API Endpoint"]
        Tester["Tester"]
    end
    
    App -->|"1. Makes API\nRequests"| Proxy
    Proxy -->|"2. Forwards Request\n(maybe modified)"| API
    API -->|"3. Returns\nResponse"| Proxy
    Proxy -->|"4. Returns Response\n(maybe modified)"| App
    
    Tester -->|"5. Observes and\nModifies Traffic"| Proxy
    
    subgraph "Common Testing Actions"
        A["Verify Request Format"]
        B["Test Error Handling"]
        C["Modify Response Status"]
        D["Inject Test Data"]
        E["Simulate Latency"]
    end
    
    Tester --- A
    Tester --- B
    Tester --- C
    Tester --- D
    Tester --- E
```

### API Debugging Scenarios

| Scenario | How go-mitmproxy Helps |
|----------|------------------------|
| Unexpected API Responses | Inspect the actual response content for error messages or unexpected data |
| Authentication Issues | Examine headers and authentication tokens in requests |
| Data Formatting Problems | Compare request payload against API requirements |
| API Versioning Conflicts | Inspect API version headers and response compatibility |
| Performance Issues | Measure response times and payload sizes |

### Example: Debugging a Mobile App API

When debugging a mobile application's API interactions:

1. Set up the mobile device to use go-mitmproxy as HTTP proxy
2. Install the mitmproxy CA certificate on the device
3. Start the proxy with verbose logging:
   ```bash
   go-mitmproxy -debug 1
   ```
4. Use the web interface to observe API calls made by the app
5. Use breakpoints to pause and modify requests for testing different scenarios

## Security Analysis

### Analyzing HTTPS Traffic for Security Issues

Go-mitmproxy can be used to inspect encrypted HTTPS traffic for security vulnerabilities or data leakage.

**Diagram: Security Analysis Process**

```mermaid
flowchart LR
    client["Client\nApplication"]
    proxy["go-mitmproxy\nWith TLS Interception"]
    server["Server"]
    analyst["Security\nAnalyst"]
    
    subgraph "Security Checks"
        check1["Sensitive Data\nExposure"]
        check2["Authentication\nVulnerabilities"]
        check3["HTTPS\nImplementation"]
        check4["Authorization\nIssues"]
        check5["Input\nValidation"]
    end
    
    client -->|"Encrypted\nTraffic"| proxy
    proxy -->|"Decrypted for\nInspection"| analyst
    proxy -->|"Re-encrypted\nTraffic"| server
    
    analyst --- check1
    analyst --- check2
    analyst --- check3
    analyst --- check4
    analyst --- check5
```

Sources: [README.md:5-14]()

### Security Testing Scenarios

| Security Testing Scenario | Implementation with go-mitmproxy |
|---------------------------|----------------------------------|
| Sensitive Data Leakage | Monitor for PII, credentials, or tokens sent in plain text or in URLs |
| Authentication Bypass | Modify authentication headers to test server validation |
| API Security Testing | Remove or modify security tokens to test authorization |
| SSL/TLS Implementation | Check for certificate validation issues in clients |
| Mobile App Security | Intercept mobile app traffic to detect hidden endpoints or insecure communications |

### Example: Testing for Session Token Security

To test how an application handles session tokens:

1. Start go-mitmproxy and set up your client to use it
2. Log in to the application to capture the authentication flow
3. In the web interface, find the authentication response with the session token
4. Create a breakpoint for subsequent requests
5. When a request is intercepted, try modifying the session token slightly to test if the server properly validates it
6. Check if expired tokens are properly rejected by modifying timestamps or other token components

## Extending Functionality with Addons

While go-mitmproxy includes several built-in addons (Dumper, MapRemote, MapLocal), you can create custom addons for specific use cases.

**Diagram: Addon Integration with Request/Response Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "go-mitmproxy"
    participant Addon as "Custom Addon"
    participant Server
    
    Client->>Proxy: HTTP Request
    
    Proxy->>Addon: ClientConnected
    Proxy->>Addon: Requestheaders
    
    Note over Addon: Inspect or modify<br>request headers
    
    Proxy->>Addon: Request
    
    Note over Addon: Inspect or modify<br>request body
    
    Proxy->>Server: Modified Request
    Proxy->>Addon: ServerConnected
    
    Server->>Proxy: HTTP Response
    
    Proxy->>Addon: Responseheaders
    
    Note over Addon: Inspect or modify<br>response headers
    
    Proxy->>Addon: Response
    
    Note over Addon: Inspect or modify<br>response body
    
    Proxy->>Client: Modified Response
    
    Proxy->>Addon: ServerDisconnected
    Proxy->>Addon: ClientDisconnected
```

Sources: [README.md:115-151]()

### Example: Simple Request Logger Addon

A basic addon that logs request details to a file might be implemented like this:

```go
package main

import (
    "log"
    "os"

    "github.com/lqqyt2423/go-mitmproxy/proxy"
)

type RequestLogger struct {
    proxy.BaseAddon
    logFile *os.File
}

func (r *RequestLogger) Request(f *proxy.Flow) {
    log.Fprintf(r.logFile, "Request: %s %s\n", f.Request.Method, f.Request.URL)
}

func main() {
    opts := &proxy.Options{
        Addr: ":9080",
    }

    p, err := proxy.NewProxy(opts)
    if err != nil {
        log.Fatal(err)
    }

    // Create and add the custom addon
    logFile, _ := os.Create("requests.log")
    logger := &RequestLogger{logFile: logFile}
    p.AddAddon(logger)

    log.Fatal(p.Start())
}
```

For more complex addon examples, refer to the examples directory in the repository.

## Performance Benchmarking

Go-mitmproxy can be used to measure API performance and identify bottlenecks.

### Example: API Performance Testing

1. Start go-mitmproxy with detailed logging:
   ```bash
   go-mitmproxy -debug 1
   ```

2. Create a custom addon that measures response times:
   ```go
   type PerformanceMonitor struct {
       proxy.BaseAddon
   }

   func (pm *PerformanceMonitor) Requestheaders(f *proxy.Flow) {
       f.StartTime = time.Now()
   }

   func (pm *PerformanceMonitor) Response(f *proxy.Flow) {
       duration := time.Since(f.StartTime)
       log.Printf("Request to %s took %v", f.Request.URL, duration)
   }
   ```

3. Analyze the resulting performance data to identify slow endpoints or patterns

## Conclusion

Go-mitmproxy provides a powerful platform for inspecting, modifying, and analyzing HTTP/HTTPS traffic. By leveraging its web interface, built-in addons like Map Remote and Map Local, and the ability to create custom addons, you can address a wide range of use cases from API testing to security analysis.

For information on creating more complex custom addons, refer to [Creating Custom Addons](#3.3). To understand more about the core proxy system and how it processes requests, see [Request and Response Flow](#2.3).

---

