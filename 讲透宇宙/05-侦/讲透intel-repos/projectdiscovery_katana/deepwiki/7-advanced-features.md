<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 7 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/engine/hybrid/crawl.go](pkg/engine/hybrid/crawl.go)
- [pkg/utils/formfields.go](pkg/utils/formfields.go)
- [pkg/utils/formfields_test.go](pkg/utils/formfields_test.go)
- [pkg/utils/formfill.go](pkg/utils/formfill.go)
- [pkg/utils/formfill_test.go](pkg/utils/formfill_test.go)
- [pkg/utils/jsluice.go](pkg/utils/jsluice.go)
- [pkg/utils/jsluice_test.go](pkg/utils/jsluice_test.go)

</details>



This page documents the advanced capabilities of Katana beyond basic web crawling. Here we cover features like headless browsing, form filling, JavaScript analysis, and other sophisticated functionality that makes Katana a powerful tool for comprehensive web discovery.

For basic information about Katana's architecture and core crawling engines, please see [Architecture](#2) and [Crawling Engines](#3).

## Headless Browsing

Katana's hybrid engine uses headless Chrome for JavaScript-heavy websites that require browser rendering. This enables Katana to crawl single-page applications (SPAs) and JavaScript-driven websites that standard HTTP crawlers cannot effectively process.

```mermaid
flowchart TD
    A["User Input: -u example.com --headless"] --> B["Runner"]
    B --> C["Hybrid Engine"]
    C --> D["rod.Browser (Chrome)"]
    D --> E["navigateRequest()"]
    E --> F["Process Page"]
    F --> G1["Extract Shadow DOM"]
    F --> G2["Wait for JS Execution"]
    F --> G3["Process XHR Requests"]
    F --> G4["Form Detection"]
    G1 --> H["Parse Results"]
    G2 --> H
    G3 --> H
    G4 --> H
    H --> I["Return Response"]
```

The hybrid engine uses headless Chrome to:
1. Execute JavaScript and render the page
2. Access shadow DOM content (often missed by standard crawlers)
3. Wait for page loads and network requests to complete
4. Capture XHR requests initiated by JavaScript
5. Extract content from dynamically generated elements

Sources: [pkg/engine/hybrid/crawl.go:28-245]()

## Automated Form Handling

Katana can detect forms in web pages and intelligently fill them with appropriate values. This enables deeper crawling of websites that require form submissions to access content.

```mermaid
flowchart TD
    A["HTML Page with Forms"] --> B["ParseFormFields()"]
    B --> C["Extract Forms"]
    C --> C1["Form Actions"]
    C --> C2["Form Methods"]
    C --> C3["Form Parameters"]
    
    D["Form Elements"] --> E["ConvertGoquerySelectionToFormField()"]
    E --> E1["FormInput"]
    E --> E2["FormSelect"]
    E --> E3["FormTextArea"]
    
    E1 --> F["FormInputFillSuggestions()"]
    E2 --> G["FormSelectFill()"]
    E3 --> H["FormTextAreaFill()"]
    
    F --> I["Generated Form Values"]
    G --> I
    H --> I
    
    I --> J["Submit Form"]
    J --> K["Crawl New Content"]
```

### Form Field Detection

The system extracts various types of form elements:
- Input fields (text, email, password, checkbox, radio, etc.)
- Select dropdowns
- Textareas

For each field, Katana determines the appropriate value based on:
- Field name
- Field type
- Existing values or constraints (min/max for numbers)
- Placeholder attributes

Sources: [pkg/utils/formfields.go:14-81]()

### Intelligent Form Filling

Katana provides intelligent suggestions for filling form fields:

| Field Type | Fill Strategy |
|------------|---------------|
| Email | Random email at example.org |
| Password | Default secure password |
| Checkbox/Radio | Use predefined value |
| Number/Range | Use value within min/max constraints |
| Color | Default color value |
| Select | Use selected option or first option |
| Textarea | Default placeholder text |

Default values can be customized through the form configuration settings.

Sources: [pkg/utils/formfill.go:65-193]()

## JavaScript Analysis

Katana includes advanced JavaScript analysis capabilities to extract hidden endpoints, API URLs, and other valuable information from JavaScript files.

```mermaid
flowchart TD
    A["JavaScript Files"] --> B["IsPathCommonJSLibraryFile()"]
    B -->|"Common Library (Skip)"| C["Skipped JS Libraries"]
    B -->|"Application JS"| D["ExtractJsluiceEndpoints()"]
    D --> E["jsluice.Analyzer"]
    E --> F["Extract URLs"]
    F --> G["URL Collection"]
    G --> H["Add to Crawler Queue"]
```

### JavaScript Endpoint Extraction

