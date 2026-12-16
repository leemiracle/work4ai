<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · extra page Packet-to-JSON Conversion and Filtering · fetched 2026-11-16 -->

# Packet-to-JSON Conversion and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/LiveWebPage/PacketFilter.ino](examples/LiveWebPage/PacketFilter.ino)
- [examples/LiveWebPage/PacketToJson.ino](examples/LiveWebPage/PacketToJson.ino)
- [examples/LiveWebPage/VanIden.h](examples/LiveWebPage/VanIden.h)

</details>



## Purpose and Scope
This section details the packet serialization and filtering architecture implemented in the `LiveWebPage` example application. Specifically, it covers per-IDEN JSON serialization in `PacketToJson.ino`, buffer sizing and parse result statuses, hardware/bus identifiers defined in `VanIden.h`, and serial dump filtering managed by `PacketFilter.ino`. These subsystems translate raw binary PSA VAN bus frames into structured, web-ready JSON objects and control which frames are processed or printed to the serial monitor.

Sources: [`examples/LiveWebPage/PacketToJson.ino:1-20](), [`examples/LiveWebPage/PacketFilter.ino:1-8](), [`examples/LiveWebPage/VanIden.h:1-38]()

---

## 1. VAN Identifiers (`VanIden.h`)
The PSA VAN bus relies on 12-bit packet identifiers (`IDEN`) to distinguish between different message types and source/destination ECUs. The `VanIden.h` header defines these hexadecimal constants, which are used across both the packet parser and the filter logic [examples/LiveWebPage/VanIden.h:1-38].

Key identifiers include:
- **Vehicle & Engine Control:** `VIN_IDEN` (`0xE24`), `ENGINE_IDEN` (`0x8A4`), `ODOMETER_IDEN` (`0x8FC`), `WHEEL_SPEED_IDEN` (`0x744`) [examples/LiveWebPage/VanIden.h:3-31].
- **Body & Comfort Systems:** `COM2000_IDEN` (`0x450`), `LIGHTS_STATUS_IDEN` (`0x4FC`), `AIRCON1_IDEN` (`0x464`), `AIRCON2_IDEN` (`0x4DC`) [examples/LiveWebPage/VanIden.h:6-32].
- **Infotainment & Navigation:** `HEAD_UNIT_IDEN` (`0x554`), `CDCHANGER_IDEN` (`0x4EC`), `SATNAV_GUIDANCE_IDEN` (`0x64E`), `SATNAV_GPS_INFO` (`0xB0E`) [examples/LiveWebPage/VanIden.h:12-37].

Sources: [`examples/LiveWebPage/VanIden.h:1-38]()

---

## 2. Per-IDEN JSON Serialization (`PacketToJson.ino`)
To expose bus activity over WebSockets and HTTP endpoints, raw packets are parsed and converted into lightweight JSON strings. `PacketToJson.ino` provides the core data structures and helper utilities for this transformation [examples/LiveWebPage/PacketToJson.ino:1-200].

### Parse Results and Handler Structures
Every parse operation yields a status defined by `VanPacketParseResult_t` [examples/LiveWebPage/PacketToJson.ino:9-20]:
```cpp
enum VanPacketParseResult_t
{
    VAN_PACKET_NO_CONTENT  = 2, // Packet is OK but contains no useful (new) content
    VAN_PACKET_DUPLICATE  = 1, // Packet was the same as the last with this IDEN field
    VAN_PACKET_PARSE_OK = 0,  // Packet was parsed OK
    VAN_PACKET_PARSE_CRC_ERROR = -1,  // Packet had a CRC error
    VAN_PACKET_PARSE_UNEXPECTED_LENGTH = -2,  // Packet had unexpected length
    VAN_PACKET_PARSE_UNRECOGNIZED_IDEN = -3,  // Packet had unrecognized IDEN field
    VAN_PACKET_PARSE_TO_BE_DECODED = -4,  // IDEN recognized but correct parsing unknown
    VAN_PACKET_PARSE_JSON_TOO_LONG = -5,  // Parsing into JSON overflows 'jsonBuffer'
    VAN_PACKET_PARSE_FRAGMENT_MISSED = -6  // Missed at least one fragment of multi-fragment message
};
```

Parsers conform to the `TPacketParser` function pointer signature, taking a packet descriptor reference, a target character buffer, and the buffer length [examples/LiveWebPage/PacketToJson.ino:22]:
```cpp
typedef VanPacketParseResult_t (*TPacketParser)(TVanPacketRxDesc&, char*, const int);
```

Specific IDENs are mapped to handlers using `IdenHandler_t`, which tracks the expected data length, duplicate suppression configuration, previous data states, and parser callbacks [examples/LiveWebPage/PacketToJson.ino:24-33]:
```cpp
struct IdenHandler_t
{
    uint16_t iden;
    const char* idenStr;
    int dataLen;
    bool ignoreDups;
    TPacketParser parser;
    int prevDataLen;
    uint8_t* prevData;
};
```

