<!-- source: DeepWiki mcp.deepwiki.com · repo bochs-emu/Bochs · page 5 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/gui/gui.cc](bochs/gui/gui.cc)
- [bochs/gui/gui.h](bochs/gui/gui.h)
- [bochs/gui/rfb.cc](bochs/gui/rfb.cc)
- [bochs/gui/sdl.cc](bochs/gui/sdl.cc)
- [bochs/gui/sdl2.cc](bochs/gui/sdl2.cc)
- [bochs/gui/vncsrv.cc](bochs/gui/vncsrv.cc)
- [bochs/gui/win32.cc](bochs/gui/win32.cc)
- [bochs/gui/wx.cc](bochs/gui/wx.cc)
- [bochs/gui/x.cc](bochs/gui/x.cc)

</details>



This document provides an overview of the Bochs user interface system, which is responsible for displaying the emulated machine's output and handling user input. The UI system in Bochs offers a flexible architecture that supports multiple display implementations while providing a consistent interface for interacting with the emulator.

## Overview

The Bochs UI system is built around a pluggable architecture that allows different GUI implementations to be selected at runtime. Each GUI implementation handles:

1. Display of VGA output (text and graphics modes)
2. Keyboard and mouse input
3. Status indicators and control buttons 
4. Clipboard operations

```mermaid
graph TD
    subgraph "GUI Architecture"
        bx_gui_c["bx_gui_c (Base Class)"]
        
        win32["bx_win32_gui_c (Windows)"]
        x11["bx_x_gui_c (X11)"]
        sdl["bx_sdl_gui_c (SDL)"]
        sdl2["bx_sdl2_gui_c (SDL2)"]
        wx["bx_wx_gui_c (wxWidgets)"]
        rfb["bx_rfb_gui_c (RFB/VNC)"]
        
        bx_gui_c --> win32
        bx_gui_c --> x11
        bx_gui_c --> sdl
        bx_gui_c --> sdl2
        bx_gui_c --> wx
        bx_gui_c --> rfb
        
        keymap["bx_keymap_c (Keyboard Mapping)"]
        bx_gui_c --- keymap
    end
```

Sources: [gui/gui.h:126-405](), [gui/gui.cc:137-168]()

## Core Interface Components

### GUI Base Class

The `bx_gui_c` class defined in `gui.h` provides the abstract interface that all GUI implementations must implement. It contains both virtual methods that must be overridden by specific implementations and common functionality that works across all implementations.

Key components of the base class include:

- Virtual methods for initialization, display updates, and event handling
- Common functionality for headerbar and statusbar management
- Methods for palette manipulation and dimension updates
- Keyboard and mouse handling capabilities

```mermaid
classDiagram
    class bx_gui_c {
        +specific_init(int argc, char** argv, unsigned header_bar_y)
        +text_update(Bit8u* old_text, Bit8u* new_text, ...)
        +graphics_tile_update(Bit8u* tile, unsigned x, unsigned y)
        +handle_events()
        +flush()
        +clear_screen()
        +palette_change(Bit8u index, Bit8u r, Bit8u g, Bit8u b)
        +dimension_update(unsigned x, unsigned y, ...)
        +mouse_enabled_changed_specific(bool val)
        +exit()
        +set_display_mode(disp_mode_t newmode)
        +statusbar_setitem_specific(int element, bool active, bool w)
        +get_toggle_info()
        +mouse_toggle_check(Bit32u key, bool pressed)
    }
    
    class bx_win32_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_x_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_sdl_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_sdl2_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_wx_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_rfb_gui_c {
        <<implements bx_gui_c>>
    }
    
    bx_gui_c <|-- bx_win32_gui_c
    bx_gui_c <|-- bx_x_gui_c
    bx_gui_c <|-- bx_sdl_gui_c
    bx_gui_c <|-- bx_sdl2_gui_c
    bx_gui_c <|-- bx_wx_gui_c
    bx_gui_c <|-- bx_rfb_gui_c
```

Sources: [gui/gui.h:126-405](), [gui/gui.cc:137-168]()

### Headerbar

The headerbar is a common UI element across all GUI implementations that provides buttons for controlling the emulator. The headerbar typically includes:

