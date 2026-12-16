<!-- source: DeepWiki mcp.deepwiki.com · repo m0bilesecurity/RMS-Runtime-Mobile-Security · page 6 Troubleshooting and FAQ · fetched 2026-11-16 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [README.md](README.md)
- [mobilesecurity.py](mobilesecurity.py)
- [rms.js](rms.js)

</details>



This page provides technical solutions to common issues encountered when using RMS (Runtime Mobile Security) and answers frequently asked questions regarding its Node.js implementation and Frida integration.

## Connection and Device Management

RMS relies on a stable connection between the Node.js server and the `frida-server` running on the mobile device. 

### Device Detection Failures
**Issue**: The web interface fails to detect a connected device or shows "No device found".

**Solutions**:
1.  **Smoke Test**: Run `frida-ps -U` from your terminal. If this command does not return a process list, the issue is with your Frida setup, not RMS [README.md:43-55]().
2.  **Execution Order**: Ensure `frida-server` is running on the mobile device **before** launching the RMS server [README.md:83-83]().
3.  **Single Device Limitation**: RMS is currently designed to detect and interact with only **one** device at a time. Ensure only one mobile device is connected to your computer [README.md:84-84](), [README.md:114-114]().
4.  **Process Restart**: If detection fails, kill the RMS process and restart it [README.md:85-85]().

### Port Conflicts (macOS Ventura)
**Issue**: RMS fails to start or the web interface is inaccessible on port 5000.

**Solution**: Since macOS Ventura, port 5000 is used by the Control Center. RMS now defaults to port **5491** [README.md:74-75](), [rms.js:99-99](). You can override this using the `--port` flag:
```bash
rms --port 9000
```
Sources: [README.md:74-75](), [rms.js:99-99]()

## Browser and Socket Compatibility

```mermaid
graph TD
    subgraph "Web Interface Layer"
    Chrome["Google Chrome (Recommended)"]
    Safari["Safari (Known Issues)"]
    end

    subgraph "Communication Layer"
    SIO["Socket.io (rms.js:9)"]
    end

    subgraph "Server Layer"
    RMS["RMS Server (rms.js)"]
    end

    Chrome -- "Full Support" --> SIO
    Safari -- "Socket failures" --> SIO
    SIO <--> RMS
```

**Issue**: Logs are not appearing in the web console or the interface feels unresponsive.

**Solution**:
-   **Use Google Chrome**: Chrome is the only fully supported browser [README.md:79-79]().
-   **Safari Issues**: WebSockets/Sockets are known to fail on Safari, preventing real-time log streaming [README.md:113-113]().

Sources: [README.md:79-79](), [README.md:113-113](), [rms.js:9-9]()

## Frida Agent and Instrumentation Issues

### Agent Changes Not Reflecting
**Issue**: You have modified `agent/RMS_core.js` but the behavior in the app remains unchanged.

**Solution**: The RMS server loads the compiled version of the agent located at `agent/compiled_RMS_core.js` [rms.js:20-20](). You must recompile after any changes:
```bash
npm run compile
# OR
frida-compile agent/RMS_core.js -o agent/compiled_RMS_core.js
```
Sources: [README.md:97-97](), [rms.js:20-20]()

### Complex Method Loading Failures
**Issue**: RMS fails to dump or load methods for specific complex classes.

**Solution**: Use the filter functionality to narrow the scope of the dump. Large classes with hundreds of overloads can sometimes cause timeouts or memory issues in the Frida bridge [README.md:112-112]().

### System Package Warnings
**Issue**: Error or warning regarding `com.android.systemui` or `SpringBoard`.

**Solution**: RMS attempts to attach to these "persistence processes" to cache loaded classes before the target app starts [README.md:121-122](). If these fail, you can modify the `system_package_Android` or `system_package_iOS` settings in the Config tab or `config/config.json` [rms.js:21-21]().

Sources: [README.md:121-122](), [rms.js:21-21]()

## FAQ

### General
*   **Can I use RMS on Windows/Linux?** Yes, while tested primarily on macOS, it is compatible with Windows and Linux with minor adjustments [README.md:109-109]().
*   **Is there a Python version?** The Python version is deprecated. `mobilesecurity.py` now serves only as a redirect to the Node.js version [mobilesecurity.py:1-19]().

### Customization
*   **How do I add my own scripts?** Place `.js` files in the `custom_scripts/` directory [rms.js:23-23](). They will appear in the "Load Custom Script" section of the web interface.
*   **How do I change the default target device type?** Edit `config/config.json`. Options include `USB`, `Remote`, or `ID` [rms.js:13-18]().

## Reporting Bugs

If your issue is not covered here, please use the GitHub Issue templates:
1.  **Bug Reports**: Include your OS, Browser, Device, Frida version, and Console Logs [ .github/ISSUE_TEMPLATE/bug_report.md:10-35]().
2.  **Feature Requests**: Describe the problem and your proposed solution [ .github/ISSUE_TEMPLATE/feature_request.md:10-15]().

Sources: [ .github/ISSUE_TEMPLATE/bug_report.md:1-43](), [ .github/ISSUE_TEMPLATE/feature_request.md:1-21]()

---

