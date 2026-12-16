<!-- source: DeepWiki mcp.deepwiki.com · repo mahdamin/esp-idf-injection-ng · page 4 Verification Evidence · fetched 2026-11-16 -->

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

