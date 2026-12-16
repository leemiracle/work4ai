<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 3 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/appstore/appstore.go](cmd/ipsw/cmd/appstore/appstore.go)
- [cmd/ipsw/cmd/download/download.go](cmd/ipsw/cmd/download/download.go)
- [cmd/ipsw/cmd/dyld/dyld.go](cmd/ipsw/cmd/dyld/dyld.go)
- [cmd/ipsw/cmd/frida/frida.go](cmd/ipsw/cmd/frida/frida.go)
- [cmd/ipsw/cmd/idev/idev.go](cmd/ipsw/cmd/idev/idev.go)
- [cmd/ipsw/cmd/img4/img4.go](cmd/ipsw/cmd/img4/img4.go)
- [cmd/ipsw/cmd/kernel/kernel.go](cmd/ipsw/cmd/kernel/kernel.go)
- [cmd/ipsw/cmd/macho/macho.go](cmd/ipsw/cmd/macho/macho.go)
- [cmd/ipsw/cmd/root.go](cmd/ipsw/cmd/root.go)
- [internal/download/itunes.go](internal/download/itunes.go)
- [pkg/usb/apps/installation.go](pkg/usb/apps/installation.go)

</details>



The Command-Line Interface (CLI) serves as the primary user interface for the `ipsw` project, providing a comprehensive command structure for analyzing iOS and macOS firmware, communicating with physical devices, and managing developer tools. Built on the [Cobra](https://github.com/spf13/cobra) framework and configured via [Viper](https://github.com/spf13/viper) [cmd/ipsw/cmd/root.go:53-54](), the CLI organizes hundreds of capabilities into a clean, hierarchical tree of top-level commands and subcommands [cmd/ipsw/cmd/root.go:169-183]().

For details on the REST API daemon interface, see [IPSW Daemon (ipswd)](#13). For installation options, see [Installation Methods](#2.1).

Sources: [cmd/ipsw/cmd/root.go:53-54](), [cmd/ipsw/cmd/root.go:169-183]()

## CLI Framework Architecture

The CLI execution flow is anchored by `rootCmd` [cmd/ipsw/cmd/root.go:67-80](), which manages global flag persistence via its `PersistentPreRunE` hook [cmd/ipsw/cmd/root.go:71-80]() and registers all major functional subsystems during initialization [cmd/ipsw/cmd/root.go:139-183](). Configuration resolution follows a precedence model combining command-line flags, environment variables, and configuration files managed by Viper.

Diagram: CLI Execution and Subsystem Routing Architecture
```mermaid
graph TB
    subgraph "Entry_and_Execution"
        Main["main.main()"] --> Exec["root.Execute() [cmd/ipsw/cmd/root.go:84]"]
        Exec --> Root["rootCmd [cmd/ipsw/cmd/root.go:67]"]
    end

    subgraph "Subsystem_Routing"
        Root --> Download["download.DownloadCmd [cmd/ipsw/cmd/download/download.go:134]"]
        Root --> Dyld["dyld.DyldCmd [cmd/ipsw/cmd/dyld/dyld.go:101]"]
        Root --> IDev["idev.IDevCmd [cmd/ipsw/cmd/idev/idev.go:35]"]
        Root --> AppStore["appstore.AppstoreCmd [cmd/ipsw/cmd/appstore/appstore.go:41]"]
        Root --> Frida["frida.FridaCmd [cmd/ipsw/cmd/frida/frida.go:39]"]
    end
```

Sources: [cmd/ipsw/cmd/root.go:67-84](), [cmd/ipsw/cmd/root.go:139-183](), [cmd/ipsw/cmd/download/download.go:134-154](), [cmd/ipsw/cmd/dyld/dyld.go:101-109](), [cmd/ipsw/cmd/idev/idev.go:35-43](), [cmd/ipsw/cmd/appstore/appstore.go:41-49](), [cmd/ipsw/cmd/frida/frida.go:39-47]()

## Flag and Configuration Binding Architecture

Configuration options and global flags are registered onto `rootCmd` or subcommand persistent flags [cmd/ipsw/cmd/root.go:153-165]() and subsequently bound to Viper keys [cmd/ipsw/cmd/root.go:161-164]() or environment variables [cmd/ipsw/cmd/root.go:166-167](). During pre-run hooks like `ApplyDownloadPolicy()` [cmd/ipsw/cmd/root.go:78](), these bindings are evaluated to configure runtime policies process-wide.

Diagram: Flag and Configuration Binding Architecture
```mermaid
graph TB
    subgraph "Flag_Registration"
        RootCmd["rootCmd [cmd/ipsw/cmd/root.go:67]"] --> PersFlags["PersistentFlags() [cmd/ipsw/cmd/root.go:153]"]
        PersFlags --> VerboseFlag["--verbose / -V [cmd/ipsw/cmd/root.go:154]"]
        PersFlags --> ConfigFlag["--config [cmd/ipsw/cmd/root.go:153]"]
    end

    subgraph "Viper_Binding"
        VerboseFlag --> BindPFlag["viper.BindPFlag() [cmd/ipsw/cmd/root.go:161]"]
        BindPFlag --> ViperGet["viper.GetBool() [cmd/ipsw/cmd/root.go:72]"]
    end

    subgraph "Policy_Application"
        ViperGet --> Hook["PersistentPreRunE [cmd/ipsw/cmd/root.go:71]"]
        Hook --> Policy["download.ApplyDownloadPolicy() [cmd/ipsw/cmd/root.go:78]"]
    end
```

Sources: [cmd/ipsw/cmd/root.go:67-80](), [cmd/ipsw/cmd/root.go:153-167]()

## Command Organization and Structure

Commands within `ipsw` are grouped functionally to separate firmware downloading, binary analysis, hardware interaction via usbmuxd/lockdown, sandbox introspection, and App Store Connect operations [cmd/ipsw/cmd/root.go:169-183](). 

For full details on command hierarchies, subcommands, and utility suites (such as `comp/decomp`, `lsbom`, `notif`, `device-info`, `kdk_diff`, `ia`, `ssh`, `sb`, `car`, `launchd`, `apsctl`, and `frida`), see [Command Organization and Structure](#3.1).

Sources: [cmd/ipsw/cmd/root.go:169-183](), [cmd/ipsw/cmd/frida/frida.go:39-47]()

## Global Flags and Options

Global persistent flags control cross-cutting behavior across all commands, including verbosity levels (`--verbose`), colorization (`--color`, `--no-color`), configuration file paths (`--config`), and download transfer policies [cmd/ipsw/cmd/root.go:153-165]().

For detailed documentation on available options like `--proxy`, `--insecure`, `--output`, `--json`, and `--verbose`, see [Global Flags and Options](#3.2).

Sources: [cmd/ipsw/cmd/root.go:153-165]()

---

