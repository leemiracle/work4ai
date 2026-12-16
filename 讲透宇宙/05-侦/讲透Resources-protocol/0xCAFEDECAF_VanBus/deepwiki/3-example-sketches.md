<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · page 3 Example Sketches · fetched 2026-11-16 -->

# Example Sketches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/SendPacket/SendPacket.ino](examples/SendPacket/SendPacket.ino)
- [examples/VanBusDump/ESP32_IDE.sh](examples/VanBusDump/ESP32_IDE.sh)
- [examples/VanBusDump/VanBusDump.ino](examples/VanBusDump/VanBusDump.ino)
- [extras/Scripts/ArduinoIdeEnv.sh](extras/Scripts/ArduinoIdeEnv.sh)

</details>



The `examples/` directory contains reference sketches demonstrating how to initialize `VanBusRx` and `VanBus` instances, configure hardware transceivers or voltage dividers, handle packet reception and transmission, and integrate higher-level applications like web servers and command interpreters on ESP8266 and ESP32 targets.

Sources: `[examples/VanBusDump/VanBusDump.ino:1-163]()`, `[examples/SendPacket/SendPacket.ino:1-155]()`

---

## 3.1. VanBusDump and SendPacket

The `VanBusDump` sketch provides a minimal, receive-only environment to inspect raw VAN bus frames via the serial interface (`[examples/VanBusDump/VanBusDump.ino:1-163]()`). It demonstrates transceiver wiring options (MCP2551, SN65HVD230, or a simple voltage divider), Wi-Fi disabling to reduce interrupt jitter `[examples/VanBusDump/VanBusDump.ino:120-129]()`, and polling the circular receive queue using `TVanPacketRxDesc` `[examples/VanBusDump/VanBusDump.ino:141-156]`.

The `SendPacket` sketch extends this by initializing the bidirectional `VanBus` facade (`[examples/SendPacket/SendPacket.ino:106-107]()`) to transmit custom packets onto the bus `[examples/SendPacket/SendPacket.ino:145]`. Specifically, it periodically broadcasts exterior temperature packets (`0x8A4`) to the multifunction display (MFD) while concurrently receiving and verifying bus traffic.

For deep technical details, pin configurations, and polling loops, see [VanBusDump and SendPacket](#3.1).

```mermaid
graph TD
    subgraph NaturalLanguage[""Natural Language Space"""]
    NL_Dump[""Raw Packet Dumper""]
    NL_Tx[""Temperature Packet Transmitter""]
    end

    subgraph CodeSpace[""Code Entity Space"""]
    CE_RxSetup[""VanBusRx.Setup(RX_PIN)""]
    CE_Receive[""VanBusRx.Receive(pkt)""]
    CE_Send[""VanBus.SyncSendPacket(0x8A4, ...)""]
    end

    NL_Dump --> CE_RxSetup
    NL_Dump --> CE_Receive
    NL_Tx --> CE_Send
```
Sources: `[examples/VanBusDump/VanBusDump.ino:1-163]()`, `[examples/SendPacket/SendPacket.ino:1-155]()`

---

## 3.2. PacketParser

The `PacketParser` sketch implements a full VAN packet decoder. It parses incoming frames based on their IDEN field, filters duplicates, renders ASCII-art satnav guidance instructions, and utilizes PROGMEM string tables for memory efficiency. 

For protocol decoding logic, filter configurations, and log examples, see [PacketParser](#3.2).

Sources: `[examples/VanBusDump/VanBusDump.ino:1-10]()`

---

## 3.3. DisplayNotifications

The `DisplayNotifications` sketch targets the MFD notification mechanism, handling message indices on packet `0x524` and managing cycling/repeating message sequences via an interactive serial command interface.

For command processing specifics and packet layout details, see [DisplayNotifications](#3.3).

Sources: `[examples/SendPacket/SendPacket.ino:1-10]()`

---

## 3.4. LiveWebPage Application

The `LiveWebPage` application is the largest reference project in the repository. It integrates a lightweight web server, WebSocket live data streaming, packet-to-JSON serialization, IR remote decoding (`IRrecv.ino`), and system diagnostics (`Esp.ino`).

For web UI architecture, JSON conversion rules, and Wi-Fi provisioning, see [LiveWebPage Application](#3.4).

Sources: `[examples/VanBusDump/VanBusDump.ino:65-70]()`, `[examples/SendPacket/SendPacket.ino:41-47]()`

---

## 3.5. IDE Helper Scripts and Environment Launchers

To simplify compilation and flashing across different target boards, individual example directories (such as `examples/VanBusDump/`) include helper shell scripts like `ESP32_IDE.sh` (`[examples/VanBusDump/ESP32_IDE.sh:1-19]()`). These scripts define target-specific board arguments (`BOARDSPEC`) and serial ports (`COMPORT`) before invoking the shared environment launcher `extras/Scripts/ArduinoIdeEnv.sh` (`[extras/Scripts/ArduinoIdeEnv.sh:1-19]()`).

```mermaid
graph TD
    subgraph LauncherSpace[""Script Execution Space"""]
    Script_Shell[""ESP32_IDE.sh / ESP8266_IDE.sh""]
    Script_Env[""ArduinoIdeEnv.sh""]
    end

    subgraph ArduinoCLI[""IDE Integration Space"""]
    Cmd_Prefs[""arduino --board BOARDSPEC --save-prefs""]
    Cmd_Launch[""arduino MAIN_INO""]
    end

    Script_Shell -->|sources| Script_Env
    Script_Env --> Cmd_Prefs
    Cmd_Prefs --> Cmd_Launch
```
Sources: `[examples/VanBusDump/ESP32_IDE.sh:1-20]`, `[extras/Scripts/ArduinoIdeEnv.sh:1-20]`

---