- Floppy drive status and eject buttons
- CD-ROM status and eject buttons
- Mouse capture toggle
- Power/reset buttons
- Screenshot capability
- Clipboard operations (copy/paste)
- Configuration access

```mermaid
graph LR
    subgraph "Headerbar Layout"
        direction LR
        A["Floppy A"] --- B["Floppy B"]
        B --- C["CD-ROM"]
        C --- D["Mouse"]
        D --- E["..."]
        E --- F["User"]
        F --- G["Copy"]
        G --- H["Paste"]
        H --- I["Snapshot"]
        I --- J["Config"]
        J --- K["Save/Restore"]
        K --- L["Reset"]
        L --- M["Power"]
    end
```

Sources: [gui/gui.cc:215-322](), [gui/gui.h:280-298]()

### Statusbar

The statusbar displays indicators for various system states and activities. It appears at the bottom of the GUI window and can show:

- Device activity indicators (disk, network)
- LED indicators (Caps Lock, Num Lock, Scroll Lock)
- Performance information (IPS - Instructions Per Second)
- Custom status messages

The statusbar is implemented using a simple text-based approach with optional highlighting for active indicators.

```mermaid
graph LR
    subgraph "Statusbar Components"
        direction LR
        A["Mouse Status"] --- B["IPS Display"]
        B --- C["Disk Activity"]
        C --- D["Network Activity"]
        D --- E["USB Activity"]
        E --- F["Caps Lock"]
        F --- G["Num Lock"]
        G --- H["Scroll Lock"]
    end
```

Sources: [gui/gui.cc:343-444](), [gui/win32.cc:1056-1075](), [gui/x.cc:391-430](), [gui/sdl.cc:122-183]()

## Display System

Bochs supports two primary display modes:

1. **Text Mode**: Character-based display using a bitmap font
2. **Graphics Mode**: Pixel-based display for graphical output

### Text Mode

In text mode, the display is updated by drawing characters from a bitmap font. The base implementation includes:

- Character drawing with foreground and background colors
- Cursor rendering
- Support for text attributes (blinking, underline, etc.)
- Character set selection

Each GUI implementation renders text using platform-specific methods while following the common interface.

```mermaid
graph TD
    subgraph "Text Mode Display Pipeline"
        VGA_TEXT["VGA Text Buffer"] -->|character data| TEXT_UPDATE["text_update()"]
        TEXT_UPDATE -->|character info| DRAW_CHAR["draw_char()"]
        DRAW_CHAR -->|bitmap rendering| SCREEN["Screen Update"]
        VGA_CHARMAP["VGA Character Map"] -->|font data| DRAW_CHAR
    end
```

Sources: [gui/gui.h:156-158](), [gui/win32.cc:52-54](), [gui/x.cc:64-67](), [gui/gui.cc:198-202]()

### Graphics Mode

In graphics mode, the display is updated using bit-mapped graphics. The interface provides methods for:

- Tile-based updates for efficiency
- Full-screen updates when necessary
- Support for different color depths (8bpp, 16bpp, 24bpp, 32bpp)
- Dynamic resolution changes

```mermaid
flowchart TD
    VGA["VGA Emulation"] -->|bitmap data| GUI["GUI Implementation"]
    GUI -->|update request| REFRESH["Screen Refresh"]
    GUI -->|palette changes| COLOR["Color Translation"]
    GUI -->|dimension changes| RESIZE["Window Resize"]
    REFRESH --> DISPLAY["Physical Display"]
    COLOR --> DISPLAY
    RESIZE --> DISPLAY
```

Sources: [gui/gui.cc:203-204](), [gui/gui.h:136-137](), [gui/gui.h:342-348]()

## Input Handling

### Keyboard

The keyboard subsystem handles user keyboard input and translates it to the appropriate scancodes for the emulated machine. Key components include:

- Keyboard mapping between host and guest
- Support for international keyboards
- Modifier key handling (Shift, Ctrl, Alt)
- Special key combinations for GUI control

The `bx_keymap_c` class provides mapping between host key codes and Bochs internal key codes.

```mermaid
graph TD
    subgraph "Keyboard Input Flow"
        HOST_KEY["Host Key Event"] -->|platform specific| GUI_KEY["GUI Key Handler"]
        GUI_KEY -->|key_event()| KEYMAP["bx_keymap_c"]
        KEYMAP -->|BX_KEY_* codes| KBD_CTRL["Keyboard Controller"]
        KBD_CTRL -->|scancodes| GUEST_OS["Guest OS"]
        
        MOD_KEYS["Modifier Keys"] -->|set_modifier_keys()| GUI_KEY
    end
```

