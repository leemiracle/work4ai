<!-- source: DeepWiki mcp.deepwiki.com · repo lelinhtinh/de4js · page 3 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_data/methods.yml](_data/methods.yml)
- [_data/options.yml](_data/options.yml)
- [_layouts/default.html](_layouts/default.html)
- [worker/format.js](worker/format.js)

</details>



This document provides a comprehensive guide to using the de4js web interface for JavaScript deobfuscation. It covers all input methods, deobfuscation techniques, configuration options, and output features available through the browser-based application.

For information about setting up a development environment or contributing to the project, see [Development](#5). For technical details about the underlying deobfuscation algorithms, see [Deobfuscation Engine](#4.2).

## Input Methods

The de4js interface provides three distinct methods for inputting JavaScript code that needs to be deobfuscated, accessible through a tabbed interface.

### Direct Text Input

The primary input method allows direct pasting or typing of JavaScript code into a textarea element.

```mermaid
graph LR
    UserInput["User pastes/types code"] --> TextArea["#input textarea"]
    TextArea --> ContentString["#contentString tab-content"]
    ContentString --> ProcessingPipeline["Main processing pipeline"]
```

**UI Elements:**
- **Element ID**: `input` - Main textarea for code input
- **Container**: `contentString` - Tab content wrapper for string input
- **Placeholder**: "Paste code here..." to guide users

Sources: [_layouts/default.html:59-61]()

### Local File Upload

Users can upload JavaScript files from their local filesystem using a file input with drag-and-drop support.

```mermaid
graph TD
    FileInput["#file input[type=file]"] --> FileLabel["Custom file input label"]
    FileInput --> AcceptFilter["accept='text/javascript,text/plain'"]
    FileProcessing["File processing logic"] --> FileNameDisplay["#fileName span"]
    FileProcessing --> RenderLocal["#renderLocal pre element"]
    RenderLocal --> ProcessingPipeline["Main processing pipeline"]
```

**UI Elements:**
- **Element ID**: `file` - Hidden file input element
- **Label**: Custom styled label with "Choose a file…" text
- **Display**: `fileName` span shows selected filename
- **Preview**: `renderLocal` pre element displays file contents

Sources: [_layouts/default.html:62-71]()

### Remote File Fetching

The application can fetch JavaScript files from remote URLs, with CORS considerations clearly indicated to users.

```mermaid
graph LR
    URLForm["#formRemove form"] --> URLInput["#urlRemove input[type=url]"]
    URLInput --> SubmitButton["#submitRemove button"]
    SubmitButton --> CORSCheck["Access-Control-Allow-Origin validation"]
    CORSCheck --> RenderRemove["#renderRemove pre element"]
    RenderRemove --> ProcessingPipeline["Main processing pipeline"]
```

**UI Elements:**
- **Form ID**: `formRemove` - Form wrapper for URL submission
- **Input ID**: `urlRemove` - URL input field with validation
- **Submit ID**: `submitRemove` - Form submission button
- **Warning**: CORS header requirement notification

Sources: [_layouts/default.html:72-79]()

## Deobfuscation Methods

The application supports multiple deobfuscation techniques, each targeting specific obfuscation patterns commonly found in JavaScript code.

### Available Methods

The deobfuscation methods are configured through radio buttons, allowing selection of one method per operation:

| Method Key | Display Name | Purpose |
|------------|--------------|---------|
| `evalencode` | Eval | Handles eval-based obfuscation |
| `arrayencode` | Array | Decodes array-based encoding schemes |
| `obfuscatorio` | Obfuscator IO | Specifically targets Obfuscator.io output |
| `_numberencode` | _Number | Processes number-based encoding |
| `jsfuck` | JSFuck | Decodes JSFuck obfuscation |
| `jjencode` | JJencode | Handles JJencode format |
| `aaencode` | AAencode | Processes AAencode obfuscation |
| `urlencode` | URLencode | Decodes URL-encoded JavaScript |
| `p_a_c_k_e_r` | Packer | Unpacks Dean Edwards' Packer |
| `javascriptobfuscator` | JS Obfuscator | General JavaScript obfuscator handling |
| `myobfuscate` | My Obfuscate | Specific obfuscator pattern |
| `wiseeval` | Wise Eval | Wise-based eval patterns |
| `wisefunction` | Wise Function | Wise-based function patterns |
| `cleansource` | Clean Source | General code cleaning |

```mermaid
graph TB
    RadioButtons["Radio button group name='encode'"] --> NoneOption["#none - No processing"]
    RadioButtons --> MethodOptions["Method-specific radio buttons"]
    MethodOptions --> EvalEncode["#evalencode"]
    MethodOptions --> ArrayEncode["#arrayencode"]
    MethodOptions --> ObfuscatorIO["#obfuscatorio"]
    MethodOptions --> JSFuck["#jsfuck"]
    MethodOptions --> Packer["#p_a_c_k_e_r"]
    MethodOptions --> CleanSource["#cleansource"]
    MethodOptions --> Others["...other methods"]
    RadioButtons --> NicifyOption["#nicify - External integration"]
```

### Auto Detection

The application provides an automatic detection feature that attempts to identify the obfuscation method:

- **Button ID**: `auto` - Triggers automatic deobfuscation
- **Functionality**: Analyzes input patterns to select appropriate method

Sources: [_layouts/default.html:85-96](), [_data/methods.yml:1-29]()

## Configuration Options

Processing behavior can be customized through checkbox options that modify how the deobfuscation and formatting is performed.

### Available Options

| Option Key | Display Name | Default | Description |
|------------|--------------|---------|-------------|
| `lineNumbers` | Line numbers | false | Adds line numbers to output |
| `formatCode` | Format Code | true | Applies code beautification |
| `_unescape` | Unescape strings | false | Processes escaped string literals |
| `methodChain` | Recover object-path | true | Reconstructs object property chains |
| `calc` | Execute expression | false | Evaluates mathematical expressions |
| `strMerge` | Merge strings | true | Combines concatenated strings |
| `removeGrouping` | Remove grouping | false | Removes unnecessary parentheses |

```mermaid
graph LR
    OptionsForm["form[name='de4js']"] --> CheckboxGroup["Checkbox options"]
    CheckboxGroup --> LineNumbers["#lineNumbers checkbox"]
    CheckboxGroup --> FormatCode["#formatCode checkbox"]
    CheckboxGroup --> Unescape["#_unescape checkbox"]
    CheckboxGroup --> MethodChain["#methodChain checkbox"]
    CheckboxGroup --> Calc["#calc checkbox"]
    CheckboxGroup --> StrMerge["#strMerge checkbox"]
    CheckboxGroup --> RemoveGrouping["#removeGrouping checkbox"]
    
    FormatWorker["worker/format.js"] --> FormatCode
    FormatWorker --> LineNumbers
```

Sources: [_layouts/default.html:97-104](), [_data/options.yml:1-22]()

## Processing and Output

Once input is provided and options are configured, the application processes the code and displays results with multiple output options.

### Processing Controls

```mermaid
graph LR
    ClearButton["#clear button[type=reset]"] --> ClearAction["Reset all inputs and options"]
    AutoButton["#auto button[type=button]"] --> AutoDecode["Automatic method detection and processing"]
    AutoDecode --> WorkerProcessing["Background worker processing"]
    WorkerProcessing --> OutputDisplay["Result display"]
```

### Output Display and Controls

The processed results are displayed with syntax highlighting and multiple interaction options:

```mermaid
graph TB
    ViewWrap["div.view-wrap"] --> ViewControl["div.view-control"]
    ViewControl --> CopyButton["#copyjs - Copy to clipboard"]
    ViewControl --> DownloadLink["#download - Download as result.js"]
    ViewControl --> PreviewLink["#preview - Open in new tab"]
    
    ViewWrap --> ReadableTextarea["#readable textarea"]
    ViewWrap --> HighlightedView["#view pre.hljs"]
    
    FormatWorker["worker/format.js"] --> BeautifyProcess["js_beautify formatting"]
    FormatWorker --> HighlightProcess["highlight.js syntax highlighting"]
    BeautifyProcess --> ReadableTextarea
    HighlightProcess --> HighlightedView
```

**Output Elements:**
- **Textarea ID**: `readable` - Plain text output for editing
- **Highlighted View**: `view` - Syntax-highlighted display using highlight.js
- **Copy Button**: `copyjs` - Uses clipboard.js for copying
- **Download Link**: `download` - Downloads as "result.js" file
- **Preview Link**: `preview` - Opens result in new browser tab

Sources: [_layouts/default.html:116-132](), [worker/format.js:24-62]()

### Background Processing

Code formatting and syntax highlighting occur in a dedicated web worker to maintain UI responsiveness:

```mermaid
graph TD
    MainThread["Main UI thread"] --> FormatWorker["worker/format.js"]
    FormatWorker --> JSBeautify["third_party/js-beautify/beautify.min.js"]
    FormatWorker --> HighlightJS["third_party/highlight-js/highlight.min.js"]
    
    FormatWorker --> ConditionalFormatting["if options.formatCode"]
    ConditionalFormatting --> BeautifyConfig["js_beautify configuration"]
    BeautifyConfig --> UnescapeStrings["unescape_strings: true"]
    BeautifyConfig --> JSLintHappy["jslint_happy: true"]
    
    FormatWorker --> LineNumbering["if options.lineNumbers"]
    LineNumbering --> CodeWrapping["Wrap lines in <code> tags"]
```

The worker processes code in stages:
1. **Initial Response**: Raw formatted code without highlighting
2. **Final Response**: Syntax-highlighted code with optional line numbers

Sources: [worker/format.js:12-63]()

## Enhanced Features

### Progressive Web App Support

The application includes service worker functionality for offline usage and improved performance in production environments.

### Clipboard Integration

Copy functionality is implemented using the clipboard.js library, providing reliable cross-browser clipboard access.

### External Integration

The "Unreadable" option (`nicify`) provides integration with external deobfuscation services, requiring the helper userscript for full functionality.

Sources: [_layouts/default.html:152-182]()

---

