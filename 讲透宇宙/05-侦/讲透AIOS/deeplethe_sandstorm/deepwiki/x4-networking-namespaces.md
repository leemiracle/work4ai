<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · extra page Networking & Namespaces · fetched 2026-11-16 -->

# Networking & Namespaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/sandstorm-core/src/node/net.rs](crates/sandstorm-core/src/node/net.rs)
- [rootfs-init/tests/test_agent_env.py](rootfs-init/tests/test_agent_env.py)
- [scripts/build-guest-kernel.sh](scripts/build-guest-kernel.sh)
- [scripts/build-rootfs.sh](scripts/build-rootfs.sh)
- [scripts/host-tap.sh](scripts/host-tap.sh)
- [scripts/install-guest-kernel.sh](scripts/install-guest-kernel.sh)
- [scripts/netns-setup.sh](scripts/netns-setup.sh)
- [scripts/netns-teardown.sh](scripts/netns-teardown.sh)
- [scripts/tests/build-rootfs-cleanup-static.sh](scripts/tests/build-rootfs-cleanup-static.sh)

</details>



## Purpose and Scope
This page details the networking architecture and implementation for Sandstorm sandboxes, covering per-sandbox network namespaces, isolated `/30` IP subnets, veth pair management in `crates/sandstorm-core/src/node/net.rs`, and shell-based provisioning and teardown automation via `scripts/netns-setup.sh`, `scripts/netns-teardown.sh`, and `scripts/host-tap.sh`.

---

## 1. Sandbox Network Isolation Architecture

Sandboxes previously shared the host's network namespace (`--network=host`), allowing guest code to connect directly to the master API, host SSH daemon, and sibling sandboxes [crates/sandstorm-core/src/node/net.rs:1-7](). Sandstorm now allocates a dedicated network namespace and a distinct address per sandbox, restricting reachability exclusively to the node agent [crates/sandstorm-core/src/node/net.rs:5-8]().

Instead of sharing a single bridge network (which would require complex layer-2 port isolation rules), Sandstorm provisions a dedicated `/30` subnet per sandbox [crates/sandstorm-core/src/node/net.rs:15-18](). With no shared layer-2 segment, sandboxes are completely isolated from one another [crates/sandstorm-core/src/node/net.rs:16-18](). Explicit firewall rules govern forwarding without relying on the global `ip_forward` sysctl state, which may be modified by external container engines like Docker [crates/sandstorm-core/src/node/net.rs:20-25]().

Sources:
- `crates/sandstorm-core/src/node/net.rs`

---

## 2. Rust Implementation (`node/net.rs`)

Network configuration, subnet carving, interface tagging, and namespace setup are implemented in Rust within `crates/sandstorm-core/src/node/net.rs`.

### Address Plan and Configuration

The `NetConfig` struct manages the global IP address allocation block for a node, defaulting to the `10.86.0.0/16` subnet which supports up to 16,384 sandboxes [crates/sandstorm-core/src/node/net.rs:31-47]().

```rust
pub struct NetConfig {
    pub base: Ipv4Addr,
    pub prefix: u8,
}
```
*Definition location: [crates/sandstorm-core/src/node/net.rs:31-38]()*

The master reserves a specific slot for the node's seed sandbox (from which warm template images are generated) using `NetConfig::reserved_index()` [crates/sandstorm-core/src/node/net.rs:85-90]().

### Interface Tagging and Naming (`if_tag`)

Both ends of a veth pair (`sst<tag>h` and `sst<tag>s`) must be created within the host's network namespace before one end is migrated into the sandbox namespace [crates/sandstorm-core/src/node/net.rs:51-55](). Because interface names must be globally unique across the host, `if_tag()` computes a SHA-256 hash of the sandbox ID and truncates it to 10 hex characters [crates/sandstorm-core/src/node/net.rs:61-64](). This ensures the resulting interface name stays well within the kernel's `IFNAMSIZ` 15-character limit (`sst` + 10 chars + `h`/`s` = 14 bytes) [crates/sandstorm-core/src/node/net.rs:60-64]().

