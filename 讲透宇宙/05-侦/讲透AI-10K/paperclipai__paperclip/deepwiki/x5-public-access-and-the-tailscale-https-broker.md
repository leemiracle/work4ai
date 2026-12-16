<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · extra page Public Access and the Tailscale HTTPS Broker · fetched 2026-11-19 -->

# Public Access and the Tailscale HTTPS Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/tests/lockfile-refresh-workflows.test.mjs](.github/scripts/tests/lockfile-refresh-workflows.test.mjs)
- [.github/workflows/docker-app-check.yml](.github/workflows/docker-app-check.yml)
- [.github/workflows/docker-merge-group.yml](.github/workflows/docker-merge-group.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/merge-queue-checks.yml](.github/workflows/merge-queue-checks.yml)
- [.github/workflows/runner-image.yml](.github/workflows/runner-image.yml)
- [Dockerfile](Dockerfile)
- [cli/src/__tests__/agent-jwt-env.test.ts](cli/src/__tests__/agent-jwt-env.test.ts)
- [cli/src/__tests__/allowed-hostname.test.ts](cli/src/__tests__/allowed-hostname.test.ts)
- [cli/src/__tests__/database-check.test.ts](cli/src/__tests__/database-check.test.ts)
- [cli/src/__tests__/doctor.test.ts](cli/src/__tests__/doctor.test.ts)
- [cli/src/__tests__/prompt-default-accept.test.ts](cli/src/__tests__/prompt-default-accept.test.ts)
- [cli/src/checks/agent-jwt-secret-check.ts](cli/src/checks/agent-jwt-secret-check.ts)
- [cli/src/checks/database-check.ts](cli/src/checks/database-check.ts)
- [cli/src/checks/deployment-auth-check.ts](cli/src/checks/deployment-auth-check.ts)
- [cli/src/checks/index.ts](cli/src/checks/index.ts)
- [cli/src/checks/llm-check.ts](cli/src/checks/llm-check.ts)
- [cli/src/checks/log-check.ts](cli/src/checks/log-check.ts)
- [cli/src/checks/port-check.ts](cli/src/checks/port-check.ts)
- [cli/src/checks/storage-check.ts](cli/src/checks/storage-check.ts)
- [cli/src/commands/auth-bootstrap-ceo.ts](cli/src/commands/auth-bootstrap-ceo.ts)
- [cli/src/commands/configure.ts](cli/src/commands/configure.ts)
- [cli/src/commands/doctor.ts](cli/src/commands/doctor.ts)
- [cli/src/commands/env.ts](cli/src/commands/env.ts)
- [cli/src/commands/onboard.ts](cli/src/commands/onboard.ts)
- [cli/src/commands/run.ts](cli/src/commands/run.ts)
- [cli/src/config/env.ts](cli/src/config/env.ts)
- [cli/src/config/schema.ts](cli/src/config/schema.ts)
- [cli/src/index.ts](cli/src/index.ts)
- [cli/src/prompts/database.ts](cli/src/prompts/database.ts)
- [cli/src/prompts/secrets.ts](cli/src/prompts/secrets.ts)
- [cli/src/prompts/server.ts](cli/src/prompts/server.ts)
- [cli/src/prompts/storage.ts](cli/src/prompts/storage.ts)
- [cli/src/telemetry.ts](cli/src/telemetry.ts)
- [doc/DOCKER.md](doc/DOCKER.md)
- [doc/plans/2026-09-12-fresh-runner-user-journeys.md](doc/plans/2026-09-12-fresh-runner-user-journeys.md)
- [doc/runner-image-contract.md](doc/runner-image-contract.md)
- [packages/paperclip-runner/scripts/build-inputs.mjs](packages/paperclip-runner/scripts/build-inputs.mjs)
- [packages/paperclip-runner/scripts/build-provider-pack.mjs](packages/paperclip-runner/scripts/build-provider-pack.mjs)
- [packages/shared/src/config-schema.ts](packages/shared/src/config-schema.ts)
- [packages/shared/src/env-file.test.ts](packages/shared/src/env-file.test.ts)
- [packages/shared/src/env-file.ts](packages/shared/src/env-file.ts)
- [scripts/__tests__/merge-queue-checks-workflow.test.mjs](scripts/__tests__/merge-queue-checks-workflow.test.mjs)
- [scripts/check-runner-image-expectation.mjs](scripts/check-runner-image-expectation.mjs)
- [scripts/create-provider-pack-archive.mjs](scripts/create-provider-pack-archive.mjs)
- [scripts/docker-onboard-smoke.sh](scripts/docker-onboard-smoke.sh)
- [scripts/merge-group-image.mjs](scripts/merge-group-image.mjs)
- [scripts/merge-group-image.test.mjs](scripts/merge-group-image.test.mjs)
- [scripts/reuse-canary-image.test.mjs](scripts/reuse-canary-image.test.mjs)
- [scripts/runner-image-layout.mjs](scripts/runner-image-layout.mjs)
- [scripts/runner-image-oci.mjs](scripts/runner-image-oci.mjs)
- [scripts/runner-image-publish.mjs](scripts/runner-image-publish.mjs)
- [scripts/runner-image-resolve.mjs](scripts/runner-image-resolve.mjs)
- [server/scripts/prepare-runner-vendor.mjs](server/scripts/prepare-runner-vendor.mjs)
- [server/scripts/prepare-runner-vendor.test.mjs](server/scripts/prepare-runner-vendor.test.mjs)
- [server/src/__tests__/cloud-image-bundled-plugins.test.ts](server/src/__tests__/cloud-image-bundled-plugins.test.ts)
- [server/src/__tests__/cloud-image-sentry.test.ts](server/src/__tests__/cloud-image-sentry.test.ts)
- [server/src/__tests__/docker-build-stamp.test.ts](server/src/__tests__/docker-build-stamp.test.ts)
- [server/src/__tests__/docker-image-layer-reuse.test.ts](server/src/__tests__/docker-image-layer-reuse.test.ts)
- [server/src/__tests__/docker-runner-workflows.test.ts](server/src/__tests__/docker-runner-workflows.test.ts)
- [server/src/__tests__/rerun-survival.integration.test.ts](server/src/__tests__/rerun-survival.integration.test.ts)
- [server/src/__tests__/runner-image-identity.test.ts](server/src/__tests__/runner-image-identity.test.ts)
- [server/src/__tests__/runner-image-layout.test.ts](server/src/__tests__/runner-image-layout.test.ts)
- [server/src/__tests__/runner-image-publish.test.ts](server/src/__tests__/runner-image-publish.test.ts)
- [server/src/__tests__/runner-image-resolve.test.ts](server/src/__tests__/runner-image-resolve.test.ts)
- [server/src/__tests__/runner-image-workflow.test.ts](server/src/__tests__/runner-image-workflow.test.ts)
- [server/src/services/native-runtime/remote-provider-pack-authority.test.ts](server/src/services/native-runtime/remote-provider-pack-authority.test.ts)
- [server/src/services/native-runtime/remote-provider-pack-authority.ts](server/src/services/native-runtime/remote-provider-pack-authority.ts)
- [server/src/services/native-runtime/remote-provider-pack-verification.test.ts](server/src/services/native-runtime/remote-provider-pack-verification.test.ts)
- [server/src/services/native-runtime/remote-provider-pack-verification.ts](server/src/services/native-runtime/remote-provider-pack-verification.ts)
- [server/src/services/native-runtime/remote-provider-pack.test.ts](server/src/services/native-runtime/remote-provider-pack.test.ts)
- [server/src/services/native-runtime/remote-provider-pack.ts](server/src/services/native-runtime/remote-provider-pack.ts)
- [server/src/startup-banner.ts](server/src/startup-banner.ts)
- [tests/canary-onboarding/canary-onboarding.spec.ts](tests/canary-onboarding/canary-onboarding.spec.ts)
- [tests/release-smoke/docker-auth-onboarding.spec.ts](tests/release-smoke/docker-auth-onboarding.spec.ts)

