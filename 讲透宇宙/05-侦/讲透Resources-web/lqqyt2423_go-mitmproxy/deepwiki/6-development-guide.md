<!-- source: DeepWiki mcp.deepwiki.com · repo lqqyt2423/go-mitmproxy · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This document provides essential information for developers who want to contribute to the go-mitmproxy project. It covers environment setup, building from source, testing procedures, debugging techniques, and contribution workflow. For user documentation, see [Overview](#1).

## Setting Up Development Environment

### Prerequisites

Before you begin working with go-mitmproxy, ensure you have the following installed:

- Go 1.22 or higher (as specified in [go.mod:3]())
- Git for version control
- Make (optional, for using Makefile commands)

### Getting the Source Code

1. Clone the repository:
   ```bash
   git clone https://github.com/lqqyt2423/go-mitmproxy.git
   cd go-mitmproxy
   ```

2. Install dependencies:
   ```bash
   go mod download
   ```

Sources: [go.mod:1-24](), [README.md:26-29]()

## Project Structure

The repository is organized into several key directories:

```mermaid
graph TD
    Root["go-mitmproxy/"] --> Cmd["cmd/"]
    Root --> Proxy["proxy/"]
    Root --> Cert["cert/"]
    Root --> Examples["examples/"]
    
    Cmd --> MitmproxyCmd["go-mitmproxy/: Main application"]
    Cmd --> DummycertCmd["dummycert/: Certificate utility"]
    
    Proxy --> CoreFiles["Core Files:
    - proxy.go: Main proxy implementation
    - options.go: Configuration options
    - addon.go: Plugin interface
    - flow.go: HTTP(S) flow representation
    - client_conn.go: Client connection handling
    - server_conn.go: Server connection handling"]
    
    Examples --> ExampleFiles["Example Addons:
    - Various addon implementations
    - Usage examples"]
```

Sources: [README.md:5-14](), [Makefile:1-14]()

## Building from Source

### Using Makefile

The project includes a Makefile that simplifies common development tasks:

| Command | Description |
|---------|-------------|
| `make mitmproxy` | Build the main proxy application |
| `make dummycert` | Build the certificate generation tool |
| `make clean` | Remove build artifacts |
| `make test` | Run tests |
| `make dev` | Run in development mode |

Sources: [Makefile:1-23]()

### Manual Building

If you prefer not to use Make, you can build directly with Go commands:

```bash
# Build the main application
go build -o go-mitmproxy cmd/go-mitmproxy/*.go

# Run in development mode
go run $(ls cmd/go-mitmproxy/*.go | grep -v _test.go)
```

Sources: [Makefile:4-5](), [Makefile:21-23]()

## Testing and Debugging

### Running Tests

```bash
# Run all tests
make test

# Or directly with Go
go test ./... -v

# Run tests with race detection
go test ./... -v -race

# Force tests to run without using cache
go test ./... -v -count=1
```

The test comments in the Makefile provide useful options for debugging tests, such as adding `-race` to check for data races.

Sources: [Makefile:15-19]()

### Debug Mode

go-mitmproxy supports different debug levels that can be set via command line options:

```bash
# Level 1: Print debug logs
go-mitmproxy -debug 1

# Level 2: Show detailed debug information
go-mitmproxy -debug 2
```

These debug levels can also be set programmatically through the `Options` struct:

```go
opts := &proxy.Options{
    Addr:  ":9080",
    Debug: 1, // Enable debug logging
}
```

Sources: [README.md:52-60]()

## Understanding the Request/Response Flow

To effectively develop for go-mitmproxy, it's essential to understand how requests and responses flow through the system and where addon hooks are called:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "Proxy Core"
    participant Addons as "Addons"
    participant Server as "Target Server"
    
    Client->>Proxy: HTTP(S) Request
    Proxy->>Addons: ClientConnected
    
    alt HTTPS Connection
        Client->>Proxy: CONNECT Request
        alt Should Intercept?
            Proxy->>Client: TLS Handshake
            Proxy->>Server: TLS Handshake
            Proxy->>Addons: TlsEstablishedServer
        end
    end
    
    Proxy->>Addons: Requestheaders
    Proxy->>Addons: Request
    
    alt Modified by Addon?
        Addons->>Proxy: Modified Request
    end
    
    Proxy->>Addons: ServerConnected
    Proxy->>Server: Forward Request
    Server->>Proxy: HTTP Response
    
    Proxy->>Addons: Responseheaders
    Proxy->>Addons: Response
    
    alt Modified by Addon?
        Addons->>Proxy: Modified Response
    end
    
    Proxy->>Client: Forward Response
    
    Client->>Proxy: Close Connection
    Proxy->>Addons: ClientDisconnected
    Proxy->>Server: Close Connection
    Proxy->>Addons: ServerDisconnected
```

Sources: [README.md:117-152]()

## Addon Development

go-mitmproxy can be extended through addons. An addon is a Go struct that implements the `Addon` interface.

### The Addon Interface

The Addon interface defines methods that are called at various stages of request/response processing:

```go
type Addon interface {
    // A client has connected to mitmproxy
    ClientConnected(*ClientConn)

    // A client connection has been closed
    ClientDisconnected(*ClientConn)

    // Mitmproxy has connected to a server
    ServerConnected(*ConnContext)

    // A server connection has been closed
    ServerDisconnected(*ConnContext)

    // The TLS handshake with the server has been completed
    TlsEstablishedServer(*ConnContext)

    // HTTP request headers were successfully read
    Requestheaders(*Flow)

    // The full HTTP request has been read
    Request(*Flow)

    // HTTP response headers were successfully read
    Responseheaders(*Flow)

    // The full HTTP response has been read
    Response(*Flow)

    // Stream request body modifier
    StreamRequestModifier(*Flow, io.Reader) io.Reader

    // Stream response body modifier
    StreamResponseModifier(*Flow, io.Reader) io.Reader
}
```

For more detailed information on creating custom addons, see [Creating Custom Addons](#3.3).

Sources: [README.md:117-152]()

### Implementing a Basic Addon

The following diagram shows the typical process for creating and implementing an addon:

```mermaid
graph TD
    A["Define Addon Struct"] --> B["Implement Required Interface Methods"]
    B --> C["Register Addon with Proxy"]
    C --> D["Test Addon Functionality"]
```

Here's a simple example of an addon implementation:

```go
package main

import (
    "log"
    "github.com/lqqyt2423/go-mitmproxy/proxy"
)

// LoggingAddon logs information about requests
type LoggingAddon struct {
    proxy.BaseAddon // Embed BaseAddon for empty implementations
}

// Request is called when a complete HTTP request has been read
func (a *LoggingAddon) Request(f *proxy.Flow) {
    log.Printf("Request: %s %s", f.Request.Method, f.Request.URL)
}

// Response is called when a complete HTTP response has been read
func (a *LoggingAddon) Response(f *proxy.Flow) {
    log.Printf("Response: %d from %s", 
               f.Response.StatusCode, f.Request.URL)
}

func main() {
    opts := &proxy.Options{Addr: ":9080"}

    p, err := proxy.NewProxy(opts)
    if err != nil {
        log.Fatal(err)
    }

    // Register the addon
    p.AddAddon(&LoggingAddon{})

    log.Fatal(p.Start())
}
```

Sources: [README.md:84-109](), [README.md:111-152]()

## Cross-Compilation and Distribution

go-mitmproxy uses GoReleaser for creating distributable packages for multiple platforms.

### Build Targets

The project is configured to build for:
- Linux
- Windows
- macOS

### Manual Cross-Compilation

You can manually build for different platforms using:

```bash
# For Linux
GOOS=linux GOARCH=amd64 go build -o go-mitmproxy-linux cmd/go-mitmproxy/*.go

# For Windows
GOOS=windows GOARCH=amd64 go build -o go-mitmproxy.exe cmd/go-mitmproxy/*.go

# For macOS
GOOS=darwin GOARCH=amd64 go build -o go-mitmproxy-mac cmd/go-mitmproxy/*.go
```

Sources: [.goreleaser.yml:9-16]()

### Automated Releases

The project uses GitHub Actions to automatically build and create releases when a tag with the format `v*.*.*` is pushed:

```mermaid
flowchart LR
    A["Push Git Tag (v*.*.*)"] --> B["GitHub Action Triggered"]
    B --> C["GoReleaser Builds Binaries"]
    C --> D["Release Published to GitHub"]
```

Sources: [.github/workflows/release.yml:1-29](), [.goreleaser.yml:1-34]()

## Contribution Workflow

The recommended workflow for contributing to go-mitmproxy:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Your Fork"]
    B --> C["Create Feature Branch"]
    C --> D["Implement Changes"]
    D --> E["Run Tests"]
    E -->|Tests Pass| F["Commit Changes"]
    E -->|Tests Fail| D
    F --> G["Push to Your Fork"]
    G --> H["Create Pull Request"]
    H --> I["Address Review Feedback"]
    I --> J["Changes Merged"]
```

Sources: [.github/workflows/release.yml:1-29]()

## Troubleshooting Common Issues

### Certificate Issues

If you encounter certificate-related problems:

1. Check that certificate files exist in `~/.mitmproxy/`
2. Ensure your application has permissions to access these files
3. For testing without certificate validation, use the `-ssl_insecure` flag

### Dependency Issues

If you encounter dependency-related issues:

1. Ensure your Go version matches the required version (1.22 or higher)
2. Update dependencies with `go get -u ./...`
3. Verify the correct versions are in go.mod and go.sum

Sources: [README.md:41-42](), [README.md:71-72](), [go.mod:1-24](), [go.sum:1-42]()

## Advanced Development Topics

### HTTP/2 Support

go-mitmproxy includes support for HTTP/2. When developing addons that interact with HTTP/2 traffic, note that the Flow object contains the same interfaces regardless of the HTTP version.

### Memory Management

For large response bodies, use the `StreamLargeBodies` option to control when bodies are streamed rather than fully buffered in memory:

```go
opts := &proxy.Options{
    Addr:              ":9080",
    StreamLargeBodies: 1024 * 1024 * 5, // Stream bodies larger than 5MB
}
```

Sources: [README.md:97-100]()

### Logging Best Practices

The project uses the `logrus` package for logging. When adding log statements:

- Use appropriate log levels (Debug, Info, Warn, Error)
- Include relevant context in log messages
- Consider performance implications in high-volume sections of code

Sources: [go.mod:12]()

This Development Guide provides the information needed to effectively contribute to the go-mitmproxy project. For more details on using the proxy as a user, see [Getting Started](#1.3).

---

