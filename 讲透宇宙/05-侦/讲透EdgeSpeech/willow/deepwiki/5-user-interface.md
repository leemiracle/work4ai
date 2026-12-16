<!-- source: DeepWiki mcp.deepwiki.com · repo toverainc/willow · page 5 User Interface · fetched 2026-11-25 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/display.c](main/display.c)
- [main/display.h](main/display.h)
- [main/net/ethernet.c](main/net/ethernet.c)
- [main/network.c](main/network.c)
- [main/network.h](main/network.h)
- [main/slvgl.c](main/slvgl.c)
- [main/slvgl.h](main/slvgl.h)
- [main/ui.c](main/ui.c)

</details>



This document covers Willow's user interface system, which provides visual feedback and touch interaction capabilities on supported hardware platforms. The UI system is built on top of the LVGL (Light and Versatile Graphics Library) framework and integrates with the display hardware, touch controllers, and system status reporting.

For display hardware configuration and backlight management, see [Display System](#5.1). For LVGL framework setup and touch controller integration, see [LVGL Integration](#5.2). For button and touch input processing, see [Input Handling](#5.3).

## System Architecture

The user interface system consists of three main layers: hardware abstraction for displays and touch controllers, LVGL graphics framework integration, and application-level UI components that provide status feedback and user interaction.

```mermaid
graph TB
    subgraph "Application Layer"
        UI_INIT["init_ui()"]
        UI_ERROR["ui_pr_err()"]
        NET_STATUS["Network Status Updates"]
    end
    
    subgraph "LVGL Integration Layer"
        LVGL_DISPLAY["init_lvgl_display()"]
        LVGL_TOUCH["init_lvgl_touch()"]
        LVGL_PORT["lvgl_port"]
        EVENT_HANDLERS["cb_scr(), cb_btn_cancel()"]
    end
    
    subgraph "Hardware Abstraction Layer"
        DISPLAY_INIT["init_display()"]
        BACKLIGHT["display_set_backlight()"]
        LCD_PANEL["hdl_lcd"]
        TOUCH_DETECT["Touch Controller Detection"]
    end
    
    subgraph "Hardware Components"
        LCD_HARDWARE["LCD Panel"]
        TOUCH_HARDWARE["Touch Controller (GT911/TT21100)"]
        BACKLIGHT_PWM["LEDC Backlight PWM"]
    end
    
    UI_INIT --> LVGL_DISPLAY
    UI_INIT --> LVGL_TOUCH
    NET_STATUS --> LVGL_PORT
    
    LVGL_DISPLAY --> DISPLAY_INIT
    LVGL_TOUCH --> TOUCH_DETECT
    EVENT_HANDLERS --> LVGL_PORT
    
    DISPLAY_INIT --> LCD_PANEL
    DISPLAY_INIT --> BACKLIGHT
    TOUCH_DETECT --> TOUCH_HARDWARE
    
    LCD_PANEL --> LCD_HARDWARE
    BACKLIGHT --> BACKLIGHT_PWM
```

Sources: [main/ui.c:11-107](), [main/slvgl.c:79-235](), [main/display.c:19-91]()

## UI Component Structure

The UI system creates a standardized layout with multiple text labels and a cancel button for user interaction during voice recognition sessions.

```mermaid
graph TB
    subgraph "LVGL Objects (lv_obj_t)"
        SCREEN["lv_scr_act()"]
        HEADER["lbl_hdr"]
        LINE1["lbl_ln1"]
        LINE2["lbl_ln2"]
        LINE3["lbl_ln3"]
        LINE4["lbl_ln4"]
        LINE5["lbl_ln5"]
        CANCEL_BTN["btn_cancel"]
        CANCEL_LBL["lbl_btn_cancel"]
    end
    
    subgraph "Event Callbacks"
        SCREEN_CB["cb_scr()"]
        CANCEL_CB["cb_btn_cancel()"]
    end
    
    subgraph "Style Configuration"
        WILLOW_STYLE["lv_st_willow"]
        COLORS["lv_clr_willow, lv_clr_willow_alt"]
        FONT["lv_font_willow"]
    end
    
    SCREEN --> HEADER
    SCREEN --> LINE1
    SCREEN --> LINE2
    SCREEN --> LINE3
    SCREEN --> LINE4
    SCREEN --> LINE5
    SCREEN --> CANCEL_BTN
    CANCEL_BTN --> CANCEL_LBL
    
    SCREEN --> SCREEN_CB
    CANCEL_BTN --> CANCEL_CB
    
    WILLOW_STYLE --> COLORS
    WILLOW_STYLE --> FONT
    WILLOW_STYLE --> HEADER
    WILLOW_STYLE --> LINE1
    WILLOW_STYLE --> LINE2
    WILLOW_STYLE --> LINE3
    WILLOW_STYLE --> LINE4
    WILLOW_STYLE --> LINE5
```

Sources: [main/ui.c:18-91](), [main/slvgl.h:1-2]()

## Display Hardware Management

The display system handles LCD panel initialization, backlight control, and hardware-specific configurations across different Willow device variants.

| Hardware Type | Backlight Logic | Default Brightness |
|---------------|----------------|-------------------|
| `WILLOW_HW_ESP32_S3_BOX_LITE` | Inverted (0=on) | 700 |
| `WILLOW_HW_ESP32_S3_BOX` | Normal (1023=on) | 700 |
| `WILLOW_HW_ESP32_S3_BOX_3` | Normal (1023=on) | 700 |

The display initialization process configures LEDC PWM for backlight control and integrates with the ESP-ADF audio board LCD peripheral system.

Sources: [main/display.c:19-91](), [main/display.h:7-11]()

## Touch Controller Integration

The system automatically detects and configures supported touch controllers through I2C bus probing.

```mermaid
flowchart TD
    START["init_lvgl_touch()"]
    HW_CHECK{"Hardware Type Check"}
    PROBE_GT911_PRIMARY["Probe GT911 0x5D"]
    PROBE_GT911_BACKUP["Probe GT911 0x14"]
    PROBE_TT21100["Probe TT21100 0x24"]
    
    INIT_GT911["Initialize GT911"]
    INIT_TT21100["Initialize TT21100"]
    
    CONFIG_LVGL["Configure LVGL Touch"]
    SET_CURSOR["Set Hand Cursor"]
    
    ERROR["Return ESP_ERR_NOT_FOUND"]
    
    START --> HW_CHECK
    HW_CHECK -->|"ESP32_S3_BOX variants"| PROBE_GT911_PRIMARY
    HW_CHECK -->|"Other hardware"| ERROR
    
    PROBE_GT911_PRIMARY -->|"Found"| INIT_GT911
    PROBE_GT911_PRIMARY -->|"Not found"| PROBE_GT911_BACKUP
    PROBE_GT911_BACKUP -->|"Found"| INIT_GT911
    PROBE_GT911_BACKUP -->|"Not found"| PROBE_TT21100
    PROBE_TT21100 -->|"Found"| INIT_TT21100
    PROBE_TT21100 -->|"Not found"| ERROR
    
    INIT_GT911 --> CONFIG_LVGL
    INIT_TT21100 --> CONFIG_LVGL
    
    CONFIG_LVGL --> SET_CURSOR
```

Sources: [main/slvgl.c:147-235]()

## Event Handling and Interaction

The UI system provides two main event handlers for user interaction and display power management.

### Screen Touch Events

The `cb_scr()` function handles screen touch events to manage display timeout and backlight control:

```c
// Screen event handling in cb_scr()
case LV_EVENT_PRESSED:
    reset_timer(hdl_display_timer, display_timeout, true);
    display_set_backlight(true, false);
    
case LV_EVENT_RELEASED:
    reset_timer(hdl_display_timer, display_timeout, false);
```

### Cancel Button Events

The `cb_btn_cancel()` function sends stop messages to the audio recording queue when the cancel button is pressed:

```c
// Cancel button handling
q_msg msg = MSG_STOP;
xQueueSend(q_rec, &msg, 0);
```

Sources: [main/slvgl.c:54-77]()

## Status Display Integration

The UI integrates with various system components to provide real-time status feedback during operation.

### Network Connection Status

During WiFi initialization, the network system updates UI labels to show connection progress:

```c
// WiFi connection status display
lv_label_set_text_static(lbl_ln4, "Connecting to Wi-Fi...");
```

### Speech Recognition Mode Display

The UI shows different startup messages based on the configured speech recognition mode:

| Configuration | Display Message |
|---------------|----------------|
| `speech_rec_mode = "Multinet"` | "Starting up (local)..." |
| `speech_rec_mode = "WIS"` | "Starting up (server)..." |

### Error Display System

The `ui_pr_err()` function provides a standardized way to display error messages on lines 3 and 4 of the interface, with automatic fallback to console logging if the display is not available.

Sources: [main/network.c:191-196](), [main/ui.c:92-101](), [main/ui.c:109-144]()

## Configuration Options

The UI system supports several configuration parameters that control behavior and appearance:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `lvgl_lock_timeout` | 500ms | LVGL port lock timeout |
| `display_timeout` | Variable | Screen backlight timeout |
| `lcd_brightness` | 700 | Backlight brightness level |

The system also supports custom fonts and styling when `CONFIG_LV_USE_FS_POSIX` is enabled, loading the Tonnelier font from `/spiffs/user/font/tonnelier.bin`.

Sources: [main/slvgl.c:20-21](), [main/display.c:10](), [main/ui.c:52-67]()

---

