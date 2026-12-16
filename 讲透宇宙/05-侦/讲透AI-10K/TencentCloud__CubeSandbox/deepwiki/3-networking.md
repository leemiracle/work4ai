<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · page 3 Networking · fetched 2026-11-19 -->

# Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeNet/cubevs/cubevs.go](CubeNet/cubevs/cubevs.go)
- [CubeNet/cubevs/direct_neigh_scanner.go](CubeNet/cubevs/direct_neigh_scanner.go)
- [CubeNet/cubevs/direct_neigh_scanner_test.go](CubeNet/cubevs/direct_neigh_scanner_test.go)
- [CubeNet/cubevs/dns_reaper.go](CubeNet/cubevs/dns_reaper.go)
- [CubeNet/cubevs/egress_policy_test.go](CubeNet/cubevs/egress_policy_test.go)
- [CubeNet/cubevs/miscs.go](CubeNet/cubevs/miscs.go)
- [CubeNet/cubevs/reaper.go](CubeNet/cubevs/reaper.go)
- [CubeNet/src/cubevs.h](CubeNet/src/cubevs.h)
- [CubeNet/src/egress_policy_test.bpf.c](CubeNet/src/egress_policy_test.bpf.c)
- [CubeNet/src/map.h](CubeNet/src/map.h)
- [CubeNet/src/mvmtap.bpf.c](CubeNet/src/mvmtap.bpf.c)
- [CubeNet/src/nodenic.bpf.c](CubeNet/src/nodenic.bpf.c)
- [CubeNet/src/session.h](CubeNet/src/session.h)
- [Cubelet/network/runtime/controller.go](Cubelet/network/runtime/controller.go)
- [docs/architecture/network.md](docs/architecture/network.md)
- [docs/zh/architecture/network.md](docs/zh/architecture/network.md)

</details>



CubeSandbox implements a high-performance, isolated networking stack designed to support sub-100ms boot times for MicroVMs while providing granular, per-sandbox security policies. The networking architecture spans from external request routing via a reverse proxy (“CubeProxy”) to a high-efficiency kernel-level eBPF data plane (“CubeVS”) that handles sandbox network virtualization and NAT. On each compute node, a node-local runtime (historically named `network-agent`) manages virtual network interface lifecycle and configuration, while a transparent L7 egress proxy (“CubeEgress”) enforces outbound security rules.

This page provides a high-level overview of CubeSandbox’s networking stack components, their roles, and their interactions. For detailed technical deep dives, follow the links to respective child pages.

---

## Networking Stack Components Overview

```mermaid
graph TD
    %% External Ingress
    Client["External Client"]
    CubeProxy["CubeProxy\n(Nginx + Lua)"]

    %% Host / Node Networking
    NetworkAgent["Node Network Runtime\n(Go network-agent)"]
    CubeVS["CubeVS eBPF dataplane\n(mvmtap.bpf.c, nodenic.bpf.c, localgw.bpf.c)"]
    CubeEgress["CubeEgress L7 Proxy\n(OpenResty/Lua)"]

    %% Kernel and Device
    TAPDevice["Sandbox TAP Device\n(virtual NIC)"]
    HostNIC["Host Physical NIC"]
    SandboxGuest["MicroVM Sandbox\n(guest eth0 with IP 169.254.68.6)"]

    %% Connections
    Client --> |"HTTP/TLS Host: <port>-<sandboxID>.<domain>"| CubeProxy
    CubeProxy --> |"Route to TAP device IP/Port"| TAPDevice
    TAPDevice --> |"TC ingress: from_cube<br/>(mvmtap.bpf.c)"| CubeVS
    CubeVS --> |"Outbound: SNAT + Policy"| HostNIC
    HostNIC --> |"External Network"| Client

    HostNIC --> |"TC ingress: from_world<br/>(nodenic.bpf.c)"| CubeVS
    CubeVS --> |"Reverse NAT + Port Mapping"| TAPDevice

    CubeEgress --> |"Traffic via cube-dev"| CubeVS
    CubeVS --> |"Redirect to sandbox TAP"| TAPDevice

    NetworkAgent --> |"Manage TAPs, BPF Maps & Policies"| CubeVS
    NetworkAgent --> |"Manage TAP devices and host routes"| TAPDevice
```
This diagram maps key natural-language components to the corresponding code artifacts and subsystems.

Sources: [docs/architecture/network.md:1-115](), [docs/zh/architecture/network.md:1-198](), [CubeNet/cubevs/cubevs.go:1-197](), [Cubelet/network/runtime/controller.go:1-195]().

