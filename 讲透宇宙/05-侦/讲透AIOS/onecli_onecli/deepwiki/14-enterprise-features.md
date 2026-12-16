<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 14 Enterprise Features · fetched 2026-11-16 -->

# 14. Enterprise Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap](packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/api/src/licensing/ee-boundary.ts](packages/api/src/licensing/ee-boundary.ts)

</details>



This section provides a high-level overview of the licensed enterprise capabilities in OneCLI, organized under the `ee/` directory. These features are gated behind the OneCLI Enterprise License, which defines clear boundaries between free and commercial editions. Here, we outline the enterprise concepts, the licensing enforcement within the codebase, and how the enterprise capabilities fit into the overall OneCLI platform. For detailed technical deep-dives, this page links to dedicated child pages covering key enterprise sub-domains.

---

## 14.1. Introduction to Enterprise Features and Licensing

OneCLI has a dual licensing model:

- **Apache 2.0 License** for the majority of the codebase, allowing open-source use and self-hosting in production without restrictions.
- **OneCLI Enterprise License** specific to the `ee/` directories which contain features for enterprise customers. These features require a valid enterprise subscription for production usage.

The enterprise licensed code resides exclusively under these subpaths:

- `apps/web/src/ee/`
- `packages/api/src/ee/`
- `apps/gateway/crates/ee/`

Each `ee/` directory contains notices pointing to the `LICENSE-ENTERPRISE` at the repo root, which enumerates the rights and restrictions.

The licensing boundary is strongly enforced in the codebase via automated tests to prevent accidental dependency violations. The rules are:

1. Only enterprise (or hosted) code lives under the licensed roots.
2. Shared code must never import licensed code, except at declared seams.
3. Licensed code can import shared code freely.

Special allowances called **seams** are explicitly declared junctions where selected files in shared code import enterprise modules. These seams are pinned and reviewed manually to carefully control coupling between free and enterprise code.

This architecture ensures that the free/self-hosted edition remains fully open source with no embedded enterprise code, while enabling a clean separation of advanced features available only in the commercial edition.

```mermaid
flowchart TD
  subgraph "Licenses"
    Apache["Apache 2.0 Licensed Code (Free Edition)"]
    Enterprise["Enterprise Licensed Code (ee/)"]
  end
  
  subgraph "Repo Structure"
    WEB_EE["apps/web/src/ee/"]
    API_EE["packages/api/src/ee/"]
    GATEWAY_EE["apps/gateway/crates/ee/"]
  end
  
  Apache -->|Imports allowed| WEB_EE
  Apache -.->|Only at seams| Enterprise
  WEB_EE --> Enterprise
  API_EE --> Enterprise
  GATEWAY_EE --> Enterprise

  classDef enterprise fill:#f9f,stroke:#333,stroke-width:2px
  class Enterprise,WEB_EE,API_EE,GATEWAY_EE enterprise
```

Sources:  
- `packages/api/src/licensing/ee-boundary.ts:1-108`  
- `packages/api/src/licensing/ee-boundary.test.ts:1-130`  
- `LICENSE-ENTERPRISE:1-78`  
- `apps/web/src/ee/LICENSE:1-16`  
- `packages/api/src/ee/LICENSE:1-16`

---

## 14.2. Enterprise Capabilities Overview

The enterprise features add advanced capabilities essential for large organizations:

- **Enterprise Identity & Access Management**: Integration with corporate Identity Providers for SSO, Just-In-Time (JIT) user provisioning, and SCIM token management. They enable group-based workspace access control and session enforcement.

- **Granular Access Control**: Fine-tuned Role-Based Access Control (RBAC) and policies that allow granular permissioning within workspaces and agents, essential for enterprise compliance.

- **Billing & Subscription Management**: Support for Stripe billing and AWS Marketplace subscription flows. This includes routes for marketplace registration and fulfillment, control plane edition gates that restrict feature usage based on subscription, and enforcement of budgets and quotas.

Enterprise capabilities enforce these product distinctions throughout the user experience, API routes, and internal services, seamlessly gating access depending on edition and active subscriptions.

For comprehensive technical details and implementation, these topics are covered in dedicated child pages:

