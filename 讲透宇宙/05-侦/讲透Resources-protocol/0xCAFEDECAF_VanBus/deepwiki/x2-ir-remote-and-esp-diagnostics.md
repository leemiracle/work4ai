<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · extra page IR Remote and ESP Diagnostics · fetched 2026-11-16 -->

# IR Remote and ESP Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/LiveWebPage/Esp.ino](examples/LiveWebPage/Esp.ino)
- [examples/LiveWebPage/IRrecv.ino](examples/LiveWebPage/IRrecv.ino)

</details>



### Purpose and Scope
This section covers the infrared (IR) reception subsystem and the system/diagnostic reporting utilities implemented in the `LiveWebPage` example application. Specifically, it details `examples/LiveWebPage/IRrecv.ino` for decoding head unit infrared remote controls without monopolizing hardware timers, and `examples/LiveWebPage/Esp.ino` for capturing and serializing ESP8266/ESP32 runtime metrics, flash configurations, and network telemetry for web dashboard consumption.

---

### 1. Infrared Remote Decoding (`IRrecv.ino`)

The IR receiver implementation is adapted from `IRremoteESP8266` but stripped of transmission capabilities and hardware timer dependencies [examples/LiveWebPage/IRrecv.ino:2-12](). It uses a lightweight state machine driven by a pin-change interrupt (`irPinChangeIsr`) to capture pulse durations in raw tick increments.

#### Data Structures and State Machine
The receiver parameters are stored in the `TIrParams` structure [examples/LiveWebPage/IRrecv.ino:29-36](), which tracks the configured input pin (`recvpin`), the active state (`rcvstate`), timestamp (`millis_`), raw duration buffer (`rawbuf`), and buffer index (`rawlen`).

The state machine transitions through three primary states:
* `STATE_IDLE`: Waiting for the initial falling/rising edge.
* `STATE_MARK`: Recording pulse intervals normalized by `USECPERTICK` (50 µs) [examples/LiveWebPage/IRrecv.ino:17-25]().
* `STATE_STOP`: Reception complete or aborted via a 10 ms timeout (`TIMEOUT_USECS`) [examples/LiveWebPage/IRrecv.ino:80-87]().

Interrupt handling is anchored by `irPinChangeIsr`, which is registered via `enableIRIn()` using `attachInterrupt` on `CHANGE` [examples/LiveWebPage/IRrecv.ino:63-95,103-113]():

```mermaid
title "IR Pin Change Interrupt State Machine Flow"
graph TD
    Start["Pin Change Event"] --> CheckState["Check rcvstate"]
    CheckState -->|STATE_STOP| Exit["Return"]
    CheckState -->|STATE_IDLE| SetMark["Set rcvstate = STATE_MARK & Record Start"]
    CheckState -->|STATE_MARK| CalcTicks["Calculate Tick Delta vs lastIrPulse"]
    CalcTicks --> CheckTimeout{Ticks > TIMEOUT_TICKS?}
    CheckTimeout -->|Yes| SetStop["Set rcvstate = STATE_STOP"]
    CheckTimeout -->|No| StoreBuffer["Store in irparams.rawbuf[]"]
```
Sources: [examples/LiveWebPage/IRrecv.ino:29-95]()

#### Hash Decoding and Button Mappings
Because the implementation avoids heavy protocol-specific decoding libraries, it normalizes raw signal durations into a 32-bit FNV-1a hash (`decodeHash`) [examples/LiveWebPage/IRrecv.ino:187-211](). It requires a minimum sample length of 6 raw entries to filter out ambient noise [examples/LiveWebPage/IRrecv.ino:196-197]().

The resulting hash values are mapped against known PSA head unit buttons via the `IrButton_t` enumeration and translated to PROGMEM string descriptors via `IrButtonStr()` [examples/LiveWebPage/IRrecv.ino:129-154]():

* `IB_MENU` (`0x01A0DA1B`)
* `IB_MODE` (`0x8E8C855C`)
* `IB_ESC` (`0x816E43D7`)
* `IB_DOWN` (`0x02B619B3`)
* `IB_LEFT` (`0x77678D53`)
* `IB_RIGHT` (`0xF79A2397`)
* `IB_UP` (`0xF59A2071`)
* `IB_VALIDATE` (`0xF98D3EE1`)

```mermaid
title "Natural Language Space to Code Entity Space for IR Reception"
graph TD
    IRSensor["Infrared Receiver Sensor"] -->|irPinChangeIsr| TIrParams["TIrParams struct"]
    TIrParams -->|rawbuf / rawlen| IRrecvClass["IRrecv class"]
    IRrecvClass -->|decode| DecodeHash["decodeHash() FNV-1a"]
    DecodeHash -->|Hash Value| ButtonEnum["IrButton_t Enum"]
    ButtonEnum -->|IrButtonStr| JSON["ParseIrPacketToJson()"]
```
Sources: [examples/LiveWebPage/IRrecv.ino:29-231]()

---

### 2. ESP System and Diagnostic Reporting (`Esp.ino`)

The `Esp.ino` module gathers low-level hardware diagnostics, SDK versions, flash parameters, and Wi-Fi link qualities, formatting them either for serial debugging (`PrintSystemSpecs`) or JSON WebSocket broadcasts (`EspSystemDataToJson`) [examples/LiveWebPage/Esp.ino:10-147]().

#### Diagnostic Metrics Collected
* **Board Package & SDK**: Inspects preprocessor directives to report Arduino ESP32 core versions (`ESP_ARDUINO_VERSION_MAJOR`, etc.) or ESP8266 release identifiers (`ARDUINO_ESP8266_RELEASE`), alongside `ESP.getSdkVersion()` [examples/LiveWebPage/Esp.ino:12-30]().
* **CPU & Flash Configuration**: Queries `ESP.getCpuFreqMHz()`, `ESP.getFlashChipSize()`, `ESP.getFlashChipSpeed()`, and evaluates flash operation modes (`FM_QIO`, `FM_QOUT`, `FM_DIO`, `FM_DOUT`) [examples/LiveWebPage/Esp.ino:26-49](). On ESP8266, real versus IDE flash sizing discrepancies are checked [examples/LiveWebPage/Esp.ino:33,51]().
* **Network & Heap Telemetry**: Extracts `WiFi.macAddress()`, `WiFi.localIP()`, `WiFi.RSSI()`, and platform-specific free heap metrics (`esp_get_free_heap_size()` for ESP32 vs `system_get_free_heap_size()` for ESP8266) [examples/LiveWebPage/Esp.ino:54-56,127-135]().

```mermaid
title "Natural Language Space to Code Entity Space for ESP Diagnostics"
graph TD
    ESPAPI["ESP / WiFi Hardware APIs"] -->|PrintSystemSpecs| SerialOut["Serial Debug Terminal"]
    ESPAPI -->|EspSystemDataToJson| JSONFormatter["jsonFormatter PROGMEM Template"]
    JSONFormatter -->|snprintf_P| Buffer["Static JSON Buffer"]
    Buffer -->|PrintJsonText| WebSocket["WebSocket Client Dashboard"]
```
Sources: [examples/LiveWebPage/Esp.ino:10-147]()

---

