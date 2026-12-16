<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/nexfil · page 4 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/nexfil/__init__.py](src/nexfil/__init__.py)
- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/share.py](src/nexfil/share.py)

</details>



This document provides a comprehensive overview of the Nexfil system architecture, detailing how different components interact to find user profiles across multiple online platforms. For specific information about installation, see [Installation and Setup](#2), and for command-line usage, see [Command Line Interface](#3).

## Overview

Nexfil is designed as a modular, asynchronous application that efficiently processes username lookups across hundreds of websites. The architecture prioritizes concurrent execution, error handling, and extensibility through a plug-and-play approach to website testing methods.

```mermaid
graph TD
    User(["User"])-->|"inputs username/options"|CLI["cli.py (Main Interface)"]
    CLI-->|"loads"|URLStore[("url_store.json")]
    CLI-->|"initializes"|AsyncProcessor["Async Processing Engine"]
    
    subgraph "Core Processing"
        AsyncProcessor-->|"dispatches tasks for"|TestMethodRouter["Test Method Router"]
        TestMethodRouter-->|"routes to"|TestMethods["Testing Methods"]
        TestMethods-->|"reports to"|ResultCollector["Result Collector"]
    end
    
    subgraph "Testing Methods"
        TestMethods-->Method["method.py"]
        TestMethods-->String["string_case.py"]
        TestMethods-->Redirect["redirect.py"]
        TestMethods-->API["api.py"]
        TestMethods-->Alt["alt.py"]
        TestMethods-->Headless["headless.py"]
        TestMethods-->URL["url.py"]
        TestMethods-->Sub["sub.py"]
    end
    
    subgraph "Shared State & Output"
        Share["share.py"]
        ResultCollector-->|"updates"|Share
        ResultCollector-->|"writes to"|OutputFile[("Output File")]
        ResultCollector-->|"displays in"|Console["Console Output"]
    end
    
    TestMethods-->|"send requests"|Internet(("Internet"))
    Internet-->|"responses"|TestMethods
```

Sources: [src/nexfil/cli.py:112-129](), [src/nexfil/share.py:1-6]()

## Core Components

Nexfil is structured around several key components that work together to provide its functionality:

### 1. Command Line Interface (`cli.py`)

The CLI serves as the main entry point to the application. It:
- Parses command-line arguments using `argparse`
- Sets up configuration parameters (timeout, proxy settings)
- Initializes the core components
- Orchestrates the flow of execution
- Handles user interruptions and errors

### 2. Asynchronous Processing Engine

The core of Nexfil is its asynchronous processing engine, built on Python's `asyncio` and `aiohttp` libraries. This allows multiple websites to be checked concurrently, significantly improving performance.

### 3. Test Method Router

The system routes username checks to appropriate testing methods based on the URL template specifications. The router is implemented in the `query()` function in `cli.py`.

### 4. Testing Methods

A collection of specialized modules for different types of validation:
- `method.py`: Simple HTTP request tests
- `string_case.py`: Checks for specific strings in responses
- `redirect.py`: Analyzes URL redirects
- `api.py`: Handles API requests
- `alt.py`: Tests alternative URLs
- `headless.py`: Uses a headless browser for JavaScript-heavy sites
- `url.py`: URL validation tests
- `sub.py`: Subdomain checks

### 5. Shared State (`share.py`)

Maintains global state across the application, including:
- Lists of found profiles
- Timed-out requests
- Errors
- Request counters
- Log file paths

### 6. Result Collector

Gathers results from various testing methods and:
- Updates the shared state
- Prepares console output
- Writes results to output files

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/share.py:1-6]()

## Request Processing Flow

This diagram illustrates the sequence of operations from user input to results output:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "cli.py"
    participant Main as "main()"
    participant Query as "query()"
    participant TestMethods as "Test Methods"
    participant Internet as "Internet"
    participant Share as "share.py"
    
    User->>CLI: Run with username/options
    CLI->>CLI: Parse arguments
    CLI->>CLI: Load URL templates
    CLI->>Main: Call main() with username
    
    Main->>Main: Create aiohttp session
    Main->>Main: Initialize Chrome driver (if needed)
    
    loop For each URL template
        Main->>Query: Create query task
        Query->>TestMethods: Route to appropriate test method
        TestMethods->>Internet: Send request
        Internet-->>TestMethods: Return response
        TestMethods->>Share: Update status (found/timeout/error)
        Query->>Query: Update progress counter
    end
    
    Main->>CLI: Return control
    CLI->>CLI: Calculate statistics
    CLI->>CLI: Write results to file
    CLI->>User: Display results
