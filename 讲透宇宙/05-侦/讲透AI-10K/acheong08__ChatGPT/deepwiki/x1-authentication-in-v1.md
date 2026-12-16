<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · extra page Authentication in V1 · fetched 2026-11-19 -->

# Authentication in V1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json.example](config.json.example)
- [docs/README_sp.md](docs/README_sp.md)
- [docs/wiki/Recipient.md](docs/wiki/Recipient.md)
- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)

</details>



This document explains the authentication mechanisms in the V1 API of the revChatGPT library. It covers supported authentication methods, token management, caching, and handling of CAPTCHA challenges. For information about the official API authentication, see [V3 API (Official API Wrapper)](#3.2).

## Supported Authentication Methods

The V1 API supports two primary authentication methods:

1. **Access Token** - Directly providing an OpenAI access token
2. **Email and Password** - Using OpenAI account credentials

The authentication logic is implemented in the `__check_credentials()` method of the Chatbot class:

```mermaid
flowchart TD
    A["Initialize Chatbot"] --> B{"Check credentials"}
    B -->|"access_token exists"| C["Set access token"]
    B -->|"No access_token"| D{"Email and password exist?"}
    D -->|Yes| E["Login with credentials"]
    D -->|No| F["Raise AuthenticationError"]
    E --> G["Get access token"]
    G --> C
    C --> H["Continue initialization"]
```

Sources: [src/revChatGPT/V1.py:350-372]()

## Using Access Token Authentication

The access token method is the most reliable authentication approach. When an access token is provided in the configuration, it is set directly in the request headers:

```python
chatbot = Chatbot(config={
    "access_token": "<your_access_token>"
})
```

The token is extracted from the configuration and set in the HTTP headers using the `set_access_token()` method:

```mermaid
classDiagram
    class Chatbot {
        +config: dict
        +session: requests.Session
        +__check_credentials()
        +set_access_token(access_token)
        +login()
    }
    
    class RequestHeaders {
        +Accept: "text/event-stream"
        +Authorization: "Bearer <token>"
        +Content-Type: "application/json"
        +User-Agent: "Mozilla/5.0..."
    }
    
    Chatbot --> RequestHeaders : sets
```

Sources: [src/revChatGPT/V1.py:374-395]()

### Obtaining an Access Token

The access token can be obtained by:

1. Visiting `https://chat.openai.com/api/auth/session` while logged into ChatGPT
2. Extracting the token from the JSON response
3. Using this token in your configuration

## Using Email and Password Authentication

Alternatively, you can authenticate using your OpenAI account email and password:

```python
chatbot = Chatbot(config={
    "email": "your.email@example.com",
    "password": "your_password"
})
```

When using this method, the `login()` method will be called, which:

1. Verifies that both email and password are provided
2. Creates an Authenticator instance from the OpenAIAuth library
3. Obtains an access token using the credentials
4. Sets the access token for subsequent requests

Sources: [src/revChatGPT/V1.py:502-516]()

**Note:** This method may not work for accounts that use Google or Microsoft for authentication, and free tier users may encounter limitations.

## Token Caching Mechanism

The V1 API implements a token caching mechanism to avoid frequent logins:

```mermaid
flowchart TD
    A["Chatbot initialization"] --> B{"Access token provided?"}
    B -->|No| C{"Email provided?"}
    C -->|Yes| D{"Check cache for token"}
    D -->|"Token found"| E["Use cached token"]
    D -->|"No token"| F["Login with credentials"]
    F --> G["Cache the new token"]
    E --> H["Set access token"]
    G --> H
    B -->|Yes| I["Set access token"]
    I --> J{"Email provided?"}
    J -->|Yes| K["Cache token for email"]
    J -->|No| L["Continue without caching"]
```

Token caching works as follows:

1. Access tokens are cached in a JSON file:
   - `$HOME/.config/revChatGPT/cache.json` on Unix-like systems
   - `.chatgpt_cache.json` in the current directory if `$HOME` is not defined

2. Before logging in, the system checks for cached tokens
3. Cached tokens are validated (checking for expiration)
4. If valid, the cached token is used instead of performing a new login

Sources: [src/revChatGPT/V1.py:397-478]()

## CAPTCHA Handling with Arkose Tokens

For certain models, particularly GPT-4, OpenAI may require solving a CAPTCHA challenge through Arkose. The V1 API handles this through the `get_arkose_token` function:

```mermaid
flowchart TD
    A["API Request with GPT-4"] --> B{"SERVER_SIDE_ARKOSE enabled?"}
    B -->|Yes| C["Skip client-side CAPTCHA"]
    B -->|No| D["Attempt to get Arkose token"]
    D --> E{"Working endpoint found?"}
    E -->|Yes| F["Get token from endpoint"]
    E -->|No| G["Download CAPTCHA images"]
    G --> H["Show to user"]
    H --> I["User solves CAPTCHA"]
    I --> J["Get token from solver response"]
    F --> K["Include token in request"]
    J --> K
    C --> L["Make API request"]
    K --> L
```

The CAPTCHA solving functionality:

1. First tries to use a predefined endpoint to obtain a token
2. If unavailable, falls back to manual CAPTCHA solving:
   - Downloads CAPTCHA images to a temporary directory
   - Opens the images in the default image viewer
   - Prompts the user to solve the CAPTCHA
   - Uses the solution to obtain an Arkose token

Sources: [src/revChatGPT/V1.py:125-231](), [src/revChatGPT/V1.py:525-543]()

## Configuration Examples

### Basic Access Token Configuration

```json
{
    "access_token": "<your_access_token>"
}
```

### Email and Password Configuration

```json
{
    "email": "your.email@example.com",
    "password": "your_password"
}
```

### Complete Configuration with Optional Parameters

```json
{
    "access_token": "<your_access_token>",
    "email": "your.email@example.com",
    "proxy": "http://your-proxy:port",
    "model": "gpt-4",
    "disable_history": false,
    "plugin_ids": ["plugin1", "plugin2"]
}
```

Source: [config.json.example]()

## Authentication in the Initialization Flow

When a Chatbot instance is initialized, the authentication process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Chatbot
    participant Authenticator
    participant Cache
    participant OpenAI

    User->>Chatbot: Initialize with config
    Chatbot->>Chatbot: Check for proxy settings
    Chatbot->>Cache: Try to get cached token
    alt Cache has valid token
        Cache-->>Chatbot: Return cached token
    else No cached token
        alt Config has access_token
            Chatbot->>Chatbot: Use provided token
        else Config has email and password
            Chatbot->>Authenticator: Create authenticator
            Authenticator->>OpenAI: Login request
            OpenAI-->>Authenticator: Return access token
            Authenticator-->>Chatbot: Return access token
            Chatbot->>Cache: Store token
        else No credentials
            Chatbot-->>User: Raise AuthenticationError
        end
    end
    Chatbot->>Chatbot: Set headers with token
    Chatbot-->>User: Ready for API requests
```

Sources: [src/revChatGPT/V1.py:239-348]()

## Troubleshooting Authentication Issues

### Invalid or Expired Access Token

If you encounter errors about invalid or expired access tokens:

1. Check that your token is current (they expire periodically)
2. Obtain a new token from `https://chat.openai.com/api/auth/session`
3. Update your configuration with the new token

### CAPTCHA Challenges

If you're using GPT-4 and encountering frequent CAPTCHA challenges:

1. Set the environment variable `SERVER_SIDE_ARKOSE=true` to use server-side CAPTCHA solving
2. Alternatively, provide a custom CAPTCHA solver function:
   ```python
   chatbot = Chatbot(
       config={"access_token": "<token>"},
       captcha_solver=my_custom_solver_function
   )
   ```

### Authentication Failures with Email/Password

Common issues with email/password authentication:

1. **Google/Microsoft Accounts**: Email/password authentication doesn't work with accounts that use Google or Microsoft login
2. **Free Tier Limitations**: Free tier users may encounter restrictions
3. **Region Restrictions**: Some regions may have limited access

In these cases, try using the access token method instead.

## Security Considerations

1. **Token Storage**: Access tokens provide full access to your ChatGPT account - store them securely
2. **Environment Variables**: Consider using environment variables instead of hardcoded credentials
3. **Proxy Security**: When using proxies, ensure they're trusted and secure
4. **Token Expiration**: Be aware that access tokens expire periodically and need to be refreshed

Sources: [src/revChatGPT/V1.py:397-463]()

---

