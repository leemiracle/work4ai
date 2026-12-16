<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/android_world · page 3 Android Device Interaction · fetched 2026-11-24 -->

# Android Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/env/actuation.py](android_world/env/actuation.py)
- [android_world/env/actuation_test.py](android_world/env/actuation_test.py)
- [android_world/env/adb_utils.py](android_world/env/adb_utils.py)
- [android_world/env/adb_utils_test.py](android_world/env/adb_utils_test.py)
- [android_world/env/json_action.py](android_world/env/json_action.py)

</details>



This wiki page documents how Android World interacts with Android devices. It explains the mechanisms by which agents send commands to Android devices, how actions are represented, and the utilities provided for device interaction. For information about UI representation and accessibility tree extraction, see [UI Representation System](#2.3). For details on specific action implementations in agents, see [Agents](#4).

## Action Representation

Actions in Android World are represented using the `JSONAction` class, which provides a structured way to define operations that can be performed on an Android device.

```mermaid
classDiagram
    class JSONAction {
        +String action_type
        +int index
        +int x
        +int y
        +String text
        +String direction
        +String goal_status
        +String app_name
        +String keycode
        +json_str()
    }
    
    class ActionTypes {
        CLICK
        DOUBLE_TAP
        SCROLL
        SWIPE
        INPUT_TEXT
        NAVIGATE_HOME
        NAVIGATE_BACK
        KEYBOARD_ENTER
        OPEN_APP
        WAIT
        LONG_PRESS
    }
    
    JSONAction --> ActionTypes : "uses"
```

Sources: [android_world/env/json_action.py:80-152]()

Each `JSONAction` instance represents a single operation to be performed on the device, such as tapping the screen, typing text, or navigating through the UI. The attributes of a `JSONAction` determine what operation will be performed and how:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `action_type` | Type of action to perform | `'click'`, `'input_text'`, `'scroll'` |
| `index` | Index of UI element to interact with | `0` (first element in list) |
| `x`, `y` | Screen coordinates for interaction | `(500, 800)` (tap position) |
| `text` | Text to input | `'Hello World'` |
| `direction` | Direction for scrolling/swiping | `'up'`, `'down'`, `'left'`, `'right'` |
| `app_name` | Name of app to launch | `'google chrome'` |
| `keycode` | Android keycode to send | `'KEYCODE_ENTER'` |

Sources: [android_world/env/json_action.py:15-186]()

## Action Execution Flow

When an agent decides to perform an action, it creates a `JSONAction` object that is passed through the actuation system to be translated into ADB commands that interact with the Android device.

```mermaid
flowchart TD
    subgraph "Agent Layer"
        A["Agent (M3A/T3A)"]
    end
    
    subgraph "Action Layer"
        JA["JSONAction"]
    end
    
    subgraph "Actuation Layer"
        EA["execute_adb_action()"]
    end
    
    subgraph "ADB Utilities Layer"
        TS["tap_screen()"]
        TT["type_text()"]
        SC["generate_swipe_command()"]
        LA["launch_app()"]
        GR["issue_generic_request()"]
        Other["Other ADB Utilities"]
    end
    
    subgraph "Device Interaction"
        ADB["ADB Commands"]
        Device["Android Device"]
    end
    
    A --> JA
    JA --> EA
    EA --> TS
    EA --> TT
    EA --> SC
    EA --> LA
    EA --> Other
    TS --> GR
    TT --> GR
    SC --> GR
    LA --> GR
    Other --> GR
    GR --> ADB
    ADB --> Device
```

Sources: 
- [android_world/env/actuation.py:28-207]()
- [android_world/env/adb_utils.py:15-143]()

The central function in this flow is `execute_adb_action()`, which takes a `JSONAction` and translates it into the appropriate ADB command:

1. The function examines the `action_type` and other attributes of the `JSONAction`
2. Based on the action type, it calls the appropriate ADB utility function
3. The ADB utility function generates and issues the corresponding ADB command
4. The ADB command is executed on the Android device

Sources: [android_world/env/actuation.py:28-207]()

## ADB Utilities

Android World provides a comprehensive set of utilities for interacting with Android devices through ADB. These utilities are organized by function and provide a high-level interface for common operations.

```mermaid
classDiagram
    class adb_utils {
        +tap_screen(x, y, env)
        +double_tap(x, y, env)
        +long_press(x, y, env)
        +type_text(text, env)
        +press_home_button(env)
        +press_back_button(env)
        +press_enter_button(env)
        +press_keyboard_generic(keycode, env)
        +issue_generic_request(args, env)
        +start_activity(activity, extra_args, env)
        +get_current_activity(env)
        +launch_app(app_name, env)
        +close_app(app_name, env)
        +get_all_apps(env)
    }
    
    class AdbFunctionCategories {
        "Navigation Functions"
        "Screen Interaction"
        "Text Input"
        "App Management"
        "Device Settings"
        "File Operations"
    }
    
    adb_utils --> AdbFunctionCategories : "organized by"
```

Sources: [android_world/env/adb_utils.py:143-1183]()

### Screen Interaction Functions

These functions allow for direct interaction with the device screen:

| Function | Description |
|----------|-------------|
| `tap_screen(x, y, env)` | Taps the screen at specified coordinates |
| `double_tap(x, y, env)` | Double taps the screen at specified coordinates |
| `long_press(x, y, env)` | Performs a long press at specified coordinates |
| `generate_swipe_command(start_x, start_y, end_x, end_y, duration_ms)` | Generates a command for swiping the screen |
| `generate_drag_and_drop_command(start_x, start_y, end_x, end_y, duration_ms)` | Generates a command for drag-and-drop actions |

Sources: [android_world/env/adb_utils.py:231-771]()

### Navigation Functions

These functions handle UI navigation:

| Function | Description |
|----------|-------------|
| `press_home_button(env)` | Presses the Home button |
| `press_back_button(env)` | Presses the Back button |
| `press_enter_button(env)` | Presses the Enter button |
| `press_keyboard_generic(keycode, env)` | Presses a specified keyboard key |

Sources: [android_world/env/adb_utils.py:311-423]()

### Text Input Functions

These functions handle text input:

| Function | Description |
|----------|-------------|
| `type_text(text, env)` | Types the specified text |
| `_adb_text_format(text)` | Prepares text for use with ADB |
| `_split_words_and_newlines(text)` | Splits text into words and newlines for typing |
| `get_clipboard_contents(env)` | Gets the clipboard content |
| `set_clipboard_contents(content, env)` | Sets the clipboard content |

Sources: [android_world/env/adb_utils.py:426-1196]()

### App Management Functions

These functions handle app launching and management:

| Function | Description |
|----------|-------------|
| `launch_app(app_name, env)` | Launches an app by name |
| `close_app(app_name, env)` | Closes an app by name |
| `start_activity(activity, extra_args, env)` | Starts a specific Android activity |
| `get_current_activity(env)` | Gets the currently active activity |
| `get_all_package_names(env)` | Gets all installed package names |
| `get_all_apps(env)` | Gets all installed apps |
| `clear_app_data(package_name, env)` | Clears app data |

Sources: [android_world/env/adb_utils.py:543-705]()

### Device Settings Functions

These functions control device settings:

| Function | Description |
|----------|-------------|
| `toggle_wifi(env, on_or_off)` | Toggles WiFi on or off |
| `toggle_bluetooth(env, on_or_off)` | Toggles Bluetooth on or off |
| `set_brightness(max_or_min, env)` | Sets screen brightness |
| `toggle_airplane_mode(on_or_off, env)` | Toggles airplane mode |
| `check_airplane_mode(env)` | Checks if airplane mode is enabled |
| `change_orientation(orientation, env)` | Changes screen orientation |

Sources: [android_world/env/adb_utils.py:874-1147]()

## Action Implementation

The `execute_adb_action()` function is the central component that translates `JSONAction` objects into ADB commands. It handles different action types and ensures the appropriate ADB utility functions are called.

```mermaid
flowchart TD
    subgraph "Execute ADB Action"
        EA["execute_adb_action()"]
        
        subgraph "Click Actions"
            CL["click"]
            DT["double_tap"]
            LP["long_press"]
        end
        
        subgraph "Text Actions"
            IT["input_text"]
            KE["keyboard_enter"]
            PK["press_keyboard"]
        end
        
        subgraph "Navigation Actions"
            NH["navigate_home"]
            NB["navigate_back"]
        end
        
        subgraph "Gesture Actions"
            SC["scroll"]
            SW["swipe"]
            DD["drag_and_drop"]
        end
        
        subgraph "App Actions"
            OA["open_app"]
            LA["launch_adb_activity"]
        end
        
        subgraph "Other Actions"
            W["wait"]
            CO["change_orientation"]
        end
    end
    
    EA --> CL
    EA --> DT
    EA --> LP
    EA --> IT
    EA --> KE
    EA --> PK
    EA --> NH
    EA --> NB
    EA --> SC
    EA --> SW
    EA --> DD
    EA --> OA
    EA --> LA
    EA --> W
    EA --> CO
```

Sources: [android_world/env/actuation.py:28-207]()

The function flow generally follows these steps:

1. Determine the action type from the `JSONAction`
2. Extract relevant parameters (index, coordinates, text, etc.)
3. If needed, calculate actual screen coordinates from UI element index
4. Call the appropriate ADB utility function with extracted parameters
5. Handle any special cases or additional commands

For click-type actions, it first determines whether to use the provided coordinates or to calculate coordinates from a UI element index. For text input, it may first focus on a text field before typing. For scrolling and swiping, it calculates appropriate start and end coordinates based on the desired direction.

Sources: [android_world/env/actuation.py:42-206]()

## Utility Functions for Finding UI Elements

Android World also provides utility functions to find and interact with UI elements by their text content:

| Function | Description |
|----------|-------------|
| `find_and_click_element(element_text, env, case_sensitive)` | Finds and clicks a UI element with specified text |
| `_wait_and_find_click_element(target_text, env, case_sensitive)` | Waits for an element with specified text to appear |
| `_find_target_element(ui_elements, target_text, case_sensitive)` | Finds the element closest to the target text |
| `_levenshtein_distance(s1, s2)` | Calculates text similarity for element matching |

These functions allow for more semantic interactions with the device, where elements can be found by their content rather than by coordinates or indices.

Sources: [android_world/env/actuation.py:209-295]()

## Summary

The Android Interaction system in Android World provides a comprehensive framework for interacting with Android devices. It abstracts low-level ADB commands into a high-level action representation through the `JSONAction` class and provides a rich set of utilities for various types of device interactions. 

The modular design allows agents to express their intentions in terms of higher-level actions, which are then translated into the appropriate sequence of ADB commands to be executed on the device. This abstraction simplifies agent development while providing full access to the device's capabilities.

---

