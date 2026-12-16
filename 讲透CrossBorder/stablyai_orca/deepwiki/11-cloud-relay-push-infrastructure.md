<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 11 Cloud Relay & Push Infrastructure · fetched 2026-11-17 -->

# Cloud Relay & Push Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloud/apps/relay/src/app.ts](cloud/apps/relay/src/app.ts)
- [cloud/apps/relay/src/cell/control-flags/relay-control-flag-channel.ts](cloud/apps/relay/src/cell/control-flags/relay-control-flag-channel.ts)
- [cloud/apps/relay/src/config.ts](cloud/apps/relay/src/config.ts)
- [cloud/apps/relay/src/database/database.ts](cloud/apps/relay/src/database/database.ts)
- [cloud/apps/relay/src/edge-admin-client.ts](cloud/apps/relay/src/edge-admin-client.ts)
- [cloud/apps/relay/src/edge-relay-cohort.ts](cloud/apps/relay/src/edge-relay-cohort.ts)
- [cloud/apps/relay/src/edge-relay-control.ts](cloud/apps/relay/src/edge-relay-control.ts)
- [cloud/apps/relay/src/edge-relay-evacuation.ts](cloud/apps/relay/src/edge-relay-evacuation.ts)
- [cloud/apps/relay/src/edge-relay-fence.ts](cloud/apps/relay/src/edge-relay-fence.ts)
- [cloud/apps/relay/src/edge-relay-phase2.test.ts](cloud/apps/relay/src/edge-relay-phase2.test.ts)
- [cloud/apps/relay/src/edge-relay-postgres.test.ts](cloud/apps/relay/src/edge-relay-postgres.test.ts)
- [cloud/apps/relay/src/edge-relay.test.ts](cloud/apps/relay/src/edge-relay.test.ts)
- [cloud/apps/relay/src/edge-relay.ts](cloud/apps/relay/src/edge-relay.ts)
- [cloud/apps/relay/src/relay-server.ts](cloud/apps/relay/src/relay-server.ts)

</details>



This page provides a high-level overview of the cloud-based components within the Orca ecosystem, specifically focusing on the `cloud/` pnpm workspace. This workspace encompasses the Relay service [cloud/apps/relay/src/relay-server.ts:133-141](), which facilitates WebSocket session splicing between mobile and desktop clients, the Push Gateway for delivering notifications, shared wire contracts that define communication protocols, operational tooling, and the underlying Terraform infrastructure.

The cloud infrastructure is critical for enabling seamless interaction between Orca's desktop and mobile applications, as well as for delivering timely notifications. Each major component is designed for scalability, security, and reliability.

## Cloud Workspace Structure

The `cloud/` pnpm workspace is a monorepo containing several applications and packages that form the backbone of Orca's cloud services, including the core relay service [cloud/apps/relay/src/relay-server.ts:133-141]() (`cloud/apps/relay`), the edge assignment and routing system [cloud/apps/relay/src/edge-relay.ts:50-57]() (`cloud/apps/relay`), and control infrastructure [cloud/apps/relay/src/edge-relay-control.ts:81-105]().

Diagram: Orca Cloud Workspace Architecture
```mermaid
graph TD
    A["cloud/package.json"] --> B["cloud/apps/relay"]
    A --> C["cloud/apps/push"]
    A --> D["cloud/apps/relay-fence-broker"]
    A --> E["cloud/apps/relay-ops"]
    A --> F["cloud/packages/relay-contract"]
    A --> G["cloud/packages/push-contract"]
    A --> H["cloud/dev/scripts"]
    A --> I["Terraform Infrastructure"]
```
Sources:
- [cloud/apps/relay/src/relay-server.ts:133-141]()
- [cloud/apps/relay/src/edge-relay.ts:50-57]()
- [cloud/apps/relay/src/edge-relay-control.ts:81-105]()

## Relay Service & Wire Contract

The Relay service is a core component responsible for splicing WebSocket sessions between Orca's mobile companion app and the desktop application. It acts as an intermediary, enabling real-time communication and data exchange. The Relay operates with distinct roles, such as director and cell, managing connections and traffic efficiently using SQLite or PostgreSQL persistence layers [cloud/apps/relay/src/config.ts:39-60](). It handles pairing and splice state machines, admission budgets to control resource usage, and defines specific close codes. Communication between clients and the Relay is governed by shared wire contracts. The system also supports advanced routing features like the relay edge and edge control flags [cloud/apps/relay/src/edge-relay-control.ts:16-28]().

For a detailed explanation of the Relay's architecture, its roles, state machines, edge control, and the wire contract, see [Relay Service & Wire Contract](#11.1).

Sources:
- [cloud/apps/relay/src/relay-server.ts:133-141]()
- [cloud/apps/relay/src/config.ts:39-60]()
- [cloud/apps/relay/src/edge-relay-control.ts:16-28]()

## Push Gateway

The Push Gateway, implemented in `cloud/apps/push`, is responsible for delivering notifications to mobile devices. It integrates with platform-specific push notification services like Apple Push Notification service (APNs) and Firebase Cloud Messaging (FCM). Security is paramount, with host authentication handled via X25519 cryptography. The gateway manages push token registration, enforces quotas to prevent abuse, and ensures the persistence of notification events. The communication protocol and data structures for push notifications are defined in `packages/push-contract`.

For more information on push token registration, authentication, and delivery mechanisms, see [Push Gateway](#11.2).

Sources:
- [cloud/apps/relay/src/app.ts:111-150]()

## Relay Ops, Fence Broker & Infrastructure

This section covers the operational aspects of the Relay service, including monitoring, incident response, and infrastructure management. The `relay-ops` console provides tools for incident monitoring and pre-flight checks. The `relay-fence-broker` manages mutation leases and implements an IAM model for secure operations. The entire cloud infrastructure is defined and managed using Terraform, ensuring consistent and reproducible deployments. Development scripts in `cloud/dev/scripts` and the `cloud-verify` CI workflow are used for testing and validating cloud deployments.

For an in-depth look at the operational tools, the fence broker's role, and the Terraform infrastructure, see [Relay Edge, Ops & Infrastructure](#11.3).

Sources:
- [cloud/apps/relay/src/edge-relay-evacuation.ts:32-50]()

## Cloud Infrastructure Overview

The cloud infrastructure for Orca is managed through Terraform, ensuring that all resources are provisioned and configured consistently. This includes compute instances for the Relay and Push Gateway, networking components, databases, and monitoring services. The configuration is parsed through robust validation schemas [cloud/apps/relay/src/config.ts:39-160]() supporting distributed operations across multiple regions and edge routing policies [cloud/apps/relay/src/edge-relay-cohort.ts:10-28]().

Diagram: Cloud Infrastructure and Relay Subsystems
```mermaid
graph TD
    TF["TerraformConfiguration"] --> CI["ComputeInstances"]
    TF --> NET["NetworkingAndLoadBalancers"]
    TF --> DB["PostgreSQLDatabases"]
    
    subgraph "RelayService"
        RS["createRelayServer"]
        APP["createRelayApp"]
        EDGE["EdgeAssignments"]
        CTRL["startEdgeControl"]
    end

    CI --> RS
    RS --> APP
    APP --> EDGE
    CTRL --> EDGE
```
Sources:
- [cloud/apps/relay/src/config.ts:39-160]()
- [cloud/apps/relay/src/edge-relay-cohort.ts:10-28]()
- [cloud/apps/relay/src/relay-server.ts:133-141]()
- [cloud/apps/relay/src/edge-relay.ts:50-57]()
- [cloud/apps/relay/src/edge-relay-control.ts:81-105]()

---

