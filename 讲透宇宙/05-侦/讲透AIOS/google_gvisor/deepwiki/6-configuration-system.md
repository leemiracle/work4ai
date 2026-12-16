<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 6 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/user_guide/FAQ.md](g3doc/user_guide/FAQ.md)
- [g3doc/user_guide/containerd/configuration.md](g3doc/user_guide/containerd/configuration.md)
- [g3doc/user_guide/containerd/quick_start.md](g3doc/user_guide/containerd/quick_start.md)
- [g3doc/user_guide/install.md](g3doc/user_guide/install.md)
- [g3doc/user_guide/quick_start/docker.md](g3doc/user_guide/quick_start/docker.md)
- [pkg/shim/v1/utils/BUILD](pkg/shim/v1/utils/BUILD)
- [pkg/shim/v1/utils/volumes.go](pkg/shim/v1/utils/volumes.go)
- [pkg/shim/v1/utils/volumes_test.go](pkg/shim/v1/utils/volumes_test.go)
- [runsc/boot/BUILD](runsc/boot/BUILD)
- [runsc/boot/controller.go](runsc/boot/controller.go)
- [runsc/boot/loader.go](runsc/boot/loader.go)
- [runsc/boot/loader_test.go](runsc/boot/loader_test.go)
- [runsc/boot/mount_hints.go](runsc/boot/mount_hints.go)
- [runsc/boot/mount_hints_test.go](runsc/boot/mount_hints_test.go)
- [runsc/boot/restore.go](runsc/boot/restore.go)
- [runsc/boot/vfs.go](runsc/boot/vfs.go)
- [runsc/boot/vfs_test.go](runsc/boot/vfs_test.go)
- [runsc/cmd/BUILD](runsc/cmd/BUILD)
- [runsc/cmd/boot.go](runsc/cmd/boot.go)
- [runsc/cmd/gofer.go](runsc/cmd/gofer.go)
- [runsc/config/config.go](runsc/config/config.go)
- [runsc/config/config_test.go](runsc/config/config_test.go)
- [runsc/config/flags.go](runsc/config/flags.go)
- [runsc/container/BUILD](runsc/container/BUILD)
- [runsc/container/console_test.go](runsc/container/console_test.go)
- [runsc/container/container.go](runsc/container/container.go)
- [runsc/container/container_test.go](runsc/container/container_test.go)
- [runsc/container/multi_container_test.go](runsc/container/multi_container_test.go)
- [runsc/container/shared_volume_test.go](runsc/container/shared_volume_test.go)
- [runsc/hostsettings/BUILD](runsc/hostsettings/BUILD)
- [runsc/hostsettings/hostsettings.go](runsc/hostsettings/hostsettings.go)
- [runsc/sandbox/BUILD](runsc/sandbox/BUILD)
- [runsc/sandbox/sandbox.go](runsc/sandbox/sandbox.go)
- [runsc/specutils/BUILD](runsc/specutils/BUILD)
- [runsc/specutils/fs.go](runsc/specutils/fs.go)
- [runsc/specutils/namespace.go](runsc/specutils/namespace.go)
- [runsc/specutils/specutils.go](runsc/specutils/specutils.go)
- [runsc/specutils/specutils_test.go](runsc/specutils/specutils_test.go)
- [tools/make_apt.sh](tools/make_apt.sh)
- [tools/make_release.sh](tools/make_release.sh)
- [website/archive.key](website/archive.key)

</details>



This page documents the configuration system for gVisor. gVisor provides extensive configuration options that control runtime behavior including networking, filesystem access, security features, performance tuning, and debugging capabilities. The configuration is primarily set through command-line flags to the `runsc` command and can also be overridden through OCI annotations.

## Overview of Configuration System

gVisor's configuration system is built around the `config.Config` struct defined in [runsc/config/config.go:51-413](). Configuration values are sourced from command-line flags, OCI runtime spec annotations, and configuration bundles. The system uses Go's `flag` package abstraction through [runsc/flag/flag.go]() to define and parse flags.

