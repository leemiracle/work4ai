<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 9 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/core/email_orchestrator.py](user_scanner/core/email_orchestrator.py)
- [user_scanner/core/helpers.py](user_scanner/core/helpers.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This page provides diagnostic guidance and solutions for common issues encountered when using user-scanner. It covers HTTP errors, rate limiting, regional restrictions, proxy failures, and platform-specific problems. For information about the Result status system and error propagation, see [Result Model and Status System](#3.3). For proxy configuration and management, see [Proxy Management](#6.1).

## Overview of Error Types

The user-scanner system can encounter errors at multiple stages: HTTP transport, response parsing, rate limiting, and platform-specific validation. All errors are captured in the `Result` object with a `Status.ERROR` value and a descriptive reason string.

### Error Classification Table

| Error Category | Common Causes | Status Code | Typical Reason String |
|---|---|---|---|
| **Rate Limiting** | Too many requests from same IP | 429 | "Rate limited" |
| **Regional Blocks** | Geographic restrictions | 403, timeout | "Connection timed out! maybe region blocks" |
| **CSRF Failures** | Missing/invalid tokens | 200 (unexpected) | "CSRF token not found", "Could not find authenticity token" |
| **Network Errors** | Connectivity issues | N/A | "Connection timed out", "Unexpected Exception" |
| **Platform Changes** | API modifications | 200 (unexpected) | "Unexpected response body, report it via GitHub issues" |
| **Input Validation** | Invalid username format | N/A | "Length must be 3-30 characters", "Username must start and end with a letter or number" |

**Sources:** [user_scanner/email_scan/social/mastodon.py:22-56](), [user_scanner/email_scan/social/instagram.py:52-60](), [user_scanner/email_scan/news/indiatimes.py:44-49]()

---

## Error Flow Architecture

This diagram shows how errors propagate from HTTP requests through the validation layer to the final Result object:

```mermaid
graph TD
    REQ["HTTP Request<br/>(httpx.AsyncClient)"]
    RESPONSE["Response Processing"]
    
    subgraph "Error Detection Points"
        HTTP_ERR["HTTP Errors<br/>429, 403, 500, etc."]
        TIMEOUT["Timeout Exceptions<br/>ConnectTimeout, ReadTimeout"]
        PARSE_ERR["Parse Failures<br/>JSON decode, CSRF missing"]
        LOGIC_ERR["Business Logic<br/>unexpected status/fields"]
    end
    
    subgraph "Result Generation"
        ERROR_RESULT["Result.error(reason)<br/>Status.ERROR"]
        ERROR_UPDATE["result.update(params)<br/>add site_name, category"]
        ERROR_SHOW["result.show()<br/>console output"]
    end
    
    REQ --> RESPONSE
    RESPONSE --> HTTP_ERR
    RESPONSE --> TIMEOUT
    RESPONSE --> PARSE_ERR
    RESPONSE --> LOGIC_ERR
    
    HTTP_ERR --> ERROR_RESULT
    TIMEOUT --> ERROR_RESULT
    PARSE_ERR --> ERROR_RESULT
    LOGIC_ERR --> ERROR_RESULT
    
    ERROR_RESULT --> ERROR_UPDATE
    ERROR_UPDATE --> ERROR_SHOW
```

**Sources:** [user_scanner/core/email_orchestrator.py:35-41](), [user_scanner/core/result.py]()

---

## Rate Limiting (429 Errors)

Rate limiting occurs when platforms detect too many requests from a single IP address. This is the most common error during bulk scanning operations.

### Symptoms

- Console output shows: `[!] Platform (target): Error - Rate limited`
- Multiple platforms return 429 status codes simultaneously
- Error messages include "Rate limited" or "use '-d' flag"

### Code Manifestation

```python
# Example from x.py
if response.status_code == 429:
    return Result.error("Rate limited wait for few minutes or use '-d' flag")
```

**Sources:** [user_scanner/email_scan/social/x.py:24-25](), [user_scanner/email_scan/social/mastodon.py:51-52]()

### Solutions

| Solution | Command | Effectiveness |
|---|---|---|
| **Add delays between targets** | `user-scanner -ef emails.txt -d 3` | High - prevents burst detection |
| **Use proxy rotation** | `user-scanner -u john -P proxies.txt` | Very High - distributes requests |
| **Validate proxies first** | `user-scanner -u john -P proxies.txt --validate-proxies` | Very High - ensures working proxies |
| **Reduce concurrency** | Modify `MAX_CONCURRENT_REQUESTS` in orchestrator | Medium - slows overall scanning |
| **Scan specific modules** | `user-scanner -e test@email.com -m github` | Medium - reduces total requests |

The `-d` flag adds delays between **targets** (different emails/usernames), while the semaphore in `_async_worker` controls concurrent **module** execution per target.

**Sources:** [user_scanner/core/email_orchestrator.py:11-12](), [user_scanner/__main__.py]()

---

## Regional Blocks and Timeouts

Some platforms implement geographic restrictions or are blocked by ISPs in certain regions. This manifests as 403 Forbidden errors or connection timeouts.

### Regional Block Detection Flowchart

```mermaid
graph LR
    REQUEST["Execute Request"]
    STATUS_CHECK{"Check Status"}
    TIMEOUT_CHECK{"Timeout?"}
    
    REQUEST --> STATUS_CHECK
    STATUS_CHECK -->|"403"| REGION_BLOCK["Regional Block<br/>Result.error('region blocks')"]
    STATUS_CHECK -->|"Timeout"| TIMEOUT_CHECK
    TIMEOUT_CHECK -->|"ConnectTimeout"| CONNECT_FAIL["Connection Failed<br/>Result.error('Connection timed out')"]
    TIMEOUT_CHECK -->|"ReadTimeout"| READ_FAIL["Server Slow<br/>Result.error('Server took too long')"]
    
    STATUS_CHECK -->|"200/404"| PROCESS["Process Response"]
```

**Sources:** [user_scanner/email_scan/news/indiatimes.py:44-47]()

### Platform-Specific Timeout Handling

Different modules implement different timeout strategies:

| Module | Timeout Value | Error Message | File Reference |
|---|---|---|---|
| `instagram.py` | 7.0s | "Connection timed out" | [user_scanner/email_scan/social/instagram.py:11]() |
| `indiatimes.py` | 5.0s | "Connection timed out! maybe region blocks" | [user_scanner/email_scan/news/indiatimes.py:26]() |
| `leetcode.py` | 10.0s | Generic exception message | [user_scanner/email_scan/dev/leetcode.py:35]() |

### Solutions

1. **Use VPN**: Connect to a region where the platform is accessible
2. **Proxy routing**: Use proxies from allowed regions
3. **Increase timeouts**: Modify timeout values in specific modules (requires code changes)
4. **Report persistent issues**: Open GitHub issue if platform consistently fails

**Example from README:**

> If a site is blocked in your region, use a VPN and select a region where you know the site is accessible.

**Sources:** [README.md:229-237]()

---

## CSRF Token Extraction Failures

Many platforms use CSRF tokens for form submission. Token extraction can fail due to IP flagging, page structure changes, or anti-bot detection.

### CSRF Token Flow

```mermaid
graph TD
    INITIAL["GET signup/password-reset page<br/>(httpx.AsyncClient.get)"]
    EXTRACT["Extract CSRF Token<br/>(re.search for csrf-token)"]
    TOKEN_CHECK{"Token Found?"}
    
    INITIAL --> EXTRACT
    EXTRACT --> TOKEN_CHECK
    
    TOKEN_CHECK -->|"Yes"| POST_REQ["POST with Token<br/>(client.post with payload)"]
    TOKEN_CHECK -->|"No"| ERROR1["Result.error<br/>'Could not find authenticity token'"]
    
    POST_REQ --> RESPONSE_CHECK{"Check Response"}
    RESPONSE_CHECK -->|"'already been taken'"| TAKEN["Result.taken"]
    RESPONSE_CHECK -->|"'blocked'"| ERROR2["Result.error<br/>'Your IP has been flagged'"]
    RESPONSE_CHECK -->|"200/302"| AVAILABLE["Result.available"]
```

**Sources:** [user_scanner/email_scan/social/mastodon.py:19-56](), [user_scanner/email_scan/social/instagram.py:14-22]()

### Instagram CSRF Handling

Instagram uses multiple CSRF extraction strategies as a fallback mechanism:

```python
# Primary: Cookie extraction
csrf = client.cookies.get("csrftoken")

# Fallback: Regex from page source
if not csrf:
    match = re.search(r'["\']csrf_token["\']\s*:\s*["\']([^"\']+)["\']', res.text)
    if match:
        csrf = match.group(1)

if not csrf:
    return Result.error("CSRF token not found (IP may be flagged)")
```

**Sources:** [user_scanner/email_scan/social/instagram.py:14-22]()

### Troubleshooting Steps

1. **IP flagging**: Error message "CSRF token not found (IP may be flagged)" indicates your IP is blocked
   - Solution: Use proxy with `-P` flag
2. **Page structure changed**: "Could not find authenticity token" may indicate site update
   - Solution: Report issue on GitHub
3. **Bot detection**: "Your IP has been flagged by mastodon" indicates anti-bot systems
   - Solution: Add delays with `-d` flag and use residential proxies

---

## Proxy-Related Issues

The proxy system in user-scanner has two main components: validation and rotation. Issues can occur at either stage.

### Proxy System Architecture

```mermaid
graph TB
    PROXY_FILE["proxies.txt<br/>(user input)"]
    
    subgraph "Validation Phase"
        VALIDATE["validate_proxies()<br/>helpers.py:102"]
        TEST["test_proxy()<br/>httpx.Client + google.com"]
        THREAD_POOL["ThreadPoolExecutor<br/>(max_workers=50)"]
    end
    
    subgraph "Usage Phase"
        PROXY_MGR["ProxyManager<br/>helpers.py:126"]
        GET_PROXY["get_next_proxy()<br/>(round-robin)"]
        LOCK["threading.Lock<br/>(thread-safe)"]
    end
    
    RESULT_FILE["validated_proxies.txt<br/>(working proxies)"]
    
    PROXY_FILE --> VALIDATE
    VALIDATE --> THREAD_POOL
    THREAD_POOL --> TEST
    TEST --> RESULT_FILE
    
    RESULT_FILE --> PROXY_MGR
    PROXY_MGR --> GET_PROXY
    GET_PROXY --> LOCK
```

**Sources:** [user_scanner/core/helpers.py:102-123](), [user_scanner/core/helpers.py:126-174]()

### Common Proxy Errors

| Error Message | Cause | Solution |
|---|---|---|
| "Proxy file not found: proxies.txt" | File doesn't exist | Verify file path, ensure file exists in current directory |
| "No valid proxies found in file" | Empty file or all commented | Check file contents, remove `#` comments |
| "Error loading proxies: ..." | File format issues | Ensure format: `protocol://ip:port` or `ip:port` |
| All proxies fail validation | Dead proxies or network issue | Test proxies manually, check internet connectivity |

### Proxy File Format

The `ProxyManager._load_proxies()` method supports multiple formats:

```python
# Supported formats in proxies.txt
http://proxy.example.com:8080
https://proxy.example.com:8080
socks5://proxy.example.com:1080
proxy.example.com:8080  # Automatically prefixed with http://

# Invalid (will be skipped)
# This is a comment
                         # Blank lines are ignored
```

**Sources:** [user_scanner/core/helpers.py:135-153]()

### Debugging Proxy Issues

1. **Enable verbose mode**: `user-scanner -v -u john -P proxies.txt`
2. **Validate before using**: `user-scanner -u john -P proxies.txt --validate-proxies`
3. **Check validated output**: Examine `validated_proxies.txt` for working proxies
4. **Test proxy manually**: Use `curl --proxy http://proxy:port https://www.google.com`

---

## Platform-Specific Errors

### Unexpected Response Errors

When platforms return successful HTTP status codes (200, 302) but with unexpected content:

```python
# Common pattern across modules
if status_val == "ok":
    return Result.taken(url=show_url)
elif status_val == "fail":
    return Result.available(url=show_url)

return Result.error("Unexpected response body, report it via GitHub issues")
```

This typically indicates:
- Platform API has changed
- New response fields added/removed
- Different error structure

**Action**: Report on GitHub with verbose output showing the URL being checked.

**Sources:** [user_scanner/email_scan/social/instagram.py:44-50](), [user_scanner/email_scan/social/x.py:28-35]()

### Input Validation Errors

Username validators implement format checks before making HTTP requests:

```python
# Example from mastodon.py
if not (3 <= len(user) <= 30):
    return Result.error("Length must be 3-30 characters")

if not re.match(r'^[a-zA-Z0-9_-]+$', user):
    return Result.error("Usernames can only contain letters, numbers, underscores and hyphens")

if not re.match(r'^[a-zA-Z0-9].*[a-zA-Z0-9]$', user):
    return Result.error("Username must start and end with a letter or number")
```

These errors occur **before** HTTP requests and indicate the target doesn't meet platform requirements.

**Sources:** [user_scanner/user_scan/social/mastodon.py:6-13]()

---

## Debugging Techniques

### Using Verbose Mode

The `-v` flag enables URL display for each check:

```bash
user-scanner -v -e john@example.com -m github
# Output shows:
# [✔] Github [https://github.com] (john@example.com): Registered
```

This helps identify:
- Which exact endpoint is being checked
- Which modules are failing consistently
- Whether URL construction is correct

**Sources:** [README.md:72-85]()

### Module Execution Flow

```mermaid
graph TD
    MAIN["__main__.py<br/>CLI entry point"]
    ORCH["email_orchestrator.py<br/>_run_batch()"]
    WORKER["_async_worker()<br/>orchestrator.py:15"]
    
    subgraph "Error Capture"
        HASATTR["hasattr(module, func_name)"]
        TRY_EXCEPT["try/except block"]
        RESULT_ERROR["Result.error()"]
    end
    
    VALIDATOR["validate_<platform>()<br/>(module function)"]
    RESULT_UPDATE["result.update(**params)"]
    RESULT_SHOW["result.show(show_url)"]
    
    MAIN --> ORCH
    ORCH --> WORKER
    WORKER --> HASATTR
    HASATTR -->|"Missing"| RESULT_ERROR
    HASATTR -->|"Found"| TRY_EXCEPT
    TRY_EXCEPT -->|"Exception"| RESULT_ERROR
    TRY_EXCEPT -->|"Success"| VALIDATOR
    
    VALIDATOR --> RESULT_UPDATE
    RESULT_UPDATE --> RESULT_SHOW
```

**Sources:** [user_scanner/core/email_orchestrator.py:15-41]()

### Checking Module Function Names

Each module must export `validate_<module_name>` function. Missing functions trigger:

```python
if not hasattr(module, func_name):
    return Result.error(f"Function {func_name} not found").update(**params).show(show_url=show_url)
```

To verify module structure:
1. Check file name matches function name: `github.py` → `validate_github()`
2. Ensure function is exported (no leading underscore at module level)
3. Verify function signature accepts target parameter

**Sources:** [user_scanner/core/email_orchestrator.py:28-31]()

### Result Object Inspection

When debugging programmatically (library mode), inspect Result fields:

```python
result = await engine.check(github, "test@gmail.com")

print(f"Status: {result.status}")        # Status.ERROR, Status.TAKEN, etc.
print(f"Reason: {result.get_reason()}")  # Error message
print(f"Site: {result.site_name}")       # Platform name
print(f"URL: {result.url}")              # Show URL
print(f"Category: {result.category}")    # Platform category
```

**Sources:** [README.md:119-141]()

---

## Auto-Update Issues

The auto-update system checks PyPI on startup and may encounter errors.

### Update System Error Cases

| Scenario | Behavior | Solution |
|---|---|---|
| PyPI unreachable | Silent failure, continues with local version | Check network connectivity |
| Version comparison fails | No update prompt shown | Verify `version.json` format |
| pip upgrade fails | Error displayed, program exits | Run `pip install --upgrade user-scanner` manually |
| Config file missing | Creates default `config.json` | Normal behavior, no action needed |

### Disabling Auto-Updates

Modify `config.json` in the user-scanner installation directory:

```json
{
  "auto_update_status": "disabled"
}
```

For detailed update system documentation, see [Auto-Update System](#6.2).

**Sources:** [user_scanner/utils/updater_logic.py]()

---

## Reporting Issues

When reporting errors on GitHub, include:

1. **Full command used**: `user-scanner -v -e test@example.com -m platform`
2. **Verbose output**: Run with `-v` flag to show URLs
3. **Error message**: Copy exact error text including reason
4. **Platform/module**: Specify which module failed
5. **Environment**: OS, Python version, user-scanner version
6. **Proxy usage**: Whether proxies were used

### Error Reproduction Template

```bash
# Version
user-scanner --version  # or check version.json

# Command that failed
user-scanner -v -e test@example.com -m github

# Expected behavior
[✔] Github (test@example.com): Registered

# Actual output
[!] Github (test@example.com): Error - Unexpected response body
```

**Sources:** [README.md:236-237]()

---

