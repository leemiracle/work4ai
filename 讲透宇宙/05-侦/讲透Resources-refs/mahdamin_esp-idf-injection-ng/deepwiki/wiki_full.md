# Page: Project Overview

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



`esp-idf-injection-ng` is a utility and demonstration framework that re-enables raw 802.11 frame injection on Espressif ESP-IDF versions 5.x and 6.x [README.md:3-8](). Stock firmware distributions ship with a precompiled binary blob (`libnet80211.a`) that strictly enforces a frame-type whitelist, blocking management frames like Authentication (subtype 11) and Deauthentication (subtype 12), all control frames, and QoS data frames [README.md:3-8](), [README.md:100-107](). This repository provides a robust, reversible patching mechanism using `objcopy --weaken-symbol` to bypass these restrictions at link-time, accompanied by a reference implementation (`example/`) and comprehensive testing evidence (`evidence/`) [README.md:10-20]().

```mermaid
graph TD
    A["User Application"] -->|Calls| B["esp_wifi_80211_tx()"]
    B -->|Invokes| C["ieee80211_raw_frame_sanity_check"]
    subgraph "libnet80211.a (Patched)"
        C -->|Weak Binding| D["Application Override"]
        D -->|Bypasses Whitelist| E["MAC Transmission Scheduler"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level architectural flow from application transmission to patched validation.*

Sources: `README.md:3-8`, `README.md:100-107`

---

## 1.1. Background and Motivation

Earlier community tools (such as `wsl_bypasser` and `esp32-wifi-penetration-tool`) relied on strong C-symbol overrides to replace validation functions in Espressif's Wi-Fi library [README.md:24-29](). Around ESP-IDF v5, the internal symbol binding for `ieee80211_raw_frame_sanity_check` changed from `WEAK` (`W`) to `STRONG` (`T`), causing linker-level multiple-definition errors [README.md:27-29](). Furthermore, standard GNU linker wrapping (`-Wl,--wrap=ieee80211_raw_frame_sanity_check`) fails because the critical call originates intra-object within `ieee80211_output.o`, rendering it invisible to external linker symbol redirection [README.md:31-36](). 

This project was created to support advanced cryptographic and side-channel research—specifically WPA3-SAE (Authentication of Equals) transaction analysis (Dragonblood research) conducted within isolated laboratory environments [README.md:17-18](), [README.md:136-138](). 

For technical background, historical context, and an exhaustive breakdown of the frame-type whitelist restrictions, see [Background and Motivation](#1.1).

Sources: `README.md:22-44`, `README.md:126-138`

---

## 1.2. Repository Structure and Build Environment

The repository is organized into distinct functional directories for patching, demonstration firmware, documentation, and empirical test evidence [README.md:140-161](). 

```mermaid
graph TD
    Root["Repository Root"] --> Patch["patch/"]
    Root --> Example["example/"]
    Root --> Docs["docs/"]
    Root --> Evidence["evidence/"]
    
    Patch --> Script["patch_libnet80211.sh"]
    Example --> Main["main/main.c"]
    Docs --> Report["esp32_raw_tx_report.pdf"]
    Evidence --> Logs["Hostapd & Pcap Artifacts"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Repository directory layout mapping to core code entities.*

Build artifacts, IDE workspaces, and backup archives (`*.bak`) are explicitly excluded via `.gitignore` [.gitignore:1-19](). The project is distributed under the terms of the MIT License [LICENSE:1-21](). Building and patching require an active ESP-IDF v5.x/v6.x development environment featuring CMake (version 3.16 or higher), a configured `IDF_PATH` environment variable, and the Xtensa/RISC-V toolchain [README.md:3-8](), [README.md:122-124]().

For details on directory organization, exclusion policies, licensing terms, and toolchain dependencies, see [Repository Structure and Build Environment](#1.2).

Sources: `.gitignore:1-20`, `LICENSE:1-21`, `README.md:3-8`, `README.md:140-161`

---

# Page: Background and Motivation

# Background and Motivation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/esp32_raw_tx_report.pdf](docs/esp32_raw_tx_report.pdf)

</details>



This document explains the historical context, architectural limitations, and cryptographic research motivations behind `esp-idf-injection-ng`. It details why traditional bypass techniques fail on modern ESP-IDF versions (v5.x and v6.x) due to changes in binary library symbol bindings and intra-object compilation boundaries, and outlines the requirement for injecting robust 802.11 management frames such as WPA3-SAE Authentication commits.

---

## Purpose and Scope

The purpose of this document is to establish the technical foundation for raw 802.11 frame injection restrictions enforced by Espressif's closed-source `libnet80211.a` library [README.md:3-8](). It covers the evolution of community bypass techniques from ESP-IDF v4.x to v5+, analyzes linker behavior regarding symbol bindings and wrapper functions, and details the frame-type whitelist enforced during transmission via `esp_wifi_80211_tx()` [README.md:3-8]().

Sources: `[README.md:3-8]()`

---

## Historical Context: ESP-IDF ≤v4.x and Strong-C-Symbol Overrides

In earlier versions of the ESP-IDF framework (v4.x and below), community tools such as `risinek/wsl_bypasser` and `risinek/esp32-wifi-penetration-tool` bypassed 802.11 transmission restrictions using a straightforward strong-C-symbol override [README.md:24-26](). 

Stock firmware binaries ship with `libnet80211.a`, which contains the frame validation routine `ieee80211_raw_frame_sanity_check` [README.md:24-26](). In IDF ≤v4.x, this symbol was compiled with `WEAK` binding within the archive object files. Consequently, when developers defined a custom C function with the exact signature of `ieee80211_raw_frame_sanity_check` in their application code, the linker resolved references to the application's `STRONG` symbol rather than the library's `WEAK` symbol.

```mermaid
graph TD
    sub5["NaturalLanguage:ApplicationCode"] -->|Defines| codeSym["CodeEntity:ieee80211_raw_frame_sanity_check"]
    sub6["NaturalLanguage:StockLibnet80211Archive"] -->|ContainsWeak| libSym["CodeEntity:libnet80211.a(ieee80211_raw_frame_sanity_check)"]
    codeSym -->|OverridesViaStrongBinding| libSym
```

Sources: `[README.md:24-26]()`

---

## The Breaking Change in ESP-IDF v5/v6

Starting with ESP-IDF v5.0, Espressif modified the compilation flags or source configurations for `libnet80211.a`, changing the symbol binding of `ieee80211_raw_frame_sanity_check` from `WEAK` to `STRONG` (`T` in `nm` output) [README.md:26-29]().

When an application attempts to define its own `ieee80211_raw_frame_sanity_check` function against an IDF v5+ environment, the static linker (`ld`) encounters two competing `STRONG` definitions: one in the application object files and one inside `libnet80211.a`. This results in a fatal link-time multiple-definition error:

```
multiple definition of `ieee80211_raw_frame_sanity_check'; 
CMakeFiles/.../main.c.obj:(.text+0x0): first defined here
```

Sources: `[README.md:26-29]()`

---

## Failure of the `--wrap` Alternative

Faced with multiple-definition errors, engineers often attempt to use the GNU linker wrapping mechanism (`-Wl,--wrap=ieee80211_raw_frame_sanity_check`) [README.md:31-36](). However, this technique fails silently for `esp_wifi_80211_tx()` calls [README.md:31-36]().

GNU `ld --wrap=symbol` only rewrites *undefined, inter-object references*. It redirects calls from external translation units to `__wrap_symbol`. However, within `libnet80211.a`, the call to `ieee80211_raw_frame_sanity_check` is an *intra-object reference* originating inside `ieee80211_output.o` [README.md:33-35](). Because the reference is resolved entirely within the boundaries of a single object file during archive compilation, the GNU linker's relocation pass ignores `--wrap` for that call site.

```mermaid
graph TD
    sub1["NaturalLanguage:InterObjectCall"] -->|ResolvedBy| ldWrap["CodeEntity:ld_wrap_mechanism"]
    sub2["NaturalLanguage:IntraObjectCallInsideOutputObject"] -->|IgnoredBy| ldWrap
    sub3["CodeEntity:esp_wifi_80211_tx"] -->|CallsLocally| outputObj["CodeEntity:ieee80211_output.o"]
    outputObj -->|IntraObjectReference| sanityCheck["CodeEntity:ieee80211_raw_frame_sanity_check"]
```

Sources: `[README.md:31-36]()`

---

## Stock Frame-Type Whitelist Architecture

By default, `libnet80211.a` enforces a strict whitelist of permitted 802.11 frame types and subtypes [README.md:3-8](). When `esp_wifi_80211_tx()` is invoked, `ieee80211_raw_frame_sanity_check` evaluates the header fields and rejects unauthorized categories, logging errors such as `wifi:unsupport frame type` [README.md:89-91]().

| Frame Type | Subtypes Permitted (Stock) | Subtypes Rejected (Stock), Enabled (Patched) |
| :--- | :--- | :--- |
| **MGMT (0)** | 4 (ProbeReq), 5 (ProbeResp), 6 (TimingAd), 7, 8 (Beacon), 13 (Action) [README.md:104]() | 0 (Assoc), 1 (AssocResp), 2 (Reassoc), 3 (ReassocResp), 9 (ATIM), 10 (Disassoc), **11 (Auth)**, 12 (Deauth) [README.md:104]() |
| **CTRL (1)** | None [README.md:105]() | All (**RTS, CTS, ACK, BlockAck, ...**) [README.md:105]() |
| **DATA (2)** | 0–7 (non-QoS Data) [README.md:106]() | 8–15 (QoS Data variants) [README.md:106]() |

Sources: `[README.md:3-8]()`, `[README.md:102-107]()`

---

## Research Motivation: WPA3-SAE and Dragonblood

The primary catalyst for developing `esp-idf-injection-ng` stems from cryptographic side-channel research against WPA3 Simultaneous Authentication of Equals (SAE), popularized by the "Dragonblood" research findings [README.md:16-18]().

Validating and testing side-channel vulnerabilities (such as cache timing attacks during Password Element (PWE) derivation or elliptic curve scalar multiplications) require injecting precise WPA3-SAE Commit frames (Management subtype `11 Auth`, Algorithm 3 SAE) under controlled conditions [README.md:16-18](). Because stock ESP-IDF firmware drops Authentication subtype 11 frames at the `sanity_check` layer, conducting protocol-conforming fuzzing or side-channel measurement on ESP32 hardware was previously impossible without modifying the closed-source archive [README.md:89-91]().

The author developed this tooling within an isolated laboratory context at NHSM, Algiers, supporting Master's thesis research on WPA3-SAE side-channel analysis [README.md:136-138]().

Sources: `[README.md:16-18]()`, `[README.md:136-138]()`

---

# Page: Repository Structure and Build Environment

# Repository Structure and Build Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [example/CMakeLists.txt](example/CMakeLists.txt)

</details>



## Purpose and Scope

This page documents the repository layout, exclusion policies, licensing terms, and toolchain requirements for `esp-idf-injection-ng`. It establishes the foundational environment necessary to interact with the patch scripts, build the demonstration firmware, and verify the raw 802.11 injection mechanics under ESP-IDF v5.x and v6.x [README.md:1-8]().

Sources: [README.md:1-8]()

---

## Repository Directory Layout

The repository is organized into distinct functional modules separating patch logic, demonstration firmware, research documentation, and empirical verification evidence [README.md:140-161](). 

*   `patch/`: Contains the binary archive modification script (`patch_libnet80211.sh`) [README.md:146-147]().
*   `example/`: Houses the minimal ESP-IDF demonstration project (`injection_demo`) [README.md:148-152]().
*   `docs/`: Stores the complete engineering write-up and disassembler trace (`esp32_raw_tx_report.pdf`) [README.md:153-154]().
*   `evidence/`: Preserves closed-loop verification artifacts including pcaps, hostapd logs, and serial traces [README.md:155-160]().

The relationship between the repository directories and their primary code entities is illustrated below.

```mermaid
graph TD
    Root["Root Repository (.)"] --> PatchDir["patch/"]
    Root --> ExampleDir["example/"]
    Root --> DocsDir["docs/"]
    Root --> EvidenceDir["evidence/"]

    PatchDir --> Script["patch_libnet80211.sh"]
    ExampleDir --> ExCMake["CMakeLists.txt"]
    ExampleDir --> MainDir["main/"]
    MainDir --> MainSrc["main.c"]
    DocsDir --> Report["esp32_raw_tx_report.pdf"]
    EvidenceDir --> EvidenceLog["serial_log_post_bypass.txt"]

    subCode1["patch/patch_libnet80211.sh"]
    subCode2["example/main/main.c"]
    subCode3["docs/esp32_raw_tx_report.pdf"]

    classDef codeStyle font-family:monospace;
    class PatchDir,ExampleDir,DocsDir,EvidenceDir codeStyle;
```
*Sources: [README.md:140-161]*, [example/CMakeLists.txt:1-3]()*

---

## Build Artifact Exclusion Policy (`.gitignore`)

To maintain a clean working tree and prevent local build artifacts from being committed, the repository enforces a strict exclusion policy defined in `.gitignore` [.gitignore:1-19](). 

The exclusion categories cover:
*   **ESP-IDF Build Outputs**: `build/`, `sdkconfig.old`, `dependencies.lock`, and `managed_components/` [.gitignore:1-5]()
*   **Editor and OS Metadata**: `.vscode/`, `.idea/`, `.DS_Store`, `*.swp`, and `*.swo` [.gitignore:7-12]()
*   **Local Configurations**: `sdkconfig.local` and `sdkconfig.defaults.local` [.gitignore:14-16]()
*   **Patch Backups**: `*.bak` files generated automatically by `patch_libnet80211.sh` [.gitignore:18-19]()

Sources: [.gitignore:1-19]()

---

## Licensing Terms

The software is distributed under the terms of the MIT License [README.md:145](), authored by Mehdi Mansour (2026) [LICENSE:3-3](). This permissive license allows modification, distribution, and commercial use under the condition that the original copyright and permission notice are included [LICENSE:5-13]().

Sources: [LICENSE:1-21](), [README.md:145]()

---

## ESP-IDF Toolchain Requirements

Compiling the demonstration firmware and executing the patch script requires a properly configured ESP-IDF development environment [README.md:46-75](). The build infrastructure relies on specific toolchain versions and environmental variables:

1.  **CMake Version**: CMake version `3.16` or newer is required to evaluate project configurations, as declared in [example/CMakeLists.txt:1]().
2.  **`IDF_PATH` Environment Variable**: Must point to the root directory of the installed ESP-IDF distribution [README.md:51](), enabling project cmake integration via `include($ENV{IDF_PATH}/tools/cmake/project.cmake)` [example/CMakeLists.txt:2]().
3.  **Xtensa Toolchain Binaries**: Toolchain utilities such as `xtensa-esp32-elf-nm` and `xtensa-esp32-elf-objcopy` must be accessible in the system `PATH` to inspect symbol bindings and manipulate `libnet80211.a` [README.md:55-58]().

The toolchain and build dependency flow is represented below.

```mermaid
graph TD
    Env["Host Environment"] --> IDFPath["IDF_PATH Variable"]
    Env --> CMake["CMake >= 3.16"]
    Env --> Toolchain["Xtensa Toolchain binaries"]

    CMake --> ProjectCMake["example/CMakeLists.txt"]
    IDFPath --> ProjectCMake
    Toolchain --> PatchScript["patch/patch_libnet80211.sh"]

    ProjectCMake --> BuildTarget["injection_demo (esp32)"]
    PatchScript --> Archive["libnet80211.a"]

    classDef codeStyle font-family:monospace;
    class ProjectCMake,PatchScript,Archive codeStyle;
```
*Sources: [README.md:46-75]*, [example/CMakeLists.txt:1-3]()*

---

# Page: The Patch System

# The Patch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [patch/patch_libnet80211.sh](patch/patch_libnet80211.sh)

</details>



The patch system provides a mechanism to modify Espressif's precompiled Wi-Fi binary blob `libnet80211.a` to bypass the rigid frame-type whitelist enforced by `esp_wifi_80211_tx()` [README.md:1-8](). Because modern ESP-IDF distributions compile the underlying archive with a strong symbol binding for `ieee80211_raw_frame_sanity_check`, standard application-level function overriding fails at link time [README.md:22-30](). The patch script automates the conversion of this symbol binding from strong to weak, allowing application code to supply a custom validation routine [patch/patch_libnet80211.sh:2-19]().

Sources: [README.md:1-44](), [patch/patch_libnet80211.sh:1-20]()

```mermaid
title Patch Workflow Architecture
graph TD
  LibFile["libnet80211.a"] --> Extract["ar_x_ieee80211_output.o"]
  Extract --> Inspect["nm_inspection_of_sanity_check"]
  Inspect --> Modify["objcopy_weaken_symbol"]
  Modify --> Archive["ar_r_rearchive"]
```
Sources: [patch/patch_libnet80211.sh:22-59]()

## 2.1. patch_libnet80211.sh Script Internals

The core patching logic is encapsulated in `patch/patch_libnet80211.sh`, which performs environment detection for tools like `xtensa-esp32-elf-objcopy` and `xtensa-esp32-elf-nm`, creates automated backups (`libnet80211.a.bak`), and isolates file operations within a temporary workspace `[patch/patch_libnet80211.sh:22-46]()`. It extracts `ieee80211_output.o` from `libnet80211.a`, inspects the binding of `ieee80211_raw_frame_sanity_check`, applies `--weaken-symbol`, re-archives the object, and verifies the modification `[patch/patch_libnet80211.sh:46-59]()`. 

For a detailed walkthrough of workspace cleanup traps, idempotency checks, and the `--revert` flag behavior, see [patch_libnet80211.sh Script Internals](#2.1).

Sources: [patch/patch_libnet80211.sh:22-59]()

## 2.2. Linker-Level Bypass Analysis

Three primary architectural approaches were evaluated to override `ieee80211_raw_frame_sanity_check`: standard strong-C-symbol overriding, GNU linker wrapping (`--weaken-wrap`), and binary byte-patching [README.md:22-41](). Prior approaches failed due to multiple-definition errors, intra-object reference invisibility within `ieee80211_output.o`, and Xtensa linker relaxation violations [patch/patch_libnet80211.sh:7-19](). Converting the blob symbol to a weak binding via `objcopy --weaken-symbol` successfully leverages standard ELF strong-beats-weak symbol resolution rules to rebind all references [README.md:37-41]().

For a deep technical breakdown of the failing alternatives and the complete engineering analysis, see [Linker-Level Bypass Analysis](#2.2) and the research paper at `docs/esp32_raw_tx_report.pdf` [README.md:42-44]().

Sources: [README.md:22-44](), [patch/patch_libnet80211.sh:2-19]()

```mermaid
title Symbol Binding Resolution Flow
graph TD
  Stock["libnet80211.a_ieee80211_raw_frame_sanity_check_STRONG_T"] --> Error["Multiple_Definition_Link_Error"]
  Patched["libnet80211.a_ieee80211_raw_frame_sanity_check_WEAK_W"] --> Override["Application_Strong_Definition_Wins"]
```
Sources: [README.md:22-41](), [patch/patch_libnet80211.sh:14-18]()

---

# Page: patch_libnet80211.sh Script Internals

# patch_libnet80211.sh Script Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patch/patch_libnet80211.sh](patch/patch_libnet80211.sh)

</details>



This section provides a detailed technical walkthrough of `patch/patch_libnet80211.sh`, the core automation script responsible for modifying the closed-source Espressif Wi-Fi library `libnet80211.a` to permit raw 802.11 frame injection on ESP-IDF v5/v6 environments [patch/patch_libnet80211.sh:1-59]().

---

## Environment Detection and Path Resolution

The script begins by enforcing strict bash execution flags (`set -euo pipefail`) [patch/patch_libnet80211.sh:22]() and locating three critical dependencies: the target library archive (`LIB`), the binary utility `OBJCOPY`, and the symbol inspection utility `NM` [patch/patch_libnet80211.sh:24-26]().

*   `LIB`: Defaults to `/root/esp/esp-idf/components/esp_wifi/lib/esp32/libnet80211.a` but can be overridden via the `LIBNET80211` environment variable [patch/patch_libnet80211.sh:24]().
*   `OBJCOPY`: Dynamically searched within the Espressif toolchain directory for `xtensa-esp32-elf-objcopy` or supplied via the `OBJCOPY` environment variable [patch/patch_libnet80211.sh:25]().
*   `NM`: Discovered via `find` inside `.espressif` or supplied via the `NM` environment variable [patch/patch_libnet80211.sh:26]().

The script verifies that `OBJCOPY` resolves to an executable file before proceeding, terminating with an error if it is missing [patch/patch_libnet80211.sh:28]().

Sources: [patch/patch_libnet80211.sh:22-29]()

---

## Workspace Isolation and Backup Creation

To prevent data corruption and ensure clean execution, the script implements workspace isolation using `mktemp` paired with a trap-based cleanup handler [patch/patch_libnet80211.sh:44]().

```bash
WORK=$(mktemp -d); trap "rm -rf $WORK" EXIT
cd "$WORK"
```

Before making any alterations to the static library, the script checks for the existence of an original backup file (`libnet80211.a.bak`). If no backup exists, it creates one using archive preservation flags (`cp -p`) [patch/patch_libnet80211.sh:41-42]().

Sources: [patch/patch_libnet80211.sh:41-44]()

---

## Archive Extraction and Symbol Inspection

Once inside the temporary working directory, the script extracts the specific object file containing the sanity check logic (`ieee80211_output.o`) from the archive using the archiver utility (`ar`) [patch/patch_libnet80211.sh:45-46]().

It then inspects the symbol binding of `ieee80211_raw_frame_sanity_check` inside the extracted object using `nm` and `awk` [patch/patch_libnet80211.sh:48]():

```bash
binding=$("$NM" ieee80211_output.o | awk '/ ieee80211_raw_frame_sanity_check$/{print $2}')
```

### Idempotency Check
If the inspected binding evaluates to `"W"` (Weak), the script detects that the library has already been patched [patch/patch_libnet80211.sh:49](). It safely exits without modifying the binary, ensuring idempotency across multiple build runs [patch/patch_libnet80211.sh:49-52]().

Sources: [patch/patch_libnet80211.sh:45-52]()

---

## Symbol Modification and Re-Archiving

If the symbol binding is `"T"` (Global Text/Strong), the script invokes `xtensa-esp32-elf-objcopy` to convert the symbol binding from strong to weak [patch/patch_libnet80211.sh:54]():

```bash
"$OBJCOPY" --weaken-symbol=ieee80211_raw_frame_sanity_check ieee80211_output.o
```

Following the modification, the updated `ieee80211_output.o` object file is written back into the archive using `ar r` [patch/patch_libnet80211.sh:55]().

Sources: [patch/patch_libnet80211.sh:54-55]()

---

## Post-Modification Verification

To confirm success, the script queries the symbol table of `ieee80211_output.o` a second time and contrasts the binding transition (`T` to `W`) [patch/patch_libnet80211.sh:57-58]() before instructing the developer to perform a clean build [patch/patch_libnet80211.sh:59]().

```mermaid
graph TD
    A["patch_libnet80211.sh"] --> B["EnvironmentDetection"]
    B --> C["BackupCreation"]
    C --> D["WorkspaceIsolation"]
    D --> E["ar x libnet80211.a ieee80211_output.o"]
    E --> F["nm ieee80211_output.o"]
    F --> G{"Binding == W?"}
    G -- Yes --> H["Exit Idempotently"]
    G -- No --> I["objcopy --weaken-symbol"]
    I --> J["ar r libnet80211.a ieee80211_output.o"]
    J --> K["PostModificationVerification"]

    style A fill:#fff,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 2.1.1: Execution pipeline mapping script execution flow to archive operations.*

Sources: [patch/patch_libnet80211.sh:57-59]()

---

## Revert Mechanism (`--revert`)

The script provides a built-in reversion mechanism invoked via the `--revert` argument [patch/patch_libnet80211.sh:30](). 

```mermaid
graph TD
    R1["--revert Flag"] --> R2{"libnet80211.a.bak Exists?"}
    R2 -- Yes --> R3["cp -p libnet80211.a.bak libnet80211.a"]
    R2 -- No --> R4["PrintErrorAndExit"]

    style R1 fill:#fff,stroke:#333,stroke-width:1px
    style R2 fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 2.1.2: Revert control flow for restoring the original Espressif Wi-Fi library archive.*

If `${LIB}.bak` exists, it copies the backup back over the active library path and exits [patch/patch_libnet80211.sh:31-38](); otherwise, it flags an error indicating no backup is available [patch/patch_libnet80211.sh:34-37]().

Sources: [patch/patch_libnet80211.sh:30-39]()

---

# Page: Linker-Level Bypass Analysis

# Linker-Level Bypass Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/esp32_raw_tx_report.pdf](docs/esp32_raw_tx_report.pdf)
- [patch/patch_libnet80211.sh](patch/patch_libnet80211.sh)

</details>



## Purpose and Scope

This page provides a deep technical explanation of the linker-level challenges encountered when attempting to re-enable raw 802.11 frame injection on ESP-IDF v5.x and v6.x. It analyzes why three common or alternative community approaches fail (strong-C-symbol override, GNU `--wrap`, and binary byte-patching) and details why the repository's chosen strategy (`objcopy --weaken-symbol`) successfully rebinds intra-object references. All analyses reference implementation details and findings documented in `docs/esp32_raw_tx_report.pdf`.

Sources: `README.md:1-44`, `docs/esp32_raw_tx_report.pdf:1-61`, `patch/patch_libnet80211.sh:1-19`

---

## 1. The Core Problem: Symbol Binding Changes in ESP-IDF v5/v6

Espressif's closed-source Wi-Fi binary blob library, `libnet80211.a`, exposes a sanity check function named `ieee80211_raw_frame_sanity_check` inside `ieee80211_output.o` [patch/patch_libnet80211.sh:46-48]. This function acts as a whitelist gate enforcing which frame types and subtypes can be transmitted via `esp_wifi_80211_tx()` [README.md:1-8].

In historical versions of ESP-IDF (≤ v4.x), community projects such as `wsl_bypasser` successfully injected arbitrary frames because the symbol binding for `ieee80211_raw_frame_sanity_check` inside the archive was marked as `WEAK` (`W`) [README.md:24-26, README.md:165-166]. Under standard ELF linking rules, an application providing a strong definition (`T`) of the same symbol would automatically override the weak definition in the static library [README.md:37-40].

Around ESP-IDF v5, Espressif changed the symbol binding of `ieee80211_raw_frame_sanity_check` from `WEAK` (`W`) to `STRONG` (`T`) [README.md:26-29]. This fundamental shift invalidated all prior override techniques [README.md:24-29].

Sources: `README.md:22-30`, `patch/patch_libnet80211.sh:14-18`

---

## 2. Analysis of Failed Alternative Approaches

When attempting to bypass the `STRONG` symbol restriction without modifying the static library archive, three alternative techniques are typically evaluated. Each fails due to specific linker or architecture constraints.

### 2.1. Approach 1: Direct Strong-C-Symbol Override

* **Mechanism**: Defining a global function named `ieee80211_raw_frame_sanity_check` directly in application source code (e.g., `main.c`) without altering `libnet80211.a`.
* **Failure Mode**: **Multiple-Definition Error**. Because both the object file within `libnet80211.a` (`ieee80211_output.o`) and the application object file define `ieee80211_raw_frame_sanity_check` with `STRONG` binding (`T`), the GNU linker (`ld`) aborts with a multiple-definition linker error.

Sources: `README.md:26-29`

### 2.2. Approach 2: GNU `ld --wrap`

* **Mechanism**: Passing `-Wl,--wrap=ieee80211_raw_frame_sanity_check` to the linker flags so that references to the symbol are redirected to `__wrap_ieee80211_raw_frame_sanity_check`.
* **Failure Mode**: **Intra-Object Reference Blindness**. GNU `ld --wrap` only rewrites *undefined, inter-object references*. The core invocation chain within `libnet80211.a` involves `esp_wifi_80211_tx()` calling `ieee80211_raw_frame_sanity_check` entirely *within* the same compiled object file (`ieee80211_output.o`) [README.md:31-35, patch/patch_libnet80211.sh:7-10]. Intra-object references are resolved internally by the assembler/compiler during object generation and are completely invisible to the static linker (`ld`), rendering `--wrap` ineffective.

Sources: `README.md:31-35`, `patch/patch_libnet80211.sh:7-10`

### 2.3. Approach 3: Byte-Patching Function Prologue

* **Mechanism**: Directly modifying the compiled machine code bytes of `ieee80211_raw_frame_sanity_check` inside `ieee80211_output.o` (e.g., replacing instructions with an unconditional branch or immediate return true) using a binary patcher.
* **Failure Mode**: **Xtensa Linker Relaxation Errors**. Xtensa architectures rely heavily on compiler and linker relaxation passes that adjust instruction widths and offsets based on symbol relocations. Altering instruction byte sequences in a function prologue disturbs surrounding dead code relocations, resulting in fatal link-time failures such as `dangerous relocation: lsi: cannot encode` [README.md:31-36, patch/patch_libnet80211.sh:11-13].

Sources: `README.md:31-36`, `patch/patch_libnet80211.sh:11-13`

---

## 3. The Successful Mechanism: `objcopy --weaken-symbol`

To bypass these limitations cleanly without triggering linker relaxations or multiple definition errors, the patch system implemented in `patch/patch_libnet80211.sh` manipulates the symbol binding table of the archive object file directly [patch/patch_libnet80211.sh:1-19].

### Implementation Workflow

1. **Extraction**: The archive `libnet80211.a` is unpacked using `ar` to extract `ieee80211_output.o` into an isolated temporary workspace [patch/patch_libnet80211.sh:44-46].
2. **Inspection**: The symbol binding is inspected using `xtensa-esp32-elf-nm` to check if `ieee80211_raw_frame_sanity_check` is `STRONG` (`T`) or `WEAK` (`W`) [patch/patch_libnet80211.sh:48-52].
3. **Weaken Transformation**: `xtensa-esp32-elf-objcopy` executes `--weaken-symbol=ieee80211_raw_frame_sanity_check`, converting the symbol binding from `STRONG` (`T`) to `WEAK` (`W`) [README.md:37-40, patch/patch_libnet80211.sh:14-18, patch/patch_libnet80211.sh:54].
4. **Re-archiving**: The modified `ieee80211_output.o` is repacked into `libnet80211.a` using `ar r` [patch/patch_libnet80211.sh:55].
5. **Link-Time Resolution**: When the application provides a strong definition of `ieee80211_raw_frame_sanity_check` in `main.c`, the linker's global strong-beats-weak resolution rule correctly rebinds *all* references—including the internal reference originating from `esp_wifi_80211_tx` inside `ieee80211_output.o`—to the application-level implementation [README.md:37-40, patch/patch_libnet80211.sh:2-5].

Sources: `README.md:37-40`, `patch/patch_libnet80211.sh:1-60`

---

## 4. Linker Resolution Data Flow

The following diagram bridges the high-level architecture to the concrete code entities involved during the linking phase when `libnet80211.a` has been weakened by `xtensa-esp32-elf-objcopy`.

```mermaid
graph TD
    subgraph "ESP-IDF Blob Library"
        libnet80211[libnet80211.a] -->|ar_extract| output_o[ieee80211_output.o]
        output_o -->|contains| esp_tx[esp_wifi_80211_tx]
        output_o -->|contains| sanity_weak[ieee80211_raw_frame_sanity_check WEAK W]
    end

    subgraph "Application Code"
        main_c[main.c] -->|defines strong symbol| sanity_strong[ieee80211_raw_frame_sanity_check STRONG T]
    end

    subgraph "Linker Resolution"
        esp_tx -->|intra-object call| ref[Reference to sanity_check]
        ref -->|Strong-Beats-Weak Rule| ld_resolve[xtensa-esp32-elf-ld]
        sanity_strong -->|overrides| ld_resolve
        sanity_weak -.->|superseded| ld_resolve
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: `README.md:31-41`, `patch/patch_libnet80211.sh:44-55`

---

## 5. Research Paper Reference & Summary

A rigorous examination of the disassembly, byte-patching experiments, and verification traces is provided in the project's accompanying research paper (`docs/esp32_raw_tx_report.pdf`). 

### Summary of Whitelist Differences
As detailed in the research paper and summarized in the repository documentation, weakening `ieee80211_raw_frame_sanity_check` allows developers to bypass the firmware whitelist restrictions:

| Frame Type | Subtypes Permitted by Stock Blob | Subtypes Rejected by Stock, Enabled by `objcopy --weaken-symbol` |
| :--- | :--- | :--- |
| **MGMT (0)** | ProbeReq (4), ProbeResp (5), TimingAd (6), Beacon (8), Action (13) | Assoc (0), AssocResp (1), Reassoc (2), ReassocResp (3), ATIM (9), Disassoc (10), **Auth (11)**, Deauth (12) |
| **CTRL (1)** | None | All (**RTS, CTS, ACK, BlockAck, ...**) |
| **DATA (2)** | Non-QoS Data (0–7) | QoS Data variants (8–15) |

Sources: `README.md:98-107`, `docs/esp32_raw_tx_report.pdf:1-61`

---

# Page: Example Firmware (injection_demo)

# Example Firmware (injection_demo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/CMakeLists.txt](example/CMakeLists.txt)
- [example/README.md](example/README.md)
- [example/main/main.c](example/main/main.c)

</details>



The `example/` directory contains a minimal ESP-IDF project (`injection_demo`) that serves as a practical sanity test for raw 802.11 frame injection `[example/README.md:1-6]`. By overriding the stock frame sanity checks, the firmware cyclically transmits five distinct 802.11 frame variants using `esp_wifi_80211_tx()`, allowing researchers to test protocol limits and verify patch effectiveness against a target AP `[example/main/main.c:13-30]`.

```mermaid
graph TD
    A["app_main"] -->|Calls| B["init_wifi"]
    A -->|Enters Loop| C["Variant Cycle 0-4"]
    C -->|Builds Frame| D["build_deauth / build_open_auth / build_sae_*"]
    D -->|Transmits| E["esp_wifi_80211_tx"]
    E -->|Bypasses Check| F["ieee80211_raw_frame_sanity_check"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: High-level firmware execution architecture bridging task initialization (`app_main`), Wi-Fi setup (`init_wifi`), frame assembly helpers, and the raw injection API (`esp_wifi_80211_tx`).*

Sources: `[example/README.md:1-16]`, `[example/main/main.c:13-157]()`

---

## 3.1. Build, Flash, and Configuration

The demo project is structured as a standard ESP-IDF CMake application governed by `[example/CMakeLists.txt:1-3]()`. Before building, operators must configure target network constants (`TARGET_CHANNEL` and `TARGET_BSSID`) in `[example/main/main.c:32-35]()` to align with an authorized test access point `[example/README.md:46-56]`. 

Building and flashing follow standard ESP-IDF workflows via `idf.py` after exporting the toolchain environment `[example/README.md:18-25]()`. Successful execution yields `ESP_OK` serial status logs, whereas an unpatched system triggers the characteristic `wifi:unsupport frame type` error `[example/README.md:27-44]`.

For detailed step-by-step instructions, CMake setup, configuration constants, and serial log analysis, see [Build, Flash, and Configuration](#3.1).

Sources: `[example/CMakeLists.txt:1-4]`, `[example/README.md:1-57]`, `[example/main/main.c:32-35]()`

---

## 3.2. Frame Variants and main.c Architecture

The application architecture relies on a strong-symbol override of `ieee80211_raw_frame_sanity_check` defined in `[example/main/main.c:43-45]()`, which overrides the weakened library symbol and unconditionally returns `0` to permit restricted frames `[example/main/main.c:39-45]()`. Frames are assembled using `build_header()` `[example/main/main.c:47-57]()` and categorized into five variants spanning control frames (Deauth) and management frames (Open-System Auth, bare SAE Commit, malformed SAE Commit, and valid P-256 SAE Commit) `[example/main/main.c:59-118]()`. Each variant employs a distinct spoofed source MAC address (`02:aa:bb:cc:dd:0X`) to facilitate correlation during over-the-air monitoring `[example/main/main.c:18-21]`, `[example/main/main.c:148-157]()`.

```mermaid
graph TD
    G["esp_wifi_80211_tx"] -->|Triggers Call| H["ieee80211_raw_frame_sanity_check"]
    H -->|Application Override| I["Return 0 Success"]
    I -->|Allows Transmission| J["Wi-Fi MAC Hardware TX"]

    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Link-time symbol resolution bypassing whitelist validation inside `esp_wifi_80211_tx` via `ieee80211_raw_frame_sanity_check`.*

For comprehensive documentation of all five frame variants, header construction logic, MAC spoofing schemes, the 4-second transmission loop, and `init_wifi()` initialization steps, see [Frame Variants and main.c Architecture](#3.2).

Sources: `[example/main/main.c:39-157]()`

---

# Page: Build, Flash, and Configuration

# Build, Flash, and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/CMakeLists.txt](example/CMakeLists.txt)
- [example/README.md](example/README.md)
- [example/main/CMakeLists.txt](example/main/CMakeLists.txt)

</details>



## Purpose and Scope
This page details the step-by-step procedure for configuring, building, flashing, and monitoring the `injection_demo` firmware. It covers project-level `CMake` configurations, component dependencies, target selection, and the differential validation of serial outputs (`ESP_OK` versus frame sanity check errors) used to verify that the `patch_libnet80211.sh` bypass is functioning correctly.

Sources: `example/README.md:1-57`()

---

## Project Structure and CMake Configuration

The `injection_demo` project is structured as a standard ESP-IDF component-based application residing within the `example/` directory [example/README.md:1-6](). 

The root build configuration is established in `example/CMakeLists.txt` [example/CMakeLists.txt:1-3](), which invokes the standard ESP-IDF project CMake framework. Component registration is handled inside `example/main/CMakeLists.txt` [example/main/CMakeLists.txt:1-5](), declaring `main.c` as the source file and binding mandatory Wi-Fi and system dependencies (`esp_wifi`, `esp_event`, `esp_netif`, `nvs_flash`, and `esp_timer`) [example/main/CMakeLists.txt:1-5]().

```mermaid
graph TD
    Root["example/CMakeLists.txt"] -->|invokes| ProjectSetup["project(injection_demo)"]
    Root -->|includes| IDFProj["$IDF_PATH/tools/cmake/project.cmake"]
    SubComp["example/main/CMakeLists.txt"] -->|registers| SrcFiles["SRCS main.c"]
    SubComp -->|declares| Deps["REQUIRES esp_wifi esp_event esp_netif nvs_flash esp_timer"]
```
*Figure 3.1.1: CMake project configuration mapping to build entities.*

Sources: `example/CMakeLists.txt:1-4](), `example/main/CMakeLists.txt:1-5]()

---

## Firmware Configuration Constants

Prior to building and flashing the firmware, target network parameters must be explicitly defined in `main/main.c` to align with a controlled access point [example/README.md:46-56](). 

The configuration requires setting two primary constants:
* `TARGET_CHANNEL`: Specifies the operational radio channel [example/README.md:51]() (e.g., channel `6`).
* `TARGET_BSSID`: Specifies the target Access Point's MAC address [example/README.md:52]().

> **Warning:** Operating raw injection firmware requires an isolated testing environment. Developers must restrict `TARGET_CHANNEL` and `TARGET_BSSID` exclusively to networks they own and control [example/README.md:55-56]().

Sources: `example/README.md:46-57]()

---

## Build, Flash, and Monitor Workflow

To compile and deploy the `injection_demo` firmware, initialize the ESP-IDF toolchain environment and execute the standard build pipeline via `idf.py` [example/README.md:18-25]().

```mermaid
graph LR
    Env["Source export.sh"] --> SetTarget["idf.py set-target esp32"]
    SetTarget --> Build["idf.py build"]
    Build --> FlashMonitor["idf.py flash monitor"]
    FlashMonitor --> Execution["injection_demo Firmware Run"]
```
*Figure 3.1.2: Toolchain execution flow and target deployment pipeline.*

Execute the following shell commands sequentially:

```bash
. $IDF_PATH/export.sh
cd example
idf.py set-target esp32    # or esp32s2 / esp32s3 / esp32c3 as supported by IDF
idf.py build flash monitor
```

Sources: `example/README.md:18-25]()

---

## Expected Serial Output and Validation

The runtime behavior of `esp_wifi_80211_tx()` dictates whether the symbol-weaken patch has been successfully applied to `libnet80211.a`.

### Patched Behavior (`ESP_OK`)
When `patch_libnet80211.sh` has successfully weakened `ieee80211_raw_frame_sanity_check`, injected frames bypass stock validation rules, resulting in successful transmission return codes (`ESP_OK`) across all five frame variants (V0 through V4) [example/README.md:27-35]():

```text
I (xxxxx) INJ-DEMO: >>> Sending V0 Deauth (control)            esp_wifi_80211_tx() -> ESP_OK
I (xxxxx) INJ-DEMO: >>> Sending V1 Open-Auth (baseline)        esp_wifi_80211_tx() -> ESP_OK
```

### Unpatched Behavior (Sanity Check Rejection)
In the absence of the patch, the stock `libnet80211.a` binary enforces strict frame-type whitelists. The serial monitor outputs continuous rejection logs at each transmission interval [example/README.md:37-44]():

```text
E (xxxxx) wifi:unsupport frame type: 0b0
```

This error serves as the definitive diagnostic indicator that `ieee80211_raw_frame_sanity_check` is actively intercepting and dropping raw injected frames before they reach the MAC layer hardware [example/README.md:37-44]().

Sources: `example/README.md:27-44]()

---

# Page: Frame Variants and main.c Architecture

# Frame Variants and main.c Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/README.md](example/README.md)
- [example/main/main.c](example/main/main.c)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the `injection_demo` firmware architecture located in `example/main/main.c`. It covers the initialization routines, the linker-level symbol override function, the packet header construction helpers, the spoofed MAC addressing scheme, the implementation details of the five 802.11 frame variants, and the 4-second execution cycle loop used to validate raw frame injection.

Sources: `example/main/main.c:1-157`

---

## Wi-Fi Initialization (`init_wifi`)

The firmware initializes the ESP32 Wi-Fi subsystem in Station (`STA`) mode without connecting to any Access Point. This configuration allows raw injection via `esp_wifi_80211_tx()` while locking the radio to a predefined target channel (`TARGET_CHANNEL`).

```mermaid
graph TD
    A["init_wifi()"] --> B["esp_netif_init()"]
    B --> C["esp_event_loop_create_default()"]
    C --> D["esp_netif_create_default_wifi_sta()"]
    D --> E["esp_wifi_init()"]
    E --> F["esp_wifi_set_storage(WIFI_STORAGE_RAM)"]
    F --> G["esp_wifi_set_mode(WIFI_MODE_STA)"]
    G --> H["esp_wifi_start()"]
    H --> I["esp_wifi_set_channel(TARGET_CHANNEL)"]
```
*Figure 1: Wi-Fi Initialization Data Flow*

Sources: `example/main/main.c:120-131`

---

## The Sanity Check Override Function

To bypass the stock firmware's frame-type whitelist, `main.c` defines a strong C-symbol override for `ieee80211_raw_frame_sanity_check`. Because `libnet80211.a` was modified using `objcopy --weaken-symbol`, this application-level definition takes precedence during linking.

```c
int ieee80211_raw_frame_sanity_check(int32_t a, int32_t b, int32_t c) {
    (void)a; (void)b; (void)c; return 0;
}
```

By unconditionally returning `0`, all inspection rules enforced by `libnet80211.a` are satisfied, permitting the transmission of control and management frames that are normally rejected.

Sources: `example/main/main.c:39-45`

---

## Header Construction and MAC Spoofing Scheme

### `build_header()` Helper
The `build_header()` function constructs standard 802.11 MAC headers, populating the Frame Control field, duration, destination address (`addr1`), source address (`addr2`), BSSID (`addr3`), and sequence control bytes.

```c
static size_t build_header(uint8_t *out, uint16_t fc, const uint8_t *addr1,
                            const uint8_t *addr2, const uint8_t *addr3) {
    size_t n = 0;
    out[n++] = fc & 0xFF; out[n++] = (fc >> 8) & 0xFF;
    out[n++] = 0x3a; out[n++] = 0x01;              /* duration */
    memcpy(out + n, addr1, 6); n += 6;
    memcpy(out + n, addr2, 6); n += 6;
    memcpy(out + n, addr3, 6); n += 6;
    out[n++] = 0x00; out[n++] = 0x00;              /* sequence control */
    return n;
}
```

Sources: `example/main/main.c:47-57`

### Spoofed MAC Addressing Scheme
To allow unambiguous correlation between the ESP32 serial logs and over-the-air `tshark` captures, the firmware assigns a distinct source MAC address to each variant using the prefix `02:aa:bb:cc:dd:` where the final octet corresponds to the variant index (`0x00` through `0x04`).

Sources: `example/main/main.c:18-21`, `example/main/main.c:152-155`

---

## The Five Frame Variants

The firmware cycles through five distinct frame variants, testing progressively complex 802.11 management and authentication payloads:

| Variant | Label | Type / Subtype | Spoofed Source MAC | Description |
|---|---|---|---|---|
| **V0** | Deauth | Control (`0x00C0`) | `02:aa:bb:cc:dd:00` | Deauthentication frame with reason code 7 (class 3 frame from non-associated station). |
| **V1** | Open-Auth | Management (`0x00B0`) | `02:aa:bb:cc:dd:01` | Open-System Authentication request (Algorithm = 0, Transaction = 1). |
| **V2** | SAE Commit (Bare) | Management (`0x00B0`) | `02:aa:bb:cc:dd:02` | SAE Authentication request (Algorithm = 3, Transaction = 1) containing only the Finite Cyclic Group field (Group 19 / P-256). |
| **V3** | SAE Commit (Full Malformed) | Management (`0x00B0`) | `02:aa:bb:cc:dd:03` | SAE Commit containing group, 32-byte scalar filler, and 64-byte element filler. |
| **V4** | SAE Commit (Valid P-256) | Management (`0x00B0`) | `02:aa:bb:cc:dd:04` | SAE Commit containing group 19, scalar = 2, and the NIST P-256 generator point $G$ as uncompressed coordinates. |

Sources: `example/README.md:10-16`, `example/main/main.c:59-118`

---

## The 4-Second Cycle Loop

The core execution logic resides inside `app_main`, which initializes the NVS flash, configures Wi-Fi, and runs an infinite loop iterating through the five frame variants every 4,000 milliseconds.

```mermaid
sequenceDiagram
    participant app_main as "app_main()"
    participant builder as "Variant Builders"
    participant tx as "esp_wifi_80211_tx()"
    participant sanity as "ieee80211_raw_frame_sanity_check()"
    
    loop Every 4 seconds
        app_main->>builder: "Select variant index (0 to 4)"
        builder->>app_main: "Constructed frame byte array"
        app_main->>tx: "Transmit frame with spoofed MAC"
        tx->>sanity: "Validate raw frame"
        sanity-->>tx: "Return 0 (Bypass Success)"
        tx-->>app_main: "Return ESP_OK"
    end
```
*Figure 2: Execution Lifecycle of the Injection Loop*

Sources: `example/main/main.c:133-176`

---

# Page: Verification Evidence

# Verification Evidence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evidence/README.md](evidence/README.md)
- [evidence/serial_log_post_bypass.txt](evidence/serial_log_post_bypass.txt)

</details>



## Purpose and Scope
This page provides an overview of the empirical verification artifacts stored in the `evidence/` directory [evidence/README.md:1-51](). The testing topology validates the success of the symbol-weaken patch through a closed-loop environment consisting of an ESP32 emitter running the demo firmware [evidence/README.md:6-8](), a monitor-mode wireless capture interface [evidence/README.md:9-10](), and a `hostapd` Device Under Test (DUT) configured for WPA3-SAE [evidence/README.md:11-12](). 

For full technical details, see the respective child pages covering serial execution logs [evidence/serial_log_post_bypass.txt:1-8](), over-the-air packet captures [evidence/README.md:16-30](), and `hostapd` roundtrip state machine interactions [evidence/README.md:32-44]().

Sources: `evidence/README.md:1-51`, `evidence/serial_log_post_bypass.txt:1-9`

## Testing Topology Overview
The validation of `esp-idf-injection-ng` relies on a multi-tier observation pipeline. When the patched ESP32 transmits raw frames via `esp_wifi_80211_tx`, verification occurs at three distinct levels: on-device UART serial output, over-the-air radio frequency (RF) monitor-mode captures, and application-layer processing logs on a Linux-based WPA3 access point.

```mermaid
graph TD
    subgraph ESP32Emitter ["ESP32 Emitter (example/main.c)"]
        A[/"esp_wifi_80211_tx()"/] --> B["Patched libnet80211.a"]
        B --> C["Wi-Fi PHY / RF TX"]
    end
    subgraph MonitorCapture ["Monitor Capture (evidence/README.md)"]
        C -.->|"-7612U RF Capture-"| D["tshark / Wireshark"]
        D --> E["sae_injection_first_capture.pcap"]
    end
    subgraph HostapdDUT ["Hostapd DUT (evidence/README.md)"]
        C -.->|"-802.11 Frame-"| F["hostapd -dd (nl80211)"]
        F --> G["hostapd_v4_roundtrip.log"]
    end
    C --> H["serial_log_post_bypass.txt"]

    style ESP32Emitter fill:#fff,stroke:#333,stroke-width:2px
    style MonitorCapture fill:#fff,stroke:#333,stroke-width:2px
    style HostapdDUT fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `evidence/README.md:6-13`

## 4.1 Serial Log and ESP32 Output Verification
The serial output of the ESP32 provides immediate, on-device confirmation that the symbol-weaken bypass is active and that raw frames are passing through the Wi-Fi driver stack without triggering the stock whitelist check. Prior to patching, every injection attempt of blocked frame types (such as authentication or deauthentication frames) results in the error message `wifi:unsupport frame type: 0b0`. 

In the post-bypass logs, this error is entirely absent [evidence/README.md:46-51](). The firmware executes sequential transmission phases (V0 Deauth, V1 Open-Auth, V2 SAE Commit) yielding `ESP_OK` status codes on a consistent 4-second cadence [evidence/serial_log_post_bypass.txt:1-8]().

For details, see [Serial Log and ESP32 Output Verification](#4.1).

Sources: `evidence/README.md:46-51`, `evidence/serial_log_post_bypass.txt:1-9`

## 4.2 Over-the-Air Capture and tshark Analysis
To verify that frames leave the antenna and conform to 802.11 specifications, a separate Linux host equipped with a MediaTek MT7612U USB Wi-Fi adapter operates in monitor mode on channel 6 [evidence/README.md:6-10](). Using `tshark` and Wireshark with display filters targeting the demo's spoofed source MAC addresses (`wlan.sa[0:3] == 02:aa:bb`), capture files such as `sae_injection_first_capture.pcap` confirm the presence of authentication subtypes (`0x000b`) with specific algorithm fields (`alg=0` for Open System, `alg=3` for SAE) [evidence/README.md:16-30]().

For details, see [Over-the-Air Capture and tshark Analysis](#4.2).

Sources: `evidence/README.md:6-30`

## 4.3 Hostapd SAE Roundtrip Verification
Beyond passive RF capture, active protocol processing is evaluated using `hostapd_v4_roundtrip.log`. When a valid V4 SAE Commit frame (incorporating proper P-256 scalar and element constants) is injected toward a WPA3-SAE access point, `hostapd` intercepts the frame via `nl80211/MLME`, parses the scalar and element, computes the Password Element (PWE), derives the Diffie-Hellman shared secret, and transmits an authenticated SAE commit response back to the spoofed MAC address [evidence/README.md:32-44]().

For details, see [Hostapd SAE Roundtrip Verification](#4.3).

Sources: `evidence/README.md:32-44`

```mermaid
sequenceDiagram
    participant ESP as "ESP32 (example/main.c)"
    participant PHY as "Wi-Fi PHY / Air"
    participant HPD as "hostapd (nl80211)"

    ESP->>PHY: "esp_wifi_80211_tx(V4 SAE Commit)"
    PHY->>HPD: "NL80211_CMD_FRAME (Auth alg=3)"
    Note over HPD: "SAE Commit Parse (scalar=2, element=G)"
    Note over HPD: "PWE Derivation & DH Shared Secret"
    HPD->>PHY: "send_mlme (Auth Response fc=0xb0)"
    PHY->>ESP: "Response Received (ack=0)"
```
Sources: `evidence/README.md:32-44`

---

# Page: Serial Log and ESP32 Output Verification

# Serial Log and ESP32 Output Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evidence/README.md](evidence/README.md)
- [evidence/serial_log_post_bypass.txt](evidence/serial_log_post_bypass.txt)

</details>



This page documents the `evidence/serial_log_post_bypass.txt` artifact, detailing how the target firmware's UART output provides empirical verification that the symbol-weaken bypass is active [evidence/README.md:46-51](). It covers the elimination of the stock Wi-Fi driver error (`wifi:unsupport frame type: 0b0`), the sequential transmission phases (V0, V1, V2), the corresponding `ESP_OK` return codes from `esp_wifi_80211_tx()`, and the enforced 4-second execution cadence [evidence/serial_log_post_bypass.txt:1-8]().

## Serial Log Artifact and Bypass Confirmation

The primary diagnostic indicator that the symbol-weaken patch is successfully loaded and operational is the complete absence of the `wifi:unsupport frame type: 0b0` error message [evidence/README.md:46-51]() [evidence/serial_log_post_bypass.txt:1-2](). 

In an unpatched ESP-IDF environment, whenever an application invokes raw frame transmission using `esp_wifi_80211_tx()` with a frame type/subtype not present in the stock whitelist (such as management frames like Authentication or Deauthentication), the binary library `libnet80211.a` executes its internal sanity check function `ieee80211_raw_frame_sanity_check`. When this check fails, the Wi-Fi driver logs an error message to the serial console and rejects the packet before it reaches the MAC layer.

When `patch_libnet80211.sh` has been applied and the firmware is compiled with the application-level override, the weak symbol binding allows the linker to resolve calls to `ieee80211_raw_frame_sanity_check` using the user-defined function. Because the override bypasses the rigid whitelist validation, the error message is never generated, allowing arbitrary frame subtypes to proceed to transmission.

Sources: `evidence/serial_log_post_bypass.txt`, `evidence/README.md`

## Transmission Phases, Return Codes, and Timing Cadence

The serial log records a continuous loop of raw frame injection attempts categorized into distinct variants. Each variant is logged with its operational phase, spoofed source MAC address, payload length, and the return value of `esp_wifi_80211_tx()` [evidence/serial_log_post_bypass.txt:4-8]().

### Log Structure and Cadence Analysis

Examining the timestamped entries reveals a strict 4-second (4,000 ms) interval between successive transmission attempts:

1. **V0 Deauth Phase**: Triggered at timestamp `16722` ms, transmitting a control/management deauthentication frame (`len=26`) using source MAC `02:aa:bb:cc:dd:00` [evidence/serial_log_post_bypass.txt:4-5](). The API call returns `ESP_OK` [evidence/serial_log_post_bypass.txt:5]().
2. **V1 Open-Auth Phase**: Triggered 4 seconds later at timestamp `20722` ms, transmitting an Open System Authentication frame (`len=30`) using source MAC `02:aa:bb:cc:dd:01` [evidence/serial_log_post_bypass.txt:6-7](). The API call returns `ESP_OK` [evidence/serial_log_post_bypass.txt:7]().
3. **V2 SAE Commit Phase**: Triggered at timestamp `24722` ms, executing the bare SAE commit variant [evidence/serial_log_post_bypass.txt:8]().

```
+---------------------------------------------------------------------------------------------------+
|                                     Execution Flow & Logging                                      |
+---------------------------------------------------------------------------------------------------+

[AppLoop] --> (Call esp_wifi_80211_tx) ---> [libnet80211.a]
                                                   |
                                       (Patched Symbol Check)
                                                   |
                                                   v
[UART Serial Output] <------------------- [Driver TX Scheduler]
  I (16722) SAE-INJ-LAB: >>> Sending V0...
  I (16722) SAE-INJ-LAB:     esp_wifi_80211_tx() -> ESP_OK
```

Sources: `evidence/serial_log_post_bypass.txt`

## Verification Data Flow Diagram

The following diagram bridges the high-level operational phases observed in the serial log to the concrete underlying code entities within the ESP-IDF driver and application architecture.

```mermaid
sequenceDiagram
    participant App as "app_main"
    participant Sanity as "ieee80211_raw_frame_sanity_check"
    participant Driver as "esp_wifi_80211_tx"
    participant UART as "esp_log_write"

    App->>Driver: "esp_wifi_80211_tx(packet, len)"
    Driver->>Sanity: "Invoke sanity check (weak-to-strong resolution)"
    Sanity-->>Driver: "Return true (bypass whitelist enforcement)"
    Driver-->>App: "Return ESP_OK"
    App->>UART: "ESP_LOGI(TAG, "... -> ESP_OK")"
```

Sources: `evidence/serial_log_post_bypass.txt`, `evidence/README.md`

---

# Page: Over-the-Air Capture and tshark Analysis

# Over-the-Air Capture and tshark Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evidence/sae_injection_first_capture.pcap](evidence/sae_injection_first_capture.pcap)
- [evidence/tshark_injected_frames.txt](evidence/tshark_injected_frames.txt)

</details>



This page documents the empirical verification artifacts `evidence/sae_injection_first_capture.pcap` and `evidence/tshark_injected_frames.txt` [evidence/tshark_injected_frames.txt:1-29](). It covers the monitor-mode capture configuration using a MediaTek MT7612U wireless adapter on Wi-Fi channel 6, `tshark`/Wireshark filter expressions targeting spoofed MAC address prefixes (`02:aa:bb`), 802.11 management frame subtype identification (`0x000b` Authentication and `0x000c` Deauthentication), authentication algorithm fields (`alg=0` Open System, `alg=3` SAE), and the periodic 4-second frame injection lifecycle timing.

---

## 1. Capture Topology and Hardware Setup

To validate that raw 802.11 frames injected by the ESP32 bypass internal firmware sanity checks and propagate across the physical medium, an independent capture topology is deployed. A host running `tshark` utilizes a dual-band MediaTek MT7612U USB Wi-Fi adapter locked into monitor mode on wireless channel 6. 

The capture records raw IEEE 802.11 radio taps and management frames transmitted by the ESP32 device under test (DUT), interacting with an authentic access point (`40:a5:ef:5b:51:bb`). The resulting raw binary packet capture is stored in `evidence/sae_injection_first_capture.pcap` [evidence/sae_injection_first_capture.pcap:1-23](), and text-based filter extractions are preserved in `evidence/tshark_injected_frames.txt` [evidence/tshark_injected_frames.txt:1-29]().

```mermaid
graph TD
    subgraph "Hardware Topology"
        ESP32["ESP32 Emitter\n(esp-idf-injection-ng)"] -->|802.11 RF Channel 6| MT7612U["MediaTek MT7612U\n(Monitor Mode)"]
        AP["Access Point DUT\n(40:a5:ef:5b:51:bb)"] -->|802.11 RF Channel 6| MT7612U
    end

    subgraph "Capture Analysis Space"
        MT7612U -->|Raw Radio Tap| PCAP["evidence/sae_injection_first_capture.pcap"]
        PCAP -->|tshark CLI| TSTR["evidence/tshark_injected_frames.txt"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Diagram 1: Over-the-air capture topology bridging physical radio transmission to pcap and tshark analysis artifacts.*

Sources: `evidence/sae_injection_first_capture.pcap` [evidence/sae_injection_first_capture.pcap:1-23](), `evidence/tshark_injected_frames.txt` [evidence/tshark_injected_frames.txt:1-29]()

---

## 2. tshark Filter Expressions and Frame Subtype Identification

Analysis of the captured frames relies on specific `tshark` display filter expressions to isolate injected transmissions from ambient wireless noise. Because the example firmware uses a spoofed MAC address OUI of `02:aa:bb` [example/main/main.c](), engineers can isolate all emitted management frames using source address prefix filtering [evidence/tshark_injected_frames.txt:1-3]() (`wlan.sa[0:3] == 02:aa:bb`).

Conversely, observing replies from the target Access Point (`40:a5:ef:5b:51:bb`) directed back to the spoofed ESP32 MAC addresses utilizes destination address prefix filtering [evidence/tshark_injected_frames.txt:22-23]() (`wlan.sa == 40:a5:ef:5b:51:bb and wlan.da[0:3] == 02:aa:bb`).

```mermaid
graph TD
    subgraph "Packet Ingestion & Filtering"
        PktStream["Raw PCAP Stream\nevidence/sae_sae_injection_first_capture.pcap"] --> Filter1["tshark Filter:\nwlan.sa[0:3] == 02:aa:bb"]
        PktStream --> Filter2["tshark Filter:\nwlan.sa == 40:a5:ef:5b:51:bb and wlan.da[0:3] == 02:aa:bb"]
        
        Filter1 --> SubtypeCheck["Analyze Frame Subtype\nwlan.fc.type_subtype"]
        Filter2 --> ReplyCheck["Identify Device Reply\n0x000c Deauth / MLME"]

        SubtypeCheck -->|0x000b| AuthFrame["Authentication Frame\nCheck alg field"]
        AuthFrame --> Alg0["alg=0: Open System\n(V1 Frame)"]
        AuthFrame --> Alg3["alg=3: SAE WPA3\n(V2 / V3 Frames)"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Diagram 2: Logical filtering and field extraction pipeline mapping raw pcap frames to tshark analysis output.*

Key frame subtypes and fixed parameters observed in `evidence/tshark_injected_frames.txt` include:
- **Subtype `0x000b` (Authentication)**: Management frames sent by the ESP32. The fixed parameter `wlan.fixed.auth.alg` distinguishes between Open System authentication (`alg = 0`, seen from `02:aa:bb:cc:dd:01`) and WPA3 Simultaneous Authentication of Equals (`alg = 3`, seen from `02:aa:bb:cc:dd:02` and `02:aa:bb:cc:dd:03`) [evidence/tshark_injected_frames.txt:3-12]().
- **Subtype `0x000c` (Deauthentication)**: Management frames sent by the AP (`40:a5:ef:5b:51:bb`) in response to spoofed deauth packets (`02:aa:bb:cc:dd:00`) [evidence/tshark_injected_frames.txt:23-24]().

Sources: `evidence/tshark_injected_frames.txt` [evidence/tshark_injected_frames.txt:1-29]()

---

## 3. Periodic Injection Lifecycle and Timing

The `tshark` log demonstrates a strict periodic cadence enforced by the firmware execution loop. Frames are emitted sequentially across different spoofed MAC addresses at regular intervals [evidence/tshark_injected_frames.txt:5-20](). For instance, examining timestamps from `evidence/tshark_injected_frames.txt`:
- Frame `1639` (`02:aa:bb:cc:dd:01`, Open-Auth) occurs at `64.476502`s [evidence/tshark_injected_frames.txt:5]()
- Frame `1727` (`02:aa:bb:cc:dd:02`, SAE Commit bare) occurs at `68.476538`s [evidence/tshark_injected_frames.txt:6]() (exactly 4.0 seconds later).
- Frame `2142` (`02:aa:bb:cc:dd:03`, SAE Commit full) occurs at `88.475770`s [evidence/tshark_injected_frames.txt:9]().

This 4-second interval corresponds to the main application task iteration delay configured in the injection demo firmware, validating that the patched `ieee80211_raw_frame_sanity_check` function successfully passes custom management frames directly to the Wi-Fi MAC hardware without dropping or flagging unsupported frame types [patch/patch_libnet80211.sh]().

Sources: ` evidence/tshark_injected_frames.txt` [evidence/tshark_injected_frames.txt:5-20](), `patch/patch_libnet80211.sh` []()

---

# Page: Hostapd SAE Roundtrip Verification

# Hostapd SAE Roundtrip Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evidence/README.md](evidence/README.md)
- [evidence/hostapd_v4_roundtrip.log](evidence/hostapd_v4_roundtrip.log)

</details>



## Purpose and Scope

This page documents the verification of WPA3 Simultaneous Authentication of Equals (SAE) roundtrip processing using the `evidence/hostapd_v4_roundtrip.log` artifact [evidence/README.md:32-44](). It details how a hostile or injected V4 SAE Commit frame (crafted with valid P-256 elliptic curve constants where `scalar=2` and `element=G`) is ingested, queued, and semantically processed by a downstream `hostapd` Access Point running under Linux nl80211 [evidence/hostapd_v4_roundtrip.log:1-11](). Furthermore, it analyzes the resulting `send_mlme` response and the `ack=0` transmission status, confirming that while the Access Point fully parses and responds to the injected frame, the ESP32 emitter operates strictly as a transmit-only node [evidence/hostapd_v4_roundtrip.log:10-14]().

---

## 1. nl80211/MLME Event Flow and Frame Ingestion

When the ESP32 demo firmware injects the V4 SAE Commit frame, it traverses the wireless medium to the Linux host running `hostapd` in monitor/AP mode [evidence/README.md:6-12](). The kernel wireless subsystem (`nl80211`) captures the incoming frame and dispatches an MLME event up to user space [evidence/hostapd_v4_roundtrip.log:1-2]().

The event sequence begins with `NL80211_CMD_FRAME` (Event 59), identifying the destination address (DA) as the AP's BSSID (`40:a5:ef:5b:51:bb`) and the source address (SA) as the spoofed station MAC (`02:aa:bb:cc:dd:04`) [evidence/hostapd_v4_roundtrip.log:1-2](). The frame control field `fc=0xb0` indicates an 802.11 Authentication management frame (`WLAN_FC_STYPE_AUTH`) with subtype 11 [evidence/hostapd_v4_roundtrip.log:2]().

```mermaid
sequenceDiagram
    title "nl80211 and hostapd Event Flow for V4 SAE Ingestion"
    autonumber
    
    participant ESP32 as "ESP32Emitter(V4Frame)"
    participant Kernel as "LinuxKernel(nl80211)"
    participant Hostapd as "hostapd(DUT)"
    participant SAEQueue as "SAEQueue(Auth)"
    
    ESP32->>Kernel: "WLAN_FC_STYPE_AUTH (fc=0xb0)"
    Kernel->>Hostapd: "NL80211_CMD_FRAME (Event 59)"
    Hostapd->>SAEQueue: "SAE: Queue Authentication message"
    SAEQueue->>Hostapd: "Process SAE Commit (auth_alg=3, trans=1)"
```
*Sources: [evidence/README.md:6-12](), [evidence/hostapd_v4_roundtrip.log:1-5]()*

Upon receiving the frame descriptor, `hostapd` logs the authentication parameters (`auth_alg=3` for SAE, `auth_transaction=1` for the commit message, and `status_code=0`) [evidence/hostapd_v4_roundtrip.log:3](). Instead of dropping the frame—which would happen if the MAC layer or whitelist rejected it—`hostapd` queues the authentication message for cryptographic processing [evidence/hostapd_v4_roundtrip.log:4-5]().

---

## 2. Cryptographic Processing and PWE Reuse

Once dequeued, the SAE state machine inside `hostapd` begins parsing the commit message payload containing the V4 parameters (`scalar=2` and `element=G` as valid P-256 elliptic curve points) [evidence/README.md:32-37](), [evidence/hostapd_v4_roundtrip.log:6]().

The log entries illustrate the internal state machine transitions and key exchange mechanics:

1. **State Transition & PWE Reuse**: `hostapd` records `SAE: State Committed -> Nothing for peer 02:aa:bb:cc:dd:04 (Allow previous password-element (PWE) to be reused)` [evidence/hostapd_v4_roundtrip.log:7](). This allows the state engine to process incoming commit transactions from the same spoofed MAC address without forcing an immediate teardown [evidence/hostapd_v4_roundtrip.log:7]().
2. **Commit Parsing**: The peer's commit-scalar and commit-element (x and y coordinates) are successfully unpacked and validated against the negotiated finite cyclic group [evidence/README.md:36-37](), [evidence/hostapd_v4_roundtrip.log:6-8]().
3. **Shared Secret Derivation**: `hostapd` computes its own commit-scalar and commit-element, enabling the derivation of the Diffie-Hellman shared secret (`SAE: k - hexdump`) [evidence/README.md:37-39]().

```mermaid
graph TD
    subgraph "hostapd SAE State Machine"
        A["RX Commit Frame"] --> B["SAE State: Committed -> Nothing"]
        B --> C["Allow PWE Reuse"]
        C --> D["Derive Diffie-Hellman Shared Secret (k)"]
        D --> E["Generate AP Commit Response"]
        E --> F["nl80211: send_mlme Response"]
    end
```
*Sources: [evidence/README.md:32-41](), [evidence/hostapd_v4_roundtrip.log:6-11]()*

---

## 3. Response Transmission and Unacknowledged Status (`ack=0`)

After generating the cryptographic response, `hostapd` instructs the kernel to transmit an authentication reply back to the ESP32's spoofed source MAC (`02:aa:bb:cc:dd:04`) [evidence/hostapd_v4_roundtrip.log:9-11]().

```
1790980724.720525: authentication reply: STA=02:aa:bb:cc:dd:04 auth_alg=3 auth_transaction=1 resp=0 (IE len=98) (dbg=sae-send-commit)
1790980724.720531: nl80211: send_mlme - da=02:aa:bb:cc:dd:04 noack=0 freq=0 no_cck=0 offchanok=0 wait_time=0 no_encrypt=0 fc=0xb0 (WLAN_FC_STYPE_AUTH) nlmode=3
1790980724.720672: SAE: State Nothing -> Committed for peer 02:aa:bb:cc:dd:04 (Sent Commit)
```
*Sources: [evidence/hostapd_v4_roundtrip.log:9-11]*

However, because the ESP32 demo firmware is configured strictly as a transmit-only node (injecting frames in a 4-second loop without maintaining an active RX parser or hardware acknowledgement state for reply packets), the transmission encounters a timeout waiting for an 802.11 ACK [evidence/hostapd_v4_roundtrip.log:12-14]():

```
1790980727.582912: nl80211: MLME event 60 (NL80211_CMD_FRAME_TX_STATUS) on wlan1(40:a5:ef:5b:51:bb) A1=02:aa:bb:cc:dd:04 A2=40:a5:ef:5b:51:bb
1790980727.582929: nl80211: Frame TX status event A1=02:aa:bb:cc:dd:04 stype=11 cookie=0x63 ack=0
1790980727.582945: wlan1: STA 02:aa:bb:cc:dd:04 IEEE 802.11: did not acknowledge authentication response
```
*Sources: [evidence/hostapd_v4_roundtrip.log:12-14]*

This `ack=0` status confirms an asymmetric interaction pattern: the ESP32 successfully injects protocol-conforming WPA3-SAE frames that force the target AP to allocate resources, compute cryptographic parameters, and reply, while the ESP32 itself remains completely decoupled from the return path [evidence/README.md:32-44](), [evidence/hostapd_v4_roundtrip.log:1-40]().

Sources:
- [evidence/README.md]()
- [evidence/hostapd_v4_roundtrip.log]()

---

# Page: Caveats, Limitations, and Ethical Use

# Caveats, Limitations, and Ethical Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/esp32_raw_tx_report.pdf](docs/esp32_raw_tx_report.pdf)

</details>



This page provides a high-level overview of the operational caveats, hardware/firmware constraints, and ethical guidelines governing the use of `esp-idf-injection-ng`. While the `patch/patch_libnet80211.sh` script successfully bypasses the frame-type whitelist enforced by Espressif's libnet80211 binary blob, downstream hardware and software layers continue to enforce strict timing, state, and legal boundaries. 

For comprehensive technical analysis and legal frameworks, refer to the child pages:
- [Technical Limitations and Downstream Constraints](#5.1)
- [Ethical Use and Legal Considerations](#5.2)

Sources: [README.md:1-139]()

---

## 5.1 Technical Limitations and Downstream Constraints

Although `patch/patch_libnet80211.sh` converts `ieee80211_raw_frame_sanity_check` from a strong symbol (`T`) to a weak symbol (`W`) allowing application-level overrides [README.md:37-40](), developers must be aware of several hard constraints imposed by the ESP32 hardware architecture and Espressif's firmware stack:

- **Downstream Hardware and State Enforcement:** The Wi-Fi MAC hardware, MAC Sublayer Management Entity (MLME) state machine, and internal TX scheduler continue to enforce state and timing restrictions [README.md:110-112](). Management frames inject reliably, but control frames (`RTS`, `CTS`, `ACK`) often violate strict SIFS (Short Interframe Space) timing deadlines when driven from user space [README.md:112-115]().
- **Content Fuzzing vs. Protocol Interactions:** Timing constraints dictate that raw injection is highly effective for content fuzzing and stateless frame transmission, whereas maintaining synchronous, time-sensitive protocol interactions requires careful handling [README.md:115-117]().
- **Global IDF Modification Scope:** The patch modifies `libnet80211.a` directly inside the active ESP-IDF installation directory (`$IDF_PATH`), meaning every project compiled against that IDF instance inherits the injection capability until reverted via `bash patch/patch_libnet80211.sh --revert` [README.md:52-64](), [README.md:117-120]().
- **TX-Only Scope:** The bypass applies strictly to transmission (`esp_wifi_80211_tx()`). Receiver monitor mode and promiscuous packet capture function natively without any modifications [README.md:120-122]().
- **Tested Platforms:** The mechanism has been validated on ESP-IDF `v6.1-dev` targeting the classic ESP32 architecture [README.md:122-124]().

### Diagram: Downstream Constraints and Architecture Flow

The following diagram bridges natural language concepts of packet injection to the concrete codebase entities and hardware boundaries:

```mermaid
graph TD
    UserApp["User Application (example/main/main.c)"] -->|Calls| TxFunc["esp_wifi_80211_tx()"]
    TxFunc --> Override["Overridden ieee80211_raw_frame_sanity_check()"]
    Override -->|Patched Weak Symbol| Blob["libnet80211.a (esp_wifi/lib/esp32/)"]
    Blob --> HardwareMAC["ESP32 Wi-Fi MAC Hardware"]
    
    subgraph "Enforced Constraints"
        HardwareMAC --> MLME["MLME State Machine Enforcement"]
        HardwareMAC --> Sched["TX Scheduler & SIFS Timing"]
        Sched -->|Violation Risk| ControlFrames["Control Frames (RTS/CTS/ACK)"]
        Sched -->|Reliable| MgmtFrames["Management Frames (Auth/Deauth/SAE)"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 5.1: Flow from application-level transmission through the patched symbol boundary to hardware-enforced MAC and MLME constraints.*

For detailed analysis of symbol binding mechanics, SIFS timing measurements, and stack interactions, see [Technical Limitations and Downstream Constraints](#5.1).

Sources: [README.md:37-124](), [patch/patch_libnet80211.sh:1-59]()

---

## 5.2 Ethical Use and Legal Considerations

The capability to inject arbitrary 802.11 management and control frames introduces significant potential for both security research and malicious disruption [README.md:126-130](). 

- **Authorized Scope Only:** This software must only be operated against wireless networks and devices owned by the tester or those for which explicit, written authorization has been granted [README.md:130-133](). Unauthorized transmission against third-party infrastructure violates legal statutes in most global jurisdictions [README.md:133-134]().
- **Research Context:** The primary motivation for developing this patch is academic research—specifically side-channel analysis of WPA3 Simultaneous Authentication of Equals (SAE) handshakes—conducted within an isolated laboratory environment [README.md:128-138]().
- **Licensing:** Distributed under the MIT License, the software carries no warranty, placing full legal and ethical responsibility upon the end user for compliance with local regulations [README.md:20]().

### Diagram: Ethical and Operational Boundaries

```mermaid
graph TD
    CodeBase["esp-idf-injection-ng (MIT License)"] --> Research["Academic Research (WPA3-SAE Thesis)"]
    CodeBase --> Lab["Isolated Laboratory Environment (NHSM Algiers)"]
    
    Research --> Compliance{Authorized Scope?}
    Compliance -->|Yes| Authorized["Defensive Testing & Protocol Fuzzing"]
    Compliance -->|No| Prohibited["Illegal Transmission / Deauth Storms (Prohibited)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 5.2: Operational boundaries separating authorized academic research from unauthorized adversarial use.*

For comprehensive legal guidelines, institutional context, and licensing terms, see [Ethical Use and Legal Considerations](#5.2).

Sources: [README.md:20](), [README.md:126-139]()

---

# Page: Technical Limitations and Downstream Constraints

# Technical Limitations and Downstream Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/esp32_raw_tx_report.pdf](docs/esp32_raw_tx_report.pdf)

</details>



## Purpose and Scope

The `patch/patch_libnet80211.sh` utility removes the software whitelist enforcement implemented by `ieee80211_raw_frame_sanity_check` [README.md:108-111](). However, bypassing this single validation check does not grant unfettered control over the physical medium. Frame transmission remains bound by lower-level hardware blocks, embedded firmware state machines, scheduling latencies, and strict IEEE 802.11 timing intervals. This page details the architectural constraints that persist after applying the patch, contrasting asynchronous content injection against time-critical protocol interactions.

Sources: `README.md:108-116` [README.md:108-116]()

---

## MAC Hardware Restrictions and Firmware Gates

Even when an arbitrary frame successfully bypasses software sanity checks via `esp_wifi_80211_tx()`, the underlying Wi-Fi MAC hardware and Espressif's proprietary binary blobs enforce internal structural validation [README.md:108-111](). The ESP32 Wi-Fi hardware peripheral expects specific frame headers, valid duration fields, and correct FCS generation configurations. 

```mermaid
graph TD
    subgraph "Application Space"
        A["AppCodeCall:esp_wifi_80211_tx"] --> B["BypassedSanity:ieee80211_raw_frame_sanity_check"]
    end
    subgraph "Firmware and Driver Space"
        B --> C["DriverLayer:ieee80211_output"]
        C --> D["FirmwareScheduler:tx_queue"]
    end
    subgraph "Hardware MAC Space"
        D --> E["HardwareMAC:mac_hw_tx_engine"]
        E --> F["PhysicalMedium:air_interface"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Transmission pipeline showing application entry points and hardware MAC boundaries.*

Sources: `README.md:1-125` [README.md:1-125]()

---

## MLME State Machine Enforcement

The MAC Layer Management Entity (MLME) maintains internal state variables tracking associations, authentications, and power save modes. While raw frame injection permits transmitting management subtypes like Authentication (`subtype 11`) and Deauthentication (`subtype 12`) [README.md:104](), the local MLME state machine does not automatically transition based on injected frames. 

If an application injects a raw Association Request without coordinating state expectations inside the ESP-IDF driver, the local firmware state variables diverge from the over-the-air state, causing firmware-level drops or ignored responses.

Sources: `README.md:100-116` [README.md:100-116]()

---

## TX Scheduler Timing and SIFS Deadline Violations

Control frames such as `RTS`, `CTS`, and `ACK` require deterministic, microsecond-accurate transmission schedules to respect the Short Interframe Space (SIFS) interval mandated by the IEEE 802.11 standard [README.md:108-116](). 

```mermaid
graph TD
    subgraph "User Space Execution"
        U1["AppTask:xTaskCreate"] --> U2["API:esp_wifi_80211_tx"]
    end
    subgraph "RTOS and Driver Latency"
        U2 --> R1["FreeRTOS:vTaskDelay_ContextSwitch"]
        R1 --> R2["DriverQueue:ieee80211_output"]
    end
    subgraph "Hardware Transmission"
        R2 --> H1["HardwareMAC:transmit_trigger"]
    end
    
    U1 -.->|"High Jitter (Milliseconds)"| H1

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Execution path from application task to hardware transmission, highlighting RTOS context-switch overhead.*

Because `esp_wifi_80211_tx()` executes within a FreeRTOS multitasking environment, task scheduling jitter, interrupt latencies, and driver queueing introduce delays measured in milliseconds. Consequently, injected control frames routinely violate SIFS deadlines [README.md:108-116](). While the frames do egress onto the physical medium, receiving stations typically discard them as late or out-of-window [README.md:108-116]().

Sources: `README.md:108-116` [README.md:108-116]()

---

## Content Fuzzing vs. Protocol-Conforming Interactions

Due to the timing constraints outlined above, use cases bifurcate into two distinct operational categories:

1. **Content Fuzzing (Timing-Irrelevant):**
   * *Mechanism:* Injecting malformed headers, out-of-spec scalar/element values (e.g., V3 SAE Commit malformed frames in `example/main/main.c`), or randomized payloads where the exact microsecond of arrival does not matter [README.md:108-116]().
   * *Outcome:* Highly reliable. The receiving device processes the frame content immediately upon receipt, making this ideal for vulnerability research and side-channel analysis (such as WPA3-SAE parameter evaluation) [README.md:16-18]().

2. **Protocol-Conforming Interactions (Timing-Critical):**
   * *Mechanism:* Attempting bidirectional synchronous handshakes or control-response sequences (like immediate `ACK` responses to incoming data) that require deterministic sub-millisecond turnaround [README.md:108-116]().
   * *Outcome:* Unreliable or impossible via direct application-layer injection, as software-driven TX scheduling cannot reliably meet strict inter-frame timing windows [README.md:108-116]().

Sources: `README.md:16-18` [README.md:16-18](), `README.md:108-116` [README.md:108-116]()

---

# Page: Ethical Use and Legal Considerations

# Ethical Use and Legal Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page outlines the ethical guidelines, legal responsibilities, academic context, and licensing terms associated with `esp-idf-injection-ng`. Because raw 802.11 frame injection alters standard Wi-Fi protocol behavior and enables the transmission of arbitrary management and control frames, strict adherence to ethical boundaries and local regulations is mandatory for anyone utilizing or modifying this software.

---

## 1. Operational Scope and Ethical Guidelines

The capability to inject raw frames—such as Authentication subtype `11` (`SAE Commit`) or Deauthentication frames—grants low-level access to the wireless medium that bypasses standard stack limitations. Consequently, use of this tool must be strictly confined to authorized testing environments.

* **Authorized Networks Only:** Operators must only execute firmware built with `esp-idf-injection-ng` against Wi-Fi networks, access points, and client devices that they personally own or maintain explicit, written authorization to test [README.md:126-135]().
* **Prohibition of Unauthorized Interference:** Deploying raw frame injection tools against third-party wireless infrastructure without prior consent violates ethical hacking standards and network integrity policies.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["EthicalGuidelines"] --> B["OwnedInfrastructure"]
        A --> C["ExplicitAuthorization"]
    end
    subgraph "CodeEntitySpace"
        B --> D["example/main/main.c"]
        C --> E["patch/patch_libnet80211.sh"]
    end
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
```
*Sources: [README.md:126-135](), [example/main/main.c](), [patch/patch_libnet80211.sh]()*

---

## 2. Legal Implications and Jurisdictional Warnings

Transmitting unauthorized radio frequency signals or injecting management frames into wireless networks governed by public telecommunications laws carries significant legal risks.

* **Statutory Compliance:** In the vast majority of jurisdictions, unauthorized frame injection, deauthentication attacks, and active over-the-air interference violate telecommunications acts, computer fraud statutes, and electronic communications privacy laws.
* **Liability Disclaimer:** The software is provided without warranties of any kind, and users assume complete legal and civil liability for any regulatory infractions or network disruptions caused by deploying modified `libnet80211.a` archives [LICENSE:15-21]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        F["LegalLiability"] --> G["TelecommunicationsLawViolation"]
        F --> H["UnauthorizedInterference"]
    end
    subgraph "CodeEntitySpace"
        G --> I["LICENSE"]
        H --> J["docs/esp32_raw_tx_report.pdf"]
    end

    style F fill:#none
    style G fill:#none
    style H fill:#none
    style I fill:#none
    style J fill:#none
```
*Sources: [LICENSE:15-21](), [README.md:126-135](), [docs/esp32_raw_tx_report.pdf]()*

---

## 3. Academic Research Context

`esp-idf-injection-ng` was developed to support controlled cryptographic and side-channel research where stock ESP-IDF firmware artificially restricts frame types [README.md:1-18](). 

* **Institutional Setting:** The research and engineering methodology documented in this repository were conducted within an isolated laboratory context at **NHSM (National Higher School of Computer Science), Algiers** [README.md:136-138]().
* **Research Focus:** The primary academic motivation involves investigating WPA3-Simultaneous Authentication of Equals (SAE) handshake exchanges, side-channel measurements, and protocol robustness analyses that require precise construction and transmission of `SAE Commit` frames (`MGMT` subtype 11) [README.md:16-18]().

---

## 4. Licensing Terms (MIT License)

The software is distributed under the terms of the **MIT License**, permitting free use, modification, and distribution under the condition that copyright and permission notices are retained [LICENSE:1-21]().

| License Clause | Scope & Application |
| :--- | :--- |
| **Permissions** | Commercial use, modification, distribution, and private use of codebases like `patch/patch_libnet80211.sh` and `example/` [LICENSE:5-10]() |
| **Conditions** | The original copyright notice (`Copyright (c) 2026 Mehdi Mansour`) and permission notice must be included in all copies or substantial portions of the software [LICENSE:3-13]() |
| **Limitations** | Provided `AS IS`, without warranty of any kind, merchantability, or fitness for a particular purpose [LICENSE:15-21]() |

*Sources: [LICENSE:1-21](), [README.md:1-3]() *

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/esp32_raw_tx_report.pdf](docs/esp32_raw_tx_report.pdf)
- [evidence/README.md](evidence/README.md)
- [example/main/main.c](example/main/main.c)
- [patch/patch_libnet80211.sh](patch/patch_libnet80211.sh)

</details>



## Purpose and Scope
This page defines codebase-specific terms, abbreviations, jargon, and domain concepts used throughout the `esp-idf-injection-ng` project. It is intended to serve as a quick-reference onboarding guide for engineers exploring the raw 802.11 frame injection bypass mechanism, patching scripts, and demo firmware. Every defined term includes explicit file paths, function names, and line references.

Sources: [`README.md:1-167`](), [`patch/patch_libnet80211.sh:1-60`](), [`example/main/main.c:1-176`](), [`evidence/README.md:1-52`]()

---

## Core System Terms and Code Symbols

### `ieee80211_raw_frame_sanity_check`
The core validation function inside Espressif's proprietary Wi-Fi library blob (`libnet80211.a`) that enforces a strict whitelist on transmitted 802.11 frames. In ESP-IDF v5 and v6, this symbol's binding is `STRONG` (`T`), causing link-time multiple-definition errors if overridden directly. The patch script converts it to `WEAK` (`W`), allowing a strong user-defined replacement in application code to intercept and bypass the whitelist check entirely.
* Code Pointer: `example/main/main.c:43-45`
* Patch Reference: `patch/patch_libnet80211.sh:54`
* Background Reference: `README.md:25-28`

### `esp_wifi_80211_tx`
The official ESP-IDF API function used by applications to transmit raw 802.11 frames over the air. When called, it invokes internal stack functions that route through `ieee80211_raw_frame_sanity_check`.
* Code Pointer: `example/main/main.c:15`
* Documentation Reference: `README.md:6`

### `libnet80211.a`
The closed-source binary archive shipped with ESP-IDF (`components/esp_wifi/lib/esp32/libnet80211.a`) that implements core 802.11 MAC layer operations, frame validation, and state machine logic. It contains the object file `ieee80211_output.o`.
* File Path: `patch/patch_libnet80211.sh:24`
* Reference: `README.md:7`

### `--weaken-symbol`
A flag passed to the GNU binutils `objcopy` utility (`xtensa-esp32-elf-objcopy`) that changes a specific global symbol's binding from `STRONG` (`T`) to `WEAK` (`W`). This is the foundational technique used by the patch script to enable strong-to-weak linker overriding of `ieee80211_raw_frame_sanity_check`.
* Command Reference: `patch/patch_libnet80211.sh:54`
* Analysis Reference: `README.md:37-40`

Sources: [`README.md:6-40`](), [`patch/patch_libnet80211.sh:24-54`](), [`example/main/main.c:15-45`]()

---

## Natural Language Space to Code Entity Mapping

The following diagram bridges high-level architectural concepts and natural language descriptions to their exact code entities within the repository.

```mermaid
graph TD
    A[""The Whitelist Gate""] --> B[""ieee80211_raw_frame_sanity_check""]
    C[""Raw TX API""] --> D[""esp_wifi_80211_tx""]
    E[""Proprietary Binary Archive""] --> F[""libnet80211.a""]
    G[""Patch Automation Script""] --> H[""patch_libnet80211.sh""]
    I[""Demo Firmware Main Entry""] --> J[""app_main""]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```

Sources: [`README.md:3-35`](), [`patch/patch_libnet80211.sh:2-54`](), [`example/main/main.c:43-133`]()

---

## Patching Pipeline and Toolchain Terminology

### `patch_libnet80211.sh`
The automation script responsible for backing up, extracting, modifying, and re-archiving `libnet80211.a`. It performs environment detection, workspace isolation using `mktemp`, symbol binding verification via `nm`, and re-archiving via `ar`.
* File Path: `patch/patch_libnet80211.sh:1-60`
* CLI Usage: `README.md:52-64`

### `xtensa-esp32-elf-nm` / `xtensa-esp32-elf-objcopy`
Xtensa toolchain utilities used to inspect symbol binding tables (`nm`) and manipulate symbol visibility and attributes (`objcopy`). Used extensively during installation and verification steps.
* Command Reference: `README.md:55-56`
* Script Variables: `patch/patch_libnet80211.sh:25-26`

### `libnet80211.a.bak`
The backup archive created automatically by the patch script on its initial execution. Used by the `--revert` flag to restore the stock ESP-IDF binary.
* Code Pointer: `patch/patch_libnet80211.sh:42`
* Revert Logic: `patch/patch_libnet80211.sh:31-37`

Sources: [`README.md:51-66`](), [`patch/patch_libnet80211.sh:1-60`]()

---

## Patch Pipeline Flow and Code Entities

The following diagram illustrates the data flow and toolchain commands involved in modifying the binary archive during execution of the patch script.

```mermaid
graph TD
    Start[""User Execution: bash patch/patch_libnet80211.sh""] --> CheckBackup[""Check/Create backup: libnet80211.a.bak""]
    CheckBackup --> Extract[""Extract Object: ar x libnet80211.a ieee80211_output.o""]
    Extract --> Inspect[""Inspect Binding: xtensa-esp32-elf-nm ieee80211_output.o""]
    Inspect --> Weaken[""Modify Binding: xtensa-esp32-elf-objcopy --weaken-symbol""]
    Weaken --> Archive[""Re-archive: ar r libnet80211.a ieee80211_output.o""]
    Archive --> End[""Patch Complete (Symbol T -> W)""]

    style Start fill:none,stroke:#000,stroke-width:2px
    style CheckBackup fill:none,stroke:#000,stroke-width:2px
    style Extract fill:none,stroke:#000,stroke-width:2px
    style Inspect fill:none,stroke:#000,stroke-width:2px
    style Weaken fill:none,stroke:#000,stroke-width:2px
    style Archive fill:none,stroke:#000,stroke-width:2px
    style End fill:none,stroke:#000,stroke-width:2px
```

Sources: [`patch/patch_libnet80211.sh:22-60`]()

---

## Frame Variants and Domain Terminology

### Frame Variants (V0–V4)
Experimental payloads cycled through by the demo firmware (`example/`) every 4 seconds to test distinct 802.11 management and control frame types against an access point:
* **V0 Deauth**: Control/Management deauthentication frame with reason code 7.
* **V1 Open-Auth**: Open-system authentication frame (`alg=0`).
* **V2 SAE-Commit Bare**: SAE authentication frame (`alg=3`) containing only the finite cyclic group ID without scalar or element fields.
* **V3 SAE-Commit Full (Malformed)**: SAE authentication frame with placeholder scalar and element buffers.
* **V4 SAE-Commit Valid**: SAE authentication frame containing syntactically valid P-256 curve parameters (scalar = 2, element = G).
* Code Pointers: `example/main/main.c:23-30`, `example/main/main.c:60-118`

### `TARGET_CHANNEL` / `TARGET_BSSID`
Preprocessor configuration macros defined in `main.c` that specify the operating radio channel (Channel 6) and the target Access Point BSSID (`40:a5:ef:5b:51:bb`) for testing and over-the-air capture correlation.
* Code Pointers: `example/main/main.c:32-33`
* Evidence Context: `evidence/README.md:6-12`

Sources: [`example/main/main.c:23-118`](), [`evidence/README.md:6-45`]()