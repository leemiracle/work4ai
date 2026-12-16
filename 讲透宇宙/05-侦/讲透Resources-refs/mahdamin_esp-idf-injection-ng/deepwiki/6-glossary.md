<!-- source: DeepWiki mcp.deepwiki.com · repo mahdamin/esp-idf-injection-ng · page 6 Glossary · fetched 2026-11-16 -->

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