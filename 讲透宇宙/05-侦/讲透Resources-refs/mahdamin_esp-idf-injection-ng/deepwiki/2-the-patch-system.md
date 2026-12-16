<!-- source: DeepWiki mcp.deepwiki.com · repo mahdamin/esp-idf-injection-ng · page 2 The Patch System · fetched 2026-11-16 -->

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

