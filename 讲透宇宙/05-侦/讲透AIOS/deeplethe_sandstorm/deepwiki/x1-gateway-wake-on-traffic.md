<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · extra page Gateway & Wake-on-Traffic · fetched 2026-11-16 -->

# Gateway & Wake-on-Traffic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/sandstorm-core/src/main.rs](crates/sandstorm-core/src/main.rs)
- [crates/sandstorm-core/src/node/gateway.rs](crates/sandstorm-core/src/node/gateway.rs)
- [crates/sandstorm-core/src/node/mod.rs](crates/sandstorm-core/src/node/mod.rs)
- [crates/sandstorm-core/src/node/wake.rs](crates/sandstorm-core/src/node/wake.rs)
- [scripts/dev/gateway.sh](scripts/dev/gateway.sh)
- [scripts/dev/reject.sh](scripts/dev/reject.sh)

</details>



This page covers the technical architecture of the sandstorm node gateway and the wake-on-traffic subsystem, implemented in `crates/sandstorm-core/src/node/gateway.rs` and `crates/sandstorm-core/src/node/wake.rs`. The gateway provides secure port exposure, token-based authentication at Layer 7, and seamless restoration of cold, frozen, or snapshotted sandboxes upon client request without routing wake traffic through the master control plane.

---

## 1. Gateway Architecture and Port Proxying (`gateway.rs`)

The node-local gateway bridges external HTTP requests to sandboxes running inside isolated network namespaces. According to core design principles, the gateway must satisfy three conflicting requirements: Layer 4 DNAT-like port exposure rules (§8), Layer 7 token validation (`网关校验`, §16.5), and direct node-level data-plane routing where wake requests never traverse the master (§15.5).

The gateway structure is managed by `Gateway` and configured via `Exposed` descriptors [crates/sandstorm-core/src/node/gateway.rs:59-74, 119-122](). Each exposed sandbox is allocated a unique host port (`gateway_port`) by the master, mapping to the sandbox internal IP (`sandbox_ip`) and listening port (`sandbox_port`).

```mermaid
graph TD
    Client["ClientRequest"] -->| "GET / with x-sandstorm-sandbox-token" | GatewayListener["Gateway::reconcile (gateway.rs)"]
    GatewayListener -->| "Check Token via Target" | TokenCheck{"Valid Token?"}
    TokenCheck -->| "No / Mismatch" | Return401["Return 401 Unauthorized"]
    TokenCheck -->| "Yes" | ForwardReq["Reqwest Client Forwarding"]
    ForwardReq -->| "Strip Token Header" | SandboxInternal["Sandbox Internal Process (ns)"]
    SandboxInternal -->| "Response" | GatewayListener
    GatewayListener -->| "Add x-sandstorm-woke-ms if woken" | Client
```
*Diagram 1: Gateway Request Flow and Token Validation linking natural concepts to `Gateway::reconcile` and `Target` structs.*

**Sources:** `crates/sandstorm-core/src/node/gateway.rs`

---

## 2. Token Verification and Header Stripping

Every incoming request must present the sandbox's access token via the `x-sandstorm-sandbox-token` header (aliased to `SANDBOX_TOKEN_HEADER`) [crates/sandstorm-core/src/node/gateway.rs:49](). 

- **Binding & Mutability:** `Binding` tracks port, IP, and container port pairs to determine when a socket needs recreation, whereas sandbox tokens can be updated dynamically via `Target::token` without rebuilding the listener socket [crates/sandstorm-core/src/node/gateway.rs:78-109]().
- **Credential Isolation:** The gateway strips the `x-sandstorm-sandbox-token` header prior to forwarding the HTTP payload to the inner sandbox container, preventing guest code from extracting or abusing its own administrative credential [scripts/dev/gateway.sh:80-87]().

---

## 3. Wake-on-Traffic Restoration Path (`wake.rs`)

