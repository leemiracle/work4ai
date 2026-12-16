<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · extra page Write Commands · fetched 2026-11-19 -->

# Write Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



This document covers write commands in the browse infrastructure: commands that mutate browser state through navigation, element interaction, form manipulation, and configuration changes. These commands modify the page or browser context and return plain text status messages.

For non-mutating content extraction commands, see [Read Commands](4.5.1). For server control and multi-command operations, see [Meta Commands](4.5.3).

## Overview

Write commands are side-effecting operations handled by the `handleWriteCommand()` function [browse/src/write-commands.ts:132-137](). They differ from read commands in three key ways:

1.  **Mutation**: They change browser state (navigate, click, fill forms, set cookies, or modify styles).
2.  **Navigation Awareness**: Many commands wait for `domcontentloaded` after execution to ensure the page is ready for the next instruction [browse/src/write-commands.ts:150,165,170,175,234]().
3.  **Timeout Defaults**: Most operations use a 5-second timeout for element interaction [browse/src/write-commands.ts:205,234,246,258,270,282,315](), while navigation-heavy operations use 15 seconds [browse/src/write-commands.ts:150,165,170,175]().

The function signature accepts the command name, arguments, the current `TabSession`, and the `BrowserManager` instance:

```typescript
export async function handleWriteCommand(
  command: string,
  args: string[],
  session: TabSession,
  bm: BrowserManager
): Promise<string>
```

**Sources:** [browse/src/write-commands.ts:132-137](), [browse/src/write-commands.ts:143-315]()

## Command Dispatch Architecture

The following diagram bridges the Natural Language space (CLI commands) to the Code Entity space (functions and classes).

### Write Command Data Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace(CLI)"
        CLI_CMD["'browse click @e1'"]
    end
    
    subgraph "CodeEntitySpace(Server/Logic)"
        ServerHandler["server.ts: handleRequest()"]
        WRITE_SET["WRITE_COMMANDS Set"]
        WriteHandler["handleWriteCommand()<br/>write-commands.ts:132"]
        BM["BrowserManager<br/>browser-manager.ts:149"]
        TS["TabSession<br/>tab-session.ts:14"]
        PageObj["Playwright Page"]
    end

    CLI_CMD -->|"HTTP POST /command"| ServerHandler
    ServerHandler -->|"Check membership"| WRITE_SET
    WRITE_SET -->|"Dispatch"| WriteHandler
    WriteHandler -->|"Get session page"| TS
    TS -->|"Return Page"| PageObj
    WriteHandler -->|"Execute mutation"| PageObj
    PageObj -->|"Return status"| WriteHandler
    WriteHandler -->|"Return text"| CLI_CMD
```

Write commands are routed through the server's command dispatcher. The server checks if the command exists in the `WRITE_COMMANDS` set defined in `commands.ts` [browse/src/commands.ts:22-30](), then delegates to `handleWriteCommand()` [browse/src/write-commands.ts:132](). After execution, a plain text status message is returned to the CLI.

**Sources:** [browse/src/write-commands.ts:132-137](), [browse/src/commands.ts:22-30](), [browse/src/browser-manager.ts:149]()

## Navigation Commands

| Command | Syntax | Description | Wait Behavior |
| :--- | :--- | :--- | :--- |
| `goto` | `browse goto <url>` | Navigate to URL | Waits for `domcontentloaded`, 15s timeout [browse/src/write-commands.ts:150]() |
| `back` | `browse back` | Navigate backward in history | Waits for `domcontentloaded`, 15s timeout [browse/src/write-commands.ts:165]() |
| `forward` | `browse forward` | Navigate forward in history | Waits for `domcontentloaded`, 15s timeout [browse/src/write-commands.ts:170]() |
| `reload` | `browse reload` | Reload current page | Waits for `domcontentloaded`, 15s timeout [browse/src/write-commands.ts:175]() |
| `load-html` | `browse load-html <file>` | Load HTML via setContent | Optional `--wait-until` [browse/src/write-commands.ts:451-460]() |

### goto
The `goto` command validates the URL before navigating to prevent restricted access or protocol violations [browse/src/write-commands.ts:149](). It returns the HTTP status code of the response [browse/src/write-commands.ts:151-152](). It is blocked when the browser is currently focused on an `iframe` [browse/src/write-commands.ts:145](). Before navigation starts, it clears any cached HTML in the session to prevent stale content resurrection [browse/src/write-commands.ts:150]().

**Sources:** [browse/src/write-commands.ts:144-153](), [browse/src/url-validation.ts:1-22]()

### load-html
The `load-html` command uses Playwright's `setContent` to render HTML. It accepts a file path or a `--from-file` JSON payload for large content to avoid Windows command-line length limits [browse/src/write-commands.ts:446-465](). Loaded HTML is stored in the `TabSession` to survive context recreations (e.g., during viewport scaling) [browse/src/write-commands.ts:488-490]().

**Sources:** [browse/src/write-commands.ts:443-492]()

## Element Interaction Commands

Interaction commands rely on the `TabSession` to resolve selectors, specifically handling the mapping between `@ref` identifiers and Playwright `Locator` objects.

### Interaction Execution Logic
```mermaid
graph TD
    subgraph "InteractionLogic"
        Resolve["session.resolveRef(selector)<br/>tab-session.ts"]
        CheckRef{"Is @ref?"}
        GetLocator["Get from refMap"]
        NormalCSS["Use CSS string"]
    end

    subgraph "PlaywrightActions"
        Action["locator.click()<br/>OR<br/>page.click()"]
        WaitNav["page.waitForLoadState<br/>('domcontentloaded')"]
    end

    Resolve --> CheckRef
    CheckRef -->|"Yes"| GetLocator
    CheckRef -->|"No"| NormalCSS
    GetLocator --> Action
    NormalCSS --> Action
    Action --> WaitNav
