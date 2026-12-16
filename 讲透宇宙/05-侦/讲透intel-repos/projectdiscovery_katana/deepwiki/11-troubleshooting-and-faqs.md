<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 11 Troubleshooting and FAQs · fetched 2026-11-19 -->

# Troubleshooting and FAQs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [README.md](README.md)
- [internal/runner/banner.go](internal/runner/banner.go)
- [internal/runner/options.go](internal/runner/options.go)

</details>



This page provides solutions to common issues encountered when using Katana and answers frequently asked questions. For information about Katana's architecture and components, see [Architecture](#2), and for details on using Katana as a library, see [Using Katana as a Library](#10).

## Common Installation Issues

### CGO_ENABLED Not Set During Installation

**Issue:** Installation fails with errors related to CGO.

**Solution:** Ensure CGO is enabled during installation:

```bash
CGO_ENABLED=1 go install github.com/projectdiscovery/katana/cmd/katana@latest
```

**Explanation:** Katana requires CGO for certain functionality, particularly for the headless browser capabilities.

Sources: [README.md:43-47]()

### Chrome Installation for Headless Mode

**Issue:** Headless mode fails to work with errors about Chrome not being found.

**Solution:** Install Chrome or specify the path to your Chrome installation:

```bash
# For Ubuntu
sudo apt update
sudo sh -c 'echo "deb http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list'
sudo apt update 
sudo apt install google-chrome-stable

# Use with system Chrome
katana -u https://example.com -headless -system-chrome
```

**Explanation:** Headless mode requires a Chrome browser installation. You can use the system Chrome with `-system-chrome` or specify a custom path with `-system-chrome-path`.

Sources: [README.md:75-89](), [README.md:148-156]()

## Crawling Issues

### Katana Not Finding Any URLs

**Issue:** Katana runs but doesn't discover any URLs.

**Solution:** Check the following:

1. Ensure your target URL is accessible:
   ```bash
   curl -I https://yourtarget.com
   ```

2. Try increasing the crawl depth:
   ```bash
   katana -u https://example.com -d 5
   ```

3. Ensure you're not using overly restrictive scope settings:
   ```bash
   # Try disabling scope limits
   katana -u https://example.com -no-scope
   ```

**Explanation:** By default, Katana crawls to a depth of 3 and limits scope to the root domain. These restrictions might prevent URL discovery in some cases.

Sources: [README.md:458-464]()

### Headless Mode Not Working

**Issue:** Headless mode fails with permission or sandbox errors.

**Solution:** Use the no-sandbox option:

```bash
katana -u https://example.com -headless -no-sandbox
```

**Explanation:** When running as root or in containerized environments, Chrome may require the no-sandbox option.

Sources: [README.md:326-334]()

### Rate Limiting or IP Blocking

**Issue:** Target website blocks crawling with 429 (Too Many Requests) or 403 (Forbidden) responses.

**Solution:** Use rate limiting options to slow down the crawl:

```bash
# Limit to 10 requests per second
katana -u https://example.com -rate-limit 10

# Add delay between requests
katana -u https://example.com -delay 2

# Reduce concurrency
katana -u https://example.com -concurrency 5
```

**Explanation:** Aggressive crawling can trigger rate limiting or blocking mechanisms on target websites.

Sources: [README.md:784-841]()

## Output and Filtering Issues

### Too Many Irrelevant Results

**Issue:** Katana returns too many unwanted URLs.

**Solution:** Use filtering options:

```bash
# Filter out specific file types
katana -u https://example.com -extension-filter png,jpg,css

# Only include specific file types
katana -u https://example.com -extension-match js,php,aspx

# Use regex filtering
katana -u https://example.com -filter-regex ".*\\.css$"
```

**Explanation:** Katana provides multiple filtering mechanisms to refine output to only the URLs you're interested in.

Sources: [README.md:708-742]()

### JSON Output Format Issues

**Issue:** JSON output contains more information than needed or is difficult to parse.

**Solution:** Use jq to filter the JSON output or use field options:

```bash
# Output only specific fields
katana -u https://example.com -jsonl | jq '.response.url'

# Use field option for simpler output
katana -u https://example.com -field path
```

**Explanation:** Katana's JSON output contains detailed information about requests and responses, which may be more than needed for some workflows.

Sources: [README.md:846-897]()

## Configuration Issues

### Incorrect Form Configuration

**Issue:** Automatic form filling doesn't work as expected.

**Solution:** Modify the form configuration file:

```bash
# Edit the default form configuration
vi ~/.config/katana/form-config.yaml

# Or specify a custom form configuration
katana -u https://example.com -automatic-form-fill -form-config custom-form-config.yaml
```

**Explanation:** Katana uses a YAML configuration file to define how forms should be automatically filled. If the default values don't work, you may need to customize them.