Sources: [gui/keymap.cc:39-108](), [gui/win32.cc:216-477](), [gui/x.cc:174-295](), [gui/gui.cc:191-192](), [gui/gui.cc:783-809]()

### Mouse

The mouse handling system manages:

- Mouse movement (relative and absolute modes)
- Button clicks
- Mouse wheel events
- Mouse capture (confining the mouse to the emulator window)
- Mouse toggle shortcuts to release capture

A key feature is the mouse capture mode, which can be toggled using configurable key combinations:

```mermaid
graph TD
    subgraph "Mouse Toggle Options"
        TOGGLE_METHOD["toggle_method"] -->|BX_MOUSE_TOGGLE_CTRL_MB| CTRL_MB["CTRL + Middle Button"]
        TOGGLE_METHOD -->|BX_MOUSE_TOGGLE_CTRL_F10| CTRL_F10["CTRL + F10"]
        TOGGLE_METHOD -->|BX_MOUSE_TOGGLE_CTRL_ALT| CTRL_ALT["CTRL + ALT"]
        TOGGLE_METHOD -->|BX_MOUSE_TOGGLE_CTRL_ALT_G| CTRL_ALT_G["CTRL + ALT + G"]
        TOGGLE_METHOD -->|BX_MOUSE_TOGGLE_F12| F12["F12"]
    end
```

Sources: [gui/gui.cc:729-775](), [gui/win32.cc:433-571](), [gui/x.cc:132-136](), [gui/gui.h:68-83](), [gui/gui.cc:192-214]()

## GUI Implementations

### Win32 (Windows)

The Windows GUI implementation (`bx_win32_gui_c`) provides native Windows support using the Win32 API. It offers:

- Hardware acceleration where available
- Native clipboard integration
- Windows-specific keyboard mapping
- Multiple window support
- Headerbar and statusbar implementation using Windows controls

```mermaid
graph TD
    subgraph "Win32 GUI Components"
        WIN_MAIN["stInfo.mainWnd (Main Window)"]
        WIN_SIM["stInfo.simWnd (Simulation Window)"]
        WIN_TB["hwndTB (Toolbar)"]
        WIN_SB["hwndSB (Status Bar)"]
        
        WIN_MAIN --> WIN_SIM
        WIN_MAIN --> WIN_TB
        WIN_MAIN --> WIN_SB
        
        WIN_PROC["mainWndProc()"] -->|window messages| WIN_MAIN
        SIM_PROC["simWndProc()"] -->|window messages| WIN_SIM
        
        UI_THREAD["UIThread()"] -->|creates| WIN_MAIN
    end
```

Sources: [gui/win32.cc:47-62](), [gui/win32.cc:138-205](), [gui/win32.cc:906-1056](), [gui/win32.cc:1086-1180]()

### X11 (Unix/Linux)

The X11 implementation (`bx_x_gui_c`) provides GUI support for Unix-like systems with X Window System:

- Standard X11 event handling
- Support for various X11 visual types
- X11 clipboard integration
- Support for XRandR extension

```mermaid
graph TD
    subgraph "X11 GUI Components"
        X_DISPLAY["bx_x_display"]
        X_WIN["win (X Window)"]
        X_GC["gc (Graphics Context)"]
        X_COLORMAP["default_cmap"]
        
        X_DISPLAY --> X_WIN
        X_DISPLAY --> X_GC
        X_DISPLAY --> X_COLORMAP
        
        X_EVENT["XEvent"] -->|event handling| X_WIN
        X_BITMAP["XCreateBitmapFromData()"] -->|headerbar buttons| X_WIN
    end
```

Sources: [gui/x.cc:59-74](), [gui/x.cc:98-166](), [gui/x.cc:577-1056]()

### SDL and SDL2

The SDL implementations (`bx_sdl_gui_c` and `bx_sdl2_gui_c`) provide cross-platform support using the Simple DirectMedia Layer:

- Hardware acceleration where available
- Cross-platform compatibility
- Support for fullscreen mode
- Gamepad/joystick support in some configurations

