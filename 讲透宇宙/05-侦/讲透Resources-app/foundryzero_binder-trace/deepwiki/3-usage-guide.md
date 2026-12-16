<!-- source: DeepWiki mcp.deepwiki.com · repo foundryzero/binder-trace · page 3 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [STRUCTURES.md](STRUCTURES.md)
- [binder-trace-after-config.png](binder-trace-after-config.png)
- [binder-trace-before-config.png](binder-trace-before-config.png)
- [binder_trace/binder_trace/__main__.py](binder_trace/binder_trace/__main__.py)

</details>



## Purpose and Scope

This page explains how to use binder-trace from the command line, including all available arguments, practical examples, and how to interact with the text user interface (TUI). For detailed information about filtering Binder transactions using `config.json`, see [Configuration and Filtering](#3.1). For in-depth discussion of Android version compatibility challenges, see [Android Version Compatibility](#3.2).

---

## Prerequisites

Before running binder-trace, ensure you have:

1. **Python 3.9 or higher** installed
2. **binder-trace installed** via `pip install binder-trace`
3. **A rooted Android device or emulator** with USB debugging enabled
4. **frida-server running** on the target device (see [Installation and Setup](#2))
5. **ADB running as root** (`adb root`)

**Optional (Linux only):** Install `xclip` or `xsel` for clipboard functionality:
```bash
sudo apt-get install xclip
# or
sudo apt-get install xsel
```

Sources: [README.md:14-44]()

---

## Command Structure

The basic command structure for binder-trace is:

```bash
binder-trace [OPTIONS] -a ANDROID_VERSION (-p PID | -n NAME)
```

At minimum, you must specify:
- **Target process:** Either `-p PID` or `-n NAME` (mutually exclusive)
- **Android version:** `-a VERSION` (required for structure compatibility)

Sources: [binder_trace/binder_trace/__main__.py:20-65]()

---

## Command-Line Arguments

The following table describes all available command-line arguments:

| Argument | Required | Description | Example |
|----------|----------|-------------|---------|
| `-p`, `--pid` | Yes* | Process ID to attach to | `-p 8334` |
| `-n`, `--name` | Yes* | Process name to attach to | `-n Messaging` |
| `-a`, `--android-version` | Yes | Android version (9, 10, 11, 12, 13, 14) | `-a 11` |
| `-d`, `--device` | No | Device identifier (defaults to USB device) | `-d emulator-5554` |
| `-s`, `--structpath` | No | Custom path to structure directory | `-s /path/to/structs/android11` |
| `-c`, `--config` | No | Path to configuration file for filtering | `-c config.json` |
| `--spawn` | No | Spawn process before attaching (requires `-n`) | `--spawn -n com.example.app` |
| `-h`, `--help` | No | Display help message | `-h` |

\* Either `-p` or `-n` must be specified, but not both.

### Argument Details

**Process Selection (`-p` or `-n`):**
- Use `-p` when you know the exact process ID
- Use `-n` for process name matching (e.g., "Messaging", "Phone", "Settings")
- Only one of these options can be specified at a time

**Android Version (`-a`):**
- **Critical:** Must match your device's Android version for accurate parsing
- Supported versions: 9, 10, 11, 12, 13, 14
- Loads version-specific structure definitions from the embedded structs directory
- See [Android Version Compatibility](#3.2) for why exact matching matters

**Device Selection (`-d`):**
- Optional; defaults to USB-connected device if only one is present
- Use `adb devices` to list available device identifiers
- Example identifiers: `emulator-5554`, `192.168.1.100:5555`

**Structure Path (`-s`):**
- Optional; overrides default structure directory
- Default path: `binder_trace/structs/{android_version}/`
- Useful for custom structure definitions or testing

**Configuration File (`-c`):**
- Optional; specifies a JSON file with filtering rules
- See [Configuration and Filtering](#3.1) for detailed syntax
- Can be reloaded at runtime with the `r` key

**Spawn Mode (`--spawn`):**
- Spawns the target process before attaching the hook
- **Requires** `-n` option with a valid process identifier
- Useful for capturing startup transactions

Sources: [binder_trace/binder_trace/__main__.py:32-63](), [README.md:46-57]()

---

## Identifying Target Process and Device

### Step 1: List Available Devices

```bash
adb devices
```

Example output:
```
List of devices attached
emulator-5554   device
192.168.1.100:5555  device
```

### Step 2: List Running Processes

Use `frida-ps` to list processes on the target device:

```bash
frida-ps -Ua  # List applications
```

Example output:
```
 PID  Name           Identifier
----  -------------  ----------------------------
8334  Messaging      com.android.messaging
7941  Phone          com.android.dialer
9607  Settings       com.android.settings
```

Or use `adb shell ps` for a full process list.

Sources: [README.md:64-77]()

---

## Running binder-trace

### Basic Example: Attach by Process Name

```bash
binder-trace -d emulator-5554 -n Messaging -a 11
```

This command:
1. Connects to device `emulator-5554`
2. Attaches to the process named "Messaging"
3. Uses Android 11 structure definitions

### Example: Attach by Process ID

```bash
binder-trace -d emulator-5554 -p 8334 -a 13
```

### Example: Using Custom Structure Path

```bash
binder-trace -n Phone -a 12 -s /custom/structs/android-12.1.0_r27
```

### Example: With Configuration File

```bash
binder-trace -n Contacts -a 13 -c ./config.json
```

### Example: Spawn Mode

```bash
binder-trace -n com.android.messaging -a 11 --spawn
```

This spawns the Messaging app and immediately attaches before it starts executing.

### Execution Flow

The following diagram shows how command-line arguments flow through the initialization process:

```mermaid
flowchart TD
    CLI["CLI Invocation<br/>binder-trace -n Messaging -a 11"] --> ArgParse["setupArgParser()<br/>__main__.py:20"]
    ArgParse --> Validate["Argument Validation<br/>__main__.py:68-92"]
    
    Validate --> StructMap["Struct Path Resolution<br/>structs_dict mapping<br/>__main__.py:73-84"]
    StructMap --> StructPath["struct_path<br/>'structs/android11'"]
    
    Validate --> ProcessTarget["Process Target<br/>args.pid or args.name"]
    
    StructPath --> Injector["FridaInjector(target,<br/>struct_path, version, device)<br/>generator.py"]
    ProcessTarget --> Injector
    
    Injector --> Start["injector.start()<br/>Begins interception"]
    Start --> TUI["start_ui(block_queue,<br/>pause_unpause, config)<br/>tui/interface.py"]
    
    TUI --> Display["TUI Display Loop<br/>Renders transactions"]
    
    style CLI fill:#e1f5ff
    style Injector fill:#fff4e1
    style TUI fill:#e1ffe1
```

**Diagram: Command-Line to Runtime Flow** - Shows how CLI arguments are processed through `setupArgParser()` and `FridaInjector` initialization to start the TUI.

Sources: [binder_trace/binder_trace/__main__.py:68-111]()

---

## Understanding the TUI Output

Once binder-trace starts, you'll see a text-based user interface divided into three main panes:

```mermaid
graph TB
    subgraph TUI["Text User Interface"]
        FreqPane["Frequency Pane<br/>(Top)<br/>Shows transaction<br/>frequency by interface/method"]
        TransPane["Transaction Pane<br/>(Middle)<br/>Lists individual<br/>transactions chronologically"]
        DetailPane["Detail Pane<br/>(Bottom)<br/>Shows parsed fields<br/>of selected transaction"]
    end
    
    FreqPane -->|"Select interface"| TransPane
    TransPane -->|"Select transaction"| DetailPane
    
    BlockQueue["block_queue<br/>(from FridaInjector)"] -->|"Supplies<br/>Block objects"| TUI
```

**Diagram: TUI Structure** - The three-pane interface showing the relationship between frequency view, transaction list, and transaction details.

### Pane Descriptions

**Frequency Pane (Top):**
- Groups transactions by interface and method
- Shows call counts for each interface/method combination
- Use `w`/`s` to jump between interfaces
- Press `Enter` to toggle filtering

**Transaction Pane (Middle):**
- Lists individual Binder transactions in chronological order
- Each line shows: timestamp, interface, method, direction (→ or ←)
- Direction indicators:
  - `→` : TRANSACT (call)
  - `←` : REPLY (response)

**Detail Pane (Bottom):**
- Shows the parsed Parcel fields for the selected transaction
- Displays hierarchical structure of data
- Shows data types and values

### Example Output Interpretation

```
android.content.IContentProvider                              Count: 150
  └─ query (Code: 1)                                          Count: 75

Transaction: 2023-10-15 14:32:15.123
→ android.content.IContentProvider::query
  ├─ uri: content://contacts/people/1
  ├─ projection: ["name", "phone"]
  └─ selection: null
```

This shows a `query` call to the Content Provider interface with parsed arguments.

Sources: [README.md:80-148]()

---

## TUI Controls

### Global Controls

These controls work in any pane:

| Key | Action |
|-----|--------|
| `↑` | Move cursor up |
| `↓` | Move cursor down |
| `Shift+↑` | Page up |
| `Shift+↓` | Page down |
| `Home` | Go to top of pane |
| `End` | Go to bottom of pane |
| `Tab` | Switch to next pane |
| `Shift+Tab` | Switch to previous pane |
| `Ctrl+C` | Copy current pane contents to clipboard |
| `Space` | Pause/unpause transaction recording |
| `c` | Clear all transactions |
| `h` | Open help dialog |
| `r` | Reload configuration file (if `-c` was specified) |
| `q` | Quit binder-trace |

### Frequency Pane Controls

Additional controls when the frequency pane is focused:

| Key | Action |
|-----|--------|
| `p` | Toggle sort order (ascending/descending) |
| `w` | Jump to next interface |
| `s` | Jump to previous interface |
| `a` | Enable all filters |
| `n` | Disable all filters |
| `Enter` | Toggle filter for selected interface/method |

Sources: [README.md:80-109]()

---

## Android Version Selection

### Version Mapping

The `-a` flag maps to specific structure directories:

| Flag Value | Structure Directory | AOSP Tag |
|------------|-------------------|----------|
| `9` | `android9` | Android 9 |
| `10` | `android10` | Android 10 |
| `11` | `android11` | Android 11 |
| `12` | `android-12.1.0_r27` | Android 12.1.0 r27 |
| `13` | `android13.0.0-r_49` | Android 13.0.0 r49 |
| `14` | `android-14.0.0_r28` | Android 14.0.0 r28 |

### Why Version Matters

The Android version flag (`-a`) is **critical** because:

1. **Interface method numbering varies** between Android versions
2. **Parcelable structures change** when fields are added/removed
3. **No runtime versioning information** exists in Binder protocol
4. **Incorrect version causes misinterpretation** of transaction data

The following diagram illustrates how version selection affects parsing:

```mermaid
flowchart LR
    Device["Device Running<br/>Android 11"] --> RawData["Raw Parcel Bytes<br/>+ Metadata"]
    
    RawData --> Parser["ParcelParser"]
    
    UserChoice["-a 11 flag"] --> StructLoader["Structure Loader<br/>__main__.py:73-84"]
    StructLoader --> Structs11["structs/android11/"]
    
    Structs11 --> Parser
    Parser --> Correct["✓ Correct Parsing<br/>Method names match<br/>Fields align"]
    
    WrongChoice["-a 12 flag"] -.-> StructLoader2["Structure Loader"]
    StructLoader2 -.-> Structs12["structs/android-12.1.0_r27/"]
    Structs12 -.-> Parser
    Parser -.-> Wrong["✗ Incorrect Parsing<br/>Method names wrong<br/>Fields misaligned"]
    
    style Correct fill:#e1ffe1
    style Wrong fill:#ffe1e1
```

**Diagram: Android Version Impact on Parsing** - Shows how choosing the correct Android version leads to accurate parsing, while version mismatch causes errors.

**Key Points:**
- Always match the `-a` flag to your device's actual Android version
- Check device version with: `adb shell getprop ro.build.version.release`
- Minor version differences (e.g., 11.0 vs 11.1) may work but aren't guaranteed
- For custom ROMs or OEM variants, you may need custom structure files

For detailed information about structure compatibility and how to request custom structure sets, see [Android Version Compatibility](#3.2).

Sources: [binder_trace/binder_trace/__main__.py:73-88](), [README.md:149-154](), [STRUCTURES.md:1-35]()

---

## Typical Workflow

1. **Start frida-server** on the target device
2. **Identify the target** device and process using `adb devices` and `frida-ps`
3. **Launch binder-trace** with appropriate flags
4. **Interact with the target app** to generate Binder transactions
5. **Navigate the TUI** to explore transactions
6. **Apply filters** using the frequency pane or config file (see [Configuration and Filtering](#3.1))
7. **Copy interesting data** using `Ctrl+C`
8. **Quit** with `q` when done

---

## Common Issues

### "Struct path not found"

**Problem:** The structure directory for the specified Android version doesn't exist.

**Solution:** 
- Verify the Android version is one of: 9, 10, 11, 12, 13, 14
- If using `-s`, ensure the custom path exists and contains `.struct` files
- Check that binder-trace was installed correctly

### "Failed to spawn: unable to find process with name '...'"

**Problem:** Using `--spawn` with an invalid process identifier.

**Solution:**
- Ensure the identifier is a valid package name (e.g., `com.android.messaging`)
- Don't use display names like "Messaging" with `--spawn`
- Use `pm list packages` to find valid package names

### No transactions appearing

**Problem:** The TUI is blank or no new transactions are captured.

**Solution:**
- Verify the target process is actually using Binder (system services do)
- Interact with the target app to trigger IPC calls
- Check if the hook attached successfully in the logs
- Verify frida-server is running and accessible

### Incorrect method names or garbled data

**Problem:** Method names don't match expected interface methods, or parsed data is nonsensical.

**Solution:**
- **Most likely cause:** Wrong Android version specified with `-a`
- Verify your device's exact Android version
- See [Android Version Compatibility](#3.2) for detailed troubleshooting

Sources: [binder_trace/binder_trace/__main__.py:86-92](), [README.md:59-77]()

---

## Next Steps

- **To filter transactions**: See [Configuration and Filtering](#3.1) for details on creating `config.json` files
- **Version compatibility issues**: See [Android Version Compatibility](#3.2) for in-depth explanation of structure challenges
- **Architecture overview**: See [Architecture Overview](#4) to understand how the components work together

---

**Sources:**
- [README.md:1-154]()
- [binder_trace/binder_trace/__main__.py:1-115]()
- [STRUCTURES.md:1-35]()

---

