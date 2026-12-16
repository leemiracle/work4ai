<!-- source: DeepWiki mcp.deepwiki.com · repo dembrandt/dembrandt · page 8 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [index.js](index.js)

</details>



This page provides diagnostic guidance for resolving common issues encountered when extracting design tokens with Dembrandt. It covers error identification, debugging techniques, and workarounds for challenging websites. For detailed solutions to specific issue categories, see:

- [Bot Detection and CAPTCHA](#8.1) - Sites with aggressive bot protection
- [Timeout and Performance Issues](#8.2) - Slow-loading sites and timeout errors
- [Empty or Invalid Content](#8.3) - Sites returning no extractable content

**Sources:** README.md, index.js, DEVELOPMENT.md

---

## General Diagnostic Workflow

When Dembrandt fails to extract design tokens, follow this systematic approach to identify and resolve the issue:

```mermaid
flowchart TD
    Start["Extraction Failure"] --> CheckError["Examine Error Message"]
    
    CheckError --> IsTimeout{"Error contains<br/>'Timeout' or 'net::ERR_'?"}
    CheckError --> IsEmpty{"Content validation<br/>failed (<500 chars)?"}
    CheckError --> IsOther{"Other error?"}
    
    IsTimeout -->|Yes| BotDetection["Likely bot detection<br/>index.js:78-90"]
    IsEmpty -->|Yes| EmptyContent["Empty/Canvas site<br/>README.md:79"]
    IsOther -->|Yes| GenericError["Generic error handling<br/>index.js:134-152"]
    
    BotDetection --> RetryVisible["System auto-retries<br/>with visible browser"]
    RetryVisible --> StillFails{"Still fails?"}
    StillFails -->|Yes| UseSlow["Try --slow flag<br/>3x timeouts"]
    StillFails -->|No| Success["✓ Extraction succeeds"]
    
    EmptyContent --> CheckCanvas{"Is site Canvas/<br/>WebGL-based?"}
    CheckCanvas -->|Yes| NoSolution["⚠ Cannot analyze<br/>README.md:79"]
    CheckCanvas -->|No| UseSlow
    
    UseSlow --> StillSlow{"Still fails?"}
    StillSlow -->|Yes| UseDebug["Run with --debug<br/>to inspect browser"]
    StillSlow -->|No| Success
    
    UseDebug --> ManualInspect["Manually inspect:<br/>- Page load state<br/>- JavaScript errors<br/>- Network failures"]
    
    GenericError --> UseDebug
    
    ManualInspect --> FindRoot["Identify root cause:<br/>See subsections 8.1-8.3"]
    
    style BotDetection fill:#ffeeee
    style EmptyContent fill:#fff4e1
    style GenericError fill:#e8f5e9
    style NoSolution fill:#ffcccc
    style Success fill:#ccffcc
```

**Diagram: Troubleshooting Decision Tree with Code References**

**Sources:** index.js:42-93, index.js:134-152, README.md:76-82

---

## Error Handling Flow in Code

Understanding how Dembrandt handles errors internally helps diagnose issues more effectively:

```mermaid
flowchart TB
    CLI["CLI Entry Point<br/>index.js:31-156"] --> LaunchLoop["Retry Loop<br/>index.js:42-93"]
    
    LaunchLoop --> BrowserLaunch["chromium.launch()<br/>index.js:46-53"]
    BrowserLaunch --> LaunchArgs["Browser Args:<br/>--no-sandbox<br/>--disable-blink-features"]
    
    LaunchArgs --> Extract["extractBranding()<br/>lib/extractors.js<br/>index.js:65-70"]
    
    Extract --> Success["✓ Returns result<br/>break loop<br/>index.js:71"]
    Extract --> Error["✗ Throws exception<br/>index.js:72"]
    
    Error --> CloseB["await browser.close()<br/>index.js:73-74"]
    
    CloseB --> CheckHeaded{"useHeaded == true?<br/>index.js:76"}
    CheckHeaded -->|Yes| Rethrow["throw err<br/>No retry<br/>index.js:76"]
    
    CheckHeaded -->|No| CheckType{"Error type?<br/>index.js:78-80"}
    
    CheckType -->|"'Timeout' or<br/>'net::ERR_'"| BotDetected["spinner.warn()<br/>'Bot detection detected'<br/>index.js:82-88"]
    CheckType -->|Other| Rethrow
    
    BotDetected --> SetHeaded["useHeaded = true<br/>continue loop<br/>index.js:88-89"]
    
    SetHeaded --> LaunchLoop
    
    Success --> Output["Format Output<br/>index.js:96-133"]
    Rethrow --> FinalCatch["Catch Block<br/>index.js:134-152"]
    
    FinalCatch --> FailMsg["spinner.fail('Failed')<br/>index.js:135"]
    FailMsg --> RedError["console.error()<br/>Error details<br/>index.js:136-143"]
    
    RedError --> CheckDebugFlag{"--debug flag?<br/>index.js:145"}
    CheckDebugFlag -->|No| ShowTip["Show tip:<br/>'Try with --debug flag'<br/>index.js:146-150"]
    CheckDebugFlag -->|Yes| ShowStack["console.error()<br/>Stack trace<br/>index.js:140-142"]
    
    ShowTip --> Exit["process.exit(1)<br/>index.js:152"]
    ShowStack --> Exit
    
    style BotDetected fill:#ffeeee
    style SetHeaded fill:#fff4e1
    style Success fill:#ccffcc
    style Exit fill:#ffcccc
```

**Diagram: Error Handling Control Flow with Function Calls**

**Sources:** index.js:42-93, index.js:134-152

---

## Common Error Patterns

This table maps error messages to their causes and solutions:

| Error Pattern | Cause | Location | Solution |
|--------------|-------|----------|----------|
| `Timeout 90000ms exceeded` | Site too slow to load, or bot detection blocking | index.js:66 | Use `--slow` flag (3x timeouts) |
| `net::ERR_CONNECTION_REFUSED` | Site blocking automated browsers | index.js:78-80 | System auto-retries with visible browser |
| `net::ERR_NAME_NOT_RESOLVED` | Invalid URL or DNS failure | index.js:33 | Verify URL is correct and accessible |
| `Content validation failed` | Page content < 500 characters | lib/extractors.js | Check if site is Canvas/WebGL-based |
| `Navigation failed because page crashed` | Browser crash, often from complex sites | - | Retry with `--slow` or `--debug` |
| `Target closed` | Browser/page closed unexpectedly | - | Check for site redirects or pop-ups |
| `waiting for selector failed: timeout` | Element not found after hydration | lib/extractors.js | Increase wait time with `--slow` |
| `Evaluation failed: <error>` | JavaScript execution error in page context | lib/extractors.js | Use `--debug` to inspect page |

**Sources:** index.js:72-92, lib/extractors.js, README.md:76-82

---

## Debugging Flags Reference

Dembrandt provides several CLI flags to diagnose and work around extraction issues:

| Flag | Purpose | Behavior | Use Case |
|------|---------|----------|----------|
| `--debug` | Force visible browser | Launches Chromium in headed mode, keeps browser open, shows detailed stack traces | Inspect page load state, see JavaScript errors, verify bot detection |
| `--slow` | 3x longer timeouts | Multiplies all timeouts by 3 (navigation: 270s, hydration: 24s+12s) | Slow-loading sites, heavy JavaScript apps, poor network conditions |
| `--json-only` | Raw JSON output | Outputs only JSON to stdout, no terminal formatting | Pipe to `jq` for inspection, verify data structure |
| `--save-output` | Persist results | Saves JSON to `output/<domain>/<timestamp>.json` | Compare outputs over time, archive extraction results |
| `--verbose-colors` | Show all colors | Includes medium and low confidence colors in display | Debug color extraction, see full palette |
| `--dark-mode` | Extract dark theme | Switches to dark mode before extraction | Sites with dark mode toggle |
| `--mobile` | Mobile viewport | Uses mobile viewport dimensions | Responsive design extraction |

**Example diagnostic command combinations:**

```bash
# Maximum debugging information
dembrandt problematic-site.com --debug --slow --verbose-colors --save-output

# Quick validation of extraction structure
dembrandt site.com --json-only | jq '.colors.palette | length'

# Compare outputs for consistency
dembrandt site.com --save-output --debug
dembrandt site.com --save-output --slow
diff output/site.com/*.json
```

**Sources:** index.js:19-30, index.js:54-61, README.md:34-42

---

## First Steps When Extraction Fails

Follow these steps in order before diving into specific troubleshooting:

### 1. Verify Basic Connectivity

```bash
# Test if URL is accessible
curl -I https://target-site.com

# Run with explicit protocol
dembrandt https://target-site.com  # instead of target-site.com
```

The CLI automatically prepends `https://` if no protocol is specified [index.js:32-33](), but explicit URLs avoid ambiguity.

### 2. Check Error Message Category

Run once without flags to see the error type:

```bash
dembrandt target-site.com
```

The error message determines next steps:
- **Timeout/network errors** → Bot detection likely (see [8.1](#8.1))
- **Content validation** → Empty page (see [8.3](#8.3))  
- **Other errors** → Use `--debug` for details

### 3. Enable Debug Mode

```bash
dembrandt target-site.com --debug
```

This provides:
- Visible browser window showing actual page state
- Detailed stack traces [index.js:140-143]()
- Browser launch mode confirmation [index.js:54-61]()

Watch the browser to see:
- Does the page load at all?
- Are there CAPTCHAs or login walls?
- Is content rendered (vs blank page)?
- Are there JavaScript errors in console?

### 4. Increase Timeouts

If page appears to load slowly in debug mode:

```bash
dembrandt target-site.com --slow
```

This multiplies all timeouts by 3 [index.js:69]():
- Navigation: 90s → 270s
- Hydration: 8s → 24s
- Stabilization: 4s → 12s

### 5. Inspect Raw Output

If extraction completes but results seem wrong:

```bash
# Save for inspection
dembrandt target-site.com --save-output
cat output/target-site.com/*.json | jq

# Or output directly
dembrandt target-site.com --json-only | jq .colors
```

Check for:
- Empty arrays (extraction found nothing)
- Low confidence scores (weak signals)
- Unexpected structure (extraction logic issues)

**Sources:** index.js:31-156, README.md:34-42, DEVELOPMENT.md:289-313

---

## Bot Detection Auto-Retry

Dembrandt automatically handles bot detection by retrying with a visible browser when it detects blocking:

```mermaid
flowchart LR
    A["Initial Attempt:<br/>Headless Mode<br/>headless: true"] --> B{"Extraction Success?"}
    
    B -->|Yes| C["✓ Return Results"]
    B -->|No| D["Exception Thrown"]
    
    D --> E{"Error Type?"}
    
    E -->|"'Timeout' or<br/>'net::ERR_'"| F["Bot Detection<br/>Detected"]
    E -->|Other| G["Rethrow Error"]
    
    F --> H["spinner.warn()<br/>index.js:82-88"]
    H --> I["Close Headless<br/>Browser<br/>index.js:73-74"]
    
    I --> J["Set useHeaded = true<br/>index.js:88"]
    J --> K["Retry Loop:<br/>continue<br/>index.js:89"]
    
    K --> L["Launch Visible<br/>Browser<br/>headless: false"]
    L --> M["Re-attempt<br/>Extraction"]
    
    M --> N{"Success?"}
    N -->|Yes| C
    N -->|No| O["Final Error<br/>User must fix"]
    
    style F fill:#ffeeee
    style C fill:#ccffcc
    style O fill:#ffcccc
```

**Diagram: Automatic Bot Detection Retry Mechanism**

This behavior is implemented in the main loop [index.js:42-93](). The system:

1. Starts in headless mode (default)
2. Attempts extraction [index.js:65-70]()
3. Catches errors [index.js:72]()
4. Checks if error message contains `"Timeout"` or `"net::ERR_"` [index.js:78-80]()
5. If matched, logs warning [index.js:82-87]() and switches to headed mode
6. Retries automatically [index.js:88-89]()

**When automatic retry is skipped:**
- If `--debug` flag is used (already in headed mode) [index.js:76]()
- If error doesn't match timeout/network pattern [index.js:91]()

**Manual override:**

```bash
# Force visible browser from start (no retry needed)
dembrandt target-site.com --debug
```

**Sources:** index.js:42-93, index.js:76-89

---

## Understanding Spinner Messages

The `ora` spinner provides real-time status updates during extraction. Here's what each message means:

| Spinner Message | Code Location | Meaning | Next Action |
|----------------|---------------|---------|-------------|
| `Starting extraction...` | index.js:35 | CLI initialized, beginning process | Wait for browser launch |
| `Launching browser (headless mode)` | index.js:43-45 | Chromium starting in headless mode | Normal operation |
| `Launching browser (visible mode)` | index.js:43-45 | Chromium starting in visible mode (debug or retry) | Browser window will appear |
| `Bot detection detected → retrying...` | index.js:82-83 | Headless blocked, retrying with visible browser | Automatic retry in progress |
| `✓ Browser launched in X mode` | index.js:54-61 | Browser ready (only shown in debug mode) | Proceeding to extraction |
| Progress spinner during extraction | lib/extractors.js | Running extractors (logo, colors, etc.) | Wait for completion |
| `✗ Failed` | index.js:135 | Extraction failed after all retries | Read error message below |

**Sources:** index.js:35-61, index.js:82-83, index.js:135

---

## Output Directory Issues

When using `--save-output`, files are saved to `output/<domain>/<timestamp>.json` relative to the current working directory [index.js:106]().

### Common Issues

**File not found after extraction:**

```bash
# Check where files are saved
pwd  # Shows current directory
ls output/  # List domains

# Files saved to: ./output/domain/YYYY-MM-DDTHH-MM-SS.json
```

**Permission denied:**

```bash
# Ensure write permissions in current directory
ls -la
chmod +w .
```

**Cannot create directory:**

The system uses `mkdirSync(..., { recursive: true })` [index.js:107]() to create nested directories. If this fails, check:
- File system permissions
- Disk space
- Read-only file systems (Docker volumes)

**Filename format:**

Timestamps use ISO 8601 format with `:` and `.` replaced by `-` [index.js:101-104]():
```
2025-01-28T14-30-22.json
```

**Sources:** index.js:98-124

---

## Validating Extraction Results

After successful extraction, verify data quality:

### Check for Empty Results

```bash
dembrandt site.com --json-only | jq 'keys'
```

Expected keys: `url`, `timestamp`, `logo`, `colors`, `typography`, `spacing`, `borders`, `shadows`, `buttons`, `inputs`, `links`, `breakpoints`, `iconSystem`, `frameworks`

### Verify Color Confidence

```bash
dembrandt site.com --json-only | jq '.colors.palette[] | select(.confidence == "high")'
```

If no high-confidence colors found, the site may lack strong brand elements.

### Count Extracted Elements

```bash
# How many buttons found?
dembrandt site.com --json-only | jq '.buttons | length'

# How many fonts?
dembrandt site.com --json-only | jq '.typography.fonts | length'
```

### Compare with Terminal Output

Terminal display filters low-confidence items. To see everything:

```bash
# Terminal (filtered)
dembrandt site.com

# Full data (unfiltered)
dembrandt site.com --json-only
```

**Sources:** lib/display.js, lib/extractors.js

---

## When to File an Issue

File a GitHub issue when:

1. **Reproducible failure on a specific site:**
   ```bash
   # Include this output
   dembrandt problematic-site.com --debug --save-output
   ```
   Attach the saved JSON and describe expected vs actual behavior.

2. **Regression after update:**
   ```bash
   # Use version diff test (see DEVELOPMENT.md)
   # Compare old vs new output
   ```

3. **New site category not handled:**
   - Canvas-based sites (known limitation [README.md:79]())
   - New bot detection patterns
   - Unusual framework hydration behavior

**Include in issue:**
- Dembrandt version: `npx dembrandt --version`
- Node version: `node --version`
- Target URL (if public)
- Full error output with `--debug`
- Saved JSON if possible

**Sources:** README.md:92-96, DEVELOPMENT.md:337-341

---

## Quick Reference: Common Solutions

| Problem | Quick Fix |
|---------|-----------|
| "Timeout exceeded" | `--slow` flag |
| "Bot detection detected" | Already auto-retrying, wait for visible browser |
| Empty results | Check if site is Canvas/WebGL |
| Wrong colors extracted | Try `--dark-mode` if applicable |
| Slow but working | Normal for heavy sites, use `--slow` if timing out |
| Browser window opens but nothing happens | JavaScript error, check console in `--debug` mode |
| "Target closed" | Site redirects or pops up, inspect in `--debug` |
| JSON structure unexpected | Check version, may be changed |
| No logo found | Logo may be SVG/background-image, check JSON for `logo.url` |

**Sources:** index.js, README.md, lib/extractors.js

---

