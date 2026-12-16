<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · extra page Credential Vault & TLS Interception · fetched 2026-11-16 -->

# Credential Vault & TLS Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/egress/credential_vault_handler_test.go](components/egress/credential_vault_handler_test.go)
- [components/egress/docs/live-vault-acceptance.md](components/egress/docs/live-vault-acceptance.md)
- [components/egress/fastsandbox_resolve_test.go](components/egress/fastsandbox_resolve_test.go)
- [components/egress/fastsandbox_subject_launch.go](components/egress/fastsandbox_subject_launch.go)
- [components/egress/fastsandbox_subject_launch_test.go](components/egress/fastsandbox_subject_launch_test.go)
- [components/egress/fastsandbox_subject_target.go](components/egress/fastsandbox_subject_target.go)
- [components/egress/fastsandbox_subject_target_test.go](components/egress/fastsandbox_subject_target_test.go)
- [components/egress/mitmproxy_transparent.go](components/egress/mitmproxy_transparent.go)
- [components/egress/mitmscripts/credential_bound.py](components/egress/mitmscripts/credential_bound.py)
- [components/egress/mitmscripts/credential_bound_h2.py](components/egress/mitmscripts/credential_bound_h2.py)
- [components/egress/mitmscripts/decision_snapshot.py](components/egress/mitmscripts/decision_snapshot.py)
- [components/egress/mitmscripts/revision_ipc.py](components/egress/mitmscripts/revision_ipc.py)
- [components/egress/mitmscripts/revision_publication.py](components/egress/mitmscripts/revision_publication.py)
- [components/egress/mitmscripts/revision_receiver.py](components/egress/mitmscripts/revision_receiver.py)
- [components/egress/mitmscripts/static_passthrough.py](components/egress/mitmscripts/static_passthrough.py)
- [components/egress/mitmscripts/subject_runtime.py](components/egress/mitmscripts/subject_runtime.py)
- [components/egress/mitmscripts/system.py](components/egress/mitmscripts/system.py)
- [components/egress/mitmscripts/tls_registry.py](components/egress/mitmscripts/tls_registry.py)
- [components/egress/mitmscripts/upstream_proxy.py](components/egress/mitmscripts/upstream_proxy.py)
- [components/egress/pkg/credentialvault/active_socket.go](components/egress/pkg/credentialvault/active_socket.go)
- [components/egress/pkg/credentialvault/active_socket_test.go](components/egress/pkg/credentialvault/active_socket_test.go)
- [components/egress/pkg/credentialvault/candidate.go](components/egress/pkg/credentialvault/candidate.go)
- [components/egress/pkg/credentialvault/candidate_test.go](components/egress/pkg/credentialvault/candidate_test.go)
- [components/egress/pkg/credentialvault/decision_snapshot.go](components/egress/pkg/credentialvault/decision_snapshot.go)
- [components/egress/pkg/credentialvault/decision_snapshot_test.go](components/egress/pkg/credentialvault/decision_snapshot_test.go)
- [components/egress/pkg/credentialvault/resolve_handler.go](components/egress/pkg/credentialvault/resolve_handler.go)
- [components/egress/pkg/credentialvault/resolve_handler_test.go](components/egress/pkg/credentialvault/resolve_handler_test.go)
- [components/egress/pkg/credentialvault/source.go](components/egress/pkg/credentialvault/source.go)
- [components/egress/pkg/credentialvault/source_exchange.go](components/egress/pkg/credentialvault/source_exchange.go)
- [components/egress/pkg/credentialvault/source_exchange_test.go](components/egress/pkg/credentialvault/source_exchange_test.go)
- [components/egress/pkg/credentialvault/source_inline.go](components/egress/pkg/credentialvault/source_inline.go)
- [components/egress/pkg/credentialvault/static_passthrough_test.go](components/egress/pkg/credentialvault/static_passthrough_test.go)
- [components/egress/pkg/credentialvault/vault.go](components/egress/pkg/credentialvault/vault.go)
- [components/egress/pkg/credentialvault/vault_test.go](components/egress/pkg/credentialvault/vault_test.go)
- [components/egress/pkg/dnsproxy/infra_test.go](components/egress/pkg/dnsproxy/infra_test.go)
- [components/egress/pkg/mitmproxy/launch.go](components/egress/pkg/mitmproxy/launch.go)
- [components/egress/pkg/mitmproxy/launch_test.go](components/egress/pkg/mitmproxy/launch_test.go)
- [components/egress/pkg/mitmproxy/subject_launch_test.go](components/egress/pkg/mitmproxy/subject_launch_test.go)
- [components/egress/pkg/mitmproxy/upstream.go](components/egress/pkg/mitmproxy/upstream.go)
- [components/egress/pkg/mitmproxy/upstream_test.go](components/egress/pkg/mitmproxy/upstream_test.go)
- [components/egress/pkg/nftables/upstream.go](components/egress/pkg/nftables/upstream.go)
- [components/egress/pkg/nftables/upstream_test.go](components/egress/pkg/nftables/upstream_test.go)
- [components/egress/pkg/revision/coordinator.go](components/egress/pkg/revision/coordinator.go)
- [components/egress/pkg/revision/coordinator_test.go](components/egress/pkg/revision/coordinator_test.go)
- [components/egress/pkg/revision/subject_ready_unix.go](components/egress/pkg/revision/subject_ready_unix.go)
- [components/egress/pkg/revision/transport_unix.go](components/egress/pkg/revision/transport_unix.go)
- [components/egress/pkg/revision/transport_unix_test.go](components/egress/pkg/revision/transport_unix_test.go)
- [components/egress/pkg/revisionruntime/bootstrap.go](components/egress/pkg/revisionruntime/bootstrap.go)
- [components/egress/pkg/revisionruntime/bootstrap_test.go](components/egress/pkg/revisionruntime/bootstrap_test.go)
- [components/egress/pkg/revisionruntime/process_session.go](components/egress/pkg/revisionruntime/process_session.go)
- [components/egress/pkg/revisionruntime/process_session_test.go](components/egress/pkg/revisionruntime/process_session_test.go)
- [components/egress/pkg/revisionruntime/update.go](components/egress/pkg/revisionruntime/update.go)
- [components/egress/pkg/revisionruntime/update_test.go](components/egress/pkg/revisionruntime/update_test.go)
- [components/egress/scripts/test_exchange_sidecar_image.py](components/egress/scripts/test_exchange_sidecar_image.py)
- [components/egress/shutdown.go](components/egress/shutdown.go)
- [components/egress/static_passthrough_mutation_test.go](components/egress/static_passthrough_mutation_test.go)
- [components/egress/static_passthrough_startup_test.go](components/egress/static_passthrough_startup_test.go)
- [components/egress/tests/fixtures/h2_production_observer.py](components/egress/tests/fixtures/h2_production_observer.py)
- [components/egress/tests/fixtures/h2_retry_client.go](components/egress/tests/fixtures/h2_retry_client.go)
- [components/egress/tests/fixtures/h2_retry_client_README.md](components/egress/tests/fixtures/h2_retry_client_README.md)
- [components/egress/tests/fixtures/h2_retry_client_test.go](components/egress/tests/fixtures/h2_retry_client_test.go)
- [components/egress/tests/fixtures/real_wire_worker.py](components/egress/tests/fixtures/real_wire_worker.py)
- [components/egress/tests/fixtures/subject_runtime_child.py](components/egress/tests/fixtures/subject_runtime_child.py)
- [components/egress/tests/resolver/resolver.py](components/egress/tests/resolver/resolver.py)
- [components/egress/tests/resolver/test_resolver.py](components/egress/tests/resolver/test_resolver.py)
- [components/egress/tests/test_credential_bound.py](components/egress/tests/test_credential_bound.py)
- [components/egress/tests/test_credential_bound_h2.py](components/egress/tests/test_credential_bound_h2.py)
- [components/egress/tests/test_credential_bound_h2_lifecycle.py](components/egress/tests/test_credential_bound_h2_lifecycle.py)
- [components/egress/tests/test_credential_bound_h2_observer.py](components/egress/tests/test_credential_bound_h2_observer.py)
- [components/egress/tests/test_credential_bound_h2_runtime.py](components/egress/tests/test_credential_bound_h2_runtime.py)
- [components/egress/tests/test_credential_bound_h2_runtime_selection.py](components/egress/tests/test_credential_bound_h2_runtime_selection.py)
- [components/egress/tests/test_credential_bound_h2_wakeup.py](components/egress/tests/test_credential_bound_h2_wakeup.py)
- [components/egress/tests/test_decision_snapshot.py](components/egress/tests/test_decision_snapshot.py)
- [components/egress/tests/test_ech_wire.py](components/egress/tests/test_ech_wire.py)
- [components/egress/tests/test_h2_retry_observation.py](components/egress/tests/test_h2_retry_observation.py)
- [components/egress/tests/test_h2_static_handoff.py](components/egress/tests/test_h2_static_handoff.py)
- [components/egress/tests/test_mitmproxy_runtime.py](components/egress/tests/test_mitmproxy_runtime.py)
- [components/egress/tests/test_mitmscripts_system.py](components/egress/tests/test_mitmscripts_system.py)
- [components/egress/tests/test_revision_installation.py](components/egress/tests/test_revision_installation.py)
- [components/egress/tests/test_revision_ipc.py](components/egress/tests/test_revision_ipc.py)
- [components/egress/tests/test_revision_receiver.py](components/egress/tests/test_revision_receiver.py)
- [components/egress/tests/test_revision_runtime.py](components/egress/tests/test_revision_runtime.py)
- [components/egress/tests/test_system_h2.py](components/egress/tests/test_system_h2.py)
- [components/egress/tests/test_system_resolve.py](components/egress/tests/test_system_resolve.py)
- [components/egress/tests/test_tls_publication.py](components/egress/tests/test_tls_publication.py)
- [components/egress/tests/test_tls_publication_h2.py](components/egress/tests/test_tls_publication_h2.py)
- [components/egress/tests/test_tls_publication_races.py](components/egress/tests/test_tls_publication_races.py)
- [components/egress/tests/test_tls_registry.py](components/egress/tests/test_tls_registry.py)
- [components/egress/tests/test_upstream_proxy.py](components/egress/tests/test_upstream_proxy.py)
- [components/egress/tests/test_upstream_proxy_runtime.py](components/egress/tests/test_upstream_proxy_runtime.py)
- [docs/architecture/network/osep-0023-h2-integration.md](docs/architecture/network/osep-0023-h2-integration.md)
- [docs/guides/credential-vault.md](docs/guides/credential-vault.md)
- [oseps/0023-credential-bound-tls-interception.md](oseps/0023-credential-bound-tls-interception.md)
- [oseps/0025-credential-vault-provider-spi.md](oseps/0025-credential-vault-provider-spi.md)
- [tests/csharp/OpenSandbox.E2ETests/CredentialVaultE2ETests.cs](tests/csharp/OpenSandbox.E2ETests/CredentialVaultE2ETests.cs)
- [tests/go/credential_vault_e2e_test.go](tests/go/credential_vault_e2e_test.go)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/CredentialVaultE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/CredentialVaultE2ETest.java)
- [tests/javascript/tests/test_credential_vault_e2e.test.ts](tests/javascript/tests/test_credential_vault_e2e.test.ts)
- [tests/python/tests/support/credential_vault_echo_server.py](tests/python/tests/support/credential_vault_echo_server.py)
- [tests/python/tests/test_credential_vault_e2e.py](tests/python/tests/test_credential_vault_e2e.py)

