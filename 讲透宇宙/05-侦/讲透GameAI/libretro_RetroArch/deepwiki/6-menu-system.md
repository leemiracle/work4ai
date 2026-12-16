<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 6 Menu System · fetched 2026-11-12 -->

# Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.def.h
- configuration.c
- configuration.h
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/drivers/materialui.c
- menu/drivers/ozone.c
- menu/drivers/rgui.c
- menu/drivers/xmb.c
- menu/menu_cbs.h
- menu/menu_defines.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_driver.c
- menu/menu_driver.h
- menu/menu_setting.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.h

</details>



The RetroArch Menu System provides the user interface for navigating content, configuring settings, and accessing RetroArch's features. It uses a modular architecture with pluggable menu drivers that offer different visual styles while maintaining consistent functionality.

## Menu System Architecture

RetroArch's menu system follows a driver-based design pattern, with a common interface implemented by multiple specialized drivers.

### Architecture Diagram

```mermaid
graph TD
    A["menu_state_get_ptr()<br/>struct menu_state"] --> B["menu_display_ctx_driver_t"]
    A --> C["menu_input_pointer_t<br/>menu_input.c"]
    A --> D["file_list_t<br/>menu_entries"]
    A --> E["rarch_setting_t<br/>menu_setting.c"]
    
    A --> F["menu_file_list_cbs_t"]
    F --> F1["action_ok<br/>menu_cbs_ok.c"]
    F --> F2["action_left/right<br/>menu_cbs_left.c"]
    F --> F3["action_get_title<br/>menu_cbs_title.c"]
    F --> F4["action_sublabel<br/>menu_cbs_sublabel.c"]
    F --> F5["action_deferred_push<br/>menu_cbs_deferred_push.c"]
    
    A --> G["menu_ctx_driver_t"]
    G --> H1["rgui_menu_ctx_driver<br/>rgui.c"]
    G --> H2["menu_ctx_xmb<br/>xmb.c"]
    G --> H3["menu_ctx_mui<br/>materialui.c"]
    G --> H4["menu_ctx_ozone<br/>ozone.c"]
    
    D --> I["menu_displaylist_ctl()<br/>menu_displaylist.c"]
    I --> I1["filebrowser_parse()"]
    I --> I2["menu_displaylist_parse_settings_enum()"]
```

Sources: [menu/menu_driver.c:269-275](), [menu/menu_driver.h:199-216](), [menu/menu_input.c](), [menu/menu_entries.c](), [menu/menu_setting.c:376-497](), [menu/cbs/menu_cbs_ok.c:113-230](), [menu/menu_displaylist.c:191-535]()

### Menu Driver System

The menu driver system consists of:

1.  **Menu Driver Manager** (`menu_driver.c`): Coordinates all menu-related operations through `menu_state_get_ptr()` and routes calls to the active driver.
2.  **Menu Driver Interface** (`menu_ctx_driver_t`): Defines the API that all menu drivers must implement.
3.  **Menu Driver Implementations**: Various visual styles (RGUI, XMB, MaterialUI, Ozone).

The `menu_ctx_driver_t` structure defines the following function pointers:
*   `init()` / `free()` - Initialization/deinitialization.
*   `render()` - Frame rendering.
*   `frame()` - Per-frame updates.
*   `populate_entries()` - Menu population.
*   `toggle()` - Menu state transitions.
*   `navigation_set()` / `navigation_clear()` - Navigation handling.
*   `environ()` - Driver-specific environment queries.