Sources: [internal/runner/options.go:69-138]()

### Incompatible Options

**Issue:** Katana reports errors about incompatible options.

**Solution:** Check for common incompatibility issues:

1. Automatic form filling is disabled in headless mode:
   ```bash
   # This won't work
   katana -u https://example.com -headless -automatic-form-fill
   ```

2. Headless-specific options require headless mode:
   ```bash
   # This won't work
   katana -u https://example.com -system-chrome
   
   # This will work
   katana -u https://example.com -headless -system-chrome
   ```

**Explanation:** Some options are incompatible with each other, and Katana will validate these relationships during startup.

Sources: [internal/runner/options.go:19-67]()

## Frequently Asked Questions

### General Questions

#### What is the difference between standard and headless mode?

**Standard mode** uses Go's HTTP library to make requests, which is faster but doesn't execute JavaScript or render the DOM. **Headless mode** uses a Chrome browser to render pages and execute JavaScript, providing better coverage for JavaScript-heavy sites but at the cost of speed.

```mermaid
flowchart TD
    A["URL Input"] --> B{"Mode Selection"}
    B -->|"Standard Mode"| C["Direct HTTP Requests"]
    B -->|"Headless Mode"| D["Chrome Browser"]
    C --> E["Parse HTML Response"]
    D --> F["Render Page with JavaScript"]
    F --> G["Extract URLs from Rendered DOM"]
    E --> H["Discovered URLs"]
    G --> H
```

**When to use standard mode:**
- For static websites or basic crawling
- When performance is a priority
- When you don't need JavaScript execution

**When to use headless mode:**
- For JavaScript-heavy applications
- When you need to interact with the page
- When you need to extract URLs from JavaScript execution

Sources: [README.md:294-305]()

#### How does scope control work in Katana?

Katana provides multiple layers of scope control:

```mermaid
flowchart TD
    A["URL Discovery"] --> B{"Scope Checks"}
    B -->|"Field Scope"| C{"Domain Check"}
    C -->|"rdn (default)"| D["*.example.com"]
    C -->|"fqdn"| E["Only exact subdomain"]
    C -->|"dn"| F["Any domain with keyword"]
    
    B -->|"Custom Scope"| G{"Regex Match"}
    G -->|"Crawl Scope"| H["Match URLs to crawl"]
    G -->|"Crawl Out Scope"| I["Exclude URLs from crawl"]
    
    B -->|"No Scope (-ns)"| J["Crawl everything"]
    
    D --> K["URL Processing"]
    E --> K
    F --> K
    H --> K
    I --> K
    J --> K
```

By default, Katana limits crawling to the root domain and its subdomains (`-fs rdn`). You can:
- Use `-no-scope` to disable all scope limits
- Use `-field-scope` with `dn`, `rdn`, or `fqdn` for predefined scopes
- Use `-crawl-scope` and `-crawl-out-scope` for custom regex-based scopes
- Use `-display-out-scope` to show discovered out-of-scope URLs without crawling them

Sources: [README.md:356-451]()

#### How can I limit the crawling to prevent it from running too long?

Katana provides multiple ways to limit crawling:

1. **Depth limitation** (default: 3): 
   ```bash
   katana -u https://example.com -depth 5
   ```

2. **Duration limitation**:
   ```bash
   katana -u https://example.com -crawl-duration 2m
   ```

3. **Rate limitation**:
   ```bash
   katana -u https://example.com -rate-limit 50
   ```

These can be combined to create appropriate boundaries for your crawling needs.

Sources: [README.md:458-464](), [README.md:476-483](), [README.md:813-820]()

### Technical Questions

#### How does Katana handle JavaScript files and AJAX requests?

By default, Katana doesn't crawl JavaScript files. To enable JavaScript crawling:

```bash
katana -u https://example.com -js-crawl
```

In headless mode, Katana can also capture XHR requests:

```bash
katana -u https://example.com -headless -xhr-extraction
```

The JavaScript crawling works as follows:

```mermaid
flowchart TD
    A["JavaScript File"] --> B["Parse JavaScript"]
    B --> C{"JS Crawling Enabled?"}
    C -->|"Yes"| D["Extract URLs/Endpoints"]
    C -->|"No"| E["Skip JavaScript Analysis"]
    D --> F["Add to Crawl Queue"]
    
    G["Headless Browser"] --> H["Execute JavaScript"]
    H --> I["Monitor XHR Requests"]
    I --> J{"XHR Extraction Enabled?"}
    J -->|"Yes"| K["Capture XHR Endpoints"]
    J -->|"No"| L["Ignore XHR"]
    K --> F
```

Sources: [README.md:467-475](), [README.md:157-158]()

#### Can I use Katana with authenticated sessions?

Yes, you can use Katana with authenticated sessions in several ways:

