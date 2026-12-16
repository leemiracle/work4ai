<!-- source: DeepWiki mcp.deepwiki.com · repo phone-harness/phone-harness · page 5 Phone Harness Cloud · fetched 2026-11-13 -->

# Phone Harness Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup/android.md](setup/android.md)
- [setup/api.md](setup/api.md)
- [setup/cloud.md](setup/cloud.md)
- [setup/ios.md](setup/ios.md)
- [src/phone_harness/cloud.py](src/phone_harness/cloud.py)
- [tests/test_pricing_copy.py](tests/test_pricing_copy.py)

</details>



This page provides a high-level overview of the **Phone Harness Cloud** infrastructure (`src/phone_harness/cloud.py`), which allows agents and developers to provision, allocate, and drive remote cloud-hosted Android emulators and real cloud iPhones without local hardware [setup/cloud.md:3-15](). 

Phone Harness Cloud acts as a bridge between local test runner invocations and remote mobile device infrastructure, handling authentication, persistent session tracking, and execution routing.

For detailed instructions, refer to the child pages:
- [Cloud CLI and Session Lifecycle](#5.1)
- [Authentication and API Keys](#5.2)

---

## Cloud Architecture and Session Routing

The cloud subsystem (`src/phone_harness/cloud.py`) interacts with the central API service (`https://api.phone-harness.com`) [src/phone_harness/cloud.py:66]() to manage sessions. When a cloud session is initiated, the service returns either an `adb` connection endpoint (for Android emulators) or an HTTPS control URL (for cloud iPhones) [src/phone_harness/cloud.py:4-9](). 

The local CLI maintains state in local configuration directories (`auth.json` for credentials and `cloud.json` for active session state) [src/phone_harness/cloud.py:11-14]().

Title: Cloud Session Resolution Flow
```mermaid
graph TD
  A["CLI Command: cloud start"] --> B["src/phone_harness/cloud.py:GET /me"]
  B --> C["Device Catalog: available phones"]
  C --> D["API POST /sessions"]
  D --> E{"Platform Type"}
  E -->|Android| F["adb connect (host:port)"]
  E -->|iPhone| G["HTTPS Control URL (remote.py)"]
  F --> H["State File: cloud.json"]
  G --> H
```
*Sources: [src/phone_harness/cloud.py:4-14](), [setup/cloud.md:31-40]()*

---

## Device Catalog and Billing Models

Phone Harness Cloud hosts two primary device types with distinct operational requirements and billing models [setup/cloud.md:7-15]():

1. **Cloud Android**: Hosted emulators accessed over `adb`. Billed on a per-minute basis (5¢/min) deducted from account credit [setup/cloud.md:12-14](). Requires outbound TCP to the emulator's adb port [setup/cloud.md:13]().
2. **Cloud iPhone**: Real physical iOS devices hosted remotely, driven via an HTTPS control protocol (`remote.py`) [src/phone_harness/cloud.py:7-8]() using a control token [setup/api.md:21-25](). Billed via a flat monthly/annual subscription rather than per-minute usage [setup/cloud.md:14]().

Title: Cloud Billing and Protocol Architecture
```mermaid
graph LR
  subgraph "Client Workspace"
    CL["src/phone_harness/cloud.py"]
    ST["cloud.json"]
    AT["auth.json"]
  end
  subgraph "Cloud Backend"
    API["api.phone-harness.com"]
    CLERK["clerk.phone-harness.com"]
  end
  CL -->|OAuth / Bearer| API
  CLERK -->|Token Issuer| CL
  CL --> ST
  CL --> AT
```
*Sources: [src/phone_harness/cloud.py:11-14](), [src/phone_harness/cloud.py:66-68](), [setup/cloud.md:7-15]()*

---

## Authentication Subsystem

Authentication is handled via two distinct paths depending on the execution context [setup/cloud.md:21-27]():
- **Interactive Login**: Uses an OAuth device authorization grant managed by `_oauth()` and `_form_post()` in `src/phone_harness/cloud.py` [src/phone_harness/cloud.py:148-164](). Tokens are stored securely in `auth.json` with restricted file permissions (`0600`) [src/phone_harness/cloud.py:11-12](), [src/phone_harness/cloud.py:135-146]() and refreshed automatically via `_refresh()` [src/phone_harness/cloud.py:176-187]().
- **CI / Unattended Agents**: Bypasses interactive prompts by utilizing `PHONE_HARNESS_API_KEY` environment variables [src/phone_harness/cloud.py:16-17](), [setup/cloud.md:25-27]().

---

## Child Pages

For granular technical documentation, configuration details, and API references, see the child sections:
- **[Cloud CLI and Session Lifecycle](#5.1)** — Covers session commands (`start`, `stop`, `ls`, `watch`, `use`, `show`), session state files (`cloud.json`), transport distinctions (`adb` vs control links), and error handling (`CloudPhoneError`, `CloudError`).
- **[Authentication and API Keys](#5.2)** — Covers the OAuth device flow, token persistence in `auth.json`, token refreshing mechanisms, and API key provisioning for CI environments.

*Sources: [src/phone_harness/cloud.py:11-60](), [setup/cloud.md:1-48]()*

---