</details>



## Purpose and Scope

This page documents the `tailscale-https-broker` package (`packages/tailscale-https-broker/`) and its integration with Paperclip's networking model, deployment topologies, and server hostname gating checks. It covers how secure public access is provisioned via Tailscale, the deployment assumptions required for tailnet-bound instances, and how the core server enforces allowed-hostname security policies to prevent unauthorized host header injections or split-horizon DNS exploits.

---

## The Tailscale HTTPS Broker Architecture

The `tailscale-https-broker` package provides automated HTTPS termination and local port proxying by interacting with an active Tailscale node daemon (`tailscaled`). Rather than requiring manual certificate generation or external reverse proxies like Nginx or Caddy for basic deployments, Paperclip can bind directly to a Tailnet interface and provision ephemeral or persistent TLS certificates via Tailscale's built-in HTTPS certificate management (`tailscale cert`).

```mermaid
graph TD
    Client["User / Agent Client"] -->|HTTPS / TLS| TailscaleProxy["Tailscale Local Daemon (tailscaled)"]
    TailscaleProxy -->|Plain TCP / Local Loopback| Broker["Tailscale HTTPS Broker (packages/tailscale-https-broker)"]
    Broker -->|HTTP / Internal Proxy| Server["Paperclip Core Server (server/src/index.ts)"]

    subgraph "Control & Code Entity Space"
        TailscaleProxy --- TSClient["tailscale-client (Dockerfile:15-32)"]
        Broker --- BrokerPkg["packages/tailscale-https-broker"]
        Server --- ConfigSchema["cli/src/config/schema.ts"]
    end
```

