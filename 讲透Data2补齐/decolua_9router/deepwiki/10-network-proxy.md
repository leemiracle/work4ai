<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 10 Network & Proxy · fetched 2026-11-22 -->

# Network & Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [cli/cli.js](cli/cli.js)
- [cli/package.json](cli/package.json)
- [cli/src/cli/utils/launcherProcess.js](cli/src/cli/utils/launcherProcess.js)
- [next.config.mjs](next.config.mjs)
- [open-sse/utils/proxyFetch.js](open-sse/utils/proxyFetch.js)
- [package.json](package.json)
- [tests/unit/cli-launcher-process.test.js](tests/unit/cli-launcher-process.test.js)
- [tests/unit/econnreset-repro.test.js](tests/unit/econnreset-repro.test.js)
- [tests/unit/proxy-keepalive-dead-socket.test.js](tests/unit/proxy-keepalive-dead-socket.test.js)

</details>



## Purpose and scope

This page provides a high-level map of 9Router’s network layer: outbound requests to providers, proxy routing, remote-access tunnels, and DNS handling associated with MITM scenarios. The outbound fetch utility uses the project’s `undici` dependency and defines proxy and DNS-related transport state [open-sse/utils/proxyFetch.js:21-45](), [open-sse/utils/proxyFetch.js:139-163](), [package.json:48-51]().

For details on the MITM server that intercepts client developer-tool traffic, see [MITM Proxy System](#6).

Sources: [open-sse/utils/proxyFetch.js:21-45](), [open-sse/utils/proxyFetch.js:139-163](), [package.json:48-51]()

---

## Network Layer Architecture

The outbound request layer is centered on `proxyAwareFetch` in `open-sse/utils/proxyFetch.js`. The module maintains separate maps for proxy and direct dispatchers, and loads `fetch` from the project’s `undici` package so the fetch implementation and dispatcher types come from the same dependency instance [open-sse/utils/proxyFetch.js:21-45]().

The code also defines a set of hosts for MITM DNS bypass and Google DNS server addresses, alongside `resolveRealIP`. These are network-layer mechanisms related to outbound routing; their detailed configuration and behavior belong on the child pages [open-sse/utils/proxyFetch.js:155-163](), [open-sse/utils/proxyFetch.js:192-202]().

**Outbound Request Components**

```mermaid
graph LR
    subgraph "Request Layer"
        proxyAwareFetch["proxyAwareFetch"]
        rawFetch["rawFetch"]
    end

    subgraph "Transport State"
        proxyDispatchers["proxyDispatchers"]
        directDispatchers["directDispatchers"]
        undiciFetch["undici.fetch"]
    end

    proxyAwareFetch -->|"uses request transport"| rawFetch
    rawFetch -->|"loads from undici"| undiciFetch
    proxyAwareFetch -->|"dispatcher state"| proxyDispatchers
    proxyAwareFetch -->|"dispatcher state"| directDispatchers
```

Sources: [open-sse/utils/proxyFetch.js:21-45]()

**MITM DNS Bypass Components**

```mermaid
graph LR
    subgraph "Network Policy"
        MITM_BYPASS_HOSTS["MITM_BYPASS_HOSTS"]
        GOOGLE_DNS_SERVERS["GOOGLE_DNS_SERVERS"]
    end

    subgraph "Resolver"
        resolveRealIP["resolveRealIP"]
        DNS_CACHE["DNS_CACHE"]
        dnsResolver["dns.Resolver"]
    end

    MITM_BYPASS_HOSTS -->|"host list"| resolveRealIP
    GOOGLE_DNS_SERVERS -->|"DNS server constants"| resolveRealIP
    resolveRealIP -->|"uses cached result"| DNS_CACHE
    resolveRealIP -->|"imports resolver"| dnsResolver
```

Sources: [open-sse/utils/proxyFetch.js:139-163](), [open-sse/utils/proxyFetch.js:192-202]()

---

## Proxy Configuration & Pools

Outbound proxy configuration is handled by the network layer’s fetch utility. The available code identifies `proxyAwareFetch` as the proxy-aware request entry point and maintains distinct proxy and direct dispatcher maps [open-sse/utils/proxyFetch.js:21-26](). The repository also includes `socks-proxy-agent` and `undici` as dependencies [package.json:48-51]().

For details on `proxyAwareFetch`, connection proxies, environment proxy variables, `NO_PROXY`, and SSRF guarding, see [Proxy Configuration](#10.1).

Sources: [open-sse/utils/proxyFetch.js:21-26](), [package.json:48-51]()

---

## Remote Access & Tunneling

Remote access tunnels are covered as a separate network capability. This parent page leaves tunnel lifecycle and endpoint behavior to the dedicated child page.

For details on Cloudflare Tunnel, Tailscale Funnel, watchdog behavior, PID ownership, and the Endpoint page, see [Remote Access Tunnels](#10.2).

Sources: [open-sse/utils/proxyFetch.js:21-26]()

---

## MITM DNS Bypass

The outbound fetch utility defines `MITM_BYPASS_HOSTS`, `GOOGLE_DNS_SERVERS`, and a DNS cache, and includes `resolveRealIP` for DNS resolution [open-sse/utils/proxyFetch.js:139-163](), [open-sse/utils/proxyFetch.js:192-202](). These components connect outbound networking with MITM-related DNS handling.

For details on Google API DNS bypass, real IP resolution, and the `x-request-source` header, see [MITM DNS Bypass](#10.3).

Sources: [open-sse/utils/proxyFetch.js:139-163](), [open-sse/utils/proxyFetch.js:192-202]()

---

## Sub-pages

- [Proxy Configuration](#10.1) — `proxyAwareFetch`, connection proxies, environment proxy variables, `NO_PROXY`, and SSRF guarding.
- [Remote Access Tunnels](#10.2) — Cloudflare Tunnel and Tailscale Funnel integration, watchdogs, PID ownership, and endpoint management.
- [MITM DNS Bypass](#10.3) — DNS bypass for Google APIs, real IP resolution, and request source headers.

---

