<!-- source: DeepWiki mcp.deepwiki.com · repo cocos/cocos-engine · page 9 Platform Abstraction Layer (PAL) · fetched 2026-11-12 -->

# Platform Abstraction Layer (PAL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/pal/audio.d.ts
- @types/pal/input.d.ts
- @types/pal/minigame.d.ts
- @types/pal/screen-adapter.d.ts
- @types/pal/system-info.d.ts
- cocos/2d/event/index.ts
- cocos/2d/event/pointer-event-dispatcher.ts
- cocos/audio/audio-source.ts
- cocos/audio/index.ts
- cocos/core/platform/screen.ts
- cocos/input/index.ts
- cocos/input/input.ts
- cocos/input/system-event.ts
- cocos/input/types/event/event-acceleration.ts
- cocos/input/types/event/event-keyboard.ts
- cocos/input/types/event/event-mouse.ts
- cocos/input/types/event/event-touch.ts
- cocos/input/types/event/index.ts
- cocos/input/types/index.ts
- cocos/input/types/touch.ts
- cocos/misc/webassembly-support.ts
- cocos/scene-graph/node-event-processor.ts
- cocos/ui/safe-area.ts
- cocos/webgpu/instantiated.ts
- native/cocos/platform/android/AndroidKeyCodes.cpp
- pal/audio/audio-buffer-manager.ts
- pal/audio/minigame/player-minigame.ts
- pal/audio/minigame/player-web.ts
- pal/audio/minigame/player.ts
- pal/audio/native/player.ts
- pal/audio/operation-queue.ts
- pal/audio/type.ts
- pal/audio/web/player-dom.ts
- pal/audio/web/player-web.ts
- pal/audio/web/player.ts
- pal/input/keycodes.ts
- pal/input/minigame/index.ts
- pal/input/minigame/mouse-input.ts
- pal/input/minigame/touch-input.ts
- pal/input/native/index.ts
- pal/input/native/keyboard-input.ts
- pal/input/native/mouse-input.ts
- pal/input/native/touch-input.ts
- pal/input/touch-manager.ts
- pal/input/web/index.ts
- pal/input/web/keyboard-input.ts
- pal/input/web/mouse-input.ts
- pal/input/web/touch-input.ts
- pal/minigame/alipay.ts
- pal/minigame/baidu.ts
- pal/minigame/bytedance.ts
- pal/minigame/runtime.ts
- pal/minigame/taobao.ts
- pal/minigame/taobao_minigame.ts
- pal/minigame/wechat.ts
- pal/minigame/wechat_mini_program.ts
- pal/minigame/xiaomi.ts
- pal/screen-adapter/enum-type/screen-event.ts
- pal/screen-adapter/minigame/screen-adapter.ts
- pal/screen-adapter/native/screen-adapter.ts
- pal/screen-adapter/web/screen-adapter.ts
- pal/system-info/enum-type/feature.ts
- pal/system-info/minigame/system-info.ts
- pal/system-info/native/system-info.ts
- pal/system-info/web/system-info.ts
- templates/taobao-creative-app/app.json

</details>



The **Platform Abstraction Layer (PAL)** is a foundational internal module in Cocos Creator designed to provide a unified interface for system-level capabilities across diverse environments, including Web browsers, Native platforms (iOS, Android, Windows, Mac), and various Mini-game runtimes (WeChat, Alipay, ByteDance, etc.).

By isolating platform-specific implementations, the engine core can remain platform-agnostic, relying on the PAL to handle the nuances of hardware access, event loops, and OS-level APIs.

## Architecture Overview

The PAL is organized by functional domains, with each domain providing a common interface defined in `@types/pal`. Implementations are then branched into subdirectories based on the target environment: `web`, `native`, and `minigame`.

### System Entity Mapping
The following diagram illustrates how abstract PAL systems map to concrete code entities across different platforms.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio Playback"]
        B["Input Handling"]
        C["Screen & Resolution"]
        D["System Metadata"]
    end

    subgraph "Code Entity Space (PAL)"
        A --> A1["AudioPlayer"]
        A1 --> A_Web["pal/audio/web/player-web.ts"]
        A1 --> A_Min["pal/audio/minigame/player-minigame.ts"]
        A1 --> A_Nat["pal/audio/native/player.ts"]

        B --> B1["InputSource"]
        B1 --> B_Touch["TouchInputSource"]
        B1 --> B_Mouse["MouseInputSource"]
        
        C --> C1["ScreenAdapter"]
        C1 --> C_Web["pal/screen-adapter/web/screen-adapter.ts"]
        C1 --> C_Min["pal/screen-adapter/minigame/screen-adapter.ts"]

        D --> D1["SystemInfo"]
        D1 --> D_Web["pal/system-info/web/system-info.ts"]
        D1 --> D_Min["pal/system-info/minigame/system-info.ts"]
    end