**Sources:** `Dockerfile:15-32` [Dockerfile:15-32](), `cli/src/commands/onboard.ts:75-77` [cli/src/commands/onboard.ts:75-77]()

---

## Deployment Assumptions and Network Topology

When deploying Paperclip with Tailscale HTTPS brokering, several network and runtime invariants must be satisfied:

1. **Daemon Availability**: The host or container environment must run an accessible `tailscaled` socket or control binary, typically initialized via sidecar containers or embedded client installations (as seen in `Dockerfile:15-32`) [Dockerfile:15-32]().
2. **Tailnet Bind Mode**: Instances configured for tailnet exposure use the `tailnet` bind mode. During setup (`cli/src/commands/onboard.ts`), the CLI checks for an active Tailscale IP address [cli/src/commands/onboard.ts:75-77](). If absent, it falls back to loopback and logs `TAILNET_BIND_WARNING`:
   ```ts
   const TAILNET_BIND_WARNING =
     "No Tailscale address was detected during setup. The saved config will stay on loopback until Tailscale is available or PAPERCLIP_TAILNET_BIND_HOST is set.";
   ```
   *Source: [cli/src/commands/onboard.ts:75-77]*
3. **Environment Resolution**: The runtime resolves binding parameters through environment variables such as `PAPERCLIP_TAILNET_BIND_HOST`, `PAPERCLIP_BIND`, and `PAPERCLIP_ALLOWED_HOSTNAMES` [cli/src/commands/onboard.ts:78-108] [cli/src/commands/onboard.ts:78-108]().

**Sources:** `Dockerfile:15-32` [Dockerfile:15-32](), `cli/src/commands/onboard.ts:75-108` [cli/src/commands/onboard.ts:78-108]()

---

## Hostname Gating and Server Security Validation

To protect against DNS rebinding and Host-header spoofing attacks, Paperclip enforces strict hostname validation on incoming HTTP requests. When an instance is exposed via a public broker or Tailscale HTTPS URL, the configured hostnames must match the allowlist stored in server configuration (`allowedHostnames`).

