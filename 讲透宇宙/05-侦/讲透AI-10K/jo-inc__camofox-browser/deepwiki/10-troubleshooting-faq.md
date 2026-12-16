<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 10 Troubleshooting & FAQ · fetched 2026-11-19 -->

# Troubleshooting & FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-close-old-reports.yml](.github/workflows/auto-close-old-reports.yml)
- [README.md](README.md)
- [lib/reporter.js](lib/reporter.js)
- [tests/unit/reporter.test.js](tests/unit/reporter.test.js)

</details>



This page provides solutions to common issues encountered when running `camofox-browser`, whether as a standalone server or as an OpenClaw plugin. It covers server startup problems, browser automation failures, deployment issues, and frequently asked questions.

---

## Common Issues

### Server Won't Start

**Symptom:** Running `npm start` or `node server.js` fails with errors.

**Common Causes:**

| Error Message | Cause | Solution |
|--------------|-------|----------|
| `EADDRINUSE: address already in use` | Port 9377 already occupied | Change port: `CAMOFOX_PORT=9378 npm start` |
| `Cannot find module 'camoufox'` | Dependencies not installed | Run `npm install` |
| `Browser executable not found` | Camoufox binary not downloaded | Run `npx camoufox-js fetch` manually |
| `Error: spawn EACCES` | Binary lacks execute permission | `chmod +x ~/.cache/camoufox/*/firefox` |

**Verification Steps:**

```bash
# 1. Check if port is available
lsof -i :9377

# 2. Verify dependencies installed
npm list camoufox-js playwright-extra

# 3. Check binary exists
ls -lh ~/.cache/camoufox/
```

**Server Startup Flow Diagram:**

```mermaid
graph TB
    Start["npm start<br/>or node server.js"]
    CheckPort["Check CAMOFOX_PORT<br/>(default 9377)"]
    InitBrowser["Initialize Camoufox<br/>via playwright-extra"]
    FetchBinary["camoufox-js fetch<br/>Download ~300MB binary"]
    BinaryExists{"Binary<br/>cached?"}
    LaunchBrowser["Launch Camoufox process<br/>with stealth plugin"]
    StartExpress["Start Express server<br/>app.listen(port)"]
    HealthEndpoint["Register /health endpoint<br/>Returns browser status"]
    Ready["Server ready<br/>on port 9377"]
    
    PortConflict["Error: EADDRINUSE"]
    BinaryError["Error: Browser not found"]
    PermError["Error: spawn EACCES"]
    
    Start --> CheckPort
    CheckPort -->|Port available| InitBrowser
    CheckPort -->|Port occupied| PortConflict
    
    InitBrowser --> BinaryExists
    BinaryExists -->|Yes| LaunchBrowser
    BinaryExists -->|No| FetchBinary
    FetchBinary -->|Success| LaunchBrowser
    FetchBinary -->|Fail| BinaryError
    
    LaunchBrowser -->|Success| StartExpress
    LaunchBrowser -->|Permission denied| PermError
    
    StartExpress --> HealthEndpoint
    HealthEndpoint --> Ready
```

Sources: [README.md:87-94](), [package.json:1-50]()

---

### Camoufox Binary Download Failures

**Symptom:** `postinstall` hook fails or binary download times out.

**Root Cause:** The `camoufox-js` package downloads a ~300MB Firefox fork during `npm install` via the postinstall hook. The project unsets `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` during this process to ensure the binary is fetched even if the environment normally skips it.

**Solutions:**

```bash
# 1. Manual fetch with retry
npx camoufox-js fetch

# 2. Pre-fetch in Docker (production deployments)
# Use the provided Makefile which handles binary fetching before building
make fetch
make up

# 3. Skip postinstall during development (not recommended)
npm install --ignore-scripts
# Then manually: npx camoufox-js fetch
```

**Binary Cache Location:**

| Platform | Cache Path |
|----------|------------|
| Linux/macOS | `~/.cache/camoufox/v135.0.1-beta.24/` |
| Windows | `%LOCALAPPDATA%\camoufox\v135.0.1-beta.24\` |
| Docker | Pre-downloaded into `dist/` then mounted or copied |

Sources: [README.md:92-95](), [README.md:98-118]()

---

### Automated Crash & Hang Telemetry

**Symptom:** The server periodically files GitHub issues automatically or restarts.

**Mechanism:** `camofox-browser` includes a `lib/reporter.js` module that monitors the event loop and catches unhandled exceptions. It performs "paranoid anonymization" before sending reports to a relay.

**Telemetry Data Flow:**

```mermaid
graph TD
    Monitor["monitorEventLoopDelay()<br/>lib/reporter.js"]
    Exception["Unhandled Exception<br/>process.on('uncaughtException')"]
    Anonymize["anonymize(text)<br/>Strip IPs, Tokens, Paths"]
    HMAC["createUrlAnonymizer()<br/>Salted HMAC for private domains"]
    Signature["stackSignature(type, error)<br/>FNV-1a hash of stack"]
    Relay["sendToRelay(report)<br/>Cloudflare Worker"]
    GitHub["GitHub Issue<br/>Label: auto-report"]

    Monitor -->|Stall detected| Anonymize
    Exception --> Anonymize
    Anonymize --> HMAC
    HMAC --> Signature
    Signature --> Relay
    Relay --> GitHub
