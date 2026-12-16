<!-- source: DeepWiki mcp.deepwiki.com · repo bradleyjkemp/grpc-tools · page 6 grpc-proxy Library · fetched 2026-11-16 -->

# grpc-proxy Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [demo.svg](demo.svg)
- [grpc-proxy/README.md](grpc-proxy/README.md)
- [grpc-proxy/proxy.go](grpc-proxy/proxy.go)
- [grpc-replay/README.md](grpc-replay/README.md)

</details>



The `grpc-proxy` package is a reusable Go library for building intercepting gRPC proxies. It handles all the mechanics of acting as an HTTP/HTTPS proxy — TLS termination, connection multiplexing, protocol detection, and gRPC stream forwarding — and exposes a single interception hook that callers use to observe or modify traffic. Both `grpc-dump` and `grpc-fixture` are built on top of it.

This page covers the `server` struct, how it is constructed and configured, and what happens during startup. For detail on individual subsystems, see the child pages:
- Configuration API → [6.1](#6.1)
- Connection Processing → [6.2](#6.2)
- TLS Multiplexing → [6.3](#6.3)
- HTTP Request Handling → [6.4](#6.4)
- gRPC Stream Proxying → [6.5](#6.5)

---

## The `server` Struct

The central type is `server`, defined in [grpc-proxy/proxy.go:30-52](). It is unexported; callers interact with it only through the `New` constructor and the `Start` method.

| Field | Type | Purpose |
|---|---|---|
| `serverOptions` | `[]grpc.ServerOption` | gRPC server configuration, including `NoopCodec` and the unknown-service handler |
| `grpcServer` | `*grpc.Server` | Unused after construction; the actual server is built in `Start` |
| `logger` | `logrus.FieldLogger` | Structured logger passed to sub-components |
| `networkInterface` | `string` | Interface to bind on; defaults to `"localhost"` |
| `port` | `int` | TCP port to listen on |
| `certFile` / `keyFile` | `string` | Paths to TLS certificate and private key |
| `x509Cert` | `*x509.Certificate` | Parsed certificate, used to decide which TLS hosts to intercept |
| `tlsCert` | `tls.Certificate` | Loaded key pair passed to the TLS mux |
| `destination` | `string` | Optional fixed upstream; if set, all RPCs are forwarded here regardless of authority |
| `connPool` | `*internal.ConnPool` | Cache of outbound `*grpc.ClientConn` connections, keyed by destination |
| `dialOptions` | `[]grpc.DialOption` | Extra options for outbound gRPC dials |
| `dialer` | `ContextDialer` | Function used to open TCP connections, defaults to a proxy-aware dialer |
| `enableSystemProxy` | `bool` | If true, configure the OS HTTP proxy on macOS |
| `tlsSecretsFile` | `string` | Path to write TLS master secrets (for Wireshark) |
| `listener` | `net.Listener` | The bound TCP listener, set during `Start` |

Sources: [grpc-proxy/proxy.go:30-52]()

---

## Construction: `New()`

`New` is the sole constructor. It accepts a variadic list of `Configurator` functions (the functional-options pattern), applies them in order, then performs a set of post-configuration steps.

**Title: `New()` Initialization Sequence**

```mermaid
flowchart TD
    A["New(configurators ...Configurator)"]
    B["Create server with defaults:\nlogrus logger\nproxydialer.NewProxyDialer\nnetworkInterface = localhost"]
    C["Populate default serverOptions:\nMaxRecvMsgSize 64 MB\nCustomCodec NoopCodec\nUnknownServiceHandler proxyHandler"]
    D["Apply each Configurator(s)"]
    E["internal.NewConnPool(logger, s.dialer)"]
    F{"fLogLevel set?"}
    G["logrus.ParseLevel + SetLevel"]
    H{"certFile and keyFile empty?"}
    I["detectcert.Detect()"]
    J{"certFile and keyFile set?"}
    K["tls.LoadX509KeyPair\nx509.ParseCertificate"]
    L["return *server, nil"]

    A --> B --> C --> D --> E --> F
    F -->|"yes"| G --> H
    F -->|"no"| H
    H -->|"both empty"| I --> J
    H -->|"at least one set"| J
    J -->|"both set"| K --> L
    J -->|"not set"| L
```

Key behaviours fixed at construction time that callers cannot override later:
- `grpc.CustomCodec(codec.NoopCodec{})` — all messages pass as raw `[]byte`, enabling schema-free proxying.
- `grpc.UnknownServiceHandler(s.proxyHandler)` — every service name is treated as unknown and forwarded.
- `grpc.MaxRecvMsgSize(64 * 1024 * 1024)` — raises the 4 MB default to 64 MB.

Sources: [grpc-proxy/proxy.go:54-105]()

---

## The Configurator Pattern

`Configurator` is a function type `func(*server)`. Callers compose configuration by passing multiple `Configurator` values to `New`. The library ships several built-in configurators; users call them to obtain a `Configurator` to pass in.

**Title: Configurator Wiring**

```mermaid
graph LR
    subgraph "Caller (e.g. grpc-dump)"
        caller["main.go"]
    end

    subgraph "grpc-proxy config surface"
        wi["WithInterceptor(interceptor)"]
        ut["UsingTLS(cert, key)"]
        p["Port(n)"]
        wso["WithServerOptions(opts...)"]
        wdo["WithDialOptions(opts...)"]
        wd["WithDialer(dialer)"]
        df["DefaultFlags()"]
    end

    s["*server\n(grpc-proxy/proxy.go)"]

    caller --> wi --> s
    caller --> ut --> s
    caller --> p --> s
    caller --> wso --> s
    caller --> wdo --> s
    caller --> wd --> s
    caller --> df --> s
```

The two-phase CLI workflow used by both `grpc-dump` and `grpc-fixture`:
1. Call `RegisterDefaultFlags()` before `flag.Parse()` — registers flags like `--port`, `--cert`, `--key`, `--destination`, `--system_proxy`.
2. Call `DefaultFlags()` (which returns a `Configurator`) when constructing the server — reads the parsed flag values into the `server` struct.

See [6.1](#6.1) for full documentation of each configurator.

Sources: [grpc-proxy/proxy.go:54-69](), [grpc-proxy/README.md:1-38]()

---

## Startup: `Start()`

`Start` is a blocking call. It binds the TCP port, assembles all the sub-components, spawns goroutines, and blocks until one of the goroutines returns an error.

**Title: `Start()` Component Assembly**

```mermaid
flowchart TD
    S["server.Start()"]
    L["net.Listen tcp\nnetworkInterface:port"]
    PL["newProxyListener(logger, listener)\n→ proxyListener"]
    RP["newReverseProxy(logger)\n→ httputil.ReverseProxy"]
    HS["newHttpServer(logger, grpcWebHandler,\nproxyLis.internalRedirect, reverseProxy)\n→ httpServer (plain)"]
    HTS["withHttpsMiddleware(newHttpServer(...))\n→ httpsServer (TLS)"]
    GW["grpcweb.WrapServer(grpc.NewServer(serverOptions...))\n→ grpcWebHandler"]
    TM["tlsmux.New(logger, proxyLis, x509Cert, tlsCert, keyLogWriter)\n→ httpLis, httpsLis"]
    SP{"enableSystemProxy?"}
    EP["proxy_settings.EnableProxy\n+ signal handler goroutine"]
    G1["go httpServer.Serve(httpLis)"]
    G2["go httpsServer.Serve(httpsLis)"]
    WAIT["← errChan (blocks)"]

    S --> L --> PL
    PL --> GW --> HS --> HTS
    PL --> RP --> HS
    HTS --> TM
    TM --> SP
    SP -->|"yes"| EP --> G1
    SP -->|"no"| G1
    G1 --> G2 --> WAIT
```

The two HTTP servers (`httpServer` and `httpsServer`) are identical except that `httpsServer` is wrapped with `withHttpsMiddleware`, which injects a `Forwarded: proto=https` header so the gRPC handler knows to use TLS credentials for upstream connections. Both servers share the same `grpcWebHandler` and `proxyLis.internalRedirect` function.

The `tlsmux.New` call splits the single `proxyListener` into two `net.Listener` values: `httpLis` (plaintext connections) and `httpsLis` (TLS connections that have been unwrapped). Both are served by their respective HTTP servers using the standard `Serve` method — not `ServeTLS`, since the TLS mux already handles the handshake.

Sources: [grpc-proxy/proxy.go:107-165]()

---

## Internal Package Dependencies

The `server` struct coordinates several internal packages, none of which are exposed in the public API.

**Title: Internal Package Map**

```mermaid
graph TD
    proxy["grpc-proxy/proxy.go\nserver"]

    subgraph "grpc-proxy/"
        config["config.go\nConfigurator / RegisterDefaultFlags\nDefaultFlags / WithInterceptor\nUsingTLS / Port"]
        listener["listener.go\nnewProxyListener\nproxyListener / proxiedConn\ninternalRedirect"]
        http_h["http_handler.go\nnewHttpServer\nnewReverseProxy\nwithHttpsMiddleware"]
        grpc_h["grpc_handler.go\nproxyHandler\ncalculateDestination"]
    end

    subgraph "internal/"
        tlsmux["internal/tlsmux\ntlsmux.New\nnonHTTPBouncer"]
        peekconn["internal/peekconn\npeeker"]
        connpool["internal/connPool\nConnPool / GetClientConn"]
        proxydialer["internal/proxydialer\nNewProxyDialer"]
        codec["internal/codec\nNoopCodec"]
        marker["internal/marker\nAddHTTPSMarker / IsTLSRPC"]
        detectcert["internal/detectcert\nDetect"]
        proxy_settings["internal/proxy_settings\nEnableProxy"]
    end

    proxy --> config
    proxy --> listener
    proxy --> http_h
    proxy --> grpc_h
    proxy --> tlsmux
    proxy --> connpool
    proxy --> detectcert
    proxy --> proxy_settings

    tlsmux --> peekconn
    listener --> peekconn

    grpc_h --> connpool
    grpc_h --> marker
    grpc_h --> codec

    http_h --> marker
    connpool --> proxydialer
```

Sources: [grpc-proxy/proxy.go:1-26]()

---

## Role in the Broader Ecosystem

`grpc-proxy` does not perform any application-level logic on the traffic it proxies. Its only extension point is the interceptor registered via `WithInterceptor`, which follows the standard `grpc.StreamServerInfo` / `grpc.StreamHandler` signature. The interceptor receives a fully established bidirectional stream; calling `handler(srv, ss)` forwards traffic transparently.

| Binary | Uses grpc-proxy? | Interceptor role |
|---|---|---|
| `grpc-dump` | Yes | Inspects and logs all messages to stdout |
| `grpc-fixture` | Yes | Short-circuits the handler and returns pre-recorded responses |
| `grpc-replay` | No | Directly dials the upstream server; does not act as a proxy |

Sources: [grpc-proxy/README.md:1-11](), [README.md:9-13]()

---

