<!-- source: DeepWiki mcp.deepwiki.com · repo MeteorNOX/DeepSeek-Balance-Whale-Widget · page 2 Host Plugin (lib/index.js) · fetched 2026-11-13 -->

# Host Plugin (lib/index.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/index.js](lib/index.js)
- [whale-widget-prompt.md](whale-widget-prompt.md)

</details>



The host-side plugin (`lib/index.js`) serves as the server-side orchestrator for the DeepSeek Balance Whale Widget within the DeepSeek Harness (DSH) environment [whale-widget-prompt.md:24-27](). Operating inside the main DSH process with full Node.js privileges [whale-widget-prompt.md:31](), the plugin initializes dependency injection via Cordis [whale-widget-prompt.md:24](), registers HTTP API routes [whale-widget-prompt.md:36](), intercepts index HTML responses for script injection [whale-widget-prompt.md:48](), subscribes to session event streams [whale-widget-prompt.md:77](), and ensures HMR-safe resource cleanup [whale-widget-prompt.md:32]().

```mermaid
graph TD
    sub-topic-host["Host Plugin lib/index.js"]
    sub-topic-host -->|"apply(ctx)"| cordis-core["Cordis Lifecycle ctx.effect"]
    cordis-core -->|"webServer"| route-reg["Route Registration /dsh-whale/*"]
    cordis-core -->|"tapIndex"| html-inj["HTML Injection widget.js"]
    cordis-core -->|"session/event"| event-sub["Event Subscription turn/end"]
    
    route-reg --> child-api["HTTP API Routes (#2.1)"]
    event-sub --> child-session["Session & Turn Cost (#2.2)"]
    route-reg --> child-prov["Providers & Balance (#2.3)"]
    route-reg --> child-sec["Persistence & Security (#2.4)"]

    style sub-topic-host fill:none,stroke:#000,stroke-width:2px
    style cordis-core fill:none,stroke:#000,stroke-width:1px
```
*Sources: [lib/index.js:1-23](), [whale-widget-prompt.md:24-33]()*

---

## 2.1. HTTP API: `/dsh-whale/*` Routes

The host plugin mounts a suite of endpoints under the `/dsh-whale/` namespace to feed real-time state, static assets, and configuration parameters to the frontend browser runtime [whale-widget-prompt.md:36](). These routes handle everything from binary assets like cutout images and audio clips to JSON-based balance summaries, size preferences, and API model registries [whale-widget-prompt.md:38-47](). 

For comprehensive details on method signatures, payload structures, and error codes for endpoints such as `balance.json`, `size.json`, `usage-records.json`, and `widget.js`, see [HTTP API: /dsh-whale/* Routes](#2.1).

*Sources: [lib/index.js:1-10](), [whale-widget-prompt.md:36-49]()*

---

## 2.2. Session Event Tracking & Turn Cost

By tapping into the global DSH session event stream via `ctx.on('session/event', ...)` [whale-widget-prompt.md:77](), the host plugin intercepts streaming assistant outputs to compute exact per-turn token consumption [whale-widget-prompt.md:78](). It aggregates prompt, cache-hit, output, and reasoning tokens across multi-step turns and applies peak/off-peak pricing models to calculate exact monetary costs upon receiving `turn/end` events [whale-widget-prompt.md:78-80](). 

For details on event listeners, `turnAggs` aggregation logic, and pop-up data generation (`last-turn.json`), see [Session Event Tracking & Turn Cost](#2.2).

*Sources: [lib/index.js:7-10](), [whale-widget-prompt.md:77-84]()*

---

## 2.3. Providers, Pricing & Balance Fetching

The plugin manages communication with DeepSeek's official balance infrastructure alongside a modular multi-vendor API registry [lib/index.js:71-77]() stored in `$DSH_HOME/.dshw-api.json` [lib/index.js:73](). It implements robust fetch retries, time-of-day peak/off-peak pricing schedules [whale-widget-prompt.md:69-72](), automated model probing [lib/index.js:117](), and local Codex JSONL session scanning fallback mechanisms.

For details on pricing tables, vendor templates, and balance polling pipelines, see [Providers, Pricing & Balance Fetching](#2.3).

*Sources: [lib/index.js:71-140](), [whale-widget-prompt.md:66-74]()*

---

## 2.4. Persistence & Security

To maintain user state, configuration files, and historical usage ledgers across restarts without corrupting user data, the host plugin enforces atomic file I/O routines under `DSH_HOME` (`~/.dsh`) [lib/index.js:22](). It also implements security barriers including SSRF guards (`assertSafeApiUrl`), strict body size caps, and request rejection wrappers [whale-widget-prompt.md:32]().

For details on atomic write retry strategies, directory layout standards, and security barriers, see [Persistence & Security](#2.4).

*Sources: [lib/index.js:1-23](), [whale-widget-prompt.md:31-33]()*

---

