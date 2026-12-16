<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 19 Authentication & User Info · fetched 2026-11-19 -->

# Authentication & User Info

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/auth.py](e2e_playwright/auth.py)
- [e2e_playwright/auth_test.py](e2e_playwright/auth_test.py)
- [e2e_playwright/shared/oidc_mock_server.py](e2e_playwright/shared/oidc_mock_server.py)
- [lib/streamlit/auth_util.py](lib/streamlit/auth_util.py)
- [lib/streamlit/commands/logo.py](lib/streamlit/commands/logo.py)
- [lib/streamlit/runtime/forward_msg_cache.py](lib/streamlit/runtime/forward_msg_cache.py)
- [lib/streamlit/runtime/media_file_manager.py](lib/streamlit/runtime/media_file_manager.py)
- [lib/streamlit/runtime/memory_media_file_storage.py](lib/streamlit/runtime/memory_media_file_storage.py)
- [lib/streamlit/runtime/memory_uploaded_file_manager.py](lib/streamlit/runtime/memory_uploaded_file_manager.py)
- [lib/streamlit/runtime/uploaded_file_manager.py](lib/streamlit/runtime/uploaded_file_manager.py)
- [lib/streamlit/user_info.py](lib/streamlit/user_info.py)
- [lib/streamlit/web/server/starlette/starlette_app_utils.py](lib/streamlit/web/server/starlette/starlette_app_utils.py)
- [lib/streamlit/web/server/starlette/starlette_auth_routes.py](lib/streamlit/web/server/starlette/starlette_auth_routes.py)
- [lib/streamlit/web/server/starlette/starlette_gzip_middleware.py](lib/streamlit/web/server/starlette/starlette_gzip_middleware.py)
- [lib/streamlit/web/server/starlette/starlette_server_config.py](lib/streamlit/web/server/starlette/starlette_server_config.py)
- [lib/tests/delta_generator_test_case.py](lib/tests/delta_generator_test_case.py)
- [lib/tests/exception_capturing_thread.py](lib/tests/exception_capturing_thread.py)
- [lib/tests/streamlit/auth_util_test.py](lib/tests/streamlit/auth_util_test.py)
- [lib/tests/streamlit/components/v2/test_bidi_presentation.py](lib/tests/streamlit/components/v2/test_bidi_presentation.py)
- [lib/tests/streamlit/components/v2/test_component_manager.py](lib/tests/streamlit/components/v2/test_component_manager.py)
- [lib/tests/streamlit/runtime/forward_msg_cache_test.py](lib/tests/streamlit/runtime/forward_msg_cache_test.py)
- [lib/tests/streamlit/runtime/media_file_manager_test.py](lib/tests/streamlit/runtime/media_file_manager_test.py)
- [lib/tests/streamlit/runtime/memory_media_file_storage_test.py](lib/tests/streamlit/runtime/memory_media_file_storage_test.py)
- [lib/tests/streamlit/user_info_test.py](lib/tests/streamlit/user_info_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_app_utils_test.py](lib/tests/streamlit/web/server/starlette/starlette_app_utils_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_auth_routes_test.py](lib/tests/streamlit/web/server/starlette/starlette_auth_routes_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_gzip_middleware_test.py](lib/tests/streamlit/web/server/starlette/starlette_gzip_middleware_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_server_config_test.py](lib/tests/streamlit/web/server/starlette/starlette_server_config_test.py)
- [lib/tests/testutil.py](lib/tests/testutil.py)

</details>



Streamlit provides a built-in authentication system based on **OpenID Connect (OIDC)** and **OAuth 2.0**. This system allows developers to secure their applications by integrating with identity providers (IdPs) like Google, Microsoft, or Okta through simple configuration in `secrets.toml`. The core of this system revolves around managing user identity, persisting authentication state via secure cookies, and exposing user metadata through the `st.user` API.

## System Architecture Overview

The authentication architecture spans the Streamlit library, the web server, and the frontend. It uses `Authlib` to handle the complexities of the OIDC flow and Starlette routes to manage redirects and callbacks.

### High-Level Flow
1.  **Initiation**: The user calls `st.login()`, which triggers a redirect message to the frontend [lib/streamlit/user_info.py:54-70]().
2.  **Redirect**: The browser is redirected to the backend `/auth/login` endpoint, which generates the provider's authorization URL [lib/streamlit/web/server/starlette/starlette_auth_routes.py:300-309]().
3.  **Callback**: After the user authenticates with the IdP, they are sent to `/oauth2callback`. The server validates the ID token and sets encrypted, chunked cookies [lib/streamlit/web/server/starlette/starlette_auth_routes.py:339-348]().
4.  **Access**: On subsequent script runs, the backend extracts user info from the cookies and populates the `ScriptRunContext`, making it available via `st.user` [lib/tests/delta_generator_test_case.py:60-71]().

### Authentication Component Relationship

The following diagram maps the natural language concepts of the auth flow to the specific code entities responsible for them.

