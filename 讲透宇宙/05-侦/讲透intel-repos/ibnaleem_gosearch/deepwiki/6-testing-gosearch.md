<!-- source: DeepWiki mcp.deepwiki.com · repo ibnaleem/gosearch · page 6 Testing GoSearch · fetched 2026-11-19 -->

# Testing GoSearch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/go.mod](tests/go.mod)
- [tests/test.go](tests/test.go)

</details>



This document provides a comprehensive overview of testing approaches and utilities available for GoSearch. It covers the test binary utility, various testing modes, and recommended workflows for validating website detection strategies. For information about development and contributing, see [Development and Contributing](#7).

## 1. Test Binary Overview

GoSearch includes a dedicated testing binary to help validate and develop website profile detection mechanisms. The test binary allows users to examine how different websites respond to profile requests, helping to determine the most effective detection strategy for each website.

```mermaid
flowchart TD
    subgraph "Testing Environment"
        TestBinary["Test Binary\n(tests/test.go)"]
    end

    subgraph "Website Response Analysis"
        TestBinary --> Mode0["Mode 0\nStatus Code"]
        TestBinary --> Mode1["Mode 1\nResponse Body"]
        TestBinary --> Mode2["Mode 2\nStatus Code\n(No Redirects)"]
        TestBinary --> Mode3["Mode 3\nResponse Body\n(No Redirects)"]
        TestBinary --> Mode4["Mode 4\nError Message\nDetection"]
    end

    subgraph "Output Types"
        Mode0 --> StatusOutput["Status Code Analysis"]
        Mode1 --> BodyOutput["Response Body Analysis\n(saved to response.txt)"]
        Mode2 --> NoRedirectStatusOutput["No-Redirect Status Analysis"]
        Mode3 --> NoRedirectBodyOutput["No-Redirect Body Analysis\n(saved to response.txt)"]
        Mode4 --> ErrorMsgOutput["Error Message Presence"]
    end

    TestBinary --> Count["Count\nWebsite Profile Count"]
```

Sources: [tests/test.go:289-354]()

## 2. Installation and Usage

### 2.1 Building the Test Binary

The test binary is located in the `tests` directory and can be built using standard Go build tools:

```bash
cd tests
go build -o test
```

Source: [tests/go.mod:1-14]()

### 2.2 Basic Usage

The test binary provides a command-line interface with multiple modes:

```bash
# Check number of supported websites
./test count

# Test a specific URL with a specific mode
./test https://example.com/username 0
```

If run without arguments, the binary will display usage information:

```mermaid
sequenceDiagram
    participant User
    participant TestBinary as "Test Binary"
    participant Website as "Target Website"
    
    User->>TestBinary: Run without arguments
    TestBinary->>User: Display help information
    
    User->>TestBinary: ./test count
    TestBinary->>User: Display number of supported websites
    
    User->>TestBinary: ./test URL MODE
    TestBinary->>Website: Make HTTP request
    Website->>TestBinary: Return response
    TestBinary->>User: Display formatted results
```

Sources: [tests/test.go:289-302](), [tests/test.go:303-316]()

## 3. Testing Modes

The test binary offers five testing modes, each designed to examine different aspects of website response behavior.

### 3.1 Mode 0: Status Code Testing

Tests how a website responds with HTTP status codes when a profile exists or doesn't exist. This mode follows all redirects.

```bash
./test https://example.com/username 0
```

This mode outputs:
- The HTTP status code
- The final URL after following any redirects

Sources: [tests/test.go:89-120]()

### 3.2 Mode 1: Response Body Testing

Examines the full response body from a website. This is useful for identifying error messages or profile indicators.

```bash
./test https://example.com/username 1
```

The response body is saved to `response.txt` for examination.

Sources: [tests/test.go:122-160]()

### 3.3 Mode 2: Status Code Testing (No Redirects)

Similar to Mode 0, but doesn't follow HTTP redirects. This is useful for websites that use redirects to indicate profile existence.

```bash
./test https://example.com/username 2
```

Sources: [tests/test.go:162-197]()

### 3.4 Mode 3: Response Body Testing (No Redirects)

Similar to Mode 1, but doesn't follow HTTP redirects. Saves the initial response body to `response.txt`.

```bash
./test https://example.com/username 3
```

Sources: [tests/test.go:199-241]()

### 3.5 Mode 4: Error Message Detection

Tests for the presence of specific error messages in the response body. This mode prompts for an error message to search for.

```bash
./test https://example.com/username 4
# Prompts for error message to check
```

This mode provides active feedback on whether the specified error message was found, which helps determine if a particular detection strategy would work.

Sources: [tests/test.go:243-287](), [tests/test.go:334-348]()

## 4. Relationship to Detection Strategies

GoSearch uses several detection strategies for determining profile existence. The test binary helps identify which strategy works best for each website.

```mermaid
flowchart TD
    TestBinary["Test Binary"] --> FindStrategy["Determine Effective\nDetection Strategy"]
    
    subgraph "Detection Strategies"
        StatusCode["Status Code\n(Mode 0/2)"]
        ErrorMsg["Error Message\n(Mode 1/3/4)"]
        ResponseURL["Response URL\n(All Modes)"]
        ProfileIndicator["Profile Presence\n(Mode 1/3)"]
    end
    
    FindStrategy --> StatusCode
    FindStrategy --> ErrorMsg
    FindStrategy --> ResponseURL
    FindStrategy --> ProfileIndicator
    
    subgraph "Website Configuration"
        StatusCode --> ConfigStatusCode["errorCode in data.json"]
        ErrorMsg --> ConfigErrorMsg["errorMsg in data.json"]
        ResponseURL --> ConfigResponseURL["response_url in data.json"]
        ProfileIndicator --> ConfigProfileIndicator["Profile indicators in response"]
    end
```

Sources: [tests/test.go:29-39]()

## 5. Testing Workflow

The recommended workflow for testing and validating website configurations is:

1. **Identify a target website** to test (e.g., https://example.com/username)
2. **Test with Mode 0/2** to check status code behavior
3. **Test with Mode 1/3** to examine response body content
4. **Use Mode 4** to validate specific error messages
5. **Update website configuration** in `data.json` based on findings

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Test as "Test Binary"
    participant Website as "Target Website"
    participant Config as "data.json Configuration"
    
    Dev->>Test: Run with Mode 0 (Status Code)
    Test->>Website: Request profile page
    Website->>Test: Return status code
    Test->>Dev: Display results
    
    Dev->>Test: Run with Mode 1 (Response Body)
    Test->>Website: Request profile page
    Website->>Test: Return response body
    Test->>Dev: Save to response.txt
    
    Dev->>Dev: Analyze response.txt for error patterns
    
    Dev->>Test: Run with Mode 4 (Error Message Detection)
    Test->>Dev: Prompt for error message
    Dev->>Test: Provide potential error message
    Test->>Website: Request profile page
    Website->>Test: Return response
    Test->>Dev: Confirm if error message is present
    
    Dev->>Config: Update website profile configuration
```

Sources: [tests/test.go:289-354]()

## 6. Website Count Utility

The test binary can also report the total number of websites supported by GoSearch using the `count` option:

```bash
./test count
```

This utility accesses the most recent version of `data.json` from the GitHub repository to ensure accurate information.

Sources: [tests/test.go:51-87](), [tests/test.go:303-316]()

## 7. Technical Implementation

The test binary makes HTTP requests using Go's `net/http` package with customized clients for different testing scenarios. All modes use a consistent User-Agent header to simulate browser requests.

### 7.1 HTTP Client Configuration

The test binary configures HTTP clients with:
- 85-second timeout
- TLS 1.2 minimum version
- Custom redirect handling based on testing mode
- Consistent User-Agent header

HTTP responses are processed differently depending on the selected mode.

| Mode | Follows Redirects | Examines Body | Saves Response | Checks for Errors |
|------|-------------------|---------------|----------------|-------------------|
| 0    | Yes               | No            | No             | No                |
| 1    | Yes               | Yes           | Yes            | No                |
| 2    | No                | No            | No             | No                |
| 3    | No                | Yes           | Yes            | No                |
| 4    | Yes               | Yes           | No             | Yes               |

Sources: [tests/test.go:93-118](), [tests/test.go:126-157](), [tests/test.go:166-196](), [tests/test.go:203-239](), [tests/test.go:248-285]()

### 7.2 Website Structure

The test binary uses a `Website` struct that mirrors the structure in the main GoSearch application:

```go
type Website struct {
    Name            string   `json:"name"`
    BaseURL         string   `json:"base_url"`
    URLProbe        string   `json:"url_probe,omitempty"`
    FollowRedirects bool     `json:"follow_redirects,omitempty"`
    UserAgent       string   `json:"user_agent,omitempty"`
    ErrorType       string   `json:"errorType"`
    ErrorMsg        string   `json:"errorMsg,omitempty"`
    ErrorCode       int      `json:"errorCode,omitempty"`
    ResponseURL     string   `json:"response_url,omitempty"`
    Cookies         []Cookie `json:"cookies,omitempty"`
}
```

This structure defines how website profile detection operates in GoSearch and can be tested using the test binary.

Sources: [tests/test.go:29-40]()

## Summary

The test binary provides a comprehensive toolkit for validating and developing website profile detection strategies for GoSearch. By using the different testing modes, developers can determine the most effective detection mechanism for each website and update the configuration accordingly. This approach ensures that GoSearch remains accurate and effective across its supported websites.

---

