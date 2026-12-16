<!-- source: DeepWiki mcp.deepwiki.com · repo dembrandt/dembrandt · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [package.json](package.json)

</details>



This guide provides a comprehensive overview of Dembrandt's development architecture, workflow, and contribution process. It covers the project structure, development lifecycle, testing strategies, and best practices for extending the codebase.

For detailed environment setup instructions, see [Development Environment Setup](#6.1). For step-by-step instructions on adding new extraction capabilities, see [Adding New Extractors](#6.2). For testing methodology, see [Testing Strategy](#6.3). For community contribution guidelines, see [Contributing Guidelines](#6.4).

---

## Project Structure and Code Organization

The codebase follows a three-layer architecture with clear separation of concerns. All source files use ES modules (`"type": "module"` in [package.json:6]()).

```mermaid
graph TB
    subgraph "CLI Layer - index.js"
        CLI_Entry["index.js<br/>CLI entry point, bin executable"]
        Commander_Setup["commander configuration<br/>CLI options parsing"]
        Browser_Lifecycle["Browser lifecycle management<br/>launch(), goto(), close()"]
        Error_Handler["Error handler<br/>Bot detection retry logic"]
    end
    
    subgraph "Extraction Layer - lib/extractors.js"
        extractBranding["extractBranding()<br/>Main orchestration function"]
        extractLogo["extractLogo()"]
        extractColors["extractColors()"]
        extractTypography["extractTypography()"]
        extractSpacing["extractSpacing()"]
        extractBorders["extractBorders()"]
        extractShadows["extractShadows()"]
        extractButtons["extractButtons()"]
        extractInputs["extractInputs()"]
        extractLinks["extractLinks()"]
        extractBreakpoints["extractBreakpoints()"]
        detectFrameworks["detectFrameworks()"]
        detectIconSystem["detectIconSystem()"]
    end
    
    subgraph "Display Layer - lib/display.js"
        displayResults["displayResults()<br/>Main display function"]
        displayLogo["displayLogo()"]
        displayColors["displayColors()"]
        displayTypography["displayTypography()"]
        displaySpacing["displaySpacing()"]
        displayBorders["displayBorders()"]
        displayShadows["displayShadows()"]
        displayButtons["displayButtons()"]
        displayInputs["displayInputs()"]
        displayLinks["displayLinks()"]
        displayBreakpoints["displayBreakpoints()"]
        displayFrameworks["displayFrameworks()"]
    end
    
    subgraph "Testing Infrastructure"
        test_version_diff["test-version-diff.mjs<br/>Compare npm vs main branch"]
        run_challenge["run-no-login-challenge.mjs<br/>Brand challenge suite"]
        CI_workflow["brand-challenge.yml<br/>GitHub Actions CI/CD"]
    end
    
    CLI_Entry --> Commander_Setup
    CLI_Entry --> Browser_Lifecycle
    CLI_Entry --> extractBranding
    extractBranding --> extractLogo
    extractBranding --> extractColors
    extractBranding --> extractTypography
    extractBranding --> extractSpacing
    extractBranding --> extractBorders
    extractBranding --> extractShadows
    extractBranding --> extractButtons
    extractBranding --> extractInputs
    extractBranding --> extractLinks
    extractBranding --> extractBreakpoints
    extractBranding --> detectFrameworks
    extractBranding --> detectIconSystem
    
    CLI_Entry --> displayResults
    displayResults --> displayLogo
    displayResults --> displayColors
    displayResults --> displayTypography
    displayResults --> displaySpacing
    displayResults --> displayBorders
    displayResults --> displayShadows
    displayResults --> displayButtons
    displayResults --> displayInputs
    displayResults --> displayLinks
    displayResults --> displayBreakpoints
    displayResults --> displayFrameworks
    
    Browser_Lifecycle --> Error_Handler
    Error_Handler --> Browser_Lifecycle
```

**Sources:** [index.js:1-500](), [lib/extractors.js:1-1000](), [lib/display.js:1-500](), [DEVELOPMENT.md:138-151]()

---

## Development Lifecycle and Workflow

The following diagram shows the complete development cycle from code changes to release, including actual npm script commands and test utilities.

```mermaid
flowchart TD
    A["Developer makes changes<br/>to index.js, lib/extractors.js,<br/>or lib/display.js"] --> B{"Local testing"}
    
    B --> C1["node index.js &lt;url&gt;<br/>Test basic functionality"]
    B --> C2["node index.js &lt;url&gt; --debug<br/>Visual browser debugging"]
    B --> C3["node index.js &lt;url&gt; --json-only<br/>Validate JSON output"]
    
    C1 & C2 & C3 --> D{"Run test suites"}
    
    D --> E1["npm run brand-challenge<br/>run-no-login-challenge.mjs"]
    D --> E2["Claude Code: /test-version-diff<br/>test-version-diff.mjs"]
    
    E1 --> F1["Tests 10 complex sites:<br/>Tesla, Airtable, Dribbble, etc."]
    F1 --> G1{"Score >= 70?"}
    
    E2 --> F2["Compares npm release vs main:<br/>npm-release.json vs main-branch.json"]
    F2 --> G2{"Outputs identical?"}
    
    G1 -->|No| H["Fix issues"]
    G2 -->|No| I{"Intentional<br/>change?"}
    
    I -->|No| H
    H --> A
    
    G1 -->|Yes| J["Quality gates passed"]
    G2 -->|Yes| J
    I -->|Yes| J
    
    J --> K["Edit package.json version"]
    K --> L["git commit -m 'bump: version x.y.z'"]
    L --> M["git tag -a vx.y.z -m 'Release'"]
    M --> N["git push origin main --tags"]
    N --> O["npm publish"]
    O --> P["npx dembrandt@latest &lt;url&gt;<br/>Verify release"]
    
    P --> Q{"Release works?"}
    Q -->|No| R["npm unpublish (if needed)<br/>Fix and re-release"]
    Q -->|Yes| S["✅ Release complete"]
    
    R --> A
```

**Sources:** [DEVELOPMENT.md:163-191](), [package.json:14-18](), [run-no-login-challenge.mjs](), [test-version-diff.mjs]()

---

## Key Development Commands

The following table summarizes essential commands for development, testing, and debugging:

| Command | Script/File | Purpose |
|---------|------------|---------|
| `node index.js <url>` | [index.js:1]() | Run extraction locally |
| `node index.js <url> --debug` | [index.js:1]() | Run with visible browser for debugging |
| `node index.js <url> --json-only` | [index.js:1]() | Output raw JSON only |
| `node index.js <url> --slow` | [index.js:1]() | Use 3x timeouts for slow sites |
| `npm run brand-challenge` | [package.json:16]() | Run challenge suite (10 complex sites) |
| `npm run brand-challenge:report` | [package.json:17]() | Run challenge and generate report |
| `npm run install-browser` | [package.json:18]() | Install Playwright Chromium browser |
| `/test-version-diff` | [test-version-diff.mjs]() | Compare npm release vs main (Claude Code) |

**Sources:** [DEVELOPMENT.md:23-39](), [package.json:14-18]()

---

## Core Architecture for Developers

Understanding how the three layers interact is essential for development. The following diagram shows the data flow through actual functions and their return types.

```mermaid
flowchart LR
    subgraph "index.js - CLI Orchestration"
        program["program = new Command()"]
        program --> parse_args["program.parse(process.argv)"]
        parse_args --> launch_browser["browser = await chromium.launch()"]
        launch_browser --> create_page["page = await context.newPage()"]
        create_page --> navigate["await page.goto(url)"]
        navigate --> hydration["await page.waitForTimeout(8000)"]
        hydration --> validate["textContent.length > 500"]
    end
    
    subgraph "lib/extractors.js - Extraction"
        validate --> call_extractBranding["data = await extractBranding(page, options)"]
        call_extractBranding --> promise_all["await Promise.all([<br/>extractLogo(page),<br/>extractColors(page),<br/>extractTypography(page),<br/>...12 extractors<br/>])"]
        promise_all --> return_data["return {<br/>logo, colors, typography,<br/>spacing, borders, shadows,<br/>buttons, inputs, links,<br/>breakpoints, frameworks, icons<br/>}"]
    end
    
    subgraph "lib/display.js - Formatting"
        return_data --> call_displayResults["displayResults(data, url, options)"]
        call_displayResults --> display_fns["displayLogo(data.logo)<br/>displayColors(data.colors)<br/>displayTypography(data.typography)<br/>...display functions"]
        display_fns --> console_output["console.log() with chalk styling"]
    end
    
    subgraph "Optional: JSON Output"
        return_data --> json_check{"--json-only or<br/>--save-output?"}
        json_check -->|Yes| json_stringify["JSON.stringify(data, null, 2)"]
        json_stringify --> file_write["fs.writeFileSync()<br/>output/domain/timestamp.json"]
    end
    
    console_output --> cleanup["await browser.close()"]
    file_write --> cleanup
```

**Sources:** [index.js:1-500](), [lib/extractors.js:1-100](), [lib/display.js:1-50](), [DEVELOPMENT.md:154-161]()

---

## Quick Start for Contributors

### Initial Setup

1. **Clone and install dependencies:**
   ```bash
   git clone https://github.com/thevangelist/dembrandt.git
   cd dembrandt
   npm install
   npm run install-browser
   ```

2. **Test the installation:**
   ```bash
   node index.js stripe.com
   ```

3. **Run with debugging:**
   ```bash
   node index.js stripe.com --debug
   ```

**Sources:** [DEVELOPMENT.md:5-21](), [package.json:18]()

### Common Development Scenarios

#### Scenario 1: Testing Changes Locally

```bash
# Edit files in lib/extractors.js or lib/display.js
node index.js stripe.com --debug  # Visual debugging
node index.js stripe.com --json-only | jq .  # Validate JSON structure
```

#### Scenario 2: Adding a New Extractor

1. Add function to [lib/extractors.js]()
2. Add to `Promise.all()` array in `extractBranding()`
3. Add display function to [lib/display.js]()
4. Call display function in `displayResults()`
5. Test with `node index.js <url> --debug`

See [Adding New Extractors](#6.2) for detailed instructions.

#### Scenario 3: Running Test Suites

```bash
# Brand challenge (tests against 10 complex sites)
npm run brand-challenge

# Version diff test (compare npm vs main)
# In Claude Code:
/test-version-diff stripe.com
```

See [Testing Strategy](#6.3) for comprehensive testing documentation.

**Sources:** [DEVELOPMENT.md:219-256]()

---

## File Organization

The project follows a minimal file structure optimized for npm package distribution:

```
dembrandt/
├── index.js                      # CLI entry point (bin executable)
├── lib/
│   ├── extractors.js            # Core extraction functions
│   └── display.js               # Terminal output formatting
├── test-version-diff.mjs        # Version comparison test utility
├── run-no-login-challenge.mjs   # Brand challenge test suite
├── .github/
│   └── workflows/
│       └── brand-challenge.yml  # CI/CD automation
├── package.json                 # Dependencies and scripts
├── DEVELOPMENT.md               # This documentation source
├── CONTRIBUTING.md              # Community guidelines
└── output/                      # Generated extraction outputs
```

Only `index.js` and `lib/` are distributed in the npm package ([package.json:10-13]()).

**Sources:** [package.json:10-13](), [DEVELOPMENT.md:138-151]()

---

## Dependencies and External Tools

Dembrandt relies on a carefully selected set of dependencies:

| Dependency | Version | Purpose | Used By |
|------------|---------|---------|---------|
| `playwright-core` | ^1.57.0 | Browser automation API | [index.js]() |
| `@playwright/browser-chromium` | ^1.57.0 | Chromium browser binary | [index.js]() |
| `commander` | ^11.1.0 | CLI argument parsing | [index.js]() |
| `chalk` | ^5.3.0 | Terminal color styling | [lib/display.js]() |
| `ora` | ^7.0.1 | Progress spinners | [index.js]() |

**Node.js requirement:** >= 18.0.0 ([package.json:46-48]())

**Sources:** [package.json:39-48]()

---

## Development Best Practices

### Code Style Guidelines

1. **Use ES modules:** All imports use `import`/`export` syntax ([package.json:6]())
2. **Async/await pattern:** Prefer `async/await` over promise chains
3. **JSDoc comments:** Document public functions with JSDoc
4. **Consistent formatting:** Follow existing code style

### Performance Considerations

- **Parallel extraction:** All extractors run in parallel using `Promise.all()` in `extractBranding()`
- **Browser context evaluation:** Run DOM queries in browser context with `page.evaluate()` to minimize data transfer
- **Efficient selectors:** Use specific CSS selectors to reduce DOM traversal
- **Minimal data transfer:** Return only processed data from `page.evaluate()`, not raw DOM elements

### Security Considerations

- **URL validation:** Validate user-provided URLs before navigation
- **Stealth mode:** Use anti-detection scripts to avoid bot detection triggers
- **No credential storage:** Never store or expose API keys or credentials
- **Respect robots.txt:** Follow site terms of service and robots.txt

**Sources:** [DEVELOPMENT.md:195-336]()

---

## Debugging Strategies

### Using the --debug Flag

The `--debug` flag launches a visible browser window, allowing visual inspection of the extraction process:

```bash
node index.js stripe.com --debug
```

This disables headless mode in [index.js](), making it easier to identify:
- Bot detection triggers
- JavaScript hydration timing issues
- Visual rendering problems
- Network request failures

### Inspecting Extraction Steps

Add `console.log()` statements in [lib/extractors.js]() to trace extraction logic:

```javascript
// In lib/extractors.js
console.log('Extracted colors:', colors);
console.log('Color count:', colors.length);
```

### Testing in Browser DevTools

Copy extraction logic from `page.evaluate()` blocks in [lib/extractors.js]() and run directly in Chrome DevTools console to debug selectors and logic.

### Verifying Output Structure

Use `--json-only` flag to inspect raw JSON output:

```bash
node index.js stripe.com --json-only | jq .
```

**Sources:** [DEVELOPMENT.md:288-319]()

---

## Next Steps

For detailed information on specific development tasks, see:

- **[Development Environment Setup](#6.1):** Complete setup instructions including prerequisites, dependencies, and IDE configuration
- **[Adding New Extractors](#6.2):** Step-by-step guide for creating new extraction functions and integrating them into the pipeline
- **[Testing Strategy](#6.3):** Comprehensive testing documentation including version diff tests, brand challenge suite, and CI/CD integration
- **[Contributing Guidelines](#6.4):** Community contribution process, code review expectations, and communication channels

**Sources:** [DEVELOPMENT.md:1-342](), [CONTRIBUTING.md:1-29]()

---