```

Sources: [src/nexfil/cli.py:256-311](), [src/nexfil/cli.py:168-224]()

## Data Architecture

The data architecture of Nexfil is centered around the URL store and the processing of usernames through various test methods:

```mermaid
graph TD
    subgraph "Input Data"
        Username["Username Input"]
        URLStore[("url_store.json")]
        URLTemplate["URL Template Entry"]
    end
    
    subgraph "Processing"
        TestMethod["Test Method Selection"]
        Request["HTTP Request"]
        Response["HTTP Response"]
        Analysis["Response Analysis"]
    end
    
    subgraph "State Data (share.py)"
        FoundList["found[]"]
        TimeoutList["timedout[]"]
        ErrorList["errors[]"]
        Counter["COUNTER"]
    end
    
    subgraph "Output Data"
        ConsoleOutput["Console Output"]
        FileOutput["Results File"]
        LogOutput["Exception Log"]
    end
    
    Username-->Request
    URLStore-->|"contains"|URLTemplate
    URLTemplate-->|"specifies"|TestMethod
    TestMethod-->Request
    Request-->|"generates"|Response
    Response-->Analysis
    Analysis-->|"updates"|FoundList
    Analysis-->|"updates"|TimeoutList
    Analysis-->|"updates"|ErrorList
    Analysis-->|"increments"|Counter
    
    FoundList & TimeoutList & ErrorList & Counter-->ConsoleOutput
    FoundList & TimeoutList & ErrorList-->FileOutput
    ErrorList-->LogOutput
```

Sources: [src/nexfil/cli.py:227-253](), [src/nexfil/share.py:1-6]()

## URL Store Structure

The URL store is a critical component that defines how Nexfil tests each website. It's a JSON file containing templates for hundreds of websites with their specific testing methods.

Each entry in the URL store follows this structure:

| Field | Description |
|-------|-------------|
| `url` | Template URL with `{}` placeholder for username |
| `test` | Test method to use (`method`, `string`, `redirect`, `api`, `alt`, `headless`, `url`, `subdomain`) |
| `data` | Additional data for the test method (e.g., string to match, API payload) |

The URL store is loaded at startup and each entry is processed as an asynchronous task.

Sources: [src/nexfil/cli.py:317-323]()

## Asynchronous Processing Model

Nexfil uses Python's asyncio framework to process multiple requests concurrently, which is crucial for checking hundreds of websites efficiently.

```mermaid
graph TD
    subgraph "Main Function"
        Main["main()"]
        TaskCreation["Create Tasks"]
        TaskGathering["Gather Tasks"]
    end
    
    subgraph "Query Tasks"
        Query1["query() Task 1"]
        Query2["query() Task 2"]
        QueryN["query() Task N..."]
    end
    
    subgraph "HTTP Tasks"
        HTTP1["HTTP Request 1"]
        HTTP2["HTTP Request 2"]
        HTTPN["HTTP Request N..."]
    end
    
    Main-->TaskCreation
    TaskCreation-->Query1 & Query2 & QueryN
    Query1-->HTTP1
    Query2-->HTTP2
    QueryN-->HTTPN
    HTTP1 & HTTP2 & HTTPN-->TaskGathering
    TaskGathering-->Main
```

The main components of the asynchronous model are:

1. **Task Creation**: The `main()` function creates a task for each URL template
2. **Asynchronous Session**: A single `aiohttp.ClientSession` is used for all HTTP requests
3. **Task Processing**: Each task is processed through the `query()` function
4. **Task Gathering**: All tasks are gathered and awaited using `asyncio.gather()`
5. **Progress Tracking**: A counter is incremented as each task completes

Sources: [src/nexfil/cli.py:256-311]()

## Error Handling and Recovery

Nexfil implements a robust error handling system to manage exceptions during the username lookup process:

```mermaid
graph TD
    subgraph "Request Processing"
        Query["query()"]
        Request["HTTP Request"]
        Response["Response Processing"]
    end
    
    subgraph "Error Handling"
        TimeoutHandler["Timeout Handler"]
        ClientErrorHandler["Client Error Handler"]
        WebDriverHandler["WebDriver Error Handler"]
    end
    
    subgraph "Recovery Actions"
        LogError["Log Error"]
        UpdateList["Update Error List"]
        Continue["Continue Processing"]
    end
    
    Query-->Request
    Request-->|"success"|Response
    Request-->|"timeout"|TimeoutHandler
    Request-->|"client error"|ClientErrorHandler
    Request-->|"webdriver error"|WebDriverHandler
    
    TimeoutHandler-->LogError
    ClientErrorHandler-->LogError
    WebDriverHandler-->LogError
    
    LogError-->UpdateList
    UpdateList-->Continue
    Continue-->|"next request"|Query
