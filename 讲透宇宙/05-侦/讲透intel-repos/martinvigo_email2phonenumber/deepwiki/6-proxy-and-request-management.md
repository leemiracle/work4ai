<!-- source: DeepWiki mcp.deepwiki.com · repo martinvigo/email2phonenumber · page 6 Proxy and Request Management · fetched 2026-11-19 -->

# Proxy and Request Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [email2phonenumber.py](email2phonenumber.py)

</details>



## Overview

This page documents the proxy and request management components of the email2phonenumber tool. These components are critical shared utilities that enable the tool to interact with external services while avoiding rate limiting and detection. The system includes mechanisms for proxy list management, user agent rotation, request handling, and caching of external data.

For information about the main functionality modules that use these components, see [Core Functionality](#4).

Sources: [email2phonenumber.py:39-42](), [email2phonenumber.py:952-966]()

## Architecture

The proxy and request management system serves as a foundation for all network interactions in the tool. It consists of four primary components:

```mermaid
flowchart TD
    A["Main Application"] --> B["Proxy Management"]
    A --> C["User Agent Rotation"]
    A --> D["Request Handling"]
    A --> E["Caching Mechanism"]

    B --> F["set_proxy_list()"]
    B --> G["Random Proxy Selection"]

    C --> H["userAgents List"]
    C --> I["random.choice()"]

    D --> J["requests.Session()"]
    D --> K["Error Handling"]

    E --> L["poolingCache Dictionary"]
    E --> M["cache_valid_block_numbers()"]
```

Sources: [email2phonenumber.py:27-42](), [email2phonenumber.py:952-966](), [email2phonenumber.py:891-949]()

## Proxy Management

### Configuration

The tool accepts a file containing a list of HTTPS proxies via the `-p` command-line argument. This is implemented consistently across all three main commands (scrape, generate, and bruteforce).

The proxy list is stored in a global variable:

```mermaid
classDiagram
    class "Global Variables" {
        proxyList = []
        verifyProxy = False
    }
```

Sources: [email2phonenumber.py:39-40](), [email2phonenumber.py:952-966]()

### Proxy Parsing and Loading

The `set_proxy_list()` function reads proxies from the specified file and formats them for use with the requests library. Each proxy is formatted as a dictionary with the protocol as the key and the address:port as the value.

```mermaid
flowchart TD
    A["set_proxy_list()"] --> B["Open proxy file"]
    B --> C["Split file by newlines"]
    C --> D["Format each proxy entry"]
    D --> E["Add to proxyList"]
    F["Command line parsing"] --> G{"Has -p flag?"}
    G -->|"Yes"| A
    G -->|"No"| H["Use direct connections"]
```

Sources: [email2phonenumber.py:952-966](), [email2phonenumber.py:1017-1019](), [email2phonenumber.py:1069-1070]()

### Proxy Usage

For each HTTP request, a proxy is randomly selected from the list (if one is provided):

```python
proxy = random.choice(proxyList) if proxyList else None
```

This randomization helps distribute requests across different IP addresses to avoid detection and rate limiting. The selected proxy is then passed to the request method:

```python
response = session.get(url, proxies=proxy, verify=verifyProxy)
```

Sources: [email2phonenumber.py:77-78](), [email2phonenumber.py:422-423](), [email2phonenumber.py:553-554]()

## User Agent Rotation

### User Agent Pool

The tool maintains a list of common browser user agent strings that are used to mimic legitimate browser traffic:

```mermaid
classDiagram
    class "userAgents" {
        Chrome
        Opera Mini
        Firefox
        Safari
        iPhone
        Internet Explorer
        Edge
        ...
    }
```

Sources: [email2phonenumber.py:27-37]()

### Random Selection

Similar to proxy selection, a user agent is randomly chosen for each request:

```python
user_agent = random.choice(userAgents)
```

This technique helps avoid detection by making each request appear to come from a different browser.

Sources: [email2phonenumber.py:76-77](), [email2phonenumber.py:422-423](), [email2phonenumber.py:552-553]()

## Request Handling

### Session Management

The tool uses the `requests.Session()` object to manage cookies and maintain state across multiple requests to the same service:

```mermaid
flowchart TD
    A["Service Function\n(e.g., scrape_last_pass)"] --> B["Create Session\nsession = requests.Session()"]
    B --> C["Initial Request\nsession.get()"]
    C --> D["Extract Tokens/Cookies"]
    D --> E["Follow-up Request\nsession.post()"]
    E --> F["Parse Response"]
```

Sessions are created for each service interaction rather than being maintained globally, which helps isolate each service's state and reduces the chance of cross-service issues.

Sources: [email2phonenumber.py:78-79](), [email2phonenumber.py:424-425](), [email2phonenumber.py:554-555]()

### Error Handling

The code implements several error handling mechanisms for HTTP responses:

1. **HTTP Status Codes**: Checks for 5xx server errors
2. **Error Messages**: Parses response text for known error patterns (e.g., "We're sorry", "maximum number of attempts")
3. **CAPTCHA Detection**: Identifies when a service has triggered CAPTCHA verification

```mermaid
flowchart TD
    A["Make HTTP Request"] --> B{"Status Code >= 500?"}
    B -->|"Yes"| C["Log Warning\nContinue to Next Number"]
    B -->|"No"| D{"Contains Error Message?"}
    D -->|"Yes"| E["Log Info\nContinue to Next Number"]
    D -->|"No"| F{"CAPTCHA Detected?"}
    F -->|"Yes"| G["Log Info\nContinue to Next Number"] 
    F -->|"No"| H["Process Response"]
```

Sources: [email2phonenumber.py:317-336](), [email2phonenumber.py:472-478]()

## Caching Mechanism

### Pooling Cache

To reduce bandwidth usage and improve performance, the tool implements a caching mechanism for data from the National Pooling website:

```mermaid
classDiagram
    class "poolingCache" {
        Dictionary of area codes
        Each area code maps to exchanges
        Each exchange maps to block numbers
    }
```

The `poolingCache` is structured as a nested dictionary:
- Top level: Area codes
- Second level: Exchanges
- Third level: Valid block numbers for that area code and exchange

Sources: [email2phonenumber.py:42](), [email2phonenumber.py:891-949]()

### Cache Population

The `cache_valid_block_numbers()` function retrieves data from the National Pooling website and populates the cache. It's called when looking up block numbers for a specific area code:

```mermaid
flowchart TD
    A["get_possible_phone_numbers()"] --> B{"Area code in poolingCache?"}
    B -->|"No"| C["cache_valid_block_numbers()"]
    C --> D["Request data from nationalpooling.com"]
    D --> E["Parse HTML response"]
    E --> F["Extract block numbers"]
    F --> G["Store in poolingCache"]
    B -->|"Yes"| H["Use cached data"]
```

Sources: [email2phonenumber.py:864-865](), [email2phonenumber.py:891-949]()

## Integration with Core Modules

The proxy and request management components are used by all three main modules of the tool (Scrape, Generate, and Bruteforce). The following diagram illustrates this integration:

```mermaid
flowchart LR
    A["Proxy & Request Management"] --> B["Scrape Module"]
    A --> C["Generate Module"]
    A --> D["Bruteforce Module"]

    subgraph "Proxy Components"
        E["set_proxy_list()"]
        F["proxyList"]
        G["verifyProxy"]
    end

    subgraph "Request Components"
        H["userAgents"]
        I["requests.Session()"]
        J["random.choice()"]
    end

    subgraph "Cache Components"
        K["poolingCache"]
        L["cache_valid_block_numbers()"]
    end

    E --> F
    H --> J
    J --> B
    J --> C
    J --> D
    F --> B
    F --> C 
    F --> D
    G --> B
    G --> C
    G --> D
    K --> C
    L --> K
```

Sources: [email2phonenumber.py:1017-1019](), [email2phonenumber.py:1027-1028](), [email2phonenumber.py:1069-1072]()

## Best Practices and Considerations

### Proxy Requirements

- Proxies must be HTTPS proxies in the format: `https://127.0.0.1:8080`
- A diverse set of proxies from different IP ranges provides better protection against detection
- Using proxies helps avoid IP bans when performing bruteforce attempts

### Performance Implications

- Each request incurs the overhead of establishing a connection through the proxy
- The random selection of proxies and user agents adds unpredictability to request timing
- The caching mechanism for National Pooling data significantly reduces the number of requests needed for the Generate function

### Security Considerations

- SSL verification is disabled by default (`verify=verifyProxy` where `verifyProxy = False`)
- This may present security risks but allows the use of proxies that use self-signed certificates
- User-provided proxy lists should be trusted sources to avoid potential security issues

Sources: [email2phonenumber.py:20](), [email2phonenumber.py:40-41](), [email2phonenumber.py:976-977](), [email2phonenumber.py:1000-1001]()

## Command-Line Interface

The proxy functionality is accessible through the `-p` flag in all three main commands:

| Command | Syntax | Description |
|---------|--------|-------------|
| scrape | `-p PROXYLIST` | A file with a list of HTTPS proxies to use |
| generate | `-p PROXYLIST` | A file with a list of HTTPS proxies to use |
| bruteforce | `-p PROXYLIST` | A file with a list of HTTPS proxies to use |

For more details on the command-line interface, see [Command-line Interface](#5).

Sources: [email2phonenumber.py:969-1005]()

---

