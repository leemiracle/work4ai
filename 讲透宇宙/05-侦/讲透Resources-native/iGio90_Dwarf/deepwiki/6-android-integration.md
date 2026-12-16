<!-- source: DeepWiki mcp.deepwiki.com · repo iGio90/Dwarf · page 6 Android Integration · fetched 2026-11-16 -->

# Android Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwarf_debugger/lib/adb.py](dwarf_debugger/lib/adb.py)
- [dwarf_debugger/lib/core.js](dwarf_debugger/lib/core.js)
- [dwarf_debugger/strace.py](dwarf_debugger/strace.py)
- [dwarf_debugger/ui/app.py](dwarf_debugger/ui/app.py)
- [dwarf_debugger/ui/device_window.py](dwarf_debugger/ui/device_window.py)
- [dwarf_debugger/ui/panels/panel_java_trace.py](dwarf_debugger/ui/panels/panel_java_trace.py)
- [dwarf_debugger/ui/widgets/device_bar.py](dwarf_debugger/ui/widgets/device_bar.py)
- [dwarf_debugger/version.py](dwarf_debugger/version.py)
- [setup.py](setup.py)
- [strace.py](strace.py)

</details>



This page describes how Dwarf manages Android devices: how it combines ADB shell commands with the Frida device manager to locate a USB device, verify root access, install or start the Frida server, and finally expose that device to the session layer for process attach or spawn. The scope covers the `Adb` class, the `DeviceBar` UI widget, and the two background worker threads that drive device enumeration and Frida server updates.

