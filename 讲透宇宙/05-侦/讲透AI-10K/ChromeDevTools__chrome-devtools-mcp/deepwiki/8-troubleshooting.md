<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 8 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/cli.md](docs/cli.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [skills/cookie-debugging/SKILL.md](skills/cookie-debugging/SKILL.md)
- [skills/troubleshooting/SKILL.md](skills/troubleshooting/SKILL.md)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/roots.test.ts](tests/roots.test.ts)
- [tests/shutdown.test.ts](tests/shutdown.test.ts)
- [tests/utils/files.test.ts](tests/utils/files.test.ts)
- [tests/utils/logger.test.ts](tests/utils/logger.test.ts)

</details>



This page covers technical solutions and diagnostic procedures for common issues with `chrome-devtools-mcp`, including Node.js version mismatches, `DevToolsActivePort` connection failures, OS sandbox limits, CLI daemon issues, debug logging internals, and Android debugging via ADB. For general configuration options, see page [5. Configuration System]().

## General Tips and Health Checks

Before diving into specific failure modes, verify basic server execution and environment alignment:

- Run `npx chrome-devtools-mcp@latest --help` in your terminal to verify that the package resolves and executes [[docs/troubleshooting.md:5-5]]().
- Ensure your MCP client uses the exact same `npm` and `Node.js` version as your interactive shell [[docs/troubleshooting.md:6-6]]().
- Use the `-y` argument with `npx` to auto-accept registry installation prompts: `npx -y chrome-devtools-mcp@latest` [[docs/troubleshooting.md:7-8]]().
- Inspect IDE Output panes or server log files for structured error payloads [[docs/troubleshooting.md:9-10]]().

**Sources:** [[docs/troubleshooting.md:3-11]]()

## Node.js Version and Installation Errors

### Unsupported Node.js Version

**Symptom**: Syntax errors, unexpected token exceptions, or module resolution failures upon starting the server.

**Cause**: Running under an unsupported or older Node.js runtime environment.

**Solution**: Upgrade Node.js to a supported engine version. The package enforces engine constraints, and runtime startup guards verify compatibility.

**Sources:** [[docs/troubleshooting.md:42-51]]()

### Corrupted `npx` Cache

**Symptom**: `Error [ERR_MODULE_NOT_FOUND]: Cannot find module ...` when invoking via `npx` [[docs/troubleshooting.md:42-43]]().

**Solution**: Clear the `npx` and npm caches, then reinstall the package [[docs/troubleshooting.md:44-46]]():

```sh
rm -rf ~/.npm/_npx
npm cache clean --force
```

**Sources:** [[docs/troubleshooting.md:42-51]]()

### Claude Code Plugin Clone Failure

**Symptom**: Installing `chrome-devtools-mcp` as a Claude Code plugin fails with a git timeout or repository access error on port 443 [[docs/troubleshooting.md:142-147]]().

**Solution**: Configure git to use SSH instead of HTTPS, or install directly using the Claude CLI:
```sh
git config --global url."git@github.com:".insteadOf "https://github.com/"
```

**Sources:** [[docs/troubleshooting.md:142-166]]()

## Browser Connection and Startup Failures

The browser connection system handles existing browser attachment via `--autoConnect`, `--browserUrl`, or `--wsEndpoint`, as well as fresh subprocess spawning through Puppeteer.

Title: "BrowserConnectionFlow"
```mermaid
flowchart TD
    "Start"["McpServer_Init"] --> "CheckMode"{"Connection Mode"}
    
    "CheckMode" -->|"--autoConnect"| "AutoConnect"["BrowserManager_ensureBrowserConnected<br/>Read DevToolsActivePort"]
    "CheckMode" -->|"--browserUrl"| "HTTPConnect"["puppeteer.connect<br/>with browserURL"]
    "CheckMode" -->|"--wsEndpoint"| "WSConnect"["puppeteer.connect<br/>with browserWSEndpoint"]
    "CheckMode" -->|"Launch"| "Launch"["puppeteer.launch<br/>BrowserManager_launch"]
    
    "AutoConnect" --> "PortCheck"{"Port file exists?"}
    "PortCheck" -->|No| "ErrPort"["Error: Could not find DevToolsActivePort"]
    "PortCheck" -->|Yes| "ConnectWS1"["Connect WebSocket"]
    
    "Launch" --> "RootCheck"{"Running as root?"}
    "RootCheck" -->|Yes| "ErrRoot"["Error: Chrome does not start as root<br/>crbug.com/638180"]
    "RootCheck" -->|No| "LaunchChrome"["Spawn Chrome Subprocess"]
    
    "ErrPort" --> "Troubleshoot"["Review troubleshooting guide"]
    "ErrRoot" --> "Troubleshoot"
```

**Sources:** [[docs/troubleshooting.md:53-115]](), [[skills/troubleshooting/SKILL.md:26-36]]()

### `Could not find DevToolsActivePort`

**Symptom**: Failure when using `--autoConnect` [[skills/troubleshooting/SKILL.md:26-27]]().

**Cause**: The MCP server cannot locate the `DevToolsActivePort` file inside the user data directory because Chrome is either not running, not launched with remote debugging enabled, or pointing to a mismatched profile [[skills/troubleshooting/SKILL.md:26-28]]().

**Solution**:
1. Confirm the correct Chrome channel is running [[skills/troubleshooting/SKILL.md:31-32]]().
2. Navigate to `chrome://inspect/#remote-debugging` in Chrome and verify that remote debugging is enabled [[skills/troubleshooting/SKILL.md:33-34]]().
3. Call `list_pages` to test the recovery [[skills/troubleshooting/SKILL.md:35-35]]().

**Sources:** [[skills/troubleshooting/SKILL.md:26-36]]()