```mermaid
graph TD
    IncomingReq["Incoming HTTP Request"] --> CheckHeader["Extract 'Host' Header"]
    CheckHeader --> MatchList{"Matches PAPERCLIP_ALLOWED_HOSTNAMES?"}
    MatchList -->|Yes| RouteRequest["Dispatch to Express Router (server/src/index.ts)"]
    MatchList -->|No| RejectReq["Reject with 403 Forbidden / Invalid Hostname"]

    subgraph "Code Entity Space"
        MatchList --- HostCheck["allowed-hostname.ts (cli/src/commands/allowed-hostname.ts)"]
        RouteRequest --- ServerEntry["server/src/index.ts"]
        CheckList --- ConfigSchema["packages/shared/src/config-schema.ts"]
    end
```

**Sources:** `cli/src/commands/allowed-hostname.ts` [cli/src/commands/allowed-hostname.ts](), `cli/src/__tests__/allowed-hostname.test.ts` [cli/src/__tests__/allowed-hostname.test.ts]()

---

## CLI Integration and Configuration Management

Administrators manage allowed hostnames and Tailscale bindings via dedicated CLI subcommands and configuration stores:

- **Adding Allowed Hostnames**: The `allowed-hostname` command appends domains to the instance configuration [cli/src/index.ts:11]() [cli/src/index.ts:11]().
- **Onboarding Wizard**: The interactive setup (`cli/src/commands/onboard.ts`) prompts operators for deployment exposure (`private` vs. `public`) and bind modes (`loopback`, `lan`, `tailnet`) [cli/src/commands/onboard.ts:4-19]() [cli/src/commands/onboard.ts:4-19]().
- **Configuration Schema**: Server networking defaults are structured in configuration validators (`cli/src/config/schema.ts`), ensuring `allowedHostnames` defaults to an empty array for strict isolation unless explicitly overridden:
  ```ts
  server: {
    deploymentMode: "local_trusted",
    exposure: "private",
    bind: "loopback",
    host: "127.0.0.1",
    port: 3100,
    allowedHostnames: [],
    serveUi: true,
  }
  ```
  *Source: [cli/src/commands/configure.ts:63-71]*

**Sources:** `cli/src/commands/allowed-hostname.ts` [cli/src/commands/allowed-hostname.ts](), `cli/src/commands/configure.ts:63-71` [cli/src/commands/configure.ts:63-71]()

---

## Where to Change It & Investigation Steps

### Where to Change It
- **Tailscale Broker Logic & Certificate Provisioning**: Modify `packages/tailscale-https-broker/` for changes to TLS handshaking, local proxy forwarding, or `tailscaled` integration.
- **Allowed Hostname Rules**: Update hostname validation routines and CLI commands in `cli/src/commands/allowed-hostname.ts` [cli/src/commands/allowed-hostname.ts]() and associated unit tests in `cli/src/__tests__/allowed-hostname.test.ts` [cli/src/__tests__/allowed-hostname.test.ts]().
- **Server Bind Defaults**: Adjust networking reachability presets and environment variable mappings in `cli/src/commands/onboard.ts` [cli/src/commands/onboard.ts:78-108]() and `cli/src/commands/configure.ts` [cli/src/commands/configure.ts:63-71]().

### Investigation Steps for Characteristic Failures
1. **"Invalid Hostname" or 403 Errors on Tailscale URL**:
   - Verify that the target FQDN assigned by Tailscale is present in the server's allowed hostnames list.
   - Run `paperclipai allowed-hostname add <your-tailnet-hostname>` to register the domain.
2. **Tailnet Bind Failure / Loopback Fallback**:
   - Check if `tailscaled` is running and the socket/CLI is accessible.
   - Inspect instance logs for `TAILNET_BIND_WARNING` indicating that no Tailscale IP was detected during `onboard` execution [cli/src/commands/onboard.ts:75-77] [cli/src/commands/onboard.ts:75-77]().

**Sources:** `cli/src/commands/allowed-hostname.ts` [cli/src/commands/allowed-hostname.ts](), `cli/src/__tests__/allowed-hostname.test.ts` [cli/src/__tests__/allowed-hostname.test.ts](), `cli/src/commands/onboard.ts:75-108` [cli/src/commands/onboard.ts:78-108]()

---