```mermaid
graph TD
    subgraph "SDL GUI Components"
        SDL_WINDOW["window (SDL2) / sdl_screen (SDL)"]
        SDL_SURFACE["sdl_screen / sdl_fullscreen"]
        SDL_EVENTS["SDL_Event handling"]
        
        SDL_WINDOW --> SDL_SURFACE
        SDL_EVENTS -->|input processing| SDL_WINDOW
        
        SDL_TOGGLE["sdl_fullscreen_toggle"] -->|switch mode| SDL_WINDOW
    end
```

Sources: [gui/sdl.cc:47-62](), [gui/sdl2.cc:46-61](), [gui/sdl.cc:87-120](), [gui/sdl2.cc:87-128]()

### wxWidgets

The wxWidgets implementation (`bx_wx_gui_c`) is unique as it provides both:
1. A display window for the emulation
2. A configuration interface for setting up Bochs

```mermaid
graph TD
    subgraph "wxWidgets Implementation"
        wxApp["MyApp (wxApp)"]
        wxFrame["MyFrame (wxFrame)"]
        wxPanel["MyPanel (Emulation Display)"]
        
        wxDialogs["Configuration Dialogs"]
        simThread["SimThread (Emulation Thread)"]
        
        wxApp --> wxFrame
        wxFrame --> wxPanel
        wxFrame --> wxDialogs
        wxFrame --> simThread
        
        simThread --> bx_wx_gui["bx_wx_gui_c"]
        bx_wx_gui --> wxPanel
        
        wxScreen["wxScreen (framebuffer)"] -->|display data| wxPanel
        wxPanel -->|OnPaint()| wxScreen
    end
```

Sources: [gui/wx.cc:88-102](), [gui/wxmain.cc:146-155](), [gui/wx.cc:122-152](), [gui/wx.cc:211-227]()

### Remote Display (RFB/VNC)

Bochs supports remote display using RFB (Remote Framebuffer) protocol through the `bx_rfb_gui_c` implementation:

- Standard VNC protocol support
- Network-accessible display
- Optional security features
- Support for various VNC clients

```mermaid
graph TD
    subgraph "RFB/VNC Implementation"
        RFB_SERVER["RFB Server Socket"]
        RFB_CLIENT["Client Connection"]
        RFB_SCREEN["rfbScreen (framebuffer)"]
        
        RFB_SERVER -->|accept| RFB_CLIENT
        RFB_CLIENT -->|HandleRfbClient()| RFB_PROTOCOL["RFB Protocol Handler"]
        RFB_PROTOCOL -->|SendUpdate()| RFB_SCREEN
        
        RFB_EVENTS["rfbKeyboardEvent[]"] -->|input events| RFB_PROTOCOL
    end
```

Sources: [gui/rfb.cc:52-70](), [gui/rfb.cc:104-173](), [gui/rfb.cc:182-197]()

## Clipboard Integration

Bochs provides clipboard integration allowing text to be copied and pasted between the host and guest systems:

- Copy text from emulator to host clipboard
- Paste text from host clipboard to emulator
- Graphical and text mode support
- Unicode text support in some implementations

```mermaid
graph TD
    subgraph "Clipboard Operations"
        COPY_HANDLER["copy_handler()"] -->|make_text_snapshot()| TEXT_BUFFER["Text Snapshot"]
        TEXT_BUFFER -->|set_clipboard_text()| HOST_CLIPBOARD["Host Clipboard"]
        
        PASTE_HANDLER["paste_handler()"] -->|get_clipboard_text()| HOST_CLIPBOARD
        HOST_CLIPBOARD -->|DEV_kbd_paste_bytes()| GUEST_KBD["Guest Keyboard"]
    end
```

Sources: [gui/gui.cc:494-516](), [gui/gui.cc:685-701](), [gui/gui.cc:519-540]()

## Mouse Modes

Bochs supports two mouse modes:

1. **Relative Mode**: Mouse movements are captured as relative deltas (traditional mode)
2. **Absolute Mode**: Mouse position is translated directly to guest coordinates (useful for modern operating systems)

The absolute mouse mode is particularly useful for operating systems that support USB tablet devices, providing a more natural pointing experience without requiring mouse capture.

