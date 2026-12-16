<!-- source: DeepWiki mcp.deepwiki.com · repo mahdamin/esp-idf-injection-ng · page 1 Project Overview · fetched 2026-11-16 -->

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

