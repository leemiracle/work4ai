<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 4 Profile and Policy System · fetched 2026-11-16 -->

# Profile and Profile System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/data/nono-profile.schema.json](crates/nono-cli/data/nono-profile.schema.json)
- [crates/nono-cli/data/policy.json](crates/nono-cli/data/policy.json)
- [crates/nono-cli/data/profile-authoring-guide.md](crates/nono-cli/data/profile-authoring-guide.md)
- [crates/nono-cli/src/policy.rs](crates/nono-cli/src/policy.rs)
- [crates/nono-cli/src/profile/builtin.rs](crates/nono-cli/src/profile/builtin.rs)
- [crates/nono-cli/src/profile/mod.rs](crates/nono-cli/src/profile/mod.rs)
- [crates/nono-cli/tests/schema_shape.rs](crates/nono-cli/tests/schema_shape.rs)
- [docs/cli/features/profile-authoring.mdx](docs/cli/features/profile-authoring.mdx)
- [docs/cli/features/profiles-groups.mdx](docs/cli/features/profiles-groups.mdx)

</details>



The **Profile and Policy System** defines the capability-based security posture for sandboxed processes in `nono`. It uses a layered approach where high-level **Profiles** (user-defined or built-in) compose granular **Policy Groups** to grant or deny access to system resources.

## System Architecture

The system transitions from abstract policy definitions to concrete OS-level enforcement through a multi-stage resolution pipeline.

### Natural Language to Code Entity Mapping: Resolution Flow
This diagram shows how a user's intent (Profile) is transformed into the internal `CapabilitySet` used by the sandbox backends.

```mermaid
graph TD
    subgraph "NaturalLanguage/ConfigurationSpace"
        UserIntent["User Profile (.jsonc)"]
        PolicyFile["policy.json (Built-in Groups)"]
    end

    subgraph "CodeEntitySpace(nono-cli)"
        ProfileStruct["Profile [crates/nono-cli/src/profile/mod.rs]"]
        PolicyMeta["ProfileMeta [crates/nono-cli/src/profile/mod.rs]"]
        FinalizePipeline["finalize_profile pipeline"]
    end

    subgraph "EnforcementSpace(nono-core)"
        CapSet["CapabilitySet [crates/nono/src/lib.rs]"]
    end

    UserIntent --> ProfileStruct
    PolicyFile --> ProfileStruct
    ProfileStruct --> FinalizePipeline
    FinalizePipeline --> CapSet
```
Sources: [crates/nono-cli/src/profile/mod.rs:39-50](), [crates/nono-cli/src/profile/builtin.rs:1-16](), [crates/nono-cli/data/nono-profile.schema.json:1-10]()

## Profiles and Inheritance

Profiles are the primary entry point for users. They are stored as JSONC files [docs/cli/features/profile-authoring.mdx:10-12]() and support a rich schema for defining filesystem access, environment variables, and tool-sandbox policies.

*   **Schema**: The structure is defined by the `Profile` struct and validated against `nono-profile.schema.json` [crates/nono-cli/data/nono-profile.schema.json:1-8]().
*   **Inheritance**: Profiles use the `extends` keyword to inherit properties. Merging follows a left-to-right order where child values override scalars and append to arrays [crates/nono-cli/data/profile-authoring-guide.md:47-70]().
*   **Variable Expansion**: Paths in profiles support expansion of environment variables like `$HOME`, `$WORKDIR`, and `$XDG_CONFIG_HOME` [crates/nono-cli/data/profile-authoring-guide.md:7-10]().
*   **Platform Overrides**: Per-OS patches can be applied via `platform_overrides` to adjust paths or security modes for `macos`, `linux`, or `windows` [crates/nono-cli/data/profile-authoring-guide.md:71-101]().
*   **Built-in Profiles**: A set of base profiles (e.g., `default`, `linux-host-compat`) is compiled into the binary via `policy.json` [crates/nono-cli/src/profile/builtin.rs:142-168]().

For details, see [Profile Schema and Lifecycle](#4.1).

## Policy Groups

The **Group-Based Policy Engine** manages reusable blocks of permissions defined in `policy.json`. This allows profiles to include or exclude complex sets of rules by name.

### Entity Mapping: Group Resolution
This diagram illustrates how `policy.json` groups are resolved into specific capability sets.

```mermaid
graph LR
    subgraph "policy.json [crates/nono-cli/data/policy.json]"
        G1["'deny_credentials'"]
        G2["'system_read_macos'"]
    end

    subgraph "CodeEntities"
        FilesystemConfig["FilesystemConfig [crates/nono-cli/src/profile/mod.rs]"]
        GroupsConfig["GroupsConfig [crates/nono-cli/data/nono-profile.schema.json]"]
    end

    subgraph "nono-core Capabilities"
        Read["FsCapability::Read"]
        Deny["FsCapability::Deny"]
    end

    G1 --> GroupsConfig
    G2 --> GroupsConfig
    GroupsConfig --> FilesystemConfig
    FilesystemConfig --> Deny
    FilesystemConfig --> Read
```
Sources: [crates/nono-cli/data/policy.json:7-32](), [crates/nono-cli/data/policy.json:145-186](), [crates/nono-cli/src/profile/mod.rs:133-178]()

*   **Platform Awareness**: Groups can be platform-specific using the `platform` field (e.g., `macos` or `linux`) [crates/nono-cli/data/policy.json:38-38](), [crates/nono-cli/data/policy.json:54-54]().
*   **Required Groups**: Certain groups, like `deny_credentials`, are marked `required: true` and are applied to all profiles by default [crates/nono-cli/data/policy.json:9-9]().
*   **Bypass Protection**: Profiles can explicitly override deny rules where permitted by system boundaries [crates/nono-cli/src/profile/mod.rs:1-172]().

For details, see [Group-Based Policy Engine](#4.2).

## Security and Environment Configuration

Beyond filesystem and network access, profiles control the execution environment and process-level isolation.

*   **Environment Sanitization**: `EnvironmentConfig` controls which variables are passed to the child, including allowlists, denylists, and explicit variable settings [crates/nono-cli/data/nono-profile.schema.json:65-71]().
*   **Security Isolation**: `SecurityConfig` defines isolation modes such as signal handling and process visibility [crates/nono-cli/data/nono-profile.schema.json:29-32]().
*   **Credential Capture**: Profiles define `credential_capture` and `credential_providers` for supervisor-mediated credential injection via the network proxy [crates/nono-cli/src/profile/mod.rs:10-13](), [crates/nono-cli/data/nono-profile.schema.json:132-145]().
*   **Tool Sandbox**: The `command_policies` section enables fine-grained control over specific command invocations [crates/nono-cli/data/nono-profile.schema.json:72-75]().

For details, see [Environment and Security Configuration](#4.3).

## Key Components Summary

| Component | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **Profile** | [crates/nono-cli/src/profile/mod.rs:39-50]() | Top-level configuration object for a sandbox session. |
| **FilesystemConfig** | [crates/nono-cli/src/profile/mod.rs:133-172]() | Rules for files, directories, and AF_UNIX sockets. |
| **ProfileMeta** | [crates/nono-cli/src/profile/mod.rs:38-50]() | Metadata including name, version, and author. |
| **Built-in Profiles** | [crates/nono-cli/src/profile/builtin.rs:8-16]() | Retrieval of embedded profiles like `default`. |

Sources: [crates/nono-cli/src/profile/mod.rs:38-172](), [crates/nono-cli/src/profile/builtin.rs:8-16](), [crates/nono-cli/data/nono-profile.schema.json:1-150](), [crates/nono-cli/data/policy.json:1-10]()

---

