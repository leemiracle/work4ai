<!-- source: DeepWiki mcp.deepwiki.com · repo k3s-io/k3s · page 7 CLI Interface & Commands · fetched 2026-11-19 -->

# CLI Interface & Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent/main.go](cmd/agent/main.go)
- [cmd/completion/main.go](cmd/completion/main.go)
- [cmd/etcdsnapshot/main.go](cmd/etcdsnapshot/main.go)
- [cmd/k3s/main.go](cmd/k3s/main.go)
- [cmd/server/main.go](cmd/server/main.go)
- [main.go](main.go)
- [pkg/cli/cmds/completion.go](pkg/cli/cmds/completion.go)
- [pkg/cli/cmds/config.go](pkg/cli/cmds/config.go)
- [pkg/cli/cmds/etcd_snapshot.go](pkg/cli/cmds/etcd_snapshot.go)
- [pkg/cli/cmds/log.go](pkg/cli/cmds/log.go)
- [pkg/cli/cmds/root.go](pkg/cli/cmds/root.go)
- [pkg/cli/completion/completion.go](pkg/cli/completion/completion.go)
- [pkg/cli/etcdsnapshot/etcd_snapshot.go](pkg/cli/etcdsnapshot/etcd_snapshot.go)

</details>



K3s provides a comprehensive command-line interface built on a multicall binary architecture. A single executable, `k3s`, implements all functionality including server operations, agent operations, and utility commands. The binary behavior changes based on how it is invoked—either through symlinks or subcommands [cmd/k3s/main.go:34-44](). This page provides a high-level overview of the CLI structure and available commands.

For detailed information, refer to the child pages:
- [Multicall Interface & Execution](#7.1) — Document how k3s dispatches to kubectl/crictl/ctr and internal commands via multicall
- [Server & Agent Commands](#7.2) — Document k3s server and k3s agent command-line flags, config file parsing, and logging options
- [ETCD Snapshot Commands](#7.3) — Document etcd-snapshot subcommands: save, delete, list, prune
- [Certificate, Token & Secrets Commands](#7.4) — Document certificate rotation, token management, and secrets encryption commands

## Multicall Binary Architecture & Execution

K3s implements a multicall binary pattern where a single executable contains all functionality but changes behavior based on its invocation name or the subcommand provided [cmd/k3s/main.go:34-44](). The multicall dispatch logic inspects `os.Args[0]` and routes execution either to external tools (`kubectl`, `crictl`, `ctr`) or internal command handlers (`k3s server`, `k3s agent`, `k3s etcd-snapshot`, etc.) [cmd/k3s/main.go:41-93]().

```mermaid
graph TB
    Main["main() / cmd/k3s/main.go"] --> CheckArgs["Check os.Args[0] & Subcommands"]
    CheckArgs -->|"Symlink Alias"| RunCLIs["runCLIs() / externalCLI()"]
    CheckArgs -->|"Subcommand"| App["cmds.NewApp()"]
    App --> Server["cmds.NewServerCommand()"]
    App --> Agent["cmds.NewAgentCommand()"]
    App --> Etcd["cmds.NewEtcdSnapshotCommands()"]
    App --> Token["cmds.NewTokenCommands()"]
    App --> Cert["cmds.NewCertCommands()"]
```

For a deep dive into binary extraction, symlink handling, and multicall dispatch mechanics, see [Multicall Interface & Execution](#7.1).

Sources: [cmd/k3s/main.go:34-93]()

## Server & Agent Commands

The core runtime commands for K3s are `k3s server` and `k3s agent`. These commands initialize the control plane or node agent respectively, parsing configuration flags, environment variables, and configuration files [pkg/cli/cmds/root.go:33-48](). Both commands support extensive flag definitions and integrate with the centralized configuration system [cmd/server/main.go:58-65]().

For detailed documentation on command-line flags, configuration file parsing (`/etc/rancher/k3s/config.yaml`), and logging options, see [Server & Agent Commands](#7.2).

Sources: [pkg/cli/cmds/root.go:33-48](), [cmd/server/main.go:58-65]()

## ETCD Snapshot Commands

For clusters using embedded etcd, K3s provides an `etcd-snapshot` subcommand group to manage database backups [pkg/cli/cmds/etcd_snapshot.go:167-201](). Operators can perform on-demand backups, list available snapshots in multiple formats (`json`, `yaml`, `table`), delete snapshots, and prune older snapshots according to retention policies [pkg/cli/etcdsnapshot/etcd_snapshot.go:104-201]().

For detailed documentation on etcd snapshot subcommands (`save`, `delete`, `ls`/`list`, `prune`) and S3 integration, see [ETCD Snapshot Commands](#7.3).

Sources: [pkg/cli/cmds/etcd_snapshot.go:167-201](), [pkg/cli/etcdsnapshot/etcd_snapshot.go:104-201]()

## Certificate, Token & Secrets Commands

K3s provides specialized management commands for security primitives, including certificate lifecycle operations (`k3s certificate`), cluster token management (`k3s token`), and encryption at rest for Kubernetes secrets (`k3s secrets-encrypt`) [cmd/server/main.go:66-92](). These subcommands allow administrators to rotate certificates, manage join tokens, and enable or re-encrypt secrets stored in the datastore.

For comprehensive details on certificate rotation, token generation/rotation, and secrets encryption workflows, see [Certificate, Token & Secrets Commands](#7.4).

Sources: [cmd/server/main.go:66-92]()

---

