<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 6 Web Application & Git Integration · fetched 2026-11-19 -->

# Web Application & Git Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-auth/src/nip98.rs](crates/buzz-auth/src/nip98.rs)
- [crates/buzz-cli/src/commands/repo_default_branch.rs](crates/buzz-cli/src/commands/repo_default_branch.rs)
- [crates/buzz-cli/src/commands/repos.rs](crates/buzz-cli/src/commands/repos.rs)
- [crates/buzz-db/src/store/artifact_postgres_tests.rs](crates/buzz-db/src/store/artifact_postgres_tests.rs)
- [crates/buzz-db/src/store/artifact_query.rs](crates/buzz-db/src/store/artifact_query.rs)
- [crates/buzz-db/src/store/personal_read/projection.rs](crates/buzz-db/src/store/personal_read/projection.rs)
- [crates/buzz-relay/src/api/bridge/thread_window.rs](crates/buzz-relay/src/api/bridge/thread_window.rs)
- [crates/buzz-relay/src/api/git/cas_publish.rs](crates/buzz-relay/src/api/git/cas_publish.rs)
- [crates/buzz-relay/src/api/git/hydrate.rs](crates/buzz-relay/src/api/git/hydrate.rs)
- [crates/buzz-relay/src/api/git/manifest.rs](crates/buzz-relay/src/api/git/manifest.rs)
- [crates/buzz-relay/src/api/git/mod.rs](crates/buzz-relay/src/api/git/mod.rs)
- [crates/buzz-relay/src/api/git/settings.rs](crates/buzz-relay/src/api/git/settings.rs)
- [crates/buzz-relay/src/api/git/settings_tests.rs](crates/buzz-relay/src/api/git/settings_tests.rs)
- [crates/buzz-relay/src/api/git/store.rs](crates/buzz-relay/src/api/git/store.rs)
- [crates/buzz-relay/src/api/git/transport.rs](crates/buzz-relay/src/api/git/transport.rs)
- [crates/buzz-relay/src/api/invites.rs](crates/buzz-relay/src/api/invites.rs)
- [crates/buzz-relay/src/api/media.rs](crates/buzz-relay/src/api/media.rs)
- [crates/buzz-relay/src/api/workflows.rs](crates/buzz-relay/src/api/workflows.rs)
- [crates/buzz-relay/src/invite_token.rs](crates/buzz-relay/src/invite_token.rs)
- [crates/buzz-relay/src/nip_fi_shadow.rs](crates/buzz-relay/src/nip_fi_shadow.rs)
- [desktop/src-tauri/src/commands/join_policy.rs](desktop/src-tauri/src/commands/join_policy.rs)
- [desktop/src/features/communities/ui/CommunityEditForm.tsx](desktop/src/features/communities/ui/CommunityEditForm.tsx)
- [desktop/src/features/onboarding/communityOnboarding.test.mjs](desktop/src/features/onboarding/communityOnboarding.test.mjs)
- [desktop/src/features/onboarding/ui/PendingInviteGate.tsx](desktop/src/features/onboarding/ui/PendingInviteGate.tsx)
- [desktop/src/features/onboarding/useClaimInvite.ts](desktop/src/features/onboarding/useClaimInvite.ts)
- [desktop/src/shared/api/inviteHelpers.test.mjs](desktop/src/shared/api/inviteHelpers.test.mjs)
- [desktop/src/shared/api/inviteHelpers.ts](desktop/src/shared/api/inviteHelpers.ts)
- [desktop/src/shared/api/invites.test.mjs](desktop/src/shared/api/invites.test.mjs)
- [desktop/src/shared/api/invites.ts](desktop/src/shared/api/invites.ts)
- [docs/git-on-object-storage.md](docs/git-on-object-storage.md)
- [docs/spec/GitOnObjectStore.cfg](docs/spec/GitOnObjectStore.cfg)
- [docs/spec/GitOnObjectStore.tla](docs/spec/GitOnObjectStore.tla)
- [web/src/features/invite/invite-api.ts](web/src/features/invite/invite-api.ts)
- [web/src/features/invite/ui/InvitePage.tsx](web/src/features/invite/ui/InvitePage.tsx)
- [web/src/features/repos/git-client.ts](web/src/features/repos/git-client.ts)
- [web/src/features/repos/use-git-browse.ts](web/src/features/repos/use-git-browse.ts)
- [web/src/shared/lib/buzz-download.ts](web/src/shared/lib/buzz-download.ts)
- [web/src/shared/lib/nip98.ts](web/src/shared/lib/nip98.ts)
- [web/src/shared/lib/nostr-client.ts](web/src/shared/lib/nostr-client.ts)
- [web/src/shared/lib/nostr-signer.ts](web/src/shared/lib/nostr-signer.ts)
- [web/tests/e2e/smoke.spec.ts](web/tests/e2e/smoke.spec.ts)

