<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page CORS, Robots, and Request Gating · fetched 2026-11-19 -->

# CORS, Robots, and Request Gating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.zig](src/App.zig)
- [src/browser/forms.zig](src/browser/forms.zig)
- [src/browser/structured_data.zig](src/browser/structured_data.zig)
- [src/network/ClockCache.zig](src/network/ClockCache.zig)
- [src/network/CorsGate.zig](src/network/CorsGate.zig)
- [src/network/CorsStore.zig](src/network/CorsStore.zig)
- [src/network/HttpClient.zig](src/network/HttpClient.zig)
- [src/network/IpFilter.zig](src/network/IpFilter.zig)
- [src/network/Network.zig](src/network/Network.zig)
- [src/network/Robots.zig](src/network/Robots.zig)
- [src/network/RobotsGate.zig](src/network/RobotsGate.zig)
- [src/network/SingleFlight.zig](src/network/SingleFlight.zig)
- [src/network/WebBotAuth.zig](src/network/WebBotAuth.zig)
- [src/telemetry/lightpanda.zig](src/telemetry/lightpanda.zig)
- [src/telemetry/telemetry.zig](src/telemetry/telemetry.zig)

</details>



## Purpose and Scope
This page documents the request gating subsystem in Lightpanda's networking stack (`src/network/`). Before any HTTP request or navigation hits the network pipeline (managed via `HttpClient.zig` and libcurl), it must pass through a series of security, compliance, and optimization gates. These include Cross-Origin Resource Sharing (CORS) preflight validation (`CorsGate`, `CorsStore`), robot crawler exclusion (`RobotsGate`, `RobotStore`), request coalescing (`SingleFlight`), Web Bot Authentication (`WebBotAuth`), and IP/CIDR network filtering (`IpFilter`).

---

## 1. CORS Preflight Handling (`CorsGate` & `CorsStore`)

The Cross-Origin Resource Sharing subsystem enforces web security policies by intercepting cross-origin requests that use non-safelisted methods, custom headers, or credentials.

### Key Components and Logic
- **`CorsGate`**: Evaluates whether an outgoing `Transfer` violates same-origin policies or requires a preflight request (`src/network/CorsGate.zig:34-38`). It inspects request methods via `isSafelistedMethod()` [src/network/CorsGate.zig:80-85]() and request headers via `isSafelistedHeader()` [src/network/CorsGate.zig:144-164](). Unsafe bytes are filtered using `isCorsUnsafeByte()` [src/network/CorsGate.zig:87-108]().
- **`CorsStore`**: A bounded cache (`ClockCache`) that stores permitted cross-origin methods and allowed headers mapped by origin and target [src/network/CorsStore.zig:26-122](). It handles entry expiration, method/header matching [src/network/CorsStore.zig:153-170](), and merging overlapping CORS grants [src/network/CorsStore.zig:84-92]().

```mermaid
graph TD
    subgraph "CorsGate Pipeline"
        T["Transfer"] --> Check["CorsGate.check"]
        Check -->|Same Origin| Allowed["Allowed"]
        Check -->|No-Cors Mode| Allowed
        Check -->|Safelisted Method & Headers| Allowed
        Check -->|Preflight Required| StoreCheck["CorsStore.coversRequest"]
        StoreCheck -->|Cache Hit| Allowed
        StoreCheck -->|Cache Miss| Preflight["Send OPTIONS Preflight"]
    end
```
*Sources: [src/network/CorsGate.zig:34-222](), [src/network/CorsStore.zig:26-196]()*

---

## 2. Robots.txt Parsing and Gating (`RobotsGate` & `RobotStore`)

To comply with crawler policies and configuration settings (`--obey-robots`), Lightpanda evaluates URL paths against `robots.txt` files retrieved from target domains.

