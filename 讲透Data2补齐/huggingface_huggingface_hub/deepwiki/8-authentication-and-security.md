<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · page 8 Authentication and Security · fetched 2026-11-22 -->

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/package_reference/oauth.md](docs/source/en/package_reference/oauth.md)
- [docs/source/en/package_reference/webhooks_server.md](docs/source/en/package_reference/webhooks_server.md)
- [docs/source/en/quick-start.md](docs/source/en/quick-start.md)
- [src/huggingface_hub/_login.py](src/huggingface_hub/_login.py)
- [src/huggingface_hub/_oauth.py](src/huggingface_hub/_oauth.py)
- [src/huggingface_hub/utils/__init__.py](src/huggingface_hub/utils/__init__.py)
- [src/huggingface_hub/utils/_auth.py](src/huggingface_hub/utils/_auth.py)
- [src/huggingface_hub/utils/_git_credential.py](src/huggingface_hub/utils/_git_credential.py)
- [src/huggingface_hub/utils/_headers.py](src/huggingface_hub/utils/_headers.py)
- [src/huggingface_hub/utils/_oauth_device.py](src/huggingface_hub/utils/_oauth_device.py)
- [src/huggingface_hub/utils/_runtime.py](src/huggingface_hub/utils/_runtime.py)
- [src/huggingface_hub/utils/insecure_hashlib.py](src/huggingface_hub/utils/insecure_hashlib.py)
- [src/huggingface_hub/utils/sha.py](src/huggingface_hub/utils/sha.py)
- [tests/test_auth.py](tests/test_auth.py)
- [tests/test_login_utils.py](tests/test_login_utils.py)
- [tests/test_oauth.py](tests/test_oauth.py)
- [tests/test_utils_git_credentials.py](tests/test_utils_git_credentials.py)
- [tests/test_utils_headers.py](tests/test_utils_headers.py)
- [tests/test_utils_runtime.py](tests/test_utils_runtime.py)
- [tests/test_utils_sha.py](tests/test_utils_sha.py)

</details>



This document covers the authentication system in `huggingface_hub`, including token management, login mechanisms, multi-account support, and git credential integration. Authentication is implemented as a cross-cutting concern that supports all Hub API operations, from file downloads to repository management.