```

Key error handling features:

1. **Exception Catching**: All HTTP requests are wrapped in try-except blocks
2. **Timeout Management**: Configurable timeout settings to prevent hanging
3. **Error Logging**: Exceptions are written to a log file
4. **Graceful Degradation**: The system continues processing other URLs when one fails
5. **Interrupt Handling**: Clean shutdown on keyboard interrupts

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/cli.py:368-374]()

## Proxy Configuration

Nexfil supports proxy configuration for all HTTP requests, allowing users to route traffic through specified proxies:

```mermaid
graph TD
    subgraph "Proxy Configuration"
        CLI["CLI Arguments"]
        ProxyMode["Proxy Mode (single/file)"]
        ProxyProtocol["Protocol (http/https)"]
        ProxyHost["Hostname"]
        ProxyPort["Port"]
    end
    
    subgraph "Proxy Integration"
        Session["aiohttp.ClientSession"]
        ChromeDriver["undetected_chromedriver"]
        RequestOptions["Request Options"]
    end
    
    CLI-->ProxyMode & ProxyProtocol & ProxyHost & ProxyPort
    ProxyMode & ProxyProtocol & ProxyHost & ProxyPort-->|"configure"|Session
    ProxyMode & ProxyProtocol & ProxyHost & ProxyPort-->|"configure"|ChromeDriver
    ProxyMode & ProxyProtocol & ProxyHost & ProxyPort-->|"configure"|RequestOptions
```

Proxy settings are configurable through command-line arguments and affect all HTTP requests made by the application.

Sources: [src/nexfil/cli.py:42-45](), [src/nexfil/cli.py:168-173](), [src/nexfil/cli.py:264-276]()

## Dependencies and Required Modules

Nexfil relies on several external modules to provide its functionality:

| Module | Purpose | Usage |
|--------|---------|-------|
| `aiohttp` | Asynchronous HTTP client | Making HTTP requests |
| `asyncio` | Asynchronous programming | Task scheduling and execution |
| `undetected_chromedriver` | Browser automation | Testing JavaScript-heavy sites |
| `tldextract` | Domain parsing | Working with URLs |
| `requests` | Standard HTTP client | Used for updates and utility functions |
| `packaging` | Version parsing | Update checking |

These dependencies are specified in the project configuration and are required for full functionality.

Sources: [pyproject.toml:22-28](), [src/nexfil/cli.py:112-129]()

## Cross-Platform Compatibility

Nexfil is designed to work across different operating systems with specific adaptations:

```mermaid
graph TD
    subgraph "Platform Detection"
        Platform["sys.platform check"]
        Windows["Windows"]
        Unix["Unix/Linux/MacOS"]
    end
    
    subgraph "Platform-Specific Logic"
        EventLoop["Event Loop Policy"]
        HomeDir["Home Directory"]
        PathStructure["Path Structure"]
    end
    
    Platform-->|"is win32"|Windows
    Platform-->|"is not win32"|Unix
    
    Windows-->|"set"|EventLoop
    Windows-->|"use"|HomeDir
    Unix-->|"use default"|EventLoop
    Unix-->|"use $HOME"|HomeDir
    
    HomeDir-->PathStructure
```

Key platform-specific adaptations:
1. **Event Loop Policy**: Windows uses `WindowsSelectorEventLoopPolicy`
2. **Home Directory**: Determined differently for Windows vs Unix systems
3. **File Paths**: Constructed based on platform conventions

Sources: [src/nexfil/cli.py:131-138]()

This system architecture enables Nexfil to efficiently search for profiles across hundreds of websites while providing users with customizable options and robust error handling.

---

