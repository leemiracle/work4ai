<!-- source: DeepWiki mcp.deepwiki.com · repo strazzere/android-unpacker · page 5 Corellium Android Unpacking · fetched 2026-11-16 -->

# Corellium Android Unpacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This page covers the `corellium-android-unpacking` component of the android-unpacker repository: how it is integrated as a Git submodule, how to initialize it, and how its purpose relates to the other unpacking modules. For documentation on the native, process-attaching unpacker, see [Native Unpacker (kisskiss)](#2). For the GDB-based shell script unpackers, see [GDB Scripts](#3).

---

## Overview

The `corellium-android-unpacking` directory is a **Git submodule** that pulls in an external repository maintained by Corellium. It represents a more complete, dynamic, and automated approach to Android unpacking compared to the other modules in this repository, which require manual adb steps, root access, or GDB sessions.

Where the native unpacker (`kisskiss`) and GDB scripts operate by attaching to running processes on a rooted device and scanning memory directly, the Corellium approach leverages Corellium's virtualization platform to automate the unpacking pipeline end-to-end.

---

## Repository Integration

The submodule is declared in [.gitmodules:1-3]():

| Field | Value |
|---|---|
| Submodule name | `corellium-android-unpacking` |
| Local path | `corellium-android-unpacking/` |
| Upstream URL | `https://github.com/corellium/corellium-android-unpacking` |

The submodule is **not** bundled inline — cloning the parent repository only creates the directory stub. The content must be fetched separately.

**Submodule structure in the repository:**

```
Submodule declaration diagram
```

```mermaid
graph TD
    repo["android-unpacker (root repo)"]
    gitmodules[".gitmodules"]
    subdir["corellium-android-unpacking/ (directory stub)"]
    upstream["github.com/corellium/corellium-android-unpacking (upstream)"]

    repo --> gitmodules
    repo --> subdir
    gitmodules -- "url reference" --> upstream
    subdir -- "git submodule update fetches from" --> upstream
```

Sources: [.gitmodules:1-3]()

---

## Initialization and Update

Because `corellium-android-unpacking` is a submodule, standard `git clone` of the parent repository does **not** populate its contents. The following commands are required:

**Initial clone with submodule:**
```sh
git clone --recurse-submodules https://github.com/strazzere/android-unpacker
```

**Or, after a plain clone:**
```sh
git submodule init
git submodule update
```

**To pull the latest upstream changes into the submodule:**
```sh
git submodule update --remote corellium-android-unpacking
```

The submodule pin (the commit SHA recorded in the parent repository) controls which upstream revision is checked out. Running `git submodule update --remote` advances that pin to `HEAD` of the upstream default branch.

Sources: [.gitmodules:1-3]()

---

## Role Within the Repository

The README describes the module as:

> "A more realistic approach to unpacking things, dynamically and with automation around it"

The following table positions it relative to the other modules:

| Module | Approach | Automation | Dependencies |
|---|---|---|---|
| `native-unpacker/` (kisskiss) | ptrace + memory scan | Manual | Root, NDK, adb |
| `gdb-scripts/` | GDB memory scan | Manual | Root, GDB on device, adb |
| `hide-qemu/` | LD_PRELOAD hook | Manual | Root, QEMU environment |
| `corellium-android-unpacking/` | Dynamic, platform-assisted | Automated | Corellium platform |

The native and GDB modules require the analyst to manually identify the target process, attach a debugger or native binary, and extract the DEX/ODEX from memory. The Corellium module automates this by running the target application inside a controlled virtual Android environment, observing execution, and extracting the unpacked payload without manual intervention at each step.

**Comparison of unpacking flows:**

```mermaid
flowchart LR
    subgraph "Manual modules"
        A["Analyst"] --> B["adb / GDB session"]
        B --> C["kisskiss or playdead.sh / playnice.sh"]
        C --> D["DEX / ODEX dump"]
    end

    subgraph "corellium-android-unpacking"
        E["Analyst submits APK"] --> F["Corellium virtual device"]
        F --> G["Automated execution + monitoring"]
        G --> H["Unpacked DEX output"]
    end
```

Sources: [README.md:9-13]()

---

## Relationship to Other Modules

```mermaid
graph TD
    root["android-unpacker"]

    root --> native["native-unpacker/ (kisskiss)"]
    root --> gdb["gdb-scripts/"]
    root --> hidemu["hide-qemu/"]
    root --> corellium["corellium-android-unpacking/ (submodule)"]

    native -- "targets" --> pkrs1["APKProtect, Bangcle, LIAPP, Qihoo, Jiagu"]
    gdb -- "targets" --> pkrs2["Bangcle, SecShell"]
    hidemu -- "targets" --> pkrs3["APKProtect (QEMU detection)"]
    corellium -- "upstream" --> upstream["github.com/corellium/corellium-android-unpacking"]
    corellium -- "generalized dynamic" --> pkrs4["Broad packer coverage"]
```

Sources: [README.md:9-13](), [.gitmodules:1-3]()

---

## Notes

- The content and implementation details of the submodule itself live entirely in the upstream repository at `https://github.com/corellium/corellium-android-unpacking` and are not part of the android-unpacker source tree.
- The parent repository records a specific commit SHA for the submodule, so the checked-out version may lag behind the upstream `HEAD` until manually updated.
- For platform-independent packer detection logic used by the native module, see [Packer Detection and Registry](#2.2).

Sources: [README.md:1-13](), [.gitmodules:1-3]()