```
**Sources:** [pal/audio/web/player-web.ts:163-185](), [pal/audio/minigame/player-minigame.ts:94-125](), [pal/screen-adapter/web/screen-adapter.ts:86-120](), [pal/system-info/web/system-info.ts:32-50]()

## Key Subsystems

### Input and Screen Adapter
The PAL manages the translation of raw platform events (like DOM `touchstart` or native window messages) into engine-standard `EventTouch`, `EventMouse`, and `EventKeyboard` objects. It also handles screen orientation, safe area calculations for notched phones, and resolution scaling.

*   **Input Sources**: Implements `TouchInputSource`, `MouseInputSource`, and `KeyboardInputSource` for every platform.
*   **ScreenAdapter**: Manages `windowSize`, `devicePixelRatio`, and `orientation`. On Web, it interacts with the `HTMLCanvasElement` [pal/screen-adapter/web/screen-adapter.ts:177-180](), while on Mini-games it uses platform APIs like `minigame.getSystemInfoSync()` [pal/screen-adapter/minigame/screen-adapter.ts:85-90]().
*   **SystemInfo**: Provides hardware and OS details such as `isLittleEndian`, `osVersion`, and `networkType` [pal/system-info/web/system-info.ts:33-46]().

For details, see [Input and Screen Adapter](#9.1).

### Audio System
The audio PAL abstracts the complexity of different audio backends. It supports high-level playback through the `AudioSource` component while managing low-level resource lifecycles.

*   **Web**: Uses `AudioContext` (Web Audio API) for low-latency effects and `<audio>` tags (DOM Audio) for long background music [pal/audio/web/player-web.ts:39-56]().
*   **Mini-game**: Wraps the platform's `InnerAudioContext` [pal/audio/minigame/player-minigame.ts:94-105]().
*   **Native**: Utilizes a C++ backend (OpenAL or proprietary AudioEngine) bridged via JSB.
*   **Management**: Features like `OperationQueue` ensure that asynchronous tasks (like `play()` called before a file is loaded) are executed in the correct sequence [pal/audio/operation-queue.ts:1-30]().

For details, see [Audio System](#9.2).

## Platform Distribution

The PAL directory uses a specific structure to route platform logic:

| Platform | Implementation Path | Key Interface/Bridge |
| :--- | :--- | :--- |
| **Web** | `pal/*/web/` | DOM API, Web Audio, WebGL |
| **Native** | `pal/*/native/` | `jsb` namespace, C++ Engine.cpp |
| **Mini-game** | `pal/*/minigame/` | `wx`, `my`, `qg` platform globals |

### Mini-game Adaptation Layer
Mini-games require extensive polyfilling because each vendor (WeChat, Alipay, ByteDance) provides slightly different global objects. The PAL uses a `cloneObject` approach to normalize these into a unified `minigame` object [pal/minigame/wechat.ts:33-34]().

```mermaid
graph LR
    subgraph "Vendor Globals"
        WX["wx (WeChat)"]
        MY["my (Alipay)"]
        TT["tt (ByteDance)"]
    end

    subgraph "PAL Mini-game Bridge"
        Bridge["pal/minigame/index.ts"]
    end

    subgraph "Engine Core"
        Input["Input System"]
        Audio["Audio System"]
    end

    WX --> Bridge
    MY --> Bridge
    TT --> Bridge
    Bridge --> Input
    Bridge --> Audio
```
**Sources:** [pal/minigame/wechat.ts:31-43](), [pal/minigame/taobao.ts:39-43](), [pal/system-info/minigame/system-info.ts:35-64]()

### Safe Area Handling
One of the critical roles of the PAL is providing safe area information to the UI system, ensuring elements are not obscured by device notches or home indicators.
*   **Web**: Calculated via CSS variables like `--safe-top` [pal/screen-adapter/web/screen-adapter.ts:152-165]().
*   **Mini-game**: Retrieved via `minigame.getSafeArea()` [pal/screen-adapter/minigame/screen-adapter.ts:134-150]().

**Sources:**
- PAL Web Screen: [pal/screen-adapter/web/screen-adapter.ts:86-111]()
- PAL Mini-game Screen: [pal/screen-adapter/minigame/screen-adapter.ts:80-106]()
- PAL Audio Operation Queue: [pal/audio/operation-queue.ts:1-30]()
- PAL System Info Base: [pal/system-info/web/system-info.ts:32-50]()

---

