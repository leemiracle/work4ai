<!-- source: DeepWiki mcp.deepwiki.com · repo ibnaleem/gosearch · page 3 Website Detection · fetched 2026-11-19 -->

# Website Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.json](data.json)
- [gosearch.go](gosearch.go)

</details>



## Purpose and Scope

The Website Detection system is a core component of GoSearch that identifies user profiles across various online platforms using a username. This system implements multiple detection strategies to determine whether a username exists on a specific website, handling the diverse ways that different platforms indicate a user's presence or absence.

This page documents how GoSearch detects user profiles across 200+ websites. For information about external service integrations like breach detection, see [External Service Integrations](#4).

Sources: [gosearch.go:65-76](), [gosearch.go:769-802]()

## Overview

GoSearch's website detection system uses a configuration-driven approach, where each website's detection method is defined in a standardized format. The system loads these configurations, performs HTTP requests in parallel, and applies different detection strategies based on the website's characteristics.

```mermaid
flowchart TD
    subgraph "Detection Process"
        username["Username Input"] --> dataLoad["Load Website Configurations"]
        dataLoad --> parallel["Parallel Processing"]
        parallel --> requests["Make HTTP Requests"]
        requests --> analysis["Response Analysis"]
        analysis --> results["Results Collection"]
    end

    subgraph "Detection Strategies"
        strategies["Detection Strategies"] --> errorCode["Status Code Check"]
        strategies --> errorMsg["Error Message Check"]
        strategies --> profilePresence["Profile Presence Check"]
        strategies --> responseURL["Response URL Check"]
    end

    analysis --> strategies
```

Sources: [gosearch.go:769-802](), [gosearch.go:117-153]()

## Website Configuration Structure

Website detection relies on a configuration-driven architecture defined in `data.json`. Each website entry specifies how to detect user profiles through several key properties.

### Website Structure

```mermaid
classDiagram
    class Website {
        name: string
        base_url: string
        url_probe: string (optional)
        follow_redirects: boolean
        errorType: string
        errorMsg: string (optional)
        errorCode: int (optional)
        response_url: string (optional)
        cookies: Cookie[] (optional)
    }
    
    class Cookie {
        name: string
        value: string
    }
    
    Website "1" --> "*" Cookie : contains
```

Sources: [gosearch.go:65-76](), [gosearch.go:82-85]()

### Configuration Example

Below is an example of a website configuration from `data.json`:

```
{
  "name": "Instagram",
  "base_url": "https://instagram.com/{}",
  "url_probe": "https://imginn.com/{}",
  "follow_redirects": true,
  "errorType": "errorMsg",
  "errorMsg": "<title>Page Not Found - imginn.com</title>"
}
```

Key configuration elements:

| Property | Description |
|----------|-------------|
| `name` | Human-readable website name |
| `base_url` | URL template with `{}` placeholder for username |
| `url_probe` | Alternative URL to check (optional) |
| `follow_redirects` | Whether to follow HTTP redirects |
| `errorType` | Detection strategy to use |
| `errorMsg` | Error message pattern for non-existent profiles |
| `errorCode` | Status code indicating non-existent profiles |
| `response_url` | Expected URL format for response validation |
| `cookies` | Cookies required for requests |

Sources: [data.json:1-25](), [gosearch.go:65-76]()

## Detection Strategies

GoSearch implements four distinct strategies to detect user profiles on websites, accommodating the diverse ways websites handle user profile verification.

```mermaid
flowchart TD
    input["Username Input"] --> search["Search Function"]
    search --> strategy["Detection Strategy Selection"]
    
    strategy --> EC["Error Code Strategy"]
    strategy --> EM["Error Message Strategy"]
    strategy --> PP["Profile Presence Strategy"]
    strategy --> RU["Response URL Strategy"]
    
    EC --> makeEC["MakeRequestWithErrorCode()"]
    EM --> makeEM["MakeRequestWithErrorMsg()"]
    PP --> makePP["MakeRequestWithProfilePresence()"]
    RU --> makeRU["MakeRequestWithResponseURL()"]
    
    makeEC --> result["Profile Existence Determination"]
    makeEM --> result
    makePP --> result
    makeRU --> result
```

Sources: [gosearch.go:769-802](), [gosearch.go:504-768]()

### Status Code Detection

This strategy checks if the HTTP status code of the response differs from an expected error code. It's used for websites that return specific status codes for non-existent profiles.

```mermaid
sequenceDiagram
    participant C as "GoSearch Client"
    participant W as "Website"
    
    C->>W: HTTP Request (username URL)
    W->>C: HTTP Response (status code)
    Note over C: Compare response code with expected error code
    alt Code does not match error code
        Note over C: Profile exists
    else Code matches error code
        Note over C: Profile does not exist
    end
```

Sources: [gosearch.go:576-633]()

### Error Message Detection

For websites that return a successful status code but include an error message in the body for non-existent profiles, this strategy checks the response content for specific error strings.

```mermaid
sequenceDiagram
    participant C as "GoSearch Client"
    participant W as "Website"
    
    C->>W: HTTP Request (username URL)
    W->>C: HTTP Response (body content)
    Note over C: Search body for error message
    alt Error message not found
        Note over C: Profile exists
    else Error message found
        Note over C: Profile does not exist
    end
```

Sources: [gosearch.go:635-699]()

### Profile Presence Detection

Some websites indicate a profile exists through the presence of specific content. This strategy looks for such indicators in the response body.

```mermaid
sequenceDiagram
    participant C as "GoSearch Client"
    participant W as "Website"
    
    C->>W: HTTP Request (username URL)
    W->>C: HTTP Response (body content)
    Note over C: Search body for profile indicator
    alt Indicator found
        Note over C: Profile exists
    else Indicator not found
        Note over C: Profile does not exist
    end
```

Sources: [gosearch.go:701-768]()

### Response URL Detection

Some websites always return a successful status code but redirect to different URLs for existing vs. non-existing profiles. This strategy checks the final response URL.

```mermaid
sequenceDiagram
    participant C as "GoSearch Client"
    participant W as "Website"
    
    C->>W: HTTP Request (username URL)
    W->>C: HTTP Response (with final URL)
    Note over C: Compare final URL with expected format
    alt URL matches expected format
        Note over C: Profile does not exist
    else URL does not match expected format
        Note over C: Profile exists
    end
```

Sources: [gosearch.go:504-573]()

## HTTP Request Handling

The website detection system makes HTTP requests with customizable settings based on each website's requirements.

### Request Configuration

```mermaid
flowchart LR
    req["HTTP Request"] --> ua["User Agent"]
    req --> redir["Redirect Handling"]
    req --> cook["Cookies"]
    req --> tls["TLS Config"]
    
    ua --> def["Default: Mozilla/5.0..."]
    ua --> cust["Custom (if specified)"]
    
    redir --> foll["Follow Redirects"]
    redir --> nofoll["Don't Follow Redirects"]
    
    cook --> none["No Cookies"]
    cook --> some["Website-specific Cookies"]
```

Sources: [gosearch.go:45-61](), [gosearch.go:504-768]()

### Common Request Components

Each detection strategy function implements similar HTTP request handling with these components:

1. **TLS Configuration**: Secure HTTPS connections with modern cipher suites
2. **Custom User-Agent**: Either default or website-specific
3. **Redirect Policy**: Based on website configuration
4. **Timeout Handling**: 120-second timeout for all requests
5. **Cookie Management**: Support for website-specific cookies
6. **Error Handling**: Comprehensive error handling for network issues

Sources: [gosearch.go:515-523](), [gosearch.go:577-585](), [gosearch.go:636-644](), [gosearch.go:706-714]()

## Parallel Processing

GoSearch processes websites concurrently using Go's goroutines to maximize efficiency when checking hundreds of websites.

```mermaid
sequenceDiagram
    participant M as "Main Function"
    participant S as "Search Function"
    participant WG as "WaitGroup"
    participant W1 as "Website 1 Worker"
    participant W2 as "Website 2 Worker"
    participant WN as "Website N Worker"
    
    M->>WG: Create WaitGroup
    M->>S: Call Search(data, username, waitgroup)
    S->>WG: Add(len(websites))
    
    par Concurrent Website Processing
        S->>W1: Launch goroutine for website 1
        S->>W2: Launch goroutine for website 2
        S->>WN: Launch goroutine for website N
    end
    
    W1->>WG: Done()
    W2->>WG: Done()
    WN->>WG: Done()
    
    M->>WG: Wait()
    Note over M: Process complete
```

Sources: [gosearch.go:769-802](), [gosearch.go:865-868]()

## Results Processing

When a profile is found, the results are:

1. Displayed in the console with color-coded output
2. Written to a text file named after the username
3. Counted in a thread-safe atomic counter

```mermaid
flowchart TD
    detection["Profile Detection"] -->|Profile Found| output["Output Processing"]
    
    output --> console["Console Output\n(Green Colored Text)"]
    output --> file["File Output\n(Username.txt)"]
    output --> counter["Atomic Counter\nIncrement"]
    
    detection -->|Profile Not Found| skip["Skip Output"]
```

Sources: [gosearch.go:569-572](), [gosearch.go:627-632](), [gosearch.go:693-698](), [gosearch.go:764-767](), [gosearch.go:155-167]()

## Integration with Main Workflow

The website detection system is integrated into GoSearch's main workflow, where it's launched as one of several parallel operations alongside other intelligence gathering functions.

```mermaid
flowchart TD
    main["main()"] --> args["Parse Arguments"]
    args --> data["Load Website Data"]
    data --> wg["Create WaitGroup"]
    
    wg --> par["Parallel Operations"]
    
    par --> wd["Website Detection\nSearch()"]
    par --> hr["HudsonRock Search"]
    par --> bd["BreachDirectory Search"]
    par --> pn["ProxyNova Search"]
    par --> ds["Domain Search"]
    
    wd --> wait["Wait for All Operations"]
    hr --> wait
    bd --> wait
    pn --> wait
    ds --> wait
    
    wait --> results["Display Final Results"]
```

Sources: [gosearch.go:809-909](), [gosearch.go:865-868]()

## Handling False Positives

The system includes an option to filter out potential false positives from websites with unknown or unreliable detection methods:

1. The `-no-false-positives` flag controls this behavior
2. Websites with `errorType: "unknown"` are treated as potential false positives
3. These are only displayed when false positive filtering is disabled

Sources: [gosearch.go:793-799](), [gosearch.go:814-817](), [gosearch.go:852-861]()

## Performance Considerations

The website detection system employs several techniques to optimize performance:

1. **Parallel Processing**: Goroutines for concurrent website checking
2. **Efficient JSON Parsing**: Using the high-performance `bytedance/sonic` JSON library
3. **Connection Reuse**: HTTP transport configured for connection pooling
4. **Timeout Handling**: Preventing hung requests with 120-second timeouts
5. **Memory Efficiency**: Reading response bodies only when needed for content analysis

Sources: [gosearch.go:18-20](), [gosearch.go:515-523](), [gosearch.go:865-868]()

---