</details>



The Buzz ecosystem extends beyond the desktop client through a standalone Web Application and a suite of Git integration tools. The web application serves as a lightweight repository browser and the primary landing surface for community invites [web/src/features/invite/ui/InvitePage.tsx:42-61](). The Git integration leverages the Nostr protocol for repository management, supported by a specialized Smart HTTP transport in the relay that operates over object storage rather than a persistent filesystem [crates/buzz-relay/src/api/git/transport.rs:3-9]().

### System Overview

The web application is built with React and Vite, providing a read-only interface for repository browsing and a portal for claiming community invites [web/src/features/invite/ui/InvitePage.tsx:42-61](). It interacts with `buzz-relay` through a Git Smart HTTP transport that implements NIP-98 authentication [crates/buzz-relay/src/api/git/transport.rs:3-9]().

#### Code Entity Mapping: Web & Git Pipeline

```mermaid
graph TD
    subgraph "Web App (React/Vite)"
        RepoUI["ReposPage / RepoDetailPage"] -- "uses" --> GitClient["git-client.ts"]
        GitClient -- "calls" --> IsoGit["isomorphic-git"]
        IsoGit -- "NIP-98 Auth" --> RelayGit["transport.rs (Axum)"]
        InvitePage["InvitePage.tsx"] -- "claims invite" --> InviteAPI["invite-api.ts"]
        InviteAPI -- "POST /api/invites/claim" --> RelayInvites["invites.rs"]
    end

    subgraph "Relay (Rust/Axum)"
        RelayGit["transport.rs"] -- "hydrates" --> Hydrate["hydrate.rs"]
        Hydrate -- "reads" --> GitStore["store.rs"]
        GitStore -- "accesses" --> S3["Object Storage (S3/MinIO)"]
        RelayInvites["invites.rs"] -- "manages" --> InviteToken["invite_token.rs"]
        RelayInvites -- "persists" --> Db["buzz-db"]
    end

    subgraph "Local Git Tooling"
        GitCLI["git push/pull"] -- "helper" --> CredHelper["git-credential-nostr"]
        CredHelper -- "signs" --> NIP98["Kind 27235 Event"]
    end

    NIP98 -.-> RelayGit
```
Sources: [web/src/features/invite/ui/InvitePage.tsx:42-61](), [crates/buzz-relay/src/api/git/transport.rs:3-9](), [crates/buzz-relay/src/api/git/hydrate.rs:34-37](), [crates/buzz-relay/src/api/git/cas_publish.rs:22-28](), [web/src/features/invite/invite-api.ts](), [crates/buzz-relay/src/api/invites.rs](), [crates/buzz-relay/src/invite_token.rs]()

---

## Web Repo Browser & Invite UI

The web application provides a read-only view of a community's code assets and handles the entry flow for new members. It manages repository files, trees, references, and `README` rendering while offering seamless onboarding via relay invite tokens [web/src/features/invite/ui/InvitePage.tsx:42-61](). The `InvitePage` component handles the logic for displaying join policies, age attestation, and the actual claiming of an invite, either in the desktop app or directly in the browser using a NIP-07 provider [web/src/features/invite/ui/InvitePage.tsx:107-133](). The relay's `/api/invites/claim` endpoint is deliberately exempt from the relay-membership gate, as its purpose is to allow non-members to join [crates/buzz-relay/src/api/invites.rs:8-10]().