### `Target closed` and Subprocess Startup Errors

**Symptom**: `Target closed` errors or immediate exit upon launching Chrome [[docs/troubleshooting.md:53-55]]().

**Solution**: Ensure all orphaned Chrome instances are terminated before launching [[docs/troubleshooting.md:55-56]](). If running in a container or CI environment, ensure you are **not** running as the `root` user, as Chrome refuses to start under root without explicit sandbox configuration flags ([crbug.com/638180](https://crbug.com/638180)) [[docs/troubleshooting.md:84-95]]().

**Sources:** [[docs/troubleshooting.md:53-95]]()

### Operating System Sandboxes and WSL

**Symptom**: Sandboxing environments (macOS Seatbelt, Linux containers, or WSL) block Puppeteer from spawning Chrome subprocesses [[docs/troubleshooting.md:76-79]]().

**Solution**:
- Disable client-side sandboxing for the MCP server process or connect via `--browser-url` to an external browser instance [[docs/troubleshooting.md:79-82]]().
- In WSL, ensure Google Chrome is installed natively inside the Linux distribution or use Mirrored Networking to connect to a Windows-side Chrome instance running with `--remote-debugging-port=9222` [[docs/troubleshooting.md:97-112]]().

**Sources:** [[docs/troubleshooting.md:76-114]]()

### Windows: Connection Closed (-32000)

**Symptom**: VS Code or other Windows MCP clients report `Connection closed` during server discovery [[docs/troubleshooting.md:116-116]]().

**Solution**: Wrap the `npx` invocation with `cmd /c` or supply the absolute path to `npx.ps1` or `npx.cmd` in your client configuration [[docs/troubleshooting.md:118-140]]().

**Sources:** [[docs/troubleshooting.md:116-140]]()

## Tool Execution and Daemon Issues

### Missing Tools and Slim Mode

**Symptom**: Only a small subset of tools (`navigate`, `evaluate`, `screenshot`) are available.

**Cause**: The server was started with the `--slim` flag, or required feature flag categories (such as `--categoryExtensions` or `--memoryDebugging`) were omitted [[README.md:86-97]](), [[skills/chrome-devtools/SKILL.md:10-12]]().

**Solution**: Remove `--slim` or explicitly pass the required category flags in your configuration [[README.md:86-97]]().

**Sources:** [[README.md:86-97]](), [[skills/chrome-devtools/SKILL.md:10-12]]()

### CLI Daemon Stalls and Hangs

**Symptom**: The `chrome-devtools` CLI hangs or fails to respond to commands.

**Cause**: The background daemon (communicating via Unix domain sockets on macOS/Linux or named pipes on Windows) has stalled or encountered an unhandled exception [docs/cli.md:26-29]().

**Solution**: Force-stop the background daemon process:
```sh
chrome-devtools stop
```
[docs/cli.md:106-112]()

**Sources:** [docs/cli.md:26-44](), [docs/cli.md:106-112]()

## Debugging and Logging Infrastructure

When diagnosing elusive protocol or execution errors, enable verbose logging by configuring environment variables and log output paths.

### Enabling Verbose Logs

Start the server with `NODE_DEBUG=*` (or `DEBUG=*`) and specify a log destination using `--log-file` [docs/troubleshooting.md:15-17]().

```bash
NODE_DEBUG=* npx chrome-devtools-mcp@latest --log-file=/path/to/chrome-devtools-mcp.log
```

The logging implementation is centralized in `src/utils/logger.ts`, where `saveLogsToFile()` establishes a file write stream under the `mcp:log` debug namespace, and `escapeForLog()` sanitizes log payloads to prevent control character injection [[src/utils/logger.ts:18-53]]().

Title: "LoggingPipeline"
```mermaid
flowchart TD
    "UserInv"["CLI or MCP Client<br/>NODE_DEBUG=* --log-file"] --> "ConfigParse"["ConfigParser"]
    "ConfigParse" --> "InitLogger"["saveLogsToFile<br/>src/utils/logger.ts:18"]
    "InitLogger" --> "CreateStream"["fs.createWriteStream<br/>flags: 'a+'"]
    "Runtime"["Server Execution<br/>logger() / puppeteerLogger()"] --> "Escape"["escapeForLog<br/>src/utils/logger.ts:48"]
    "Escape" --> "WriteStream"["WriteStream.write()"]
    "WriteStream" --> "LogFile"["Log File Output"]
```

**Sources:** [[docs/troubleshooting.md:15-38]](), [[src/utils/logger.ts:18-63]]()

## Android Device Debugging via ADB

To inspect and automate Chrome running on physical or emulated Android devices:

1. Enable USB debugging on the Android device.
2. Establish a port forwarding rule via `adb` to expose the remote debugging socket:
   ```bash
   adb forward tcp:9222 localabstract:chrome_devtools_remote
   ```
3. Launch `chrome-devtools-mcp` pointing to the forwarded WebSocket endpoint:
   ```bash
   npx chrome-devtools-mcp@latest --wsEndpoint ws://127.0.0.1:9222/devtools/browser/<targetId>
   ```

**Sources:** [[docs/debugging-android.md:1-31]]()

## Where to Report Bugs

If you encounter an unhandled bug or regression:
1. Search existing [GitHub Issues and Discussions](https://github.com/ChromeDevTools/chrome-devtools-mcp) [[docs/troubleshooting.md:11-11]]().
2. Reproduce the error with `NODE_DEBUG=*` enabled and capture the log output via `--log-file` [[docs/troubleshooting.md:15-17]]().
3. Open a new issue detailing your OS, Node.js version, MCP client configuration, exact command, and log traceback.

**Sources:** [[docs/troubleshooting.md:11-17]]()

---

