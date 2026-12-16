<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 10 Security Model · fetched 2026-11-13 -->

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [biome.json](biome.json)
- [docs/security.md](docs/security.md)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/analyzer.ts](src/analyzer.ts)
- [src/imageInput.test.ts](src/imageInput.test.ts)
- [src/imageInput.ts](src/imageInput.ts)
- [src/net/network.test.ts](src/net/network.test.ts)
- [src/net/network.ts](src/net/network.ts)

</details>



ModLens operates as a bridge between a user's local environment and vision AI providers. Because it handles potentially sensitive screenshots and executes subprocesses, it implements a multi-layered security model focusing on workdir isolation, network safety (SSRF/DNS rebinding prevention), and permission scoping.

## Workdir Isolation & Subprocess Safety

ModLens minimizes the exposure of the host filesystem to vision providers by using throwaway directories and strict permissioning.

*   **Temporary Isolation**: Every provider call via `runProvider` creates a unique, unpredictable temporary directory using `mkdtemp` [src/analyzer.ts:223-225]().
*   **Data Copying**: For local images, ModLens creates a real copy of the image file in the temporary directory rather than a hardlink [src/analyzer.ts:233-234](). This prevents a compromised provider from modifying the original source file [docs/security.md:22-23]().
*   **Subprocess Termination**: Subprocesses are managed with a tiered escalation path. If a provider exceeds its `timeoutMs`, ModLens sends `SIGTERM`, waits for a `SIGKILL_GRACE_MS` (2 seconds), and then sends `SIGKILL` [src/analyzer.ts:68](), [src/analyzer.ts:311-315]().
*   **Cleanup**: The temporary directory is removed recursively immediately after the provider execution finishes [src/analyzer.ts:246-248]().

### Subprocess Execution Flow

This diagram maps the natural language "Isolation Policy" to the code entities in `src/analyzer.ts`.

```mermaid
graph TD
    subgraph "ModLens Core"
        A["analyzeImage()"] --> B["runProvider()"]
        B --> C["fs.mkdtempSync()"]
    end

    subgraph "Isolation Boundary"
        C --> D["tempDir (0700)"]
        D --> E["imageCopy (0600)"]
        E --> F["spawn(providerBin)"]
    end

    subgraph "Subprocess Lifecycle"
        F --> G["SIGTERM (on timeout)"]
        G --> H["SIGKILL (after 2s)"]
        F --> I["fs.rmSync(tempDir)"]
    end
```

**Sources:** [src/analyzer.ts:61-68](), [src/analyzer.ts:223-248](), [docs/security.md:22-25]()

## Network Security & SSRF Guards

When fetching remote images (e.g., via `https://` URLs), ModLens treats the URL as an untrusted input that could be used for Server-Side Request Forgery (SSRF) or exfiltration.

*   **DNS Rebinding Prevention**: The `assertSafeRemoteTarget` function resolves hostnames to IP addresses and validates them against blocked ranges [src/net/network.ts:101-124](). It returns a `PinnedTarget` which forces the subsequent `fetch` to connect to that specific IP, bypassing any malicious DNS changes between validation and connection [src/net/network.ts:8-14]().
*   **SSRF Guards**: ModLens maintains a `BLOCKED_HOSTNAMES` list (including `localhost` and cloud metadata services like `169.254.169.254`) [src/net/network.ts:31-37](). It rejects any target resolving to private IPv4 or IPv6 ranges [src/net/network.ts:80-93]().
*   **Manual Redirect Handling**: ModLens disables automatic fetch redirects (`redirect: 'manual'`) [src/imageInput.ts:155](). Each hop in a redirect chain is re-validated against the safety guards before the next request is made [src/imageInput.ts:148-176]().
*   **Resource Capping**: Remote downloads are capped at `MAX_REMOTE_IMAGE_BYTES` (25 MB) [src/imageInput.ts:23](). This is enforced both via `Content-Length` headers and by monitoring the stream byte count during ingestion [src/imageInput.ts:183-207]().

### Remote Fetch Data Flow

This diagram shows how `fetchRemoteImageBase64` interacts with network guards.

```mermaid
sequenceDiagram
    participant U as User/Agent
    participant I as imageInput.ts
    participant N as net/network.ts
    participant D as dns/promises
    participant R as Remote Server

    U->>I: fetchRemoteImageBase64(url)
    loop Every Redirect Hop
        I->>N: assertSafeRemoteTarget(url)
        N->>D: lookup(hostname)
        D-->>N: IP Addresses
        N->>N: isPrivateIpAddress(IP)
        N-->>I: PinnedTarget (IP + Hostname)
        I->>I: pinnedDispatcher(IP)
        I->>R: fetch(IP, { headers: { Host: Hostname } })
        R-->>I: Response (Manual Redirect or Bytes)
    end
    I-->>U: Base64 Data
```

**Sources:** [src/net/network.ts:1-17](), [src/net/network.ts:101-139](), [src/imageInput.ts:138-210]()

## Image Content Validation

ModLens treats image content as untrusted data and performs "magic-byte" checks to ensure file integrity.

*   **Magic-Byte Sniffing**: Rather than trusting file extensions or `Content-Type` headers, `sniffImageMime` inspects the leading bytes of the buffer to identify PNG, JPEG, GIF, and WEBP formats [src/imageInput.ts:69-76]().
*   **Trust Hierarchy**: The `resolveImageMime` function prioritizes sniffed types, then falls back to a whitelist of allowed extensions (`.heic`, `.heif`) [src/imageInput.ts:99-112]().
*   **Stat-based Pre-check**: For local files, ModLens calls `fs.statSync` to check the file size before reading any bytes into memory, preventing memory exhaustion attacks from large sparse files [src/imageInput.ts:118-123]().

**Sources:** [src/imageInput.ts:28-66](), [src/imageInput.ts:99-127](), [docs/security.md:27-30]()

## Paste Recovery Permissions

The `recover-paste` system handles sensitive session data and screenshots from AI agent harnesses.

*   **File Permissions**: Recovered images are written with `0600` (owner read/write only) permissions into a directory with `0700` (owner access only) permissions [docs/security.md:13]().
*   **Directory Validation**: When an explicit `--out-dir` is provided, ModLens validates that it is a real directory (not a symlink) and is owned by the current user with no group/world access [docs/security.md:13]().
*   **Project Scoping**: Recovery is restricted to the specific project working directory recorded in the agent's transcript to prevent cross-project data leakage [docs/security.md:15-16]().

**Sources:** [docs/security.md:11-16]()

## Subprocess Permission Scoping

When ModLens acts as a wrapper for other CLIs, it applies specific permission restrictions:

| Provider | Permission Strategy |
| :--- | :--- |
| `antigravity-cli` | Invoked with `--dangerously-skip-permissions` to allow execution in restricted environments, but constrained by the prompt to only read the provided image [docs/security.md:19](). |
| `claude-cli` | Invoked with `--allowedTools Read` only, preventing the agent from performing write operations or network requests through the CLI [docs/security.md:21](). |
| Inline APIs | (Gemini/OpenAI) Highly recommended for untrusted images as they run no local agent and only send bytes to an HTTP endpoint [docs/security.md:25](). |

**Sources:** [docs/security.md:17-26]()

---