---

## 3.1 CubeVS — eBPF Network Virtualization

CubeVS (also called CubeNet) is the kernel-space, high-performance network virtualization data plane of CubeSandbox. It replaces traditional Linux bridges and iptables NAT with a trio of tightly integrated eBPF programs attached by TC filters on critical kernel network paths:

- **`from_cube` (mvmtap.bpf.c)**: Handles packets from sandbox TAP devices going out to the host or external network. Performs per-sandbox policy enforcement, session creation/tracking, DNS inspection for domain-based policies, SNAT, and ARP proxying.

- **`from_world` (nodenic.bpf.c)**: Processes incoming packets from the external network at the host NIC. Performs reverse NAT on reply packets and DNAT/port-mapping for inbound access to sandbox services.

- **`from_envoy` (localgw.bpf.c)**: Handles packets originating on the host toward sandboxes via the `cube-dev` virtual interface. Supports redirecting proxy-generated replies back into sandboxes and host probes for liveness/readiness.

The CubeVS Go package (`cubevs/`) manages lifecycle concerns, including BPF program loading and pinning, TAP device registration with metadata and network policies (CIDR rules and domain whitelists), SNAT IP pool configuration, port mapping tables, and session/DNS DNS reapers to clean expired entries.

CubeVS maintains multiple shared pinned BPF maps for device registration (`mvmip_to_ifindex`), NAT session tracking (`egress_sessions`, `ingress_sessions`), SNAT IP pools (`snat_iplist`), port mappings, CIDR allow/deny policies (`allow_out_v2`, `deny_out`), and DNS domain-based rules (`dns_allow`, `dns_query_track`).

The eBPF dataplane enforces strict per-sandbox network isolation at L2/L3/L4 layer, supports scalable NAT with collision-resistant port allocation, and integrates with CubeEgress for L7 policy-redirection.