```mermaid
graph TD
    subgraph "Mouse Mode Implementation"
        SET_MODE["set_mouse_mode_absxy()"] -->|mode parameter| GUI_IMPL["GUI Implementation"]
        GUI_IMPL -->|true| ABS_MODE["Absolute Mode (USB Tablet)"]
        GUI_IMPL -->|false| REL_MODE["Relative Mode (PS/2 Mouse)"]
        
        ABS_MODE -->|direct coordinates| GUEST_OS["Guest OS"]
        REL_MODE -->|movement deltas| GUEST_OS
    end
```

Sources: [gui/gui.h:184](), [gui/win32.cc:58](), [gui/x.cc:74](), [gui/sdl.cc:58](), [gui/wx.cc:98]()

## Command Mode and GUI Console

Bochs provides a command mode and GUI console for interacting with the emulator:

- Command mode allows executing Bochs commands without using the debugger
- GUI console provides a text interface within the GUI window
- Both features are accessible through keyboard shortcuts

```mermaid
graph TD
    subgraph "Command Mode and Console"
        CMD_MODE["command_mode"] -->|set_command_mode()| GUI_IMPL["GUI Implementation"]
        GUI_CONSOLE["console"] -->|console_refresh()| GUI_IMPL
        
        KEY_EVENT["Key Event"] -->|F7 key| CMD_MODE
        GUI_CONSOLE -->|bx_printf()| CONSOLE_OUT["Console Output"]
        GUI_CONSOLE -->|bx_gets()| CONSOLE_IN["Console Input"]
    end
```

Sources: [gui/gui.h:237-246](), [gui/gui.cc:877-885](), [gui/gui.h:222-236]()

## Display Modes

Bochs supports different display modes for different contexts:

1. **DISP_MODE_SIM**: Normal simulation display mode
2. **DISP_MODE_CONFIG**: Configuration interface display mode
3. **DISP_MODE_CONTROL**: Control panel display mode

These modes allow the GUI to switch between different display contexts, particularly useful for implementations like wxWidgets that provide both simulation and configuration interfaces.

```mermaid
graph TD
    subgraph "Display Modes"
        SET_MODE["set_display_mode()"] -->|DISP_MODE_SIM| SIM_MODE["Simulation Mode"]
        SET_MODE -->|DISP_MODE_CONFIG| CONFIG_MODE["Configuration Mode"]
        SET_MODE -->|DISP_MODE_CONTROL| CONTROL_MODE["Control Panel Mode"]
        
        SIM_MODE -->|normal operation| VGA_OUT["VGA Output"]
        CONFIG_MODE -->|configuration dialogs| CONFIG_UI["Configuration UI"]
        CONTROL_MODE -->|control panel| CONTROL_UI["Control Panel UI"]
    end
```

Sources: [gui/gui.h:169](), [gui/gui.cc:877-885](), [gui/gui.h:137]()

## Plugin Architecture

The GUI system in Bochs is implemented as a plugin architecture, allowing:

- Dynamic selection of GUI implementation at runtime
- Loading only the required GUI components
- Support for custom GUI implementations

Each GUI implementation registers itself using the `IMPLEMENT_GUI_PLUGIN_CODE` macro, which sets up the necessary entry points for the plugin system.

Sources: [gui/gui.cc:50-54](), [gui/win32.cc:66-67](), [gui/x.cc:89-90]()

## Display Modes

Bochs supports different display modes for different contexts:

1. **DISP_MODE_SIM**: Normal simulation display mode
2. **DISP_MODE_CONFIG**: Configuration interface display mode
3. **DISP_MODE_CONTROL**: Control panel display mode

These modes allow the GUI to switch between different display contexts, particularly useful for implementations like wxWidgets that provide both simulation and configuration interfaces.

Sources: [gui/gui.h:124-164](), [gui/gui.cc:877-885]()

## Extending the UI System

To create a new GUI implementation, you need to:

1. Create a new class derived from `bx_gui_c`
2. Implement all required virtual methods
3. Register the GUI using the `IMPLEMENT_GUI_PLUGIN_CODE` macro
4. Add necessary platform-specific code for display and input handling

The modular design makes it relatively straightforward to add support for new windowing systems or display technologies.

Sources: [gui/gui.h:126-191](), [gui/win32.cc:47-67](), [gui/x.cc:59-90]()

---