1. **Using cookies/headers**:
   ```bash
   katana -u https://example.com -H "Cookie: session=1234567890"
   ```

2. **Using a cookie file**:
   ```bash
   katana -u https://example.com -H cookie.txt
   ```

3. **Using an active browser session**:
   ```bash
   # Start Chrome with remote debugging
   chrome --remote-debugging-port=9222
   
   # Connect Katana to the browser
   katana -u https://example.com -headless -chrome-ws-url ws://127.0.0.1:9222/... -no-incognito
   ```

Sources: [README.md:504-533](), [README.md:561-593]()

#### How can I filter the output to only get the information I need?

Katana provides extensive filtering capabilities:

1. **Field extraction**:
   ```bash
   # Only show paths
   katana -u https://example.com -field path
   
   # Only show JavaScript files
   katana -u https://example.com -field file -extension-match js
   ```

2. **Custom field extraction**:
   ```bash
   # Extract emails
   katana -u https://example.com -field email
   ```

3. **Advanced filtering with DSL**:
   ```bash
   # Only show 200 responses
   katana -u https://example.com -match-condition 'status_code == 200'
   ```

Sources: [README.md:596-683](), [README.md:743-762]()

## Diagnostic and Debugging

### Using Health Check

**Issue:** You're unsure if Katana is configured correctly.

**Solution:** Run the health check to diagnose configuration issues:

```bash
katana -health-check
```

**Explanation:** The health check verifies that your environment is properly configured for Katana.

### Enabling Verbose Output

**Issue:** You need more information about what Katana is doing.

**Solution:** Use the verbose or debug flags:

```bash
# Verbose output
katana -u https://example.com -verbose

# Debug output
katana -u https://example.com -debug
```

**Explanation:** Verbose mode provides additional information about the crawling process, while debug mode offers extensive details useful for troubleshooting.

### Capturing Error Logs

**Issue:** You need to capture error logs for debugging or reporting issues.

**Solution:** Use the error log option:

```bash
katana -u https://example.com -error-log errors.txt
```

**Explanation:** This redirects error messages to a file for later analysis.

Sources: [README.md:143-146]()

## Common Error Messages and Solutions

### "Either max-depth or crawl-duration must be specified"

**Issue:** Katana reports that max-depth or crawl-duration must be specified.

**Solution:** Provide either a depth limit or a duration limit:

```bash
# Set depth limit (default is 3)
katana -u https://example.com -depth 3

# Or set duration limit
katana -u https://example.com -crawl-duration 5m
```

**Explanation:** Katana requires boundaries for crawling to prevent infinite crawling.

Sources: [internal/runner/options.go:20-23]()

### "No inputs specified for crawler"

**Issue:** Katana reports that no inputs were specified.

**Solution:** Provide URL input:

```bash
# Direct URL
katana -u https://example.com

# URL list
katana -list urls.txt

# Stdin
echo https://example.com | katana
```

**Explanation:** You must provide at least one URL to crawl.

Sources: [internal/runner/options.go:24-26]()

### "Headless mode is required if -ho, -nos or -scp are set"

**Issue:** You used headless-specific options without enabling headless mode.

**Solution:** Enable headless mode:

```bash
katana -u https://example.com -headless -system-chrome
```

**Explanation:** Some options only work with headless mode and will cause an error if used without it.

Sources: [internal/runner/options.go:35-37]()

### "Specified system chrome binary does not exist"

**Issue:** The Chrome path specified with `-system-chrome-path` doesn't exist.

**Solution:** Provide the correct path to the Chrome executable:

```bash
# For Linux
katana -u https://example.com -headless -system-chrome-path /usr/bin/google-chrome

# For macOS
katana -u https://example.com -headless -system-chrome-path /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome

# For Windows
katana -u https://example.com -headless -system-chrome-path "C:\Program Files\Google\Chrome\Application\chrome.exe"
```

**Explanation:** When specifying a custom Chrome path, ensure the file exists at that location.

Sources: [internal/runner/options.go:38-42]()

## Katana Configuration Flow

The following diagram illustrates how configuration options are validated and processed in Katana:

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Parse Options"]
    B --> C["Validate Options"]
    C -->|"Valid"| D["Initialize Components"]
    C -->|"Invalid"| E["Error Message"]
    
    D --> F["Create Crawler Options"]
    F --> G["Select Engine"]
    G -->|"Standard"| H["Standard Engine"]
    G -->|"Headless"| I["Hybrid Engine"]
    
    H --> J["Execute Crawling"]
    I --> J
    
    J --> K["Process Results"]
    K --> L["Output Results"]
    
    M["Configuration Files"] --> B
    N["Form Config"] --> D
    O["Field Config"] --> D
```

Sources: [internal/runner/options.go:19-67]()