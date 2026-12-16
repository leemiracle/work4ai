<!-- source: DeepWiki mcp.deepwiki.com · repo adityatelange/frida-ui · page 8 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)

</details>



This page provides diagnostic guidance and solutions for common issues encountered when installing, configuring, and operating frida-ui. It covers problems across the entire system stack: installation, version compatibility, device connectivity, session management, script execution, and message handling.

For general usage instructions, see [Getting Started](#2). For understanding the underlying workflows that may fail, see [Core Workflows](#5).

---

## Installation and Environment Issues

### Symptom: `ModuleNotFoundError: No module named 'frida'`

**Root Cause**: The Frida Python library is not installed or not available in the current Python environment.

**Solution**:
```bash
# If using uv
uv tool install frida-ui

# If using pip in a virtual environment
pip install frida-ui

# Verify Frida is available
python -c "import frida; print(frida.__version__)"
```

**Code Reference**: [frida_ui/server.py:23-28]() initializes `FridaManager` which imports `frida`. If the import fails, the server exits with a fatal error.

**Sources**: frida_ui/server.py, frida_ui/modules/frida_manager.py

---

### Symptom: `Fatal error: could not initialize FridaManager`

**Root Cause**: The `FridaManager` constructor fails during server startup, typically due to Frida library issues or system incompatibilities.

**Diagnostic Steps**:
1. Check Python version (must be 3.7+)
2. Verify Frida installation: `python -c "import frida; print(frida.__version__)"`
3. Check for conflicting system libraries

**Solution**: Reinstall frida-ui with a specific Frida version:
```bash
uv tool install frida-ui --with frida==16.7.19
```

**Code Reference**: [frida_ui/server.py:23-28]() performs initialization check and aborts if `FridaManager()` raises an exception.

**Sources**: frida_ui/server.py, frida_ui/modules/frida_manager.py

---

## Version Compatibility Issues

### Symptom: `Failed to spawn: unable to communicate with remote frida-server`

**Root Cause**: Version mismatch between the Frida Python library (used by frida-ui) and the `frida-server` binary running on the target device.

**Diagnostic Flow**:

```mermaid
graph TB
    Start["User runs frida-ui"] --> CheckPyVer["Check Python Frida version"]
    CheckPyVer --> ServerVer["frida-server reports version"]
    ServerVer --> Compare{"Versions match?"}
    Compare -->|"No"| VersionMismatch["Version Mismatch Error"]
    Compare -->|"Yes"| Success["Operations succeed"]
    
    VersionMismatch --> CheckPy["Run: python -c 'import frida; print(frida.__version__)'"]
    VersionMismatch --> CheckDevice["Run: adb shell '/data/local/tmp/frida-server --version'"]
    
    CheckPy --> PyVer["e.g., 16.7.19"]
    CheckDevice --> DeviceVer["e.g., 16.5.0"]
    
    PyVer --> Fix["Reinstall matching versions"]
    DeviceVer --> Fix
```

**Version Check Commands**:

| Component | Command | Code Reference |
|-----------|---------|---------------|
| frida-ui Python version | `python -c "import frida; print(frida.__version__)"` | [frida_ui/modules/frida_manager.py:20]() stores version in `self.version` |
| frida-server device version | `adb shell '/data/local/tmp/frida-server --version'` | N/A (external binary) |
| Server startup displays version | Check console output when running `frida-ui` | [frida_ui/server.py:243]() prints Frida version on startup |

**Solution**:
1. Determine required version from device: `adb shell '/data/local/tmp/frida-server --version'`
2. Reinstall frida-ui with matching version: `uv tool install frida-ui --with frida==<version>`
3. Or download matching frida-server from https://github.com/frida/frida/releases

**Sources**: README.md:100-101, frida_ui/server.py:243, frida_ui/modules/frida_manager.py:20

---

## Device Connection Issues

### USB Device Not Appearing

#### Symptom: Device dropdown shows "No devices available" despite USB connection

**Root Cause**: ADB connection not established, USB debugging disabled, or `frida-server` not running on device.

**Diagnostic Checklist**:

```mermaid
graph TB
    Issue["Device not visible"] --> CheckADB{"adb devices<br/>shows device?"}
    CheckADB -->|"No"| USBDebug["Enable USB debugging<br/>in Developer Options"]
    CheckADB -->|"Unauthorized"| Authorize["Accept authorization<br/>on device screen"]
    CheckADB -->|"Yes"| CheckFrida{"frida-server<br/>running?"}
    
    CheckFrida -->|"No"| StartServer["adb shell<br/>/data/local/tmp/frida-server -D"]
    CheckFrida -->|"Yes"| CheckEnum["Check device enumeration"]
    
    CheckEnum --> DeviceAPI["GET /api/devices"]
    DeviceAPI --> ListDevices["frida_mgr.list_devices()"]
    ListDevices --> FridaEnum["frida.enumerate_devices()"]
```

**Diagnostic Commands**:
```bash
# 1. Check ADB connection
adb devices

# 2. Verify frida-server process
adb shell "ps | grep frida-server"

# 3. Test Frida Python library directly
python -c "import frida; print([d.name for d in frida.enumerate_devices()])"
```

**Code Reference**: [frida_ui/modules/frida_manager.py:83-123]() implements `list_devices()` which calls `frida.enumerate_devices()` at line 93. If a device fails to query system parameters (line 96), it's silently excluded (line 107-108).

**Solution**:
1. Enable USB debugging on device
2. Authorize computer when prompted
3. Start frida-server: `adb shell "/data/local/tmp/frida-server -D &"`
4. Refresh device list in frida-ui

**Sources**: frida_ui/modules/frida_manager.py:83-123, README.md:123-151

---

### Remote Device Connection Failures

#### Symptom: "Connection failed" when adding remote device

**Root Cause**: Network connectivity issues, incorrect host/port, or frida-server not listening on network interface.

**Connection Validation Flow**:

```mermaid
sequenceDiagram
    participant UI as "Browser UI"
    participant Server as "POST /api/devices/remote"
    participant FridaMgr as "FridaManager.add_remote_device"
    participant Frida as "frida.DeviceManager"
    participant Device as "frida-server (remote)"
    
    UI->>Server: {"host": "192.168.1.x", "port": 27042}
    Server->>FridaMgr: add_remote_device(host, port)
    FridaMgr->>Frida: dm.add_remote_device(address)
    Frida->>Device: Connect to host:port
    
    alt Connection Success
        Device-->>Frida: Connected
        Frida->>Device: Query system parameters
        Device-->>Frida: Parameters OK
        Frida-->>FridaMgr: Device object
        FridaMgr-->>Server: device_info dict
        Server-->>UI: 200 OK
    else Connection Failure
        Device-->>Frida: Timeout/Refused
        Frida->>Frida: dm.remove_remote_device(address)
        Frida-->>FridaMgr: Exception
        FridaMgr-->>Server: FridaError
        Server-->>UI: 400 Bad Request
    end
```

**Code Reference**: [frida_ui/modules/frida_manager.py:27-56]() implements `add_remote_device()`:
- Line 34: Calls `dm.add_remote_device(address)`
- Line 38-42: Verifies connection with `query_system_parameters()`, removes device on failure
- Line 55-56: Wraps exceptions in `FridaError`

**Diagnostic Steps**:
1. **Verify frida-server is listening on network interface**:
   ```bash
   adb shell "netstat -an | grep 27042"
   ```
   Should show `0.0.0.0:27042` not `127.0.0.1:27042`

2. **Test network connectivity**:
   ```bash
   telnet 192.168.1.x 27042
   # Or
   nc -zv 192.168.1.x 27042
   ```

3. **Check firewall rules** on device and host machine

**Solution**:
- Start frida-server with network listener: `./frida-server -l 0.0.0.0:27042 -D`
- Ensure device is on same network as host machine
- Check firewall allows port 27042
- If behind NAT, set up port forwarding

**Sources**: frida_ui/modules/frida_manager.py:27-56, frida_ui/server.py:46-53, README.md:152-166

---

### Symptom: Remote device disconnects after adding

**Root Cause**: `frida-server` process terminated, network interruption, or device sleep.

**Code Reference**: Remote devices are tracked in [frida_ui/modules/frida_manager.py:24]() as `self.remote_devices` dict. However, the actual device connection is managed by Frida's device manager, which may lose connection without updating this tracking dict.

**Solution**:
- Use persistent frida-server execution: `nohup ./frida-server -l 0.0.0.0:27042 -D &`
- Check for device power management interfering with network
- Remove and re-add the device via [frida_ui/server.py:56-62]() `DELETE /api/devices/remote/{device_id}`

**Sources**: frida_ui/modules/frida_manager.py:58-81, frida_ui/server.py:56-62

---

## Session and Process Management Issues

### Spawn Failures

#### Symptom: "Failed to spawn and attach" error

**Root Cause**: Invalid application identifier, insufficient permissions, or app already running.

**Spawn Operation Code Path**:

```mermaid
graph LR
    Spawn["spawn_and_attach"] --> DeviceSpawn["device.spawn(identifier)"]
    DeviceSpawn --> AttachPID["device.attach(pid)"]
    AttachPID --> Resume["device.resume(pid)"]
    
    DeviceSpawn -->|"TypeError"| Fallback["Try device.spawn([identifier])"]
    Fallback --> AttachPID
    
    DeviceSpawn -->|"Error"| SpawnErr["FridaError:<br/>Failed to spawn"]
    AttachPID -->|"Error"| AttachErr["FridaError:<br/>Failed to attach"]
```

**Code Reference**: [frida_ui/modules/frida_manager.py:227-256]() implements `spawn_and_attach()`:
- Line 235-237: Attempts `d.spawn([identifier])`, falls back to `d.spawn(identifier)` on TypeError
- Line 240: Attaches to spawned PID
- Line 249-252: Resumes process, ignores resume failures
- Line 255-256: Wraps all exceptions in `FridaError`

**Common Identifier Issues**:

| Problem | Symptom | Solution |
|---------|---------|----------|
| Wrong package name | `Failed to spawn: unable to find application` | Verify identifier in app list |
| App already running | Spawn succeeds but duplicate process | Kill existing instance first |
| Permissions | `Failed to spawn: unable to spawn application` | Check SELinux/root permissions |
| Invalid characters | `Failed to spawn: invalid identifier` | Use exact package name from app list |

**Diagnostic Commands**:
```bash
# List installed packages to verify identifier
adb shell pm list packages | grep <partial_name>

# Check if app is running
adb shell "ps | grep <identifier>"

# Kill existing instances
adb shell "am force-stop <identifier>"
```

**Solution**:
1. Use app identifier from the application list (retrieved via [frida_ui/modules/frida_manager.py:138-197]() `list_applications()`)
2. Kill existing instances before spawning
3. Ensure frida-server has sufficient permissions (root if needed)

**Sources**: frida_ui/modules/frida_manager.py:227-256, frida_ui/server.py:100-107

---

### Attach Failures

#### Symptom: "Failed to attach to process"

**Root Cause**: Process not found, invalid PID, or permission denied (SELinux/app protection).

**Attach Logic**:

```mermaid
graph TB
    AttachReq["attach(device_id, target)"] --> IsDigit{"target.isdigit()?"}
    IsDigit -->|"Yes"| UsePID["pid = int(target)"]
    IsDigit -->|"No"| EnumProcs["enumerate_processes()"]
    
    EnumProcs --> FindProc["Search for p.name == target"]
    FindProc -->|"Found"| UsePID2["pid = p.pid"]
    FindProc -->|"Not Found"| Error1["FridaError:<br/>Process not found"]
    
    UsePID --> DoAttach["device.attach(pid)"]
    UsePID2 --> DoAttach
    
    DoAttach -->|"Success"| Store["Store in sessions dict"]
    DoAttach -->|"Failure"| Error2["FridaError:<br/>Failed to attach"]
```

**Code Reference**: [frida_ui/modules/frida_manager.py:199-225]() implements `attach()`:
- Line 206-213: Resolves target to PID (either directly or via process name)
- Line 214-215: Raises error if process not found
- Line 216: Performs `device.attach(pid)`
- Line 224-225: Wraps exceptions in `FridaError`

**Common Causes**:

| Cause | Diagnostic | Solution |
|-------|-----------|----------|
| Process not running | List processes via API | Start the process first, or use Spawn |
| Protected app (banking, DRM) | Attach fails with permission error | Use rooted device, disable SELinux |
| Wrong device selected | Process exists on different device | Verify device selection in UI |
| PID changed | Old PID no longer valid | Refresh process list |

**Solution**:
1. Verify process is running: `GET /api/devices/{device_id}/processes`
2. Use process name instead of PID for reliability
3. For protected apps, consider using `spawn_and_run` instead of attach
4. Check frida-server has root permissions if attaching to system processes

**Sources**: frida_ui/modules/frida_manager.py:199-225, frida_ui/server.py:86-92

---

### Symptom: Session shows alive but process terminated

**Root Cause**: Stale session state. The session object exists in [frida_ui/modules/frida_manager.py:21]() `self.sessions` dict, but the actual device process has terminated.

**Session Liveness Check**:

```mermaid
sequenceDiagram
    participant Poll as "Browser Poll Loop"
    participant API as "GET /api/session/:id/alive"
    participant FridaMgr as "is_session_alive"
    participant Device as "Device.enumerate_processes"
    
    Poll->>API: Check session liveness
    API->>FridaMgr: is_session_alive(session_id)
    FridaMgr->>FridaMgr: Get device_id and pid from sessions dict
    FridaMgr->>Device: enumerate_processes()
    Device-->>FridaMgr: Process list
    FridaMgr->>FridaMgr: Search for matching PID
    
    alt PID Found
        FridaMgr-->>API: {"alive": true}
    else PID Not Found
        FridaMgr-->>API: {"alive": false}
    end
    
    API-->>Poll: Response
    Poll->>Poll: Stop polling if alive=false
```

**Code Reference**: [frida_ui/modules/frida_manager.py:413-431]() implements `is_session_alive()`:
- Line 415-420: Retrieves session info and PID
- Line 422-427: Enumerates device processes and searches for matching PID
- Line 428: Returns False if PID not found
- Line 429-431: Returns False on enumeration errors

**Solution**:
- The UI polling mechanism (1-second interval) should detect this automatically
- Manually detach stale sessions via "Detach" button
- Session cleanup happens automatically in [frida_ui/modules/frida_manager.py:321-331]() `detach()`

**Sources**: frida_ui/modules/frida_manager.py:413-431, frida_ui/modules/frida_manager.py:321-331

---

## Script Execution Errors

### JavaScript Runtime Errors

#### Symptom: Script injection succeeds but no output, or error messages in console

**Root Cause**: JavaScript exceptions in injected script, invalid Frida API usage, or Java class not found.

**Script Injection Pipeline**:

```mermaid
graph TB
    CreateScript["create_script(session_id, source)"] --> Wrap["Prepend console forwarder"]
    Wrap --> CreateObj["session.create_script(wrapped_source)"]
    CreateObj --> Register["Register on_message callback"]
    Register --> Load["script.load()"]
    
    Load -->|"Success"| Store["Store in scripts dict"]
    Load -->|"Exception"| JSError["FridaError: Script load failed"]
    
    Store --> Runtime["Script executes in target"]
    Runtime -->|"JS Error"| SendError["send() with error payload"]
    Runtime -->|"Success"| SendLog["send() with console payload"]
    
    SendError --> Callback["on_message callback"]
    SendLog --> Callback
    Callback --> Queue["Append to message_queues[script_id]"]
```

**Code Reference**: [frida_ui/modules/frida_manager.py:359-403]() implements `create_script()`:
- Line 371-388: Defines console forwarding wrapper to intercept `console.log/error/warn/info`
- Line 389: Concatenates wrapper with user script
- Line 390: Creates script object via `session.create_script(wrapped_source)`
- Line 394-398: Defines `on_message` callback that queues messages
- Line 401: Loads script (this is where JS syntax/runtime errors occur)

**Console Forwarding Mechanism**: [frida_ui/modules/frida_manager.py:371-388]() wraps user scripts to intercept console methods. The wrapper:
- Line 375-376: Defines `safe_serialize()` to handle unserializable objects
- Line 378-379: Defines `forward()` that calls `send()` with `__console` payload
- Line 382-385: Replaces `console.log/error/warn/info` to forward to backend

**Common Script Errors**:

| Error Type | Example | Solution |
|-----------|---------|----------|
| Syntax error | `Unexpected token {` | Validate JS syntax before injection |
| Class not found | `java.lang.ClassNotFoundException` | Verify class exists in target app |
| Java.perform timing | `Java.perform() called from non-Java thread` | Wrap in `Java.perform(() => {...})` |
| Invalid Frida API | `ReferenceError: javaMethod is not defined` | Check Frida API documentation |
| Null reference | `TypeError: cannot read property of null` | Add null checks in script |

**Diagnostic Approach**:
1. **Check message queue** for error payloads: `GET /api/scripts/{script_id}/messages`
2. **Simplify script** to minimal test case
3. **Test script** in frida CLI first: `frida -U -f <package> -l script.js`
4. **Verify target app** has the classes/methods being hooked

**Solution**:
- Use try-catch blocks in scripts to handle errors gracefully
- Check Frida version compatibility with script syntax
- Test scripts incrementally (start simple, add complexity)
- Review error messages in console output

**Sources**: frida_ui/modules/frida_manager.py:359-403

---

### Spawn & Run with Empty Script

#### Symptom: "Spawn & Run" button spawns app but doesn't inject script

**Root Cause**: No script in editor and no CodeShare URIs queued.

**Code Reference**: [frida_ui/server.py:117-144]() implements `POST /api/spawn_and_run`:
- Line 122: Gets `req.script or ""` (empty string if editor empty)
- Line 123-137: Fetches CodeShare scripts if `req.codeshare_uris` provided
- Line 133-137: Only adds editor script if `final_script.strip()` is non-empty
- Line 139-141: Calls `spawn_and_run_with_payload()` with concatenated script

**Expected Behavior**: If both editor and CodeShare queue are empty, `final_script` is an empty string, and [frida_ui/modules/frida_manager.py:290-319]() injects an empty script (which does nothing but still succeeds).

**Solution**:
- Add script content to editor, OR
- Add CodeShare URIs to queue before clicking "Spawn & Run"

**Sources**: frida_ui/server.py:117-144, frida_ui/modules/frida_manager.py:290-319

---

## Message and Console Output Issues

### Symptom: Console output not appearing in UI

**Root Cause**: Polling loop not started, script not using `console.log`, or message queue not being consumed.

**Message Flow Architecture**:

```mermaid
sequenceDiagram
    participant Script as "Injected Script"
    participant Frida as "Frida Runtime"
    participant Callback as "on_message callback"
    participant Queue as "message_queues[script_id]"
    participant Poll as "Browser Poll Loop"
    participant API as "GET /api/scripts/:id/messages"
    
    Script->>Script: console.log("Hello")
    Note over Script: Intercepted by forwarding wrapper
    Script->>Frida: send({__console: {...}})
    Frida->>Callback: on_message(message, data)
    Callback->>Queue: Append message entry
    
    loop Every 1 second
        Poll->>API: Fetch messages (clear=true)
        API->>Queue: list_script_messages(script_id, clear=true)
        Queue-->>API: messages[] array
        API-->>Poll: JSON response
        Poll->>Poll: Display in console div
    end
```

**Code References**:
- Console forwarding wrapper: [frida_ui/modules/frida_manager.py:371-388]()
- Message callback: [frida_ui/modules/frida_manager.py:394-398]() appends to `self.message_queues[script_id]`
- Message retrieval: [frida_ui/modules/frida_manager.py:405-411]() `list_script_messages()`
- API endpoint: [frida_ui/server.py:191-194]() `GET /api/scripts/{script_id}/messages`

**Diagnostic Steps**:

1. **Verify script is using console methods**:
   ```javascript
   console.log("Test output");  // This should appear
   send("Direct send");         // This won't be formatted as console.log
   ```

2. **Check polling is active**: Open browser DevTools Network tab, should see requests to `/api/scripts/{script_id}/messages` every second

3. **Check message queue directly**: Make manual GET request to `/api/scripts/{script_id}/messages?clear=false`

4. **Verify session is alive**: Check `/api/session/{session_id}/alive` returns `{"alive": true}`

**Solution**:
- Ensure script uses `console.log()` not direct `send()` for console output
- Check browser console for JavaScript errors preventing polling
- Verify session didn't terminate (check session alive endpoint)
- Try detaching and re-attaching/spawning

**Sources**: frida_ui/modules/frida_manager.py:371-388, frida_ui/modules/frida_manager.py:394-398, frida_ui/modules/frida_manager.py:405-411, frida_ui/server.py:191-194

---

### Symptom: Error messages show as `[object Object]` in console

**Root Cause**: Complex JavaScript objects not serialized properly by console forwarding wrapper.

**Code Reference**: [frida_ui/modules/frida_manager.py:375-376]() defines `safe_serialize()` which attempts `JSON.stringify()` and falls back to `String()`. Line 378 maps arguments through serialization logic.

**Solution**: The wrapper handles this automatically. If still seeing `[object Object]`:
- Update frida-ui to latest version
- Manually stringify objects in scripts: `console.log(JSON.stringify(obj, null, 2))`

**Sources**: frida_ui/modules/frida_manager.py:375-376

---

## CodeShare Integration Issues

### Symptom: "Failed to fetch CodeShare script"

**Root Cause**: Invalid URI format, network connectivity issues, or script not found on codeshare.frida.re.

**CodeShare Fetch Flow**:

```mermaid
graph TB
    Fetch["fetch_codeshare_script(uri)"] --> Parse{"URI format?"}
    Parse -->|"owner/slug"| Build["Build full URL"]
    Parse -->|"Full URL"| Extract["Extract owner/slug"]
    Parse -->|"Invalid"| Error1["Return None"]
    
    Build --> Request["HTTP GET to codeshare.frida.re/api/project/:owner/:slug/"]
    Extract --> Request
    
    Request -->|"200 OK"| ParseJSON["Parse JSON response"]
    Request -->|"404"| Error2["Return None"]
    Request -->|"Network Error"| Error3["Return None"]
    
    ParseJSON --> GetSource["Extract response['source']"]
    GetSource -->|"Present"| Return["Return script source"]
    GetSource -->|"Missing"| Error4["Return None"]
```

**Code Reference**: While `codeshare.py` is not provided in the file list, [frida_ui/server.py:14]() imports `fetch_codeshare_script` from `frida_ui.modules.codeshare`. The function is used at:
- [frida_ui/server.py:126](): In `spawn_and_run` endpoint to fetch queued scripts
- [frida_ui/server.py:180](): In `load_codeshare` endpoint to fetch single script

**Common URI Formats**:

| Format | Example | Valid |
|--------|---------|-------|
| Owner/slug | `oleavr/ios-binary-protector` | ✓ |
| Full codeshare URL | `https://codeshare.frida.re/@oleavr/ios-binary-protector/` | ✓ |
| API URL | `https://codeshare.frida.re/api/project/oleavr/ios-binary-protector/` | ✓ |
| Invalid | `frida-scripts/test` (wrong domain) | ✗ |

**Diagnostic Steps**:
1. **Manually test the CodeShare URL** in browser: `https://codeshare.frida.re/@<owner>/<slug>/`
2. **Test API endpoint**: `curl https://codeshare.frida.re/api/project/<owner>/<slug>/`
3. **Check network connectivity**: Ensure server can reach codeshare.frida.re

**Solution**:
- Verify script exists on CodeShare website
- Use correct URI format (owner/slug or full URL)
- Check firewall/proxy isn't blocking access to codeshare.frida.re
- If script source is empty, the script may have been deleted from CodeShare

**Sources**: frida_ui/server.py:14, frida_ui/server.py:126, frida_ui/server.py:180

---

### Symptom: CodeShare queue not executing during Spawn & Run

**Root Cause**: CodeShare URIs not properly saved to queue, or queue not passed in request.

**Frontend-Backend CodeShare Integration**:

```mermaid
graph LR
    UIQueue["codeshareQueue array<br/>(localStorage)"] --> SpawnBtn["Spawn & Run button click"]
    SpawnBtn --> BuildReq["Build SpawnAndRunRequest"]
    BuildReq --> POST["POST /api/spawn_and_run<br/>{codeshare_uris: []}"]
    
    POST --> ServerLoop["Loop over codeshare_uris"]
    ServerLoop --> Fetch["fetch_codeshare_script(uri)"]
    Fetch --> Concat["Concatenate all sources"]
    Concat --> Inject["spawn_and_run_with_payload"]
```

**Code Reference**: [frida_ui/server.py:123-137]() loops over `req.codeshare_uris`:
- Line 125: Iterates over each URI
- Line 126: Calls `fetch_codeshare_script(uri)`
- Line 127-130: Raises error if source is None
- Line 131: Appends source to parts list
- Line 137: Joins all parts with double newline

**Diagnostic Approach**:
1. Check browser DevTools → Application → Local Storage for `codeshareQueue` key
2. Inspect network request payload for `POST /api/spawn_and_run` - should include `codeshare_uris` array
3. Check server logs for fetch errors

**Solution**:
- Verify URIs are added to queue in UI before clicking "Spawn & Run"
- Clear browser cache and localStorage if state is corrupted
- Manually test each CodeShare URI individually first

**Sources**: frida_ui/server.py:123-137

---

## Performance and Stability Issues

### Symptom: UI becomes unresponsive during long console output

**Root Cause**: Large message queue consuming memory, or rapid polling overwhelming browser.

**Message Queue Growth**:

| Scenario | Message Rate | Queue Size (1 min) | Impact |
|----------|-------------|-------------------|---------|
| Normal logging | 10 msg/sec | 600 messages | Low |
| Verbose loop | 1000 msg/sec | 60,000 messages | High memory usage |
| Recursive hook | 10,000+ msg/sec | 600,000+ messages | UI freeze |

**Code Reference**: [frida_ui/modules/frida_manager.py:23]() defines `self.message_queues` dict with no size limit. Messages accumulate until cleared via [frida_ui/modules/frida_manager.py:405-411]() `list_script_messages(script_id, clear=True)`.

**Solution**:
- Add throttling to script logging: Only log important events
- Use `clear=true` parameter consistently in polling (already done by UI)
- Consider adding message queue size limits in future enhancements
- Detach and reattach to clear accumulated messages

**Sources**: frida_ui/modules/frida_manager.py:23, frida_ui/modules/frida_manager.py:405-411

---

### Symptom: Memory leak in long-running sessions

**Root Cause**: Sessions and scripts not being cleaned up properly after detach.

**Cleanup Flow**:

```mermaid
graph TB
    Detach["User clicks Detach"] --> DetachAPI["POST /api/detach"]
    DetachAPI --> FridaDetach["frida_mgr.detach(session_id)"]
    
    FridaDetach --> SessionDetach["session.detach()"]
    SessionDetach --> RemoveSession["sessions.pop(session_id)"]
    
    Kill["User clicks Kill"] --> KillAPI["POST /api/kill"]
    KillAPI --> FridaKill["frida_mgr.kill_process(device_id, pid)"]
    
    FridaKill --> DeviceKill["device.kill(pid)"]
    DeviceKill --> Cleanup["Find sessions by pid"]
    Cleanup --> DetachAll["Detach all matching sessions"]
    DetachAll --> RemoveAll["Remove from sessions dict"]
```

**Code Reference**:
- Detach cleanup: [frida_ui/modules/frida_manager.py:321-331]() pops session from dict
- Kill cleanup: [frida_ui/modules/frida_manager.py:333-357]() finds and removes sessions by PID
- Thread safety: [frida_ui/modules/frida_manager.py:25]() `self.lock` protects shared state access

**Note**: Message queues in `self.message_queues` are NOT automatically cleaned up when sessions are removed. This is a potential memory leak for long-running servers with many session cycles.

**Solution**:
- Manually clear message queues by periodically restarting frida-ui server
- Use "Detach" button instead of just killing process
- Future enhancement: Add message queue cleanup to `detach()` method

**Sources**: frida_ui/modules/frida_manager.py:321-331, frida_ui/modules/frida_manager.py:333-357

---

## Error Message Reference

### Common FridaError Messages

| Error Message | Source Location | Typical Cause |
|--------------|----------------|---------------|
| `Failed to add remote device at {address}` | [frida_ui/modules/frida_manager.py:56]() | Network/connection issues |
| `Device {device_id} not found` | [frida_ui/modules/frida_manager.py:130]() | Invalid device ID or device disconnected |
| `Process {target} not found` | [frida_ui/modules/frida_manager.py:215]() | Process not running or wrong name |
| `Failed to attach to {target}` | [frida_ui/modules/frida_manager.py:225]() | Permission denied or protected app |
| `Failed to spawn and attach` | [frida_ui/modules/frida_manager.py:256]() | Invalid identifier or spawn permissions |
| `Failed to spawn and run` | [frida_ui/modules/frida_manager.py:288]() | Spawn error or script injection failure |
| `Session not found` | [frida_ui/modules/frida_manager.py:325, 364]() | Session already detached or invalid ID |
| `Failed to kill pid {pid}` | [frida_ui/modules/frida_manager.py:342]() | Process already terminated or permissions |
| `Script source not found on codeshare` | [frida_ui/server.py:128-129, 182]() | CodeShare URI invalid or script deleted |

**Sources**: frida_ui/modules/frida_manager.py, frida_ui/server.py

---

## Thread Safety and Concurrency Issues

### Race Conditions in Session Management

**Thread-Safe Operations**: [frida_ui/modules/frida_manager.py:25]() defines `self.lock = threading.Lock()` to protect shared state.

**Protected Sections**:

| Operation | Lock Used | Location |
|-----------|-----------|----------|
| Adding remote device | ✓ Line 52-53 | [frida_ui/modules/frida_manager.py:52-53]() |
| Removing remote device | ✓ Line 60 | [frida_ui/modules/frida_manager.py:60]() |
| Listing devices (reading sessions) | ✓ Line 87-90 | [frida_ui/modules/frida_manager.py:87-90]() |
| Message callback appending | ✓ Line 397 | [frida_ui/modules/frida_manager.py:397]() |
| Listing messages | ✓ Line 407-410 | [frida_ui/modules/frida_manager.py:407-410]() |
| Detaching session | ✓ Line 329-330 | [frida_ui/modules/frida_manager.py:329-330]() |
| Killing process cleanup | ✓ Line 346-355 | [frida_ui/modules/frida_manager.py:346-355]() |

**Potential Issues**:
- Session creation ([frida_ui/modules/frida_manager.py:218-222](), [frida_ui/modules/frida_manager.py:242-246]()) does NOT use lock, but UUID generation makes collisions unlikely
- Script creation and `self.scripts` dict updates ([frida_ui/modules/frida_manager.py:392, 402]()) are NOT locked

**Sources**: frida_ui/modules/frida_manager.py:25, frida_ui/modules/frida_manager.py:52-53, frida_ui/modules/frida_manager.py:397

---

## Logging and Diagnostics

### Enable Debug Logging

**Server-Side Logging**: [frida_ui/server.py:246]() sets uvicorn log level based on `--reload` flag:
```python
log_level = "debug" if args.reload else "info"
```

**Running in Debug Mode**:
```bash
frida-ui --reload  # Enables debug logging and auto-reload
```

**Useful Log Output**:
- Startup logs at [frida_ui/server.py:240-244]() show Frida version
- All API exceptions are logged by FastAPI/Uvicorn
- Frida warnings go to stderr

**Sources**: frida_ui/server.py:246, frida_ui/server.py:240-244

---

### Browser-Side Diagnostics

**Network Tab**: Monitor API calls and responses
- Device list: `GET /api/devices`
- App list: `GET /api/devices/{device_id}/apps`
- Polling: `GET /api/scripts/{script_id}/messages?clear=true` (every 1 second)
- Session liveness: `GET /api/session/{session_id}/alive` (every 1 second)

**Console Tab**: Check for JavaScript errors in UI logic

**Application Tab**: Inspect localStorage state:
- `DEVICE_KEY`: Selected device ID
- `APP_KEY`: Selected app identifier
- `SEARCH_KEY`: Search filter state
- `QUEUE_KEY`: CodeShare queue
- Session logs: `frida_ui_log_<app_identifier>`

**Sources**: For storage keys, see [Getting Started](#2) and [Frontend Architecture](#3)