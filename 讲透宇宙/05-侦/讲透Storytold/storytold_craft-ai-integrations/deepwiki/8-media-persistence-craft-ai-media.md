<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 8 Media Persistence (craft-ai-media) · fetched 2026-11-16 -->

# Media Persistence (craft-ai-media)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/ai-artcraft/Cargo.toml](crates/ai-artcraft/Cargo.toml)
- [crates/ai-media/Cargo.toml](crates/ai-media/Cargo.toml)
- [crates/ai-media/src/lib.rs](crates/ai-media/src/lib.rs)
- [crates/ai-media/src/store.rs](crates/ai-media/src/store.rs)
- [crates/ai-media/src/url_rules.rs](crates/ai-media/src/url_rules.rs)
- [crates/ai-openai/Cargo.toml](crates/ai-openai/Cargo.toml)

</details>



The `craft-ai-media` crate provides durable local copies of media items (images, videos, and audio) that hosted AI providers return as short-lived, ephemeral URLs [crates/ai-media/src/lib.rs:1-7](). Because hosted provider links expire and often embed sensitive signed tokens, the application needs a secure, native-only mechanism to download, inspect, sanitize, and store these assets locally [crates/ai-media/src/lib.rs:1-15, crates/ai-media/Cargo.toml:3](). 

The crate is structured around two main sub-systems: wrapping providers and intercepting poll outcomes via `PersistingProvider` and `MediaStore` [crates/ai-media/src/lib.rs:37-88](), and enforcing strict security boundaries, network safety rules, and bounded retry logic via `url_rules.rs` and the `MediaStore` fetch loop [crates/ai-media/src/store.rs:116-157, crates/ai-media/src/url_rules.rs:20-119]().

```mermaid
graph TD
    User["Application Code"] -->|Calls Poll| PP["PersistingProvider\ncrates/ai-media/src/lib.rs"]
    PP -->|Delegates Poll| IP["Inner Provider\ncraft_ai_core::Provider"]
    PP -->|Checks Remote Handle| MS["MediaStore\ncrates/ai-media/src/store.rs"]
    MS -->|Validates URL & Rules| UR["url_rules\ncrates/ai-media/src/url_rules.rs"]
    MS -->|Sniffs & Bounded Write| Disk["App-Owned Media Directory"]
```
Sources: [crates/ai-media/src/lib.rs:37-88](), [crates/ai-media/src/store.rs:1-157](), [crates/ai-media/src/url_rules.rs:20-119]()

---

## 8.1. PersistingProvider and MediaStore

`PersistingProvider` wraps any implementation of the `craft_ai_core::Provider` trait [crates/ai-media/src/lib.rs:37-47](). During job polling (`Provider::poll`), it inspects output events for remote HTTP or HTTPS payloads [crates/ai-media/src/lib.rs:66-78](). When a remote link is detected, it invokes `MediaStore::save` to download the file into an application-owned absolute directory [crates/ai-media/src/lib.rs:79-84, crates/ai-media/src/store.rs:27-31](). 

If a download fails due to network issues, expired tokens, or invalid formats, the job is not failed—the provider has already completed the paid generation work [crates/ai-media/src/lib.rs:8-11](). Instead, the original link remains, and an `Event::Notice` is appended to the job snapshot to inform the application without leaking signed tokens [crates/ai-media/src/lib.rs:8-11, 81-86](). 

For full details on wrapping providers, content sniffing, temporary files, and atomic file replacement strategies, see [PersistingProvider and MediaStore](#8.1).

```mermaid
graph TD
    Poll["Provider::poll\ncrates/ai-media/src/lib.rs"] --> Check{"Is Remote Handle?"}
    Check -->|Yes| Save["MediaStore::save\ncrates/ai-media/src/store.rs"]
    Check -->|No| Pass["Pass Through Unchanged"]
    Save --> Success{Download OK?}
    Success -->|Yes| FileHandle["Replace with file: Handle"]
    Success -->|No| Notice["Append Event::Notice"]
```
Sources: [crates/ai-media/src/lib.rs:37-93](), [crates/ai-media/src/store.rs:116-137]()

Sources: [crates/ai-media/src/lib.rs:1-93](), [crates/ai-media/src/store.rs:1-157]()

---

## 8.2. URL Rules, SSRF Defence and Retries

To prevent Server-Side Request Forgery (SSRF) and security leaks, every fetched URL and redirect target passes through strict validation checks defined in `url_rules.rs` [crates/ai-media/src/url_rules.rs:1-12](). These checks refuse credentials in URLs, block private, link-local, or internal IP ranges (IPv4 and IPv6), and ensure that redirects never downgrade from HTTPS to plain HTTP (unless loopback exceptions are explicitly enabled for local development or testing) [crates/ai-media/src/url_rules.rs:20-96]().

Additionally, `MediaStore` incorporates a robust retry budget and backoff algorithm [crates/ai-media/src/store.rs:116-137](). Temporary failures (such as connection cuts or server overload errors like 408, 429, or 503) trigger exponential backoff up to configured limits, while permanent failures or budget expirations abort immediately [crates/ai-media/src/store.rs:12-17, 116-137]().

For detailed coverage of address refusal rules, redirect downgrade verification, loopback permissions, and retry budgeting, see [URL Rules, SSRF Defence and Retries](#8.2).

```mermaid
graph TD
    Fetch["Fetch URL\ncrates/ai-media/src/store.rs"] --> Rules["url_rules::check_resolved\ncrates/ai-media/src/url_rules.rs"]
    Rules --> Validate{"Safe & Public IP?"}
    Validate -->|No| Refuse["Return AiError::Provider"]
    Validate -->|Yes| Execute["Execute HTTP Request via ureq"]
    Execute --> Redirect{Redirect Found?}
    Redirect -->|Yes| Target["url_rules::redirect_target"]
    Target --> Rules
    Redirect -->|No| Complete["Download & Sniff Content"]
```
Sources: [crates/ai-media/src/store.rs:116-157](), [crates/ai-media/src/url_rules.rs:20-96]()

Sources: [crates/ai-media/src/store.rs:1-157](), [crates/ai-media/src/url_rules.rs:1-182]()

---

