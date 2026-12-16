<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · extra page EAC Lane Protocol & Login · fetched 2026-12-01 -->

# EAC Lane Protocol & Login

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/eac-login-delivery.md](docs/eac-login-delivery.md)
- [docs/eac-server-login-handoff.md](docs/eac-server-login-handoff.md)
- [docs/issue-112-image-login-races.md](docs/issue-112-image-login-races.md)
- [docs/verification/2026-11-02-issue-738-icacls-grantee.md](docs/verification/2026-11-02-issue-738-icacls-grantee.md)
- [packages/standalone/channels/credentials.mjs](packages/standalone/channels/credentials.mjs)
- [packages/standalone/client-terminal.mjs](packages/standalone/client-terminal.mjs)
- [packages/standalone/workbench.mjs](packages/standalone/workbench.mjs)
- [scripts/eac-abort-test.mjs](scripts/eac-abort-test.mjs)
- [scripts/eac-auth-test.mjs](scripts/eac-auth-test.mjs)
- [scripts/eac-login-test.mjs](scripts/eac-login-test.mjs)
- [scripts/private-file-permissions-test.mjs](scripts/private-file-permissions-test.mjs)
- [src/eac-login.js](src/eac-login.js)
- [src/eac-user.js](src/eac-user.js)
- [src/eac.js](src/eac.js)
- [src/open-external.js](src/open-external.js)
- [src/picks.js](src/picks.js)
- [worker/auth-github.mjs](worker/auth-github.mjs)

</details>



## Purpose and Scope
This page details the implementation of the EAC (Co-Paid Lane) protocol and user authorization flow. It covers request signing, sealed model listings, streamed execution, abort handling within `src/eac.js` [src/eac.js:1-22](), and the GitHub device/star authorization integration managed via `src/eac-login.js` and stored securely through `src/eac-user.js` [src/eac-user.js:1-18](). The EAC lane bridges the dsh plugin environment to the Zen Gateway or worker signing gateways, enforcing secure credential isolation and per-user star verification.

Sources:
- [src/eac.js:1-22]()
- [src/eac-user.js:1-18]()

## Lane Modes and Credential Handling
The EAC lane operates in two distinct operational modes determined by the credential handed over by `src/vault.js`:

*   **`direct` mode**: Utilizes a single bearer credential that connects straight to the relay [src/eac.js:5]().
*   **`worker` mode**: Employs a signing gateway fronting the relay [src/eac.js:6-8](). Requests carry no static secret API key; instead, they include an HMAC-SHA256 signature over a normalized payload (`timestamp \n METHOD \n path \n sha256(body)`) generated using the seal's shared signing secret, accompanied by a timestamp for replay window checks [src/eac.js:8-13](). 

Credential material is ephemeral, arriving per call from the vault and residing exclusively within the active call frame. It is never logged, cached, or exposed in error payloads [src/eac.js:15-19]().

Sources:
- [src/eac.js:3-19]()

## Request Signing (`signSealedRequest`)
The `signSealedRequest` function produces the signature headers required for `worker` mode operations [src/eac.js:117]().

```mermaid
graph TD
    A["signSealedRequest(signingSecret, {method, path, body})"] --> B["ComputeSHA256Hash(body)"];
    B --> C["ConstructPayloadString(\"timestamp\\nMETHOD\\npath\\nsha256\")"];
    C --> D["CreateHmacSha256(signingSecret, payload)"];
    D --> E["OutputHeaders(\"x-ofm-timestamp\", \"x-ofm-signature\")"];
```
**Diagram: `signSealedRequest` Pipeline**

Sources:
- [src/eac.js:117-124]()

## HTTP Transport, Proxies and Abort Handling (`laneFetch`)
Unlike the free lane which may utilize a swappable global fetch, `laneFetch` directly executes requests using Node.js's native `node:http` or `node:https` layers [src/eac.js:46-71](). This isolation prevents third-party global fetch polyfills or proxy plugins from mutating request bodies, which would invalidate cryptographic signatures [src/eac.js:53-61]().

