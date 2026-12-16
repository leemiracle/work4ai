<!-- source: DeepWiki mcp.deepwiki.com · repo dreammis/social-auto-upload · page 3 Backend API (sau_backend.py) · fetched 2026-11-19 -->

# Backend API (sau_backend.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [__init__.py](__init__.py)
- [db/createTable.py](db/createTable.py)
- [myUtils/auth.py](myUtils/auth.py)
- [myUtils/postVideo.py](myUtils/postVideo.py)
- [sau_backend.py](sau_backend.py)
- [sau_frontend/src/views/PublishCenter.vue](sau_frontend/src/views/PublishCenter.vue)

</details>



## Purpose and Scope

The `sau_backend.py` module implements the Flask-based REST API server that serves as the central orchestration layer for the social-auto-upload system. It operates on port 5409 and provides endpoints for file management, account authentication, cookie validation, and video publishing dispatch. The backend manages persistent storage (SQLite database and filesystem), coordinates asynchronous authentication flows via Server-Sent Events (SSE), and routes video publishing requests to platform-specific uploaders.

For information about the frontend application that consumes these APIs, see [Frontend Application](). For details on individual platform uploaders that execute the actual uploads, see [Platform Uploaders]().

**Sources:** [sau_backend.py:1-671]()

---

## API Endpoints Overview

The Flask application exposes REST endpoints organized into functional categories:

| Category | Endpoint | Method | Purpose |
|----------|----------|--------|---------|
| **Static Assets** | `/` | GET | Serve frontend `index.html` [sau_backend.py:44-46]() |
| | `/assets/<filename>` | GET | Serve frontend static assets [sau_backend.py:30-32]() |
| | `/favicon.ico`, `/vite.svg` | GET | Serve icons [sau_backend.py:35-41]() |
| **File Management** | `/upload` | POST | Upload video without database record [sau_backend.py:48-74]() |
| | `/uploadSave` | POST | Upload video with database record [sau_backend.py:95-157]() |
| | `/getFiles` | GET | List all video files with metadata [sau_backend.py:159-196]() |
| | `/getFile` | GET | Download specific video file [sau_backend.py:76-92]() |
| | `/deleteFile` | GET | Delete video file and database record [sau_backend.py:255-315]() |
| **Account Management** | `/getAccounts` | GET | Retrieve all accounts without validation [sau_backend.py:199-221]() |
| | `/getValidAccounts` | GET | Retrieve accounts with async validation [sau_backend.py:224-253]() |
| | `/deleteAccount` | GET | Delete account record [sau_backend.py:317-355]() |
| | `/updateUserinfo` | POST | Update account type and username [sau_backend.py:431-466]() |
| **Cookie Management** | `/uploadCookie` | POST | Upload cookie JSON file for account [sau_backend.py:514-586]() |
| | `/downloadCookie` | GET | Download cookie JSON file [sau_backend.py:589-632]() |
| **Authentication** | `/login` | GET | SSE endpoint for QR code authentication [sau_backend.py:357-382]() |
| **Video Publishing** | `/postVideo` | POST | Publish videos to single platform [sau_backend.py:383-429]() |
| | `/postVideoBatch` | POST | Publish videos to multiple platforms [sau_backend.py:468-512]() |

**Sources:** [sau_backend.py:17-671]()

---

## API Endpoint Architecture

This diagram bridges the REST interface to the underlying Python implementation entities.

```mermaid
graph TB
    subgraph "Flask Application - sau_backend.py"
        App["Flask app<br/>Port 5409"]
        CORS["CORS(app)"]
        MaxSize["MAX_CONTENT_LENGTH<br/>160 MB"]
    end
    
    subgraph "Static Asset Endpoints"
        Index["index() -> '/'"]
        Assets["custom_static() -> '/assets/&lt;filename&gt;'"]
    end
    
    subgraph "File Management Endpoints"
        Upload["upload_file() -> '/upload'"]
        UploadSave["upload_save() -> '/uploadSave'"]
        GetFiles["get_all_files() -> '/getFiles'"]
        DeleteFile["delete_file() -> '/deleteFile'"]
    end
    
    subgraph "Account Management Endpoints"
        GetAccounts["getAccounts() -> '/getAccounts'"]
        GetValidAccounts["getValidAccounts() -> '/getValidAccounts'"]
        DeleteAccount["delete_account() -> '/deleteAccount'"]
    end
    
    subgraph "Authentication & Publishing"
        Login["login() -> '/login' (SSE)"]
        PostVideo["post_video_info() -> '/postVideo'"]
        PostBatch["post_video_batch() -> '/postVideoBatch'"]
    end
    
    App --> Index
    App --> Assets
    App --> Upload
    App --> UploadSave
    App --> GetFiles
    App --> DeleteFile
    App --> GetAccounts
    App --> GetValidAccounts
    App --> DeleteAccount
    App --> Login
    App --> PostVideo
    App --> PostBatch
```

**Sources:** [sau_backend.py:18-512](), [sau_backend.py:21-24]()

---

## Data Persistence Layer

### Database Schema

The backend uses a SQLite database at `BASE_DIR/db/database.db` initialized by `db/createTable.py`.

#### user_info Table
Stores account credentials and validation status.
*   `type`: Platform code (1=XHS, 2=Tencent, 3=Douyin, 4=Kuaishou). [db/createTable.py:20]()
*   `filePath`: UUID-based cookie filename in `cookiesFile/`. [db/createTable.py:21]()
*   `status`: Cookie validity (0=invalid, 1=valid). [db/createTable.py:23]()