For details, see [Menu Drivers](#6.2).

Sources: [menu/menu_driver.h:199-216](), [menu/menu_driver.c:269-275](), [menu/drivers/rgui.c](), [menu/drivers/xmb.c:522-537](), [menu/drivers/materialui.c](), [menu/drivers/ozone.c]()

## Core Components

### Menu Display and Visual Elements

The menu display component (`menu_display.c`) provides rendering functionality, while the widgets system (`gfx_widgets.c`) handles overlay elements. The system manages textures, animations (via `gfx_animation.c`), and font rendering.

For details, see [Thumbnails and Visual Elements](#6.6).

Sources: [menu/menu_display.c](), [gfx/gfx_animation.c](), [menu/drivers/xmb.c:118-213]()

### Menu Input and Navigation

The menu input system (`menu_input.c`) processes user input for menu navigation, including keyboard, gamepad, and pointer/gesture detection. It maintains the navigation stack and handles search filtering.

For details, see [Menu Input and Navigation](#6.3).

Sources: [menu/menu_input.c](), [menu/menu_input.h:45-62]()

### Settings Management

The menu settings system (`menu_setting.c`) defines RetroArch's configuration options through the `rarch_setting_t` structure. Settings are organized in a hierarchical structure that maps to the menu's navigation layout, populated via macros like `CONFIG_BOOL()`, `CONFIG_UINT()`, and `CONFIG_FLOAT()`.

For details, see [Settings Management](#6.4).

Sources: [menu/menu_setting.c:376-497](), [menu/menu_setting.c:174-237](), [configuration.h:105-250]()

### Display List Generation

The display list system (`menu_displaylist.c`) populates menus with content dynamically. It handles filesystem browsing via `filebrowser_parse()` and maps settings enumerations to menu entries. The `menu_displaylist_state` struct manages the current file browser type, accessible via `filebrowser_get_type()` and modifiable by `filebrowser_set_type()`.

For details, see [Display List Generation](#6.1).

Sources: [menu/menu_displaylist.c:191-535](), [menu/menu_displaylist.c:173-189](), [menu/menu_displaylist.h:30-175]()

### Callback System

The callback system binds action handlers (OK, Left, Right, Start) to menu entries through the `menu_file_list_cbs_t` structure. These callbacks determine what happens when a user interacts with a menu item. For example, `menu_cbs_ok.c` contains the implementations for various `action_ok` functions, such as `action_ok_load_preset` or `action_ok_load_core`.

For details, see [Menu Callback System](#6.5).

Sources: [menu/cbs/menu_cbs_ok.c:113-230](), [menu/menu_cbs.h](), [menu/cbs/menu_cbs_sublabel.c:70-98]()

## Internationalization

The menu system supports multiple languages through a message hash system.

### Message Hash Architecture

```mermaid
graph LR
    A["enum msg_hash_enums<br/>msg_hash.h"] --> B["msg_hash_to_str()"]
    B --> C{"Current Language"}
    C -->|"English"| D["msg_hash_us.c<br/>MSG_HASH() macros"]
    C -->|"French"| E["msg_hash_fr.c"]
    C -->|"German"| F["msg_hash_de.c"]
    C -->|"Spanish"| G["msg_hash_es.c"]
    C -->|"Japanese"| H["msg_hash_ja.c"]
    C -->|"Other"| I["12+ more languages"]
    
    D --> J["Localized String"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

**Key Components**:
1.  **Enum Definitions** (`msg_hash.h`): Defines `enum msg_hash_enums` with values like `MENU_ENUM_LABEL_VALUE_MAIN_MENU`. [msg_hash.h:124-541]()
2.  **Translation Files** (`intl/msg_hash_us.h`): Maps enum values to localized strings using `MSG_HASH()` macros. [intl/msg_hash_us.h:25-69]()
3.  **Runtime Selection**: `msg_hash_to_str()` looks up the enum value in the current language table based on `user_language` setting. [configuration.h:255]()

Sources: [msg_hash.h:124-541](), [intl/msg_hash_us.h:25-69](), [configuration.h:255]()

## Menu Navigation Structure

RetroArch's menu is organized hierarchically, typically starting from the Main Menu and branching into specialized submenus.

```mermaid
graph TD
    A["Main Menu"] --> B["Load Core"]
    A --> C["Load Content"]
    A --> D["Settings"]
    A --> E["Online Updater"]
    A --> F["Information"]
    A --> G["Quit"]
    
    D --> D1["Drivers"]
    D --> D2["Video"]
    D --> D3["Audio"]
    D --> D4["Input"]
    D --> D5["Core"]
    D --> D6["User Interface"]
    
    C --> C1["File Browser"]
    C --> C2["Favorites"]
    C --> C3["History"]
    C --> C4["Playlists"]
```

Sources: [intl/msg_hash_us.h:25-241](), [menu/menu_displaylist.c:191-535]()

---

