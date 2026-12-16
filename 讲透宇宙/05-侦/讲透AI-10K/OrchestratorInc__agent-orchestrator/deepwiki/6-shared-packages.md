<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · page 6 Shared Packages · fetched 2026-11-19 -->

# 6. Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/renderer/components/SessionsBoardAdapters.tsx](frontend/src/renderer/components/SessionsBoardAdapters.tsx)
- [package.json](package.json)
- [packages/product-ui/src/SessionsBoardView.test.tsx](packages/product-ui/src/SessionsBoardView.test.tsx)
- [packages/product-ui/src/SessionsBoardView.tsx](packages/product-ui/src/SessionsBoardView.tsx)

</details>



This section provides a high-level overview of the primary shared packages within the Orchestrator.inc monorepo. These packages offer reusable components and utilities that are leveraged across the desktop Electron app, backend systems, mobile companion app, and cloud integrations. This page introduces the purpose and relationships of four key shared packages:

- `product-ui`
- `cloud-client`
- `mobile`
- `ao` binary wrappers

For detailed information and implementation specifics, please refer to the child pages linked at the end of each package overview.

---

## 6.1 product-ui: Design Components for Desktop Renderer

The `product-ui` package supplies a comprehensive set of presentational React components and UI utilities designed to be shared primarily by the desktop renderer application. It focuses on the Orchestrator's core user interface constructs such as session boards, session inspectors, project views, icons, and models used throughout the UI.

### Key Characteristics
- Implements React components like `SessionsBoardGridView`, which arranges sessions into Kanban-style lanes with advanced sorting and status presentations.
- Provides iconography and presentation utilities related to session lifecycle, status visualization, and user avatars.
- Exports types like `BoardSessionPresentation` to structure the session data shaping UI elements.
- Supports animations and interactive components using packages like `motion/react`.
- Acts as a foundational design layer enabling consistent UI presentation across desktop views.

The package is designed with composability and flexibility, allowing adaptors to transform backend or workspace session data into UI-ready presentation formats (`toBoardSessionPresentation` in frontend code). This separation maintains a clean boundary between data and visuals.

For in-depth coverage of design components and usage patterns, see child page **6.1 product-ui Design Components**.

```mermaid
%% Diagram: product-ui Components and Related Entities
graph TD
  PUI[product-ui Package]
  SBV[SessionsBoardGridView Component]
  BSP[BoardSessionPresentation Type]
  Icons[Icon Components]
  Utils[UI Utilities (e.g. session-presentation)]
  Adaptors[Session Data Adaptor (frontend/src/renderer/components/SessionsBoardAdapters.tsx)]
  
  PUI --> SBV
  PUI --> BSP
  PUI --> Icons
  PUI --> Utils
  Adaptors -- transforms --> BSP
  SBV -- renders --> BSP
  SBV -- uses --> Icons
  SBV -- utilizes --> Utils
```

Sources:  
- `packages/product-ui/src/SessionsBoardView.tsx` [1-212]()  
- `frontend/src/renderer/components/SessionsBoardAdapters.tsx` [1-204]()  

---

## 6.2 cloud-client: Client for Cloud Control Plane Integration

The `cloud-client` package is a shared client library designed to interface with the optional Orchestrator.inc cloud control plane service. It provides generated API clients, types, and helpers that allow the desktop and other clients to authenticate, manage sessions, credentials, and interact with remote cloud resources and workers.

Key purposes include:
- Handling OpenAPI-generated TypeScript client code for the cloud backend HTTP APIs.
- Facilitating session synchronization and cloud credential usage transparently within the UI.
- Supporting integration workflows that depend on cloud-hosted control planes, including authentication (e.g., WorkOS), project orchestration, and remote worker coordination.

This package plays a critical role in bridging the standalone desktop app with the remote cloud environment when the control plane is active.

For detailed technical specifics, refer to child page **7.2 Cloud Client & Desktop Integration** (not repeated here to keep focus on shared packages overview).

Sources:  
- `package.json` scripts mention `cloud-client` handling codegen, type checks, tests, and builds [1-23]()