Abort signals are natively respected; pre-aborted signals reject immediately via `UpstreamError` with `CODE.aborted` without allocating sockets or parsing URLs [scripts/eac-abort-test.mjs:10-39](). Proxy routing integrates with `undici`'s `EnvHttpProxyAgent` when an HTTP/HTTPS proxy is configured [src/eac.js:128-151]().

```mermaid
graph TD
    A["directFetch(url, init)"] --> B{"signal?.aborted?"};
    B -- Yes --> C["Reject UpstreamError CODE.aborted"];
    B -- No --> D["Resolve proxyFor(target)"];
    D --> E{"Proxy Configured?"};
    E -- Yes --> F["Dispatch via undici EnvHttpProxyAgent"];
    E -- No --> G["Execute node:https request"];
    G --> H["Return ReadableStream response"];
```
**Diagram: `laneFetch` and Abort Dispatch**

Sources:
- [src/eac.js:46-151]()
- [scripts/eac-abort-test.mjs:10-39]()

## Sealed Listing and Streamed Posts
Model catalogs and streaming completion turns are fetched via dedicated protocol helpers:
*   **`fetchSealedListing`**: Issues a GET request to retrieve available models from `credential.base + "/v1/models"` under `LISTING_TIMEOUT_MS` (15 seconds) [src/eac.js:37, src/eac.js:145-151]().
*   **`postSealedStreamed`**: Dispatches POST requests to chat completion endpoints under `TURN_TIMEOUT_MS` (300 seconds), parsing incoming Server-Sent Events (SSE) via `readSse` into an asynchronous stream chunk iterator [src/eac.js:38, src/eac.js:153-160]() [src/eac.js:34]().

Sources:
- [src/eac.js:37-38]()
- [src/eac.js:34]()
- [src/eac.js:145-160]()

## GitHub Star & User Authorization (`src/eac-login.js`, `src/eac-user.js`)
To access the co-paid lane under `REQUIRE_USER_TOKEN=1`, users must authenticate through a GitHub OAuth device or browser flow and maintain a valid star on the target repository (`Ebony-Vinyl/dsh-our-free-model`) [scripts/eac-auth-test.mjs:48-49]() [worker/auth-github.mjs:46]().

```mermaid
graph TD
    A["src/eac-login.js: Start OAuth Flow"] --> B["worker/auth-github.mjs: Redirect to GitHub"];
    B --> C["User Authorizes & Stars Repository"];
    C --> D["Gateway Exchanges Code & Inspects /user/starred"];
    D -- Star Verified --> E["Mint Per-User Token & Encrypt in users.json"];
    E --> F["src/eac-user.js: writeEacUser() persists locally"];
    F --> G["Outbound Requests Include x-ofm-user Header"];
```
**Diagram: GitHub Star Authorization & Token Handoff**

Sources:
- [worker/auth-github.mjs:1-29]()
- [src/eac-user.js:1-18]()
- [scripts/eac-auth-test.mjs:48-49]()

## Private Storage and Windows DACL Permissions (`src/eac-user.js`)
User authorization state is stored locally under `DSH_HOME/our-free-model/eac-user.json` [src/eac-user.js:25-30](). To satisfy security constraints, files are written atomically via temporary files (`.tmp`) and restricted using `restrictPermissions()` [src/eac-user.js:65-70]() [src/open-external.js:81-89](). 

On Windows platforms, `restrictPermissions()` resolves the current token SID using `whoami /user` (`*<SID>`) to prevent permission corruption vulnerabilities where account names collide with computer names (Issue #738), ensuring the resulting DACL grants full control exclusively to the executing user token [src/open-external.js:63-89]() [docs/verification/2026-11-02-issue-738-icacls-grantee.md:1-51]().

Sources:
- [src/eac-user.js:25-75]()
- [src/open-external.js:63-89]()
- [docs/verification/2026-11-02-issue-738-icacls-grantee.md:1-51]()

---

