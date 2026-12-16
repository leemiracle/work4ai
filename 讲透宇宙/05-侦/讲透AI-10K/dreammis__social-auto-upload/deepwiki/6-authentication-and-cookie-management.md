<!-- source: DeepWiki mcp.deepwiki.com · repo dreammis/social-auto-upload · page 6 Authentication and Cookie Management · fetched 2026-11-19 -->

# Authentication and Cookie Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docs/install.md](docs/install.md)
- [examples/get_alipay_cookie.py](examples/get_alipay_cookie.py)
- [examples/test_alipay_upload.py](examples/test_alipay_upload.py)
- [export_douyin_cookie.sh](export_douyin_cookie.sh)
- [myUtils/auth.py](myUtils/auth.py)
- [myUtils/login.py](myUtils/login.py)
- [uploader/alipay_uploader/__init__.py](uploader/alipay_uploader/__init__.py)
- [uploader/alipay_uploader/main.py](uploader/alipay_uploader/main.py)
- [uploader/ks_uploader/main.py](uploader/ks_uploader/main.py)
- [utils/browser_hook.py](utils/browser_hook.py)
- [utils/login_qrcode.py](utils/login_qrcode.py)

</details>



## Overview

The authentication and cookie management system provides a unified interface for managing user sessions across multiple social media platforms. The system primarily uses Playwright's `storage_state` mechanism to persist authentication sessions as JSON files, enabling automated video uploads without manual login intervention. Authentication is initiated through QR code scanning, with real-time status updates delivered via Server-Sent Events (SSE) in the web UI or direct terminal output in the CLI.

The system consists of three primary components:
- **Cookie Generation** (`myUtils/login.py`, `uploader/*/main.py`) - Handles QR code-based authentication flows.
- **Cookie Validation** (`myUtils/auth.py`) - Verifies cookie validity by navigating to platform-specific URLs.
- **CDP-based Extraction** (`export_douyin_cookie.sh`) - A specialized tool for extracting cookies from an existing Chrome instance via the Chrome DevTools Protocol.

Sources: [myUtils/login.py:1-11](), [myUtils/auth.py:1-14](), [export_douyin_cookie.sh:1-6]()

## System Architecture

**Diagram: Authentication System Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        UI["AccountManagement.vue<br/>SSE Client"]
        CLI["sau_cli.py<br/>sau [platform] login"]
        Script["get_alipay_cookie.py"]
    end
    
    subgraph "Backend Orchestration - sau_backend.py"
        SSE["/login SSE Endpoint"]
        Dispatcher["run_async_function<br/>Platform Type Router"]
    end
    
    subgraph "Cookie Generation - myUtils/login.py & uploader/"
        DY_Gen["douyin_cookie_gen<br/>myUtils/login.py"]
        TX_Gen["get_tencent_cookie<br/>myUtils/login.py"]
        KS_Gen["get_ks_cookie<br/>myUtils/login.py"]
        AL_Gen["alipay_cookie_gen<br/>alipay_uploader/main.py"]
    end
    
    subgraph "Cookie Validation - myUtils/auth.py"
        CheckCookie["check_cookie<br/>Type Dispatcher"]
        DY_Auth["cookie_auth_douyin"]
        TX_Auth["cookie_auth_tencent"]
        KS_Auth["cookie_auth_ks"]
        XHS_Auth["cookie_auth_xhs"]
    end
    
    subgraph "Storage Layer"
        DB[("database.db<br/>user_info table")]
        FS["cookiesFile/ or cookies/<br/>UUID.json files<br/>Playwright storage_state"]
    end
    
    UI --> SSE
    CLI --> DY_Gen
    Script --> AL_Gen
    
    SSE --> Dispatcher
    
    Dispatcher -->|"type=3"| DY_Gen
    Dispatcher -->|"type=2"| TX_Gen
    Dispatcher -->|"type=4"| KS_Gen
    
    DY_Gen --> FS
    TX_Gen --> FS
    KS_Gen --> FS
    AL_Gen --> FS
    
    DY_Gen --> DB
    TX_Gen --> DB
    KS_Gen --> DB
    
    CheckCookie -->|"type=3"| DY_Auth
    CheckCookie -->|"type=2"| TX_Auth
    CheckCookie -->|"type=4"| KS_Auth
    CheckCookie -->|"type=1"| XHS_Auth
    
    DY_Auth --> FS
    TX_Auth --> FS
    KS_Auth --> FS
    XHS_Auth --> FS
