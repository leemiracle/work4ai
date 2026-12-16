<!-- source: DeepWiki mcp.deepwiki.com · repo lqqyt2423/go-mitmproxy · page 5 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)
- [cmd/go-mitmproxy/config.go](cmd/go-mitmproxy/config.go)
- [cmd/go-mitmproxy/main.go](cmd/go-mitmproxy/main.go)
- [cmd/go-mitmproxy/utils.go](cmd/go-mitmproxy/utils.go)

</details>



This document covers the command-line interface for the go-mitmproxy, explaining how to install, configure, and run the proxy through command-line parameters. For information about extending the proxy functionality through custom code, see [Addon System](#3).

## Installation and Basic Usage

go-mitmproxy can be easily installed using Go's package management:

```bash
go install github.com/lqqyt2423/go-mitmproxy/cmd/go-mitmproxy@latest
```

After installation, you can start the proxy with default settings by simply running:

```bash
go-mitmproxy
```

This will start the HTTP proxy server on port 9080 and the web interface on port 9081.

Sources: [README.md:25-39]()

## Command Flow

The following diagram illustrates how user commands are processed by the CLI system:

```mermaid
flowchart TD
    User["User"] --> CMD["Command Line Input"]
    CMD --> FlagParser["Flag Parser (Go flag package)"]
    FlagParser --> LoadConfig["loadConfig()"]
    LoadConfig --> CLIConfig["CLI Config"]
    LoadConfig --> ConfigFile["JSON Config File (optional)"]
    ConfigFile --> MergeConfigs["mergeConfigs()"]
    CLIConfig --> MergeConfigs
    MergeConfigs --> FinalConfig["Final Config"]
    FinalConfig --> ProxyInit["NewProxy() Initialization"]
    ProxyInit --> AddAddons["Add Addons based on Config"]
    AddAddons --> ProxyStart["Start Proxy Server"]
```

Sources: [cmd/go-mitmproxy/main.go:40-127](), [cmd/go-mitmproxy/config.go:11-104]()

## Command-Line Options

The following table provides a comprehensive list of command-line options available in go-mitmproxy:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `-addr` | string | ":9080" | Proxy listen address |
| `-allow_hosts` | []string | - | List of hosts to intercept (whitelist) |
| `-cert_path` | string | - | Path for certificate files |
| `-debug` | int | 0 | Debug mode: 1 - print debug logs, 2 - show debug source |
| `-f` | string | - | Path to JSON configuration file |
| `-ignore_hosts` | []string | - | List of hosts to ignore (blacklist) |
| `-map_local` | string | - | Path to map local config file |
| `-map_remote` | string | - | Path to map remote config file |
| `-proxyauth` | string | - | Enable proxy authentication |
| `-ssl_insecure` | bool | false | Skip verification of upstream SSL/TLS certificates |
| `-upstream` | string | - | Upstream proxy URL |
| `-upstream_cert` | bool | true | Connect to upstream server for certificate details |
| `-version` | bool | false | Show go-mitmproxy version |
| `-web_addr` | string | ":9081" | Web interface listen address |

Sources: [README.md:45-81](), [cmd/go-mitmproxy/main.go:17-36](), [cmd/go-mitmproxy/config.go:20-42]()

## Configuration Structure

This diagram shows the relationship between configuration components and how they initialize the proxy system:

```mermaid
classDiagram
    class Config {
        +version bool
        +Addr string
        +WebAddr string
        +SslInsecure bool
        +IgnoreHosts []string
        +AllowHosts []string
        +CertPath string
        +Debug int
        +Dump string
        +DumpLevel int
        +Upstream string
        +UpstreamCert bool
        +MapRemote string
        +MapLocal string
        +filename string
        +ProxyAuth string
    }
    
    class Options {
        +Debug int
        +Addr string
        +StreamLargeBodies int64
        +SslInsecure bool
        +CaRootPath string
        +NewCaFunc func()
        +Upstream string
    }
    
    class ProxySystem {
        +Options *Options
        +Addons []Addon
    }
    
    Config --> Options : Converted to
    Options --> ProxySystem : Initializes
```

Sources: [cmd/go-mitmproxy/main.go:17-36](), [cmd/go-mitmproxy/main.go:57-64]()

## Using Configuration Files

In addition to command-line flags, you can configure go-mitmproxy using a JSON configuration file specified with the `-f` flag. This approach is useful for complex configurations that would be unwieldy to specify on the command line.

The JSON structure should match the `Config` struct fields. Command-line flags always override settings from the configuration file.

Example of a configuration file:

```json
{
  "Addr": ":8080",
  "WebAddr": ":8081",
  "SslInsecure": true,
  "Debug": 1,
  "IgnoreHosts": ["localhost", "example.com"],
  "MapRemote": "/path/to/map_remote.json",
  "UpstreamCert": false
}
```

You can use this configuration file as follows:

```bash
go-mitmproxy -f config.json
```

Sources: [cmd/go-mitmproxy/config.go:11-104]()

## Configuration Loading Process

```mermaid
flowchart TD
    Start["go-mitmproxy command"] --> ParseCLI["Parse CLI flags\n(loadConfigFromCli)"]
    ParseCLI --> CheckFile{"Config file\nspecified?"}
    CheckFile -->|Yes| LoadFile["Load JSON config\n(loadConfigFromFile)"]
    LoadFile --> MergeConfig["Merge configs\n(mergeConfigs)"]
    CheckFile -->|No| UseCLI["Use CLI config only"]
    MergeConfig --> UseFinal["Use final config"]
    UseCLI --> UseFinal
    UseFinal --> CreateOptions["Create proxy Options"]
    CreateOptions --> InitProxy["Initialize proxy\n(NewProxy)"]
```

Sources: [cmd/go-mitmproxy/config.go:89-104](), [cmd/go-mitmproxy/main.go:40-64]()

## Proxy Authentication

go-mitmproxy supports HTTP proxy authentication using the `-proxyauth` flag. The system implements Basic Authentication as per the HTTP specification.

The authentication parameter can be specified in the following formats:

1. Single user: `username:password`
2. Multiple users: `user1:pass1|user2:pass2|user3:pass3`
3. Any credentials: `any` (accepts any username/password combination)

Example:

```bash
go-mitmproxy -proxyauth "admin:secret123"
```

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "go-mitmproxy"
    participant Server as "Target Server"
    
    Client->>Proxy: HTTP Request
    Proxy->>Client: 407 Proxy Authentication Required
    Client->>Proxy: HTTP Request + Proxy-Authorization header
    Note over Proxy: Validate credentials using DefaultBasicAuth
    alt Valid credentials
        Proxy->>Server: Forward Request
        Server->>Proxy: Response
        Proxy->>Client: Forward Response
    else Invalid credentials
        Proxy->>Client: 407 Proxy Authentication Required
    end
```

Sources: [cmd/go-mitmproxy/utils.go:11-63](), [cmd/go-mitmproxy/main.go:94-98]()

## Authentication Implementation

```mermaid
classDiagram
    class DefaultBasicAuth {
        +Auth map[string]string
        +EntryAuth(res ResponseWriter, req *Request) (bool, error)
        -parseRequestAuth(proxyAuth string) bool
    }
    
    class Proxy {
        +SetAuthProxy(fn func(res, req) (bool, error))
    }
    
    DefaultBasicAuth --> Proxy : Provides auth function to
```

Sources: [cmd/go-mitmproxy/utils.go:11-63]()

## Advanced Usage Examples

Here are some common usage patterns for go-mitmproxy:

### 1. Using a Different Port

```bash
go-mitmproxy -addr ":8080" -web_addr ":8081"
```

### 2. Debug Mode

```bash
go-mitmproxy -debug 1
```

### 3. Using with an Upstream Proxy

```bash
go-mitmproxy -upstream "http://upstream-proxy.example.com:3128"
```

### 4. Selective Interception

```bash
go-mitmproxy -allow_hosts "api.example.com" "secure.example.org"
```

Or to ignore specific hosts:

```bash
go-mitmproxy -ignore_hosts "analytics.example.com" "metrics.example.org"
```

### 5. Using Map Remote and Map Local

```bash
go-mitmproxy -map_remote "remote-map.json" -map_local "local-map.json"
```

Sources: [README.md:45-81](), [cmd/go-mitmproxy/main.go:79-124]()

## Configuration and Addon Loading Flow

The following diagram shows how the CLI options influence the loading of addons and the initialization of the proxy system:

```mermaid
flowchart TD
    Config["Configuration"] --> Proxy["Proxy Initialization"]
    Proxy --> InterceptRules["Intercept Rules Setup"]
    Proxy --> UpstreamCert["Upstream Certificate Setup"]
    Proxy --> AuthSetup["Authentication Setup"]
    Proxy --> CoreAddons["Core Addons"]
    CoreAddons --> LogAddon["Log Addon"]
    CoreAddons --> WebAddon["Web Interface Addon"]
    Config --> MapRemote["Map Remote Setup"]
    Config --> MapLocal["Map Local Setup"]
    Config --> Dumper["Dumper Setup"]
    MapRemote --> |"If specified"| AddToProxy["Add to Proxy"]
    MapLocal --> |"If specified"| AddToProxy
    Dumper --> |"If specified"| AddToProxy
    AddToProxy --> StartProxy["Start Proxy"]
```

Sources: [cmd/go-mitmproxy/main.go:77-126]()

## Certificate Management

When you run go-mitmproxy for the first time, it generates a CA certificate and stores it in `~/.mitmproxy/mitmproxy-ca-cert.pem`. For HTTPS interception to work properly, this certificate must be trusted by your client devices.

The certificate path can be customized using the `-cert_path` flag:

```bash
go-mitmproxy -cert_path "/custom/path/to/certificates"
```

To install the certificate on various systems, follow the instructions in the official mitmproxy documentation: [About Certificates](https://docs.mitmproxy.org/stable/concepts-certificates/).

Sources: [README.md:40-42](), [cmd/go-mitmproxy/main.go:57-64]()

## Related Commands

### Checking Version

To display the version of go-mitmproxy:

```bash
go-mitmproxy -version
```

This will print the version number and exit without starting the proxy server.

Sources: [cmd/go-mitmproxy/main.go:71-74]()

## Default Path Configuration

The following table shows important default paths used by go-mitmproxy:

| Path | Description |
|------|-------------|
| `~/.mitmproxy/` | Default directory for certificates and key material |
| `~/.mitmproxy/mitmproxy-ca-cert.pem` | CA certificate file |
| `~/.mitmproxy/mitmproxy-ca.p12` | Certificate and key in PKCS#12 format |

Sources: [README.md:40-42]()

---

