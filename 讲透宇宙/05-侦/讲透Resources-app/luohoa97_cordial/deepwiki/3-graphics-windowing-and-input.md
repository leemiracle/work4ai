<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 3 Graphics, Windowing and Input · fetched 2026-11-16 -->

# Graphics, Windowing and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/android/editor_font.rs](crates/cordial-runtime/src/android/editor_font.rs)
- [crates/cordial-runtime/src/android/input.rs](crates/cordial-runtime/src/android/input.rs)
- [crates/cordial-runtime/src/android/looper.rs](crates/cordial-runtime/src/android/looper.rs)
- [crates/cordial-runtime/src/android/mod.rs](crates/cordial-runtime/src/android/mod.rs)
- [crates/cordial-runtime/src/android/vulkan.rs](crates/cordial-runtime/src/android/vulkan.rs)
- [crates/cordial-runtime/src/android/wayland.rs](crates/cordial-runtime/src/android/wayland.rs)
- [crates/cordial-runtime/src/android/window.rs](crates/cordial-runtime/src/android/window.rs)
- [crates/cordial-runtime/src/devctl.rs](crates/cordial-runtime/src/devctl.rs)
- [crates/cordial-shell/src/host_window.rs](crates/cordial-shell/src/host_window.rs)
- [docs/NEXT.md](docs/NEXT.md)

</details>



The graphics, windowing, and input subsystem bridges Roblox's Android build (hosted via `cordial-runtime`) to native Linux display protocols, graphics stacks, and input peripherals. Because the engine expects Android NDK primitives (`ANativeWindow`, Vulkan via `libvulkan.so`, `ALooper`, and `android.view.MotionEvent`), Cordial interposes these layers to target native Wayland compositors (with an X11 diagnostic fallback) while maintaining integration with host desktop environments through `cordial-shell`.

