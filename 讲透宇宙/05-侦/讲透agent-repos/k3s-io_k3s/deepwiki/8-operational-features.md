<!-- source: DeepWiki mcp.deepwiki.com · repo k3s-io/k3s · page 8 Operational Features · fetched 2026-11-19 -->

# Operational Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [contrib/util/check-config.sh](contrib/util/check-config.sh)
- [docker-compose.yml](docker-compose.yml)
- [install.sh](install.sh)
- [install.sh.sha256sum](install.sh.sha256sum)
- [k3s.service](k3s.service)
- [package/rpm/install.sh](package/rpm/install.sh)
- [pkg/agent/syssetup/setup.go](pkg/agent/syssetup/setup.go)
- [pkg/datadir/datadir.go](pkg/datadir/datadir.go)
- [pkg/etcd/s3/config_secret.go](pkg/etcd/s3/config_secret.go)
- [pkg/etcd/s3/s3.go](pkg/etcd/s3/s3.go)
- [pkg/etcd/s3/s3_test.go](pkg/etcd/s3/s3_test.go)
- [pkg/etcd/snapshot.go](pkg/etcd/snapshot.go)
- [pkg/etcd/snapshot/types.go](pkg/etcd/snapshot/types.go)
- [pkg/etcd/snapshot_controller.go](pkg/etcd/snapshot_controller.go)
- [pkg/etcd/snapshot_handler.go](pkg/etcd/snapshot_handler.go)
- [pkg/kubectl/main.go](pkg/kubectl/main.go)
- [pkg/util/permissions/permissions_others.go](pkg/util/permissions/permissions_others.go)
- [pkg/util/permissions/permissions_windows.go](pkg/util/permissions/permissions_windows.go)
- [tests/docker/selinux/selinux_test.go](tests/docker/selinux/selinux_test.go)
- [tests/install/ubuntu-2404/Vagrantfile](tests/install/ubuntu-2404/Vagrantfile)

</details>



This document provides a high-level overview of operational tasks in K3s, including backups, disaster recovery, system configuration validation, and rootless execution. K3s provides integrated utilities and command-line interfaces for managing cluster lifecycle operations, data protection, and maintenance.

For deep technical details on specific operational features, refer to the child pages:
- ETCD Snapshots & Backup — See [ETCD Snapshots & Backup](#8.1)
- Cluster Reset & Recovery — See [Cluster Reset & Recovery](#8.2)
- System Configuration & Validation — See [System Configuration & Validation](#8.3)
- Rootless Mode — See [Rootless Mode](#8.4)

## Overview

K3s groups operational tasks into data protection, cluster lifecycle management, system requirements validation, and non-privileged execution modes.

```mermaid
graph TB
    subgraph "Operational Management"
        SNAPSHOT["ETCD Snapshots<br/>pkg/etcd/snapshot.go"]
        RESET["Cluster Reset<br/>pkg/etcd/etcd.go"]
        SYSSETUP["System Setup<br/>pkg/agent/syssetup/setup.go"]
        ROOTLESS["Rootless Execution<br/>pkg/rootless"]
    end

    subgraph "Execution Interfaces"
        CLI["k3s etcd-snapshot / server"]
        SCRIPTS["install.sh / k3s-killall.sh"]
    end

    CLI --> SNAPSHOT
    CLI --> RESET
    SCRIPTS --> SYSSETUP
    CLI --> ROOTLESS

    Sources: [pkg/etcd/snapshot.go:209-215](), [pkg/etcd/etcd.go:347-460](), [pkg/agent/syssetup/setup.go:32-55]()
```

## 8.1 ETCD Snapshots & Backup

K3s provides built-in ETCD snapshot capabilities for cluster backup and disaster recovery. Snapshots can be triggered on-demand via the CLI, scheduled using cron expressions, compressed to save storage, and automatically uploaded to S3-compatible object storage. Retention policies ensure that old local and remote snapshots are pruned automatically.

```mermaid
graph TB
    subgraph "Code Entity Space"
        HANDLER["snapshotHandler()<br/>pkg/etcd/snapshot_handler.go"]
        SAVE["Snapshot()<br/>pkg/etcd/snapshot.go"]
        S3CLI["Controller.GetClient()<br/>pkg/etcd/s3/s3.go"]
        CTRL["etcdSnapshotHandler.sync()<br/>pkg/etcd/snapshot_controller.go"]
    end

    HANDLER -->|Calls| SAVE
    HANDLER -->|Initializes| S3CLI
    SAVE -->|Reconciles| CTRL

    Sources: [pkg/etcd/snapshot_handler.go:46-68](), [pkg/etcd/snapshot.go:209-215](), [pkg/etcd/s3/s3.go:124-165](), [pkg/etcd/snapshot_controller.go:71-148]()
```

For snapshot creation mechanisms, S3 integration parameters, retention configurations, and step-by-step restore procedures, see [ETCD Snapshots & Backup](#8.1).

Sources: [pkg/etcd/snapshot.go:209-215](), [pkg/etcd/snapshot_handler.go:46-68](), [pkg/etcd/s3/s3.go:124-165]()

## 8.2 Cluster Reset & Recovery

Disaster recovery and node decommissioning are managed through built-in cluster reset flags and host cleanup scripts. The server supports resetting an unhealthy etcd cluster back to a single-node state, optionally restoring state from a specific snapshot file. Additionally, cleanup utilities such as `k3s-killall.sh` and `k3s-uninstall.sh` ensure complete removal of network interfaces, mounts, and systemd services.

For detailed explanations of the cluster reset sequence, single-node recovery workflows, and cleanup script mechanics, see [Cluster Reset & Recovery](#8.2).

Sources: [pkg/etcd/etcd.go:347-460](), [package/rpm/install.sh:86-90]()

## 8.3 System Configuration & Validation

K3s requires a sane Linux kernel with specific cgroup controllers, sysctl parameters, and kernel modules enabled (such as `overlay`, `br_netfilter`, and `nf_conntrack`). Utilities like `check-config.sh` inspect host configurations to validate readiness, while system configuration files tune network forwarding and conntrack limits.

```mermaid
graph TB
    subgraph "System Validation & Tuning"
        CONFIG["Configure()<br/>pkg/agent/syssetup/setup.go"]
        CHECK["check_config.sh<br/>contrib/util/check-config.sh"]
        SYSCTL["kernelSysctls()<br/>pkg/agent/syssetup/setup.go"]
    end

    CHECK -->|Validates Kernel| CONFIG
    CONFIG -->|Applies| SYSCTL

    Sources: [pkg/agent/syssetup/setup.go:32-55](), [contrib/util/check-config.sh:110-128]()
```

For complete documentation on configuration validation checks, cgroup requirements, kernel modules, and system tuning scripts, see [System Configuration & Validation](#8.3).

Sources: [pkg/agent/syssetup/setup.go:32-95](), [contrib/util/check-config.sh:110-128]()

## 8.4 Rootless Mode

K3s supports running both server and agent components in rootless mode, allowing unprivileged users to manage lightweight Kubernetes clusters. Rootless execution leverages user namespaces, custom mount namespaces, user-space networking port drivers, and the `rootlessports` controller to forward traffic without requiring root permissions.

For architectural details on user namespace setup, storage mounts, port drivers, and rootless networking, see [Rootless Mode](#8.4).

Sources: [install.sh:1-1218]()

---

