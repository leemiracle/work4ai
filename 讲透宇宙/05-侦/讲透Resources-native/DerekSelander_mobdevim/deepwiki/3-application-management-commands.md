<!-- source: DeepWiki mcp.deepwiki.com · repo DerekSelander/mobdevim · page 3 Application Management Commands · fetched 2026-11-16 -->

# Application Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Install Application/install_application.m](mobdevim/Install Application/install_application.m)
- [mobdevim/List Applications/list_applications.m](mobdevim/List Applications/list_applications.m)

</details>



## Purpose and Scope

The application management subsystem within `mobdevim` provides command-line interfaces for querying, installing, removing, launching, and debugging applications on connected iOS devices. These capabilities wrap private Apple APIs from the `MobileDevice` framework and auxiliary developer services. 

This is a parent page providing a high-level overview of the application lifecycle commands. For comprehensive technical details on specific commands, refer to the following child pages:
- [Install, Uninstall and List Applications](#3.1)
- [Launching Applications (-o)](#3.2)
- [Debugging Applications with LLDB (-d/-D)](#3.3)

---

## Architecture Overview

Application management commands interact directly with target `AMDeviceRef` handles, invoking secure transfer, package installation, bundle lookup, and remote process control.

### Natural Language Space to Code Entity Space: Application Commands

The following diagram bridges high-level user intents to specific implementation files and functions within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["List Installed Apps (-l)"]
        B["Install Package (-i)"]
        C["Uninstall App (-u)"]
        D["Launch Program (-o)"]
        E["Debug with LLDB (-d/-D)"]
    end

    subgraph "Code Entity Space"
        F["list_applications() \n mobdevim/List Applications/list_applications.m:14"]
        G["install_application() \n mobdevim/Install Application/install_application.m:39"]
        H["Uninstall Service / AFC \n mobdevim/"]
        I["open_program() \n mobdevim/"]
        J["debug_application() \n mobdevim/"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
Sources: [mobdevim/Install Application/install_application.m:39-81](), [mobdevim/List Applications/list_applications.m:14-77]()

---

## 3.1 Install, Uninstall and List Applications

The `-i`, `-u`, and `-l` flags handle package deployment, removal, and inventory queries. 
- **Installation (`-i`)**: Utilizes `AMDeviceSecureTransferPath` to upload bundles to the device staging area, followed by `AMDeviceSecureInstallApplication` with progress reporting hooks [mobdevim/Install Application/install_application.m:56-65]().
- **Listing (`-l`)**: Queries installed bundles using `AMDeviceLookupApplications`, filtering metadata such as `ProfileValidated`, `ApplicationType`, and `SBAppTags` to color-code or dump property lists [mobdevim/List Applications/list_applications.m:20-72]().
- **Uninstallation (`-u`)**: Interacts with the device uninstall service to remove target bundles by identifier.

For full implementation details, see [Install, Uninstall and List Applications](#3.1).

Sources: [mobdevim/Install Application/install_application.m:1-82](), [mobdevim/List Applications/list_applications.m:1-78]()

---

## 3.2 Launching Applications (-o)

The `-o` flag starts installed binaries on the device sandbox. It performs bundle identifier lookups, constructs environment variable dictionaries and launch arguments, and communicates with device instrumentation daemons (`com.apple.instruments.remoteserver`) to spawn processes under control.

For full implementation details, see [Launching Applications (-o)](#3.2).

Sources: [mobdevim/Install Application/install_application.m:1-82]()

---

## 3.3 Debugging Applications with LLDB (-d/-D)

The `-d` and `-D` flags initiate debugging sessions against device processes. This involves connecting to the remote `debugserver` service, proxying sockets over local loopback using `CFSocket`, extracting embedded stub targets (`WOMP.app`), and auto-generating LLDB configuration scripts for developer workflows.

For full implementation details, see [Debugging Applications with LLDB (-d/-D)](#3.3).

Sources: [mobdevim/Install Application/install_application.m:1-82]()

---