- [SSO, SCIM & Granular Access](#14.1) — Enterprise identity and access controls including SSO, JIT provisioning, SCIM integration, group-based workspace authorization, and session enforcement.
- [Billing & AWS Marketplace](#14.2) — Subscription flows, Stripe and AWS Marketplace integration, marketplace routes, edition gate logic, and enforcement of subscription budgets.

---

## 14.3. Enterprise Licensing Enforcement in the Codebase

The enforcement of the enterprise boundary is implemented as follows:

- The enterprise code is physically located only under the `ee/` directories listed in the `LICENSE-ENTERPRISE` file.
- Shared code **never imports** enterprise code at runtime, except at unique junctions called **seams** which are explicitly declared in the file `packages/api/src/licensing/ee-boundary.ts`.
- These seams are pinned to an exact count and reason, so any addition or removal triggers strict review.
- A suite of tests in `packages/api/src/licensing/ee-boundary.test.ts` runs on every push to ensure no new imports violate the license boundary rules.
- Dynamic `import()` or `next/dynamic` calls to enterprise code are also enumerated and pinned to controlled dynamic seam declarations.
- Mirrors of enterprise logic into free code (rare cases) must include explicit license notices linking back to the enterprise terms.

This architecture prevents accidental leakage of commercial code into the open-source free edition and enables precise gating of enterprise functionality.

```mermaid
graph LR
  API_AppTS["packages/api/src/app.ts"]
  WEB_AppRoutes["apps/web/src/app/** files"]
  API_ServerSrc["apps/api-server/src/**"]
  GATEWAY_Main["apps/gateway/crates/onecli-gateway/**"]
  GATEWAY_Proxy["apps/gateway/crates/proxy/**"]
  GATEWAY_Policy["apps/gateway/crates/policy-engine/**"]
  GATEWAY_Server["apps/gateway/crates/server/**"]

  API_AppTS -->|Mounts licensed org routes| "packages/api/src/ee/org_routes.rs"
  WEB_AppRoutes -->|Re-export licensed pages| "apps/web/src/ee/*"
  API_ServerSrc -->|Mounts SCIM app, billing jobs| "packages/api/src/ee/billing/*"
  GATEWAY_Main -->|Wires licensed backend| "apps/gateway/crates/ee/*"
  GATEWAY_Proxy -->|Calls licensed features| "apps/gateway/crates/ee/*"
  GATEWAY_Policy -->|Reads licensed policy scopes| "apps/gateway/crates/ee/*"
  GATEWAY_Server -->|Mounts org-scoped routes| "apps/gateway/crates/ee/org_routes.rs"
```

Sources:  
- `packages/api/src/licensing/ee-boundary.ts:49-108`  
- `packages/api/src/licensing/ee-boundary.test.ts:67-130`  

---

## 14.4. How Enterprise Features Integrate into the Platform

The enterprise features integrate deeply into the key platform components:

- **API Control Plane**  
  Enterprise routes under `packages/api/src/ee` provide extended APIs for SSO connections, SCIM tokens, subscription management, billing info, and policy enforcement. These are mounted conditionally by the API server.

- **Web Dashboard**  
  The web UI under `apps/web/src/ee` includes pages and components gated by license and subscription status. It supports enterprise admin functions such as org-level SSO setup, group management, billing overview, quota warnings, and workspace granular access.

- **Gateway**  
  The Rust gateway injects enterprise-aware logic during request processing, including granular access enforcement, budget tracking, and filtering based on subscription. This code lives inside the `ee` crate (`apps/gateway/crates/ee`).

- **Billing System**  
  Billing integrates tightly with subscription status and edition gating, optionally tied to AWS Marketplace registration and Stripe billing flows. Quotas and budgets are enforced at the gateway and control plane layers.

These components work together to provide a unified enterprise experience where SSO, access policies, subscription gating, and compliance monitoring occur transparently to the end user.

```mermaid
flowchart LR
  subgraph Platform Components
    Web[Web Dashboard<br/>`apps/web/src/ee`]
    API[API Control Plane<br/>`packages/api/src/ee`]
    GW[Gateway (Rust)<br/>`apps/gateway/crates/ee`]
    Billing[Billing Module<br/>Integrated in API & Web]
  end

  Web -- Uses APIs for enterprise data --> API
  API -- Applies edition gates and policies --> GW
  Billing -- Tracks & enforces subscription --> API & GW
  GW -- Enforces granular access & budget --> (Outbounds via Proxy)

  classDef enterprise fill:#f9f,stroke:#333,stroke-width:2px
  class Web,API,GW,Billing enterprise
```

Sources:  
- `README.md:26-129`  
- `packages/api/src/licensing/ee-boundary.ts:59-108`  
- `packages/api/src/ee/LICENSE:1-16`  
- `apps/web/src/ee/LICENSE:1-16`

---

## 14.5. Summary and Child Pages

The OneCLI enterprise features provide critical capabilities for organizations requiring enterprise-grade identity integration, fine-grained access control, and subscription management. They are cleanly separated into `ee/` folders protected by the OneCLI Enterprise License and enforced by robust automation in the code.

The key subdomains within enterprise features are covered in these child pages, which contain the detailed technical and usage documentation:

- **[SSO, SCIM & Granular Access](#14.1)**  
  Covers identity provider integrations (SSO, JIT provisioning), SCIM token management, group-based workspace access controls, and enforcement of session policies.

- **[Billing & AWS Marketplace](#14.2)**  
  Details the billing workflows with Stripe and AWS Marketplace, edition gating in API routes, marketplace registration and fulfillment, and budget enforcement mechanisms.

For those maintaining or extending OneCLI, these pages provide the implementation specifics and usage instructions to leverage enterprise features effectively.

---

# References and Further Reading

- OneCLI Enterprise License Terms: `LICENSE-ENTERPRISE`  
- Enterprise licensing boundary enforcement: `packages/api/src/licensing/ee-boundary.ts`  
- Boundary enforcement tests: `packages/api/src/licensing/ee-boundary.test.ts`  
- Enterprise code notices in `ee/` folders:  
  - `apps/web/src/ee/LICENSE`  
  - `packages/api/src/ee/LICENSE`  
- Official repository README: `README.md` (lines 1-130)  

---

*End of "Enterprise Features" section.*

---