```rust
fn if_tag(id: &str) -> String {
    use sha2::{Digest, Sha256};
    hex::encode(Sha256::digest(id.as_bytes()))[..10].to_string()
}
```
*Definition location: [crates/sandstorm-core/src/node/net.rs:61-64]()*

### Slot Allocation and Setup (`net::setup`)

`NetConfig::slot()` calculates the host IP (`.1`), sandbox IP (`.2`), namespace name (`sandstorm-{id}`), and veth interface names for a given numerical index [crates/sandstorm-core/src/node/net.rs:94-114]().

Idempotency is a core requirement: `net::setup()` checks for existing network namespaces and veth links, reusing them to make node re-adoption after a restart seamless [crates/sandstorm-core/src/node/net.rs:140-179]().

```mermaid
graph TD
    A["NetConfig::slot"] -->|computes offset| B["Slot struct"]
    B -->|extracts ids| C["if_tag"]
    C -->|generates host_if & sandbox_if| D["net::setup"]
    D -->|runs ip netns add| E["Network Namespace"]
    D -->|runs ip link add veth| F["Veth Pair"]
    F -->|moves peer| G["Sandbox Namespace"]
```
*Diagram 1: Code Entity Flow for Namespace and Veth Provisioning*

Sources:
- `crates/sandstorm-core/src/node/net.rs`

---

## 3. Automation and Management Scripts

In addition to the Rust daemon's built-in namespace management, standalone shell scripts handle cluster bootstrap, parent VM TAPs, and manual testing.

### Host TAP Provisioning (`scripts/host-tap.sh`)
`host-tap.sh` provisions the host-side tap interface (`sandstorm-tap0`) at `10.42.0.1/24`, enabling the parent VM to establish network connectivity during warm-up [scripts/host-tap.sh:1-12](). It configures IP forwarding and sets up `iptables` `MASQUERADE` and `FORWARD` rules against the default network uplink [scripts/host-tap.sh:31-45]().

### Per-Child Namespace Provisioning (`scripts/netns-setup.sh`)
`netns-setup.sh` provisions $N$ per-child network namespaces (`sandstorm-child-i`), a host bridge (`sandstorm-br0` at `10.43.0.1/16`), and associated `iptables` NAT rules [scripts/netns-setup.sh:1-75](). Inside each namespace, a default route points to the bridge, and SNAT rules rewrite traffic sources to match the child's allocated bridge-side IP [scripts/netns-setup.sh:113-121]().

```mermaid
graph LR
    subgraph Host ["Host Machine"]
        U["Uplink Interface"]
        B["sandstorm-br0 <br/> (10.43.0.1/16)"]
        T["sandstorm-tap0 <br/> (10.42.0.1/24)"]
        
        subgraph Netns ["Netns: sandstorm-child-i"]
            V["veth0 <br/> (10.43.0.i+1/16)"]
            P["sandbox process"]
        end
        
        B -->|vethN_h| V
        V --> P
    end
    B -->|MASQUERADE| U
```
*Diagram 2: Network Topology & Packet Flow across Host Bridge, Netns, and Veth Pairs*

### Safe Teardown (`scripts/netns-teardown.sh`)
`netns-teardown.sh` reverses the setup scripts. It operates in a dry-run mode by default and strictly matches resources against exact name patterns (`sandstorm-child-[0-9]+`, `sandstorm-br0`, `sandstorm-tap0`) to prevent accidental deletion of unrelated bridges like `docker0` [scripts/netns-teardown.sh:1-18](). Deleting a network namespace automatically destroys its paired veth interface in the kernel [scripts/netns-teardown.sh:20-22]().

Sources:
- `scripts/host-tap.sh`
- `scripts/netns-setup.sh`
- `scripts/netns-teardown.sh`

---

