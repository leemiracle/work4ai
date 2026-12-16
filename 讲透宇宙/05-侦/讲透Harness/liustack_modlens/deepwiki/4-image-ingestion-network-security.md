<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 4 Image Ingestion & Network Security · fetched 2026-11-13 -->

# Image Ingestion & Network Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [biome.json](biome.json)
- [docs/security.md](docs/security.md)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/imageInput.test.ts](src/imageInput.test.ts)
- [src/imageInput.ts](src/imageInput.ts)
- [src/net/network.test.ts](src/net/network.test.ts)
- [src/net/network.ts](src/net/network.ts)

</details>



ModLens handles image ingestion by transforming local file paths or remote URLs into base64-encoded strings suitable for vision providers. Because image content and URLs are treated as untrusted input, the ingestion pipeline applies strict validation layers to prevent resource exhaustion, Server-Side Request Forgery (SSRF), and unauthorized local file access.

### Ingestion Pipeline Overview

The ingestion process is governed by two primary functions in `src/imageInput.ts`: `readLocalImageBase64` and `fetchRemoteImageBase64`. Both enforce a hard size limit defined by `MAX_REMOTE_IMAGE_BYTES` (25 MB) to prevent memory exhaustion [src/imageInput.ts:21-23]().

#### Data Flow & Entity Mapping

The following diagram maps the natural language ingestion concepts to the specific code entities and security guards.

**Ingestion Security Mapping**
```mermaid
graph TD
    subgraph "Input Space"
        LOCAL["Local File Path"]
        REMOTE["Remote URL"]
    end

    subgraph "Validation Logic (src/imageInput.ts)"
        LIMIT["MAX_REMOTE_IMAGE_BYTES (25MB)"]
        SNIFF["sniffImageMime()"]
        RESOLVE["resolveImageMime()"]
    end

    subgraph "Network Guards (src/net/network.ts)"
        NORM["normalizeRemoteImageUrl()"]
        SSRF["assertSafeRemoteTarget()"]
        DNS["PinnedTarget (IP Pinning)"]
    end

    LOCAL --> LIMIT
    LIMIT --> SNIFF
    SNIFF --> RESOLVE

    REMOTE --> NORM
    NORM --> SSRF
    SSRF --> DNS
    DNS --> LIMIT
```
**Sources:** [src/imageInput.ts:23-112](), [src/net/network.ts:22-101]()

---

### Local Image Reading & MIME Detection

When a local path is provided, ModLens validates the file size using `fs.statSync` before reading any bytes into memory [src/imageInput.ts:118-123](). Once read, the system uses a "trust hierarchy" to determine the media type:
1. **Magic Byte Sniffing**: `sniffImageMime` checks headers for PNG, JPEG, GIF, and WEBP [src/imageInput.ts:37-76]().
2. **Extension Fallback**: If sniffing fails, `MIME_BY_EXT` maps the file extension to a type [src/imageInput.ts:10-18]().
3. **Allow-list Enforcement**: Only types in `ALLOWED_MIME` (including HEIC/HEIF) are permitted; others trigger an error [src/imageInput.ts:28-35, 109-112]().

For more details, see [Local Image Reading & MIME Detection](#4.1).

**Sources:** [src/imageInput.ts:1-127](), [src/imageInput.test.ts:45-85]()

---

### Remote Image Fetching & SSRF Guards

Remote fetching is a high-risk surface because URLs may originate from untrusted agent transcripts. ModLens implements a defense-in-depth strategy to prevent SSRF and data exfiltration:
- **URL Normalization**: Rejects non-HTTP(S) schemes and embedded credentials [src/net/network.ts:39-61]().
- **DNS Pinning**: `assertSafeRemoteTarget` resolves hostnames and returns a `PinnedTarget`. The connection is then locked to that specific IP via a `pinnedDispatcher` (using `undici.Agent`), preventing DNS rebinding attacks [src/net/network.ts:101-139](), [src/imageInput.ts:153-160]().
- **Private IP Rejection**: All loopback, link-local, and private address ranges (IPv4 and IPv6) are blocked [src/net/network.ts:80-93]().
- **Redirect Validation**: Every redirect hop is manually intercepted and re-validated against the security policy [src/imageInput.ts:148-177]().

For more details, see [Remote Image Fetching & SSRF Guards](#4.2).

**Sources:** [src/net/network.ts:1-139](), [src/imageInput.ts:138-190](), [docs/security.md:25-25]()

---

### Security Policy Summary

| Security Layer | Implementation | Purpose |
| :--- | :--- | :--- |
| **Size Limit** | `MAX_REMOTE_IMAGE_BYTES` | Prevents OOM (Out-of-Memory) crashes. |
| **MIME Sniffing** | `sniffImageMime` | Prevents file-extension spoofing. |
| **IP Blocking** | `isPrivateIpAddress` | Prevents SSRF against internal services. |
| **DNS Pinning** | `PinnedTarget` | Prevents DNS rebinding during fetch. |
| **Isolation** | Subprocess Workdir | Prevents vision engines from reading adjacent files. |

**Subprocess Security Flow**
```mermaid
sequenceDiagram
    participant CLI as "modlens analyze"
    participant Guard as "src/net/network.ts"
    participant Input as "src/imageInput.ts"
    participant Provider as "Vision Provider Subprocess"

    CLI->>Guard: assertSafeRemoteTarget(url)
    Guard-->>CLI: PinnedTarget (IP)
    CLI->>Input: fetchRemoteImageBase64()
    Input-->>CLI: Base64 Data
    CLI->>Provider: Spawn with isolated --workdir
    Note over Provider: Engine only sees private copy of image
```
**Sources:** [src/net/network.ts:101-139](), [src/imageInput.ts:138-141](), [docs/security.md:17-25]()

---