For details on the child topics, see the respective subsections below:
- [Window Hosting: Wayland and X11](#3.1)
- [Vulkan Interposition and Rendering](#3.2)
- [Input: Pointer, Keyboard, Touch, Gamepad](#3.3)
- [Text Input, Editors and Clipboard](#3.4)
- [Audio Backends](#3.5)

---

## 3.1. Window Hosting: Wayland and X11

Cordial manages host windows through a unified GTK4 / libadwaita shell integration [`crates/cordial-shell/src/host_window.rs:1-17`] where the main application window hosts the engine's rendering surface. On Wayland, the engine's surface is embedded as a `wl_subsurface` positioned over the window's content area [`crates/cordial-runtime/src/android/wayland.rs:52-64`], avoiding bare toplevel conflicts and enabling native integration with client-side decorations and dialogs. An X11 fallback path (`window.rs`) is maintained for diagnostic environments and rootless Xwayland sessions where Wayland subsurfaces are unavailable [`crates/cordial-runtime/src/android/mod.rs:64-83`].

For detailed information on `HostWindow`, `wl_subsurface` embedding, X11 fallback mechanisms, dmabuf gating, and the one-pixel rule, see [Window Hosting: Wayland and X11](#3.1).

Sources: `crates/cordial-shell/src/host_window.rs:1-17`, `crates/cordial-runtime/src/android/wayland.rs:52-64`, `crates/cordial-runtime/src/android/mod.rs:64-83`

---

## 3.2. Vulkan Interposition and Rendering

Roblox does not link against Vulkan statically; instead, it uses `dlopen` to load `libvulkan.so` and resolves entry points dynamically via `vkGetInstanceProcAddr` [`crates/cordial-runtime/src/android/vulkan.rs:1-25`]. Cordial interposes global Vulkan symbols to redirect Android surface creation requests (`vkCreateAndroidSurfaceKHR`) to native Wayland or Xlib WSI surfaces [`crates/cordial-runtime/src/android/vulkan.rs:26-51`]. Additional handling manages swapchain presentation modes, ETC2 emulation, shader injection, and recording capabilities.

For deeper technical specifics on `vkGetInstanceProcAddr` interposition, swapchain modes, and rendering hooks, see [Vulkan Interposition and Rendering](#3.2).

### Diagram: Vulkan Interposition Pipeline

```mermaid
graph TD
  Engine["Roblox Engine (libroblox.so)"] -->|dlopen| VirtualLib["Virtual libvulkan.so (symtab::build)"]
  VirtualLib -->|vkGetInstanceProcAddr| Interpose["vulkan.rs Interposition Layer"]
  Interpose -->|vkCreateAndroidSurfaceKHR| SurfaceConv["Wayland / Xlib WSI Surface Conversion"]
  SurfaceConv -->|vkCreateSwapchainKHR| HostVulkan["Host Vulkan Loader & Driver"]

  subsources["Sources"]
  style subsources fill:#fff,stroke:#000
```
Sources: `crates/cordial-runtime/src/android/vulkan.rs:1-51`

Sources: `crates/cordial-runtime/src/android/vulkan.rs:1-70`

---

## 3.3. Input: Pointer, Keyboard, Touch, Gamepad

Input translation unifies host display server inputs into Android's `MotionEvent` and `KeyEvent` vocabulary [`crates/cordial-runtime/src/android/input.rs:1-23`]. X11 supplies direct keysyms, while Wayland delivers evdev keycodes interpreted via `xkbcommon`. Both paths converge to deliver mouse clicks, scroll vectors, touch contacts, and gamepad axes into the engine's event loop. Additionally, a local IPC socket (`devctl`) allows automated test harnesses to drive inputs without touching host focus [`crates/cordial-runtime/src/devctl.rs:1-37`].

For comprehensive documentation on pointer locking, touch maps, gamepad stick handling, and the `devctl` automation socket, see [Input: Pointer, Keyboard, Touch, Gamepad](#3.3).

### Diagram: Host-to-Android Input Translation Pipeline

```mermaid
graph TD
  HostInput["Host Input Events (Wayland/X11)"] --> InputConvergence["input.rs Convergence Point"]
  InputConvergence -->|keysym_to_android| KeyEvents["android.view.KeyEvent"]
  InputConvergence -->|roblox_mouse_button| MotionEvents["android.view.MotionEvent"]
  KeyEvents --> EngineLoop["ALooper Event Loop (looper.rs)"]
  MotionEvents --> EngineLoop
  DevCtl["devctl.sock (devctl.rs)"] -->|Cmd Queue| EngineLoop

  subsources["Sources"]
  style subsources fill:#fff,stroke:#000
```
Sources: `crates/cordial-runtime/src/android/input.rs:1-18`, `crates/cordial-runtime/src/android/looper.rs:1-11`, `crates/cordial-runtime/src/devctl.rs:1-50`

Sources: `crates/cordial-runtime/src/android/input.rs:1-30`, `crates/cordial-runtime/src/android/looper.rs:1-15`, `crates/cordial-runtime/src/devctl.rs:1-50`

---

## 3.4. Text Input, Editors and Clipboard

When Roblox text boxes focus within an experience, Cordial overlays GTK text editors directly on top of the engine's canvas to provide native text editing capabilities [`crates/cordial-runtime/src/android/editor_font.rs:1-18`]. This subsystem handles font family mapping from the extracted APK assets, coordinate geometry synchronization, fontconfig queries, and clipboard bridging between host and guest environments.

For information on override-redirect editors, font mapping heuristics, and clipboard integration, see [Text Input, Editors and Clipboard](#3.4).

Sources: `crates/cordial-runtime/src/android/editor_font.rs:1-25`

---

## 3.5. Audio Backends

Audio routing translates AAudio and OpenSLES API calls from the Android guest into host-compatible audio streams targeting PipeWire or PulseAudio/OSS backends [`docs/NEXT.md:1-16`]. The runtime registers audio classes and interfaces with device selection hooks managed inside the shell.

For implementation details regarding audio backends, capture callbacks, and device selection, see [Audio Backends](#3.5).

Sources: `docs/NEXT.md:1-16`

---

