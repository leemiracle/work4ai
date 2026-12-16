<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app.rs](src/app.rs)

</details>



The User Interface module provides the graphical front-end for the Capybara emulator, built using `egui` and `eframe` [src/app.rs:1-2]. It acts as the interactive wrapper around the core emulation `Machine` [src/app.rs:9], rendering the virtual device shell, handling user inputs, presenting real-time debugging and inspection tools, and managing configuration states, skins, and internationalization. 

For details on each sub-system, refer to the child pages:
- [TamagotchiApp State Machine](#5.1)
- [Device Shell Rendering & Appearance](#5.2)
- [Debug & Inspection Panels](#5.3)
- [Audio, Localization and Web Bridge](#5.4)

---

## 5.1 TamagotchiApp State Machine

The top-level application state is governed by `TamagotchiApp` [src/app.rs:181], which coordinates between three primary execution modes (`Mode::Accueil`, `Mode::Jeu`, and `Mode::Inspection`) [src/app.rs:158-166] and a set of sidebar tabs (`Onglet`) [src/app.rs:134-150]. The state machine handles the core update loop, dynamic viewport clipping when tearing away the virtual console into a borderless window, emulation time-budgeting, and input arbitration between host keyboard/mouse events and emulated hardware button pins.

For deep technical details on modes, tabs, update loops, emulation budgeting, and input arbitration, see [TamagotchiApp State Machine](#5.1).

```mermaid
graph TD
    A["TamagotchiApp"] --> B["Mode::Accueil"]
    A --> C["Mode::Jeu"]
    A --> D["Mode::Inspection"]
    D --> E["Onglet::Console"]
    D --> F["Onglet::Uart"]
    D --> G["Onglet::Sauvegardes"]
    D --> H["Onglet::Inspection"]
    D --> I["Onglet::Personnalisation"]
    D --> J["Onglet::Aide"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    G
    H
    I
    J
    end
```
*Figure 1: UI State Machine mapping application modes and inspection tabs.*

Sources: `src/app.rs:134-187`

---

## 5.2 Device Shell Rendering & Appearance

The visual representation of the Sonix hardware consists of the `LcdPanel` render pipeline, alongside realistic shell skins (`Habillage`) encompassing the egg contour, protective cap, navigation wheel, and physical buttons [src/app.rs:146]. The rendering engine handles texture composition, alpha masking, zoom, rotation, and custom image framing parameters (`Cadrage`) [src/app.rs:47-57] to allow users to fully customize the virtual device's appearance.

For details on the LCD render pipeline, contour composition, and skinning masks, see [Device Shell Rendering & Appearance](#5.2).

```mermaid
graph LR
    M["Machine"] --> LP["LcdPanel"]
    LP --> FB["FrameBuffer"]
    SK["Habillage"] --> RC["SkinComposite"]
    FB --> RC
    RC --> UI["egui::CentralPanel"]

    subgraph "Code Entities"
    M
    LP
    FB
    SK
    RC
    UI
    end
```
*Figure 2: Rendering pipeline and frame composition flow.*

Sources: `src/app.rs:13-146`

---

## 5.3 Debug & Inspection Panels

When operating in `Mode::Inspection` [src/app.rs:165], the user interface exposes a suite of hardware diagnostic tools. These include the `CpuPanel` for core registers, `DisasmPanel` for Thumb-16/32 disassembly, `MemoryPanel` for hex inspection [src/app.rs:13], console diagnostics, UART streaming logs, keybinding configuration panels, and embedded help documentation [src/app.rs:134-150]. These panels are isolated within dedicated tabs to avoid rendering overhead during standard gameplay.

For information on CPU state inspection, disassembly views, memory hex editing, and console/UART tracing, see [Debug & Inspection Panels](#5.3).

Sources: `src/app.rs:13-150`

---

## 5.4 Audio, Localization and Web Bridge

The user interface integrates peripheral support services outside the core rendering loop. The `AudioEngine` handles buzzer sound synthesis [src/app.rs:8], while the internationalization layer (`I18n`) manages English and French dictionaries [src/app.rs:12]. Additionally, a lightweight local HTTP server mirrors screen state for web clients, complementing system tray integration and background update checks.

For details on buzzer synthesis, i18n dictionaries, local HTTP server sharing, and system tray integration, see [Audio, Localization and Web Bridge](#5.4).

Sources: `src/app.rs:8-12`

---

