<!-- source: DeepWiki mcp.deepwiki.com · repo Bouni/max-cube-protocol · page 4 Reading Cube State · fetched 2026-11-16 -->

# Reading Cube State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C-Message.md](C-Message.md)
- [L-Message.md](L-Message.md)
- [M-Message.md](M-Message.md)

</details>



## Purpose and Scope

The purpose of this section is to provide a high-level overview of incoming telemetry, configuration, and structural messages transmitted by the MAX! Cube gateway. Upon establishing a TCP connection or issuing query commands, the Cube broadcasts a sequence of standardized ASCII-framed messages (`C`, `L`, `M`, and `H`) that describe the complete network topology, individual device configurations, and real-time operational states. 

This page serves as a parent guide introducing these message categories. Deep technical breakdowns, byte offsets, and bitfield interpretations are delegated to the respective child pages.

Sources: [`L-Message.md:1-5()`](), [`C-Message.md:5-13()`], [`M-Message.md:19-27()`](), [`M-Message.md:50-51()`](), [`H-Message.md:1-10`]* *(implied)*

---

### Diagram: Cube State Ingestion Flow

Title: "Cube State Message Ingestion Architecture"

```mermaid
graph TD
    CubeGateway["Cube Gateway TCP Connection"] --> HMsg["H Message (Hello / Handshake)"]
    CubeGateway --> MMsg["M Message (Metadata / Rooms)"]
    CubeGateway --> CMsg["C Message (Device Configuration)"]
    CubeGateway --> LMsg["L Message (Device List & Status)"]

    HMsg --> HSub["4.4 H Message Details"]
    MMsg --> MSub["4.3 M Message Details"]
    CMsg --> CSub["4.1 C Message Details"]
    LMsg --> LSub["4.2 L Message Details"]
```
Sources: [`L-Message.md:1-5()`](), [`C-Message.md:5-13()`](), [`M-Message.md:19-27()`](), [`H-Message.md:1-10`]*

---

## 4.1 C Message — Device Configuration

The `C` message provides byte-level configuration blocks for the Cube itself and connected peripheral devices such as heating thermostats, wall thermostats, and eco switches. It details parameters such as comfort and eco temperatures, window-open thresholds, valve settings, decalcification schedules, and complete weekly heating programs.

For full technical specifications, byte offsets, and weekly program layout decoding, see [C Message — Device Configuration](#4.1).

Sources: [`C-Message.md:5-172()`](_)

---

## 4.2 L Message — Device List & Status

The `L` message delivers live operational state and telemetry for all paired devices. It is transmitted automatically upon connection or when triggered by an `l:` command. Each submessage includes the device's RF address, an expansive flags bitfield representing modes (auto, manual, vacation, boost) and error states, current valve positions, measured temperatures, and active timer targets.

For detailed submessage layouts, bitfield breakdowns, and temperature calculations, see [L Message — Device List & Status](#4.2).

Sources: [`L-Message.md:1-165()`](_)

---

### Diagram: Message Parsing and Entity Mapping

Title: "Natural Language to Code Entity Mapping for L and C Messages"

```mermaid
graph LR
    NatLang1["Live Valve Position & Temperatures"] --> Code1["L-Message.md Submessage Parser"]
    NatLang2["Weekly Program & Temperature Offsets"] --> Code2["C-Message.md Configuration Decoder"]
    NatLang3["Room and Device Topology Names"] --> Code3["M-Message.md Chunk Parser"]

    Code1 --> StructL["Device Status Struct"]
    Code2 --> StructC["Device Config Struct"]
    Code3 --> StructM["Topology Room Map"]
```
Sources: [`L-Message.md:24-51()`](), [`C-Message.md:105-152()`](), [`M-Message.md:84-120()`](_)

---

## 4.3 M Message — Metadata (Rooms & Devices)

The `M` message establishes the network topology by mapping individual RF devices to logical rooms and assigning descriptive names. Because metadata can exceed standard payload lengths, the Cube chunks information across multiple sequential `M` messages identified by index and count fields. Metadata can also be written back to the Cube using the `m:` command interface.

For chunking logic, base64 data structures, and the `m:` write syntax, see [M Message — Metadata (Rooms & Devices)](#4.3).

Sources: [`M-Message.md:1-120()`](_)

---

## 4.4 H Message — Hello / Handshake

The `H` message is the initial greeting sent by the Cube upon client connection. It exposes critical system identifiers including the unit's serial number, firmware version, unique RF address, current duty cycle percentage, free memory slots, and the internal real-time clock state.

For complete field definitions and handshake sequence details, see [H Message — Hello / Handshake](#4.4).

Sources: [`H-Message.md:1-10`]* *(implied)*

---