```

The architecture supports both a legacy web-backend flow (using `myUtils/login.py` and `sau_backend.py`) and a modern CLI-first flow. Platform-specific type codes route requests to handlers that interact with the local filesystem and SQLite database.

Sources: [sau_backend.py:358-382](), [myUtils/auth.py:105-121](), [myUtils/login.py:30-91](), [uploader/alipay_uploader/main.py:136-180]()

## QR Code Login Flow

The system uses QR code-based authentication. In the web interface, base64-encoded QR images are streamed via SSE. In the CLI, QR codes are printed directly to the terminal using the `segno` library.

**Diagram: SSE-Based QR Code Authentication Flow**

```mermaid
sequenceDiagram
    participant User
    participant Frontend["AccountManagement.vue"]
    participant Backend["sau_backend.py /login"]
    participant Generator["Platform Cookie Generator<br/>(myUtils/login.py)"]
    participant Browser["Playwright Browser"]
    
    User->>Frontend: Click "添加账号"
    Frontend->>Backend: GET /login?type=X&id=name
    Backend-->>Frontend: Open SSE stream
    
    Backend->>Generator: Launch async generator
    Generator->>Browser: Navigate to Login URL
    Browser->>Generator: Extract QR code (img src)
    Generator->>Backend: status_queue.put(src)
    Backend-->>Frontend: SSE: data: [base64_image]
    Frontend->>User: Display QR code
    
    User->>Browser: Scan QR with Phone
    Browser->>Generator: Detect URL change (framenavigated)
    Generator->>Browser: context.storage_state()
    Generator->>Backend: status_queue.put("200")
    Backend-->>Frontend: SSE: data: 200
    Frontend->>User: Show success
```

### QR Code Utilities (`utils/login_qrcode.py`)

Common QR code operations are abstracted in `utils/login_qrcode.py`:
- `save_data_url_image`: Converts base64 data URLs to PNG files [utils/login_qrcode.py:18-28]().
- `decode_qrcode_from_path`: Uses OpenCV (`cv2.QRCodeDetector`) to extract the text content from a QR image [utils/login_qrcode.py:38-54]().
- `print_terminal_qrcode`: Uses `segno` to print the QR code in the terminal. It attempts a compact Unicode display but falls back to ASCII if the terminal environment is incompatible [utils/login_qrcode.py:70-89]().

Sources: [utils/login_qrcode.py:1-89](), [myUtils/login.py:47-54](), [sau_backend.py:358-382]()

## Cookie Generation and Storage

### Platform Generators (`myUtils/login.py`)

Generators follow a standard lifecycle:
1. **Launch**: Launch Chromium with options from `get_browser_options()` (handles `LOCAL_CHROME_PATH` and `LOCAL_CHROME_HEADLESS`) [myUtils/login.py:13-27]().
2. **Stealth**: Apply `set_init_script` to evade bot detection [myUtils/login.py:42]().
3. **Capture**: Extract the login QR code and push to `status_queue` for the SSE backend [myUtils/login.py:47-51]().
4. **Monitor**: Use `page.on('framenavigated', ...)` to detect when the user has successfully logged in and the page redirects [myUtils/login.py:52-58]().
5. **Persist**: Save `context.storage_state` to `cookiesFile/{uuid}.json` [myUtils/login.py:66-71]().
6. **Register**: Insert the record into the `user_info` table in `database.db` [myUtils/login.py:82-89]().

### CDP-Based Extraction (`export_douyin_cookie.sh`)

For environments where automated login is blocked (e.g., high-risk IP), the `export_douyin_cookie.sh` tool allows manual extraction:
- It connects to a running Chrome instance via the Remote Debugging Port (9222) [export_douyin_cookie.sh:37-43]().
- It uses a Python script with `websocket-client` to call `Network.getAllCookies` [export_douyin_cookie.sh:96-99]().
- It evaluates JavaScript in the browser context to extract `localStorage` data for relevant origins (`douyin.com`, `bytedance.com`) [export_douyin_cookie.sh:128-175]().
- The resulting JSON is compatible with the system's uploader requirements [export_douyin_cookie.sh:180-208]().

Sources: [myUtils/login.py:30-91](), [export_douyin_cookie.sh:1-233]()

## Cookie Validation (`myUtils/auth.py`)

Validation ensures that a stored session is still active before attempting an upload.

| Function | Platform | Validation Logic |
| :--- | :--- | :--- |
| `cookie_auth_douyin` | Douyin | Navigates to upload page; checks if "扫码登录" (Scan to Login) text is present [myUtils/auth.py:15-40](). |
| `cookie_auth_tencent` | Tencent | Navigates to post creation; checks for "微信小店" selector [myUtils/auth.py:43-58](). |
| `cookie_auth_ks` | Kuaishou | Navigates to publish page; checks for "机构服务" selector [myUtils/auth.py:61-77](). |
| `cookie_auth_xhs` | XHS | Navigates to upload page; checks for "手机号登录" or "扫码登录" text [myUtils/auth.py:80-102](). |

Sources: [myUtils/auth.py:15-103]()

## Multi-Platform Storage Strategy

The system uses two primary locations for cookie storage:
1. **`cookiesFile/`**: Used by the legacy backend and `myUtils/login.py`. Files are typically named with UUIDs [myUtils/login.py:69-71]().
2. **`cookies/[platform_name]/`**: Used by the modern CLI and specific uploader classes (e.g., `AlipayVideo`). Files are typically named `account.json` or `douyin_{account}.json` [uploader/alipay_uploader/main.py:65-68](), [export_douyin_cookie.sh:60-62]().

The `sau_cli.py` utility `resolve_account_file()` (referenced in docs) bridges these locations by checking both absolute paths and platform-specific subdirectories.

Sources: [uploader/alipay_uploader/main.py:60-69](), [myUtils/login.py:69-71](), [export_douyin_cookie.sh:59-62]()

---

