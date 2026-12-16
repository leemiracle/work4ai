<!-- source: DeepWiki mcp.deepwiki.com · repo phone-harness/phone-harness · extra page Background Event Injection (SkyLight) · fetched 2026-11-13 -->

# Background Event Injection (SkyLight)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phone_harness/background.py](src/phone_harness/background.py)
- [src/phone_harness/mirror.py](src/phone_harness/mirror.py)

</details>



## Purpose and Scope
This page details the implementation of background event injection via `src/phone_harness/background.py` [src/phone_harness/background.py:1-36](). The background backend allows `phone-harness` to capture screen content and inject mouse/touch gestures into the "iPhone Mirroring" application without making it the frontmost/active application on macOS. This avoids stealing screen focus from the user during automated tasks.

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:1-36]()

---

## 1. SkyLight and ApplicationServices Integration
The default mirroring transport (`mirror.py`) requires the target window to be frontmost because `CGEventPost` and `screencapture` operate globally on active system states [src/phone_harness/mirror.py:1-7](), [src/phone_harness/background.py:1-6](). The background backend bypasses this by binding directly to macOS private APIs via `ctypes` [src/phone_harness/background.py:51-68]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] -->|ProcessIdentification| sub6["CodeEntitySpace"]
    sub6 --> getPID["_appserv.GetProcessForPID"]
    sub6 --> psnStruct["_PSN(hi, lo)"]
    sub6 --> skyLight["_sky.SLPSPostEventRecordTo"]
    sub6 --> appServ["_appserv (ApplicationServices)"]

    style sub5 fill:#fff,stroke:#333,stroke-width:2px
    style sub6 fill:#fff,stroke:#333,stroke-width:2px
    style getPID fill:#fff,stroke:#333,stroke-width:2px
    style psnStruct fill:#fff,stroke:#333,stroke-width:2px
    style skyLight fill:#fff,stroke:#333,stroke-width:2px
    style appServ fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Bridging Process Identification to SkyLight Code Entities*

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:51-68]()

---

## 2. Windowless Screen Capture Pipeline
The "EYES" component of `background.py` uses `Quartz.CGWindowListCreateImage` to capture the specific window by its window ID, bypassing occlusion and active space restrictions [src/phone_harness/background.py:11-14], [src/phone_harness/background.py:129-162]().

```mermaid
graph TD
    naturalCapture["NaturalLanguageSpace:WindowCapture"] -->|InitiateCapture| codeCapture["src/phone_harness/background.py:capture()"]
    codeCapture --> findWin["src/phone_harness/background.py:find_window()"]
    findWin --> cgImg["Quartz.CGWindowListCreateImage()"]
    cgImg -->|Success| encodePNG["Quartz.CGImageDestinationFinalize()"]
    cgImg -->|Failure/Off-Space| screenCap["src/phone_harness/background.py:_screencapture()"]

    style naturalCapture fill:#fff,stroke:#333,stroke-width:2px
    style codeCapture fill:#fff,stroke:#333,stroke-width:2px
    style findWin fill:#fff,stroke:#333,stroke-width:2px
    style cgImg fill:#fff,stroke:#333,stroke-width:2px
    style encodePNG fill:#fff,stroke:#333,stroke-width:2px
    style screenCap fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Capture Flow from Natural Language Request to Quartz API Execution*

If `CGWindowListCreateImage` fails (for example, when the window resides on a non-active Spaces desktop), the pipeline falls back to `_screencapture()`, invoking the system binary while targeting the specific window ID [src/phone_harness/background.py:150-157]().

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:11-14], [src/phone_harness/background.py:129-162]()

---

## 3. Event Record Structure and Low-Level Injection
To interact with the phone without focusing the window, the "HANDS" component bypasses standard `CGEventPost` [src/phone_harness/background.py:11-20](). It uses `SLPSPostEventRecordTo` from the SkyLight framework, posting a synthesized event record directly to the `com.apple.ScreenContinuity` process [src/phone_harness/background.py:16-24], [src/phone_harness/background.py:51-68]().

The event record conforms to the following memory layout (derived from yabai's window manager implementation):
* **Buffer Size**: `0xf8` bytes [src/phone_harness/background.py:22]()
* **Length**: Offset `0x04` [src/phone_harness/background.py:23]()
* **CGSEventType**: Offset `0x08` (Values: `1` for down, `2` for up, `6` for dragged) [src/phone_harness/background.py:23-24], [src/phone_harness/background.py:67-68]()
* **Location & Window Location**: Offsets `0x10` and `0x20` as `CGPoint` coordinates [src/phone_harness/background.py:24]()
* **Window ID**: Offset `0x3c` [src/phone_harness/background.py:24]()

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:11-36], [src/phone_harness/background.py:51-68]()

---

## 4. Scroll Hit-Test Quirks and Coordinate Mapping
Because background event injection posts targeted records directly to the window server via `SLPSPostEventRecordTo` [src/phone_harness/background.py:16-20](), coordinates must match the global screen-point coordinate convention shared by `mirror.py` and `screen()` [src/phone_harness/background.py:29-31](). 

However, scroll and hit-test quirks can emerge:
- **Hit-Test Target Validation**: Since the window is not frontmost, view hit-testing relies entirely on the window-relative coordinates specified at offset `0x20` [src/phone_harness/background.py:24](). Mismatches between scale factors (Retina vs. point resolution) cause inputs to misalign.
- **Keyboard Fallback**: Keyboard actions (`type_text`/`press`) do not yet implement the raw event-record layout, and therefore temporarily activate the mirroring window before reverting execution back to background mode [src/phone_harness/background.py:32-35]().

Sources: `src/phone_harness/background.py` [src/phone_harness/background.py:22-35]()

---

