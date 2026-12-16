<!-- source: DeepWiki mcp.deepwiki.com · repo Bouni/max-cube-protocol · page 2 Protocol Fundamentals · fetched 2026-11-16 -->

# Protocol Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [protocol.md](protocol.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the foundational communication rules used by the eQ3/ELV MAX! Cube gateway. It covers message framing conventions, the organization of incoming and outgoing message types, data encoding strategies (such as temperature and time representations), and RF duty cycle limitations mandated by the 868 MHz band [protocol.md:27-89](). 

As a parent page, this section introduces core concepts and points to detailed child pages for in-depth technical analysis.

Sources: [protocol.md:27-89]()

---

## Message Framing and Type Tables

Communication with the MAX! Cube relies on a text-based TCP protocol over port 62910 [protocol.md:20](). Every message exchanged between the client and the Cube follows a strict framing convention: a single-character prefix indicating the message type, followed by a colon (`:`), a variable payload, and terminated by a Carriage Return and Line Feed (`\r\n`) [protocol.md:27-30]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      ClientMessage["Client Outgoing Command"] --> FramingEngine["Framing & Serialization"]
      CubeResponse["Cube Incoming Response"] --> ParsingEngine["Parser & Router"]
    end

    subgraph "Code Entity Space"
      FramingEngine --> |"appends"| Prefix["Single-Char Prefix (e.g. s:, u:)"]
      Prefix --> |"appends"| Colon[":"]
      Colon --> |"appends"| Payload["Base64 / Hex Payload"]
      Payload --> |"appends"| CRLF["CRLF '\\r\\n'"]
      
      ParsingEngine --> |"reads"| InPrefix["Incoming Type H:, L:, C:, M:, S:"]
      InPrefix --> |"parses"| InPayload["protocol.md Message Tables"]
    end
```

For a comprehensive breakdown of all incoming and outgoing message type prefixes (such as `H:`, `L:`, `C:`, `M:`, `s:`, `S:`, etc.), see [Message Framing and Type Tables](#2.1).

Sources: [protocol.md:20-84]()

---

## Encoding Conventions

Payloads exchanged with the MAX! Cube frequently pack high-density information into compact binary formats. To transmit binary structures over the text-based TCP stream, fields utilize Base64 encoding or raw hexadecimal representations [protocol.md:27-30](). 

Within these payloads, domain-specific values require special interpretation:
- **Temperatures** are typically encoded as half-degree increments (multiplied by 2) alongside specific bit offsets.
- **Times** use compact integer units (such as 5-minute or 0.5-hour increments) to fit efficiently within weekly schedule blocks.
- **Bitfields** pack multiple device flags, valve modes, and error states into single-byte or multi-byte integers.

For detailed decoding formulas, bit layouts, and parsing patterns, see [Encoding Conventions](#2.2).

Sources: [protocol.md:27-30]()

---

## Duty Cycle and Rate Limits

Because MAX! components communicate wirelessly across the 868 MHz frequency band, they are legally required to respect a 1% duty cycle limit on an hourly basis [protocol.md:85-87](). This restricts every device to a maximum transmission time of 36 seconds per hour [protocol.md:87]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      WirelessNetwork["868MHz RF Network"] --> DutyCycleTracker["Hourly Airtime Monitor"]
      CommandQueue["Command Queue"] --> RateLimiter["Duty Cycle Gatekeeper"]
    end

    subgraph "Code Entity Space"
      DutyCycleTracker --> |"updates"| DutyField["duty_cycle Field (%)"]
      DutyField --> |"reaches 99%"| Lockout["Command Lockout / Refusal"]
      RateLimiter --> |"checks"| FreeSlots["Free Memory Slots"]
      RateLimiter --> |"evaluates"| ResultCodes["Command Result Codes"]
    end
```

The Cube tracks airtime consumption through the `duty_cycle` percentage field, where a value of `76` indicates that 76% of the hourly allowance has been consumed [protocol.md:89](). If this value approaches 99%, the Cube temporarily halts transmission [protocol.md:89](). 

For full details on duty cycle semantics, free memory slot tracking, and command result handling, see [Duty Cycle and Rate Limits](#2.3).

Sources: [protocol.md:85-89]()

---