</details>



## Purpose and Scope

This page details the implementation of the egress sidecar's **Credential Vault (OSEP-0012)** [docs/guides/credential-vault.md:6-9](), **Exchange Credential Resolution (OSEP-0025)** [oseps/0025-credential-vault-provider-spi.md:40-43](), and **Credential-Bound TLS Interception (OSEP-0023)** [oseps/0023-credential-bound-tls-interception.md:10-12](). It covers transparent MITM proxy `mitmdump` launch and management via `mitmproxy.Launch` [components/egress/pkg/mitmproxy/launch.go:40-175](), bundled Python mitmscripts (`system.py` [components/egress/mitmscripts/system.py:15-58]() and `upstream_proxy.py`), the Go revision coordinator and runtime IPC (`revisionruntime.ProcessSession`) [components/egress/pkg/revisionruntime/process_session.go:1-99](), upstream proxy chaining, and `credentialvault.Store` bindings [components/egress/pkg/credentialvault/vault.go:77-92]().

Sources: `docs/guides/credential-vault.md:6-9`(), `oseps/0023-credential-bound-tls-interception.md:10-12`(), `oseps/0025-credential-vault-provider-spi.md:40-43`(), `components/egress/pkg/mitmproxy/launch.go:40-175`(), `components/egress/mitmscripts/system.py:15-58`(), `components/egress/pkg/revisionruntime/process_session.go:1-99`(), `components/egress/pkg/credentialvault/vault.go:77-92`()