For complete technical details on program logic, maps, session tracking, and lifecycle, see the child page: [CubeVS — eBPF Network Virtualization](#3.1).

---

## 3.2 Node Network Runtime (`network-agent`)

The node network runtime — historically named `network-agent` — is a Go service running on every compute node. It manages the state and lifecycle of sandbox TAP devices, configures network namespaces, and acts as the controller coordinating the kernel BPF dataplane with sandbox network setup.

Responsibilities include:

- **TAP Device Management**: Allocates TAP devices to sandboxes, sets their IP addresses, and attaches CubeVS TC filters. Implements a TAP pool for pre-warming devices to minimize sandbox startup latency.

- **BPF Maps and Policies**: Registers TAP metadata and per-sandbox CIDR/domain policies with the CubeVS eBPF maps, using APIs in `cubevs` Go package.

- **Host Network Configuration**: Manages host-side devices such as `cube-dev` and `cube-router`, sets up routes and firewall rules needed for sandbox connectivity.

- **Port Mapping and Proxying**: Sets up and updates static host-to-guest port mapping entries in the BPF maps, enabling inbound access.

- **State Persistence & Recovery**: Persists sandbox network state and recovers TAP assignments on node restarts or upgrades.

High-level sequence of lifecycle interactions when provisioning sandbox network:

```mermaid
sequenceDiagram
    Cubelet->>NetworkAgent: EnsureNetwork(SandboxID, PortMappings)
    NetworkAgent->>TAP: Create or Acquire TAP Device (netlink calls)
    NetworkAgent->>CubeVS: AttachFilter(TAP Ifindex)
    NetworkAgent->>CubeVS: AddPortMapping(...)
    NetworkAgent-->>Cubelet: Return Sandbox Network Config (IP, TAP Name)
```

For detailed operational flows, TAP lifecycle, port mapping, and recovery logic, see: [Node Network Runtime](#3.2).

---

## 3.3 CubeProxy — Reverse Proxy & TLS

CubeProxy is the ingress front door to CubeSandbox sandboxes, implemented using Nginx with Lua scripting. It routes inbound HTTP(s) requests to the correct sandbox backend based on the Host header format `<port>-<sandbox_id>.<domain>`.

Key features:

- **Dynamic Request Routing**: Parses sandbox identifiers from hostnames and uses Redis-backed cache to map requests to sandbox backend services.

- **Path Rewriting & gRPC Ingress**: Supports URL rewriting and ingress of gRPC requests to sandboxes.

- **TLS Termination**: Leverages mkcert for automated TLS certificate generation and handles HTTPS configuration.

- **Admin & Stats**: Includes administrative handlers for proxy state and statistics.

- **Containerized Deployment**: Packaged as Docker images for flexible deployment.

This component is essential for SDK clients and developer workflows, enabling secure and scalable traffic routing to ephemeral sandboxes.

For complete module and configuration details, see: [CubeProxy — Reverse Proxy & TLS](#3.3).

---

## 3.4 CubeEgress — L7 Egress Policy Engine

CubeEgress is an outbound L7 proxy layer that runs per-sandbox on the host. It is built on OpenResty and Lua, providing transparent outbound traffic control beyond L3/L4.

Features include:

- **Domain-Level Policy Enforcement**: Applies allow/deny rules at the DNS/domain level, including domain-based L7 filtering.

- **Credential Injection**: Securely injects API keys or tokens into outbound requests, keeping credentials off the sandbox memory and logs.

- **Audit & Logging**: Records detailed logs of outbound flows for compliance and debugging.

- **Certificate Signing & CA Baking**: Supports automated issuance of certificates for TLS interception and integrates CA certs baked into templates.

- **Per-Sandbox Isolation**: Policies are scoped per sandbox and coupled with the CubeVS data plane eBPF marks for selective traffic redirect to the proxy.

For architecture, API, policy model, and certificate management, see: [CubeEgress — L7 Egress Policy Engine](#3.4).

---

## Component Interaction Reference

| Feature                   | Component           | Responsibility                                    | Code Entities                                                                 |
|---------------------------|---------------------|--------------------------------------------------|-------------------------------------------------------------------------------|
| Ingress Routing           | CubeProxy           | Routes external HTTP/TLS requests to sandboxes  | `CubeProxy` (Nginx+Lua)                                                       |
| TAP & BPF Lifecycle       | Node Network Runtime | Manages TAP devices, BPF map state, policies    | `network-agent` Go service, `cubevs` Go package, TAP netlink setup            |
| Kernel Packet Processing  | CubeVS eBPF programs| Network virtualization, SNAT/DNAT, policy       | `mvmtap.bpf.c`, `nodenic.bpf.c`, `localgw.bpf.c`                             |
| Session Management        | CubeVS + runtime    | Stateful NAT session tracking and reaping        | BPF maps: `egress_sessions`, `ingress_sessions`; reaper goroutine (`cubevs/reaper.go`) |
| L7 Egress Security Proxy  | CubeEgress          | Outbound domain filtering & credential injection | OpenResty + Lua scripts                                                        |
| Host Network Infrastructure| systemnet + Go runtime | Manages cube-dev virtual devices, routes        | `systemnet.CubeDev`, `CubeRouter`, Go `NetworkController`                     |

---

## Summary

CubeSandbox’s networking stack tightly integrates:

- Kernel-level eBPF programs for per-sandbox network isolation, NAT, and basic L3/L4 policy enforcement with minimal overhead.
- Node-local Go runtime for TAP interface lifecycle and BPF map management, enabling rapid sandbox network provisioning and recovery.
- Ingress proxy `CubeProxy` for dynamic HTTP routing and secure TLS termination.
- Outbound Layer 7 proxy `CubeEgress` for domain-level policy enforcement, auditing, and credential management.

Together, they provide a scalable, secure, and performant multi-tenant networking foundation aligned with CubeSandbox’s goals of fast startup and strong isolation.

---

## Child Pages

- [CubeVS — eBPF Network Virtualization](#3.1) — Technical deep dive into CubeVS eBPF programs, maps, policies, SNAT/DNAT, and TAP device lifecycle.
- [Node Network Runtime](#3.2) — Details on the node-local network runtime's TAP device management, network state persistence, and system network integration.
- [CubeProxy — Reverse Proxy & TLS](#3.3) — In-depth coverage of CubeProxy’s routing, TLS termination, and integration with Redis and Docker.
- [CubeEgress — L7 Egress Policy Engine](#3.4) — Exploration of CubeEgress L7 proxy policies, API, certificate handling, and sandbox-specific egress control.

---

Sources:  
- [docs/architecture/network.md:1-115]()  
- [docs/zh/architecture/network.md:1-198]()  
- [CubeNet/src/mvmtap.bpf.c:1-205]()  
- [CubeNet/src/nodenic.bpf.c:1-204]()  
- [CubeNet/cubevs/cubevs.go:1-197]()  
- [CubeNet/cubevs/miscs.go:1-186]()  
- [CubeNet/cubevs/reaper.go:1-264]()  
- [CubeNet/cubevs/egress_policy_test.go:1-216]()  
- [Cubelet/network/runtime/controller.go:1-195]()

---

