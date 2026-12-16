<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/nexfil · page 5 URL Testing Methods · fetched 2026-11-19 -->

# URL Testing Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/url_store.json](src/nexfil/url_store.json)

</details>



This page documents the various testing methods that Nexfil employs to determine if a username exists on different websites. These methods represent different techniques for checking profile existence across hundreds of websites, each with their own unique response patterns and authentication mechanisms.

For specific implementations of each method, see the individual testing method pages ([HTTP Method Testing](#5.1), [String Matching](#5.2), etc.).

## Overview of Testing Methods

Nexfil employs eight distinct testing methods to check for username existence across various platforms. Each method is specialized to handle different website behaviors and response patterns.

```mermaid
flowchart TD
    subgraph "URL Testing Methods"
        UserInput["Username Input"] --> URLTemplate["URL Template + Username"]
        URLTemplate --> TestMethod["Test Method Selection"]
        TestMethod --> |"Standard HTTP"| Method["Method Test"]
        TestMethod --> |"Response contains text"| String["String Match"]
        TestMethod --> |"Follows redirects"| Redirect["Redirect Analysis"]
        TestMethod --> |"Uses API endpoint"| API["API Request"]
        TestMethod --> |"Alternative URL"| Alt["Alt URL Test"]
        TestMethod --> |"JavaScript-heavy site"| Headless["Headless Browser"]
        TestMethod --> |"URL validation"| URL["URL Test"]
        TestMethod --> |"Subdomain check"| Sub["Subdomain Test"]
    end
    
    Method & String & Redirect & API & Alt & Headless & URL & Sub --> Response["Response Analysis"]
    Response --> |"Success"| Found["Profile Found"]
    Response --> |"Failure"| NotFound["Profile Not Found"]
```

Sources: [src/nexfil/cli.py:168-225](), [src/nexfil/url_store.json:1-1696]()

## How Test Methods are Selected

When Nexfil checks a username against a website, it uses the `url_store.json` file to determine which testing method to use. Each entry in this file contains:

1. A URL template with `{}` placeholder for the username
2. A test method identifier
3. Additional data needed for the test

```
{
    "url": "https://github.com/{}",
    "test": null,
    "data": null
}
```

When no test method (`null`) is specified, Nexfil defaults to a simple HTTP request and status code check. For more complex websites, specific test methods are defined along with supporting data.

Sources: [src/nexfil/url_store.json:1-1696](), [src/nexfil/cli.py:304-310]()

## Test Method Registration

Each website in the URL store has a specific test method registered according to how that site behaves when a profile exists or doesn't exist. The table below shows the distribution of test methods across the URL store:

| Test Method | Description | Example Website |
|-------------|-------------|----------------|
| `null` (default) | Basic HTTP request | GitHub, Reddit |
| `method` | HTTP method-based checks | Quora, VK |
| `string` | Response string matching | Medium, Steam |
| `redirect` | Redirect pattern analysis | GitLab, WordPress |
| `api` | API endpoint requests | Docker Hub, Trello |
| `alt` | Alternative URL checking | VirusTotal |
| `headless` | Headless browser automation | Facebook, Instagram |
| `url` | URL validation | Codechef |
| `subdomain` | Subdomain existence check | Booth.pm |

Sources: [src/nexfil/url_store.json:1-1696]()

## Testing Process Flow

The following diagram illustrates how URL testing methods are used in the overall system flow:

```mermaid
sequenceDiagram
    participant CLI as "CLI Interface"
    participant URLStore as "URL Store"
    participant Processor as "Query Processor"
    participant TestMethod as "Test Method"
    participant Internet as "Website"
    participant ResultCollector as "Result Collection"
    
    CLI->>URLStore: Load URL templates
    loop For each website
        CLI->>Processor: Process URL template with username
        Processor->>TestMethod: Select appropriate test method
        TestMethod->>Internet: Send request using selected method
        Internet-->>TestMethod: Return response
        TestMethod->>TestMethod: Analyze response
        TestMethod->>ResultCollector: Record result
    end
    ResultCollector->>CLI: Return found profiles
```

Sources: [src/nexfil/cli.py:168-225](), [src/nexfil/cli.py:256-311]()

## Implementation Details

### Method Selection Logic

The query function in `cli.py` acts as the dispatcher for different testing methods:

```python
# Simplified version of the dispatch logic
if test == 'method':
    await test_method(session, USE_PROXY, proxy_url, url)
elif test == 'string':
    await test_string(session, USE_PROXY, proxy_url, url, data)
elif test == 'redirect':
    await test_redirect(session, USE_PROXY, proxy_url, url)
...
```

Sources: [src/nexfil/cli.py:174-186]()

### URL Store Structure

The URL store is a JSON file containing an array of objects, each representing a website to check:

```json
[
    {
        "url": "https://website.com/{}",
        "test": "method_name",
        "data": "additional_data_or_object"
    },
    ...
]
```

Sources: [src/nexfil/url_store.json:1-10](), [MANIFEST.in:1-3]()

## Testing Method Relationship to Website Types

Different types of websites require different testing approaches:

| Website Type | Preferred Test Method | Reason |
|--------------|----------------------|--------|
| Static profile pages | Default/null | Simple HTTP status code is sufficient |
| JavaScript-heavy sites | Headless | Need browser rendering to detect profile existence |
| Single-page applications | String | Need to check rendered content for existence indicators |
| REST API services | API | Can directly query the API endpoint |
| Sites with dynamic URLs | Redirect | Need to analyze redirect patterns |
| Services using subdomains | Subdomain | Check if username-based subdomain exists |

Sources: [src/nexfil/url_store.json:1-1696]()

## Data Requirements by Testing Method

Each testing method requires different types of data to work properly:

```mermaid
flowchart TD
    TestMethod["Test Method"] --> Method["method"]
    TestMethod --> String["string"]
    TestMethod --> Redirect["redirect"]
    TestMethod --> API["api"]
    TestMethod --> Alt["alt"]
    TestMethod --> Headless["headless"]
    TestMethod --> URL["url"]
    TestMethod --> Sub["subdomain"]
    
    Method --- MethodData["No additional data"]
    String --- StringData["Error message to check for"]
    Redirect --- RedirectData["No additional data"]
    API --- APIData["API endpoint URL template"]
    Alt --- AltData["Alternative URL template"]
    Headless --- HeadlessData["XPath expressions for found/not found elements"]
    URL --- URLData["No additional data"]
    Sub --- SubData["No additional data"]
```

Sources: [src/nexfil/url_store.json:1-1696]()

## Common Testing Method Patterns

After analyzing the URL store, certain patterns emerge in how different websites are tested:

1. **Social media platforms**: Often use the default method or headless browser testing
2. **Developer platforms**: Frequently use the default method or API testing
3. **Forums/Community sites**: Commonly use string matching
4. **User-generated content sites**: Often use redirect or URL testing
5. **International websites**: May require specialized string matching for non-English error messages

Sources: [src/nexfil/url_store.json:1-1696]()

## Asynchronous Testing Implementation

Nexfil performs the testing operations asynchronously to maximize efficiency:

```mermaid
flowchart LR
    subgraph "Asynchronous Testing"
        URLList["URL List"] --> TaskCreation["Create Tasks"]
        TaskCreation --> |"Task 1"| Task1["Test Website 1"]
        TaskCreation --> |"Task 2"| Task2["Test Website 2"]
        TaskCreation --> |"Task 3"| Task3["Test Website 3"]
        TaskCreation --> |"Task n"| TaskN["Test Website n"]
        Task1 & Task2 & Task3 & TaskN --> Gather["Gather Results"]
    end
```

This allows Nexfil to test hundreds of websites concurrently, significantly reducing the total search time.

Sources: [src/nexfil/cli.py:256-311]()

## Error Handling

Each testing method includes error handling to ensure resilience:

1. **Timeout handling**: Adds URL to the timedout list
2. **Client errors**: Adds URL to the errors list
3. **WebDriver exceptions**: For headless browser tests

All exceptions are logged for troubleshooting.

Sources: [src/nexfil/cli.py:213-221]()

## Adding New Test Methods

To extend Nexfil with a new testing method:

1. Create a new test module with async test function
2. Import the module in cli.py
3. Add a new condition in the query function
4. Update url_store.json entries to use the new test method

For more information on specific test methods, see the individual method documentation pages linked at the beginning of this document.

Sources: [src/nexfil/cli.py:119-127]()

---

