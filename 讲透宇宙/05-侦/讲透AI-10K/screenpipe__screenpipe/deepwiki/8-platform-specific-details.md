<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · page 8 Platform-Specific Details · fetched 2026-11-19 -->

# Platform-Specific Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.lock](apps/screenpipe-app-tauri/src-tauri/Cargo.lock)
- [apps/screenpipe-app-tauri/src-tauri/Cargo.toml](apps/screenpipe-app-tauri/src-tauri/Cargo.toml)
- [crates/screenpipe-audio/Cargo.toml](crates/screenpipe-audio/Cargo.toml)
- [crates/screenpipe-screen/Cargo.toml](crates/screenpipe-screen/Cargo.toml)
- [packages/sdk/Cargo.lock](packages/sdk/Cargo.lock)
- [packages/sdk/examples/tauri-app/src-tauri/Cargo.lock](packages/sdk/examples/tauri-app/src-tauri/Cargo.lock)

</details>



This page covers the platform-specific implementation details, build configurations, dependency requirements, and runtime quirks for Screenpipe across macOS, Windows, and Linux. Because Screenpipe interacts deeply with operating system window managers, audio APIs, accessibility frameworks, and ML runtimes, each platform relies on distinct system integrations.

For deep technical details on NSPanel, CoreAudio process tapping, and FoundationModels weak-linking, see [macOS](#8.1). For details on ARM64 support, path length workarounds, and WGC screen capture, see [Windows](#8.2). For details on AppImage packaging, Vulkan acceleration, and specific APT dependencies, see [Linux](#8.3).

---

## Platform Build Matrix

Screenpipe supports multiple platforms and architectures with varying feature availability. The build process utilizes conditional compilation and platform-specific features defined in the core application manifest.

```mermaid
graph TB
    subgraph macOS["macOS Builds"]
        MAC_ARM["aarch64-apple-darwin<br/>Metal + Apple Intelligence*"]
        MAC_X64["x86_64-apple-darwin<br/>Metal only"]
    end
    
    subgraph Windows["Windows Builds"]
        WIN_X64["x86_64-pc-windows-msvc<br/>ONNX Runtime CPU"]
        WIN_ARM["aarch64-pc-windows-msvc<br/>ONNX Runtime CPU"]
    end
    
    subgraph Linux["Linux Builds"]
        LIN_X64["x86_64-unknown-linux-gnu<br/>Tesseract OCR + Vulkan*"]
    end
    
    FEATURES["Feature Matrix"]
    FEATURES -->|Metal acceleration| MAC_ARM
    FEATURES -->|Metal acceleration| MAC_X64
    FEATURES -->|Apple Intelligence| MAC_ARM
    FEATURES -->|ONNX OCR| WIN_X64
    FEATURES -->|ONNX OCR| WIN_ARM
    FEATURES -->|Tesseract OCR| LIN_X64
    FEATURES -->|Vulkan optional| LIN_X64
    
    RUNNERS["CI Runners"]
    RUNNERS -->|macos-latest| MAC_ARM
    RUNNERS -->|macos-latest| MAC_X64
    RUNNERS -->|windows-latest| WIN_X64
    RUNNERS -->|windows-latest| WIN_ARM
    RUNNERS -->|ubuntu-latest| LIN_X64
```

Sources: [crates/screenpipe-screen/Cargo.toml:79-121](), [crates/screenpipe-audio/Cargo.toml:169-176]()

---

## macOS Platform Details

macOS serves as a primary deployment environment, leveraging native frameworks like Apple Vision for OCR and Apple Intelligence for semantic operations. Audio capture utilizes CoreAudio process taps and `sck-rs` for ScreenCaptureKit integration [crates/screenpipe-screen/Cargo.toml:80-83](). Accessibility tree extraction is handled via specialized Apple Accessibility APIs (`cidre`) [crates/screenpipe-core/examples/probe_accessibility.rs:1-2]().

Additionally, the macOS engine monitors DRM protected windows to pause capture and prevent black frames [crates/screenpipe-engine/src/drm_detector.rs:76-95]() and tracks system sleep/wake states using `NSWorkspace` [crates/screenpipe-engine/src/sleep_monitor.rs:7-14]().

For deep technical details on NSPanel overlays, Swift bridges, Metal/CoreML acceleration, notarization, and incognito detection, see [macOS](#8.1).

Sources: [crates/screenpipe-core/examples/probe_accessibility.rs:1-2](), [crates/screenpipe-engine/src/drm_detector.rs:76-95](), [crates/screenpipe-screen/Cargo.toml:80-83](), [crates/screenpipe-screen/src/monitor.rs:51-55](), [crates/screenpipe-engine/src/sleep_monitor.rs:7-14]()

---

## Windows Platform Details

Windows support focuses on robust x64 and ARM64 compatibility using ONNX Runtime execution providers (DirectML/CPU) and Windows Graphics Capture (WGC) for efficient screen recording. The `SafeMonitor` structure manages persistent WGC capture sessions and failure recovery [crates/screenpipe-screen/src/monitor.rs:128-137]().

Text extraction is handled via UI Automation (UIA) tree walkers alongside Windows Media OCR workers (`perform_ocr_windows`) [crates/screenpipe-screen/src/microsoft.rs:31-61](). Audio routing uses Windows COM APIs to correctly target the default communications device.

For details on ARM64 support, path length workarounds, VC redistributables, and WGC screen capture, see [Windows](#8.2).

Sources: [crates/screenpipe-screen/src/monitor.rs:128-137](), [crates/screenpipe-screen/src/microsoft.rs:31-61](), [crates/screenpipe-screen/src/microsoft.rs:85-92](), [crates/screenpipe-engine/src/sleep_monitor.rs:10-12]()

---

## Linux Platform Details

Linux support relies on standard open-source primitives, integrating with AT-SPI2 via D-Bus (`zbus`) for accessibility tree traversal across GNOME and KDE desktop environments. OCR is primarily driven by Tesseract via `rusty-tesseract` [crates/screenpipe-screen/Cargo.toml:28](), while audio is captured through PulseAudio or PipeWire bindings.

Memory management utilizes `tikv-jemallocator` to optimize RSS usage during continuous 24/7 capture operations, and monitor enumeration handles Wayland and X11 environments via `xcap` [crates/screenpipe-screen/src/monitor.rs:13-18]().

For details on APT package dependencies, AppImage packaging, Vulkan acceleration, and devcontainer environments, see [Linux](#8.3).

Sources: [crates/screenpipe-screen/Cargo.toml:28](), [crates/screenpipe-screen/Cargo.toml:114-121](), [crates/screenpipe-screen/src/monitor.rs:13-18](), [crates/screenpipe-engine/src/sleep_monitor.rs:12]()

---

## Code Entity Association

The following diagrams map high-level platform subsystems to their concrete codebase implementations.

### Platform Accessibility & Capture Drivers

```mermaid
graph LR
    subgraph "A11Y & Capture Subsystem"
        WALKER["TreeWalkerPlatform"]
        DRM["drm_detector::is_drm_content"]
        PERM_MONITOR["permission_monitor::start"]
    end

    subgraph "macOS Entities"
        MAC_WALK["macos::extract_document_path"]
        MAC_INC["incognito::macos::MacOSIncognitoDetector"]
        MAC_SCK_STREAM["stream_invalidation::peek_monitor_frame"]
        MAC_MONITOR_LIST["monitor::macos::list_monitors_detailed"]
        MAC_SLEEP_MONITOR["sleep_monitor::start (macos)"]
        MAC_PERM_CHECK["permissions::check_screen_recording_tcc"]
    end

    subgraph "Windows Entities"
        WIN_WALK["windows::WindowsTreeWalker"]
        WIN_WGC["wgc_capture::WgcCaptureSession"]
        WIN_MONITOR_LIST["monitor::windows::list_monitors_detailed"]
        WIN_SLEEP_MONITOR["sleep_monitor::start (windows)"]
        WIN_PERM_CHECK["permissions::check_screen_recording"]
    end

    subgraph "Linux Entities"
        LIN_WALK["linux::AccessibleRef"]
        LIN_DBUS["zbus::blocking::Connection"]
        LIN_MONITOR_LIST["monitor::linux::list_monitors_detailed"]
        LIN_SLEEP_MONITOR["sleep_monitor::start (linux)"]
        LIN_PERM_CHECK["permissions::check_screen_recording"]
    end

    WALKER --> MAC_WALK
    WALKER --> WIN_WALK
    WALKER --> LIN_WALK
    DRM --> MAC_INC
    MAC_SCK_STREAM --> WIN_WGC
    PERM_MONITOR --> MAC_PERM_CHECK
    PERM_MONITOR --> WIN_PERM_CHECK
    PERM_MONITOR --> LIN_PERM_CHECK
    MAC_MONITOR_LIST --> MAC_SCK_STREAM
    WIN_MONITOR_LIST --> WIN_WGC
    LIN_MONITOR_LIST --> LIN_DBUS
    MAC_SLEEP_MONITOR --> PERM_MONITOR
    WIN_SLEEP_MONITOR --> PERM_MONITOR
    LIN_SLEEP_MONITOR --> PERM_MONITOR
```

Sources: [crates/screenpipe-core/examples/probe_accessibility.rs:1-2](), [crates/screenpipe-core/examples/probe_screen_recording.rs:1-2](), [crates/screenpipe-screen/src/wgc_capture.rs:5-13](), [crates/screenpipe-screen/src/lib.rs:85-143](), [crates/screenpipe-engine/src/sleep_monitor.rs:7-14](), [crates/screenpipe-engine/src/permission_monitor.rs:143-161](), [crates/screenpipe-screen/src/monitor.rs:24-49]()

### OCR & Vision Pipeline Implementation

```mermaid
graph TD
    subgraph "Vision Pipeline"
        METRICS["metrics::PipelineMetrics"]
        OCR_CORE["core::perform_ocr"]
        VISION_MANAGER["vision_manager::VisionManager::new"]
        CAPTURE_SESSION["capture_session::CaptureSession::start"]
    end

    subgraph "macOS"
        MAC_VISION["apple::perform_ocr_apple"]
        MAC_HD["monitor::HdCapture"]
        MAC_SCK_MAX_WIDTH["monitor::macos::set_sck_capture_max_width"]
    end

    subgraph "Windows"
        WIN_OCR["microsoft::perform_ocr_windows"]
        WIN_DX["wgc_capture::D3dContext"]
        WIN_OCR_WORKER["microsoft::windows_ocr_worker"]
    end

    subgraph "Linux"
        LIN_TESS["tesseract::perform_ocr_tesseract"]
    end

    OCR_CORE -->|target_os=macos| MAC_VISION
    OCR_CORE -->|target_os=windows| WIN_OCR
    OCR_CORE -->|target_os=linux| LIN_TESS
    
    VISION_MANAGER --> METRICS
    VISION_MANAGER --> MAC_HD
    VISION_MANAGER --> MAC_SCK_MAX_WIDTH
    VISION_MANAGER --> CAPTURE_SESSION
    WIN_OCR --> WIN_OCR_WORKER
    WIN_OCR_WORKER --> WIN_DX
```

Sources: [crates/screenpipe-screen/src/lib.rs:22-31](), [crates/screenpipe-screen/src/metrics.rs:48-132](), [apps/screenpipe-app-tauri/src-tauri/src/capture_session.rs:133-137](), [crates/screenpipe-screen/src/monitor/macos.rs:80-85](), [crates/screenpipe-screen/src/microsoft.rs:85-92]()

---

## Cross-Platform Dependency Summary

Screenpipe manages a set of platform-specific dependencies to balance native OS optimizations with cross-platform consistency.

| Feature / Dependency | macOS | Windows | Linux |
| :--- | :--- | :--- | :--- |
| **Allocator** | jemalloc | System | jemalloc |
| **OCR Engine** | Apple Vision / ONNX | Windows OCR / ONNX | Tesseract |
| **A11Y API** | `cidre` (AX) | `windows-rs` (UIA) | `zbus` (AT-SPI2) |
| **Capture API** | `sck-rs` (SCK) | `windows-rs` (WGC) | `xcap` |
| **Incognito Strategy** | AppleScript + Titles | Title Matching | Title Matching |

Sources: [crates/screenpipe-screen/Cargo.toml:79-121](), [crates/screenpipe-core/examples/probe_accessibility.rs:1-2](), [crates/screenpipe-screen/src/monitor.rs:13-22]()

---