The configuration flow begins with `RegisterFlags()` [runsc/config/flags.go:59-178](), which registers all available flags. The `NewFromFlags()` function [runsc/config/flags.go:239-276]() then creates a `Config` instance from parsed flags, followed by validation via `validate()` [runsc/config/config.go:415-456]().

**Configuration Sources and Processing Flow**

```mermaid
flowchart TD
    subgraph "Input Sources"
        CmdLine["Command Line Flags<br/>flag.FlagSet"]
        OCISpec["OCI Runtime Spec<br/>specs.Spec + Annotations"]
        BundleInput["Configuration Bundles<br/>config.Bundle"]
    end

    subgraph "Configuration Processing"
        Register["RegisterFlags()<br/>flags.go:59"]
        Parse["FlagSet.Parse()"]
        NewConfig["NewFromFlags()<br/>flags.go:239"]
        ConfigStruct["config.Config struct<br/>config.go:51"]
        Override["Config.Override()<br/>flags.go:413"]
        ApplyBundle["Config.ApplyBundles()<br/>flags.go:470"]
        Validate["Config.validate()<br/>config.go:415"]
    end

    subgraph "Runtime Usage"
        Container["container.New()"]
        Loader["boot.Loader"]
        Sandbox["Sandbox processes"]
    end

    CmdLine --> Register
    Register --> Parse
    Parse --> NewConfig
    NewConfig --> ConfigStruct
    OCISpec --> Override
    BundleInput --> ApplyBundle
    Override --> ConfigStruct
    ApplyBundle --> ConfigStruct
    ConfigStruct --> Validate
    Validate --> Container
    Container --> Loader
    Loader --> Sandbox
```

Sources: [runsc/config/config.go:51-413](), [runsc/config/flags.go:59-178](), [runsc/config/flags.go:239-276](), [runsc/config/flags.go:413-447]()

## Configuration Structure

The `config.Config` struct [runsc/config/config.go:51-413]() is the central data structure containing all runtime options. Each field has a `flag` struct tag that maps it to a command-line flag name. Fields use custom types implementing `flag.Value` interface for enum-like values.

**Config Structure and Custom Types**

```mermaid
classDiagram
    class Config {
        +string RootDir
        +bool Debug
        +string LogFilename
        +string Platform
        +FileAccessType FileAccess
        +FileAccessType FileAccessMounts
        +NetworkType Network
        +Overlay2 Overlay2
        +HostUDS HostUDS
        +HostFifo HostFifo
        +bool OCISeccomp
        +bool NVProxy
        +bool DirectFS
        +map[string]struct{} explicitlySet
        +validate() error
        +Log()
        +GetHostUDS() HostUDS
        +GetOverlay2() Overlay2
        +Override() error
        +ToFlags() []string
        +ApplyBundles() error
        +MetricMetadata() map[string]string
    }

    class FileAccessType {
        <<enum int>>
        FileAccessExclusive = 0
        FileAccessShared = 1
        +Set(string) error
        +Get() any
        +String() string
    }

    class NetworkType {
        <<enum int>>
        NetworkSandbox = 0
        NetworkHost = 1
        NetworkNone = 2
        NetworkPlugin = 3
        +Set(string) error
        +Get() any
        +String() string
    }

    class Overlay2 {
        -bool rootMount
        -bool subMounts
        -OverlayMedium medium
        -string size
        +Set(string) error
        +String() string
        +Enabled() bool
        +RootOverlayMedium() OverlayMedium
        +SubMountOverlayMedium() OverlayMedium
    }

    class HostUDS {
        <<bitmask int>>
        HostUDSNone = 0x0
        HostUDSOpen = 0x1
        HostUDSCreate = 0x2
        HostUDSAll = 0x3
        +Set(string) error
        +String() string
        +AllowOpen() bool
        +AllowCreate() bool
    }

    class QueueingDiscipline {
        <<enum int>>
        QDiscNone = 0
        QDiscFIFO = 1
    }

    Config --> FileAccessType
    Config --> NetworkType
    Config --> Overlay2
    Config --> HostUDS
    Config --> QueueingDiscipline
```

