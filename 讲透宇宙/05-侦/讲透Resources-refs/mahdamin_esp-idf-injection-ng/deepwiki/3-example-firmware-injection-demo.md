<!-- source: DeepWiki mcp.deepwiki.com · repo mahdamin/esp-idf-injection-ng · page 3 Example Firmware (injection_demo) · fetched 2026-11-16 -->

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