For a detailed reference on every public method of the `Adb` class, see [ADB Layer](#6.1). For how the resulting device object is consumed during session lifecycle (attach/spawn), see [Session Management](#4.2) and [Device Window and Device Bar](#5.2).

---

## Overview

Android support in Dwarf is built from three cooperating layers:

| Layer | Primary class | File |
|---|---|---|
| ADB shell bridge | `Adb` | `dwarf_debugger/lib/adb.py` |
| Device status UI + Frida lifecycle | `DeviceBar` | `dwarf_debugger/ui/widgets/device_bar.py` |
| Process/spawn selection dialog | `DeviceWindow` | `dwarf_debugger/ui/device_window.py` |
| Frida binary installer | `FridaUpdateThread` | `dwarf_debugger/ui/widgets/device_bar.py` |
| Frida device enumerator | `DevicesUpdateThread` | `dwarf_debugger/ui/widgets/device_bar.py` |

When the `android` session type is selected, `DeviceWindow` is constructed with `device='usb'`. Because no Frida device is available yet (the device is `None`), `DeviceBar` is inserted into the dialog to handle detection and server management before the process list can be populated.

**Component relationship diagram**

```mermaid
graph TD
    DW["DeviceWindow\n(device_window.py)"] -->|"device_type=usb, device=None"| DB["DeviceBar\n(device_bar.py)"]
    DB -->|"Adb()"| ADB["Adb\n(adb.py)"]
    DB -->|"Git().get_frida_version()"| GIT["Git\n(lib/git.py)"]
    DB --> DUT["DevicesUpdateThread\n(device_bar.py)"]
    DB --> FUT["FridaUpdateThread\n(device_bar.py)"]
    FUT --> ADB
    DUT -->|"frida.get_device_manager()\n.enumerate_devices()"| FridaDM["frida DeviceManager"]
    ADB -->|"adb -s serial shell ..."| ADBBIN["adb binary (host PATH)"]
    DW --> PL["ProcessList\n(ui/widgets/process_list.py)"]
    DW --> SL["SpawnsList\n(ui/widgets/spawns_list.py)"]
```

Sources: [dwarf_debugger/ui/device_window.py:31-78](), [dwarf_debugger/ui/widgets/device_bar.py:206-258](), [dwarf_debugger/lib/adb.py:24-49]()

---

## Android Session Type

In `DeviceWindow.__init__`, the `device` parameter determines which Frida handle to acquire at construction time:

| `device` argument | Frida call | DeviceBar shown? |
|---|---|---|
| `'local'` | `frida.get_local_device()` | No |
| `'usb'` | — (`self.device = None`) | **Yes** |
| `'ios'` | `frida.get_usb_device()` | No |
| `'remote'` | `frida.get_remote_device()` | No |

For `'usb'`, `self.device` starts as `None` and is only assigned after `DeviceBar` emits `onDeviceUpdated` with a confirmed device ID. Until then, `ProcessList` and `SpawnsList` have no device to query.

Sources: [dwarf_debugger/ui/device_window.py:52-68](), [dwarf_debugger/ui/device_window.py:91-95]()

---

## DeviceBar

`DeviceBar` is a `QWidget` subclass that only activates when `device_type == 'usb'`; for all other session types, `__init__` returns early without creating any widgets.

[dwarf_debugger/ui/widgets/device_bar.py:220-225]()

On construction, `DeviceBar`:
1. Instantiates `Adb()` and checks `self._adb.min_required` — raises an exception if ADB is unavailable or no device is reachable.
2. Calls `Git().get_frida_version()` to fetch the latest Frida release metadata from GitHub. The resulting download URLs are stored in `updated_frida_assets_url`, keyed by architecture (e.g. `'arm64'`, `'arm'`, `'x86'`).
3. Registers callbacks on `frida.get_device_manager()` for `'added'` and `'removed'` events so the UI reacts to hotplug.
4. Starts a polling `QTimer` (500ms interval) that periodically launches `DevicesUpdateThread` while no device has been confirmed.

### DeviceBar signals

| Signal | Emitted when |
|---|---|
| `onDeviceUpdated(str)` | Frida server confirmed running; passes device ID |
| `onDeviceSelected(str)` | (declared but not emitted in current code) |
| `onDeviceChanged(str)` | User changes device selection in combobox |

`DeviceWindow` connects `onDeviceUpdated` to its `_update_device()` slot, which calls `frida.get_device(device_id)` and assigns the result to both `proc_list.device` and `spawn_list.device`, unlocking the process/spawn lists.

Sources: [dwarf_debugger/ui/widgets/device_bar.py:206-260](), [dwarf_debugger/ui/device_window.py:145-153]()

### Device state machine and button visibility

`_check_device(frida_device)` is the core decision method. It calls `Adb.available()` and `Adb.is_frida_running()` to determine which action button to expose:

**DeviceBar._check_device state diagram**

```mermaid
flowchart TD
    A["_check_device(frida_device) called"] --> B{"Adb.available()\nadb + dev + (root or su)"}
    B -->|"False"| C{"Adb.non_root_available()\nadb + dev only"}
    C -->|"True"| D["Label: Device name + NOROOT\nonDeviceUpdated.emit()"]
    C -->|"False"| E["No action, label unchanged"]
    B -->|"True"| F["Label: Device name\nAdb.get_frida_version()"]
    F --> G{"frida version\nfound on device?"}
    G -->|"None"| H["Show _install_btn"]
    G -->|"Found"| I{"version matches\nupdated_frida_version?"}
    I -->|"No match"| J{"Adb.is_frida_running()?"}
    J -->|"Running"| K["Show _update_btn\nonDeviceUpdated.emit()"]
    J -->|"Not running"| L["Show _start_btn"]
    I -->|"Matches"| M{"Adb.is_frida_running()?"}
    M -->|"Not running"| N["Show _start_btn"]
    M -->|"Running"| O["Show _restart_btn\nonDeviceUpdated.emit()"]
```

Sources: [dwarf_debugger/ui/widgets/device_bar.py:343-377]()

---

## DevicesUpdateThread

`DevicesUpdateThread` is a `QThread` that calls `frida.get_device_manager().enumerate_devices()` and emits each discovered device via `onAddDevice`. When complete, it emits `onDevicesUpdated`.

`DeviceBar` connects `onAddDevice` to `on_add_deviceitem`, which filters for devices matching `wait_for_devtype` (`'usb'`). Once at least one device is found, the timer stops its polling cycle.

`onDevicesUpdated` triggers `_on_devices_finished()`: if a single device was found it calls `_check_device()` directly; if multiple devices are found, it populates `_devices_combobox` and lets the user choose.

Sources: [dwarf_debugger/ui/widgets/device_bar.py:184-203](), [dwarf_debugger/ui/widgets/device_bar.py:383-397]()

---

## FridaUpdateThread

`FridaUpdateThread` handles the full Frida server installation pipeline as a `QThread`. It is configured with two properties before `.start()` is called:

| Property | Type | Description |
|---|---|---|
| `adb` | `Adb` | Device bridge, used for push/mount/exec |
| `frida_update_url` | `str` | `.xz` download URL from GitHub releases |

**FridaUpdateThread.run() sequence**

```mermaid
sequenceDiagram
    participant FUT as "FridaUpdateThread.run()"
    participant Net as "requests.get(url)"
    participant FS as "local filesystem"
    participant ADB as "Adb instance"

    FUT->>Net: "GET frida-server-VERSION-android-ARCH.xz"
    Net-->>FS: "write frida.xz"
    FUT->>FS: "lzma.open(frida.xz) -> frida-server"
    FUT->>ADB: "mount_system() -> rw"
    FUT->>ADB: "push('frida-server', '/sdcard/')"
    FUT->>ADB: "su_cmd('cp /sdcard/frida-server /system/xbin/frida-server')"
    FUT->>ADB: "su_cmd('chown root:root ...')"
    FUT->>ADB: "su_cmd('chmod 06755 ...')"
    FUT->>ADB: "kill_frida()"
    FUT->>ADB: "get_frida_version() -> confirm binary"
    FUT->>ADB: "start_frida()"
    FUT-->>FUT: "onFinished.emit()"
```

The binary is placed in `/system/xbin/frida-server` (falling back to `/system/bin/frida-server` if `xbin` does not exist). After the thread completes, `DeviceBar._frida_updated()` re-runs `_on_devices_finished()` to refresh device state.

Signals emitted during the run:

| Signal | When |
|---|---|
| `onStatusUpdate(str)` | At each major step (download, extract, push, start) |
| `onFinished()` | On success |
| `onError(str)` | On any failure (no network, write error, start failure) |

Sources: [dwarf_debugger/ui/widgets/device_bar.py:32-181]()

---

## Frida Server Lifecycle (via Adb)

`DeviceBar` delegates all shell-level Frida operations to `Adb`. The three methods used directly by `DeviceBar` and `FridaUpdateThread` are:

| Method | What it does |
|---|---|
| `Adb.is_frida_running()` | Checks for a running frida/frida-server process using `pidof` or `ps` |
| `Adb.start_frida(daemonize=True, restart=False)` | Runs `frida -D` or `frida-server -D` via `su_cmd` |
| `Adb.kill_frida()` | Sends `kill -9` to the frida process via `killall` or `pidof` + `kill` |

`Adb` also exposes `get_frida_version()`, which calls `shell frida --version` (or `shell frida-server --version`) to determine the installed version and sets `_alternate_frida_name = True` when only `frida-server` is found. This flag affects all subsequent `start_frida`, `kill_frida`, and `is_frida_running` calls.

Port forwarding (`adb forward tcp:27042 tcp:27042`) is set up automatically during `Adb._check_requirements()` once a device serial is confirmed.

For a full reference on `Adb` method internals, root detection, and package/file operations, see [ADB Layer](#6.1).

Sources: [dwarf_debugger/lib/adb.py:319-456](), [dwarf_debugger/lib/adb.py:258-261]()

---

## Full Android Session Startup Flow

**From device plug-in to process attach**

```mermaid
sequenceDiagram
    participant U as "User"
    participant DW as "DeviceWindow"
    participant DB as "DeviceBar"
    participant DUT as "DevicesUpdateThread"
    participant ADB as "Adb"
    participant FUT as "FridaUpdateThread"
    participant FR as "frida Python API"
    participant PL as "ProcessList / SpawnsList"

    U->>DW: "selects Android session"
    DW->>DB: "DeviceBar(device_type='usb')"
    DB->>ADB: "Adb() -> _check_min_required()"
    DB->>DB: "QTimer starts (500ms)"
    DB->>DUT: "DevicesUpdateThread.start()"
    DUT->>FR: "frida.get_device_manager().enumerate_devices()"
    FR-->>DUT: "device list"
    DUT-->>DB: "onAddDevice(dict)"
    DUT-->>DB: "onDevicesUpdated()"
    DB->>ADB: "_adb.device = frida_device.id"
    Note over ADB: "_check_requirements(): root, su,\nSDK version, port forward"
    DB->>ADB: "get_frida_version()"
    alt "Frida not installed"
        DB->>U: "Show _install_btn"
        U->>DB: "clicks Install Frida"
        DB->>FUT: "FridaUpdateThread.start(url, adb)"
        FUT-->>DB: "onFinished()"
    else "Frida installed, not running"
        DB->>U: "Show _start_btn"
        U->>DB: "clicks Start Frida"
        DB->>ADB: "start_frida()"
    else "Frida running"
        DB->>DB: "onDeviceUpdated.emit(device_id)"
    end
    DB-->>DW: "onDeviceUpdated(device_id)"
    DW->>FR: "frida.get_device(device_id)"
    DW->>PL: "proc_list.device = device\nspawn_list.device = device"
    U->>PL: "selects process or app"
    PL-->>DW: "onSelectedProcess / onSpawnSelected"
    DW-->>DW: "onSelectedProcess.emit([device, pid])"
```

Sources: [dwarf_debugger/ui/device_window.py:83-168](), [dwarf_debugger/ui/widgets/device_bar.py:206-496](), [dwarf_debugger/lib/adb.py:80-274]()

---

## Architecture Notes

- `DeviceBar` only exists for `device_type == 'usb'` sessions. The widget returns from `__init__` without creating any child widgets for any other type. [dwarf_debugger/ui/widgets/device_bar.py:222-226]()
- The `Adb` class is also instantiated directly by `DeviceBar`, separate from any global state. Each `DeviceBar` instance owns its own `Adb` instance.
- `Adb.available()` requires all three: `_adb_available`, `_dev_emu`, and (`_is_root` or `_is_su`). `non_root_available()` requires only `_adb_available` and `_dev_emu`. When only non-root is available, `DeviceBar` still emits `onDeviceUpdated` (allowing a Frida server that was started externally to be used), but shows `(NOROOT!)` in the label. [dwarf_debugger/lib/adb.py:300-309](), [dwarf_debugger/ui/widgets/device_bar.py:379-381]()
- Architecture detection for the Frida binary download uses `Adb.get_device_arch()` (`getprop ro.product.cpu.abi`) and maps `arm64-v8a` → `arm64`, `armeabi-v7a` → `arm`. [dwarf_debugger/ui/widgets/device_bar.py:438-451]()

---