---

## Architecture & Data Flow

The egress sidecar runs a transparent `mitmproxy` (`mitmdump`) instance inside the sandbox's network namespace (`mitmTransparent`) [components/egress/mitmproxy_transparent.go:42-61](). Outbound TCP port 80/443 traffic from sandbox processes is redirected by nftables/iptables rules to this local proxy listener. The proxy uses active per-sandbox Credential Vault state via `credentialvault.Store` to selectively intercept and decrypt TLS connections only for hosts that have active credential bindings (`tls_registry.BoundConnectionRegistry`) [oseps/0023-credential-bound-tls-interception.md:48-53](), [components/egress/mitmscripts/tls_registry.py:126-175](). It injects scoped headers on matching HTTP requests, forwarding non-bound hosts transparently [components/egress/mitmscripts/system.py:20-58]().

Diagram: Code Entity Architecture and IPC Flow
```mermaid
flowchart TD
    subgraph SandboxNS["SandboxNetNS"]
        sandboxProcess["sandboxProcess"] -->|"Outbound TCP 80/443"| nftablesRedirect["nftablesRedirect"]
        nftablesRedirect -->|"Transparent REDIRECT"| mitmdumpProcess["mitmproxy.Running"]
    end

    subgraph Sidecar["EgressSidecarProcess"]
        Store["credentialvault.Store"] --> Coordinator["revision.Coordinator"]
        Coordinator -->|"Unix Domain Socket IPC"| IPCReceiver["revision_receiver.py"]
    end

    mitmdumpProcess -->|"Snapshot queries & TLS admission"| IPCReceiver
    mitmdumpProcess -->|"Injected headers / passthrough"| upstreamServer["upstreamServer"]
```
Sources: `docs/guides/credential-vault.md:40-75`(), `components/egress/mitmscripts/system.py:20-58`(), `components/egress/pkg/revision/coordinator.go:15-79`(), `components/egress/pkg/mitmproxy/launch.go:158-185]()

---

## Credential Vault, Bindings & Exchange (OSEP-0012 & OSEP-0025)

Credential Vault provides a brokered credential layer for sandboxed workloads [docs/guides/credential-vault.md:6-9](). Credentials are created and managed outside the sandbox and injected into outbound HTTP requests only when destination and request metadata match configured bindings [docs/guides/credential-vault.md:40-45]().

### Key Concepts and Types

- Sandboxed processes run with fake or empty credential values, preventing plaintext secrets in environment variables, files, or logs [docs/guides/credential-vault.md:6-9]().
- Credentials and bindings are created and mutated at runtime via the egress sidecar's API, and stored in-memory per sandbox using `credentialvault.Store` [components/egress/pkg/credentialvault/vault.go:77-92]().
- Each binding (`credentialvault.Binding`) defines a matching scope by scheme, hosts, HTTP methods, and URL paths, plus one or more authentication headers to inject if the binding matches [components/egress/pkg/credentialvault/vault.go:163-195]().
- **Exchange credentials (OSEP-0025)** introduce dynamic header resolution via a declared resolver service (Unix socket `unix://` or loopback `https://`/`http://`) queried per request [oseps/0025-credential-vault-provider-spi.md:42-45]().