#### file_records Table
Stores video metadata with UUID-based file references.
*   `filename`: Original name. [db/createTable.py:30]()
*   `filesize`: Size in MB. [db/createTable.py:31]()
*   `file_path`: Stored as `{uuid}_{filename}`. [db/createTable.py:34]()

**Sources:** [db/createTable.py:18-36](), [sau_backend.py:133-139]()

### File Storage Structure

```mermaid
graph TB
    subgraph "Storage Hierarchy"
        BaseDir["BASE_DIR"]
        
        subgraph "Database"
            DbFile["db/database.db"]
        end
        
        subgraph "Videos"
            VideoDir["videoFile/"]
            VFile["{uuid}_{filename}"]
        end
        
        subgraph "Cookies"
            CookieDir["cookiesFile/"]
            CFile["{uuid}.json"]
        end
    end
    
    BaseDir --> DbFile
    BaseDir --> VideoDir
    BaseDir --> CookieDir
    
    DbFile -- "references file_path" --> VFile
    DbFile -- "references filePath" --> CFile
```

**Sources:** [sau_backend.py:70-71](), [sau_backend.py:128-138](), [sau_backend.py:566-577]()

---

## File Management APIs

### Upload Endpoints

#### upload_file (POST /upload)
Temporary file upload. Generates a `uuid.uuid1()` to prefix the filename. [sau_backend.py:65-72]()

#### upload_save (POST /uploadSave)
Persistent upload. Saves the file and inserts a record into `file_records`. It calculates `filesize` using `os.path.getsize` and rounds to 2 decimals. [sau_backend.py:133-140]()

### Retrieval and Deletion

#### get_all_files (GET /getFiles)
Returns all records from `file_records`. It manually extracts the `uuid` from the `file_path` by splitting on the first underscore. [sau_backend.py:175-181]()

#### delete_file (GET /deleteFile)
Performs an atomic deletion:
1. Locates the file via database ID. [sau_backend.py:265-275]()
2. Removes the physical file from `videoFile/` using `os.remove`. [sau_backend.py:284-288]()
3. Deletes the database row. [sau_backend.py:291-294]()

**Sources:** [sau_backend.py:48-196](), [sau_backend.py:255-315]()

---

## Account Management and Authentication

### Account Validation Flow
The `getValidAccounts` endpoint iterates through all accounts and calls `check_cookie` from `myUtils/auth.py`. [sau_backend.py:239-245]()

*   **check_cookie(type, file_path)**: Routes to platform-specific auth functions like `cookie_auth_douyin`. [myUtils/auth.py:105-121]()
*   **Auth Strategy**: Uses Playwright to navigate to creator upload pages and checks for the presence of "Login" elements or URL redirects. [myUtils/auth.py:15-102]()

### SSE Login Flow
The `/login` endpoint creates a `Queue` and starts a background daemon thread `run_async_function`. [sau_backend.py:372-378]()

1.  **Thread Execution**: Calls platform generators (e.g., `douyin_cookie_gen`). [sau_backend.py:635-657]()
2.  **SSE Streaming**: `sse_stream` polls the queue and yields `data: {msg}\n\n`. [sau_backend.py:659-667]()
3.  **Completion**: Once the browser session is captured, the generator saves the JSON to `cookiesFile/` and updates the DB. [sau_backend.py:635-657]()

**Sources:** [sau_backend.py:357-382](), [sau_backend.py:635-667](), [myUtils/auth.py:105-121]()

---

## Video Publishing Orchestration

### Posting Logic
The `post_video_info` endpoint maps the `type` parameter to functions in `myUtils/postVideo.py`. [sau_backend.py:409-421]()

| Platform | Function | Request Data Used |
|----------|----------|-------------------|
| Xiaohongshu | `post_video_xhs` | title, files, tags, account_file, timer params [myUtils/postVideo.py:71]() |
| Tencent | `post_video_tencent` | includes `category` and `is_draft` [myUtils/postVideo.py:13]() |
| Douyin | `post_video_DouYin` | includes `thumbnail_path`, `productLink`, `productTitle` [myUtils/postVideo.py:32]() |
| Kuaishou | `post_video_ks` | title, files, tags, account_file, timer params [myUtils/postVideo.py:53]() |

### Task Scheduling
Scheduling is handled within `myUtils/postVideo.py` using `generate_schedule_time_next_day`. [myUtils/postVideo.py:18](), [myUtils/postVideo.py:39]()
If `enableTimer` is true, it calculates a list of `publish_datetimes` based on `videos_per_day` and `daily_times`. [myUtils/postVideo.py:17-20]()

**Sources:** [sau_backend.py:383-429](), [myUtils/postVideo.py:1-92]()

---

## Static Asset Serving

The backend serves the built Vue.js frontend for production deployment. The `Dockerfile` handles the build and placement of these assets.

```mermaid
graph LR
    subgraph "Production Deployment"
        Docker["Dockerfile"]
        Build["npm run build"]
        Dist["/app/dist/"]
    end
    
    subgraph "Flask Static Routes"
        Index["index() -> index.html"]
        Assets["custom_static() -> /assets/"]
    end
    
    Docker -- "copies dist to" --> Dist
    Dist -- "served by" --> Index
    Dist -- "served by" --> Assets
```

**Sources:** [sau_backend.py:26-46](), [Dockerfile:52-54]()

---