The `explicitlySet` field [runsc/config/config.go:373]() tracks which flags were explicitly provided by the user, enabling proper default handling and flag serialization via `ToFlags()` [runsc/config/flags.go:313-326]().

Sources: [runsc/config/config.go:51-413](), [runsc/config/config.go:582-691](), [runsc/config/config.go:742-860]()

## Command-Line Flag System

gVisor uses command-line flags as the primary configuration mechanism. Flags are registered via `RegisterFlags()` [runsc/config/flags.go:59-178]() and parsed using the `flag.FlagSet` abstraction from [runsc/flag/flag.go]().

### Flag Registration and Parsing

The registration process defines all available flags with their types, default values, and descriptions. Each flag corresponds to a struct field in `Config` via the `flag` struct tag.

**Flag Processing Sequence**

```mermaid
sequenceDiagram
    participant CLI as "runsc CLI"
    participant FlagSet as "flag.FlagSet"
    participant Register as "RegisterFlags()"
    participant NewFrom as "NewFromFlags()"
    participant Config as "config.Config"
    participant Validate as "validate()"

    CLI->>FlagSet: Create new FlagSet
    CLI->>Register: RegisterFlags(flagSet)
    Register->>FlagSet: StringVar(), BoolVar(), etc.
    Note over Register,FlagSet: ~100 flags registered<br/>flags.go:59-178
    CLI->>FlagSet: Parse(os.Args)
    CLI->>NewFrom: NewFromFlags(flagSet)
    NewFrom->>Config: Create empty Config{}
    NewFrom->>NewFrom: Use reflection to map flags to fields
    Note over NewFrom: Iterate Config fields<br/>Check flag struct tag<br/>Set value from flagSet
    NewFrom->>Config: Set explicitlySet map
    NewFrom->>Validate: validate()
    Validate->>Validate: Check flag consistency
    Validate-->>NewFrom: error or nil
    NewFrom-->>CLI: *Config, error
```

The `NewFromFlags()` function [runsc/config/flags.go:239-276]() uses reflection to iterate over `Config` struct fields, extract the `flag` struct tag, look up the corresponding flag value from `FlagSet`, and set the field value.

### Deprecated Flag Handling

gVisor manages flag evolution through a graveyard system. When a flag is deprecated, it is removed from `flags.go` and added to `flags_graveyard.go`. Inside the `Config` struct, deprecated fields are prefixed with `DEPRECATED` [runsc/config/config.go:48-50]().

Sources: [runsc/config/flags.go:59-178](), [runsc/config/flags.go:239-276](), [runsc/config/config.go:51-413]()

## Key Configuration Categories

### Network Configuration

Network configuration controls how networking is handled for the container. The `setupNetwork` function [runsc/boot/network.go:55-81]() uses these settings to initialize the stack.

| Flag | Description | Default |
|------|-------------|---------|
| `--network` | Specifies which network to use: sandbox, host, none, plugin [runsc/config/config.go:120]() | sandbox |
| `--net-raw` | Enable raw sockets [runsc/config/config.go:125]() | false |
| `--gso` | Enable host segmentation offload [runsc/config/config.go:134]() | true |
| `--software-gso` | Enable gVisor segmentation offload [runsc/config/config.go:138]() | true |
| `--gvisor-gro` | Enable gVisor generic receive offload [runsc/config/config.go:141]() | false |
| `--qdisc` | Specifies queueing discipline for non-loopback NICs [runsc/config/config.go:151]() | fifo |

Sources: [runsc/config/config.go:120-151](), [runsc/config/flags.go:90-148]()

### Filesystem Configuration