For information about HTTP error handling and retry logic, see page [Configuration and Environment Variables](#10). For repository management operations that use authentication, see page [Repository Operations](#2.1).

## Token Retrieval Priority

The library implements a four-tier fallback strategy for token retrieval, checked in the following priority order:

```mermaid
graph TB
    Start["get_token()"]
    
    Check1["1. _get_token_from_oidc()"]
    Found1{{"HF_OIDC_RESOURCE<br/>set and OIDC token<br/>exchange successful?"}}
    Return1["Return OIDC token"]
    
    Check2["2. _get_token_from_environment()"]
    Found2{{"HF_TOKEN or<br/>HUGGING_FACE_HUB_TOKEN<br/>env var set?"}}
    Return2["Return env var token"]
    
    Check3["3. _get_token_from_file_refreshed()"]
    Found3{{"Token file at<br/>HF_TOKEN_PATH<br/>exists and valid?"}}
    Return3["Return file token (refreshed if OAuth)"]
    
    Check4["4. _get_token_from_google_colab()"]
    Found4{{"Google Colab<br/>secret found?"}}
    Return4["Return Colab secret token"]
    
    ReturnNone["Return None"]
    
    Start --> Check1
    Check1 --> Found1
    Found1 -->|Yes| Return1
    Found1 -->|No| Check2
    
    Check2 --> Found2
    Found2 -->|Yes| Return2
    Found2 -->|No| Check3
    
    Check3 --> Found3
    Found3 -->|Yes| Return3
    Found3 -->|No| Check4
    
    Check4 --> Found4
    Found4 -->|Yes| Return4
    Found4 -->|No| ReturnNone
```

**Sources:** [src/huggingface_hub/utils/_auth.py:60-86]()

The priority system ensures that OIDC tokens (if configured) take precedence, followed by environment variables, then locally saved tokens (which can be refreshed if they are OAuth tokens), and finally Google Colab secrets. This design allows users to override the default token in specific execution contexts without modifying the saved configuration.

### OIDC Token Exchange

If the `HF_OIDC_RESOURCE` environment variable is set, `_get_token_from_oidc()` attempts to perform an OIDC token exchange. This is typically used in CI/CD environments with Trusted Publishers. If the exchange fails, an `OIDCError` is raised, as opting into OIDC is explicit and failures should be surfaced clearly.

**Sources:** [src/huggingface_hub/utils/_auth.py:60-86]()

### Environment Variable Tokens

The function `_get_token_from_environment()` checks two environment variables in order: `HF_TOKEN` (preferred) and `HUGGING_FACE_HUB_TOKEN` (for backward compatibility). Both variables are cleaned of trailing/leading whitespace and newlines using `_clean_token()`.

**Sources:** [src/huggingface_hub/utils/_auth.py:147-149]()

### Token File Storage and Refresh

The `_get_token_from_file_refreshed()` function attempts to read the token from the default token file location (`~/.cache/huggingface/token`, configurable via `HF_TOKEN_PATH`). If the token is an OAuth token and is close to expiry, it is transparently refreshed using `refresh_access_token()` and persisted before being returned.

**Sources:** [src/huggingface_hub/utils/_auth.py:216-240]()

### Google Colab Secret Integration

In Google Colab notebooks (excluding Colab Enterprise), the library automatically attempts to read the token from Google's userdata vault using `google.colab.userdata.get("HF_TOKEN")`. This access is requested only once per session and stored in the global variable `_GOOGLE_COLAB_SECRET` to avoid repeated vault access requests.

```mermaid
graph TD
    A[Start _get_token_from_google_colab()] --> B{Is Google Colab and not Enterprise?}
    B -- No --> C[Return None]
    B -- Yes --> D[Acquire _GOOGLE_COLAB_SECRET_LOCK]
    D --> E{Is _IS_GOOGLE_COLAB_CHECKED?}
    E -- Yes --> F[Return _GOOGLE_COLAB_SECRET]
    E -- No --> G[Try import google.colab.userdata]
    G -- ImportError --> H[Return None]
    G -- Success --> I[Try userdata.get("HF_TOKEN")]
    I -- NotebookAccessError --> J[Warn user, set _GOOGLE_COLAB_SECRET = None]
    I -- SecretNotFoundError --> K[Log info, set _GOOGLE_COLAB_SECRET = None]
    I -- ColabError --> L[Warn user, set _GOOGLE_COLAB_SECRET = None]
    I -- Success --> M[Set _GOOGLE_COLAB_SECRET = _clean_token(token)]
    J --> N[Set _IS_GOOGLE_COLAB_CHECKED = True]
    K --> N
    L --> N
    M --> N
    N --> F
```

**Sources:** [src/huggingface_hub/utils/_auth.py:89-145]()

The implementation uses a thread lock (`_GOOGLE_COLAB_SECRET_LOCK`) because `google.colab.userdata` is not thread-safe and can deadlock when multiple threads request access simultaneously, such as during parallel file downloads in `snapshot_download()`.

## Token Storage Locations

The library uses two file paths for token storage:

| File Path | Environment Variable | Purpose |
|-----------|---------------------|---------|
| `~/.cache/huggingface/token` | `HF_TOKEN_PATH` | Active token for the current session |
| `~/.cache/huggingface/stored_tokens` | `HF_STORED_TOKENS_PATH` | INI-formatted file storing multiple named tokens |

**Sources:** [src/huggingface_hub/constants.py]() (referenced via imports)

### Multi-Token Storage Format

The `stored_tokens` file uses INI format with each token stored under its display name:

```
[my-notebook-token]
hf_token = hf_***

[my-ci-token]
hf_token = hf_***
```

The `get_stored_tokens()` function parses this file using `configparser` and returns a dictionary mapping token names to token values. If parsing fails, an empty dictionary is returned and an error is logged.

**Sources:** [src/huggingface_hub/utils/_auth.py:243-268]()

The `_save_stored_tokens_full()` function writes the dictionary back to the INI file, creating parent directories if necessary and sorting token names for consistent ordering.

**Sources:** [src/huggingface_hub/utils/_auth.py:271-290]()

## Login and Logout Operations

### Login Flow

The `login()` function provides a unified interface that automatically detects the execution environment and delegates to the appropriate login method:

```mermaid
graph TD
    A[login(token, add_to_git_credential, skip_if_logged_in)] --> B{Is token provided?}
    B -- Yes --> C[Call _validate_and_save_token(token, add_to_git_credential)]
    B -- No --> D{Is notebook environment?}
    D -- Yes --> E[Call notebook_login(skip_if_logged_in)]
    D -- No --> F[Call interpreter_login(skip_if_logged_in)]
```

**Sources:** [src/huggingface_hub/_login.py:57-117]()

The `_validate_and_save_token()` helper function performs the actual login process:

1. Validates that the token is not an organization token (must not start with `"api_org"`)
2. Calls `whoami(token)` to verify token validity and retrieve token metadata
3. Extracts the token's display name from the response
4. Saves the token to `stored_tokens` file using `_save_token()`
5. Sets the token as active using `_set_active_token()`

**Sources:** [src/huggingface_hub/_login.py:389-413]()

### Notebook Login

The `notebook_login()` function displays an ipywidgets-based interface for token entry:

- Password widget for secure token input
- Checkbox for git credential helper integration
- Login button that triggers the authentication flow

After successful login, the widget displays the result message. The token value is immediately cleared from the widget to prevent it from being saved in the notebook file.

**Sources:** [src/huggingface_hub/_login.py:317-381]()

### Interpreter Login

The `interpreter_login()` function provides a terminal-based login flow:

1. Displays the Hugging Face ASCII logo
2. Shows existing login status if already logged in
3. Prompts for token using `getpass()` (hidden input)
4. Asks for git credential confirmation via `_ask_for_confirmation_no_tui()`
5. Calls `_login()` with the provided credentials

**Sources:** [src/huggingface_hub/_login.py:245-284]()

### OAuth Device Flow

When `login()` is called without a `token` in a non-notebook environment, it initiates an OAuth device flow. This involves:

1. Requesting a device code from the Hub using `request_device_code()`.
2. Displaying a URL and a user code to the user, prompting them to authorize the device in their browser.
3. Polling the Hub for an access token using `poll_device_token()` until authorization is granted or the code expires.
4. If successful, the retrieved access token and refresh token are saved.

**Sources:** [src/huggingface_hub/_login.py:287-314](), [src/huggingface_hub/utils/_oauth_device.py:10-100]()

### Logout Flow

```mermaid
graph TD
    A[logout(token_name)] --> B{Is token_name provided?}
    B -- No --> C[Delete HF_TOKEN_PATH and HF_STORED_TOKENS_PATH]
    B -- Yes --> D[Call _logout_from_token(token_name)]
    C --> E[Log: Successfully logged out from all access tokens.]
    D --> F[Log: Successfully logged out from {token_name}.]
    E --> G[Call unset_git_credential()]
    F --> G
    G --> H{Is token still present from Google Colab?}
    H -- Yes --> I[Raise OSError: Must unset HF_TOKEN in Colab secrets.]
    H -- No --> J{Is token still present from environment variables?}
    J -- Yes --> K[Raise OSError: Must clear HF_TOKEN and HUGGING_FACE_HUB_TOKEN env vars.]
    J -- No --> L[End]
```

**Sources:** [src/huggingface_hub/_login.py:120-161]()

The `_logout_from_token()` helper removes a specific token from `stored_tokens` and deletes the active token file if it matches.

**Sources:** [src/huggingface_hub/_login.py:416-436]()

## Multi-Token Management

The library supports managing multiple named tokens for different contexts (e.g., notebooks, CI/CD, different organizations).

### Token Switching

The `auth_switch()` function changes the active token:

```mermaid
graph TD
    A[auth_switch(token_name, add_to_git_credential)] --> B[Get token from _get_token_by_name(token_name)]
    B --> C{Is token found?}
    C -- No --> D[Raise ValueError: Token not found]
    C -- Yes --> E[Call _set_active_token(token_name, add_to_git_credential)]
    E --> F[Log: Active token is {token_name}]
    F --> G{Is HF_TOKEN environment variable set and different from active token?}
    G -- Yes --> H[Warn: HF_TOKEN env var will override]
    G -- No --> I[End]
    H --> I
```

**Sources:** [src/huggingface_hub/_login.py:162-195]()

The `_set_active_token()` function writes the token to `HF_TOKEN_PATH` and optionally sets it as a git credential:

**Sources:** [src/huggingface_hub/_login.py:439-465]()

### Listing Tokens

The `get_stored_tokens()` function retrieves all saved tokens. The `hf auth list` CLI command uses this to display all stored tokens in a formatted table:

```
  name                     | token          
--------------------------|---------------
* my-notebook-token       | hf_***1234
  my-ci-token             | hf_***5678
```

The asterisk (`*`) indicates the currently active token. If the `HF_TOKEN` environment variable is set, a warning is displayed noting that it overrides the active token.

**Sources:** [src/huggingface_hub/_login.py:198-231]()

## Git Credential Integration

The library can store tokens in git credential helpers, allowing them to be used automatically for git operations (push, pull, clone) with Hub repositories.

### Git Credential Helper Detection

```mermaid
graph TD
    A[is_git_credential_helper_configured()] --> B[List credential helpers using list_credential_helpers()]
    B --> C{Are any helpers configured?}
    C -- Yes --> D[Return True]
    C -- No --> E{Is Google Colab environment?}
    E -- Yes --> F[Call _set_store_as_git_credential_helper_globally()]
    F --> G[Return True]
    E -- No --> H[Warn user: No git credential helper configured]
    H --> I[Return False]
```

**Sources:** [src/huggingface_hub/_login.py:468-496]()

In Google Colab, the library automatically configures the `store` credential helper globally using `git config --global credential.helper store` to avoid showing warnings to users.

**Sources:** [src/huggingface_hub/_login.py:499-514]()

### Setting Git Credentials

When `add_to_git_credential=True` is passed to `login()` or `auth_switch()`, the token is stored in the configured git credential helpers using `set_git_credential()`. This function is implemented in `src/huggingface_hub/utils/_git_credential.py`. It writes the token to `git credential approve`'s stdin.

**Sources:** [src/huggingface_hub/_login.py:452-458](), [src/huggingface_hub/utils/_git_credential.py:55-76]()

### Unsetting Git Credentials

The `unset_git_credential()` function removes credentials from git credential helpers by writing to `git credential reject`'s stdin.

**Sources:** [src/huggingface_hub/utils/_git_credential.py:78-103]()

## OAuth for FastAPI Applications

The `_oauth.py` module provides experimental utilities to integrate Hugging Face OAuth login into FastAPI applications.

The `attach_huggingface_oauth()` function adds OAuth endpoints to a FastAPI app:
- `/oauth/huggingface/login`: Initiates the OAuth flow.
- `/oauth/huggingface/callback`: Handles the OAuth callback from the Hub.
- `/oauth/huggingface/logout`: Logs out the user.

It also adds `SessionMiddleware` to the FastAPI app to store OAuth information in the session.

**Sources:** [src/huggingface_hub/_oauth.py:124-182]()

The `parse_huggingface_oauth()` function (not shown in detail but part of the `_oauth.py` module) can then be used within route handlers to retrieve `OAuthInfo` about the logged-in user.

**Sources:** [src/huggingface_hub/_oauth.py:124-182]()

## Token Usage in HTTP Requests

### Building Authentication Headers

The `build_hf_headers()` function constructs HTTP headers for Hub API calls, including authorization and user-agent:

```mermaid
graph TD
    A[build_hf_headers(token, library_name, library_version, user_agent, headers)] --> B[token_to_send = get_token_to_send(token)]
    B --> C[user_agent_str = _http_user_agent(library_name, library_version, user_agent)]
    C --> D[Initialize hf_headers with user_agent_str]
    D --> E{Is token_to_send not None?}
    E -- Yes --> F[Add "authorization": "Bearer {token_to_send}" to hf_headers]
    E -- No --> G[Continue]
    F --> G
    G --> H{Are custom headers provided?}
    H -- Yes --> I[Update hf_headers with custom headers]
    H -- No --> J[Return hf_headers]
    I --> J
```

**Sources:** [src/huggingface_hub/utils/_headers.py:30-122]()

### Token Selection Logic

The `get_token_to_send()` function determines which token to send based on the `token` parameter:

| `token` Value | Behavior |
|---------------|----------|
| `str` (e.g., `"hf_***"`) | Use the provided token directly |
| `True` | Use cached token; raise `LocalTokenNotFoundError` if not found |
| `False` | Explicitly do not send any token |
| `None` | Use cached token unless `HF_HUB_DISABLE_IMPLICIT_TOKEN` is set |

**Sources:** [src/huggingface_hub/utils/_headers.py:125-154]()

The `HF_HUB_DISABLE_IMPLICIT_TOKEN` environment variable allows users to opt out of automatic token sending while still keeping the token saved locally for explicit use cases.

### User Agent Construction

The `_http_user_agent()` function builds a user-agent string containing:

1. Library name and version (if provided)
2. `huggingface_hub` version
3. Python version
4. Installed ML framework versions (torch, tensorflow, fastai, fastcore) if telemetry is enabled
5. Custom user-agent information (dict or string)
6. Origin tag from `HF_HUB_USER_AGENT_ORIGIN` environment variable

The function deduplicates entries to avoid redundancy when user-agent information is passed through multiple layers.

**Sources:** [src/huggingface_hub/utils/_headers.py:157-208]()

## Security Considerations

### Token Validation

The library performs several security checks during login:

1. **Organization Token Rejection**: Tokens starting with `"api_org"` are rejected. Only personal account tokens are valid for login operations.

**Sources:** [src/huggingface_hub/_login.py:395-396]()

2. **Token Verification**: The `whoami(token)` API call validates the token with the Hub server before saving it locally.

**Sources:** [src/huggingface_hub/_login.py:398-400]()

### Token Cleanup

Tokens are cleaned using `_clean_token()` to remove trailing/leading whitespace and newlines. Empty strings after cleaning are converted to `None`.

**Sources:** [src/huggingface_hub/utils/_auth.py:207-214]()

### Notebook Security

In `notebook_login()`, the token widget value is immediately cleared after login to prevent the token from being saved in the notebook file:

```python
token_widget.value = ""  # Erase token
```

**Sources:** [src/huggingface_hub/_login.py:369]()

### Environment Variable Priority

The priority system prevents accidental token exposure by allowing environment-specific overrides:

- OIDC tokens (highest priority) are short-lived and context-specific.
- Environment variables allow temporary overrides in CI/CD or container environments.
- File-based tokens (lower priority) are used as the default for local development and can be refreshed.
- Google Colab secrets (lowest priority in the `get_token()` chain) ensure tokens are stored in Google's secure vault.

This design ensures that more secure, context-specific tokens automatically take precedence over general-purpose saved tokens.

## Integration with Other Components

Authentication is used throughout the library:

| Component | Usage |
|-----------|-------|
| `HfApi` | All API methods call `build_hf_headers()` to include authentication |
| `Repository` | Git operations use git credential helpers configured by `set_git_credential()` |
| `InferenceClient` | Provider-specific authentication is handled separately, but HF Inference API uses standard token authentication |
| `hf_hub_download` / `upload_file` | File operations include authentication headers for LFS endpoints |
| `snapshot_download` | Parallel downloads share the same token retrieved once per session |

**Sources:** Cross-cutting concern referenced in [Diagram 5]() from architecture diagrams

## Environment Detection

The library uses several runtime detection functions to adapt authentication behavior:

| Function | Purpose |
|----------|---------|
| `is_google_colab()` | Detect Google Colab to enable secret vault integration |
| `is_colab_enterprise()` | Exclude Colab Enterprise from secret vault flow |
| `is_notebook()` | Determine whether to show widget or terminal login |

**Sources:** [src/huggingface_hub/utils/_runtime.py:286-312]()

These functions enable the library to provide appropriate authentication UX for each environment without requiring explicit configuration from users.

---