### Key Components and Logic
- **`RobotsGate`**: Intercepts transfers in the request pipeline to verify crawl permissions via `check()` [src/network/RobotsGate.zig:50-66](). If the rule set is not cached, it parks the transfer and initiates an internal fetch (`fetchThenResume`) [src/network/RobotsGate.zig:76-128]().
- **`RobotStore`**: Manages cached `robots.txt` rules and declared `ContentSignal` directives (e.g., AI training preferences) backed by a `ClockCache` [src/network/Robots.zig:91-106, 154-176](). Path matching supports prefixes, exact paths, and wildcards through compiled patterns (`CompiledPattern`) [src/network/Robots.zig:26-57]().

```mermaid
graph TD
    subgraph "Robots Enforcement"
        TR["Transfer"] --> RG["RobotsGate.check"]
        RG --> RS["RobotStore.checkPath"]
        RS -->|Decision: Allowed| Resume["Resume Transfer"]
        RS -->|Decision: Blocked| Fail["Transfer Fail (RobotsBlocked)"]
        RS -->|Cache Miss| SF["SingleFlight.enter"]
        SF -->|Initial| Fetch["Fetch robots.txt"]
        SF -->|Queued| Park["Park Transfer"]
        Fetch --> Flush["RobotsGate.flushPending"]
        Flush --> Resume
    end
```
*Sources: [src/network/RobotsGate.zig:39-170](), [src/network/Robots.zig:91-205]()*

---

## 3. Request Coalescing (`SingleFlight`)

When multiple concurrent transfers require the same auxiliary resource (such as fetching a domain's `robots.txt` file), `SingleFlight` prevents duplicate network requests.

### Implementation Details
- **`SingleFlight`**: Maintains an unmanaged hash map of pending key strings (`std.StringHashMapUnmanaged`) pointing to lists of waiting `Transfer` pointers [src/network/SingleFlight.zig:25-27]().
- **`enter()`**: Registers a transfer against a cache key. The first caller receives `.initial` and proceeds with the fetch; subsequent callers receive `.queued` and have their transfer parked with a specific reason (`.robots`) [src/network/SingleFlight.zig:43-65]().
- **`take()` / `discard()`**: Clears the entry upon fetch completion or failure, returning all queued transfers for resumption or abort [src/network/RobotsGate.zig:139-170]().

*Sources: [src/network/SingleFlight.zig:23-89]*

---

## 4. Web Bot Authentication (`WebBotAuth`)

Lightpanda supports cryptographic signing of bot requests using HTTP Message Signatures (RFC draft) backed by Ed25519 keys.

### Implementation Details
- **`WebBotAuth`**: Initialized from configuration specifying a private key file, key ID, and domain (`Config`) [src/network/WebBotAuth.zig:32-36]().
- **`parsePemPrivateKey()`**: Decodes PKCS#8 PEM-formatted Ed25519 private keys and extracts raw 32-byte key material for OpenSSL bindings (`EVP_PKEY_ED25519`) [src/network/WebBotAuth.zig:38-55]().
- **`signRequest()`**: Constructs canonical signature strings covering `@authority`, `signature-agent`, and `@signature-params`, signs them via `signEd25519()`, and injects `Signature-Agent`, `Signature-Input`, and `Signature` headers into the outgoing `Transfer` [src/network/WebBotAuth.zig:91-124]().

*Sources: [src/network/WebBotAuth.zig:26-129]*

---

## 5. IP Filtering (`IpFilter`)

To secure scraping sessions and prevent server-side request forgery (SSRF) or access to internal resources, Lightpanda implements strict network boundary checks.

### Implementation Details
- **`IpFilter`**: Evaluates target IP addresses against configured CIDR blocks (`blockPrivateNetworks()` or custom `--block-cidrs`) during connection setup [src/network/Network.zig:62-93]().
- **`Network` Initialization**: Instantiates `IpFilter` during `Network.init()` and propagates it to all allocated http easy connections (`http.Connection.init`) [src/network/Network.zig:62-103]().

*Sources: [src/network/Network.zig:62-93]()*

---