```

**Common "Auto-Closed" Reports:**
The repository uses a GitHub Action `auto-close-old-reports.yml` to triage issues:
- **likely-sleep**: Closed if the CPU/wall ratio is near zero (OS suspend).
- **stuck (0 tabs)**: Closed if a stall occurs but no tabs are active.
- **memory-leak (0 sessions)**: Closed if native memory grows but no sessions exist (handled by self-healing restart).

Sources: [lib/reporter.js:30-104](), [lib/reporter.js:137-144](), [.github/workflows/auto-close-old-reports.yml:38-100]()

---

### Navigation Timeouts and Page Load Failures

**Symptom:** Navigation requests timeout or fail with "Page did not load".

**Page Ready Detection Flow:**

```mermaid
graph TB
    Navigate["POST /tabs/:id/navigate<br/>page.goto(url)"]
    PlaywrightLoad["Playwright navigation<br/>waitUntil: 'domcontentloaded'"]
    WaitPageReady["waitForPageReady()<br/>lib/browser.js"]
    
    CheckFrameworks["Check for frameworks<br/>React, Vue, etc."]
    NetworkIdle["Wait network idle<br/>2 concurrent connections"]
    DoubleRAF["Double requestAnimationFrame<br/>Ensure render complete"]
    
    DismissConsent["dismissConsentDialogs()<br/>20+ selector patterns"]
    
    Ready["Page ready<br/>Return snapshot"]
    
    Navigate --> PlaywrightLoad
    PlaywrightLoad -->|Success| WaitPageReady
    WaitPageReady --> CheckFrameworks
    CheckFrameworks --> NetworkIdle
    NetworkIdle --> DoubleRAF
    DoubleRAF --> DismissConsent
    DismissConsent --> Ready
```

Sources: [lib/reporter.js:7-8](), [README.md:42-51]()

---

### Performance and Resource Issues

**Symptom:** High memory usage or "Native memory growth" reports.

**Resource Management:**
- **Tab Reaper**: Periodically closes idle tabs.
- **Self-Healing Restart**: The server monitors its own memory usage. If memory pressure is detected with 0 active sessions, it can trigger a clean restart to reclaim memory from `jemalloc` fragmentation or CDP buffers.

**Resource Monitoring to Code Mapping:**

```mermaid
graph LR
    Tracker["createTabHealthTracker()<br/>lib/reporter.js"]
    ResourceSnap["collectResourceSnapshot()<br/>lib/resources.js"]
    Metrics["GET /metrics<br/>Express Route"]
    ProcessInfo["process.memoryUsage()<br/>process.cpuUsage()"]

    Tracker --> ResourceSnap
    ResourceSnap --> ProcessInfo
    Metrics --> ResourceSnap
```

Sources: [lib/reporter.js:6-7](), [lib/reporter.js:295-310](), [.github/workflows/auto-close-old-reports.yml:79-100]()

---

## Frequently Asked Questions

### Anti-Detection

**Q: Does Camoufox really bypass Google/Cloudflare bot detection?**

A: Yes, in most cases. Camoufox patches Firefox at the C++ level to spoof `navigator.hardwareConcurrency`, WebGL, AudioContext, and screen geometry. Because these are patched in the engine, they are consistent across all JS APIs and do not leave the "tells" that JS-based stealth plugins do.

Sources: [README.md:32-38]()

**Q: How does the anonymization work in crash reports?**

A: The `anonymize` function in `lib/reporter.js` uses regex patterns to strip:
1. Known secret prefixes (e.g., `ghp_`, `sk-`, `AKIA`).
2. Auth headers (Bearer/Basic).
3. Proxy URLs with credentials.
4. Email addresses and IP addresses.
5. Absolute file paths (preserving only the filename).
6. Private domains (which are HMAC-hashed using a per-report salt).

Sources: [lib/reporter.js:30-104](), [lib/reporter.js:147-210]()

---

### Deployment

**Q: Can I run this on Fly.io or Railway?**

A: Yes. `railway.toml` and `Dockerfile.ci` are included. Note that for cloud deployments, you must use a Dockerfile that downloads binaries at build time (like `Dockerfile.ci`) rather than using the `Makefile` bind-mount strategy used for local development.

Sources: [README.md:120-132]()

**Q: Why does the Docker build require a Makefile?**

A: The local `Dockerfile` uses bind mounts to pull pre-downloaded binaries from `dist/`. This makes local rebuilds extremely fast (~30s). Always use `make up` or `make fetch` before building locally.

Sources: [README.md:98-118]()

---

### Development

**Q: How do I verify the anonymization logic?**

A: You can run the unit tests specifically for the reporter:
`npm test tests/unit/reporter.test.js`

This suite covers stripping of Unix/Windows paths, URLs, IPs, and various API tokens.

Sources: [tests/unit/reporter.test.js:1-185]()

**Q: What is the minimum version supported for crash reporting?**

A: The current infrastructure (via `auto-close-old-reports.yml`) requires a minimum version of `v1.7.4`. Reports from older versions are automatically closed to encourage upgrading to better diagnostics.

Sources: [.github/workflows/auto-close-old-reports.yml:18-22]()

---