Katana uses the `jsluice` library to extract endpoints from JavaScript files. The extraction process:

1. Filters out common JavaScript libraries to reduce noise
2. Parses JavaScript code to identify URL patterns
3. Categorizes discovered URLs by type
4. Adds relevant URLs to the crawling queue

The system can detect various types of endpoints:
- API endpoints
- WebSocket URLs
- Asset paths
- Configuration URLs

Sources: [pkg/utils/jsluice.go:26-52]()

## XHR Request Capture

The hybrid engine can intercept and record XHR (XMLHttpRequest) calls made by JavaScript on a page. This is particularly valuable for discovering API endpoints that may not be directly visible in the HTML.

```mermaid
sequenceDiagram
    participant Browser as "Headless Browser"
    participant Router as "PageRouter (Hijack)"
    participant Handler as "FetchRequestPaused Handler"
    participant Processor as "Response Processor"
    participant Queue as "Crawler Queue"
    
    Browser->>Router: Start Navigation
    Router->>Router: SetPattern("*")
    Browser->>Router: Request Paused Event
    Router->>Handler: Process Request
    Handler->>Handler: Extract URL & Headers
    Handler->>Handler: Check if XHR
    Handler->>Processor: Process Response
    Processor->>Queue: Enqueue URLs
    Handler->>Router: Continue Request
```

When XHR extraction is enabled (`--xhr-extraction`), the hybrid engine:
1. Intercepts all network requests made during page navigation
2. Identifies XHR requests based on resource type
3. Extracts URL, method, headers, and body
4. Stores and processes these requests like other discovered URLs

This provides visibility into AJAX calls and API interactions that traditional crawlers miss.

Sources: [pkg/engine/hybrid/crawl.go:48-145]()

## Shadow DOM Access

Modern web applications often use Shadow DOM to encapsulate components. The hybrid engine can access this content by traversing the DOM completely, including Shadow DOM elements.

```mermaid
flowchart TD
    A["DOM Node"] --> B["traverseDOMNode()"]
    B --> C["Process Current Node"]
    B --> D["Process Template Content"]
    B --> E["Process Content Document"]
    B --> F["Process Children"]
    B --> G["Process Shadow Roots"]
    B --> H["Process Pseudo Elements"]
    C --> I["Extract URLs"]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J["Add to Crawler Queue"]
```

The Shadow DOM traversal:
1. Builds a pseudo-HTML representation of the complete DOM
2. Includes template content, content documents, and children
3. Processes Shadow DOM roots that are normally inaccessible
4. Handles pseudo-elements that may contain relevant content
5. Parses the constructed representation to extract URLs

This allows Katana to discover content that is hidden within component encapsulation.

Sources: [pkg/engine/hybrid/crawl.go:276-333]()

## Technology Detection

Katana can identify technologies used by websites through header and body analysis, which is useful for security assessments and understanding the technology stack.

When enabled, the crawler:
1. Analyzes HTTP headers for technology fingerprints
2. Examines HTML body content for framework signatures
3. Identifies JavaScript libraries and frameworks
4. Records detected technologies with crawled results

This information can be used to identify potential vulnerabilities or to focus testing on specific technologies.

Sources: [pkg/engine/hybrid/crawl.go:106-113]()

## Custom Headers and Browser Configuration

Katana's hybrid engine supports configuring the headless browser with custom headers, user agents, and other settings to mimic different clients or bypass security checks.

The system:
1. Sets custom headers for all requests
2. Configures user agent appropriately
3. Ensures headers are applied consistently across all requests
4. Properly handles browser configuration for accurate request representation

Sources: [pkg/engine/hybrid/crawl.go:247-274]()

## Integration with Output System

All data extracted through these advanced features is integrated with Katana's output system, allowing for consistent reporting regardless of the crawling method used.

Advanced features contribute the following to output:
- Discovered URLs from JavaScript analysis
- Form structures and parameters
- XHR request details
- Shadow DOM content
- Detected technologies

For information on how these outputs are formatted and processed, see [Output System](#6).

## Summary of Advanced Features

| Feature | Description | Configuration Flag |
|---------|-------------|-------------------|
| Headless Browsing | Uses Chrome to crawl JavaScript-heavy sites | `--headless` |
| Form Filling | Automatically fills and submits forms | `--form-extraction` |
| JavaScript Analysis | Extracts endpoints from JS files | Enabled by default |
| XHR Capture | Records AJAX requests made by the page | `--xhr-extraction` |
| Shadow DOM Access | Accesses encapsulated DOM content | Included with headless |
| Technology Detection | Identifies technologies used by sites | `--tech-detection` |

These advanced features work together to provide comprehensive web discovery capabilities, especially for modern web applications where traditional crawling approaches fall short.

---

