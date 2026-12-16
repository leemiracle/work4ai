<!-- source: DeepWiki mcp.deepwiki.com · repo Bouni/max-cube-protocol · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C-Message.md](C-Message.md)
- [L-Message.md](L-Message.md)
- [M-Message.md](M-Message.md)
- [README.md](README.md)
- [S-Message.md](S-Message.md)
- [protocol.md](protocol.md)

</details>



## Purpose and Scope
This page provides precise technical definitions for domain terms, protocol jargon, and architectural entities used across the eQ3/ELV MAX! heating ecosystem and this protocol documentation repository. Each term links to its structural or functional context within the codebase and message documentation files.

---

## 1. System and Network Infrastructure Terms

* **Cube**: The central gateway appliance that bridges local TCP/UDP socket connections (port `62910` and `23272`) to the 868MHz radio frequency (RF) network of MAX! heating devices [protocol.md:18-20]().
* **RF Address**: A unique 3-byte hexadecimal identifier assigned to every device and group within the 868MHz wireless network (e.g., `0FDAED`) [S-Message.md:25-26](), [L-Message.md:62-66]().
* **Duty Cycle**: A legal and technical transmission constraint on the 868MHz frequency band enforcing a 1% hourly limit, restricting devices to 36 seconds of cumulative transmission time per hour. Tracked via the `duty_cycle` percentage metric [protocol.md:85-89]().
* **Group RF Address / Room ID**: A logical grouping identifier (Room number) used to bind multiple physical devices—such as radiator thermostats and wall thermostats—under a single room configuration for synchronized operations [S-Message.md:33](), [C-Message.md:113-114]().

### Diagram: Infrastructure & Network Entities to Code Representation
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["MAX! Cube Gateway"]
        B["868MHz RF Address"]
        C["Duty Cycle Limit"]
    end

    subgraph CodeEntitySpace ["Code & Protocol Space"]
        D["TCP Socket Port 62910\nprotocol.md:18-20"]
        E["3-Byte Hex Field\nS-Message.md:25-26"]
        F["duty_cycle Metric (0-99%)\nprotocol.md:85-89"]
    end

    A --> D
    B --> E
    C --> F
```
Sources: [protocol.md:18-89](), [S-Message.md:25-26]()

---

## 2. Message Structure and Protocol Jargon

* **Base String**: The initial 6-byte header payload of an outgoing `s` command, comprising unknown flags, RF flags, command codes, source/destination RF addresses, and room numbers [S-Message.md:18-30]().
* **Submessage**: A variable-length byte block encapsulated within multi-device status responses (such as `L` and `M` messages) representing individual device metrics [L-Message.md:26-41]().
* **Request Type**: Specific single-character command identifiers used during UDP discovery or TCP command initiation (e.g., `I`, `N`, `h`, `c`, `R`) [README.md:39-55]().
* **Free Memory Slots**: A status counter returned within `S` message acknowledgements indicating available queue slots on the Cube for accepting subsequent outgoing commands [S-Message.md:4]().

### Diagram: Message Parsing Layout to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        G["Base String Header"]
        H["Device Submessage"]
    end

    subgraph CodeEntitySpace ["Code & Protocol Space"]
        I["s command 6-byte header\nS-Message.md:18-30"]
        J["L message submessage length & bytes\nL-Message.md:26-41"]
    end

    G --> I
    H --> J
```
Sources: [S-Message.md:18-30](), [L-Message.md:26-41]()

---

## 3. Device Controls and Operational Modes

* **Valve Position**: The physical opening percentage of a radiator valve actuator, ranging from `0` (fully closed) to `100` (fully open) [L-Message.md:115-120]().
* **Decalcification**: A routine maintenance cycle executed periodically by radiator valves to prevent seizing, defined by a specific day of the week and hour [C-Message.md:135-137]().
* **Boost**: An operational mode forcing rapid heating for a defined duration with maximum valve opening [C-Message.md:130-134](), [S-Message.md:88-91]().
* **Eco Switch**: A wall-mounted wireless push-button switch capable of toggling preset modes (AUTO, ECO, COMFORT, MANUAL) and target temperatures [C-Message.md:67-99]().
* **Weekly Program**: A comprehensive heating schedule consisting of 13 temperature and time set-points per day, structured across 26-byte blocks per weekday starting from Saturday [C-Message.md:142-152]().
* **Device Types**: Hardware categorizations distinguishing between the Cube, Heating Thermostat, Wall Thermostat, and Eco Switch [C-Message.md:110-117](), [L-Message.md:56-61]().

Sources: [C-Message.md:67-152](), [L-Message.md:56-120](), [S-Message.md:88-91]()