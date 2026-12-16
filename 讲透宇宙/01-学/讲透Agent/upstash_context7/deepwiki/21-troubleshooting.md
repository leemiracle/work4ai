<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 21 Troubleshooting · fetched 2026-11-13 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adding-libraries.mdx](docs/adding-libraries.mdx)
- [docs/contact.mdx](docs/contact.mdx)
- [docs/installation.mdx](docs/installation.mdx)
- [docs/overview.mdx](docs/overview.mdx)
- [docs/plans-pricing.mdx](docs/plans-pricing.mdx)
- [docs/resources/troubleshooting.mdx](docs/resources/troubleshooting.mdx)
- [packages/mcp/src/lib/auth/auth-prompt.ts](packages/mcp/src/lib/auth/auth-prompt.ts)

</details>



This page provides high-level guidance for resolving common issues encountered when installing, configuring, and running Context7. It serves as a central hub for diagnostic steps and links to detailed child pages that address specific problem categories in depth.

## Overview

Context7 operates across diverse environments—from local CLI tools and MCP servers to remote API endpoints and AI agent integrations. Common issues typically arise in one of four main areas summarized below with pointers to the detailed guides.

| Category | Primary Symptoms | Detailed Guide |
| :------- | :--------------- | :------------- |
| **Installation** | `ERR_MODULE_NOT_FOUND`, Node.js version conflicts, ESM resolution errors | [Installation Issues](#21.1) |
| **Runtime** | TLS/certificate errors, HTTPS proxy misconfiguration, request timeouts | [Runtime Errors](#21.2) |
| **Client-Specific** | MCP servers or skills not appearing in client apps, platform-specific quirks | [Client-Specific Issues](#21.3) |
| **API & Connection** | `401 Unauthorized`, `429 Too Many Requests`, `404 Not Found` | [API and Connection Issues](#21.4) |

**Sources:** [docs/resources/troubleshooting.mdx:6-218]()

---

## Installation Issues (#21.1)

Installation issues generally surface when setting up local MCP servers via `npx` or CLI tools. A frequent culprit is the `ERR_MODULE_NOT_FOUND` error or ESM resolution failures.

### Common resolutions include:
- **Node.js Version**: Ensure Node.js v20 or higher is installed [[docs/resources/troubleshooting.mdx:10-10](), [docs/resources/troubleshooting.mdx:93-95]()].
- **Alternative Runtimes**: If `npx` fails, try `bunx` or `deno` to handle module resolution [[docs/resources/troubleshooting.mdx:39-61]()].
- **ESM Flags**: Use `--experimental-vm-modules` for specific URI template resolution issues [[docs/resources/troubleshooting.mdx:65-76]()].
- **Remote Bypass**: Skip local installation issues entirely by using the remote HTTP connection to `https://mcp.context7.com/mcp` [[docs/resources/troubleshooting.mdx:17-18]()].

For details, see [Installation Issues](#21.1).

**Sources:** [docs/resources/troubleshooting.mdx:37-76](), [docs/resources/troubleshooting.mdx:93-95]()

---

## Runtime Errors (#21.2)

Runtime errors occur while the MCP server is active, often related to network security and environment configurations, such as TLS handshake failures or corporate proxy blocks.

### Runtime Request Flow and Error Mapping

This diagram illustrates how natural language error descriptions relate to system components and network layers:

```mermaid
graph TD
    subgraph "Local Environment"
        Client["MCP Client (Cursor, Claude, VS Code)"]
        Server["@upstash/context7-mcp"]
        EnvVars["Environment Variables"]
    end

    subgraph "Network Layer"
        Proxy["Configured Corporate Proxy"]
        TLS["TLS/SSL Handshake Layer"]
    end

    subgraph "Upstash Backend"
        API["https://mcp.context7.com"]
    end

    Client -->|"stdio or HTTP"| Server
    Server -->|"fetch() calls"| Proxy
    Proxy -->|"HTTPS connection"| TLS
    TLS -->|"Encrypted API access"| API

    %% Error links
    Server -.->|"Use --experimental-fetch flag"| TLS
    EnvVars -.->|"HTTPS_PROXY environment variable"| Proxy

    note1["TLS/Certificate Errors<br/>e.g. UNABLE_TO_VERIFY_LEAF_SIGNATURE"]
    note2["Proxy Issues / Timeouts<br/>e.g. ETIMEDOUT"]

    note1 -.-> TLS
    note2 -.-> Proxy
```

For full runtime diagnostics including proxy configuration, see [Runtime Errors](#21.2).

**Sources:** [docs/resources/troubleshooting.mdx:78-91](), [docs/resources/troubleshooting.mdx:238-277]()

---

## Client-Specific Issues (#21.3)

Context7 supports a wide range of MCP clients including Cursor, Claude Code, and VS Code. Each has unique configuration paths and platform-specific behavior.

### Notable client platform considerations:
- **Windows**: Users often encounter timeouts; using the full path to `node.exe` or wrapping the command in `cmd /c` usually resolves this [[docs/resources/troubleshooting.mdx:101-133]()].
- **macOS**: Path resolution issues for `node` and `index.js` can be fixed by using absolute paths in the MCP configuration [[docs/resources/troubleshooting.mdx:137-161]()].
- **Cursor/VS Code**: Configuration requires valid JSON in `mcp.json` files; a restart is typically required after edits [[docs/resources/troubleshooting.mdx:220-231]()].
- **Claude Code**: Verify the MCP server is added correctly with `claude mcp list` and check logs with `claude mcp logs context7` [[docs/resources/troubleshooting.mdx:233-236]()].

For client-specific troubleshooting, see [Client-Specific Issues](#21.3).

**Sources:** [docs/resources/troubleshooting.mdx:99-161](), [docs/resources/troubleshooting.mdx:218-237]()

---

## API and Connection Issues (#21.4)

Issues in this category pertain to authentication, rate limiting, and resource availability on the Context7 backend.

### API Authentication & Rate Limit Workflow

The following diagram maps authentication concepts to backend checks and HTTP response codes:

```mermaid
flowchart TD
    Req["Incoming API Request"]
    HeaderCheck{"Header 'Authorization' present?"}
    KeyPrefixCheck{"API Key starts with 'ctx7sk'?"}
    QuotaCheck{"Quota available for user?"}
    
    Req --> HeaderCheck
    HeaderCheck -- No --> AnonAccess["Anonymous (low rate limit)"]
    HeaderCheck -- Yes --> KeyPrefixCheck
    
    KeyPrefixCheck -- No --> Err401["401 Unauthorized"]
    KeyPrefixCheck -- Yes --> QuotaCheck
    
    AnonAccess --> QuotaCheck
    QuotaCheck -- No --> Err429["429 Rate Limit Exceeded"]
    QuotaCheck -- Yes --> Success["200 OK, Docs Returned"]
```

**Sources:** [docs/resources/troubleshooting.mdx:185-200]()

### Common API Errors:
- **401 Unauthorized**: Ensure your key starts with `ctx7sk` and is passed via the `Authorization: Bearer YOUR_API_KEY` header for HTTP transport, or `--api-key YOUR_API_KEY` for stdio transport [[docs/resources/troubleshooting.mdx:185-208]()].
- **429 Too Many Requests**: You have exceeded your tier's quota. Get a free API key at the dashboard to increase limits [[docs/resources/troubleshooting.mdx:165-183]()].
- **404 Not Found**: The library ID format should be `/owner/repo` or `/owner/repo/version`. Use the `resolve-library-id` tool to verify the correct ID, or check if the library exists on `context7.com` [[docs/resources/troubleshooting.mdx:210-216]()].

For details, see [API and Connection Issues](#21.4).

**Sources:** [docs/resources/troubleshooting.mdx:163-216]()

---