| Flag | Description | Default |
|------|-------------|---------|
| `--file-access` | Root filesystem access type [runsc/config/config.go:93]() | exclusive |
| `--overlay2` | Wrap mounts with overlayfs [runsc/config/config.go:104]() | root:self |
| `--host-uds` | Host Unix domain socket access [runsc/config/config.go:111]() | none |
| `--directfs` | Directly access container filesystems [runsc/config/config.go:231]() | true |

Sources: [runsc/config/config.go:93-111](), [runsc/config/flags.go:114-130]()

## OCI Spec Integration and Annotations

gVisor supports OCI-compliant configuration through `specutils`. Additionally, it allows advanced pod-level configuration via annotations.

### Mount Hints

The `PodMountHints` system [runsc/boot/mount_hints.go:72-75]() parses annotations prefixed with `dev.gvisor.spec.mount.` [runsc/boot/mount_hints.go:32]() to define shared volumes within a pod.

**Mount Hint Annotation Structure**

| Annotation Key | Purpose |
|----------------|---------|
| `dev.gvisor.spec.mount.[NAME].source` | The host source path [runsc/boot/mount_hints.go:135]() |
| `dev.gvisor.spec.mount.[NAME].type` | Mount type (tmpfs or bind) [runsc/boot/mount_hints.go:153]() |
| `dev.gvisor.spec.mount.[NAME].share` | Sharing scope (container, pod, shared) [runsc/boot/mount_hints.go:162]() |

Sources: [runsc/boot/mount_hints.go:30-174](), [runsc/boot/mount_hints.go:78-121]()

### Flag Overrides

The `overrideAllowlist` [runsc/config/flags.go:184-197]() defines flags that can be overridden via OCI annotations `dev.gvisor.flag.[NAME]` without requiring global override permissions.

**Flag Override Decision Flow**

```mermaid
flowchart TD
    Annotation["OCI Annotation:<br/>dev.gvisor.flag.X=value"]
    ExtractFlag["Extract flag name and value"]
    Override["Config.Override(name, value, force=false)"]
    CheckForce{"force == true?"}
    CheckAllowOverride{"AllowFlagOverride<br/>flag set?"}
    CheckAllowlist{"Flag in<br/>overrideAllowlist?"}
    Apply["Apply override using<br/>flag.Value.Set()"]
    Reject["Return error"]
    
    Annotation --> ExtractFlag
    ExtractFlag --> Override
    Override --> CheckForce
    CheckForce -->|"Yes"| Apply
    CheckForce -->|"No"| CheckAllowOverride
    CheckAllowOverride -->|"Yes"| Apply
    CheckAllowOverride -->|"No"| CheckAllowlist
    CheckAllowlist -->|"Yes"| Apply
    CheckAllowlist -->|"No"| Reject
```

Sources: [runsc/config/flags.go:184-224](), [runsc/config/flags.go:413-464]()

## Configuration Bundles

Bundles are pre-defined sets of flags defined in [runsc/config/config_bundles.go](). The `Config.ApplyBundles()` method [runsc/config/flags.go:470-535]() applies these sets while checking for conflicts between multiple bundles.

Sources: [runsc/config/config.go:520-541](), [runsc/config/flags.go:470-535]()

## Checkpoint and Restore Configuration

The configuration system handles checkpoint/restore parameters through both flags and OCI annotations. The `Loader` uses these to manage state persistence.

| Annotation Key | Purpose |
|----------------|---------|
| `dev.gvisor.internal.checkpoint.path` | Directory for checkpoint files [runsc/boot/restore.go:71]() |
| `dev.gvisor.internal.checkpoint.compression` | Compression level for state file [runsc/boot/restore.go:79]() |
| `dev.gvisor.internal.checkpoint.resume` | Continue running after checkpoint [runsc/boot/restore.go:75]() |

The function `saveOptsFromSpec` [runsc/boot/restore.go:172-196]() extracts these options from the OCI spec to configure the checkpoint operation.

Sources: [runsc/boot/restore.go:56-108](), [runsc/boot/restore.go:172-196]()

---