### Injection Flow

1. When an intercepted request arrives, the `system.py` mitmproxy addon queries the active vault snapshot over a private Unix socket inside the sidecar [components/egress/mitmscripts/system.py:20-37]().
2. It matches the request against active credential bindings [components/egress/mitmscripts/system.py:31-36]().
3. If exactly one binding matches (scheme, hostname, port, method, path), the addon injects the configured authentication headers (or resolves dynamic headers via the exchange resolver) [components/egress/mitmscripts/system.py:31-36](), [oseps/0025-credential-vault-provider-spi.md:42-45]().
4. Credential values themselves are never logged or leaked via responses; response header values containing credentials are redacted [components/egress/mitmscripts/system.py:28-30]().

### Fail-Closed Model

- The active vault snapshot store is a hard runtime dependency of the credential proxy [docs/guides/credential-vault.md:54-56]().
- If the vault is unreachable, stale, or the snapshot fails validation, intercepted requests are failed closed with local `5xx` responses or immediate termination for streaming bodies [docs/guides/credential-vault.md:54-56]().

Sources: `oseps/0012-credential-vault.md:43-75`(), `oseps/0025-credential-vault-provider-spi.md:40-93`(), `docs/guides/credential-vault.md:40-65`(), `components/egress/mitmscripts/system.py:20-37`(), `components/egress/pkg/credentialvault/vault.go:77-195]()

---

## Credential-Bound TLS Interception (OSEP-0023)

Transparent TLS interception usually decrypts all HTTPS traffic, requiring the sandbox to trust the proxy's CA for all hosts. This raises privacy, compatibility, and attack surface concerns [oseps/0023-credential-bound-tls-interception.md:54-61]().

### Opt-In Credential-Bound Mode

OSEP-0023 adds a runtime opt-in mode where TLS is **only terminated and decrypted** for hosts that have an active credential binding [oseps/0023-credential-bound-tls-interception.md:48-53]():

- Based on SNI in the TLS ClientHello, the proxy decrypts the connection only if the hostname matches an active credential vault binding evaluated by `tls_registry.BoundConnectionRegistry` [components/egress/mitmscripts/tls_registry.py:126-175]().

- Connections with other SNI names or no SNI are forwarded transparently as opaque TLS bytes without substituting certificates. The sandbox application retains end-to-end TLS for these [oseps/0023-credential-bound-tls-interception.md:48-53]().

- After TLS termination, complete HTTP binding and policy checks still confirm authorization before injecting any credential headers [oseps/0023-credential-bound-tls-interception.md:77-82]().

- This reduces the sandbox's attack surface and prevents unnecessary trust in the MITM proxy CA for unrelated domains [oseps/0023-credential-bound-tls-interception.md:54-61]().

#### Lifecycle & Revision Semantics

- The interception mode supports revision fencing and concurrency: once a vault binding revision is acknowledged by the proxy process, new TLS connections matching that revision are decrypted while old connections may drain [oseps/0023-credential-bound-tls-interception.md:83-92]().

- If a host is removed from a binding, new TLS connections to that host immediately bypass decryption; existing connections are allowed to drain for a bounded interval [oseps/0023-credential-bound-tls-interception.md:87-92](), [components/egress/tests/test_tls_registry.py:78-179]().

Sources: `oseps/0023-credential-bound-tls-interception.md:1-129`(), `components/egress/mitmscripts/tls_registry.py:126-175`(), `components/egress/tests/test_tls_registry.py:78-179]()