```

### click
The `click` command includes specialized logic for `<option>` elements. If a user tries to click an `@ref` that points to a real HTML `option`, the system automatically routes this to a `selectOption` call on the parent `select` element [browse/src/write-commands.ts:188-202](). If a standard click fails on an `option` tag, an enhanced error message is thrown to guide the AI agent [browse/src/write-commands.ts:215-227]().

**Sources:** [browse/src/write-commands.ts:183-232]()

### fill, select, and hover
*   **fill**: Sets the value of an input field. It joins all remaining arguments into a single string to support multi-word input [browse/src/write-commands.ts:235-236]().
*   **select**: Selects an option in a dropdown by value, label, or visible text [browse/src/write-commands.ts:247-258]().
*   **hover**: Moves the mouse over an element [browse/src/write-commands.ts:260-270]().

**Sources:** [browse/src/write-commands.ts:234-270]()

### wait
The `wait` command supports both element visibility and page load states:
*   `--networkidle`: Waits until there are no network connections for at least 500ms [browse/src/write-commands.ts:304-307]().
*   `--load`: Waits for the full `load` event [browse/src/write-commands.ts:309-312]().
*   **Selector**: Waits for a specific element (or `@ref`) to be visible [browse/src/write-commands.ts:317-324]().

**Sources:** [browse/src/write-commands.ts:301-324]()

### scroll
If a selector is provided, it scrolls that element into view [browse/src/write-commands.ts:288-295](). If no selector is provided, it scrolls to the bottom of the page using `window.scrollTo` via `page.evaluate` [browse/src/write-commands.ts:297-298]().

**Sources:** [browse/src/write-commands.ts:286-299]()

## Keyboard and File Commands

| Command | Syntax | Description |
| :--- | :--- | :--- |
| `type` | `browse type <text>` | Types text into the currently focused element [browse/src/write-commands.ts:272-277]() |
| `press` | `browse press <key>` | Presses a single key or modifier combo (e.g., `Enter`, `Shift+Tab`) [browse/src/write-commands.ts:279-284]() |
| `upload` | `browse upload <sel> <file>` | Sets files for an `<input type="file">` [browse/src/write-commands.ts:338-347]()

**Sources:** [browse/src/write-commands.ts:272-284](), [browse/src/write-commands.ts:338-347]()

## Page Modification and Styling

The `browse` tool includes advanced commands for modifying the visual state of the page, often used for live CSS editing or cleaning up noise before screenshots.

### style
Modifies the CSS of an element using the Chrome DevTools Protocol (CDP) via the `cdp-inspector`. It supports `style <selector> <property> <value>`, `style --undo` to revert the last change, and `style --reset` to clear all modifications [browse/src/write-commands.ts:369-389]().

### cleanup
Aggressively removes common page clutter (ads, cookie banners, overlays, social widgets) using a predefined list of `CLEANUP_SELECTORS` [browse/src/write-commands.ts:28-130](). This is primarily used to prepare a page for a "clean" screenshot or readability [browse/src/write-commands.ts:391-422](). The categories include:
*   **ads**: Google Ads, DoubleClick, and generic banner patterns [browse/src/write-commands.ts:29-54]().
*   **cookies**: Consent frameworks like OneTrust, Cookiebot, and TrustArc [browse/src/write-commands.ts:55-75]().
*   **overlays**: Paywalls, newsletter popups, and app download banners [browse/src/write-commands.ts:76-100]().
*   **social**: Share buttons and follow prompts [browse/src/write-commands.ts:121-129]().
*   **clutter**: Audio players, sidebar games, and recirculation widgets [browse/src/write-commands.ts:101-117]().

**Sources:** [browse/src/write-commands.ts:369-422](), [browse/src/write-commands.ts:28-130]()

## Configuration and Auth Commands

### cookie and cookie-import
*   **cookie**: Sets a single cookie on the current domain [browse/src/write-commands.ts:326-336]().
*   **cookie-import**: Imports a batch of cookies from a JSON file [browse/src/write-commands.ts:349-355]().
*   **cookie-import-browser**: Interactive command that allows importing cookies from local installations of Chrome, Brave, or Edge [browse/src/write-commands.ts:357-363]().

### header and useragent
*   **header**: Sets custom request headers (e.g., `Authorization`) for the session [browse/src/write-commands.ts:365-367]().
*   **useragent**: Overrides the browser's User-Agent string [browse/src/write-commands.ts:429-431]().

**Sources:** [browse/src/write-commands.ts:326-367](), [browse/src/write-commands.ts:429-431]()

## Dialog Management

Write commands include pre-emptive handlers for browser dialogs (alerts, prompts, confirms):

*   **dialog-accept**: Configures the browser to auto-accept the next dialog. If text is provided, it is sent as the response for prompts [browse/src/write-commands.ts:433-436]().
*   **dialog-dismiss**: Configures the browser to auto-dismiss the next dialog [browse/src/write-commands.ts:438-441]().

**Sources:** [browse/src/write-commands.ts:433-441]()

## Error Handling

Write commands are wrapped in try-catch blocks within the server. If an interaction fails (e.g., a timeout while clicking), the error is propagated back to the user.

*   **Ref Staleness**: Before any interaction, `session.resolveRef()` verifies that the element still exists in the DOM. If the element is gone, it throws an error prompting the agent to re-run `snapshot` [browse/src/tab-session.ts:135-142]().
*   **Click Failures**: Specifically detects if a user tried to click an `<option>` and provides a helpful hint to use `browse select` instead [browse/src/write-commands.ts:215-227]().

**Sources:** [browse/src/write-commands.ts:215-227](), [browse/src/tab-session.ts:135-142]()

---

