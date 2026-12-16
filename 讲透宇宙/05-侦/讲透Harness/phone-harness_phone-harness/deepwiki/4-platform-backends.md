<!-- source: DeepWiki mcp.deepwiki.com · repo phone-harness/phone-harness · page 4 Platform Backends · fetched 2026-11-13 -->

# Platform Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/phone_harness/android.py](src/phone_harness/android.py)
- [src/phone_harness/background.py](src/phone_harness/background.py)
- [src/phone_harness/mirror.py](src/phone_harness/mirror.py)
- [src/phone_harness/remote.py](src/phone_harness/remote.py)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_android_screen_bounds.py](tests/test_android_screen_bounds.py)

</details>



The `phone-harness` execution layer abstracts physical and virtual devices through a unified backend transport contract defined in `src/phone_harness/transport.py`. Platform backends bridge high-level automation primitives (`screen.capture`, `input.tap`, `apps.launch`) to native platform capabilities. Three distinct backends handle local iOS mirroring via macOS [src/phone_harness/mirror.py:1-7] and [src/phone_harness/background.py:1-36], direct local Android device automation via `adb` [src/phone_harness/android.py:1-29], and remote HTTPS-based cloud device proxying [src/phone_harness/remote.py:1-12].

---

## 4.1 iPhone Mirroring Backend (macOS)

The macOS iPhone Mirroring backend interacts with the native Apple "iPhone Mirroring" application (`com.apple.ScreenContinuity`) [src/phone_harness/mirror.py:17-19]. Because macOS accessibility APIs cannot inspect the contents inside the video stream window [src/phone_harness/mirror.py:4-6], the backend relies on Quartz window discovery (`CGWindowListCopyWindowInfo`) [src/phone_harness/mirror.py:48-52], Vision-based OCR for screen understanding, and synthesized HID events (`CGEvent`) or private SkyLight event records (`SLPSPostEventRecordTo`) to execute gestures [src/phone_harness/background.py:11-20].

For details, see [iPhone Mirroring Backend (macOS)](#4.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["FindMirroringWindow"] --> B["CaptureScreenStream"]
        B --> C["InjectHIDInput"]
    end
    subgraph "Code Entity Space"
        D["mirror.py:find_window"] --> E["Quartz:CGWindowListCopyWindowInfo"]
        F["background.py:capture"] --> G["Quartz:CGWindowListCreateImage"]
        H["background.py:_sky.SLPSPostEventRecordTo"] --> I["SkyLight:EventRecord"]
    end
    A -.-> D
    B -.-> F
    C -.-> H
```

Sources: [src/phone_harness/mirror.py:1-74](), [src/phone_harness/background.py:1-36]()

---

## 4.2 Android Backend

The Android backend communicates directly with physical or emulated Android devices using the Android Debug Bridge (`adb`) [src/phone_harness/android.py:1-12]. Unlike iOS, Android provides structured accessibility hierarchies (`uiautomator dump`) alongside direct framebuffer screenshots (`screencap`) [src/phone_harness/android.py:3-5], eliminating the need for standalone OCR during tree-based queries. Device connection routing supports USB, wireless debugging, and mDNS discovery [src/phone_harness/android.py:10-28].

For details, see [Android Backend](#4.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ResolveDeviceSerial"] --> B["DumpAccessibilityTree"]
        B --> C["DispatchMotionEvent"]
    end
    subgraph "Code Entity Space"
        D["android.py:Android:_attached"] --> E["android.py:_run"]
        F["android.py:Android:_screen_text"] --> G["android.py:_adb"]
        H["android.py:Android:_input_scroll"] --> I["android.py:_sh"]
    end
    A -.-> D
    B -.-> F
    C -.-> H
```

Sources: [src/phone_harness/android.py:1-114]()

---

## 4.3 Remote Control Backend (Cloud iPhone)

The remote backend abstracts cloud-hosted iOS devices that expose an HTTPS operation proxy instead of local shell access [src/phone_harness/remote.py:1-12]. Through `Remote`, every harness operation is serialized into an HTTP POST request targeting `/op` with a bearer token authentication header [src/phone_harness/remote.py:90-133]. Capabilities and unsupported features are discovered dynamically via `/ops` endpoint introspection [src/phone_harness/remote.py:136-155].

For details, see [Remote Control Backend (Cloud iPhone)](#4.3).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SendRemoteOp"] --> B["InspectCloudCapabilities"]
        B --> C["PostHTTPSPayload"]
    end
    subgraph "Code Entity Space"
        D["remote.py:Remote.send"] --> E["remote.py:Remote._op"]
        F["remote.py:Remote.supports"] --> G["remote.py:Remote._known"]
        H["remote.py:Remote._call"] --> I["urllib.request.urlopen"]
    end
    A -.-> D
    B -.-> F
    C -.-> H
```

Sources: [src/phone_harness/remote.py:90-156]()

---

