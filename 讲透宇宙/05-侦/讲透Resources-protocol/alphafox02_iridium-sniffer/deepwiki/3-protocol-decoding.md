<!-- source: DeepWiki mcp.deepwiki.com · repo alphafox02/iridium-sniffer · page 3 Protocol Decoding · fetched 2026-11-16 -->

# Protocol Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frame_decode.c](frame_decode.c)
- [frame_decode.h](frame_decode.h)
- [gsmtap.h](gsmtap.h)
- [ida_decode.c](ida_decode.c)
- [ida_decode.h](ida_decode.h)
- [iridium.h](iridium.h)

</details>



The Protocol Decoding stage transforms raw demodulated bitstreams and Log-Likelihood Ratio (LLR) soft-information into structured protocol frames. This subsystem handles the complexities of the Iridium air interface, including de-interleaving, Forward Error Correction (FEC) via BCH codes, frame classification, and multi-burst message reassembly.

### Decoding Hierarchy

The decoding process is organized into layers, starting from bit-level manipulation and moving toward application-layer message extraction.

```mermaid
graph TD
    subgraph "Demodulation Layer"
        DEMOD["qpsk_demod.c"]
    end

    subgraph "Frame Layer (L1/L2)"
        FD["frame_decode.c"]
        IDA["ida_decode.c"]
        RE["ida_reassemble"]
    end

    subgraph "Application Layer (L3+)"
        SBD["sbd_acars.c"]
        WEB["web_map.c"]
        GS["gsmtap.c"]
    end

    DEMOD -->|demod_frame_t| FD
    DEMOD -->|demod_frame_t| IDA
    FD -->|"ira_data_t / ibc_data_t"| WEB
    IDA -->|ida_burst_t| RE
    RE -->|"reassembled IDA"| GS
    RE -->|"reassembled IDA"| SBD
    SBD -->|"JSON / SBS / ACARS"| WEB
```
Sources: [frame_decode.h:20-56](), [ida_decode.h:21-54](), [qpsk_demod.h:1-30]()

---

### 3.1 Frame Decoder (IRA and IBC)

The `frame_decode.c` module is responsible for parsing Iridium Simplex and Broadcast channels. It identifies **IRA (Iridium Ring Alert)** and **IBC (Iridium Broadcast)** frames.

- **Access Code Verification**: Validates the 24-bit access code following the Unique Word (UW) to distinguish between downlink and uplink [frame_decode.c:51-57]().
- **FEC and De-interleaving**: Implements 2-way and 3-way de-interleaving to recover data blocks [frame_decode.c:157-200](). It uses `BCH(31,21)` with a $t=2$ error correction capability to fix up to 2 bit errors per block [frame_decode.c:36-44]().
- **IRA Parsing**: Extracts satellite ID, beam ID, and geocentric XYZ coordinates (converted to Lat/Lon/Alt). It also parses up to 12 paging TMSIs per frame [frame_decode.h:26-37]().
- **IBC Parsing**: Extracts Iridium system time (LBFC) and beam information used for network synchronization [frame_decode.h:39-46]().

For details, see [Frame Decoder (IRA and IBC)](#3.1).

Sources: [frame_decode.c:1-22](), [frame_decode.h:10-12]()

---

### 3.2 IDA Decoder and Multi-Burst Reassembly

The `ida_decode.c` module handles **IDA (Iridium Data)** frames, which carry the bulk of user and signaling traffic.

- **LCW Extraction**: The Link Control Word (LCW) is extracted via a 46-bit permutation and decoded using three distinct BCH components to determine the frame type (FT) [ida_decode.c:196-230]().
- **Payload Descrambling**: Payloads are organized in 124-bit blocks, de-interleaved, and decoded using `BCH(31,20)` [ida_decode.c:33-37]().
- **Chase Decoding**: To improve sensitivity, a Chase soft-decision decoder uses LLR values from the demodulator to flip the least-reliable bits and retry BCH decoding when standard syndrome checks fail [ida_decode.c:104-176]().
- **Reassembly**: Since Iridium messages can span multiple bursts, the reassembly engine matches frequency, time, and sequence counters (DA_CTR) across a 16-slot buffer to reconstruct complete L3 messages [ida_decode.h:56-72]().
- **GSMTAP Output**: Reassembled IDA frames can be encapsulated in GSMTAP headers and sent to Wireshark for protocol analysis [gsmtap.h:18-26]().

For details, see [IDA Decoder and Multi-Burst Reassembly](#3.2).

Sources: [ida_decode.c:1-24](), [ida_decode.h:1-12]()

---

### 3.3 SBD and ACARS Decoding

The highest layer of the protocol stack is handled by `sbd_acars.c`, which interprets the reassembled IDA payloads.

- **SBD Extraction**: Extracts Short Burst Data (SBD) packets, which often contain tracking information or telemetry.
- **ACARS/ADS-C**: Parses Aircraft Communications Addressing and Reporting System (ACARS) messages. If `libacars-2` is present, it performs deep inspection of ARINC-622, ADS-C, and CPDLC payloads.
- **Position Extraction**: Implements a 4-tier hierarchy for determining aircraft or terminal locations:
    1. Precise ADS-C coordinates.
    2. Textual coordinates within ACARS messages.
    3. Waypoint lookup from flight plans.
    4. Coarse beam-center estimation from the `ira_data_t` or `ibc_data_t`.
- **Output Streams**: Formats data into JSON for the web map, BaseStation SBS for flight trackers, or raw UDP/TCP streams for external aggregators.

For details, see [SBD and ACARS Decoding](#3.3).

Sources: [sbd_acars.c:1-50](), [web_map.h:1-20]()

---

### Code Entity Mapping

The following diagram maps protocol concepts to the specific C structures and functions that implement them.

```mermaid
classDiagram
    class demod_frame_t {
        +float[] llr
        +uint8_t[] bits
        +double frequency
    }

    class frame_decode {
        +frame_decode_init()
        +frame_decode(demod_frame_t, decoded_frame_t)
        +bch_31_21_correct()
    }

    class ida_decode {
        +ida_decode_init()
        +ida_decode(demod_frame_t, ida_burst_t)
        +chase_bch_da()
    }

    class ida_context_t {
        +ida_reassembly_t[] slots
        +ida_reassemble()
    }

    demod_frame_t --> frame_decode : Input
    demod_frame_t --> ida_decode : Input
    ida_decode --> ida_context_t : ida_burst_t
    ida_context_t --> gsmtap_send : "Reassembled Payload"
```
Sources: [frame_decode.h:59-71](), [ida_decode.h:70-93](), [gsmtap.h:32-38]()

---