---

## mitmproxy Launch & Configuration

The credential proxy functionality is implemented using a transparent `mitmdump` subprocess launched and managed by the Go egress sidecar [components/egress/pkg/mitmproxy/launch.go:40-185]().

### Launch Process

- `mitmproxy.Launch(cfg mitmproxy.Config)` starts `mitmdump` as a child process running under the system user `mitmproxy` [components/egress/pkg/mitmproxy/launch.go:40-175]().

- The `mitmproxy.Config` struct specifies [components/egress/pkg/mitmproxy/launch.go:91-112]():
  - `ListenPort` and `ListenHost` for the transparent proxy listener [components/egress/pkg/mitmproxy/launch.go:91-98]().
  - `ScriptPaths` for Python addon scripts loaded after the default system addon (`system.py`) [components/egress/pkg/mitmproxy/launch.go:102-105]().
  - `RevisionIPC` settings (`mitmproxy.RevisionIPCConfig`) that inject environment variables to communicate vault revision snapshot state to the `mitmdump` process securely [components/egress/pkg/mitmproxy/launch.go:106-131]().

- Static options such as mode (`transparent`), connection strategy, streaming buffers, and ignore hosts reside in baked-in config YAML at `/var/lib/mitmproxy/.mitmproxy/config.yaml` [components/egress/pkg/credentialvault/vault.go:46-48]().

### Environment and Permissions

- The process is run with dropped capabilities and minimum privileges by user `mitmproxy` [components/egress/pkg/mitmproxy/launch.go:40-175]().