When a sandbox is demoted to a cold tier (`frozen`, `snapshot`, or `detached`), its listener process is withdrawn or refuses connections. In v0.6, instead of returning an immediate error or forcing clients to manually invoke `/touch` via the master API, the gateway intercepts connection-refused states, triggers an on-demand wake via `Wakeups`, and transparently retries the upstream forward [crates/sandstorm-core/src/node/wake.rs:1-28]().

```mermaid
graph TD
    GatewayForward["Gateway Forward Attempt"] -->| "Connection Refused / Cold" | WakeTrigger["Wakeups::wake (wake.rs)"]
    WakeTrigger -->| "Acquire Semaphore Permit" | PressureCheck{"Node Memory Pressure Check"}
    PressureCheck -->| "Exceeds psi / Low Mem" | EvictVictims["Evict Long-Idle Victims to Disk"]
    PressureCheck -->| "Normal" | RestoreSandbox["Restore / Thaw runsc Sandbox"]
    EvictVictims --> RestoreSandbox
    RestoreSandbox --> ForwardRetry["Retry Upstream Request"]
    ForwardRetry --> SuccessResponse["Return Response + x-sandstorm-woke-ms"]
```
*Diagram 2: Wake-on-Traffic Restoration Path associating gateway failures with `Wakeups` and memory pressure eviction loops.*

**Sources:** `crates/sandstorm-core/src/node/wake.rs`, `crates/sandstorm-core/src/node/gateway.rs`

---

## 4. Key Timing Constants and Policies

The wake subsystem relies on bounded budgets and decay windows to manage resource allocation and prevent cascading wake latencies:

| Constant | Value | Role in Code |
| :--- | :--- | :--- |
| `JUST_STARTED` | `2s` | Spares a newly created or restored sandbox from being immediately put away, ensuring initial request delivery [crates/sandstorm-core/src/node/wake.rs:49]() |
| `WAKE_BUDGET` | `2s` | Maximum duration a wake can wait for a restore permit and memory pressure relief before refusing with a `503` [crates/sandstorm-core/src/node/wake.rs:62]() |
| `DEMAND_WINDOW` | `30s` | Time constant for decaying request counts to rank sandbox demand and pick optimal eviction victims [crates/sandstorm-core/src/node/wake.rs:69]() |
| `GRACE` | `15s` | Safety window after a request where a sandbox is exempt from node-level demotions [crates/sandstorm-core/src/node/wake.rs:77]() |

---

## 5. Refusal Under Memory Pressure and Eviction (`victims`)

When a node receives a wake request while operating near its memory floor or pressure ceiling (`admit_max_psi`), it does not immediately fail the caller [crates/sandstorm-core/src/node/wake.rs:24-28](). 

Instead, `Wakeups` manages a concurrency semaphore (`restores`) and an eviction workflow [crates/sandstorm-core/src/node/wake.rs:129-134]():
1. **Victim Selection:** The node identifies the longest-idle, lowest-demand hot sandboxes based on `used` timestamps and `demand` scores [crates/sandstorm-core/src/node/wake.rs:113-126]().
2. **Eviction to Disk:** Victims are pushed to disk or frozen tiers to liberate memory for the incoming wake target.
3. **Budget Enforcement:** If the wait exceeds `WAKE_BUDGET`, or if waiting queues surpass `wake_max_waiting`, the wake request is aborted, returning a fast `503` status with a retry hint rather than hanging the client connection [crates/sandstorm-core/src/main.rs:156-165]().

**Sources:** `crates/sandstorm-core/src/node/wake.rs`, `crates/sandstorm-core/src/main.rs`

---

## 6. Performance Headers: `x-sandstorm-woke-ms`

To assist clients and operators in measuring cold-start overhead and tier-transition performance without parsing daemon logs, successful requests that required a sandbox wake inject the `x-sandstorm-woke-ms` header (`WAKE_HEADER`) into the HTTP response [crates/sandstorm-core/src/node/gateway.rs:53](). This header reports the exact duration (in milliseconds) spent waiting for restoration and memory stabilization.

**Sources:** `crates/sandstorm-core/src/node/gateway.rs`

---