"Auth Flow Component Mapping"
```mermaid
graph TD
    subgraph "Application Layer"
        stUser["st.user"] --> UserInfoProxy["UserInfoProxy"]
        stLogin["st.login"] --> userInfoLogin["user_info.py:login()"]
    end

    subgraph "Server Layer (Starlette)"
        starletteAuthRoutes["starlette_auth_routes.py"]
        authLoginRoute["/auth/login (Route)"]
        oauthCallbackRoute["/oauth2callback (Route)"]
        authLogoutRoute["/auth/logout (Route)"]

        starletteAuthRoutes -- "Defines" --> authLoginRoute
        starletteAuthRoutes -- "Defines" --> oauthCallbackRoute
        starletteAuthRoutes -- "Defines" --> authLogoutRoute

        authLoginRoute --> createOAuthClient["_create_oauth_client()"]
        oauthCallbackRoute --> setAuthCookie["_set_auth_cookie()"]
        authLogoutRoute --> deleteAuthCookies["_delete_auth_cookies()"]
    end

    subgraph "Utilities & State"
        authUtil["auth_util.py"]
        authCache["AuthCache"]
        scriptRunContext["ScriptRunContext"]
        userInfoType["UserInfoType"]

        authUtil --> authCache
        scriptRunContext --> userInfoType
    end

    userInfoLogin -- "Redirect Message" --> authLoginRoute
    oauthCallbackRoute -- "Populate" --> scriptRunContext
    UserInfoProxy -- "Read From" --> scriptRunContext

    style stUser stroke-dasharray: 5 5
    style stLogin stroke-dasharray: 5 5
```
Sources: [lib/streamlit/user_info.py:246-260](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:300-309](), [lib/streamlit/auth_util.py:49-53](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:339-348](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:400-408]()

## OAuth & OIDC Integration

Streamlit leverages the `Authlib` library to implement OIDC. The integration is managed primarily through `starlette_auth_routes.py`, which defines the HTTP endpoints required for the handshake.

*   **Configuration**: Authentication settings are defined in the `[auth]` section of `secrets.toml`, including `client_id`, `client_secret`, and `server_metadata_url` [lib/streamlit/user_info.py:156-161](). The `_AuthlibConfig` class adapts Streamlit's nested secrets structure to Authlib's flat configuration format [lib/streamlit/web/server/starlette/starlette_auth_routes.py:110-143]().
*   **Token Handling**: The system can optionally expose `id` and `access` tokens to the app script if configured via `expose_tokens` [lib/streamlit/auth_util.py:104-126]().
*   **Cookie Management**: Because OIDC tokens can exceed standard cookie size limits (4KB), Streamlit implements a "chunking" mechanism to split large encrypted payloads across multiple cookies [lib/streamlit/auth_util.py:38-41](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:178-188]().

For details, see [OAuth & OIDC Integration](#19.1).

## User Info & Identity

The `st.user` object (an instance of `UserInfoProxy`) provides a dictionary-like interface to the current user's identity.

| Attribute / Method | Description | Source |
| :--- | :--- | :--- |
| `st.user.email` | Returns the user's email address from the OIDC claim. | [lib/streamlit/user_info.py:277-283]() |
| `st.user.is_logged_in` | Boolean indicating if a valid auth session exists. | [lib/streamlit/user_info.py:262-275]() |
| `st.user.tokens` | Access to OIDC tokens (if `expose_tokens` is enabled). | [lib/streamlit/user_info.py:214-230]() |
| `st.login()` | Redirects the user to the identity provider. | [lib/streamlit/user_info.py:54-61]() |
| `st.logout()` | Clears auth cookies and redirects to the logout endpoint. | [lib/streamlit/user_info.py:175-185]() |

### Data Flow: From Cookie to Script
The following diagram illustrates how identity data moves from the browser's storage into the user's script execution environment.

"User Identity Data Pipeline"
```mermaid
sequenceDiagram
    participant B as Browser (Cookies)
    participant S as Starlette Server
    participant R as ScriptRunner
    participant U as User Script (st.user)

    B->>S: Request with _streamlit_user cookies
    S->>S: starlette_auth_routes.py:_get_auth_cookies()
    S->>S: Decode & Decrypt (server.cookieSecret)
    S->>R: Initialize ScriptRunContext(user_info=data)
    R->>U: Execute Script
    U->>R: Request st.user.email
    R-->>U: Return data["email"]
```
Sources: [lib/streamlit/web/server/starlette/starlette_auth_routes.py:186-193](), [lib/tests/delta_generator_test_case.py:60-71](), [lib/streamlit/user_info.py:246-260]()

## User Credentials & Activation

Beyond OIDC authentication, Streamlit maintains a legacy `Credentials` system primarily used for developer identification, telemetry opt-in, and "headless" mode configuration.

*   **Credentials Class**: Manages the `credentials.toml` file, which typically stores a generated `installationId` and the user's email for telemetry purposes.
*   **Activation Flow**: When a developer first runs Streamlit, they are prompted for an email. This flow is managed by the `Credentials` singleton.
*   **Headless Mode**: In CI/CD or containerized environments, Streamlit can run in "headless" mode, which bypasses browser-opening logic and activation prompts.

For details, see [User Credentials & Activation](#19.2).

## Internal Utilities

Several utility modules support the authentication infrastructure:

*   **`auth_util.py`**: Contains shared logic for URL building (e.g., `build_logout_url`), cookie chunking, and validating configuration from secrets [lib/streamlit/auth_util.py:1-29]().
*   **`starlette_auth_routes.py`**: Provides the Starlette-specific routes and handlers for the OAuth/OIDC flow, including `_create_oauth_client` and cookie management functions [lib/streamlit/web/server/starlette/starlette_auth_routes.py:1-17]().
*   **`starlette_server_config.py`**: Defines constants like `USER_COOKIE_NAME` (`_streamlit_user`) and `TOKENS_COOKIE_NAME` (`_streamlit_user_tokens`) [lib/streamlit/web/server/starlette/starlette_server_config.py:1-13]().

Sources: [lib/streamlit/user_info.py](), [lib/streamlit/auth_util.py](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py](), [lib/streamlit/web/server/starlette/starlette_server_config.py]().

---