---

## 6.3 mobile: Mobile Companion Application

The `mobile` package provides the Expo React Native application targeting mobile platforms. It acts as an adjunct companion to the desktop and daemon, enabling operations such as:

- Pairing with the local LAN daemon listener for live session updates.
- Providing UI screens for boards, chat, terminal sessions, and settings.
- Handling telemetry and configuration remotely from mobile devices.
  
This package is critical for users who require access and control of Orchestrator.inc functionality on-the-go, maintaining session continuity and terminal access from mobile UI components.

It leverages React Native and shares certain UI concepts with `product-ui` but tailors components and UX patterns optimized for mobile devices.

For implementation details and UX flow, see child page **6.2 Mobile Companion App**.

Sources:  
- Overall repo layout and child page pointer (no explicit source for mobile package code given here, but implied by TOC and structure).

---

## 6.4 ao: Binary Wrappers and CLI Utilities

The `ao` binaries represent the command-line interface and daemon wrapper tooling that interface with the backend Go daemon, manage lifecycle commands, and provide local CLI operations. These include:

- Cobra CLI commands implementing `start`, `stop`, `status`, session management, project workflows, review processes, browser automation, and other utility commands.
- Test suites for containerized environments ensuring operational correctness.
- Integration with backend HTTP APIs and local environment signals.

This package is essential for users and developers needing direct programmatic and shell access to orchestrator functions beyond GUI interactions.

While tightly coupled with backend daemon components, the CLI workflows are exposed through this shared package as command entry points and helpers.

Sources:  
- Mentioned in the main repo README and `package.json` scripts  
- Referenced in backend CLI section of the ToC  
- CLI implementation details are covered in section 2.8 and not detailed here explicitly.

---

## Relationships and Integration between Shared Packages

The four shared packages maintain clear roles but are tightly integrated to form a cohesive full-stack solution.

```mermaid
%% Diagram: Shared Packages Integration in Orchestrator.inc
graph LR
  DesktopApp[Electron Desktop App]
  ProductUI[product-ui]
  BackendDaemon[Go Backend Daemon]
  AOCLI[ao CLI & Binary Wrappers]
  CloudClient[cloud-client]
  CloudControlPlane[AO Cloud Control Plane]
  MobileApp[mobile Expo App]

  DesktopApp --> ProductUI
  DesktopApp --> CloudClient
  DesktopApp --> BackendDaemon
  BackendDaemon --> AOCLI
  AOCLI --> BackendDaemon
  DesktopApp --> AOCLI
  DesktopApp <-- LocalLAN --> MobileApp
  MobileApp --> BackendDaemon
  DesktopApp <--> CloudControlPlane
  CloudClient --> CloudControlPlane
```

- `product-ui` is the foundational React component library fed by session and project data surfaced from the backend or via cloud.
- The `cloud-client` empowers cloud interaction functionalities in the desktop and possibly mobile apps.
- The `ao` CLI bridges terminal and developer-oriented workflows with the daemon.
- The `mobile` app provides remote access and controls, bridging to backend daemon over local network or cloud.

This layout ensures modularity and separation of concerns while enabling fluid interoperation across desktop, server, and mobile environments.

---

## Summary

- **product-ui:** A design system and component library shared primarily by desktop renderer UI for session boards, inspectors, and core visual elements.
- **cloud-client:** The TypeScript client to interact with the optional cloud control plane for remote orchestration and credential management.
- **mobile:** A React Native Expo app providing a mobile companion experience integrating with the local daemon or cloud backends.
- **ao:** CLI commands and binary wrappers managing daemon lifecycle, session orchestration, and local development tasks.

For detailed technical documentation, implementations, and API references, consult the specific child pages:

- [product-ui Design Components](#6.1)  
- [Mobile Companion App](#6.2)

--- 

Sources:  
- `packages/product-ui/src/SessionsBoardView.tsx` [1-212]()  
- `frontend/src/renderer/components/SessionsBoardAdapters.tsx` [1-204]()  
- `package.json` [1-23]()

---