### Formatting Helpers and Memory Efficiency
To conserve dynamic RAM (SRAM) on the ESP8266/ESP32, string constants are stored in flash memory using PROGMEM macro wrappers (`emptyStr`, `commaStr`, `onStr`, `offStr`, `openStr`, `closedStr`, etc.) [examples/LiveWebPage/PacketToJson.ino:35-55]. Overloaded `ToStr()`, `ToBcdStr()`, and `ToHexStr()` utilities safely format numeric payload fields into statically allocated internal buffers [examples/LiveWebPage/PacketToJson.ino:68-135]. Pretty-printing utility `PrintJsonText()` handles indentation formatting for serial debugging [examples/LiveWebPage/PacketToJson.ino:159-178].

Sources: [`examples/LiveWebPage/PacketToJson.ino:1-200]()

```mermaid
graph TD
    RawPacket["TVanPacketRxDesc Packet"] --> CheckIden["Lookup IDEN in IdenHandler_t"]
    CheckIden --> Found{"IDEN Recognized?"}
    Found -->|No| Unrec["Return VAN_PACKET_PARSE_UNRECOGNIZED_IDEN"]
    Found -->|Yes| CheckDup{"Duplicate Check & ignoreDups"}
    CheckDup -->|Match| DupRes["Return VAN_PACKET_DUPLICATE"]
    CheckDup -->|New Data| ExecParser["Invoke TPacketParser Callback"]
    ExecParser --> BufferCheck{"jsonBuffer Overflow?"}
    BufferCheck -->|Yes| Overflow["Return VAN_PACKET_PARSE_JSON_TOO_LONG"]
    BufferCheck -->|No| Success["Return VAN_PACKET_PARSE_OK & JSON String"]

    subgraph "Code Entities"
        CheckIden
        ExecParser
        VanPacketParseResult_t
        IdenHandler_t
    end
```
Sources: [`examples/LiveWebPage/PacketToJson.ino:9-33](), [`examples/LiveWebPage/PacketToJson.ino:159-178]()

---

## 3. Packet Filtering (`PacketFilter.ino`)
To prevent flooding the serial monitor or WebSocket channel, `PacketFilter.ino` implements `IsPacketSelected()`, which filters incoming VAN packets based on their 12-bit identifier and selected filter mode [examples/LiveWebPage/PacketFilter.ino:8-181].

```cpp
bool IsPacketSelected(uint16_t iden, VanPacketFilter_t filter)
```

The filter function supports multiple predefined filtering profiles:
- `VAN_PACKETS_ALL_VAN_PKTS`: Permits all frames except those explicitly commented out in the exclusion block [examples/LiveWebPage/PacketFilter.ino:10-57].
- `VAN_PACKETS_NO_VAN_PKTS`: Suppresses all frames except an explicit whitelist [examples/LiveWebPage/PacketFilter.ino:59-106].
- `VAN_PACKETS_HEAD_UNIT_PKTS`: Focuses specifically on head-unit and audio-related communication (`HEAD_UNIT_IDEN`, `HEAD_UNIT_STALK_IDEN`, `AUDIO_SETTINGS_IDEN`) while excluding engine and aircon telemetry [examples/LiveWebPage/PacketFilter.ino:108-155].
- `VAN_PACKETS_AIRCON_PKTS`: Isolates climate control frames (`AIRCON1_IDEN`, `AIRCON2_IDEN`, `AIR_CONDITIONER_DIAG_IDEN`) [examples/LiveWebPage/PacketFilter.ino:157-181].

Sources: [`examples/LiveWebPage/PacketFilter.ino:8-181]()

```mermaid
graph TD
    RxIsr["VanBusRx Reception Queue"] --> FilterInvoke["IsPacketSelected(iden, filter)"]
    FilterInvoke --> ModeCheck{Filter Mode}
    ModeCheck -->|VAN_PACKETS_ALL_VAN_PKTS| AllBlock["Evaluate Exclusion List"]
    ModeCheck -->|VAN_PACKETS_NO_VAN_PKTS| NoneBlock["Evaluate Whitelist"]
    ModeCheck -->|VAN_PACKETS_HEAD_UNIT_PKTS| HuBlock["Filter Head Unit & Audio IDENs"]
    ModeCheck -->|VAN_PACKETS_AIRCON_PKTS| AcBlock["Filter Aircon IDENs"]
    
    AllBlock --> Decision{Pass?}
    NoneBlock --> Decision
    HuBlock --> Decision
    AcBlock --> Decision
    
    Decision -->|True| PrintSerial["Serialize to JSON & Output to Serial/WebSocket"]
    Decision -->|False| Drop["Discard Packet Silently"]

    subgraph "Code Entities"
        FilterInvoke
        IsPacketSelected
        VanIden.h
    end
```
Sources: [`examples/LiveWebPage/PacketFilter.ino:8-181](), [`examples/LiveWebPage/VanIden.h:3-37]()

---

