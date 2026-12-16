<!-- source: DeepWiki mcp.deepwiki.com · repo lqqyt2423/go-mitmproxy · page 3 Addon System · fetched 2026-11-16 -->

# Addon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon/decoder.go](addon/decoder.go)
- [addon/dumper.go](addon/dumper.go)
- [addon/maplocal.go](addon/maplocal.go)
- [addon/mapremote.go](addon/mapremote.go)
- [addon/mapremote_test.go](addon/mapremote_test.go)
- [examples/change-html/main.go](examples/change-html/main.go)
- [examples/http-add-header/main.go](examples/http-add-header/main.go)
- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)

</details>



The Addon System is a core extension mechanism of go-mitmproxy that allows you to customize, modify, and extract information from HTTP(S) traffic. This page documents the design and implementation of the addon system, how to use built-in addons, and how to create your own custom addons.

For information about the Core Proxy System that runs the addons, see [Core Proxy System](#2).

## Overview of the Addon System

The addon system provides a series of hook points into the HTTP request/response processing flow. Each addon can implement any number of these hooks to perform custom actions at specific stages of processing.

```mermaid
graph TD
    subgraph "Proxy Core"
        ProxyInstance["Proxy Instance"]
        AddonManager["Addon Management"]
        FlowProcessing["Flow Processing"]
    end
    
    subgraph "Addon System"
        AddonInterface["Addon Interface"]
        BaseAddon["BaseAddon"]
        
        subgraph "Built-in Addons"
            Dumper["Dumper"]
            MapRemote["MapRemote"]
            MapLocal["MapLocal"]
            Decoder["Decoder"]
        end
        
        subgraph "Custom Addons"
            CustomAddon1["Custom Addon"]
            CustomAddon2["Custom Addon"]
        end
    end
    
    ProxyInstance --> AddonManager
    AddonManager --> AddonInterface
    FlowProcessing --> AddonInterface
    
    AddonInterface --> BaseAddon
    BaseAddon --> Dumper
    BaseAddon --> MapRemote
    BaseAddon --> MapLocal
    BaseAddon --> Decoder
    BaseAddon --> CustomAddon1
    BaseAddon --> CustomAddon2
```

Sources: [proxy/proxy.go:29-29](), [proxy/proxy.go:63-65]()

## Addon Registration and Execution

Addons are registered with the proxy instance through the `AddAddon` method, and they are executed in the order they were added. This order is important to consider when designing complex addon chains where one addon might depend on the modifications made by another.

```mermaid
sequenceDiagram
    participant Main as "Main Application"
    participant Proxy as "Proxy Instance"
    participant Addon1 as "First Addon"
    participant Addon2 as "Second Addon"
    participant Flow as "HTTP Flow"
    
    Main->>Proxy: NewProxy(opts)
    Main->>Proxy: AddAddon(addon1)
    Main->>Proxy: AddAddon(addon2)
    Main->>Proxy: Start()
    
    Note over Proxy,Flow: HTTP Request Received
    
    Proxy->>Flow: Create Flow Object
    Proxy->>Addon1: Requestheaders(flow)
    Addon1->>Flow: Modify request headers (optional)
    Proxy->>Addon2: Requestheaders(flow)
    Addon2->>Flow: Modify request headers (optional)
    
    Proxy->>Addon1: Request(flow)
    Addon1->>Flow: Modify request body (optional)
    Proxy->>Addon2: Request(flow)
    Addon2->>Flow: Modify request body (optional)
    
    Note over Proxy,Flow: HTTP Response Received
    
    Proxy->>Addon1: Responseheaders(flow)
    Addon1->>Flow: Modify response headers (optional)
    Proxy->>Addon2: Responseheaders(flow)
    Addon2->>Flow: Modify response headers (optional)
    
    Proxy->>Addon1: Response(flow)
    Addon1->>Flow: Modify response body (optional)
    Proxy->>Addon2: Response(flow)
    Addon2->>Flow: Modify response body (optional)
```

Sources: [proxy/proxy.go:63-65]()

## The Addon Interface

The Addon interface defines all the hook points at which your code can interact with HTTP traffic. Each method is called at a specific point in the request/response lifecycle.

Here are the primary methods of the Addon interface:

| Method | Description | Called When |
|--------|-------------|-------------|
| `ClientConnected(clientConn *ClientConn)` | New client connection | Client establishes connection to proxy |
| `ClientDisconnected(clientConn *ClientConn)` | Client connection closed | Client closes connection |
| `ServerConnected(connCtx *ConnContext)` | New server connection | Proxy connects to target server |
| `ServerDisconnected(connCtx *ConnContext)` | Server connection closed | Connection to server is closed |
| `TlsEstablishedServer(connCtx *ConnContext)` | TLS handshake completed | After TLS handshake with server |
| `Requestheaders(flow *Flow)` | Request headers available | Before sending request to server |
| `Request(flow *Flow)` | Full request available | After request headers and body available |
| `Responseheaders(flow *Flow)` | Response headers available | After receiving headers from server |
| `Response(flow *Flow)` | Full response available | After complete response received |
| `StreamRequestModifier(flow *Flow, r io.Reader) io.Reader` | For streaming requests | For large request bodies |
| `StreamResponseModifier(flow *Flow, r io.Reader) io.Reader` | For streaming responses | For large response bodies |

Sources: [proxy/proxy.go:29-65](), [addon/dumper.go:16-42](), [addon/mapremote.go:82-102](), [addon/maplocal.go:94-113](), [addon/decoder.go:7-13]()

## BaseAddon

The `BaseAddon` struct provides empty implementations of all Addon interface methods, allowing custom addons to selectively override only the methods they need.

```mermaid
classDiagram
    class Addon {
        <<interface>>
        +ClientConnected(*ClientConn)
        +ClientDisconnected(*ClientConn)
        +ServerConnected(*ConnContext)
        +ServerDisconnected(*ConnContext)
        +TlsEstablishedServer(*ConnContext)
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
        +StreamRequestModifier(*Flow, io.Reader) io.Reader
        +StreamResponseModifier(*Flow, io.Reader) io.Reader
    }
    
    class BaseAddon {
        +ClientConnected(*ClientConn)
        +ClientDisconnected(*ClientConn)
        +ServerConnected(*ConnContext)
        +ServerDisconnected(*ConnContext)
        +TlsEstablishedServer(*ConnContext)
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
        +StreamRequestModifier(*Flow, io.Reader) io.Reader
        +StreamResponseModifier(*Flow, io.Reader) io.Reader
    }
    
    class CustomAddon {
        +BaseAddon
        +Response(*Flow)
    }
    
    Addon <|.. BaseAddon: implements
    BaseAddon <|-- CustomAddon: extends
```

Sources: [addon/dumper.go:16-16](), [addon/mapremote.go:82-82](), [addon/maplocal.go:94-94](), [addon/decoder.go:7-7](), [examples/change-html/main.go:14-14](), [examples/http-add-header/main.go:11-11]()

## Built-in Addons

go-mitmproxy provides several built-in addons that offer common functionality for HTTP traffic manipulation and analysis.

### Dumper

The `Dumper` addon logs HTTP requests and responses to a specified output writer (file or stdout). It's useful for debugging and analyzing traffic.

```mermaid
flowchart TD
    A["Dumper Addon"]
    B["Request Flow"]
    C["Requestheaders Called"]
    D["Store Flow Reference"]
    E["Wait for Flow Completion"]
    F["Dump Request and Response"]
    G["Output to Writer"]
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Configuration options:
- `out`: The output writer (file handle or stdout)
- `level`: Logging detail level (0 for headers only, 1 for headers + body)

Sources: [addon/dumper.go:16-101]()

### MapRemote

The `MapRemote` addon redirects requests from one URL to another. This can be used for testing against different environments, redirecting API calls, or simulating service migrations.

```mermaid
flowchart TD
    A["MapRemote Addon"]
    B["Request Flow"]
    C["Requestheaders Called"]
    D{"Match Rules?"}
    E["Replace URL Components"]
    F["Set UseSeparateClient Flag"]
    G["Continue Normal Flow"]
    
    A --> C
    B --> C
    C --> D
    D -->|Yes| E
    E --> F
    D -->|No| G
    F --> G
```

Configuration options:
- `Items`: List of mapping rules
- `Enable`: Global toggle for the addon

Sources: [addon/mapremote.go:82-134]()

### MapLocal

The `MapLocal` addon maps remote URL requests to local files, allowing you to serve local content in place of remote resources. This is particularly useful for front-end development.

```mermaid
flowchart TD
    A["MapLocal Addon"]
    B["Request Flow"]
    C["Requestheaders Called"]
    D{"Match Rules?"}
    E["Map to Local File Path"]
    F["Create Response from File"]
    G["Continue Normal Flow"]
    
    A --> C
    B --> C
    C --> D
    D -->|Yes| E
    E --> F
    D -->|No| G
    F --> G
```

Configuration options:
- `Items`: List of mapping rules
- `Enable`: Global toggle for the addon

Sources: [addon/maplocal.go:94-142]()

### Decoder

The `Decoder` addon decodes compressed responses (like gzip, deflate) before passing them to the client, making the content more readable and easier to manipulate.

Sources: [addon/decoder.go:7-13]()

## Creating Custom Addons

Custom addons allow you to extend go-mitmproxy with your own functionality. The following examples demonstrate common patterns.

### Example: Adding a Response Header

This simple addon adds a counter header to each HTTP response:

```go
type AddHeader struct {
    proxy.BaseAddon
    count int
}

func (a *AddHeader) Responseheaders(f *proxy.Flow) {
    a.count += 1
    f.Response.Header.Add("x-count", strconv.Itoa(a.count))
}
```

Sources: [examples/http-add-header/main.go:11-19]()

### Example: Modifying HTML Content

This addon modifies HTML titles by appending " - go-mitmproxy" to them:

```go
type ChangeHtml struct {
    proxy.BaseAddon
}

func (c *ChangeHtml) Response(f *proxy.Flow) {
    contentType := f.Response.Header.Get("Content-Type")
    if !strings.Contains(contentType, "text/html") {
        return
    }

    f.Response.ReplaceToDecodedBody()
    f.Response.Body = titleRegexp.ReplaceAll(f.Response.Body, []byte("${1}${2} - go-mitmproxy${3}"))
    f.Response.Header.Set("Content-Length", strconv.Itoa(len(f.Response.Body)))
}
```

Sources: [examples/change-html/main.go:14-28]()

### Example: Implementing Proxy Authentication

This addon demonstrates how to implement basic proxy authentication:

```go
type UserAuth struct {
    Username string
    Password string
}

func (user *UserAuth) AuthEntrypAuth(res http.ResponseWriter, req *http.Request) (bool, error) {
    get := req.Header.Get("Proxy-Authorization")
    if get == "" {
        return false, errors.New("empty auth")
    }
    auth := user.parseRequestAuth(get)
    if !auth {
        return false, errors.New("error auth")
    }
    return true, nil
}
```

To use this authentication function:

```go
p, err := proxy.NewProxy(opts)
if err != nil {
    log.Fatal(err)
}
auth := &UserAuth{
    Username: "proxy",
    Password: "proxy",
}
p.SetAuthProxy(auth.AuthEntrypAuth)
```

Sources: [examples/proxy-auth/main.go:12-50](), [examples/proxy-auth/main.go:62-67]()

## Best Practices for Addon Development

1. **Embed BaseAddon**: Always embed `proxy.BaseAddon` in your custom addon struct to inherit default method implementations.

2. **Selective Implementation**: Only implement the hooks you need. For example, if you're only interested in modifying responses, implement just the `Response` method.

3. **Early Returns**: Use early returns in your hook methods to skip processing for requests/responses that don't match your criteria.

4. **Stateful Addons**: You can store state in your addon struct to keep track of information across multiple requests.

5. **Addon Order**: Remember that addons are executed in the order they were added. If addon B depends on changes made by addon A, add A first.

6. **Large Body Handling**: For large bodies, use the streaming methods (`StreamRequestModifier` and `StreamResponseModifier`) to avoid memory issues.

7. **Error Handling**: Be careful with error handling to prevent proxy crashes. Log errors but try to continue processing when possible.

## Integration with the Proxy

The addon system is tightly integrated with the main proxy functionality. Here's how it works:

```mermaid
flowchart TD
    A["Main Application"]
    B["Create Proxy Instance"]
    C["Add Addons"]
    D["Start Proxy"]
    E["Proxy Handles Connections"]
    F["Process HTTP Flows"]
    G["Call Addon Hooks"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> F
```

To register addons with the proxy:

```go
opts := &proxy.Options{
    Addr:              ":9080",
    StreamLargeBodies: 1024 * 1024 * 5,
}

p, err := proxy.NewProxy(opts)
if err != nil {
    log.Fatal(err)
}

// Add addons
p.AddAddon(&MyCustomAddon{})
p.AddAddon(&AnotherAddon{})

// Start the proxy
log.Fatal(p.Start())
```

Sources: [proxy/proxy.go:41-65](), [examples/change-html/main.go:30-44](), [examples/http-add-header/main.go:21-35](), [examples/proxy-auth/main.go:52-70]()

## Flow Object

The `Flow` object is the primary data structure passed to addon hooks. It contains the complete context of an HTTP transaction, including:

- Request details (headers, body, URL)
- Response details (headers, body, status code)
- Connection context
- Unique ID for the flow

Understanding the `Flow` structure is essential for effective addon development, as it's the primary means by which you interact with HTTP traffic.

## Conclusion

The addon system is one of the most powerful features of go-mitmproxy, allowing for extensive customization and extension. Whether you need to log traffic, modify requests or responses, redirect traffic, or implement complex authentication schemes, the addon system provides the hooks and infrastructure to accomplish these tasks.

For more details on how to use addons with the web interface, see [Web Interface](#4).

For examples of common use cases, see [Use Cases and Examples](#7).

---