For deep technical details on the web app's `ReposPage`, `RepoDetailPage`, blob viewer, `OrgSidebar`, invite token flows, and the relay-side git-on-object-storage transport, see [Web Repo Browser & Invite UI](#6.1).

Sources: [web/src/features/invite/ui/InvitePage.tsx:42-61](), [web/src/features/invite/ui/InvitePage.tsx:107-133](), [crates/buzz-relay/src/api/invites.rs:8-10]()

---

## buzz-cli & buzz-sdk

The `buzz-cli` and `buzz-sdk` provide the foundational tools for interacting with the Buzz protocol from the command line and programmatically, specifically optimized for agentic workflows. Agents use the CLI as their primary tool for workspace interaction, handling channels, messages, pull requests, workflows, patches, and issues. The `buzz-sdk` provides typed event builders for constructing Nostr events that conform to the Buzz protocol.

For deep technical details on the command set, typed event builders, and agent workspace operations, see [buzz-cli & buzz-sdk](#6.2).

Sources: [crates/buzz-relay/src/api/git/transport.rs:3-9]()

---

## Git Smart HTTP Integration

Buzz relays implement a Git Smart HTTP backend that authenticates via Nostr NIP-98 tokens. The relay does not store permanent bare repositories on disk; instead, it materializes ephemeral workspaces on-demand from an object-store manifest [crates/buzz-relay/src/api/git/hydrate.rs:34-37]().

### The Git-on-Object-Storage Protocol

The relay implements a specialized protocol for hosting Git repositories on S3-compatible backends with no persistent filesystem [docs/git-on-object-storage.md:7-12]().

*   **Content Addressing**: Pack and manifest keys are cryptographic digests of their bytes, treated as immutable by protocol discipline [docs/git-on-object-storage.md:95-101]().
*   **CAS Pointer Swap**: The current state of every ref is captured by a single mutable *manifest pointer* updated by atomic compare-and-swap (CAS) [crates/buzz-relay/src/api/git/cas_publish.rs:22-28]().
*   **Hydration**: Every request materializes an ephemeral bare repo from the manifest via `hydrate_for_read` or `hydrate_for_write`, runs the Git subprocess, and discards the tree on scope exit [crates/buzz-relay/src/api/git/hydrate.rs:34-37]().

### Authentication & Authorization

Authentication is handled by the `GitAuth` extractor, which validates NIP-98 events (Kind 27235) in the `Authorization` header [crates/buzz-relay/src/api/git/transport.rs:62-77]().

*   **Read Access**: Requires active membership in the repository's bound channel, verified during the request lifecycle [crates/buzz-relay/src/api/git/transport.rs:67-69]().
*   **Write Access**: Push authorization is additionally handled by a `pre-receive` hook which checks role-based protection rules [crates/buzz-relay/src/api/git/transport.rs:69-72]().

#### Sequence Diagram: Git Push Flow

```mermaid
sequenceDiagram
    participant Git as "git push"
    participant Helper as "git-credential-nostr"
    participant Relay as "buzz-relay (transport.rs)"
    participant S3 as "Object Storage"
    
    Git->>Helper: "get credentials"
    Helper-->>Git: "password = base64(NIP-98 Event)"
    Git->>Relay: "POST /git-receive-pack (Auth: Nostr <token>)"
    Relay->>Relay: "GitAuth::from_request_parts()"
    Relay->>Relay: "hydrate_for_write()"
    Relay->>Relay: "run git-receive-pack"
    Relay->>Relay: "cas_publish()"
    Relay->>S3: "put_pack & CAS manifest pointer"
    Relay-->>Git: "200 OK (or 409 Conflict)"
```
Sources: [crates/buzz-relay/src/api/git/transport.rs:62-77](), [crates/buzz-relay/src/api/git/hydrate.rs:34-37](), [crates/buzz-relay/src/api/git/cas_publish.rs:22-28](), [docs/git-on-object-storage.md:7-12]()

---