- The `HOME` environment points to the CA and mitmproxy configuration directory (`~/.mitmproxy`) to isolate CA trust and generated certificates.

### Lifecycle Handling

- An `OnExit` callback is used for graceful shutdown and clean restart orchestration of the proxy process [components/egress/pkg/mitmproxy/launch.go:106-108]().

Sources: `components/egress/pkg/mitmproxy/launch.go:39-185]`, `components/egress/pkg/credentialvault/vault.go:45-48]()

---

## Revision Coordinator & Runtime IPC

Credential Vault revisions and policy epochs are updated at runtime and transmitted atomically to the `mitmdump` process using a revision coordinator abstraction [components/egress/pkg/revision/coordinator.go:15-79]().

### Coordinator & Mutation

- The Go-side `revision.Coordinator` serializes per-subject state mutations [components/egress/pkg/revision/coordinator.go:67-79](). The server handles the live mutation transaction by installing rendered candidate snapshots [components/egress/pkg/revision/coordinator.go:15-79]().

### Transport & IPC

- The `revisionruntime.ProcessSession` implements the transport interface, owning Unix socket transport authentication, readiness, and session lifecycle [components/egress/pkg/revisionruntime/process_session.go:1-99]().
- The `revision_receiver.py` Python script runs inside the mitmdump process, exposing an internal HTTP endpoint over the Unix socket for receiving revision state, validating snapshots, and updating the in-process cache visible to the Python mitmscript [components/egress/mitmscripts/revision_receiver.py](), [components/egress/mitmscripts/system.py:24-37]().

### Admission Pipeline

- On every new intercepted TLS connection, the system addon uses the latest snapshot revision hash to conditionally request an updated binding snapshot via this IPC [components/egress/mitmscripts/system.py:20-37]().
- Admission to decrypt the TLS connection happens only if the snapshot authorizes it for the SNI hostname (`tls_registry.BoundConnectionRegistry`) [components/egress/mitmscripts/tls_registry.py:126-175]().

Diagram: Revision IPC Transaction Sequence Mapping
```mermaid
sequenceDiagram
    participant policyServer as "policyServer"
    participant Coordinator as "revision.Coordinator"
    participant Session as "revisionruntime.ProcessSession"
    participant Receiver as "revision_receiver.py"
    participant SystemAddon as "system.py"

    policyServer->>Coordinator: "Prepare Candidate Snapshot"
    Coordinator->>Session: "Transport.Update(ctx, snapshot, epoch)"
    Session->>Receiver: "POST /prepare (exact revision + payload)"
    Receiver-->>Session: "200 OK (acknowledged Identity)"
    Session-->>Coordinator: "Ack success"
    Coordinator->>Session: "Transport.Commit(ctx, Identity)"
    Session->>Receiver: "POST /commit"
    Receiver->>Receiver: "Activate new snapshot"
    Receiver-->>Session: "200 OK"
    Session-->>Coordinator: "Confirmed"
    SystemAddon->>Receiver: "Query snapshot via BoundConnectionRegistry"
```
Sources: `components/egress/pkg/revision/coordinator.go:15-79`(), `components/egress/pkg/revisionruntime/process_session.go:1-99`(), `components/egress/mitmscripts/revision_receiver.py`()

---

## Upstream Proxy Chaining

For networks requiring an HTTP(S) proxy upstream of the sandbox, the sidecar supports chaining outbound traffic through an external authenticated HTTP `CONNECT` proxy.

### Configuration

- The environment variable `OPENSANDBOX_EGRESS_UPSTREAM_PROXY` sets the proxy URL; its userinfo is transferred for header-based authorization.
- Query parameters and paths in this URL are rejected to enforce tunnel semantics.

### Implementation

- The companion Python mitmscript `upstream_proxy.py` is loaded alongside `system.py` [components/egress/mitmscripts/system.py:59-60]().
- It intercepts connection establishment in mitmproxy and transparently proxies all connections via the external CONNECT proxy.
- Proxy authorization headers are injected only on the upstream proxy handshake, never logged or leaked.
- Direct dials outside the configured upstream proxy are rejected (fail closed).

Sources: `components/egress/mitmscripts/upstream_proxy.py`(), `components/egress/mitmscripts/system.py:59-60]()

---

