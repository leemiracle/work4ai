# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/mobsf-test.yml](.github/workflows/mobsf-test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/signatures/exodus_trackers](mobsf/signatures/exodus_trackers)
- [mobsf/signatures/maltrail-malware-domains.txt](mobsf/signatures/maltrail-malware-domains.txt)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [setup.bat](setup.bat)
- [setup.sh](setup.sh)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

Mobile Security Framework (MobSF) is an automated security assessment platform for mobile applications. This document provides an architectural overview of the MobSF system, its core components, and how they interact to perform static and dynamic analysis on Android, iOS, and Windows applications.

For detailed information about specific subsystems:
- Static analysis implementation details: see [Static Analysis](#2)
- Dynamic analysis runtime testing: see [Dynamic Analysis](#3)
- REST API specifications: see [API Reference](#4)
- Installation and deployment: see [Installation and Setup](#1.1)

**Sources:** [mobsf/MobSF/init.py:1-21](), [pyproject.toml:1-18]()

## System Overview

MobSF version 4.4.4 is a Django-based web application that provides comprehensive security assessment capabilities for mobile applications across three platforms: Android (APK, XAPK, AAB, AAR, JAR, SO), iOS (IPA, DYLIB, A), and Windows (APPX). The system operates in two primary modes: static analysis (examining application binaries and source code) and dynamic analysis (runtime behavior monitoring).

```mermaid
graph TB
    User["User/API Client"]
    
    subgraph "Django Application Layer"
        WebUI["Web Interface<br/>mobsf.MobSF.views.home"]
        API["REST API<br/>mobsf.MobSF.views.api"]
        Auth["Authentication<br/>mobsf.MobSF.views.authentication"]
        Upload["Upload Handler<br/>mobsf.MobSF.views.scanning.Scanning"]
    end
    
    subgraph "Core Framework"
        Init["Initialization<br/>mobsf.MobSF.init.first_run"]
        Settings["Settings<br/>mobsf.MobSF.settings"]
        Queue["Django-Q Task Queue<br/>Q_CLUSTER"]
        Security["Security Layer<br/>mobsf.MobSF.security"]
    end
    
    subgraph "Database Layer"
        DB[("Database<br/>SQLite/PostgreSQL")]
        RecentScans["RecentScansDB"]
        StaticAndroid["StaticAnalyzerAndroid"]
        StaticIOS["StaticAnalyzerIOS"]
        StaticWindows["StaticAnalyzerWindows"]
        EnqueuedTask["EnqueuedTask"]
    end
    
    subgraph "Analysis Engines"
        StaticAnalyzer["Static Analyzer<br/>mobsf.StaticAnalyzer"]
        DynamicAnalyzer["Dynamic Analyzer<br/>mobsf.DynamicAnalyzer"]
        MalwareAnalyzer["Malware Analyzer<br/>mobsf.MalwareAnalyzer"]
    end
    
    User --> WebUI
    User --> API
    
    WebUI --> Auth
    API --> Auth
    
    WebUI --> Upload
    API --> Upload
    
    Upload --> Security
    Security --> Queue
    
    Queue --> StaticAnalyzer
    Queue --> DynamicAnalyzer
    
    StaticAnalyzer --> MalwareAnalyzer
    
    Init --> Settings
    Settings --> DB
    
    StaticAnalyzer --> RecentScans
    StaticAnalyzer --> StaticAndroid
    StaticAnalyzer --> StaticIOS
    StaticAnalyzer --> StaticWindows
    
    Queue --> EnqueuedTask
    
    DynamicAnalyzer --> DB
```

**System Architecture Components**

The above diagram illustrates MobSF's layered architecture with clear separation of concerns between presentation, business logic, and data persistence layers.

**Sources:** [mobsf/MobSF/settings.py:1-541](), [mobsf/MobSF/urls.py:1-350](), [mobsf/MobSF/init.py:32-59]()

## Application Initialization and Configuration

MobSF follows a first-run initialization pattern that sets up the application environment, generates secrets, and performs database migrations.

```mermaid
flowchart TD
    Start["Application Start"]
    
    Start --> CheckSecret["Check SECRET_FILE<br/>mobsf.MobSF.init.first_run"]
    
    CheckSecret -->|Exists| LoadSecret["Load Secret Key"]
    CheckSecret -->|Missing| GenSecret["Generate Secret<br/>get_random()"]
    
    GenSecret --> Migrations["Run Migrations<br/>make_migrations()<br/>migrate()"]
    
    Migrations --> JADX["Install JADX<br/>Threading<br/>install_jadx()"]
    
    Migrations --> WinConfig["Windows Config<br/>windows_config_local()"]
    
    LoadSecret --> CreateDirs["Create Directories<br/>get_mobsf_home()"]
    JADX --> CreateDirs
    WinConfig --> CreateDirs
    
    CreateDirs --> Uploads["UPLD_DIR<br/>uploads/"]
    CreateDirs --> Downloads["DWD_DIR<br/>downloads/"]
    CreateDirs --> Tools["DOWNLOADED_TOOLS_DIR<br/>tools/"]
    CreateDirs --> Sigs["SIGNATURE_DIR<br/>signatures/"]
    
    Uploads --> LoadSettings["Load Settings<br/>settings.py"]
    Downloads --> LoadSettings
    Tools --> LoadSettings
    Sigs --> LoadSettings
    
    LoadSettings --> CheckDB["Database Check<br/>POSTGRES vs SQLite"]
    
    CheckDB -->|PostgreSQL| PGConfig["PostgreSQL<br/>settings.DATABASES"]
    CheckDB -->|SQLite| SQLiteConfig["SQLite<br/>DB_DIR"]
    
    PGConfig --> Ready["Application Ready"]
    SQLiteConfig --> Ready
```

**Initialization Flow**

The initialization process creates the necessary directory structure under `MOBSF_HOME` (default: `~/.MobSF` or project root based on `USE_HOME` setting).

**Sources:** [mobsf/MobSF/init.py:32-59](), [mobsf/MobSF/init.py:119-160](), [mobsf/MobSF/settings.py:23-65](), [mobsf/MobSF/settings.py:152-174]()

## Supported File Types and Routing

MobSF's file upload system validates and routes different file types to appropriate analyzers based on MIME type validation and file extension checking.

```mermaid
graph TB
    Upload["File Upload<br/>mobsf.MobSF.views.home.Upload"]
    
    FileType["FileType Validator<br/>mobsf.MobSF.views.helpers.FileType"]
    
    Upload --> FileType
    
    subgraph "MIME Type Checks"
        ZipMagic["is_zip_magic()"]
        ELFMagic["is_elf_so_magic()"]
        DylibMagic["is_dylib_magic()"]
        AMagic["is_a_magic()"]
    end
    
    FileType --> ZipMagic
    FileType --> ELFMagic
    FileType --> DylibMagic
    FileType --> AMagic
    
    subgraph "Android Files"
        ScanAPK["scan_apk()<br/>.apk"]
        ScanXAPK["scan_xapk()<br/>.xapk"]
        ScanAPKS["scan_apks()<br/>.apks"]
        ScanAAB["scan_aab()<br/>.aab"]
        ScanJAR["scan_jar()<br/>.jar"]
        ScanAAR["scan_aar()<br/>.aar"]
        ScanSO["scan_so()<br/>.so"]
    end
    
    subgraph "iOS Files"
        ScanIPA["scan_ipa()<br/>.ipa"]
        ScanDYLIB["scan_dylib()<br/>.dylib"]
        ScanA["scan_a()<br/>.a"]
        ScanZIP["scan_zip()<br/>.zip"]
    end
    
    subgraph "Windows Files"
        ScanAPPX["scan_appx()<br/>.appx"]
    end
    
    ZipMagic --> ScanAPK
    ZipMagic --> ScanXAPK
    ZipMagic --> ScanAPKS
    ZipMagic --> ScanAAB
    ZipMagic --> ScanJAR
    ZipMagic --> ScanAAR
    ZipMagic --> ScanIPA
    ZipMagic --> ScanZIP
    ZipMagic --> ScanAPPX
    
    ELFMagic --> ScanSO
    DylibMagic --> ScanDYLIB
    AMagic --> ScanA
    
    ScanAPK --> HandleFile["handle_uploaded_file()<br/>mobsf.MobSF.views.scanning"]
    ScanXAPK --> HandleFile
    ScanAPKS --> HandleFile
    ScanAAB --> HandleFile
    ScanJAR --> HandleFile
    ScanAAR --> HandleFile
    ScanSO --> HandleFile
    ScanIPA --> HandleFile
    ScanDYLIB --> HandleFile
    ScanA --> HandleFile
    ScanZIP --> HandleFile
    ScanAPPX --> HandleFile
    
    HandleFile --> MD5["Generate MD5<br/>hashlib.md5()"]
    MD5 --> SaveFile["Save to UPLD_DIR/<md5>/"]
    SaveFile --> RecentDB["RecentScansDB.save()"]
```

**File Type Processing**

Each file type is validated against allowed MIME types defined in settings: `APK_MIME`, `IPA_MIME`, `ZIP_MIME`, and `APPX_MIME`. The `Scanning` class in [mobsf/MobSF/views/scanning.py:62-187]() provides dedicated handler methods for each supported file type.

**Sources:** [mobsf/MobSF/views/helpers.py:18-100](), [mobsf/MobSF/views/scanning.py:62-187](), [mobsf/MobSF/settings.py:67-123]()

## Analysis Orchestration

MobSF supports both synchronous and asynchronous analysis modes, controlled by the `ASYNC_ANALYSIS` environment variable.

```mermaid
sequenceDiagram
    participant User
    participant Upload as "Upload.upload()<br/>home.py"
    participant Scanning as "Scanning class<br/>scanning.py"
    participant RecentScans as "RecentScansDB"
    participant Queue as "Django-Q<br/>Q_CLUSTER"
    participant Analyzer as "Static Analyzer"
    participant DB as "Database Models"
    
    User->>Upload: POST /upload/
    Upload->>Upload: Validate Form<br/>UploadFileForm
    Upload->>Scanning: Create Scanning object
    Scanning->>Scanning: handle_uploaded_file()<br/>Calculate MD5
    Scanning->>RecentScans: Save scan record<br/>add_to_recent_scan()
    
    alt Async Mode (ASYNC_ANALYSIS=1)
        Scanning->>Queue: EnqueuedTask.create()
        Queue->>Queue: Task queued<br/>workers=ASYNC_WORKERS
        Queue-->>User: Return immediately
        Queue->>Analyzer: Process in background
        Analyzer->>DB: Save results
    else Sync Mode (ASYNC_ANALYSIS=0)
        Scanning->>Analyzer: Direct execution
        Analyzer->>DB: Save results
        Analyzer-->>User: Return results
    end
    
    Analyzer->>RecentScans: Update TIMESTAMP<br/>update_scan_timestamp()
```

**Task Queue Configuration**

The async analysis uses Django-Q with the following configuration from [mobsf/MobSF/settings.py:351-363]():

| Setting | Value | Description |
|---------|-------|-------------|
| `workers` | `MOBSF_ASYNC_WORKERS` (default: 2) | Number of worker processes |
| `timeout` | `ASYNC_ANALYSIS_TIMEOUT * 60` | Task timeout in seconds |
| `max_attempts` | 1 | Number of retry attempts |
| `save_limit` | -1 | Save all tasks |
| `compress` | True | Compress task data |

**Sources:** [mobsf/MobSF/views/home.py:89-192](), [mobsf/MobSF/views/scanning.py:16-33](), [mobsf/MobSF/settings.py:349-364]()

## Database Models and Data Persistence

MobSF uses Django ORM with support for both SQLite (development) and PostgreSQL (production) databases.

```mermaid
erDiagram
    RecentScansDB ||--o{ StaticAnalyzerAndroid : "MD5"
    RecentScansDB ||--o{ StaticAnalyzerIOS : "MD5"
    RecentScansDB ||--o{ StaticAnalyzerWindows : "MD5"
    RecentScansDB ||--o{ EnqueuedTask : "checksum"
    
    RecentScansDB {
        string MD5 PK
        string ANALYZER
        string SCAN_TYPE
        string FILE_NAME
        string APP_NAME
        string PACKAGE_NAME
        string VERSION_NAME
        datetime TIMESTAMP
        text SCAN_LOGS
    }
    
    StaticAnalyzerAndroid {
        string MD5 PK
        string PACKAGE_NAME
        string VERSION_NAME
        string FILE_NAME
        string ICON_PATH
        text PERMISSIONS
        text ACTIVITIES
        text SERVICES
        text RECEIVERS
        text PROVIDERS
        text LIBRARIES
        text CODE_ANALYSIS
    }
    
    StaticAnalyzerIOS {
        string MD5 PK
        string FILE_NAME
        string ICON_PATH
        string BUNDLE_ID
        string BUNDLE_NAME
        text PLIST
        text BINARY_ANALYSIS
        text CODE_ANALYSIS
    }
    
    StaticAnalyzerWindows {
        string MD5 PK
        string FILE_NAME
        string APP_NAME
        string PUBLISHER
        text CAPABILITIES
        text BINARY_ANALYSIS
    }
    
    EnqueuedTask {
        string checksum FK
        string task_id
        datetime created_at
        datetime started_at
        datetime completed_at
        string status
    }
```

**Database Schema**

The `RecentScansDB` model serves as the central registry for all scans, linking to platform-specific analysis result models. The database backend is configured in [mobsf/MobSF/settings.py:152-174]() based on environment variables:

- **PostgreSQL**: Requires `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_HOST`
- **SQLite**: Default, stored at `MOBSF_HOME/db.sqlite3`

**Sources:** [mobsf/MobSF/views/home.py:42-48](), [mobsf/MobSF/settings.py:152-174]()

## Security and Access Control

MobSF implements multiple security layers including authentication, authorization, file validation, and runtime executable tampering detection.

```mermaid
graph TB
    Request["HTTP Request"]
    
    subgraph "Authentication Layer"
        AuthMiddleware["RestApiAuthMiddleware<br/>api_middleware.py"]
        LoginRequired["@login_required<br/>authentication.py"]
        APIKey["API Key Validation<br/>api_key()"]
    end
    
    subgraph "Authorization Layer"
        PermCheck["@permission_required<br/>authorization.py"]
        Permissions["Permissions Enum<br/>SCAN, DELETE"]
        Groups["User Groups<br/>Maintainer/Viewer"]
    end
    
    subgraph "Input Validation"
        FileValidation["File Type Validation<br/>helpers.FileType"]
        PathSecurity["Path Traversal Check<br/>is_safe_path()"]
        FilenameClean["Filename Sanitization<br/>sanitize_filename()"]
        MD5Valid["MD5 Validation<br/>is_md5()"]
    end
    
    subgraph "Runtime Security"
        ExecHooks["Executable Hooks<br/>init_exec_hooks()"]
        HashCheck["Hash Verification<br/>EXECUTABLE_HASH_MAP"]
        SubprocessHook["subprocess_hook()"]
    end
    
    Request --> AuthMiddleware
    AuthMiddleware --> LoginRequired
    LoginRequired --> APIKey
    
    APIKey --> PermCheck
    PermCheck --> Permissions
    Permissions --> Groups
    
    Groups --> FileValidation
    FileValidation --> PathSecurity
    PathSecurity --> FilenameClean
    FilenameClean --> MD5Valid
    
    MD5Valid --> ExecHooks
    ExecHooks --> HashCheck
    HashCheck --> SubprocessHook
```

**Security Features**

Key security mechanisms implemented in MobSF:

1. **Authentication**: Django session-based authentication with optional SAML SSO support
2. **Authorization**: Role-based access control with `Maintainer` and `Viewer` groups
3. **API Security**: REST API key authentication (SHA256 of secret file)
4. **File Security**: 
   - MIME type validation
   - Magic byte verification
   - Zip slip protection
   - File size limits (256MB upload, 400MB uncompressed per file, 3GB total)
5. **Runtime Protection**: Executable tampering detection via hash verification

**Sources:** [mobsf/MobSF/security.py:1-270](), [mobsf/MobSF/views/authentication.py](), [mobsf/MobSF/views/authorization.py](), [mobsf/MobSF/init.py:193-215]()

## URL Routing and API Endpoints

MobSF exposes functionality through both web UI routes and REST API endpoints.

```mermaid
graph LR
    subgraph "Web UI Routes"
        Home["/"]
        Recent["/recent_scans/"]
        Upload["/upload/"]
        StaticReport["/static_analyzer/<checksum>/"]
        DynamicReport["/dynamic_report/<checksum>"]
        PDF["/pdf/<checksum>/"]
    end
    
    subgraph "API Routes"
        APIUpload["/api/v1/upload"]
        APIScan["/api/v1/scan"]
        APIReport["/api/v1/report_json"]
        APIPdf["/api/v1/download_pdf"]
        APIDelete["/api/v1/delete_scan"]
        APITasks["/api/v1/tasks"]
    end
    
    subgraph "Dynamic Analysis API"
        APIGetApps["/api/v1/dynamic/get_apps"]
        APIStartAnalysis["/api/v1/dynamic/start_analysis"]
        APIStopAnalysis["/api/v1/dynamic/stop_analysis"]
        APIDynamicReport["/api/v1/dynamic/report_json"]
    end
    
    subgraph "Handler Functions"
        IndexView["home.index()"]
        UploadView["home.Upload.as_view()"]
        StaticView["android_sa.static_analyzer()"]
        RecentView["home.recent_scans()"]
        APIUploadFunc["api_sz.api_upload()"]
    end
    
    Home --> IndexView
    Recent --> RecentView
    Upload --> UploadView
    StaticReport --> StaticView
    
    APIUpload --> APIUploadFunc
```

**Route Configuration**

Routes are conditionally enabled based on `API_ONLY` setting. When `MOBSF_API_ONLY=1`, web UI routes are disabled, exposing only REST API endpoints. The URL configuration is defined in [mobsf/MobSF/urls.py:57-350]().

**Sources:** [mobsf/MobSF/urls.py:57-350](), [mobsf/MobSF/settings.py:124-128]()

## File Storage and Directory Structure

MobSF organizes uploaded files and analysis artifacts in a structured directory hierarchy.

```mermaid
graph TB
    subgraph "MOBSF_HOME Directory"
        Root["MOBSF_HOME<br/>~/.MobSF or project root"]
        
        Root --> Uploads["uploads/<br/>UPLD_DIR"]
        Root --> Downloads["downloads/<br/>DWD_DIR"]
        Root --> Tools["tools/<br/>DOWNLOADED_TOOLS_DIR"]
        Root --> Sigs["signatures/<br/>SIGNATURE_DIR"]
        Root --> DB["db.sqlite3<br/>DB_DIR"]
        Root --> Secret["secret<br/>SECRET_FILE"]
        Root --> Config["config.py<br/>User Settings"]
        
        Uploads --> MD5Dir["<md5_hash>/"]
        MD5Dir --> BinaryFile["<md5_hash>.apk/ipa/appx"]
        MD5Dir --> JavaSource["java_source/"]
        MD5Dir --> SmaliSource["smali_source/"]
        MD5Dir --> IconPath["icon.png"]
        
        Downloads --> Reports["<md5>-report.pdf"]
        Downloads --> Screenshots["screen/"]
        Downloads --> JavaZip["<md5>-java.zip"]
        Downloads --> SmaliZip["<md5>-smali.zip"]
        
        Tools --> JADX["jadx/"]
        
        Sigs --> Maltrail["maltrail-malware-domains.txt"]
        Sigs --> Exodus["trackers.json"]
    end
```

**Directory Creation**

The directory structure is created during initialization by `get_mobsf_home()` in [mobsf/MobSF/init.py:119-160](). Each uploaded file is stored in a directory named after its MD5 hash, ensuring isolation between scans.

**Key Paths:**

| Path Variable | Default Location | Purpose |
|--------------|------------------|---------|
| `MOBSF_HOME` | `~/.MobSF` or `BASE_DIR` | Root data directory |
| `UPLD_DIR` | `MOBSF_HOME/uploads/` | Uploaded files |
| `DWD_DIR` | `MOBSF_HOME/downloads/` | Generated reports |
| `DOWNLOADED_TOOLS_DIR` | `MOBSF_HOME/tools/` | External tools |
| `SIGNATURE_DIR` | `MOBSF_HOME/signatures/` | Malware signatures |

**Sources:** [mobsf/MobSF/init.py:119-160](), [mobsf/MobSF/settings.py:28-46]()

## External Tool Integration

MobSF integrates with multiple external tools for decompilation, disassembly, and binary analysis.

```mermaid
graph TB
    subgraph "Android Tools"
        JADX["JADX<br/>Decompiler to Java"]
        Baksmali["Baksmali<br/>Disassembler to Smali"]
        Androguard["Androguard4<br/>APK Parser"]
        AAPT["AAPT/AAPT2<br/>Resource Parser"]
        ADB["ADB<br/>Device Communication"]
        Bundletool["Bundletool<br/>AAB Converter"]
    end
    
    subgraph "iOS Tools"
        ClassDump["class-dump<br/>Objective-C Headers"]
        ClassDumpSwift["class-dump-swift<br/>Swift Headers"]
        Lipo["lipo<br/>Fat Binary Thinner"]
        AR["ar<br/>Static Library Extractor"]
    end
    
    subgraph "Windows Tools"
        Binskim["Binskim<br/>Binary Analyzer"]
        Binscope["Binscope<br/>Security Checker"]
    end
    
    subgraph "Common Tools"
        Java["Java/JDK 8+"]
        WKHTMLTOPDF["wkhtmltopdf<br/>PDF Generator"]
        Frida["Frida<br/>Dynamic Instrumentation"]
    end
    
    subgraph "Tool Management"
        FindJava["find_java_binary()"]
        FindAAPT["find_aapt()"]
        InstallJADX["install_jadx()"]
        GetADB["get_adb()"]
    end
    
    Java --> FindJava
    AAPT --> FindAAPT
    JADX --> InstallJADX
    ADB --> GetADB
```

**Tool Configuration**

Tools can be configured via environment variables or settings:

- `MOBSF_JADX_BINARY`: Custom JADX location
- `MOBSF_ADB_BINARY`: Custom ADB location
- `MOBSF_JAVA_DIRECTORY`: Java installation directory
- `MOBSF_BUNDLE_TOOL`: Custom bundletool location

Tool discovery functions are implemented in [mobsf/MobSF/utils.py:177-224](), with automatic path detection from system PATH and common installation directories.

**Sources:** [mobsf/MobSF/utils.py:177-224](), [mobsf/MobSF/settings.py:458-489](), [mobsf/MobSF/tools_download.py]()

## Logging and Status Tracking

MobSF implements comprehensive logging with real-time scan status updates stored in the database.

```mermaid
sequenceDiagram
    participant Analyzer as "Analysis Function"
    participant Logger as "Python Logger"
    participant AppendStatus as "append_scan_status()"
    participant DB as "RecentScansDB"
    participant Frontend as "Web UI"
    
    Analyzer->>Logger: logger.info("Analyzing...")
    Analyzer->>AppendStatus: append_scan_status(checksum, msg)
    AppendStatus->>DB: Update SCAN_LOGS field
    
    Frontend->>Frontend: Poll /status/
    Frontend->>DB: Query SCAN_LOGS
    DB-->>Frontend: Return log messages
    Frontend->>Frontend: Display progress
    
    Analyzer->>Logger: logger.error("Error occurred")
    Analyzer->>AppendStatus: append_scan_status(checksum, error, repr(e))
    AppendStatus->>DB: Append error to SCAN_LOGS
    DB-->>Frontend: Return error status
```

**Logging Configuration**

MobSF uses Python's `logging` module with colored console output via `colorlog` and file logging. Configuration in [mobsf/MobSF/settings.py:274-348]() includes:

- Console handler with colored output
- File handler writing to `MOBSF_HOME/debug.log`
- Separate loggers for each module: `mobsf.MobSF`, `mobsf.StaticAnalyzer`, `mobsf.DynamicAnalyzer`
- Django logging integration

**Status Tracking**: The `append_scan_status()` function updates the `SCAN_LOGS` JSON field in `RecentScansDB`, enabling real-time progress monitoring via the `/status/` endpoint.

**Sources:** [mobsf/MobSF/settings.py:274-348](), [mobsf/MobSF/utils.py:583-595](), [mobsf/MobSF/views/home.py:384-401]()

## Environment Variables and Configuration

MobSF supports extensive configuration through environment variables, organized into functional categories.

**Core Settings:**

| Variable | Default | Description |
|----------|---------|-------------|
| `MOBSF_SECRET_KEY` | Generated | Django secret key |
| `MOBSF_HOME_DIR` | `~/.MobSF` | Data directory path |
| `MOBSF_API_ONLY` | `0` | Disable web UI (1=API only) |
| `MOBSF_DEBUG` | `0` | Enable debug mode |
| `TIME_ZONE` | `UTC` | Timezone setting |

**Async Analysis:**

| Variable | Default | Description |
|----------|---------|-------------|
| `MOBSF_ASYNC_ANALYSIS` | `0` | Enable async mode |
| `MOBSF_ASYNC_WORKERS` | `2` | Worker processes |
| `MOBSF_ASYNC_ANALYSIS_TIMEOUT` | `60` | Timeout in minutes |

**Analysis Timeouts:**

| Variable | Default | Description |
|----------|---------|-------------|
| `MOBSF_JADX_TIMEOUT` | `1000` | JADX timeout (seconds) |
| `MOBSF_SAST_TIMEOUT` | `1000` | SAST timeout (seconds) |
| `MOBSF_BINARY_ANALYSIS_TIMEOUT` | `600` | Binary analysis timeout |

**Static Analysis Features:**

| Variable | Default | Description |
|----------|---------|-------------|
| `MOBSF_DEX2SMALI_ENABLED` | `1` | Enable Dex to Smali |
| `MOBSF_SO_ANALYSIS_ENABLED` | `1` | Enable .so analysis |
| `MOBSF_DYLIB_ANALYSIS_ENABLED` | `1` | Enable .dylib analysis |
| `MOBSF_APKID_ENABLED` | `1` | Enable APKiD |
| `MOBSF_DOMAIN_MALWARE_SCAN` | `1` | Enable malware domain check |

**User Configuration File**: When `USE_HOME=True`, user settings are loaded from `MOBSF_HOME/config.py`, created from template in [mobsf/MobSF/init.py:61-81]().

**Sources:** [mobsf/MobSF/settings.py:23-541](), [mobsf/MobSF/init.py:61-81]()

## Deployment Modes

MobSF supports multiple deployment modes with different database and web server configurations.

```mermaid
graph TB
    subgraph "Development Mode"
        DevServer["Django Dev Server<br/>manage.py runserver"]
        SQLite["SQLite Database<br/>db.sqlite3"]
        DevServer --> SQLite
    end
    
    subgraph "Production Mode - Unix"
        Gunicorn["Gunicorn WSGI<br/>Port 8000"]
        PostgreSQL1["PostgreSQL<br/>External DB"]
        Nginx1["Nginx Reverse Proxy<br/>SSL/TLS"]
        
        Nginx1 --> Gunicorn
        Gunicorn --> PostgreSQL1
    end
    
    subgraph "Production Mode - Windows"
        Waitress["Waitress WSGI<br/>Port 8000"]
        PostgreSQL2["PostgreSQL<br/>External DB"]
        
        Waitress --> PostgreSQL2
    end
    
    subgraph "Docker Mode"
        DockerContainer["Docker Container<br/>python:3.13-slim"]
        PostgreSQLDocker["PostgreSQL<br/>Container"]
        NginxDocker["Nginx<br/>Container"]
        
        NginxDocker --> DockerContainer
        DockerContainer --> PostgreSQLDocker
    end
    
    subgraph "API Only Mode"
        APIServer["API Server<br/>MOBSF_API_ONLY=1"]
        APIDatabase["Database"]
        
        APIServer --> APIDatabase
    end
```

**Deployment Configuration**

Web server selection is platform-dependent:
- **Unix/Linux/macOS**: Gunicorn with multiple workers [pyproject.toml:35]()
- **Windows**: Waitress for asyncio compatibility [pyproject.toml:34]()

**Docker Deployment**: Base image `python:3.13-slim-bookworm` with pre-installed dependencies including Android SDK tools, OpenJDK 22, and wkhtmltopdf. Container exposes port 8000 for the web server and port 1337 for the HTTP proxy.

**Sources:** [pyproject.toml:25-65](), [mobsf/MobSF/settings.py:152-174]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/mobsf-test.yml](.github/workflows/mobsf-test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js)
- [mobsf/MalwareAnalyzer/views/VirusTotal.py](mobsf/MalwareAnalyzer/views/VirusTotal.py)
- [mobsf/MobSF/tools_download.py](mobsf/MobSF/tools_download.py)
- [mobsf/StaticAnalyzer/views/android/playstore.py](mobsf/StaticAnalyzer/views/android/playstore.py)
- [mobsf/StaticAnalyzer/views/ios/appstore.py](mobsf/StaticAnalyzer/views/ios/appstore.py)
- [mobsf/signatures/exodus_trackers](mobsf/signatures/exodus_trackers)
- [mobsf/signatures/maltrail-malware-domains.txt](mobsf/signatures/maltrail-malware-domains.txt)
- [scripts/clean.bat](scripts/clean.bat)
- [scripts/clean.sh](scripts/clean.sh)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)
- [scripts/update_android_permissions.py](scripts/update_android_permissions.py)
- [setup.bat](setup.bat)
- [setup.sh](setup.sh)
- [tox.ini](tox.ini)

</details>



This page covers all supported methods for installing and running MobSF, the system dependencies required, the Docker container startup sequence, and key environment variables. For a conceptual overview of the system, see [Overview](#1). For the Django application structure, `MOBSF_HOME` directory layout, and multi-service Docker topology, see [Architecture](#1.2).

---

## System Requirements

Before installing MobSF, verify the following prerequisites are available on the target system.

| Requirement | Version / Notes | Platforms |
|---|---|---|
| Python | 3.12 – 3.13 | All |
| pip | Latest | All |
| Java (JDK) | 21+ (22 in Docker image) | All |
| wkhtmltopdf | 0.12.6+ | All (for PDF reports) |
| poetry | 1.8.4 | All (Python dependency management) |
| OpenSSL (Win64) | v3.x non-light | Windows only |
| Microsoft Visual Studio Build Tools | 2019+ | Windows only |
| Xcode CLI Tools | Any current | macOS only |
| android-tools-adb / android-sdk-build-tools | System package | Docker / Linux |

Sources: [setup.sh:1-64](), [setup.bat:1-79](), [Dockerfile:29-54](), [.github/workflows/mobsf-test.yml:44-60]()

---

## Installation Methods

### Method 1: Docker (Recommended)

The Docker image is the fastest path. It bundles all dependencies including wkhtmltopdf, OpenJDK 22, ADB, and JADX.

```bash
docker pull opensecurity/mobile-security-framework-mobsf:latest
docker run -it --rm -p 8000:8000 opensecurity/mobile-security-framework-mobsf:latest
```

Default credentials: **mobsf / mobsf**

The container exposes two ports:

| Port | Purpose |
|---|---|
| `8000` | MobSF web interface and REST API |
| `1337` | HTTP/HTTPS proxy (for dynamic analysis traffic interception) |

To persist scan data across container restarts, mount a volume to the `MOBSF_HOME` directory (typically `~/.MobSF` inside the container):

```bash
docker run -it --rm -p 8000:8000 \
  -v ~/.MobSF:/home/mobsf/.MobSF \
  opensecurity/mobile-security-framework-mobsf:latest
```

Sources: [README.md:41-46](), [Dockerfile:87-99]()

---

### Method 2: Native Setup — Linux / macOS

Run `setup.sh` from the root of the repository:

```bash
bash setup.sh
```

The script performs the following steps in order:

**Native Setup Sequence (Linux/macOS)**

```mermaid
flowchart TD
    A["Check Python 3.12-3.13"] --> B["Check pip"]
    B --> C{"macOS?"}
    C -->|Yes| D["Check Xcode CLI Tools"]
    C -->|No| E["Install wheel + poetry==1.8.4"]
    D --> E
    E --> F["poetry lock"]
    F --> G["poetry install --no-root --only main"]
    G --> H["scripts/clean.sh y"]
    H --> I["manage.py makemigrations"]
    I --> J["manage.py makemigrations StaticAnalyzer"]
    J --> K["manage.py migrate"]
    K --> L["manage.py createsuperuser --noinput"]
    L --> M["manage.py create_roles"]
    M --> N{"wkhtmltopdf found?"}
    N -->|No| O["Print download warning"]
    N -->|Yes| P["Installation Complete"]
    O --> P
```

Sources: [setup.sh:1-64]()

The superuser is created with credentials from environment variables. The script sets these as defaults before calling `createsuperuser`:

```
DJANGO_SUPERUSER_USERNAME=mobsf
DJANGO_SUPERUSER_PASSWORD=mobsf
```

[setup.sh:50-56]()

---

### Method 3: Native Setup — Windows

Run `setup.bat` from the repository root in a Command Prompt:

```bat
setup.bat
```

The Windows script checks two additional prerequisites that are not required on other platforms:

- **OpenSSL** at `C:\Program Files\OpenSSL-Win64\bin\openssl.exe`
- **Visual Studio Build Tools** at `C:\Program Files (x86)\Microsoft Visual Studio`

If either is missing, the script exits with an informational error before attempting to install Python packages.

After the prerequisite checks, `setup.bat` follows the same sequence as `setup.sh`: `poetry install`, `clean.bat`, Django migrations, superuser creation, and `create_roles`.

Sources: [setup.bat:1-79]()

---

## Docker Image Build

The `Dockerfile` uses `python:3.13-slim-bookworm` as its base and builds the image in layers.

**Dockerfile Layer Structure**

```mermaid
flowchart TD
    BASE["python:3.13-slim-bookworm"] --> SYS["apt install:\nadb, build-essential,\nfontconfig, sqlite3, unzip, etc."]
    SYS --> DEPS["scripts/dependencies.sh\n(wkhtmltopdf, OpenJDK 22, JADX)"]
    DEPS --> PY["poetry install --only main"]
    PY --> CLEANUP["apt remove git python3-dev wget"]
    CLEANUP --> SRC["COPY . /home/mobsf/Mobile-Security-Framework-MobSF"]
    SRC --> USER["Create mobsf user (UID 9901)"]
    USER --> CMD["CMD: scripts/entrypoint.sh"]
```

Key environment variables baked into the image:

| Variable | Value | Purpose |
|---|---|---|
| `MOBSF_PLATFORM` | `docker` | Signals Docker context to internal code |
| `MOBSF_ADB_BINARY` | `/usr/bin/adb` | ADB path for dynamic analysis |
| `JAVA_HOME` | `/jdk-22.0.2` | Java runtime for apktool, bundletool |
| `DJANGO_SUPERUSER_USERNAME` | `mobsf` | Default admin username |
| `DJANGO_SUPERUSER_PASSWORD` | `mobsf` | Default admin password |
| `PYTHONUNBUFFERED` | `1` | Live log output from gunicorn |

The `TARGETPLATFORM` build argument is passed to `dependencies.sh` to select the correct architecture-specific binaries (e.g., `linux/amd64` vs `linux/arm64`).

Sources: [Dockerfile:1-99]()

---

## Container Startup Sequence (`entrypoint.sh`)

When the Docker container starts, `scripts/entrypoint.sh` is executed. It initialises the database and then hands off to `gunicorn`.

**`entrypoint.sh` Startup Flow**

```mermaid
sequenceDiagram
    participant "Docker CMD" as D
    participant "entrypoint.sh" as E
    participant "manage.py" as M
    participant "gunicorn" as G
    participant "mobsf.MobSF.wsgi" as W

    D->>E: exec entrypoint.sh
    E->>M: makemigrations
    M-->>E: ok
    E->>M: makemigrations StaticAnalyzer
    M-->>E: ok
    E->>M: migrate
    M-->>E: ok
    E->>M: createsuperuser --noinput --email ""
    M-->>E: ok (or skipped if exists)
    E->>M: create_roles
    M-->>E: ok
    E->>G: exec gunicorn -b 0.0.0.0:8000 mobsf.MobSF.wsgi:application
    G->>W: load application
    W-->>G: WSGI app ready
```

The `gunicorn` invocation uses the following options:

| Option | Value | Notes |
|---|---|---|
| `-b` | `0.0.0.0:8000` | Bind address |
| `--workers` | `1` | Single worker process |
| `--threads` | `10` | 10 threads per worker |
| `--timeout` | `3600` | 1-hour timeout for long scans |
| `--worker-tmp-dir` | `/dev/shm` | In-memory tmp dir for performance |

Sources: [scripts/entrypoint.sh:1-13]()

---

## Environment Variables Reference

These variables can be set at runtime (via `docker run -e` or shell export) to override defaults. Variables marked **Docker-set** are pre-configured in the `Dockerfile`.

| Variable | Default | Source | Purpose |
|---|---|---|---|
| `MOBSF_PLATFORM` | `docker` | Docker-set | Activates Docker-specific code paths |
| `MOBSF_ADB_BINARY` | `/usr/bin/adb` | Docker-set | ADB binary location |
| `JAVA_HOME` | `/jdk-22.0.2` | Docker-set | Java installation root |
| `DJANGO_SUPERUSER_USERNAME` | `mobsf` | `setup.sh` / Docker-set | Admin account name |
| `DJANGO_SUPERUSER_PASSWORD` | `mobsf` | `setup.sh` / Docker-set | Admin account password |
| `MOBSF_DISABLE_AUTHENTICATION` | _(unset)_ | Runtime | Set to `1` to disable login requirement |
| `MOBSF_UPSTREAM_PROXY_ENABLED` | _(unset)_ | Runtime | Enable outbound proxy |
| `MOBSF_UPSTREAM_PROXY_TYPE` | `http` | Runtime | Proxy protocol (`http`, `https`, `socks5`) |
| `MOBSF_UPSTREAM_PROXY_IP` | `127.0.0.1` | Runtime | Proxy host (auto-translated to `host.docker.internal` on Docker) |
| `MOBSF_UPSTREAM_PROXY_PORT` | `3128` | Runtime | Proxy port |
| `MOBSF_UPSTREAM_PROXY_USERNAME` | _(unset)_ | Runtime | Proxy auth username |
| `MOBSF_UPSTREAM_PROXY_PASSWORD` | _(unset)_ | Runtime | Proxy auth password |
| `MOBSF_UPSTREAM_PROXY_SSL_VERIFY` | `1` | Runtime | SSL verification for proxy (`1` = verify) |

The upstream proxy variables affect outbound HTTP requests made during tool downloads (`tools_download.py`) and external service calls (VirusTotal, Play Store, iTunes, etc.). When `MOBSF_PLATFORM=docker` and the proxy IP resolves to `127.0.0.1` or `localhost`, the code in `standalone_upstream_proxy()` automatically substitutes `host.docker.internal`.

Sources: [Dockerfile:12-26](), [mobsf/MobSF/tools_download.py:26-61](), [.github/workflows/mobsf-test.yml:13-14]()

---

## Tool Dependencies

### wkhtmltopdf

Required for PDF report export. Not included in the base `setup.sh`/`setup.bat` flow — it must be installed separately on native installs.

| Platform | Install method |
|---|---|
| Ubuntu (22.04) | `.deb` package from GitHub releases (`wkhtmltox_0.12.6.1-2.jammy_amd64.deb`) |
| macOS | `.pkg` installer from GitHub releases |
| Windows | `choco install wkhtmltopdf` |
| Docker | Installed via `scripts/dependencies.sh` at build time |

Sources: [.github/workflows/mobsf-test.yml:44-60](), [setup.sh:59-62]()

### JADX

JADX is downloaded at runtime (not at install time) by `install_jadx()` in `mobsf/MobSF/tools_download.py`. It is placed at:

```
$MOBSF_HOME/tools/jadx/jadx-{version}/
```

The default version is `1.5.0`. The function is idempotent — if the target directory already exists, the download is skipped. Execute permissions are set recursively after extraction (skipped on Windows).

**`install_jadx` flow**

```mermaid
flowchart TD
    A["install_jadx(mobsf_home, version)"] --> B{"extract_dir exists?"}
    B -->|Yes| C["Log: already installed. Return."]
    B -->|No| D["download_file(github_releases_url, tmp_zip)"]
    D --> E["zipfile.ZipFile.extractall to extract_dir"]
    E --> F{"Platform == Windows?"}
    F -->|No| G["set_rwxr_xr_x_permission_recursively(extract_dir)"]
    F -->|Yes| H["Skip chmod"]
    G --> I["Done"]
    H --> I
```

Sources: [mobsf/MobSF/tools_download.py:128-186]()

### Java

Java is required for tools such as `apktool`, `jadx`, and `bundletool`. The Docker image ships with OpenJDK 22. For native installs, any JDK 21+ should work — the CI pipeline uses Temurin 21 via `actions/setup-java`.

Sources: [Dockerfile:24](), [.github/workflows/mobsf-test.yml:73-76]()

---

## PostgreSQL Support

By default, MobSF uses SQLite (`mobsf/db.sqlite3`). PostgreSQL is supported as an alternative backend and is configured via Django's database settings. The Docker Compose deployment (documented in [Architecture](#1.2)) uses a dedicated `postgres` service. PostgreSQL configuration is applied via settings overrides — refer to [Architecture](#1.2) for configuration details.

---

## Resetting the Environment

To wipe all scan data, the database, uploads, downloads, and migration state:

**Linux / macOS:**
```bash
./scripts/clean.sh
```

**Windows:**
```bat
scripts\clean.bat y
```

Both scripts remove:
- `mobsf/uploads/`
- `mobsf/downloads/`
- Migration directories (`StaticAnalyzer`, `DynamicAnalyzer`, `MobSF`)
- `mobsf/db.sqlite3`
- `mobsf/debug.log`
- `mobsf/secret`
- `~/.MobSF/` (the `MOBSF_HOME` data directory)

After cleaning, re-run `setup.sh` / `setup.bat` (or let `entrypoint.sh` handle it on the next Docker start) to re-initialise the database.

Sources: [scripts/clean.sh:1-47](), [scripts/clean.bat:1-36]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/mobsf-test.yml](.github/workflows/mobsf-test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-compose_swarm.yml](docker/docker-compose_swarm.yml)
- [docker/nginx.conf](docker/nginx.conf)
- [mobsf/DynamicAnalyzer/tools/webproxy.py](mobsf/DynamicAnalyzer/tools/webproxy.py)
- [mobsf/DynamicAnalyzer/views/android/frida_server_download.py](mobsf/DynamicAnalyzer/views/android/frida_server_download.py)
- [mobsf/DynamicAnalyzer/views/common/shared.py](mobsf/DynamicAnalyzer/views/common/shared.py)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/views/android/apk.py](mobsf/StaticAnalyzer/views/android/apk.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/common/async_task.py](mobsf/StaticAnalyzer/views/common/async_task.py)
- [mobsf/StaticAnalyzer/views/common/firebase.py](mobsf/StaticAnalyzer/views/common/firebase.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/StaticAnalyzer/views/ios/icon_analysis.py](mobsf/StaticAnalyzer/views/ios/icon_analysis.py)
- [mobsf/StaticAnalyzer/views/ios/ipa.py](mobsf/StaticAnalyzer/views/ios/ipa.py)
- [mobsf/signatures/exodus_trackers](mobsf/signatures/exodus_trackers)
- [mobsf/signatures/maltrail-malware-domains.txt](mobsf/signatures/maltrail-malware-domains.txt)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [mobsf/templates/general/tasks.html](mobsf/templates/general/tasks.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [setup.bat](setup.bat)
- [setup.sh](setup.sh)
- [tox.ini](tox.ini)

</details>



This page covers MobSF's overall system architecture: the Django web framework foundation, URL routing, the `MOBSF_HOME` data directory layout, settings and configuration override mechanism, the async task system (Django Q), and the Docker multi-service deployment topology.

For installation and startup procedures, see [Installation and Setup](#1.1). For first-time usage, see [Getting Started](#1.3). For the static and dynamic analysis subsystems, see [Static Analysis](#2) and [Dynamic Analysis](#3). For REST API details, see [API Reference](#4).

---

## Django Application Foundation

MobSF is built on the Django web framework. The WSGI entry point is `mobsf.MobSF.wsgi.application`, declared via `WSGI_APPLICATION` in `settings.py`. Django's built-in admin interface is disabled; MobSF implements its own authentication and role-based access control.

### Installed Apps

| Django App | Package Path | Role |
|-----------|-------------|------|
| `django_q` | `django_q` | Async task queue (ORM-backed broker) |
| `StaticAnalyzer` | `mobsf.StaticAnalyzer` | Static analysis models, views, rules |
| `DynamicAnalyzer` | `mobsf.DynamicAnalyzer` | Dynamic analysis views and tools |
| `MobSF` | `mobsf.MobSF` | Core routing, home views, auth, settings |
| `MalwareAnalyzer` | `mobsf.MalwareAnalyzer` | Malware domain checks, tracker detection |

**Diagram: Application Module Structure**

```mermaid
graph TD
    wsgi["mobsf.MobSF.wsgi.application"] --> app["Django Application"]
    app --> urls["mobsf.MobSF.urls (ROOT_URLCONF)"]
    app --> settings["mobsf.MobSF.settings + config.py"]
    app --> mw["Middleware Stack"]
    urls --> homeviews["mobsf.MobSF.views.home"]
    urls --> authviews["mobsf.MobSF.views.authentication / saml2"]
    urls --> apiviews["mobsf.MobSF.views.api (api_static_analysis, api_android_dynamic_analysis, api_ios_dynamic_analysis)"]
    urls --> saviews["mobsf.StaticAnalyzer.views (android, ios, windows)"]
    urls --> daviews["mobsf.DynamicAnalyzer.views (android, ios)"]
    urls --> asyncviews["mobsf.StaticAnalyzer.views.common.async_task"]
```

Sources: `mobsf/MobSF/settings.py:182-214`, `mobsf/MobSF/urls.py:1-50`

---

## URL Routing

The URL router root is `mobsf/MobSF/urls.py` (set as `ROOT_URLCONF`). Routes split into two groups:

- **REST API routes** — always registered, all prefixed `/api/v1/`
- **Web UI routes** — registered only when `settings.API_ONLY == '0'` (the default)

`API_ONLY` is controlled by the `MOBSF_API_ONLY` environment variable.

**Diagram: URL Route Groups and View Modules**

```mermaid
graph LR
    Request["HTTP Request"] --> Router["mobsf.MobSF.urls"]
    Router --> RESTAPI["REST API (always active)"]
    Router --> WebUI["Web UI (API_ONLY == 0)"]
    RESTAPI --> SAapi["api_static_analysis\n/api/v1/upload\n/api/v1/scan\n/api/v1/report_json\n/api/v1/download_pdf\n/api/v1/scorecard"]
    RESTAPI --> DAapi["api_android_dynamic_analysis\n/api/v1/dynamic/\n/api/v1/android/\n/api/v1/frida/"]
    RESTAPI --> iOSapi["api_ios_dynamic_analysis\n/api/v1/ios/"]
    WebUI --> HomeUI["home.index /\nhome.Upload.as_view /upload/\nhome.recent_scans /recent_scans/"]
    WebUI --> SAweb["android_sa.static_analyzer\n/static_analyzer/checksum/\nios_sa.static_analyzer_ios\n/static_analyzer_ios/checksum/"]
    WebUI --> AsyncUI["async_task.list_tasks /tasks"]
    WebUI --> AuthUI["authentication.login_view /login/\nsaml2.saml_login /sso/"]
```

### Key URL Patterns

| URL Pattern | View Handler | Notes |
|-------------|-------------|-------|
| `/api/v1/upload` | `api_sz.api_upload` | File upload via REST |
| `/api/v1/scan` | `api_sz.api_scan` | Trigger or retrieve a scan |
| `/api/v1/report_json` | `api_sz.api_json_report` | Full JSON report export |
| `/api/v1/download_pdf` | `api_sz.api_pdf_report` | PDF via wkhtmltopdf |
| `/api/v1/tasks` | `api_sz.api_tasks` | Task queue status (REST) |
| `/static_analyzer/<checksum>/` | `android_sa.static_analyzer` | Android static analysis view |
| `/static_analyzer_ios/<checksum>/` | `ios_sa.static_analyzer_ios` | iOS static analysis view |
| `/tasks` | `async_task.list_tasks` | Async task queue (web UI) |
| `/sso/`, `/sso/acs/` | `saml2.saml_login`, `saml2.saml_acs` | SAML2 SSO (always active) |

Sources: `mobsf/MobSF/urls.py:57-260`, `mobsf/MobSF/settings.py:127`

---

## MOBSF_HOME Directory Structure

`MOBSF_HOME` is MobSF's runtime data root. It defaults to `~/.MobSF` when `USE_HOME = True` (the default). It can be overridden with the `MOBSF_HOME_DIR` environment variable. The directory tree is created by `get_mobsf_home()` in `mobsf/MobSF/init.py`.

**Diagram: MOBSF_HOME Layout with Setting Names**

```mermaid
graph TD
    HOME["MOBSF_HOME (~/.MobSF)"]
    HOME --> UPLD["uploads/ (UPLD_DIR)"]
    HOME --> DWD["downloads/ (DWD_DIR)"]
    HOME --> SCR["screen/ (SCREEN_DIR)"]
    HOME --> TOOLS["tools/ (DOWNLOADED_TOOLS_DIR)"]
    HOME --> SIG["signatures/ (SIGNATURE_DIR)"]
    HOME --> CFG["config.py (user overrides)"]
    HOME --> SEC["secret (SECRET_FILE)"]
    HOME --> SQLITE["db.sqlite3 (DB_DIR)"]
    HOME --> LOG["debug.log"]
    UPLD --> MD5["per-scan subdirectory by MD5 hash"]
    SIG --> EXODUS["exodus_trackers"]
    SIG --> MALTRAIL["maltrail-malware-domains.txt"]
```

| Setting | Resolved Path | Purpose |
|---------|-------------|---------|
| `MOBSF_HOME` | `~/.MobSF/` | Root data directory |
| `UPLD_DIR` | `MOBSF_HOME/uploads/` | Uploaded app binaries (one subdirectory per MD5) |
| `DWD_DIR` | `MOBSF_HOME/downloads/` | Generated reports, decompiled sources |
| `SCREEN_DIR` | `MOBSF_HOME/downloads/screen/` | Dynamic analysis screenshots |
| `DOWNLOADED_TOOLS_DIR` | `MOBSF_HOME/tools/` | Externally downloaded tools (JADX, Frida server) |
| `SIGNATURE_DIR` | `MOBSF_HOME/signatures/` | Malware domain lists, Exodus tracker DB |
| `DB_DIR` | `MOBSF_HOME/db.sqlite3` | Default SQLite database |
| `SECRET_FILE` | `MOBSF_HOME/secret` | Source of `SECRET_KEY`; `sha256(secret)` = REST API key |

Sources: `mobsf/MobSF/settings.py:29-47`, `mobsf/MobSF/init.py:119-158`

---

## Settings and Configuration

### Two-Layer Configuration

MobSF uses a two-layer override system:

1. **`mobsf/MobSF/settings.py`** — primary file with all defaults.
2. **`~/.MobSF/config.py`** — user-editable override file. Auto-generated on first run by `create_user_conf()` by extracting the `^CONFIG-START^` ... `^CONFIG-END^` block from `settings.py`.

At startup, `settings.py` merges `config.py` into its own namespace via `load_source()`:

[mobsf/MobSF/settings.py:49-61]()

Any variable defined in `config.py` overrides the corresponding default. Users should edit `~/.MobSF/config.py`, not `settings.py` directly.

### Key Environment Variables

Settings in `config.py` generally accept environment variable overrides for Docker and CI use:

| Environment Variable | Default | Effect |
|---------------------|---------|--------|
| `MOBSF_HOME_DIR` | `~/.MobSF` | Override data directory root |
| `MOBSF_SECRET_KEY` | Auto-generated | Django secret key |
| `MOBSF_API_KEY` | Derived from `secret` file | REST API authentication key |
| `MOBSF_API_ONLY` | `0` | `1` disables all web UI routes |
| `MOBSF_DEBUG` | `0` | Enable Django debug mode |
| `MOBSF_DISABLE_AUTHENTICATION` | unset | `1` disables login requirement |
| `MOBSF_ASYNC_ANALYSIS` | `0` | `1` enables Django Q async scanning |
| `MOBSF_ASYNC_WORKERS` | `2` | Number of Django Q worker processes |
| `MOBSF_ASYNC_ANALYSIS_TIMEOUT` | `60` | Minutes before a queued scan times out |
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_HOST` | unset | Switches to PostgreSQL backend |
| `TIME_ZONE` | `UTC` | Django timezone setting |
| `MOBSF_RATELIMIT` | `7/m` | Rate limit for web endpoints |

### Database Backend Selection

`settings.py` selects between SQLite and PostgreSQL at startup:

[mobsf/MobSF/settings.py:153-174]()

If `POSTGRES_USER`, `POSTGRES_PASSWORD` (or `POSTGRES_PASSWORD_FILE`), and `POSTGRES_HOST` are all set, `django.db.backends.postgresql_psycopg2` is used. Otherwise SQLite at `DB_DIR` is used. Docker secrets (`*_FILE` variants) are supported for the password.

Sources: `mobsf/MobSF/settings.py:48-64`, `mobsf/MobSF/init.py:61-80`

---

## Initialization Sequence

`first_run()` in `mobsf/MobSF/init.py` is called by `settings.py` on every startup. It is idempotent — on first run it bootstraps the database and generates secret keys; on subsequent runs it returns the existing secret key immediately.

**Diagram: Startup Sequence (first_run and create_user_conf)**

```mermaid
sequenceDiagram
    participant S as "settings.py"
    participant I as "init.py:first_run()"
    participant C as "init.py:create_user_conf()"
    participant DB as "Database"
    participant T as "tools_download.py:install_jadx()"

    S->>I: "first_run(SECRET_FILE, BASE_DIR, MOBSF_HOME)"
    alt "MOBSF_SECRET_KEY env set"
        I-->>S: "return env value"
    else "secret file exists"
        I-->>S: "return file contents"
    else "first run"
        I->>I: "get_random() → write to SECRET_FILE"
        I->>DB: "make_migrations() + migrate() + create_roles"
        I->>T: "install_jadx() [background thread]"
        I-->>S: "return new secret_key"
    end
    S->>C: "create_user_conf() if config.py absent"
    S->>S: "load_source('user_settings', config.py)"
```

Sources: `mobsf/MobSF/init.py:32-80`, `mobsf/MobSF/settings.py:48-64`

---

## Async Task System (Django Q)

### Overview

By default, scans run synchronously within the Django request/response cycle. Setting `MOBSF_ASYNC_ANALYSIS=1` switches to asynchronous scanning via `django-q2`.

Django Q is configured with `'orm': 'default'`, meaning it uses the application database as its task broker — no separate Redis or RabbitMQ instance is required. The task queue is named `scan_queue`.

### Q_CLUSTER Configuration

From `mobsf/MobSF/settings.py:351-363`:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `name` | `'scan_queue'` | Cluster identifier |
| `workers` | `MOBSF_ASYNC_WORKERS` env (default `2`) | Parallel worker processes |
| `timeout` | `ASYNC_ANALYSIS_TIMEOUT × 60` seconds | Per-task wall-clock limit |
| `retry` | `timeout + 100` seconds | Retry window |
| `orm` | `'default'` | ORM-backed broker using the Django database |
| `max_attempts` | `1` | No automatic retries on failure |
| `save_limit` | `-1` | Retain all task records |
| `ack_failures` | `True` | Acknowledge failed tasks to prevent re-queue |

`QUEUE_MAX_SIZE = 100` caps the number of tasks that can be queued at once.

### Task Lifecycle

`async_analysis()` in `mobsf/StaticAnalyzer/views/common/async_task.py` wraps `django_q.tasks.async_task()` with deduplication logic: if a scan for the same `checksum` was completed or enqueued within the last `ASYNC_ANALYSIS_TIMEOUT` minutes, no new task is submitted.

**Diagram: EnqueuedTask State Transitions**

```mermaid
stateDiagram-v2
    [*] --> ScanQueued : "async_analysis() calls async_task()"
    ScanQueued --> Started : "mark_task_started()"
    Started --> Success : "mark_task_completed(status=Success)"
    Started --> Failed : "mark_task_completed(status=Failed)"
    Started --> ScanTimeout : "detect_timeout() via post_execute signal"
    Success --> [*]
    Failed --> [*]
    ScanTimeout --> [*]
```

| Symbol | Location | Role |
|--------|----------|------|
| `async_analysis()` | `async_task.py:49` | Deduplicates and submits scan tasks |
| `mark_task_started()` | `async_task.py` | Writes `Started` status to `EnqueuedTask` |
| `mark_task_completed()` | `async_task.py` | Writes `Success` or `Failed` to `EnqueuedTask` |
| `detect_timeout()` | `async_task.py:36` | `@receiver(post_execute)` signal; writes `Scan Timeout` |
| `list_tasks` | `async_task.py` | View for `/tasks` (web) and `/api/v1/tasks` (REST) |
| `EnqueuedTask` | `StaticAnalyzer/models.py` | ORM model tracking task state, checksum, timestamps |

For integration details with the scan pipeline, see [Asynchronous Analysis](#2.6).

Sources: `mobsf/StaticAnalyzer/views/common/async_task.py:1-130`, `mobsf/MobSF/settings.py:349-364`

---

## Docker Multi-Service Deployment

The production Docker deployment is defined in `docker/docker-compose.yml` and runs four services on a shared internal network (`mobsf_network`).

**Diagram: Docker Service Topology**

```mermaid
graph TD
    Client["Client (Browser / API)"]

    subgraph "mobsf_network"
        Nginx["nginx service\ndocker/nginx.conf\nExposes ports 80, 443\nupstream: mobsf:8000 + mobsf:1337"]
        MobSF["mobsf service\nscripts/entrypoint.sh\nGunicorn on :8000\nmitmproxy on :1337"]
        DjangoQ["djangoq service\nmanage.py qcluster\nDjango Q worker"]
        Postgres["postgres service\npostgres:14\nInternal port 5432"]
    end

    Volume["$HOME/MobSF/ (bind mount)\nMOBSF_HOME shared by mobsf + djangoq"]

    Client --> Nginx
    Nginx -->|"proxy_pass mobsf_upstream"| MobSF
    MobSF <-->|"ORM / Django Q broker"| Postgres
    DjangoQ <-->|"ORM / Django Q broker"| Postgres
    MobSF <--> Volume
    DjangoQ <--> Volume
```

### Service Summary

| Service | Image | Ports | Startup Command | Role |
|---------|-------|-------|----------------|------|
| `nginx` | `nginx:latest` | 80, 443 | default | Reverse proxy; enforces `client_max_body_size 256M` |
| `mobsf` | Built from `Dockerfile` | 8000, 1337 (internal) | `scripts/entrypoint.sh` | Django app (Gunicorn) + mitmproxy |
| `djangoq` | Same as `mobsf` | — | `manage.py qcluster` | Django Q async worker |
| `postgres` | `postgres:14` | 5432 (internal) | default | PostgreSQL; data persisted at `$HOME/MobSF/postgresql_data` |

The `mobsf` and `djangoq` services use the **same Docker image** but different startup commands. Both mount `$HOME/MobSF/` as a shared volume for uploads, downloads, and tool storage. The database is shared via PostgreSQL, which also acts as the Django Q task broker.

The Nginx `upstream` block (`mobsf_upstream` in `docker/nginx.conf`) includes both `mobsf:8000` (web app) and `mobsf:1337` (network capture proxy), making both accessible through the single Nginx front door.

The `MOBSF_PLATFORM=docker` environment variable (set in `Dockerfile`) enables Docker-specific networking helpers in `utils.py` — specifically `docker_translate_localhost()` and `docker_translate_proxy_ip()` — which rewrite `127.0.0.1` to `host.docker.internal` for ADB and proxy connectivity.

A Docker Swarm deployment variant is available at `docker/docker-compose_swarm.yml` using the same four-service topology with Swarm deploy constraints.

Sources: `docker/docker-compose.yml:1-60`, `docker/nginx.conf:1-20`, `Dockerfile:12-99`, `mobsf/MobSF/utils.py:383-413`

---

## Middleware Stack

The active `MIDDLEWARE` tuple (from `mobsf/MobSF/settings.py:206-212`) is processed in this order for every request:

| Order | Middleware Class | Purpose |
|-------|-----------------|---------|
| 1 | `mobsf.MobSF.views.api.api_middleware.RestApiAuthMiddleware` | Validates `Authorization` / `X-Mobsf-Api-Key` header for `/api/v1/` routes |
| 2 | `django.contrib.sessions.middleware.SessionMiddleware` | Session-based auth for the web UI |
| 3 | `django.contrib.auth.middleware.AuthenticationMiddleware` | Attaches `request.user` |
| 4 | `django.contrib.messages.middleware.MessageMiddleware` | Flash messages for the web UI |

Static file serving uses `whitenoise.storage.CompressedStaticFilesStorage` (`STATICFILES_STORAGE`), which compresses and serves static assets directly from the Django process without a separate static file server.

Sources: `mobsf/MobSF/settings.py:196-244`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/mobsf-test.yml](.github/workflows/mobsf-test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/signatures/exodus_trackers](mobsf/signatures/exodus_trackers)
- [mobsf/signatures/maltrail-malware-domains.txt](mobsf/signatures/maltrail-malware-domains.txt)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [setup.bat](setup.bat)
- [setup.sh](setup.sh)
- [tox.ini](tox.ini)

</details>



This page covers the first-use workflow for MobSF: logging in, uploading a mobile app binary for analysis, reading a scan report, using the recent scans dashboard, and making a first REST API call. It assumes MobSF is already installed and running. For installation procedures, see [Installation and Setup](#1.1). For architecture context, see [Architecture](#1.2).

---

## Accessing the Web UI

After starting MobSF (default port `8000`), navigate to `http://localhost:8000/` in a browser.

**Default credentials**

| Field    | Value   |
|----------|---------|
| Username | `mobsf` |
| Password | `mobsf` |

These are set via `DJANGO_SUPERUSER_USERNAME` and `DJANGO_SUPERUSER_PASSWORD` environment variables in [Dockerfile:26]() and [setup.sh:51-52]().

Authentication can be disabled entirely by setting `MOBSF_DISABLE_AUTHENTICATION=1`, which is used in CI/CD scenarios. See [mobsf/MobSF/settings.py:369]().

---

## Uploading an App for Analysis

The home route (`/`) is handled by `home.index` [mobsf/MobSF/views/home.py:71-86](). It renders the upload form and provides the browser with the list of accepted MIME types and file extensions.

**Supported file types**

| Platform | Extensions |
|----------|------------|
| Android  | `apk`, `xapk`, `apks`, `aab`, `jar`, `aar`, `so`, `zip` |
| iOS      | `ipa`, `dylib`, `.a` |
| Windows  | `appx` |

Defined in [mobsf/MobSF/settings.py:118-123]().

**Upload limits** (from [mobsf/MobSF/settings.py:246-250]()):

| Limit | Value |
|-------|-------|
| Max upload size | 256 MB |
| Max single uncompressed file | 400 MB |
| Max total uncompressed size | 3 GB |

### What Happens After Upload

The file is POSTed to `/upload/`, handled by `Upload.as_view` → `Upload.upload_html()` [mobsf/MobSF/views/home.py:99-145](). The `Upload` class:

1. Validates the form (`UploadFileForm`).
2. Detects the file type via `FileType`.
3. Delegates to `Scanning` (e.g., `scanning.scan_apk()`, `scanning.scan_ipa()`).
4. Returns a JSON response containing `{"hash": "<md5>", "scan_type": "...", "file_name": "...", "status": "ok"}`.

The browser uses the returned hash to redirect to the appropriate report URL.

**Web UI Upload and Routing Flow**

```mermaid
flowchart TD
    A["Browser POSTs to /upload/"] --> B["Upload.as_view()"]
    B --> C["Upload.upload_html()"]
    C --> D{"FileType detection"}
    D -->|"is_apk()"| E["Scanning.scan_apk()"]
    D -->|"is_ipa()"| F["Scanning.scan_ipa()"]
    D -->|"is_xapk()"| G["Scanning.scan_xapk()"]
    D -->|"is_aab()"| H["Scanning.scan_aab()"]
    D -->|"unsupported"| I["Error: File format not Supported"]
    E --> J["RecentScansDB entry created"]
    F --> J
    G --> J
    H --> J
    J --> K["JSON response with MD5 hash"]
    K --> L{"Analyzer route"}
    L -->|"Android"| M["/static_analyzer/checksum/"]
    L -->|"iOS"| N["/static_analyzer_ios/checksum/"]
    L -->|"Windows"| O["/static_analyzer_windows/checksum/"]
```

Sources: [mobsf/MobSF/views/home.py:89-192](), [mobsf/MobSF/views/scanning.py](), [mobsf/MobSF/urls.py:213-228]()

---

## Understanding Scan Results

After upload, MobSF redirects the browser to the static report page. The report contains findings from all analysis sub-modules. The page layout depends on the platform.

**Common sections across platforms**

| Section | Content |
|---------|---------|
| App Info | Package name, version, file hashes (MD5, SHA1, SHA256), icon |
| Permissions | Declared permissions with risk classification |
| Certificate / Binary Info | Signing scheme, hardening flags |
| Code Analysis | SAST findings with severity, CWE, OWASP mapping |
| Manifest Analysis (Android) | Exported components, security misconfigurations |
| Network Security | Domains, URLs, Firebase checks |
| Malware / Tracker Detection | Matched malware domains, tracker SDKs, VirusTotal |

For detailed descriptions of each analysis module, see [Static Analysis](#2) and its sub-pages.

### Scan Progress

While a scan is running, live status can be polled via:

```
POST /status/
Body: hash=<md5>
```

Handled by `home.scan_status` [mobsf/MobSF/views/home.py:384-400](), which reads `RecentScansDB.SCAN_LOGS` for the given hash and returns the incremental log. This is used by the browser to show a live progress indicator.

### Report Actions

From the report page you can:

- **Download PDF** — rendered via `wkhtmltopdf`. Route: `/api/v1/download_pdf` or the PDF button in the UI.
- **Download JSON** — full machine-readable report via `/api/v1/report_json`.
- **View Source** — decompiled/extracted source via `/view_file/` (Android) or `/view_file_ios/` (iOS).
- **Rescan** — append `?rescan=1` to the report URL to force re-analysis.
- **AppSec Scorecard** — a summarized security score dashboard at `/appsec/<checksum>/`.

---

## Recent Scans Dashboard

The recent scans page at `/recent_scans/` is handled by `home.recent_scans` [mobsf/MobSF/views/home.py:271-318](). It queries `RecentScansDB` ordered by `-TIMESTAMP` with a default page size of 10.

### Dashboard Columns

| Column | Source |
|--------|--------|
| APP | Icon, app name, version, package name from `StaticAnalyzerAndroid` / `StaticAnalyzerIOS` |
| FILE | Original file name from `RecentScansDB.FILE_NAME` |
| TYPE | Inferred from file extension |
| HASH | `RecentScansDB.MD5` |
| SCAN DATE | `RecentScansDB.TIMESTAMP` |
| ACTIONS | PDF, Rescan, Scorecard, Static Report, Dynamic Report (if available), Delete |

The Dynamic Report button is only enabled when a dynamic analysis has been completed (checked by presence of `logcat.txt` or `mobsf_dump_file.txt` in the upload directory).

### Searching Scans

The search bar (or `/search?query=...`) is handled by `home.search` [mobsf/MobSF/views/home.py:342-366](). It accepts:

- MD5 hash (exact match against `RecentScansDB.MD5`)
- App name, package name, or file name (case-insensitive substring match via `find_checksum`)

On a match it redirects directly to the scan report.

### Comparing Two Scans

From the recent scans page, select two scans and use the compare action. The comparison endpoint is `/api/v1/compare` and the view is rendered at `/compare/<hash1>/<hash2>/`.

### Async Scan Queue

If `MOBSF_ASYNC_ANALYSIS=1` is set, scans are queued through Django Q. The task queue status is visible at `/tasks`, handled by `async_task.list_tasks`. This is linked from the Recent Scans page when async mode is active.

---

## Finding Your REST API Key

The API key is required to authenticate all REST API calls.

**Resolution order** (from `api_key()` in [mobsf/MobSF/init.py:193-214]()):

1. Docker secret file pointed to by `MOBSF_API_KEY_FILE` environment variable
2. `MOBSF_API_KEY` environment variable
3. Derived: `SHA256(~/.MobSF/secret)` — the secret file created on first run

**How to find it:**

- **Console output**: The key is printed to stdout on every startup by `print_version()` in [mobsf/MobSF/utils.py:111-143]() as `REST API Key: <value>`.
- **Web UI**: Visible at `/api_docs` for users with the `Maintainer` role or staff status. Handled by `home.api_docs` [mobsf/MobSF/views/home.py:194-211]().

**API Key Resolution Flow**

```mermaid
flowchart TD
    A["api_key(home_dir) called"] --> B{"MOBSF_API_KEY_FILE set?"}
    B -->|"Yes"| C["Read from Docker secret file"]
    B -->|"No"| D{"MOBSF_API_KEY env set?"}
    D -->|"Yes"| E["Return env variable value"]
    D -->|"No"| F["Read ~/.MobSF/secret file"]
    F --> G["Return SHA256(secret_file_bytes)"]
    C --> H["Return secret file contents"]
```

Sources: [mobsf/MobSF/init.py:193-214](), [mobsf/MobSF/utils.py:116-125]()

---

## Making Your First REST API Call

All REST API endpoints are under `/api/v1/`. Authentication is passed in the `Authorization` HTTP header.

The complete two-step workflow is: **upload** (to get a hash), then **scan** (to trigger analysis with that hash).

### Step 1 — Upload a File

```
POST /api/v1/upload
Header: Authorization: <api_key>
Body (multipart): file=@/path/to/app.apk
```

**Response:**

```json
{
  "status": "ok",
  "hash": "d41d8cd98f00b204e9800998ecf8427e",
  "scan_type": "apk",
  "file_name": "app.apk"
}
```

Handled by `api_sz.api_upload` → `Upload.upload_api()` [mobsf/MobSF/views/home.py:147-160]().

### Step 2 — Trigger Scan

```
POST /api/v1/scan
Header: Authorization: <api_key>
Body: hash=d41d8cd98f00b204e9800998ecf8427e&scan_type=apk&file_name=app.apk&re_scan=0
```

Returns the full JSON analysis report. Handled by `api_sz.api_scan`.

### Step 3 — Retrieve Results

| Action | Endpoint | Method |
|--------|----------|--------|
| Full JSON report | `/api/v1/report_json` | POST, `hash=<md5>` |
| PDF report | `/api/v1/download_pdf` | POST, `hash=<md5>` |
| AppSec scorecard | `/api/v1/scorecard` | POST, `hash=<md5>` |
| Recent scans list | `/api/v1/scans` | GET, optional `page=<n>` |
| Scan logs (live) | `/api/v1/scan_logs` | POST, `hash=<md5>` |
| Delete scan | `/api/v1/delete_scan` | POST, `hash=<md5>` |

**REST API Workflow — Code Entity Mapping**

```mermaid
sequenceDiagram
    participant C as "API Client"
    participant M as "RestApiAuthMiddleware"
    participant U as "api_sz.api_upload"
    participant S as "api_sz.api_scan"
    participant R as "api_sz.api_json_report"
    participant DB as "RecentScansDB"

    C->>M: "POST /api/v1/upload (Authorization: <key>)"
    M->>U: "Validated request"
    U->>DB: "add_to_recent_scan()"
    U-->>C: "{hash, scan_type, file_name, status}"
    C->>M: "POST /api/v1/scan (hash=<md5>)"
    M->>S: "Validated request"
    S->>DB: "static_analyzer() or static_analyzer_ios()"
    S-->>C: "Full scan results JSON"
    C->>M: "POST /api/v1/report_json (hash=<md5>)"
    M->>R: "Validated request"
    R-->>C: "Report JSON"
```

Sources: [mobsf/MobSF/views/api/api_static_analysis.py](), [mobsf/MobSF/urls.py:85-101](), [mobsf/MobSF/views/home.py:147-160]()

### API-Only Mode

Setting `MOBSF_API_ONLY=1` disables all web UI routes, keeping only `/api/v1/*` endpoints active. This is controlled in [mobsf/MobSF/settings.py:127]() and enforced in [mobsf/MobSF/urls.py:181-182]().

---

## Key URL to View Function Reference

| URL Pattern | View Function | Module |
|-------------|---------------|--------|
| `/` | `home.index` | `mobsf/MobSF/views/home.py` |
| `/upload/` | `home.Upload.as_view` | `mobsf/MobSF/views/home.py` |
| `/recent_scans/` | `home.recent_scans` | `mobsf/MobSF/views/home.py` |
| `/api_docs` | `home.api_docs` | `mobsf/MobSF/views/home.py` |
| `/search` | `home.search` | `mobsf/MobSF/views/home.py` |
| `/status/` | `home.scan_status` | `mobsf/MobSF/views/home.py` |
| `/tasks` | `async_task.list_tasks` | `mobsf/StaticAnalyzer/views/common/async_task.py` |
| `/static_analyzer/<checksum>/` | `android_sa.static_analyzer` | `mobsf/StaticAnalyzer/views/android/static_analyzer.py` |
| `/static_analyzer_ios/<checksum>/` | `ios_sa.static_analyzer_ios` | `mobsf/StaticAnalyzer/views/ios/static_analyzer.py` |
| `/appsec/<checksum>/` | `appsec` view | `mobsf/StaticAnalyzer/views/common/appsec.py` |

Sources: [mobsf/MobSF/urls.py:57-260]()

---

## Next Steps

- For details on what MobSF extracts from Android APKs, see [Android Static Analysis](#2.1).
- For iOS IPA analysis, see [iOS Static Analysis](#2.2).
- For the complete REST API reference, see [API Reference](#4) and [Static Analysis APIs](#4.1).
- For integrating MobSF into a CI/CD pipeline, the `mobsfscan` tool and REST API are the primary mechanisms; see [CI/CD Pipeline](#5.2).

---

# Page: Static Analysis

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/models.py](mobsf/StaticAnalyzer/models.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/code_analysis.py](mobsf/StaticAnalyzer/views/android/code_analysis.py)
- [mobsf/StaticAnalyzer/views/android/db_interaction.py](mobsf/StaticAnalyzer/views/android/db_interaction.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/android/so.py](mobsf/StaticAnalyzer/views/android/so.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/common/appsec.py](mobsf/StaticAnalyzer/views/common/appsec.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py](mobsf/StaticAnalyzer/views/ios/db_interaction.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [mobsf/templates/pdf/android_report.html](mobsf/templates/pdf/android_report.html)
- [mobsf/templates/pdf/ios_report.html](mobsf/templates/pdf/ios_report.html)
- [mobsf/templates/static_analysis/android_binary_analysis.html](mobsf/templates/static_analysis/android_binary_analysis.html)
- [mobsf/templates/static_analysis/android_source_analysis.html](mobsf/templates/static_analysis/android_source_analysis.html)
- [mobsf/templates/static_analysis/ios_binary_analysis.html](mobsf/templates/static_analysis/ios_binary_analysis.html)
- [mobsf/templates/static_analysis/ios_source_analysis.html](mobsf/templates/static_analysis/ios_source_analysis.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



Static Analysis in the Mobile Security Framework (MobSF) involves examining mobile application binaries or source code without executing them. This page documents the static analysis capabilities, workflow, and architecture of MobSF. For information about dynamic analysis, see [Dynamic Analysis](#3).

## Overview

MobSF's static analyzer examines mobile applications to identify security vulnerabilities, privacy concerns, and potential malware. It supports multiple platforms and file formats including:

- **Android**: APK, AAB, JAR, AAR, SO files, and zipped source code
- **iOS**: IPA, DYLIB, A files, and zipped source code
- **Windows**: APPX files

Static analysis extracts app information, analyzes app components, identifies security issues, and generates comprehensive reports.

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:50-133](), [mobsf/StaticAnalyzer/views/ios/static_analyzer.py:36-102](), [mobsf/StaticAnalyzer/views/windows/windows.py:68-183]()

## Static Analysis Architecture

The static analysis process follows a structured workflow from file submission to report generation. The following diagram illustrates the high-level architecture and workflow of the static analysis system:

### Static Analysis Workflow

```mermaid
flowchart TD
    subgraph "User Interaction"
        Upload["File Upload"]
        API["REST API"]
        WebUI["Web UI"]
    end
    
    subgraph "File Processing"
        FileType["File Type Detection"]
        Extraction["File Extraction & Preparation"]
    end
    
    subgraph "Platform-Specific Analysis"
        AndroidAnalysis["Android Analysis"]
        iOSAnalysis["iOS Analysis"]
        WindowsAnalysis["Windows Analysis"]
    end
    
    subgraph "Analysis Components"
        ManifestAnalysis["Manifest/Info.plist Analysis"]
        CodeAnalysis["Code Analysis"]
        BinaryAnalysis["Binary Analysis"]
        CertAnalysis["Certificate Analysis"]
        PermissionAnalysis["Permission Analysis"]
        TrackerAnalysis["Tracker Analysis"]
        MalwareAnalysis["Malware Analysis"]
    end
    
    subgraph "Results Processing"
        DBStorage["Database Storage"]
        ReportGeneration["Report Generation"]
        ScoreCalculation["Security Score Calculation"]
    end
    
    Upload --> FileType
    API --> FileType
    WebUI --> FileType
    
    FileType --> Extraction
    
    Extraction --> AndroidAnalysis
    Extraction --> iOSAnalysis
    Extraction --> WindowsAnalysis
    
    AndroidAnalysis --> ManifestAnalysis
    AndroidAnalysis --> CodeAnalysis
    AndroidAnalysis --> BinaryAnalysis
    AndroidAnalysis --> CertAnalysis
    AndroidAnalysis --> PermissionAnalysis
    AndroidAnalysis --> TrackerAnalysis
    AndroidAnalysis --> MalwareAnalysis
    
    iOSAnalysis --> ManifestAnalysis
    iOSAnalysis --> CodeAnalysis
    iOSAnalysis --> BinaryAnalysis
    iOSAnalysis --> PermissionAnalysis
    iOSAnalysis --> TrackerAnalysis
    iOSAnalysis --> MalwareAnalysis
    
    WindowsAnalysis --> BinaryAnalysis
    WindowsAnalysis --> MalwareAnalysis
    
    ManifestAnalysis --> DBStorage
    CodeAnalysis --> DBStorage
    BinaryAnalysis --> DBStorage
    CertAnalysis --> DBStorage
    PermissionAnalysis --> DBStorage
    TrackerAnalysis --> DBStorage
    MalwareAnalysis --> DBStorage
    
    DBStorage --> ReportGeneration
    DBStorage --> ScoreCalculation
    
    ReportGeneration --> PDFReport["PDF Report"]
    ReportGeneration --> JSONReport["JSON Report"]
    ReportGeneration --> WebReport["Web Report"]
    
    ScoreCalculation --> AppSecDashboard["AppSec Dashboard"]
```

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:50-133](), [mobsf/StaticAnalyzer/views/ios/static_analyzer.py:36-102](), [mobsf/StaticAnalyzer/models.py:16-186]()

## File Type Handling

The static analyzer first identifies the file type and routes it to the appropriate analyzer. This routing is handled by platform-specific entry point functions.

```mermaid
flowchart TD
    subgraph "Entry Points"
        StaticAnalyzerAndroid["static_analyzer(request, checksum)"]
        StaticAnalyzeriOS["static_analyzer_ios(request, checksum)"]
        StaticAnalyzerWindows["staticanalyzer_windows(request, checksum)"]
    end
    
    subgraph "Android File Handlers"
        APK["apk_analysis()"]
        JAR["jar_analysis()"]
        AAR["aar_analysis()"]
        SO["so_analysis()"]
        SRC["src_analysis()"]
        XAPK["handle_xapk()"]
        SplitAPK["handle_split_apk()"]
        AAB["handle_aab()"]
    end
    
    subgraph "iOS File Handlers"
        IPA["ipa_analysis()"]
        DYLIB["dylib_analysis()"]
        A["a_analysis()"]
        iOSSRC["ios_analysis()"]
    end
    
    subgraph "Windows File Handler"
        APPX["windows_binary_analysis"]
    end
    
    StaticAnalyzerAndroid -->|APK| APK
    StaticAnalyzerAndroid -->|JAR| JAR
    StaticAnalyzerAndroid -->|AAR| AAR
    StaticAnalyzerAndroid -->|SO| SO
    StaticAnalyzerAndroid -->|ZIP| SRC
    StaticAnalyzerAndroid -->|XAPK| XAPK
    StaticAnalyzerAndroid -->|APKS| SplitAPK
    StaticAnalyzerAndroid -->|AAB| AAB
    
    XAPK --> APK
    SplitAPK --> APK
    AAB --> APK
    
    StaticAnalyzeriOS -->|IPA| IPA
    StaticAnalyzeriOS -->|DYLIB| DYLIB
    StaticAnalyzeriOS -->|A| A
    StaticAnalyzeriOS -->|ZIP/iOS| iOSSRC
    
    StaticAnalyzerWindows -->|APPX| APPX
```

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:50-133](), [mobsf/StaticAnalyzer/views/ios/static_analyzer.py:36-102](), [mobsf/StaticAnalyzer/views/windows/windows.py:68-183]()

## Analysis Process

The static analysis process consists of several key stages, each focusing on different aspects of the application:

### 1. File Extraction and Preparation

- Validates the file hash and ensures the file exists
- Extracts the file contents to a temporary directory
- Creates necessary structures for analysis

### 2. Platform-Specific Analysis

#### Android Analysis

For Android applications, the analyzer performs:

- APK/AAB/XAPK file extraction
- Manifest analysis
- Code analysis (Java/Kotlin)
- Certificate analysis
- Binary analysis (for native components)
- Permissions analysis
- API usage analysis
- Firebase configuration analysis
- Tracker detection

#### iOS Analysis

For iOS applications, the analyzer performs:

- IPA file extraction
- Info.plist analysis
- Binary analysis
- Code analysis (Swift/Objective-C)
- Permissions analysis
- Transport security analysis
- Tracker detection

#### Windows Analysis

For Windows applications, the analyzer performs:

- APPX file extraction
- XML manifest parsing
- Binary analysis
- Strings extraction and analysis

### 3. Database Storage

Analysis results are stored in the database with platform-specific models:

1. `StaticAnalyzerAndroid`: For Android analysis results
2. `StaticAnalyzerIOS`: For iOS analysis results
3. `StaticAnalyzerWindows`: For Windows analysis results

Each model stores comprehensive information about the analysis, including security findings, app metadata, and various analysis results.

Sources: [mobsf/StaticAnalyzer/models.py:34-160]()

## Analysis Components

### Manifest Analysis

Manifest analysis examines the application's manifest file (AndroidManifest.xml for Android or Info.plist for iOS) to extract crucial information such as:

- Package name/Bundle identifier
- App permissions
- Components (activities, services, receivers, providers)
- Intent filters
- URL schemes
- Minimum/target SDK versions
- Security configurations

For Android, this analysis also checks for security issues like:
- Exported components that could lead to unauthorized access
- Insecure network security configurations
- Insecure backup settings
- Missing security attributes

```mermaid
flowchart TD
    subgraph "Android Manifest Analysis"
        GetManifestFile["get_manifest_file()"]
        ParseManifest["get_parsed_manifest()"]
        ExtractData["extract_manifest_data()"]
        AnalyzeManifest["manifest_analysis()"]
    end
    
    GetManifestFile --> ParseManifest
    ParseManifest --> ExtractData
    ExtractData --> AnalyzeManifest
    
    AnalyzeManifest --> ManifestDataDic["man_data_dic: Activities, Services, etc."]
    AnalyzeManifest --> ManifestAnalysisDic["man_an_dic: Security Findings"]
```

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:30-326]()

### Certificate Analysis

Certificate analysis examines the code signing certificates to identify security issues like:

- Unsigned apps
- Debug certificates used in production apps
- Weak signing algorithms
- Certificate validity periods
- Signature verification

For Android, it also checks for Janus vulnerability by analyzing signature schemes (v1, v2, v3, v4).

```mermaid
flowchart TD
    subgraph "Certificate Analysis Process"
        GetCertData["get_cert_data() / apksigtool_cert()"]
        AnalyzeCert["cert_info()"]
    end
    
    GetCertData --> ExtractCertDetails["get_cert_details()"]
    GetCertData --> ExtractPubKeyDetails["get_pub_key_details()"]
    GetCertData --> GetSignatureVersions["get_signature_versions()"]
    
    ExtractCertDetails --> AnalyzeCert
    ExtractPubKeyDetails --> AnalyzeCert
    GetSignatureVersions --> AnalyzeCert
    
    AnalyzeCert --> Findings["certificate_findings"]
    AnalyzeCert --> Summary["certificate_summary"]
```

Sources: [mobsf/StaticAnalyzer/views/android/cert_analysis.py:45-419]()

### Code Analysis

Code analysis is a core component that searches for security vulnerabilities, API misuse, and insecure coding practices. It uses a rule-based SAST (Static Application Security Testing) engine to identify issues.

The code analysis process includes:

1. Analyzing source code files for security issues
2. Detecting API usage patterns
3. Mapping permissions to code usage
4. Extracting URLs, emails, and sensitive information
5. Firebase configuration analysis
6. Behavior analysis to detect potential malicious functionality

```mermaid
flowchart TD
    subgraph "Code Analysis Process"
        InitAnalysis["code_analysis()"]
        ReadFiles["sast.read_files()"]
        RunRules["sast.run_rules()"]
        APIAnalysis["API Analysis"]
        PermMapping["Permission Mapping"]
        NIAPScan["NIAP Scan"]
        ExtractURLs["Extract URLs and Emails"]
    end
    
    InitAnalysis --> ReadFiles
    ReadFiles --> RunRules
    ReadFiles --> APIAnalysis
    ReadFiles --> PermMapping
    ReadFiles --> NIAPScan
    ReadFiles --> ExtractURLs
    
    RunRules --> Findings["code_findings"]
    APIAnalysis --> APIResults["api_results"]
    PermMapping --> PermResults["perm_mappings"]
    NIAPScan --> NIAPResults["niap_results"]
    ExtractURLs --> URLResults["urls_emails_list"]
```

Sources: [mobsf/StaticAnalyzer/views/android/code_analysis.py:72-201]()

### Binary Analysis

Binary analysis examines the compiled binary components of an application, including:

- Native libraries (.so files for Android, dylibs for iOS)
- Shared libraries
- Executable binaries

The analysis identifies:
- Insecure functions
- Hardcoded secrets
- Missing security protections (ASLR, PIE, Stack Canaries)
- Symbols and strings that might reveal sensitive information

Sources: [mobsf/StaticAnalyzer/views/android/so.py:43-174]()

### Tracker Analysis

Tracker analysis identifies third-party tracking libraries and services in the application that might compromise user privacy. It compares code signatures and network endpoints against known trackers.

The system maintains a database of tracking libraries and their signatures to detect their presence in applications, helping identify potential privacy concerns.

### Malware Analysis

Malware analysis includes:

1. Domain analysis to identify communication with malicious servers
2. Permission analysis to identify potentially abused permissions
3. Behavioral analysis to detect malicious patterns
4. Optional VirusTotal integration for additional malware checks

## Rule-Based Analysis

The static analyzer uses a rule-based approach to identify security issues. Rules are defined in YAML files and processed by the SAST engine.

### SAST Engine

The SAST (Static Application Security Testing) engine processes files and applies rules to identify security issues. It supports:

1. Pattern matching using regular expressions
2. Multiple rule types and severity levels
3. Detailed metadata for each finding, including references and remediation advice

### Rule Structure

Rules are defined in YAML files with the following structure:

```yaml
- id: rule_id
  description: Description of the issue
  type: regex/choice
  pattern: |
    regular expression pattern
  severity: high/warning/info/good
  input_case: exact/lower
  cvss: CVSS score
  cwe: CWE ID
  owasp-mobile: OWASP Mobile Top 10 reference
  masvs: MASVS reference
  reference: External reference URL or description
```

The analyzer includes rule files for:
- Android code analysis
- iOS code analysis 
- Android API analysis
- iOS API analysis
- Android permissions
- NIAP compliance checks

Sources: [mobsf/StaticAnalyzer/views/android/code_analysis.py:72-201]()

## Results Storage and Retrieval

Analysis results are stored in Django models, with platform-specific models for Android, iOS, and Windows analyses.

### Database Models

```mermaid
flowchart TD
    subgraph "Database Models"
        RecentScansDB["RecentScansDB: Track recent scans"]
        StaticAnalyzerAndroid["StaticAnalyzerAndroid: Android results"]
        StaticAnalyzerIOS["StaticAnalyzerIOS: iOS results"]
        StaticAnalyzerWindows["StaticAnalyzerWindows: Windows results"]
        SuppressFindings["SuppressFindings: Suppress specific findings"]
        EnqueuedTask["EnqueuedTask: Track async analysis tasks"]
    end
    
    RecentScansDB --> StaticAnalyzerAndroid
    RecentScansDB --> StaticAnalyzerIOS
    RecentScansDB --> StaticAnalyzerWindows
    
    SuppressFindings -.-> StaticAnalyzerAndroid
    SuppressFindings -.-> StaticAnalyzerIOS
    
    EnqueuedTask -.-> RecentScansDB
```

Sources: [mobsf/StaticAnalyzer/models.py:17-186]()

### Android Result Structure

The Android results model stores comprehensive information including:

- App metadata (name, package, version)
- Components (activities, services, receivers, providers)
- Permissions and their mappings
- Security analysis results (manifest, code, binary)
- Certificate information
- Strings, URLs, and emails found
- Tracker details
- Firebase URLs
- NIAP analysis results

Similar structures exist for iOS and Windows results, tailored to their specific analysis requirements.

Sources: [mobsf/StaticAnalyzer/models.py:34-86](), [mobsf/StaticAnalyzer/views/android/db_interaction.py:27-276]()

## Reporting and Visualization

Analysis results are presented in several formats:

### Web Interface

The web interface displays analysis results in an organized, interactive format with sections for:

- App information
- Security scores
- Component listings
- Security findings
- Permissions
- API usage
- Network endpoints
- Trackers

Sources: [mobsf/templates/static_analysis/android_binary_analysis.html:1-1500](), [mobsf/templates/static_analysis/ios_binary_analysis.html:1-450]()

### PDF Reports

PDF reports provide a comprehensive, printable summary of the analysis results, including:

- App details
- Security scores
- Component listings
- Security findings
- Certificate information
- Permissions

Sources: [mobsf/templates/pdf/android_report.html:1-450](), [mobsf/templates/pdf/ios_report.html:1-169]()

### Security Scoring

MobSF calculates security scores based on the findings from different analysis components. Scores are categorized by severity:

- High: Critical security issues
- Warning: Moderate security concerns
- Info: Informational findings
- Secure: Security best practices implemented
- Hotspot: Areas that need manual review

The security score is calculated based on the number and severity of findings, providing an overall assessment of the application's security posture.

Sources: [mobsf/StaticAnalyzer/views/common/appsec.py:31-187]()

## Asynchronous Analysis

For large applications or high-load environments, MobSF supports asynchronous analysis through a task queue system:

1. Tasks are submitted to a queue
2. Worker processes handle analysis in the background
3. Results are stored in the database
4. Users can view results when analysis completes

This approach improves scalability and user experience for time-consuming analyses.

## Conclusion

The static analysis system in MobSF provides a comprehensive security assessment of mobile applications across multiple platforms. It combines various analysis techniques to identify security vulnerabilities, privacy concerns, and malicious behavior in mobile applications without executing them.

For information on dynamic analysis capabilities that complement static analysis by examining running applications, see [Dynamic Analysis](#3).

---

# Page: Android Static Analysis

# Android Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/views/common/shared.py](mobsf/DynamicAnalyzer/views/common/shared.py)
- [mobsf/StaticAnalyzer/models.py](mobsf/StaticAnalyzer/models.py)
- [mobsf/StaticAnalyzer/views/android/apk.py](mobsf/StaticAnalyzer/views/android/apk.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/code_analysis.py](mobsf/StaticAnalyzer/views/android/code_analysis.py)
- [mobsf/StaticAnalyzer/views/android/db_interaction.py](mobsf/StaticAnalyzer/views/android/db_interaction.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/so.py](mobsf/StaticAnalyzer/views/android/so.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/common/appsec.py](mobsf/StaticAnalyzer/views/common/appsec.py)
- [mobsf/StaticAnalyzer/views/common/async_task.py](mobsf/StaticAnalyzer/views/common/async_task.py)
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py](mobsf/StaticAnalyzer/views/ios/db_interaction.py)
- [mobsf/StaticAnalyzer/views/ios/ipa.py](mobsf/StaticAnalyzer/views/ios/ipa.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)
- [mobsf/templates/general/tasks.html](mobsf/templates/general/tasks.html)
- [mobsf/templates/pdf/android_report.html](mobsf/templates/pdf/android_report.html)
- [mobsf/templates/pdf/ios_report.html](mobsf/templates/pdf/ios_report.html)
- [mobsf/templates/static_analysis/android_binary_analysis.html](mobsf/templates/static_analysis/android_binary_analysis.html)
- [mobsf/templates/static_analysis/android_source_analysis.html](mobsf/templates/static_analysis/android_source_analysis.html)
- [mobsf/templates/static_analysis/ios_binary_analysis.html](mobsf/templates/static_analysis/ios_binary_analysis.html)
- [mobsf/templates/static_analysis/ios_source_analysis.html](mobsf/templates/static_analysis/ios_source_analysis.html)

</details>



This page covers the Android static analysis pipeline in MobSF: the entry point, supported file format routing, per-format analysis orchestration, and the `StaticAnalyzerAndroid` database model that persists all results.

For details on individual sub-systems within Android analysis, see the child pages:
- APK parsing, icon extraction, and app metadata: [2.1.1](#2.1.1)
- Manifest and Network Security Config analysis: [2.1.2](#2.1.2)
- Certificate and signing scheme analysis: [2.1.3](#2.1.3)
- Code analysis and SAST rules: [2.1.4](#2.1.4)
- XAPK, AAB, and split APK preprocessing: [2.1.5](#2.1.5)

For the general static analysis routing that invokes this pipeline, see [2](#2). For asynchronous task management, see [2.6](#2.6).

---

## Supported File Types

The Android analyzer accepts the following file extensions, controlled by `settings.ANDROID_EXTS`:

| Extension | Description |
|---|---|
| `apk` | Standard Android Package |
| `xapk` | XAPK archive (APK + OBB + manifest.json) |
| `apks` | Split APK set |
| `aab` | Android App Bundle |
| `jar` | Java Archive |
| `aar` | Android Archive Library |
| `so` | ELF Shared Object |
| `zip` | Zipped Android or source project |

---

## Entry Point: `static_analyzer()`

The main entry point is `static_analyzer()` in [mobsf/StaticAnalyzer/views/android/static_analyzer.py:51-133]().

It performs the following steps in order:

1. **Validates** the `checksum` parameter is a valid MD5 hash via `is_md5()`.
2. **Looks up** the upload record in `RecentScansDB` to retrieve `SCAN_TYPE` and `FILE_NAME`.
3. **Validates** the file extension against `settings.ANDROID_EXTS`.
4. **Initializes** the `app_dic` context dictionary with paths (`dir`, `app_dir`, `tools_dir`, `md5`, `app_name`, `icon_path`).
5. **Pre-processes** container formats: XAPK → base APK, APKS → base APK, AAB → universal APK.
6. **Routes** to the appropriate analysis function based on resolved file type.

### The `app_dic` Context Dictionary

All analysis functions share a common dictionary, `app_dic`, that accumulates paths, metadata, and intermediate results. Key fields populated at entry:

| Field | Value |
|---|---|
| `app_dic['dir']` | Django `BASE_DIR` path |
| `app_dic['md5']` | Scan checksum |
| `app_dic['app_name']` | Original uploaded filename |
| `app_dic['app_dir']` | `UPLD_DIR / checksum` |
| `app_dic['tools_dir']` | `StaticAnalyzer/tools` path |
| `app_dic['icon_path']` | Empty string; populated later |

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:51-133]()

---

## Format Routing

**Diagram: Format Routing in `static_analyzer()`**

```mermaid
flowchart TD
    A["static_analyzer(request, checksum)"] --> B{"Validate MD5\nand RecentScansDB"}
    B -- "invalid" --> ERR["print_n_send_error_response()"]
    B -- "valid" --> C{"typ from\nRecentScansDB.SCAN_TYPE"}
    C -- "xapk" --> D["handle_xapk(app_dic)\n→ typ = apk"]
    C -- "apks" --> E["handle_split_apk(app_dic)\n→ typ = apk"]
    C -- "aab" --> F["handle_aab(app_dic)\n→ typ = apk"]
    C -- "apk" --> G["apk_analysis()"]
    D --> G
    E --> G
    F --> G
    C -- "jar" --> H["jar_analysis()"]
    C -- "aar" --> I["aar_analysis()"]
    C -- "so" --> J["so_analysis()"]
    C -- "zip" --> K["src_analysis()"]
```

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:95-127]()

---

## APK Analysis Orchestration

The `apk_analysis()` function in [mobsf/StaticAnalyzer/views/android/apk.py:262-282]() checks whether a prior result exists in `StaticAnalyzerAndroid`. If found and `rescan` is `False`, it serves results from the database via `get_context_from_db_entry()`. Otherwise it triggers a fresh analysis.

If `settings.ASYNC_ANALYSIS` is enabled, analysis is queued via `async_analysis()` (see [2.6](#2.6)). Otherwise it runs synchronously via `apk_analysis_task()`.

### `apk_analysis_task()` Step Sequence

**Diagram: APK Analysis Task Steps**

```mermaid
flowchart TD
    T["apk_analysis_task(checksum, app_dic, rescan)"] --> S1["unzip()\nExtract APK files"]
    S1 --> S2["androguard_parse()\nPopulates androguard_apk,\nandroguard_manifest_xml,\nandroguard_string_resources"]
    S2 --> S3["aapt_parse()\nPopulates apk_features,\nfiles, apk_strings"]
    S3 --> S4["get_hardcoded_cert_keystore()\nPopulates file_analysis"]
    S4 --> S5["get_parsed_manifest()\nextract_manifest_data()\nmanifest_analysis()"]
    S5 --> S6["get_apk_name()\nPopulates real_name"]
    S6 --> S7["get_app_details()\nPopulates playstore"]
    S7 --> S8["permissions.check_malware_permission()"]
    S8 --> S9["get_icon_apk()\nPopulates icon_path"]
    S9 --> S10["library_analysis()\nELF analysis of .so files"]
    S10 --> S11["cert_info()\nCode signing cert analysis"]
    S11 --> S12["apkid.apkid_analysis()\nPacker/obfuscator detection"]
    S12 --> S13["Trackers.get_trackers()"]
    S13 --> S14["apk_2_java()\nJADX decompilation"]
    S14 --> S15["dex_2_smali()\nSmali disassembly"]
    S15 --> S16["code_analysis()\nSAST rules engine"]
    S16 --> S17["get_strings_metadata()\nStrings + secrets"]
    S17 --> S18["firebase_analysis()"]
    S18 --> S19["MalwareDomainCheck().scan()"]
    S19 --> S20["save_get_ctx()\nPersist to StaticAnalyzerAndroid"]
```

Sources: [mobsf/StaticAnalyzer/views/android/apk.py:145-246]()

---

## Other Format Analysis Functions

### JAR and AAR: `jar_analysis()` / `aar_analysis()`

Both delegate to `common_analysis()` in [mobsf/StaticAnalyzer/views/android/jar_aar.py:67-219](), which follows this sequence:

- `unzip()` → extract archive
- `get_hardcoded_cert_keystore()`
- For AAR only: `get_parsed_manifest()`, `extract_manifest_data()`, `manifest_analysis()`, `cert_info()`
- `library_analysis()` (ELF)
- `Trackers.get_trackers()`
- `apk_2_java()` (JADX)
- `code_analysis()`
- `get_strings_metadata()`
- `firebase_analysis()`
- `MalwareDomainCheck().scan()`
- `obfuscated_check()` — checks for presence of `LocalVariableTable` in `.class` files to detect obfuscation

JAR omits manifest and certificate steps entirely. Both render `android_binary_analysis.html`.

### SO: `so_analysis()`

Defined in [mobsf/StaticAnalyzer/views/android/so.py:43-175](). Skips manifest, permissions, certificate, code analysis, and decompilation. Runs:

- `library_analysis()` (ELF analysis)
- `get_symbols()` — stored in `file_analysis` (used for symbol display)
- `get_strings_metadata()`
- `firebase_analysis()`
- `MalwareDomainCheck().scan()`
- `Trackers.get_trackers_domains_or_deps()`

### ZIP (Source): `src_analysis()`

Defined in [mobsf/StaticAnalyzer/views/android/apk.py:285-349](). Skips APK extraction, androguard/aapt parsing, and ELF analysis. Runs manifest analysis, code analysis, string extraction, Firebase, and domain checks directly on source files. Renders `android_source_analysis.html`.

Sources: [mobsf/StaticAnalyzer/views/android/jar_aar.py:67-228](), [mobsf/StaticAnalyzer/views/android/so.py:43-175](), [mobsf/StaticAnalyzer/views/android/apk.py:285-349]()

---

## The `StaticAnalyzerAndroid` Model

All analysis results are persisted to the `StaticAnalyzerAndroid` Django model in [mobsf/StaticAnalyzer/models.py:34-85](). The `MD5` field is the primary key.

| Field | Type | Description |
|---|---|---|
| `MD5` | CharField(32) | Primary key; scan checksum |
| `FILE_NAME` | CharField(260) | Uploaded filename |
| `APP_NAME` | CharField(255) | Resolved application name |
| `APP_TYPE` | CharField(20) | `apk`, `jar`, `aar`, `so`, `zip`, `studio`, `eclipse` |
| `SIZE` | CharField(50) | File size in MB |
| `SHA1` / `SHA256` | CharField | File hashes |
| `PACKAGE_NAME` | TextField | Manifest package name |
| `MAIN_ACTIVITY` | TextField | Launcher activity |
| `EXPORTED_ACTIVITIES` | TextField | JSON list |
| `BROWSABLE_ACTIVITIES` | TextField | JSON dict |
| `ACTIVITIES` / `SERVICES` / `RECEIVERS` / `PROVIDERS` | TextField | JSON lists from manifest |
| `LIBRARIES` | TextField | `uses-library` entries |
| `TARGET_SDK` / `MIN_SDK` / `MAX_SDK` | CharField | SDK version values |
| `VERSION_NAME` / `VERSION_CODE` | CharField | App version info |
| `ICON_PATH` | TextField | Relative path to extracted icon |
| `PERMISSIONS` | TextField | JSON dict of permissions with metadata |
| `MALWARE_PERMISSIONS` | TextField | Permissions matched to malware signatures |
| `CERTIFICATE_ANALYSIS` | TextField | JSON; signing cert info and findings |
| `MANIFEST_ANALYSIS` | TextField | JSON list of manifest findings |
| `BINARY_ANALYSIS` | TextField | JSON list from ELF/library analysis |
| `FILE_ANALYSIS` | TextField | Hardcoded certs/keystores (or SO symbols) |
| `ANDROID_API` | TextField | JSON dict of API rule matches |
| `CODE_ANALYSIS` | TextField | JSON dict of SAST findings |
| `NIAP_ANALYSIS` | TextField | JSON dict of NIAP rule matches |
| `PERMISSION_MAPPING` | TextField | JSON dict mapping perms to source files |
| `URLS` / `EMAILS` | TextField | JSON lists extracted from source |
| `DOMAINS` | TextField | JSON dict with domain malware check results |
| `STRINGS` | TextField | JSON dict of extracted strings and entropies |
| `FIREBASE_URLS` | TextField | JSON list of Firebase URLs found |
| `FILES` | TextField | JSON list of all files in the archive |
| `EXPORTED_COUNT` | TextField | JSON dict; counts of exported components |
| `APKID` | TextField | JSON dict from APKiD analysis |
| `QUARK` | TextField | JSON from behaviour analysis |
| `TRACKERS` | TextField | JSON dict from Exodus tracker detection |
| `PLAYSTORE_DETAILS` | TextField | JSON dict from Play Store lookup |
| `NETWORK_SECURITY` | TextField | JSON from Network Security Config analysis |
| `SECRETS` | TextField | JSON list of hardcoded secrets |
| `SBOM` | TextField | JSON dict from SBOM analysis |

Sources: [mobsf/StaticAnalyzer/models.py:34-85]()

---

## Database Read/Write Flow

The `db_interaction.py` module provides the persistence layer for the analysis pipeline.

**Diagram: DB Interaction Functions**

```mermaid
flowchart LR
    subgraph "apk.py / jar_aar.py / so.py"
        A1["apk_analysis()"]
        A2["common_analysis()"]
        A3["so_analysis()"]
    end

    subgraph "db_interaction.py"
        D1["save_get_ctx(app, man, m_anal, code,\ncert, elf, apkid, trk, rscn)"]
        D2["save_or_update(update_type, ...)"]
        D3["get_context_from_analysis(...)"]
        D4["get_context_from_db_entry(db_entry)"]
    end

    subgraph "models.py"
        M1["StaticAnalyzerAndroid"]
        M2["RecentScansDB"]
    end

    A1 -- "rescan=False, DB exists" --> D4
    A1 -- "new scan or rescan" --> D1
    A2 --> D1
    A3 --> D1
    D1 --> D2
    D1 --> D3
    D2 -- "create/update" --> M1
    D2 -- "update APP_NAME, PACKAGE_NAME,\nVERSION_NAME" --> M2
    D4 -- "reads" --> M1
```

- `save_get_ctx()` [mobsf/StaticAnalyzer/views/android/db_interaction.py:260-293]() is the combined save-and-return function called at the end of every analysis task.
- `save_or_update()` [mobsf/StaticAnalyzer/views/android/db_interaction.py:175-257]() performs either `StaticAnalyzerAndroid.objects.create()` or `.update()` depending on whether a rescan is in progress.
- `get_context_from_db_entry()` [mobsf/StaticAnalyzer/views/android/db_interaction.py:27-97]() deserializes all TextField JSON columns back into Python dicts/lists and applies suppression filtering.

Sources: [mobsf/StaticAnalyzer/views/android/db_interaction.py:27-293]()

---

## Result Rendering

After analysis or DB retrieval, the context dictionary is passed to a Django template:

| File Type | Template |
|---|---|
| APK, JAR, AAR, SO | `static_analysis/android_binary_analysis.html` |
| ZIP (source) | `static_analysis/android_source_analysis.html` |

The context also receives two additional fields computed at render time:
- `context['appsec']` — from `get_android_dashboard()`, produces the security scorecard
- `context['average_cvss']` — from `get_avg_cvss()`, mean CVSS across code findings
- `context['virus_total']` — from `VirusTotal.VirusTotal(checksum).get_result()` if `settings.VT_ENABLED`

Sources: [mobsf/StaticAnalyzer/views/android/apk.py:248-259](), [mobsf/StaticAnalyzer/views/android/jar_aar.py:206-219](), [mobsf/templates/static_analysis/android_binary_analysis.html:1-50]()

---

## Report Sections by File Type

The `android_binary_analysis.html` template renders different sections depending on the `app_type` variable. The table below summarizes which sections appear for each format.

| Section | APK | JAR | AAR | SO | ZIP |
|---|---|---|---|---|---|
| File Information | ✓ | ✓ | ✓ | ✓ | ✓ |
| App Information (package, SDK, etc.) | ✓ | — | — | — | ✓ |
| Signer Certificate | ✓ | ✓ | ✓ | — | — |
| Permissions | ✓ | — | ✓ | — | ✓ |
| Android API | ✓ | ✓ | ✓ | — | ✓ |
| Browsable Activities | ✓ | — | — | — | ✓ |
| Network Security | ✓ | — | ✓ | — | ✓ |
| Certificate Analysis | ✓ | ✓ | ✓ | — | — |
| Manifest Analysis | ✓ | — | ✓ | — | ✓ |
| Code Analysis | ✓ | ✓ | ✓ | — | ✓ |
| Binary Analysis (ELF) | ✓ | ✓ | ✓ | ✓ | — |
| NIAP Analysis | ✓ | ✓ | ✓ | — | ✓ |
| File Analysis | ✓ | ✓ | ✓ | — | ✓ |
| Firebase Analysis | ✓ | ✓ | ✓ | ✓ | ✓ |
| APKiD Analysis | ✓ | — | — | — | — |
| Behaviour Analysis | ✓ | ✓ | ✓ | — | ✓ |
| Hardcoded Secrets | ✓ | ✓ | ✓ | ✓ | ✓ |
| Symbols | — | — | — | ✓ | — |
| Components (activities, services, etc.) | ✓ | — | ✓ | — | ✓ |

Sources: [mobsf/templates/static_analysis/android_binary_analysis.html:77-342]()

---

# Page: APK Processing and Analysis

# APK Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/views/common/shared.py](mobsf/DynamicAnalyzer/views/common/shared.py)
- [mobsf/MobSF/security.py](mobsf/MobSF/security.py)
- [mobsf/StaticAnalyzer/tools/androguard4/apk.py](mobsf/StaticAnalyzer/tools/androguard4/apk.py)
- [mobsf/StaticAnalyzer/tools/androguard4/axml.py](mobsf/StaticAnalyzer/tools/androguard4/axml.py)
- [mobsf/StaticAnalyzer/tools/androguard4/resources/public.py](mobsf/StaticAnalyzer/tools/androguard4/resources/public.py)
- [mobsf/StaticAnalyzer/tools/androguard4/types.py](mobsf/StaticAnalyzer/tools/androguard4/types.py)
- [mobsf/StaticAnalyzer/views/android/apk.py](mobsf/StaticAnalyzer/views/android/apk.py)
- [mobsf/StaticAnalyzer/views/android/app.py](mobsf/StaticAnalyzer/views/android/app.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/icon_analysis.py](mobsf/StaticAnalyzer/views/android/icon_analysis.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/android/strings.py](mobsf/StaticAnalyzer/views/android/strings.py)
- [mobsf/StaticAnalyzer/views/common/async_task.py](mobsf/StaticAnalyzer/views/common/async_task.py)
- [mobsf/StaticAnalyzer/views/ios/ipa.py](mobsf/StaticAnalyzer/views/ios/ipa.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)
- [mobsf/templates/general/tasks.html](mobsf/templates/general/tasks.html)

</details>



This document explains how MobSF performs static analysis on Android APK (Android Package) files. It details the workflow, components, and techniques used to extract and analyze information from APK files for security assessment. For dynamic analysis of Android applications, see [Android Dynamic Analysis](#3.1), and for source code analysis, see [Android Source Code Analysis](#2.1.3).

## Overview

MobSF's APK analysis is a comprehensive static examination process that extracts and analyzes various components from Android application packages. The framework decompiles the APK, parses AndroidManifest.xml, examines certificates, analyzes code and resources, and identifies potential security vulnerabilities.

```mermaid
graph TD
    subgraph "APK Analysis Workflow"
        A["APK Upload"] --> B["Input Validation"]
        B --> C["APK Extraction"]
        C --> D["Manifest Analysis"]
        C --> E["Certificate Analysis"]
        C --> F["Binary Analysis"]
        C --> G["Code Analysis"]
        C --> H["String Extraction"]
        
        D --> I["Permissions Analysis"]
        D --> J["Component Analysis"]
        D --> K["Network Security Config"]
        
        E --> L["Certificate Verification"]
        E --> M["Signature Validation"]
        
        G --> N["SAST Analysis"]
        G --> O["API Usage Analysis"]
        
        H --> P["Secret Detection"]
        H --> Q["URL/Domain Extraction"]
        
        N --> R["Security Findings Report"]
        O --> R
        I --> R
        J --> R
        K --> R
        L --> R
        M --> R
        P --> R
        Q --> R
    end
```

Sources: 
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py:1-134]()</code>
- [mobsf/StaticAnalyzer/views/android/apk.py:1-167]()</code>

## APK Analysis Process

### File Upload and Validation

The process begins when a user uploads an APK file. MobSF validates the file format, extracts its MD5 hash, and creates a working directory for analysis.

```mermaid
sequenceDiagram
    participant User
    participant MobSF
    participant APKAnalyzer as "Static Analyzer"
    participant DB as "Database"
    
    User->>MobSF: Upload APK
    MobSF->>MobSF: Validate file extension & type
    MobSF->>APKAnalyzer: Process APK (MD5: checksum)
    APKAnalyzer->>DB: Check if previously analyzed
    
    alt Previously analyzed & not rescan
        DB->>APKAnalyzer: Return existing results
    else New analysis needed
        APKAnalyzer->>APKAnalyzer: Extract APK contents
        APKAnalyzer->>APKAnalyzer: Run analysis components
        APKAnalyzer->>DB: Store results
    end
    
    APKAnalyzer->>MobSF: Return results
    MobSF->>User: Display analysis report
```

Sources:
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py:50-133]()</code>
- [mobsf/templates/general/home.html:52-104]()</code>

### APK Extraction and Type Handling

MobSF handles different package formats including:
- Standard APK files
- Split APKs (APKS)
- App Bundle (AAB)
- Extensible APK (XAPK)

Each type is processed differently before being converted to a standard APK for analysis:

```
static_analyzer()
├── validate input
├── check if already analyzed
└── process by package type
    ├── handle_xapk() for XAPK files
    ├── handle_split_apk() for APKS files
    ├── handle_aab() for AAB files
    └── apk_analysis() for standard APKs
```

Sources:
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py:95-113]()</code>

### APK Parsing

MobSF employs multiple tools to parse the APK:

1. **AAPT/AAPT2**: Extract APK features, files, and strings
2. **Androguard**: Parse AndroidManifest.xml and other resources
3. **APKTool**: Extract resources and convert binary XML files to readable format

```mermaid
graph TD
    subgraph "APK Parsing Tools"
        APK[("APK File")] --> AAPT["AAPT/AAPT2"]
        APK --> Androguard["Androguard"]
        APK --> APKTool["APKTool"]
        
        AAPT --> Features["APK Features"]
        AAPT --> Files["File List"]
        AAPT --> Strings["String Resources"]
        
        Androguard --> Manifest["AndroidManifest.xml"]
        Androguard --> Resources["Android Resources"]
        Androguard --> AppIcon["Application Icon"]
        
        APKTool --> DecompiledRes["Decompiled Resources"]
        APKTool --> ReadableXML["Readable XML Files"]
    end
```

Sources:
- [mobsf/StaticAnalyzer/views/android/app.py:21-92]()</code>
- [mobsf/StaticAnalyzer/views/android/converter.py:159-190]()</code>
- [mobsf/StaticAnalyzer/tools/androguard4/apk.py:412-508]()</code>

## Core Analysis Components

### AndroidManifest.xml Analysis

The manifest file contains essential information about the application, such as package name, permissions, components, and security configurations.

| Information Extracted | Description |
|----------------------|-------------|
| Package Name | Application's unique identifier |
| Version Info | Version code and name |
| SDK Info | Minimum, target, and maximum SDK versions |
| Permissions | Required system permissions |
| Components | Activities, services, receivers, providers |
| Intent Filters | Supported intents and URI schemes |
| Network Security Config | TLS/SSL configuration |

MobSF parses the manifest using multiple methods to ensure reliability:
1. APKTool-extracted manifest (primary)
2. Androguard-extracted manifest (fallback)
3. BS4 XML parsing (final fallback)

Sources:
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py:30-168]()</code>
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py:170-330]()</code>
- [mobsf/StaticAnalyzer/views/android/network_security.py:20-313]()</code>

### Certificate Analysis

MobSF analyzes the signing certificate of the APK to determine:

- If the app is properly signed
- Which signature schemes are used (v1/v2/v3/v4)
- Certificate validity period
- Certificate issuer details
- Hash algorithms used
- Potential security issues with the certificate

The analysis identifies common problems like:
- Debug certificates used in production apps
- Weak hash algorithms (SHA1, MD5)
- Janus vulnerability exposure

```mermaid
flowchart TD
    subgraph "Certificate Analysis"
        A["Extract Certificate"] --> B{"Is APK Signed?"}
        B -->|Yes| C["Check Signature Schemes"]
        B -->|No| D["Report: Missing Certificate"]
        
        C --> E["Check v1 Signature"]
        C --> F["Check v2 Signature"]
        C --> G["Check v3 Signature"]
        C --> H["Check v4 Signature"]
        
        E --> I["Check Janus Vulnerability"]
        
        C --> J["Extract Certificate Details"]
        J --> K["Check Debug Certificate"]
        J --> L["Check Hash Algorithm"]
        J --> M["Extract Issuer/Subject"]
        J --> N["Check Validity Period"]
        
        K -->|Debug Cert| O["HIGH: Debug certificate used"]
        L -->|SHA1/MD5| P["HIGH/WARNING: Weak hash algorithm"]
        I -->|Vulnerable| Q["HIGH/WARNING: Janus vulnerability"]
    end
```

Sources:
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py:45-134]()</code> 
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py:135-297]()</code>
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py:300-419]()</code>

### Code Analysis

MobSF performs extensive code analysis, including:

1. **Decompilation**: Converting DEX to Java source code using JADX
2. **Code Conversion**: Converting DEX to Smali for detailed bytecode analysis
3. **SAST Analysis**: Scanning for security vulnerabilities using rule-based pattern matching
4. **API Usage Analysis**: Identifying potentially dangerous API calls

```
apk_analysis()
├── dex_2_smali() - Convert DEX to Smali code
├── apk_2_java() - Convert APK to Java source using JADX
└── code_analysis() - Perform security analysis on code
```

Sources:
- [mobsf/StaticAnalyzer/views/android/converter.py:35-156]()</code>
- [mobsf/StaticAnalyzer/views/android/jar_aar.py:165-176]()</code>

### String Analysis and Secret Detection

MobSF extracts and analyzes strings from:
1. Binary files (DEX, SO libraries)
2. Resource files
3. Decompiled source code

This analysis identifies:
- Hardcoded credentials and API keys
- URLs and domains
- Email addresses
- Firebase configuration details

Sources:
- [mobsf/StaticAnalyzer/views/android/strings.py:24-51]()</code>
- [mobsf/StaticAnalyzer/views/android/strings.py:53-116]()</code>
- [mobsf/StaticAnalyzer/views/android/strings.py:138-188]()</code>

### Icon Analysis

MobSF extracts the application icon for identification purposes, handling various icon formats:
- PNG icons (standard)
- XML vector graphics
- Adaptive icons (foreground/background layers)

Sources:
- [mobsf/StaticAnalyzer/views/android/icon_analysis.py:55-138]()</code>
- [mobsf/StaticAnalyzer/views/android/icon_analysis.py:154-256]()</code>

## Tools and Libraries

MobSF leverages several open-source tools to perform APK analysis:

| Tool | Purpose |
|------|---------|
| JADX | Decompiles APK/DEX to Java source code |
| APKTool | Extracts resources and converts AXML to XML |
| Androguard | Parses AndroidManifest.xml and APK resources |
| Baksmali | Disassembles DEX to Smali code |
| dex2jar | Converts DEX to JAR format |

Sources:
- [mobsf/StaticAnalyzer/views/android/converter.py:75-156]()</code>
- [LICENSES/backsmali.txt:1-30]()</code>

## Integration with Other Analyzers

APK analysis integrates with other analysis modules to provide a comprehensive security assessment:

1. **Malware Analysis**: Checks for malicious behaviors and known trackers
2. **Firebase Analysis**: Examines Firebase configurations for security issues
3. **Network Security Analysis**: Evaluates SSL/TLS implementation
4. **Binary Analysis**: Analyzes native libraries (SO files)

```mermaid
graph TB
    subgraph "MobSF Analysis Integration"
        APK["APK Analysis"] --> MA["Malware Analysis"]
        APK --> FA["Firebase Analysis"]
        APK --> NSA["Network Security Analysis"]
        APK --> BA["Binary Analysis"]
        
        MA --> TD["Tracker Detection"]
        MA --> MD["Malware Domain Check"]
        
        NSA --> SSL["SSL Implementation Check"]
        NSA --> NSC["Network Security Config Analysis"]
        
        FA --> FC["Firebase Config Check"]
        FA --> FCL["Firebase URL Leakage"]
        
        BA --> SO["Native Library Analysis"]
        BA --> LIBVUL["Library Vulnerability Check"]
    end
```

Sources:
- [mobsf/StaticAnalyzer/views/android/jar_aar.py:187-193]()</code>
- [mobsf/MalwareAnalyzer/views/Trackers.py:228-244]()</code>

## APK Analysis Results

The analysis results are organized into several categories:

1. **Application Information**: Basic metadata about the app
2. **Security Analysis**: Identified vulnerabilities and risks
3. **Component Analysis**: Details about app components
4. **Manifest Analysis**: Information from AndroidManifest.xml
5. **Certificate Analysis**: Signing certificate details
6. **Code Analysis**: Findings from code examination
7. **Network Analysis**: Information about network connections
8. **Malware Analysis**: Tracker and malware detection results

These results are stored in the database for future reference and displayed in the web interface for review.

Sources:
- [mobsf/StaticAnalyzer/views/android/jar_aar.py:195-206]()</code>

## Conclusion

MobSF's APK analysis provides a thorough static assessment of Android applications, identifying potential security issues, vulnerabilities, and privacy concerns. The analysis covers all major aspects of an APK file, from manifest and certificate validation to code analysis and malware detection.

---

# Page: Manifest and Network Security Analysis

# Manifest and Network Security Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page covers how MobSF parses `AndroidManifest.xml`, extracts structural metadata (activities, services, receivers, providers, permissions, SDK versions), and evaluates security posture at the manifest level. It also covers the analysis of the Android Network Security Configuration XML. This page is specific to Android static analysis; for iOS App Transport Security checks, see [2.2.2](#2.2.2).

---

## Overview

Manifest and network security analysis is a core sub-step of the Android static analysis pipeline. It operates on the parsed `AndroidManifest.xml` and the linked `network_security_config.xml` to produce a list of security findings, an inventory of exported components, and a summary of App Link configuration.

The two primary modules are:

| Module | Path | Role |
|---|---|---|
| `manifest_utils` | `mobsf/StaticAnalyzer/views/android/manifest_utils.py` | Locating, parsing, and structuring raw manifest data |
| `manifest_analysis` | `mobsf/StaticAnalyzer/views/android/manifest_analysis.py` | Security evaluation of manifest attributes |
| `network_security` | `mobsf/StaticAnalyzer/views/android/network_security.py` | Parsing and evaluating `network_security_config.xml` |

---

## Manifest Parsing Pipeline

Before security checks run, the manifest must be located and parsed into a DOM object that the analysis functions can traverse.

**Parsing Entry Point: `get_parsed_manifest`**

The function `get_parsed_manifest(app_dic)` in `manifest_utils.py` populates `app_dic` with three keys:

- `app_dic['manifest_file']` — path to the manifest on disk
- `app_dic['manifest_namespace']` — the XML namespace prefix (typically `android`)
- `app_dic['manifest_parsed_xml']` — a `defusedxml.minidom` DOM object

**Diagram: Manifest Parsing Fallback Chain**

```mermaid
flowchart TD
    A["get_parsed_manifest(app_dic)"]
    B["get_manifest_file(app_dic)"]
    C["run_apktool() → apktool_out/AndroidManifest.xml"]
    D["Fallback: androguard_manifest_xml bytes"]
    E["Fallback: bs4_xml_parser()"]
    F["Fallback: get_fallback() stub XML"]
    G["parseString() via defusedxml.minidom"]
    H["get_xml_namespace() → manifest_namespace"]

    A --> B
    B --> C
    C -->|"exists"| G
    C -->|"missing"| D
    D -->|"available"| G
    D -->|"unavailable"| E
    E -->|"success"| G
    E -->|"fail"| F
    F --> G
    G --> H
```

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:30-167]()

**Manifest Location by File Type**

The `get_manifest_file(app_dic)` function selects the manifest path based on `app_dic['zipped']`:

| `zipped` value | Manifest Path |
|---|---|
| `apk` | `<app_dir>/apktool_out/AndroidManifest.xml` |
| `aar` | `<app_dir>/AndroidManifest.xml` |
| `eclipse` | `<app_dir>/AndroidManifest.xml` |
| `studio` | `<app_dir>/app/src/main/AndroidManifest.xml` |

For APK files, `run_apktool()` is invoked first to decode the binary manifest into human-readable XML. If apktool fails, androguard's pre-extracted XML bytes (stored in `app_dic['androguard_manifest_xml']`) are used.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:30-80]()

**Namespace Detection**

`get_xml_namespace(xml_str)` scans the manifest header with a regex for the `manifest` tag namespace prefix. It defaults to `android` if the standard namespace is found. Non-standard namespace prefixes are accepted but logged as warnings.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:83-98]()

---

## Manifest Data Extraction

`extract_manifest_data(app_dic)` in `manifest_utils.py` walks the parsed DOM and returns a `man_data_dic` dictionary used by downstream security checks and stored in the database.

**Extracted Fields**

| Field | Source Element / Attribute |
|---|---|
| `packagename` | `<manifest android:package>` |
| `mainactivity` | `<activity>` with `MAIN` action and `LAUNCHER` category |
| `min_sdk` | `<uses-sdk android:minSdkVersion>` |
| `target_sdk` | `<uses-sdk android:targetSdkVersion>` |
| `max_sdk` | `<uses-sdk android:maxSdkVersion>` |
| `androver` | `<manifest android:versionCode>` |
| `androvername` | `<manifest android:versionName>` |
| `activities` | All `<activity>` names |
| `services` | All `<service>` names |
| `receivers` | All `<receiver>` names |
| `providers` | All `<provider>` names |
| `libraries` | All `<uses-library>` names |
| `categories` | All `<category>` names |
| `perm` | `<uses-permission>` names mapped to DVM permission descriptions |
| `icons` | Icon resource references from `<application>` |

Permissions are enriched using `DVM_PERMISSIONS` from `mobsf/StaticAnalyzer/views/android/kb/dvm_permissions.py`, which maps Android permission names to human-readable descriptions.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:170-]()

---

## Manifest Security Analysis

`manifest_analysis(app_dic, man_data_dic)` in `manifest_analysis.py` is the main security evaluation function. It traverses the DOM, evaluates attribute values against known-bad patterns, and populates a list of findings.

**Call Context**

This function is called from the APK, AAR, and source-zip analysis pipelines. It expects `app_dic` to already contain `manifest_parsed_xml` and `manifest_namespace` (populated by `get_parsed_manifest`).

**Diagram: manifest_analysis() Check Flow**

```mermaid
flowchart TD
    MA["manifest_analysis(app_dic, man_data_dic)"]

    subgraph "SDK Level Checks"
        SDK1["min_sdk < 26 → vulnerable_os_version"]
        SDK2["min_sdk < 29 → vulnerable_os_version2"]
    end

    subgraph "Application Tag Checks"
        CT["usesCleartextTraffic=true → clear_text_traffic"]
        DB["debuggable=true → app_is_debuggable"]
        BA["allowBackup=true → app_allowbackup"]
        NS["networkSecurityConfig set → has_network_security, triggers do_netsec"]
        TM["testOnly=true → app_in_test_mode"]
        DA["directBootAware=true → direct_boot_aware"]
    end

    subgraph "Component Checks per child node"
        EXP["exported=true → exported_* findings"]
        BROWSE["BROWSABLE category → get_browsable_activities()"]
        TAFF["taskAffinity set → task_affinity_set"]
        LM["launchMode singleTask/singleInstance → non_standard_launchmode"]
        TH1["singleTask + targetSdk < 28 → task_hijacking"]
        TH2["exported + targetSdk < 29 + conditions → task_hijacking2"]
        ASSETL["http/https scheme in browsable → assetlinks_check()"]
    end

    MA --> SDK1
    MA --> SDK2
    MA --> CT
    MA --> DB
    MA --> BA
    MA --> NS
    MA --> TM
    MA --> DA
    MA --> EXP
    MA --> BROWSE
    MA --> TAFF
    MA --> LM
    MA --> TH1
    MA --> TH2
    MA --> ASSETL
```

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:212-]()

### SDK Version Checks

The API level thresholds used are defined as module-level constants:

```
ANDROID_4_2_LEVEL = 17
ANDROID_5_0_LEVEL = 21
ANDROID_8_0_LEVEL = 26
ANDROID_9_0_LEVEL = 28
ANDROID_10_0_LEVEL = 29
```

`ANDROID_API_LEVEL_MAP` maps integer API levels (as strings) to human-readable version strings (e.g. `'26'` → `'8.0'`).

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:26-69]()

### Exported Component Analysis

For each child node of `<application>` (activity, activity-alias, service, receiver, provider), if `android:exported="true"`, the function checks:

1. Whether a `android:permission` attribute is set at the component level.
2. If a permission exists, whether it is defined in the manifest and what its `protectionLevel` is (`normal`, `dangerous`, `signature`, `signatureOrSystem`).
3. Whether a permission is set at the application level.

**Exported Finding IDs by Scenario**

| Scenario | Finding ID |
|---|---|
| No permission, no app-level permission | `explicitly_exported` |
| Permission defined, protection level `normal` | `exported_protected_permission_normal` |
| Permission defined, protection level `dangerous` | `exported_protected_permission_dangerous` |
| Permission defined, protection level `signature` | `exported_protected_permission_signature` |
| Permission defined, protection level `signatureOrSystem` | `exported_protected_permission_signatureorsystem` |
| Permission referenced but not defined in manifest | `exported_protected_permission_not_defined` |

Exported activities are collected in an `exported` list and counted in `exp_count` by component type: `act`, `ser`, `bro`, `cnt`.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:376-535]()

### Task Hijacking (StrandHogg) Checks

Two task hijacking variants are checked:

| Variant | Condition | Finding ID |
|---|---|---|
| StrandHogg 1.0 | `targetSdk < 28` and `launchMode == singleTask` | `task_hijacking` |
| StrandHogg 2.0 | `targetSdk < 29` and `exported=true` and `launchMode != singleInstance` or `taskAffinity != ''` | `task_hijacking2` |

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:356-373]()

---

## Browsable Activities and App Link Verification

`get_browsable_activities(node, ns)` identifies activities with intent filters containing `android.intent.category.BROWSABLE`. For each such activity, it collects:

- `schemes`, `hosts`, `ports`, `paths`, `path_prefixs`, `path_patterns`, `mime_types`
- A `well_known` dict mapping `<scheme>://<host>/.well-known/assetlinks.json` URLs to their hosts

**Diagram: App Link Verification Flow**

```mermaid
flowchart LR
    G["get_browsable_activities(node, ns)"]
    W["well_known dict: url → host"]
    A["assetlinks_check(act_name, well_knowns)"]
    C["_check_url(host, w_url) via ThreadPoolExecutor"]
    R["HTTP GET /.well-known/assetlinks.json"]
    F["finding: well_known_assetlinks if status=False"]

    G --> W
    W --> A
    A --> C
    C --> R
    R -->|"2xx + sha256_cert_fingerprints"| F
    R -->|"redirect or error"| F
```

`assetlinks_check` uses a `ThreadPoolExecutor` for concurrent URL checks. HTTP-to-HTTPS upgrading is attempted automatically. Redirects (301/302) are logged as warnings without producing a finding.

The finding `well_known_assetlinks` is appended to `ret_list` for each host where the assetlinks JSON is absent or invalid.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:79-142](), [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:144-210]()

---

## Network Security Configuration Analysis

When `manifest_analysis` detects `android:networkSecurityConfig` on the `<application>` tag, it sets `do_netsec` to the config resource name (e.g. `@xml/network_security_config`). Downstream, this triggers the `network_security.analysis()` function.

### Reading the Config File

`read_netsec_config(checksum, app_dir, config, src_type)` resolves the config XML file path:

| Source type | Search path |
|---|---|
| `studio` | `<app_dir>/app/src/main/res/xml/<config>.xml` |
| APK | `<app_dir>/apktool_out/res/xml/<config>.xml` |

If the specified file doesn't exist, it falls back to any XML file in that directory whose stem contains `network_security`.

Sources: [mobsf/StaticAnalyzer/views/android/network_security.py:20-55]()

### Security Checks in `analysis()`

`analysis(checksum, app_dir, config, is_debuggable, src_type)` parses the config XML and evaluates each element. The severity constants used are `HIGH`, `WARNING`, `INFO`, and `SECURE`.

**Diagram: Network Security Config Check Elements**

```mermaid
flowchart TD
    NSC["network_security_config XML"]
    BC["<base-config>"]
    DC["<domain-config>"]
    DO["<debug-overrides>"]

    BC --> CT["cleartextTrafficPermitted=true → HIGH"]
    BC --> TA["<trust-anchors> with user certs → WARNING"]
    BC --> STA["<trust-anchors> with system only → SECURE / INFO"]

    DC --> DCT["domain cleartext → HIGH"]
    DC --> DTA["domain user trust anchor → WARNING"]

    DO --> DOA["debug-overrides present → INFO (when debuggable)"]
    DO --> DOHT["debug user certs → WARNING"]
```

Sources: [mobsf/StaticAnalyzer/views/android/network_security.py:58-]()

The `analysis()` function returns a list of findings, each with severity, description, and which domain/scope it applies to. This list is stored as `network_security` in the result dict passed back from `manifest_analysis`.

---

## Output Structure

`manifest_analysis()` returns a dict with the following keys:

| Key | Type | Description |
|---|---|---|
| `manifest_anal` | list | Each entry is a resolved finding from `android_manifest_desc` keyed by finding ID |
| `exported_act` | list | Names of exported activities (for dynamic testing) |
| `exported_cnt` | dict | `{exported_activities, exported_services, exported_receivers, exported_providers}` |
| `browsable_activities` | dict | Activity name → `{schemes, hosts, ports, paths, ..., well_known}` |
| `permissions` | dict | Permission name → protection level string |
| `network_security` | list | Findings from `network_security.analysis()` |

Finding text is resolved through `android_manifest_desc` imported from `mobsf/StaticAnalyzer/views/android/kb/android_manifest_desc.py`. Each finding ID maps to a structured description entry.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:212-240](), [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:1-23]()

---

## Integration with the Android Static Analysis Pipeline

**Diagram: How Manifest Analysis Fits Into the Android Pipeline**

```mermaid
flowchart TD
    SA["static_analyzer() in static_analyzer.py"]
    APK["apk_analysis() in apk.py"]
    GPM["get_parsed_manifest(app_dic)"]
    EMD["extract_manifest_data(app_dic) → man_data_dic"]
    MA["manifest_analysis(app_dic, man_data_dic) → man_an_dic"]
    NSC["network_security.analysis() called internally by manifest_analysis"]
    DB["StaticAnalyzerAndroid model saved via db_interaction"]

    SA --> APK
    APK --> GPM
    GPM --> EMD
    EMD --> MA
    MA --> NSC
    MA --> DB
```

The same pipeline applies to AAR files via `aar_analysis()` in `mobsf/StaticAnalyzer/views/android/jar_aar.py`. For JAR files, no manifest is present and `man_data_dic` is populated with empty defaults.

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:50-133](), [mobsf/StaticAnalyzer/views/android/jar_aar.py:67-115]()

---

## Permission Analysis

Permissions declared with `<permission>` in the manifest are collected into `permission_dict` mapping names to protection levels. Numeric protection level hex values are normalized:

| Hex value | Normalized string |
|---|---|
| `0x00000000` | `normal` |
| `0x00000001` | `dangerous` |
| `0x00000002` | `signature` |
| `0x00000003` | `signatureOrSystem` |

Permissions declared via `<uses-permission>` go into `man_data_dic['perm']` and are enriched with descriptions from `DVM_PERMISSIONS`. For malware permission checking, the `perm` dict is separately passed to `permissions.check_malware_permission()` (see [2.4](#2.4)).

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:239-258](), [mobsf/StaticAnalyzer/views/android/manifest_utils.py:19-20]()

---

# Page: Certificate Analysis

# Certificate Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)

</details>



## Purpose and Scope

Certificate Analysis examines the code signing certificates and signature schemes used to sign Android applications (APK, AAR files). This module validates certificate integrity, identifies signature scheme versions (v1-v4), detects security weaknesses such as debug certificates or weak hash algorithms, and locates hardcoded certificates or keystores within the application package.

For general Android static analysis, see [Android Static Analysis](#2.1). For manifest-level security checks, see [Manifest and Network Security Analysis](#2.1.2).

## Architecture Overview

The certificate analysis system consists of three primary extraction methods that work in a fallback chain, supplemented by security validation logic and hardcoded credential detection.

```mermaid
graph TD
    EntryPoint["cert_info()"]
    CheckAndroguard{"Androguard<br/>available?"}
    
    EntryPoint --> CheckAndroguard
    
    CheckAndroguard -->|Yes| AndroguardPath["get_cert_data()"]
    CheckAndroguard -->|No| ApksigtoolPath["apksigtool_cert()"]
    
    AndroguardPath --> ApksignerValidation["get_signature_versions()<br/>apksigner.jar"]
    ApksigtoolPath --> ApksignerValidation
    
    ApksignerValidation --> FallbackCheck{"apksigner<br/>succeeded?"}
    
    FallbackCheck -->|No| AlternativeParsing["Use apksigtool or<br/>Androguard results"]
    FallbackCheck -->|Yes| Combine["Combine Results"]
    
    AlternativeParsing --> Combine
    
    Combine --> CertParsing["get_cert_details()<br/>X.509 parsing"]
    Combine --> KeyParsing["get_pub_key_details()<br/>Public key extraction"]
    
    CertParsing --> SecurityChecks["Security Findings<br/>Generation"]
    KeyParsing --> SecurityChecks
    
    SecurityChecks --> DebugCheck["Debug Certificate"]
    SecurityChecks --> WeakHashCheck["MD5/SHA1 Detection"]
    SecurityChecks --> JanusCheck["Janus Vulnerability"]
    
    DebugCheck --> Results["Certificate Analysis<br/>Results"]
    WeakHashCheck --> Results
    JanusCheck --> Results
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:300-419]()

## Signature Scheme Detection

MobSF identifies which APK signature schemes are used, as Android has evolved through multiple signature scheme versions. Each version has different security properties and version requirements.

### Signature Version Detection Process

```mermaid
graph TB
    Start["APK Path + Tools Dir"]
    
    CheckSigned{"Is APK<br/>signed?"}
    Start --> CheckSigned
    
    CheckSigned -->|No| ReturnFalse["Return v1=False,<br/>v2=False,<br/>v3=False,<br/>v4=False"]
    CheckSigned -->|Yes| RunApksigner["Execute apksigner.jar<br/>--verify --verbose"]
    
    RunApksigner --> ParseOutput["Parse stdout"]
    
    ParseOutput --> CheckV1["Regex: 'v1 scheme<br/>(JAR signing): true'"]
    ParseOutput --> CheckV2["Regex: 'APK Signature<br/>Scheme v2: true'"]
    ParseOutput --> CheckV3["Regex: 'APK Signature<br/>Scheme v3: true'"]
    ParseOutput --> CheckV4["Regex: 'APK Signature<br/>Scheme v4: true'"]
    
    CheckV1 --> SetV1["v1 = True"]
    CheckV2 --> SetV2["v2 = True"]
    CheckV3 --> SetV3["v3 = True"]
    CheckV4 --> SetV4["v4 = True"]
    
    SetV1 --> Return["Return<br/>(v1, v2, v3, v4)"]
    SetV2 --> Return
    SetV3 --> Return
    SetV4 --> Return
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:136-163]()

### Signature Version Characteristics

| Scheme | Android Level | Description | Security Features |
|--------|---------------|-------------|-------------------|
| v1 | All versions | JAR signing (META-INF/ files) | Signature per file, vulnerable to Janus |
| v2 | API 24+ (7.0) | APK Signature Scheme v2 | Whole-file signature, faster verification |
| v3 | API 28+ (9.0) | APK Signature Scheme v3 | Key rotation support, backward compatible |
| v4 | API 30+ (11.0) | APK Signature Scheme v4 | Incremental delivery support |

The `get_signature_versions()` function uses `apksigner.jar` from the Android SDK Build Tools to verify signature schemes. If this fails, MobSF falls back to results from either `apksigtool` library or Androguard's signature detection methods.

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:136-163](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:219-227](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:261-273]()

## Certificate Information Extraction

### Primary Extraction: apksigtool Method

The `apksigtool_cert()` function provides the most comprehensive certificate extraction using the `apksigtool` and `apksigcopier` Python libraries:

```mermaid
graph TD
    Start["apksigtool_cert(checksum,<br/>apk_path, tools_dir)"]
    
    ExtractMeta["extract_meta(apk_path)<br/>Check v1 signatures"]
    Start --> ExtractMeta
    
    ExtractMeta --> CheckV1{"META-INF<br/>signature files<br/>exist?"}
    CheckV1 -->|Yes| SetV1True["av1 = True"]
    CheckV1 -->|No| SetV1False["av1 = False"]
    
    SetV1True --> ExtractV2["extract_v2_sig(apk_path)"]
    SetV1False --> ExtractV2
    
    ExtractV2 --> ParseBlock["parse_apk_signing_block()"]
    
    ParseBlock --> IterateBlocks["Iterate block.pairs"]
    
    IterateBlocks --> CheckScheme{"Is<br/>APKSignatureSchemeBlock?"}
    
    CheckScheme -->|Yes| ExtractCerts["Extract certificates<br/>from signer.signed_data"]
    CheckScheme -->|No| IterateBlocks
    
    ExtractCerts --> ParseCerts["get_cert_details()<br/>for each certificate"]
    ExtractCerts --> ParseKeys["get_pub_key_details()<br/>for public keys"]
    
    ParseCerts --> CheckVersion["Check b.is_v2()<br/>and b.is_v3()"]
    ParseKeys --> CheckVersion
    
    CheckVersion --> ExtractMinSDK["Extract min_sdk<br/>from v3 signer"]
    
    ExtractMinSDK --> BuildResult["Build result dict:<br/>cert_data, signed,<br/>v1, v2, v3, v4,<br/>min_sdk"]
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:166-248]()

### Fallback Extraction: Androguard Method

The `get_cert_data()` function uses Androguard when `apksigtool` is unavailable or as a fallback:

```mermaid
graph LR
    A["APK object (a)"]
    B["a.is_signed()"]
    C["Signature Versions<br/>get_signature_versions()"]
    D["Certificate DER Data<br/>get_certificates_der_v3()<br/>get_certificates_der_v2()<br/>get_certificate_der()"]
    E["Public Key DER Data<br/>get_public_keys_der_v3()<br/>get_public_keys_der_v2()"]
    F["Parse Certificates<br/>get_cert_details()"]
    G["Parse Public Keys<br/>get_pub_key_details()"]
    H["Return Result<br/>Dictionary"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    D --> F
    E --> G
    F --> H
    G --> H
    C --> H
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:251-297]()

### X.509 Certificate Details Parsing

The `get_cert_details()` function extracts comprehensive certificate information:

```python
def get_cert_details(data):
    """Get certificate details."""
    certlist = []
    x509_cert = asn1crypto.x509.Certificate.load(data)
    subject = util.get_certificate_name_string(x509_cert.subject, short=True)
    certlist.append(f'X.509 Subject: {subject}')
    certlist.append(f'Signature Algorithm: {x509_cert.signature_algo}')
    valid_from = x509_cert['tbs_certificate']['validity']['not_before'].native
    certlist.append(f'Valid From: {valid_from}')
    valid_to = x509_cert['tbs_certificate']['validity']['not_after'].native
    certlist.append(f'Valid To: {valid_to}')
    issuer = util.get_certificate_name_string(x509_cert.issuer, short=True)
    certlist.append(f'Issuer: {issuer}')
    certlist.append(f'Serial Number: {hex(x509_cert.serial_number)}')
    certlist.append(f'Hash Algorithm: {x509_cert.hash_algo}')
    for k, v in HASH_FUNCS.items():
        certlist.append(f'{k}: {v(data).hexdigest()}')
    return certlist
```

**Certificate Fields Extracted:**

| Field | Description | Usage |
|-------|-------------|-------|
| X.509 Subject | Distinguished Name (DN) of certificate holder | Identity verification |
| Signature Algorithm | Algorithm used to sign the certificate | Security assessment |
| Valid From / Valid To | Certificate validity period | Expiration detection |
| Issuer | DN of certificate issuer | Trust chain validation |
| Serial Number | Unique identifier for certificate | Certificate tracking |
| Hash Algorithm | Hash algorithm used in signature | Weakness detection (MD5, SHA1) |
| Hash Values | MD5, SHA1, SHA256, SHA512 fingerprints | Certificate identification |

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:81-98](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:37-42]()

## Public Key Analysis

The `get_pub_key_details()` function extracts public key information and generates a fingerprint for key identification:

```mermaid
graph TD
    Start["get_pub_key_details(data)"]
    
    LoadKey["serialization.load_der_public_key()"]
    Start --> LoadKey
    
    CheckType{"Key Type?"}
    LoadKey --> CheckType
    
    CheckType -->|RSAPublicKey| RSAPath["Extract RSA parameters:<br/>modulus (n)<br/>public_exponent (e)"]
    CheckType -->|DSAPublicKey| DSAPath["Extract DSA parameters:<br/>p, q, g, y"]
    CheckType -->|EllipticCurvePublicKey| ECPath["Extract EC parameters:<br/>curve name<br/>public point data"]
    
    RSAPath --> HashRSA["to_hash = 'n:e'"]
    DSAPath --> HashDSA["to_hash = 'p:q:g:y'"]
    ECPath --> HashEC["to_hash = curve + data"]
    
    HashRSA --> GenFingerprint["gen_sha256_hash(to_hash)"]
    HashDSA --> GenFingerprint
    HashEC --> GenFingerprint
    
    GenFingerprint --> BuildResult["Build result:<br/>Algorithm<br/>Bit Size<br/>Fingerprint"]
```

**Public Key Algorithms Supported:**

| Algorithm | Parameters Extracted | Fingerprint Composition |
|-----------|---------------------|-------------------------|
| RSA | modulus (n), public exponent (e) | SHA256(n:e) |
| DSA | p, q, g (domain params), y (public key) | SHA256(p:q:g:y) |
| Elliptic Curve | curve name, public key data | SHA256(curve_name + key_data) |

The fingerprint provides a unique identifier for the public key, useful for detecting key reuse across different applications or certificates.

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:101-133]()

## Security Findings Generation

The `cert_info()` function generates security findings based on certificate analysis. Findings are categorized by severity: `HIGH`, `WARNING`, and `INFO`.

### Finding Categories

```mermaid
graph TB
    CertData["Certificate Data<br/>+ Manifest Data"]
    
    SignCheck["Signed Check"]
    CertData --> SignCheck
    
    SignCheck -->|Not Signed| HighFinding1["HIGH: Missing Code<br/>Signing Certificate"]
    SignCheck -->|Signed| InfoFinding["INFO: Application<br/>is Signed"]
    
    InfoFinding --> V1Check["v1 Signature Check"]
    
    V1Check -->|v1 Present| JanusCheck{"API Level?"}
    
    JanusCheck -->|"< 27 AND<br/>only v1"| HighJanus["HIGH: Janus<br/>Vulnerability"]
    JanusCheck -->|"< 27 AND<br/>v2/v3 present"| WarnJanus["WARNING: Janus<br/>Vulnerability"]
    JanusCheck -->|">= 27"| SafeJanus["INFO"]
    
    InfoFinding --> DebugCheck["Check cert_data<br/>for 'CN=Android Debug'"]
    
    DebugCheck -->|Found| HighDebug["HIGH: Debug<br/>Certificate"]
    
    InfoFinding --> HashCheck["Check Hash Algorithm"]
    
    HashCheck -->|SHA1| SHA1Finding{"SHA256<br/>in manifest?"}
    HashCheck -->|MD5| HighMD5["HIGH: MD5<br/>Hash Algorithm"]
    
    SHA1Finding -->|Yes| WarnSHA1["WARNING: SHA1<br/>might be vulnerable"]
    SHA1Finding -->|No| HighSHA1["HIGH: SHA1<br/>vulnerable to collision"]
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:336-409]()

### Security Finding Details

#### 1. Missing Code Signing Certificate

**Severity:** HIGH

Triggered when `cert_data['signed']` is `False`. Applications must be signed to be installed on Android devices.

```python
if not cert_data['signed']:
    summary[HIGH] += 1
    findings.append((
        HIGH,
        'Code signing certificate not found',
        'Missing Code Signing certificate'))
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:343-348]()

#### 2. Janus Vulnerability (CVE-2017-13156)

**Severity:** HIGH or WARNING (context-dependent)

The Janus vulnerability affects Android 5.0-8.0 devices when APKs are signed with only v1 signature scheme. Attackers can prepend DEX code to the APK without invalidating the v1 signature.

**Detection Logic:**

```python
if cert_data['v1'] and api_level:
    status = HIGH
    summary[HIGH] += 1
    if ((cert_data['v2'] or cert_data['v3'])
            and api_level < ANDROID_8_1_LEVEL):
        status = WARNING
        summary[HIGH] -= 1
        summary[WARNING] += 1
    findings.append((
        status,
        'Application is signed with v1 signature scheme, '
        'making it vulnerable to Janus vulnerability on '
        'Android 5.0-8.0, if signed only with v1 signature'
        ' scheme. Applications running on Android 5.0-7.0'
        ' signed with v1, and v2/v3 '
        'scheme is also vulnerable.',
        'Application vulnerable to Janus Vulnerability'))
```

| Condition | Severity | Reason |
|-----------|----------|--------|
| v1 only, API < 27 | HIGH | Fully vulnerable to Janus |
| v1 + v2/v3, API < 27 | WARNING | Partially vulnerable on Android 5.0-7.0 |
| v1, API >= 27 | Not reported | Android 8.1+ not vulnerable |

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:358-374](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:33]()

#### 3. Debug Certificate

**Severity:** HIGH

Production applications should never be signed with the Android debug certificate (`CN=Android Debug`).

```python
if re.findall(r'CN=Android Debug', cert_data['cert_data']):
    summary[HIGH] += 1
    findings.append((
        HIGH,
        'Application signed with a debug certificate. '
        'Production application must not be shipped '
        'with a debug certificate.',
        'Application signed with debug certificate'))
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:375-382]()

#### 4. Weak Hash Algorithms

**SHA1 Detection:**

```python
if re.findall(r'Hash Algorithm: sha1', cert_data['cert_data']):
    status = HIGH
    summary[HIGH] += 1
    desc = (
        'Application is signed with SHA1withRSA. '
        'SHA1 hash algorithm is known to have '
        'collision issues.')
    title = 'Certificate algorithm vulnerable to hash collision'
    if sha256_digest:
        status = WARNING
        summary[HIGH] -= 1
        summary[WARNING] += 1
        desc += (
            ' The manifest file indicates SHA256withRSA'
            ' is in use.')
        title = ('Certificate algorithm might be '
                 'vulnerable to hash collision')
    findings.append((status, desc, title))
```

**MD5 Detection:**

```python
if re.findall(r'Hash Algorithm: md5', cert_data['cert_data']):
    status = HIGH
    summary[HIGH] += 1
    desc = (
        'Application is signed with MD5. '
        'MD5 hash algorithm is known to have '
        'collision issues.')
    title = 'Certificate algorithm vulnerable to hash collision'
    findings.append((status, desc, title))
```

The `sha256_digest` boolean is determined by checking if the `MANIFEST.MF` file contains `SHA-256-Digest` entries, which indicates that JAR entries are hashed with SHA-256 even if the certificate itself uses SHA1.

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:334](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:383-409]()

## Hardcoded Certificates and Keystores

The `get_hardcoded_cert_keystore()` function scans the application's file list for hardcoded certificates and keystore files, which may indicate security issues such as embedded private keys or test certificates.

```mermaid
graph TD
    Start["get_hardcoded_cert_keystore(app_dic)"]
    
    GetFiles["Get file list from<br/>app_dic['files'] or<br/>app_dic['apk_files']"]
    Start --> GetFiles
    
    InitArrays["Initialize:<br/>certz = []<br/>key_store = []"]
    GetFiles --> InitArrays
    
    IterateFiles["For each file_name<br/>in files"]
    InitArrays --> IterateFiles
    
    CheckExt{"Check file<br/>extension"}
    IterateFiles --> CheckExt
    
    CheckExt -->|".cer, .pem, .cert,<br/>.crt, .pub, .key,<br/>.pfx, .p12, .der"| AddCert["Add to certz[]"]
    CheckExt -->|".jks, .bks"| AddKeystore["Add to key_store[]"]
    CheckExt -->|Other| IterateFiles
    
    AddCert --> IterateFiles
    AddKeystore --> IterateFiles
    
    IterateFiles --> BuildFindings["Build findings list"]
    
    BuildFindings --> CheckCertz{"certz<br/>not empty?"}
    BuildFindings --> CheckKeystore{"key_store<br/>not empty?"}
    
    CheckCertz -->|Yes| CertFinding["Add finding:<br/>'Certificate/Key files<br/>hardcoded inside the app'"]
    CheckKeystore -->|Yes| KeystoreFinding["Add finding:<br/>'Hardcoded Keystore found'"]
    
    CertFinding --> SaveResults["app_dic['file_analysis']<br/>= findings"]
    KeystoreFinding --> SaveResults
```

**File Extensions Detected:**

| Category | Extensions | Risk |
|----------|-----------|------|
| Certificates | .cer, .pem, .cert, .crt, .pub, .key, .pfx, .p12, .der | May contain hardcoded certificates or private keys |
| Keystores | .jks, .bks | Java/Android keystores may contain private keys |

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:45-78]()

## Integration with Static Analysis Pipeline

Certificate analysis is invoked during APK and AAR analysis as part of the broader static analysis workflow.

```mermaid
graph LR
    APKAnalysis["APK Analysis Flow"]
    ManifestData["extract_manifest_data()"]
    CertAnalysis["cert_info(app_dic,<br/>man_dict)"]
    
    APKAnalysis --> ManifestData
    ManifestData --> CertAnalysis
    
    CertAnalysis --> CertResult["Certificate Analysis Dict:<br/>{<br/>  'certificate_info': str,<br/>  'certificate_findings': list,<br/>  'certificate_summary': dict<br/>}"]
    
    CertResult --> SaveDB["save_or_update()<br/>StaticAnalyzerAndroid.CERTIFICATE_ANALYSIS"]
    
    SaveDB --> RenderTemplate["Render android_binary_analysis.html"]
    
    subgraph "AAR Analysis"
        AARFlow["aar_analysis()"]
        AARManifest["get_parsed_manifest()<br/>extract_manifest_data()"]
        AARCert["cert_info()"]
        
        AARFlow --> AARManifest
        AARManifest --> AARCert
    end
```

**Key Integration Points:**

1. **APK Analysis:** [mobsf/StaticAnalyzer/views/android/apk.py]() calls `cert_info()` after manifest extraction
2. **AAR Analysis:** [mobsf/StaticAnalyzer/views/android/jar_aar.py:111]() calls `cert_info()` for AAR files with manifests
3. **Database Storage:** Results stored in `StaticAnalyzerAndroid.CERTIFICATE_ANALYSIS` field [mobsf/StaticAnalyzer/models.py:64]()
4. **Template Rendering:** Certificate information displayed in [mobsf/templates/static_analysis/android_binary_analysis.html:686-691]()

**Sources:** [mobsf/StaticAnalyzer/views/android/jar_aar.py:42-44](), [mobsf/StaticAnalyzer/views/android/jar_aar.py:111](), [mobsf/StaticAnalyzer/views/android/db_interaction.py:68-69](), [mobsf/StaticAnalyzer/views/android/db_interaction.py:209]()

## Data Model

The certificate analysis results are structured as follows:

### Output Dictionary Structure

```python
{
    'certificate_info': str,  # Multi-line string with all certificate details
    'certificate_findings': [  # List of tuples (severity, description, title)
        (severity, description, title),
        ...
    ],
    'certificate_summary': {  # Count of findings by severity
        'high': int,
        'warning': int,
        'info': int
    }
}
```

### Database Storage

The complete result dictionary is stored as a serialized text field in the `StaticAnalyzerAndroid` model:

```python
class StaticAnalyzerAndroid(models.Model):
    # ... other fields ...
    CERTIFICATE_ANALYSIS = models.TextField(default={})
    # ... other fields ...
```

**Sources:** [mobsf/StaticAnalyzer/models.py:64](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:410-414]()

## Report Display

Certificate analysis results are displayed in multiple report formats:

### HTML Report Sections

The analysis results appear in two locations in the HTML templates:

1. **Signer Certificate Section:** Raw certificate information display
   - Location: `#certificate` anchor
   - Template: [mobsf/templates/static_analysis/android_binary_analysis.html:676-698]()

2. **Certificate Analysis Security Findings:** Detailed security findings with severity indicators
   - Location: `#certificate_analysis` anchor  
   - Template: [mobsf/templates/static_analysis/android_binary_analysis.html:1328-1382]()

### PDF Report Display

Certificate information is included in PDF reports with severity-colored badges:

```mermaid
graph LR
    PDFGen["PDF Generation"]
    CertInfo["Certificate Information<br/>Section"]
    CertAnalysis["Certificate Analysis<br/>Findings Section"]
    
    PDFGen --> CertInfo
    PDFGen --> CertAnalysis
    
    CertInfo --> RawCert["Display certificate_info<br/>as pre-formatted text"]
    
    CertAnalysis --> Summary["Summary counts:<br/>HIGH | WARNING | INFO"]
    CertAnalysis --> FindingsTable["Findings table:<br/>Title | Severity | Description"]
    
    Summary --> ColorCode["Color-coded badges:<br/>HIGH = red<br/>WARNING = yellow<br/>INFO = blue"]
    FindingsTable --> ColorCode
```

**Sources:** [mobsf/templates/pdf/android_report.html:202-209](), [mobsf/templates/pdf/android_report.html:459-491]()

## External Tool Dependencies

Certificate analysis relies on several external tools and libraries:

### Tools and Libraries Matrix

| Tool/Library | Purpose | Version Detection | Fallback |
|--------------|---------|-------------------|----------|
| `apksigner.jar` | Verify signature schemes (v1-v4) | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:144-146]() | apksigtool or Androguard |
| `apksigtool` | Extract APK Signature Block, parse v2/v3 certificates | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:177-181]() | Androguard |
| `apksigcopier` | Extract META-INF v1 signature files | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:182-184]() | - |
| `Androguard` | Parse APK, extract certificates via APK object | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:275-277]() | Used as primary if available |
| `asn1crypto` | Parse X.509 ASN.1 certificate structures | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:84]() | Required (no fallback) |
| `cryptography` | Parse public key DER data | [mobsf/StaticAnalyzer/views/android/cert_analysis.py:105-107]() | Required (no fallback) |

**Tool Selection Logic:**

```python
if a:  # Androguard object available
    cert_data = get_cert_data(app_dic['md5'], a, app_dic['app_path'], app_dic['tools_dir'])
else:
    logger.warning('androguard certificate parsing failed, switching to apksigtool')
    cert_data = apksigtool_cert(app_dic['md5'], app_dic['app_path'], app_dic['tools_dir'])
```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:312-323]()

## Error Handling and Logging

The certificate analysis module includes comprehensive error handling with status logging:

### Error Handling Strategy

```mermaid
graph TD
    Function["Certificate Analysis<br/>Function"]
    
    TryBlock["Try Block:<br/>Execute Analysis"]
    Function --> TryBlock
    
    TryBlock --> Success["Success:<br/>Return Results"]
    TryBlock --> Exception["Exception Caught"]
    
    Exception --> LogError["logger.exception(msg)"]
    Exception --> AppendStatus["append_scan_status(<br/>checksum, msg, repr(exp))"]
    
    AppendStatus --> ReturnDefault{"Function Type?"}
    
    ReturnDefault -->|get_hardcoded_cert_keystore| ReturnNone1["Continue<br/>(no return)"]
    ReturnDefault -->|get_signature_versions| ReturnFalse["Return<br/>(False, False,<br/>False, False)"]
    ReturnDefault -->|cert_info| ReturnEmpty["Return<br/>empty dict {}"]
```

**Key Error Patterns:**

1. **Signature Version Extraction Failure:**
   ```python
   except Exception as exp:
       msg = 'Failed to get signature versions with apksigner'
       logger.error(msg)
       append_scan_status(checksum, msg, repr(exp))
   return v1, v2, v3, v4  # Returns current values (may be False)
   ```

2. **Certificate Info Failure:**
   ```python
   except Exception as exp:
       msg = 'Reading Code Signing Certificate'
       logger.exception(msg)
       append_scan_status(app_dic['md5'], msg, repr(exp))
       return {}
   ```

3. **apksigtool Parsing Failure:**
   ```python
   except Exception:
       logger.warning('Failed to get signature versions with apksigtool')
   ```

**Sources:** [mobsf/StaticAnalyzer/views/android/cert_analysis.py:159-162](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:212-213](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:415-419](), [mobsf/StaticAnalyzer/views/android/cert_analysis.py:75-78]()

---

# Page: Code Analysis and SAST Rules

# Code Analysis and SAST Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py](mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py)
- [mobsf/StaticAnalyzer/models.py](mobsf/StaticAnalyzer/models.py)
- [mobsf/StaticAnalyzer/views/android/code_analysis.py](mobsf/StaticAnalyzer/views/android/code_analysis.py)
- [mobsf/StaticAnalyzer/views/android/db_interaction.py](mobsf/StaticAnalyzer/views/android/db_interaction.py)
- [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml](mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml)
- [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml](mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml)
- [mobsf/StaticAnalyzer/views/android/so.py](mobsf/StaticAnalyzer/views/android/so.py)
- [mobsf/StaticAnalyzer/views/common/appsec.py](mobsf/StaticAnalyzer/views/common/appsec.py)
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py](mobsf/StaticAnalyzer/views/ios/db_interaction.py)
- [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml](mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml)
- [mobsf/install/windows/setup.py](mobsf/install/windows/setup.py)
- [mobsf/templates/pdf/android_report.html](mobsf/templates/pdf/android_report.html)
- [mobsf/templates/pdf/ios_report.html](mobsf/templates/pdf/ios_report.html)
- [mobsf/templates/static_analysis/android_binary_analysis.html](mobsf/templates/static_analysis/android_binary_analysis.html)
- [mobsf/templates/static_analysis/android_source_analysis.html](mobsf/templates/static_analysis/android_source_analysis.html)
- [mobsf/templates/static_analysis/ios_binary_analysis.html](mobsf/templates/static_analysis/ios_binary_analysis.html)
- [mobsf/templates/static_analysis/ios_source_analysis.html](mobsf/templates/static_analysis/ios_source_analysis.html)

</details>



## Purpose and Scope

This document describes MobSF's YAML-based Static Application Security Testing (SAST) rule engine used for code-level security analysis. The rule engine performs pattern matching on decompiled code to detect security vulnerabilities, insecure API usage, hardcoded secrets, weak cryptography, and other security issues. 

For information about APK decompilation and extraction, see [APK Processing and Analysis](#2.1.1). For information about certificate validation, see [Certificate Analysis](#2.1.3). For information about malware domain checking (which uses separate signature databases), see [Malware and Tracker Detection](#2.4).

---

## Rule Engine Architecture

The SAST rule engine operates on decompiled source code files (Java for Android, Objective-C/Swift for iOS) and applies YAML-defined pattern matching rules to identify security issues.

### Rule File Organization

```mermaid
graph TB
    subgraph "Android Rules"
        AndroidRules["android_rules.yaml<br/>General security rules"]
        AndroidNIAP["android_niap.yaml<br/>NIAP compliance rules"]
    end
    
    subgraph "iOS Rules"
        ObjCRules["objective_c_rules.yaml<br/>Objective-C rules"]
        SwiftRules["swift_rules.yaml<br/>Swift rules"]
        iOSAPIs["ios_apis.yaml<br/>API detection rules"]
    end
    
    subgraph "Analysis Engine"
        RuleLoader["Rule Loader<br/>Parses YAML files"]
        PatternMatcher["Pattern Matcher<br/>Applies regex patterns"]
        FindingAggregator["Finding Aggregator<br/>Collects and categorizes"]
    end
    
    DecompiledCode["Decompiled Source Code<br/>Java/Objective-C/Swift"]
    
    AndroidRules --> RuleLoader
    AndroidNIAP --> RuleLoader
    ObjCRules --> RuleLoader
    SwiftRules --> RuleLoader
    iOSAPIs --> RuleLoader
    
    RuleLoader --> PatternMatcher
    DecompiledCode --> PatternMatcher
    PatternMatcher --> FindingAggregator
    
    FindingAggregator --> SecurityReport["Security Findings<br/>Categorized by severity"]
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1-771](), [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:1-357](), [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-396](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-566](), [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-85]()

---

## Rule File Structure

Each SAST rule is defined as a YAML object with a standardized structure. Rules are organized in arrays within platform-specific YAML files.

### Core Rule Schema

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Unique identifier for the rule |
| `message` | string | Yes | Human-readable description of the finding |
| `type` | string | Yes | Pattern matching type (Regex, RegexAnd, RegexOr, RegexAndOr, RegexAndNot) |
| `pattern` | string or array | Yes | Regex pattern(s) to match |
| `severity` | string | Yes | Severity level (info, warning, high, good) |
| `input_case` | string | Yes | Case sensitivity (exact, lower) |
| `metadata` | object | Yes | Additional metadata (cvss, cwe, masvs, owasp-mobile, ref) |

### Example Rule Structure

```yaml
- id: android_insecure_ssl
  message: >-
    Insecure Implementation of SSL. Trusting all the certificates or accepting
    self signed certificates is a critical Security Hole. This application is
    vulnerable to MITM attacks
  type: RegexAnd
  pattern:
    - javax\.net\.ssl
    - >-
      TrustAllSSLSocket-Factory|AllTrustSSLSocketFactory|NonValidatingSSLSocketFactory|net\.SSLCertificateSocketFactory|ALLOW_ALL_HOSTNAME_VERIFIER|\.setDefaultHostnameVerifier\(|NullHostnameVerifier\(
  severity: high
  input_case: exact
  metadata:
    cvss: 7.4
    cwe: cwe-295
    owasp-mobile: m3
    masvs: network-3
    ref: https://github.com/MobSF/owasp-mstg/blob/master/Document/0x05g-Testing-Network-Communication.md#android-network-apis
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:25-42]()

---

## Rule Types and Pattern Matching

MobSF supports multiple pattern matching strategies to accommodate different detection scenarios.

### Pattern Matching Types

```mermaid
graph LR
    subgraph "Simple Matching"
        Regex["Regex<br/>Single pattern match"]
    end
    
    subgraph "Logical Combinations"
        RegexAnd["RegexAnd<br/>All patterns must match"]
        RegexOr["RegexOr<br/>Any pattern can match"]
        RegexAndOr["RegexAndOr<br/>First AND, then OR"]
        RegexAndNot["RegexAndNot<br/>First AND, second NOT"]
    end
    
    SourceCode["Source Code File"]
    
    SourceCode --> Regex
    SourceCode --> RegexAnd
    SourceCode --> RegexOr
    SourceCode --> RegexAndOr
    SourceCode --> RegexAndNot
    
    Regex --> Match{"Match?"}
    RegexAnd --> Match
    RegexOr --> Match
    RegexAndOr --> Match
    RegexAndNot --> Match
    
    Match -->|Yes| Finding["Security Finding"]
    Match -->|No| NextRule["Next Rule"]
```

### Type: Regex

Matches a single regular expression pattern in the code.

**Example:**
```yaml
- id: android_ip_disclosure
  type: Regex
  pattern: '(?<![.\d])(?:(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])(?![.\d])'
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1-11]()

### Type: RegexAnd

All patterns in the array must match within the same file for a finding to be reported.

**Example:**
```yaml
- id: android_sql_cipher_aes256
  type: RegexAnd
  pattern:
    - SQLiteDatabase\.loadLibs\(
    - net\.sqlcipher\.
```

This detects SQLCipher usage only when both patterns are present.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:181-195]()

### Type: RegexOr

Any pattern in the array can match to trigger a finding.

**Example:**
```yaml
- id: android_read_write_external
  type: RegexOr
  pattern:
    - \.getExternalStorage
    - \.getExternalFilesDir\(
```

This detects external storage access through multiple APIs.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:119-134]()

### Type: RegexAndOr

First pattern must match (AND), then at least one pattern from the nested array must match (OR).

**Example:**
```yaml
- id: android_webview_allow_file_from_url
  type: RegexAndOr
  pattern:
    - setJavaScriptEnabled\(true\)
    - - \.setAllowFileAccessFromFileURLs\(true\)
      - \.setAllowUniversalAccessFromFileURLs\(true\)
```

This detects JavaScript-enabled WebViews that also allow file URL access.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:164-180]()

### Type: RegexAndNot

First pattern must match (AND), but second pattern must NOT match.

**Example:**
```yaml
- id: ios_webview_disable_js
  type: RegexAndNot
  pattern:
    - WKWebView
    - \.javaScriptEnabled = false
```

This detects WKWebView usage where JavaScript is NOT explicitly disabled.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:495-508]()

---

## Android Security Rules

The Android rule set (`android_rules.yaml`) contains comprehensive security checks covering cryptography, data storage, network security, WebView configuration, and anti-tampering mechanisms.

### Rule Categories

```mermaid
graph TB
    AndroidRules["android_rules.yaml<br/>71 security rules"]
    
    AndroidRules --> Crypto["Cryptography Rules<br/>13 rules"]
    AndroidRules --> Storage["Data Storage Rules<br/>12 rules"]
    AndroidRules --> Network["Network Security Rules<br/>8 rules"]
    AndroidRules --> WebView["WebView Security Rules<br/>7 rules"]
    AndroidRules --> AntiTamper["Anti-Tampering Rules<br/>11 rules"]
    AndroidRules --> Misc["Miscellaneous Rules<br/>20 rules"]
    
    Crypto --> CryptoExamples["• Weak encryption (ECB, DES, RC4)<br/>• Weak hashing (MD5, SHA1)<br/>• Insecure random (java.util.Random)<br/>• Weak IV"]
    
    Storage --> StorageExamples["• World readable/writable files<br/>• External storage access<br/>• Temp file creation<br/>• Logging sensitive data"]
    
    Network --> NetworkExamples["• Insecure SSL implementation<br/>• SSL pinning detection<br/>• Certificate transparency<br/>• WebView SSL errors"]
    
    WebView --> WebViewExamples["• JavaScript interface exposure<br/>• File URL access<br/>• Remote debugging enabled<br/>• Loading from external storage"]
    
    AntiTamper --> TamperExamples["• Root detection<br/>• DexGuard checks<br/>• Package signature checks<br/>• Frida detection"]
    
    Misc --> MiscExamples["• IP disclosure<br/>• Hardcoded credentials<br/>• Clipboard usage<br/>• Tapjacking protection"]
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1-771]()

### Cryptography Rules

#### Weak Encryption Detection

```yaml
- id: android_aes_ecb
  message: >-
    The App uses ECB mode in Cryptographic encryption algorithm. ECB mode is
    known to be weak as it results in the same ciphertext for identical blocks
    of plaintext.
  type: Regex
  pattern: Cipher\.getInstance\(\s*"\s*AES\/ECB
  severity: high
  metadata:
    cvss: 5.9
    cwe: cwe-327
    owasp-mobile: m5
    masvs: crypto-2
```

**Detection Logic:** Matches `Cipher.getInstance()` calls with AES/ECB mode specification.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:549-563]()

#### Weak Hashing Detection

| Rule ID | Detects | Pattern Example | CVSS |
|---------|---------|-----------------|------|
| `android_md5` | MD5 usage | `.getInstance(...MD5` | 7.4 |
| `android_sha1` | SHA-1 usage | `.getInstance(...SHA-1` | 5.9 |
| `android_weak_hash` | MD4 usage | `.getInstance(...MD4` | 7.4 |
| `android_weak_iv` | Hardcoded weak IVs | `0x00,0x00,0x00,0x00...` | 9.8 |

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:636-733]()

### Data Storage Rules

#### World-Accessible Files

```yaml
- id: android_world_writable
  message: The file or SharedPreference is World Writable. Any App can write to the file
  type: RegexOr
  pattern:
    - MODE_WORLD_WRITABLE
    - \.getSharedPreferences\(.{0,50}?2\)
    - 'openFileOutput\(\s*".{1,48}"\s*,\s*2\s*\)'
  severity: high
  metadata:
    cvss: 6
    cwe: cwe-276
    owasp-mobile: m2
    masvs: storage-2
```

**Detection Logic:** Detects three methods of creating world-writable files:
1. `MODE_WORLD_WRITABLE` constant usage
2. `getSharedPreferences()` with mode value `2`
3. `openFileOutput()` with mode value `2`

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:594-608]()

### Network Security Rules

#### SSL Pinning Detection (Positive)

```yaml
- id: android_ssl_pinning
  message: >-
    This App uses SSL certificate pinning to detect or 
    prevent MITM attacks in secure communication channel.
  type: RegexAndOr
  pattern:
    - org\.thoughtcrime\.ssl\.pinning|\.getTrustManagers\(|TrustManagerFactory\.|CertificatePinner\.Builder\(|Retrofit\.Builder\(|Picasso\.Builder\(|\.setHostnameVerifier\(
    - - PinningHelper\.getPinnedHttpsURLConnection|PinningHelper\.getPinnedHttpClient|PinningSSLSocketFactory\(
      - \.setCertificateEntry\(|trustedChain|\.init\(
      - \.add\(
      - \.baseUrl\(
      - \.downloader\(
      - PinningHostnameVerifier\(|\.verify\(|DynamicPinningHostnameVerifier\(
  severity: good
```

**Detection Logic:** First checks for SSL/TLS framework usage, then verifies pinning implementation through various library-specific patterns (OkHttp, Retrofit, Picasso, etc.).

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:332-352]()

### WebView Security Rules

#### JavaScript Bridge Vulnerability

```yaml
- id: android_webview
  message: >-
    Insecure WebView Implementation. Execution of user controlled code in
    WebView is a critical Security Hole.
  type: RegexAnd
  pattern:
    - setJavaScriptEnabled\(true\)
    - addJavascriptInterface\(
  severity: warning
  metadata:
    cvss: 8.8
    cwe: cwe-749
    owasp-mobile: m1
    masvs: platform-7
```

**Detection Logic:** Identifies WebViews with both JavaScript enabled AND a JavaScript interface exposed, creating RCE risk.

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:148-163]()

### Anti-Tampering Detection (Positive Findings)

MobSF identifies anti-tampering mechanisms as "good" findings, indicating the app has security protections.

#### DexGuard Detection Suite

| Rule ID | Detects | Pattern |
|---------|---------|---------|
| `android_debuggable` | Debug detection | `DebugDetector.isDebuggable` |
| `android_debugger_detect` | Debugger detection | `DebugDetector.isDebuggerConnected` |
| `android_emulator_detect` | Emulator detection | `EmulatorDetector.isRunningInEmulator` |
| `android_dexguard_root_detection` | Root detection | `RootDetector.isDeviceRooted` |
| `android_tamper_detect` | APK tampering | `TamperDetector.checkApk` |
| `android_certificate_tamper` | Certificate tampering | `CertificateChecker.checkCertificate` |

All use `type: RegexAnd` with two patterns:
1. `import dexguard\.util`
2. Specific DexGuard API call

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:388-488]()

---

## iOS Security Rules

MobSF maintains separate rule sets for Objective-C and Swift due to syntax and API differences between the languages.

### iOS Rule Organization

```mermaid
graph TB
    subgraph "Objective-C Rules"
        ObjCFile["objective_c_rules.yaml<br/>36 rules"]
        ObjCFile --> ObjCCrypto["Cryptography<br/>MD5, SHA1, AES-ECB"]
        ObjCFile --> ObjCStorage["Data Storage<br/>SQLite, Realm, File Protection"]
        ObjCFile --> ObjCNetwork["Network Security<br/>SSL/TLS, Certificate validation"]
        ObjCFile --> ObjCAuth["Authentication<br/>Biometric, Local Auth"]
        ObjCFile --> ObjCJailbreak["Anti-Jailbreak<br/>Path checks, Frida detection"]
    end
    
    subgraph "Swift Rules"
        SwiftFile["swift_rules.yaml<br/>43 rules"]
        SwiftFile --> SwiftCrypto["Cryptography<br/>MD2/4/5/6, SHA1, Random"]
        SwiftFile --> SwiftStorage["Data Storage<br/>Realm, CoreData, Keychain"]
        SwiftFile --> SwiftNetwork["Network Security<br/>TLS version, Certificate pinning"]
        SwiftFile --> SwiftAuth["Authentication<br/>Biometric ACL, Keychain ACL"]
        SwiftFile --> SwiftWebView["WebView Security<br/>JavaScript, UIWebView deprecation"]
    end
    
    subgraph "API Detection"
        APIFile["ios_apis.yaml<br/>13 rules"]
        APIFile --> APICategories["Info-level detection<br/>URLSession, Keychain<br/>WebView, Encryption APIs"]
    end
```

Sources: [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-396](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-566](), [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-85]()

### Objective-C Rules

#### Banned API Detection

```yaml
- id: ios_banned_api
  message: >-
    The App may contain banned API(s). These API(s) are insecure and must not be
    used.
  input_case: exact
  pattern: '( strcpy\(| memcpy\(| strcat\(| strncat\(| strncpy\(| sprintf\(| sprintf\(| gets\()'
  severity: high
  type: Regex
  metadata:
    cvss: 2.2
    cwe: cwe-676
    masvs: code-8
    owasp-mobile: m7
```

**Detection Logic:** Identifies buffer overflow-prone C functions that should not be used in modern iOS applications.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:112-125]()

#### Jailbreak Detection (Comprehensive)

```yaml
- id: ios_jailbreak_detect
  message: This App may have Jailbreak detection capabilities.
  input_case: exact
  pattern:
    - /Applications/Cydia\.app
    - /Library/MobileSubstrate/MobileSubstrate\.dylib
    - /usr/sbin/sshd
    - /etc/apt
    - cydia://
    # ... 40+ more jailbreak indicators
  severity: good
  type: RegexOr
```

**Detection Logic:** Checks for references to 40+ jailbreak-related paths, URLs, and files including Cydia, Electra, unc0ver, Checkra1n artifacts.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:53-111]()

### Swift Rules

#### Biometric Authentication Security

Swift rules include sophisticated biometric authentication security checks:

```yaml
- id: ios_biometric_acl
  message: Weak biometric ACL flag is associated with a key stored in Keychain. With `.biometryAny/.userPresence/.touchIDAny` flag, an attacker with the ability to add a biometry to the device can authenticate as the user. Use `.biometryCurrentSet/.touchIDCurrentSet` instead.
  input_case: exact
  pattern:
    - \.biometryAny|\.userPresence|\.touchIDAny
    - SecAccessControlCreateWithFlags\(
  severity: high
  type: RegexAnd
  metadata:
    cvss: 2
    cwe: cwe-305
    masvs: auth-8
    owasp-mobile: m1
```

**Detection Logic:** Identifies weak ACL flags in keychain items that allow new biometrics to authenticate, creating a security bypass opportunity.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:286-299]()

#### TLS Version Detection

```yaml
- id: ios_tls3_not_used
  message: TLS 1.3 should be used. Detected old version
  input_case: exact
  pattern:
    - \.TLSMinimumSupportedProtocolVersion
    - - tls_protocol_version_t\.TLSv10
      - tls_protocol_version_t\.TLSv11
  severity: high
  type: RegexAndOr
  metadata:
    cvss: 7.5
    cwe: cwe-757
    masvs: network-2
    owasp-mobile: m3
```

**Detection Logic:** Uses `RegexAndOr` to detect TLS configuration that explicitly sets minimum version to TLS 1.0 or 1.1.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:509-523]()

### iOS API Detection Rules

The `ios_apis.yaml` file contains informational rules (severity: `info`) for detecting common iOS API usage patterns without implying vulnerabilities:

| Rule ID | Detects | Pattern |
|---------|---------|---------|
| `api_network_calls` | Network APIs | `URLSession\|CFStream\|NSStream` |
| `api_keychain_access` | Keychain usage | `Keychain\|SecItemAdd\|SecItemUpdate` |
| `api_webview` | WebView components | `UIWebView\|WKWebView` |
| `api_encryption` | Encryption APIs | `CommonCrypto\|CryptoKit` |
| `api_local_auth` | Biometric auth | `LAContext` |
| `api_userdefaults` | UserDefaults | `UserDefaults` |

Sources: [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-85]()

---

## NIAP Compliance Rules

The National Information Assurance Partnership (NIAP) ruleset (`android_niap.yaml`) validates compliance with security functional requirements from the Protection Profile for Application Software.

### NIAP Rule Structure

NIAP rules differ from standard security rules in structure:

```yaml
- id: FCS_RBG_EXT.1.1
  type: code
  choice_type: or
  message: Random Bit Generation Services
  selection: 'The application {} for its cryptographic operations.'
  choice:
    - - java\.security\.SecureRandomSpi
      - implement DRBG functionality
    - - java\.security\.SecureRandom
      - invoke platform-provided DRBG functionality
    - - java\.util\.Random
      - use no DRBG functionality
  class: Security Functional Requirements
```

**Key Differences:**
- `choice_type`: Specifies logical operator (or, and, all)
- `selection`: Template string with `{}` placeholder
- `choice`: Array of [pattern, description] pairs
- `class`: NIAP requirement category

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:1-13]()

### NIAP Rule Categories

```mermaid
graph TB
    NIAP["android_niap.yaml<br/>NIAP Protection Profile Compliance"]
    
    NIAP --> SFR["Security Functional<br/>Requirements<br/>14 rules"]
    NIAP --> SelectionBased["Selection-Based<br/>Requirements<br/>10 rules"]
    NIAP --> Optional["Optional<br/>Requirements<br/>1 rule"]
    
    SFR --> SFRRules["• FCS_RBG_EXT.1.1 - DRBG<br/>• FCS_STO_EXT.1.1 - Credential Storage<br/>• FCS_CKM_EXT.1.1 - Key Generation<br/>• FDP_DEC_EXT.1.1/.2 - Resource Access<br/>• FDP_NET_EXT.1.1 - Network Comms<br/>• FDP_DAR_EXT.1.1 - Encryption<br/>• FMT_MEC_EXT.1.1 - Configuration<br/>• FTP_DIT_EXT.1.1 - Data in Transit"]
    
    SelectionBased --> SelectRules["• FCS_CKM.1.1(1) - Asymmetric Keys<br/>• FCS_CKM.1.1(3) - Password PBKDF<br/>• FCS_COP.1.1(1-4) - Crypto Ops<br/>• FCS_HTTPS_EXT.1.1-3 - HTTPS<br/>• FIA_X509_EXT.1.1-2.2 - X.509<br/>• FPT_TUD_EXT.2.1 - Updates"]
    
    Optional --> OptRules["• FCS_CKM.1.1(2) - Symmetric Keys"]
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:1-357]()

### Key NIAP Rules

#### Cryptographic Key Generation (RSA)

```yaml
- id: FCS_CKM.1.1(1)
  type: code
  choice_type: and
  message: Cryptographic Asymmetric Key Generation
  selection: 'The application generate asymmetric cryptographic keys {}.'
  choice:
    - - - 'java\.security\.KeyPairGenerator|\.getInstance\(.{0,48}(?:RSA|rsa)'
        - 512|768|1024
      - >-
        not in accordance with FCS_CKM.1.1(1) using key generation algorithm RSA
        schemes and cryptographic key sizes of 1024-bit or lower
    - - - 'java\.security\.KeyPairGenerator|\.getInstance\(.{0,48}(?:RSA|rsa)'
        - 2048|3072|4096
      - >-
        in accordance with a specified cryptographic key generation algorithm
        RSA schemes using cryptographic key sizes of 2048-bit or greater
```

**Detection Logic:** 
- `choice_type: and` requires all nested patterns to match
- First choice detects weak RSA key sizes (≤1024 bits) as non-compliant
- Second choice detects strong RSA key sizes (≥2048 bits) as compliant

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:134-150]()

#### X.509 Certificate Validation

```yaml
- id: FIA_X509_EXT.1.1
  type: code
  choice_type: all
  message: X.509 Certificate Validation
  selection: >-
    The application invoked platform-provided functionality to validate
    certificates in accordance with the following rules: {}.
  choice:
    - - X509HostnameVerifier
      - RFC 5280 certificate validation and certificate path validation
    - - checkClientTrusted
      - The certificate path must terminate with a trusted CA certificate
    - - \.getBasicConstraints\(\).{0,48}0|\.getBasicConstraints\(\) >.{0,48} -1
      - >-
        The application validate a certificate path by ensuring the presence of
        the basicConstraints extension and that the CA flag is set to TRUE for
        all CA certificates
    - - \.isRevoked\(|\(PKIXRevocationChecker
      - >-
        The application validate the revocation status of the certificate using
        the Online Certificate Status Protocol (OCSP) as specified in RFC 2560
        or a Certificate Revocation List (CRL) as specified in RFC 5759 or an
        OCSP TLS Status Request Extension (i.e., OCSP stapling) as specified in
        RFC 6066
```

**Detection Logic:** `choice_type: all` checks if the app implements ALL required validation mechanisms:
1. Hostname verification
2. Trusted CA validation
3. Basic constraints validation
4. Revocation checking (OCSP/CRL)

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:265-289]()

---

## Security Finding Categorization

### Severity Levels

MobSF categorizes findings into four severity levels:

| Severity | CVSS Range | Color Code | Typical Issues |
|----------|------------|------------|----------------|
| `high` | 7.0-10.0 | Red | Weak crypto, world-readable files, SSL bypass, RCE vulnerabilities |
| `warning` | 4.0-6.9 | Orange | Logging, insecure random, hardcoded secrets, deprecated APIs |
| `info` | 0.0-3.9 | Blue | API usage detection, configuration notices |
| `good` | 0.0 | Green | Security controls present (SSL pinning, root detection, anti-debugging) |

### Metadata Schema

Each rule includes comprehensive metadata for compliance mapping:

```mermaid
graph LR
    RuleMetadata["Rule Metadata"]
    
    RuleMetadata --> CVSS["cvss<br/>CVSS v3.1 Score<br/>0.0-10.0"]
    RuleMetadata --> CWE["cwe<br/>Common Weakness<br/>Enumeration ID"]
    RuleMetadata --> MASVS["masvs<br/>Mobile App Security<br/>Verification Standard"]
    RuleMetadata --> OWASP["owasp-mobile<br/>OWASP Mobile Top 10<br/>m1-m10"]
    RuleMetadata --> Ref["ref<br/>Reference URL<br/>OWASP MSTG links"]
    
    CVSS --> SeverityCalc["Severity<br/>Calculation"]
    CWE --> ComplianceMap["Compliance<br/>Mapping"]
    MASVS --> ComplianceMap
    OWASP --> ComplianceMap
    Ref --> Documentation["Additional<br/>Documentation"]
```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:7-11](), [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:37-42]()

### MASVS Categories

Rules are mapped to MASVS (Mobile Application Security Verification Standard) controls:

| MASVS Category | Example Controls | Sample Rules |
|----------------|------------------|--------------|
| `storage-*` | Data storage security | `storage-2` (external storage), `storage-3` (logs), `storage-14` (encryption) |
| `crypto-*` | Cryptographic controls | `crypto-2` (weak cipher), `crypto-3` (weak IV), `crypto-4` (weak hash) |
| `network-*` | Network communication | `network-3` (SSL validation), `network-4` (cert pinning) |
| `platform-*` | Platform interaction | `platform-5` (WebView), `platform-7` (JavaScript interface) |
| `resilience-*` | Anti-reverse engineering | `resilience-1` (root detection), `resilience-2` (debugging) |
| `code-*` | Code quality | `code-2` (IP disclosure), `code-8` (banned APIs) |
| `auth-*` | Authentication | `auth-8` (biometric authentication) |

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1-771](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-566]()

### OWASP Mobile Top 10 Mapping

| OWASP Mobile | Description | Example Android Rules |
|--------------|-------------|----------------------|
| `m1` | Improper Platform Usage | `android_webview`, `android_hiddenui` |
| `m2` | Insecure Data Storage | `android_world_writable`, `android_read_write_external` |
| `m3` | Insecure Communication | `android_insecure_ssl`, `android_webview_ignore_ssl` |
| `m5` | Insufficient Cryptography | `android_aes_ecb`, `android_weak_ciphers`, `android_md5` |
| `m7` | Client Code Quality | `android_sql_raw_query`, `android_jackson_deserialize` |
| `m9` | Reverse Engineering | `android_hardcoded` |
| `m10` | Extraneous Functionality | N/A (deprecated in newer OWASP Mobile lists) |

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:20-24](), [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:40-41]()

---

## Rule Execution Flow

### Analysis Pipeline

```mermaid
graph TB
    Start["Static Analysis Start"]
    
    Start --> LoadRules["Load YAML Rules<br/>Platform-specific rule files"]
    LoadRules --> ParseRules["Parse Rule Definitions<br/>Extract patterns and metadata"]
    
    ParseRules --> DecompCode["Access Decompiled Code<br/>Java/Objective-C/Swift files"]
    
    DecompCode --> FileLoop{"For Each<br/>Source File"}
    
    FileLoop --> RuleLoop{"For Each<br/>Rule"}
    
    RuleLoop --> CheckType{"Rule Type?"}
    
    CheckType -->|Regex| SimpleMatch["Apply Single Pattern<br/>re.search()"]
    CheckType -->|RegexAnd| AndMatch["Apply All Patterns<br/>All must match"]
    CheckType -->|RegexOr| OrMatch["Apply Any Pattern<br/>One must match"]
    CheckType -->|RegexAndOr| AndOrMatch["Apply First AND<br/>Then nested OR"]
    CheckType -->|RegexAndNot| AndNotMatch["Apply First AND<br/>Second must NOT match"]
    
    SimpleMatch --> MatchCheck{"Match<br/>Found?"}
    AndMatch --> MatchCheck
    OrMatch --> MatchCheck
    AndOrMatch --> MatchCheck
    AndNotMatch --> MatchCheck
    
    MatchCheck -->|Yes| CreateFinding["Create Finding<br/>Store metadata"]
    MatchCheck -->|No| RuleLoop
    
    CreateFinding --> RuleLoop
    
    RuleLoop -->|More Rules| CheckType
    RuleLoop -->|Done| FileLoop
    
    FileLoop -->|More Files| RuleLoop
    FileLoop -->|Done| Aggregate["Aggregate Findings<br/>Group by severity"]
    
    Aggregate --> Categorize["Categorize by<br/>MASVS/OWASP/CWE"]
    Categorize --> Report["Generate Security Report"]
```

### Input Case Handling

Rules specify case sensitivity via the `input_case` field:

- **`exact`**: Case-sensitive matching (most common for API calls)
  ```yaml
  input_case: exact
  pattern: java\.security\.SecureRandom
  ```

- **`lower`**: Convert source to lowercase before matching (used for hardcoded secrets)
  ```yaml
  input_case: lower
  pattern: (password\s*=\s*[\'|\"].{1,100}[\'|\"]\s{0,5})
  ```

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:6](), [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:760]()

---

## Rule File Locations

### Directory Structure

```
mobsf/StaticAnalyzer/views/
├── android/
│   └── rules/
│       ├── android_rules.yaml          # 71 general security rules
│       └── android_niap.yaml           # 25 NIAP compliance rules
└── ios/
    └── rules/
        ├── objective_c_rules.yaml      # 36 Objective-C rules
        ├── swift_rules.yaml            # 43 Swift rules
        └── ios_apis.yaml               # 13 API detection rules
```

**Total Rule Count:** 188 security rules across all platforms

Sources: [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml:1](), [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml:1](), [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1](), [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1]()

---

## Summary

MobSF's SAST rule engine provides:

1. **Platform Coverage**: Dedicated rule sets for Android (Java), iOS (Objective-C), and iOS (Swift)
2. **Flexible Matching**: Five pattern matching types (Regex, RegexAnd, RegexOr, RegexAndOr, RegexAndNot)
3. **Compliance Mapping**: Automatic mapping to CVSS, CWE, MASVS, and OWASP Mobile Top 10
4. **NIAP Support**: Specialized rules for NIAP Protection Profile validation
5. **Extensibility**: YAML-based rules allow easy customization and extension
6. **Comprehensive Coverage**: 188 built-in rules covering cryptography, data storage, network security, and anti-tampering

The rule engine operates on decompiled source code, identifying security vulnerabilities through regex pattern matching and producing categorized findings with severity ratings and compliance metadata.

---

# Page: Package Formats (XAPK, AAB, APKS)

# Package Formats (XAPK, AAB, APKS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/views/common/device.py](mobsf/DynamicAnalyzer/views/common/device.py)
- [mobsf/DynamicAnalyzer/views/common/frida/views.py](mobsf/DynamicAnalyzer/views/common/frida/views.py)
- [mobsf/StaticAnalyzer/forms.py](mobsf/StaticAnalyzer/forms.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/android/views/view_source.py](mobsf/StaticAnalyzer/views/android/views/view_source.py)
- [mobsf/StaticAnalyzer/views/android/xapk.py](mobsf/StaticAnalyzer/views/android/xapk.py)
- [mobsf/StaticAnalyzer/views/ios/binary_analysis.py](mobsf/StaticAnalyzer/views/ios/binary_analysis.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/ios/views/view_source.py](mobsf/StaticAnalyzer/views/ios/views/view_source.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)

</details>



## Purpose and Scope

This page documents how MobSF preprocesses three non-standard Android package formats — **XAPK**, **APKS** (split APKs), and **AAB** (Android App Bundle) — before routing them into the standard APK analysis pipeline.

All three formats are converted to a single `.apk` file as an intermediate step. After conversion, analysis proceeds identically to a directly uploaded APK file. For documentation of what happens after that conversion (APK parsing, manifest analysis, code analysis), see:

- APK processing: [2.1.1](#2.1.1)
- Manifest analysis: [2.1.2](#2.1.2)
- Code analysis and SAST: [2.1.4](#2.1.4)

For the overall Android static analysis entry point and how file types are routed, see [2.1](#2.1).

---

## Where Format Preprocessing Fits

The `static_analyzer()` function in [mobsf/StaticAnalyzer/views/android/static_analyzer.py]() is the entry point for all Android scans. It reads the file type from `RecentScansDB` and dispatches to a format-specific handler before proceeding to APK analysis.

**Format routing diagram — `static_analyzer()` entry point**

```mermaid
flowchart TD
    A["static_analyzer(request, checksum)"] --> B{"typ from RecentScansDB"}
    B -->|"xapk"| C["handle_xapk(app_dic)"]
    B -->|"apks"| D["handle_split_apk(app_dic)"]
    B -->|"aab"| E["handle_aab(app_dic)"]
    B -->|"apk"| F["apk_analysis()"]
    C -->|"typ = 'apk'"| F
    D -->|"typ = 'apk'"| F
    E -->|"typ = 'apk'"| F
    C -->|"False"| ERR["raise Exception('Invalid XAPK File')"]
    D -->|"None"| ERR2["raise Exception('Invalid Split APK File')"]
    E -->|"None"| ERR3["raise Exception('Invalid AAB File')"]
```

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:95-113]()

---

## Handler Functions

All three handler functions live in a single module:

**`mobsf/StaticAnalyzer/views/android/xapk.py`**

| Function | Input format | Output |
|---|---|---|
| `handle_xapk(app_dic)` | `.xapk` | `{checksum}.apk` (base APK) |
| `handle_split_apk(app_dic)` | `.apks` | `{checksum}.apk` (base APK) |
| `handle_aab(app_dic)` | `.aab` | `{checksum}.apk` (universal APK) |

All functions return `True` on success, `False` or `None` on failure.

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:1-127]()

---

## XAPK Processing (`handle_xapk`)

An XAPK is a zip archive that bundles multiple APKs along with a `manifest.json` descriptor.

**Processing steps:**

1. Unzip `{checksum}.xapk` into the app directory using `unzip()`.
2. Assert `manifest.json` is present in the extracted file list.
3. Parse `manifest.json` and extract the `split_apks` array.
4. Locate the entry where `id == 'base'`.
5. Validate the base APK path using `is_safe_path()` (path traversal guard).
6. Move the base APK to `{checksum}.apk`.

**`manifest.json` structure (relevant fields):**

```json
{
  "split_apks": [
    { "id": "base", "file": "base.apk" },
    { "id": "config.arm64_v8a", "file": "config.arm64_v8a.apk" }
  ]
}
```

Only the `base` entry is used. All other split APKs (architecture configs, density configs, etc.) are discarded.

**Sequence diagram — XAPK extraction**

```mermaid
sequenceDiagram
    participant SA as "static_analyzer()"
    participant HX as "handle_xapk(app_dic)"
    participant FS as "File System"
    SA->>HX: "call with app_dic"
    HX->>FS: "unzip({checksum}.xapk)"
    FS-->>HX: "file list"
    HX->>FS: "read manifest.json"
    FS-->>HX: "split_apks list"
    HX->>HX: "find id=='base'"
    HX->>FS: "is_safe_path() check"
    HX->>FS: "move base APK → {checksum}.apk"
    HX-->>SA: "True"
    SA->>SA: "typ = 'apk'"
```

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:22-51]()

---

## Split APK Processing (`handle_split_apk`)

`.apks` files are zip archives produced by tools like `bundletool` and contain multiple APK files split by ABI, density, and language. MobSF extracts only the base APK for analysis.

**Processing steps:**

1. Check if `AndroidManifest.xml` already exists in the app directory (indicates a prior extraction; return `True` immediately).
2. Unzip `{checksum}.apks` into the app directory using `unzip()`.
3. Iterate through extracted files looking for a base APK using this priority:
   - First match: filename ending in `base.apk`.
   - Fallback: any `.apk` file whose name does **not** contain `config.` (case-insensitive).
4. Validate path using `is_safe_path()`.
5. Move the matched file to `{checksum}.apk`.

**APK selection logic:**

```
for apk in extracted_files:
    if apk.endswith('base.apk') and safe_path → use this
    elif 'config.' not in apk.lower() and apk.endswith('.apk') and safe_path → use this
```

The `config.` prefix convention is how Android split APK sets name their non-base modules (e.g., `config.arm64_v8a.apk`, `config.xhdpi.apk`).

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:54-73]()

---

## AAB Processing (`handle_aab`)

An Android App Bundle (`.aab`) is Google's publishing format. It cannot be installed or analyzed directly as an APK. MobSF uses **bundletool** to convert it to a universal APK.

**Processing steps:**

1. Check if `AndroidManifest.xml` already exists (skip if prior conversion completed).
2. Locate the bundletool JAR:
   - If `settings.BUNDLE_TOOL` is set and the file exists, use that path.
   - Otherwise, fall back to `tools/bundletool-all-1.17.2.jar`.
3. Run bundletool with `--mode=universal` to produce a `{checksum}.apks` archive containing a single `universal.apk`.
4. Unzip the `.apks` archive.
5. Move `universal.apk` to `{checksum}.apk`.
6. Delete the intermediate `.apks` file.

**bundletool invocation:**

```
java -jar bundletool-all-1.17.2.jar build-apks \
    --bundle={checksum}.aab \
    --output={checksum}.apks \
    --mode=universal
```

The subprocess has a 300-second timeout. If it expires, a `subprocess.TimeoutExpired` exception is caught and logged, and the function returns `None`.

**Sequence diagram — AAB to APK conversion**

```mermaid
sequenceDiagram
    participant SA as "static_analyzer()"
    participant HA as "handle_aab(app_dic)"
    participant BT as "bundletool (subprocess)"
    participant FS as "File System"
    SA->>HA: "call with app_dic"
    HA->>FS: "check AndroidManifest.xml exists?"
    alt "already converted"
        HA-->>SA: "True"
    else "needs conversion"
        HA->>HA: "resolve bundletool path"
        HA->>BT: "java -jar bundletool build-apks --mode=universal"
        BT-->>FS: "write {checksum}.apks"
        HA->>FS: "unzip {checksum}.apks"
        FS-->>HA: "universal.apk in file list"
        HA->>FS: "is_safe_path() check"
        HA->>FS: "move universal.apk → {checksum}.apk"
        HA->>FS: "delete {checksum}.apks"
        HA-->>SA: "True"
    end
    SA->>SA: "typ = 'apk'"
```

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:76-127]()

---

## Bundletool Configuration

| Setting | Description | Default |
|---|---|---|
| `settings.BUNDLE_TOOL` | Optional path to a custom bundletool JAR | Not set |
| fallback path | `{tools_dir}/bundletool-all-1.17.2.jar` | Bundled in repo |

The `tools_dir` is resolved as `{BASE_DIR}/StaticAnalyzer/tools/` inside `static_analyzer()`.

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:91-97](), [mobsf/StaticAnalyzer/views/android/static_analyzer.py:90-91]()

---

## Idempotency / Re-scan Behavior

Both `handle_split_apk` and `handle_aab` include an early-exit check: if `AndroidManifest.xml` already exists in the app directory, they return `True` immediately without re-extracting. This avoids redundant work when a re-scan is triggered on an already-processed file.

`handle_xapk` does not include this shortcut; it re-extracts the XAPK on every call (the move operation is idempotent because the destination file is overwritten).

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:59-61](), [mobsf/StaticAnalyzer/views/android/xapk.py:85-87]()

---

## Security: Path Traversal Protection

All three handlers call `is_safe_path()` from `mobsf.MobSF.utils` before moving any extracted file. This guards against a malicious archive that contains a file path like `../../etc/passwd` as a split APK filename. If the path check fails, the handler skips that entry.

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:48](), [mobsf/StaticAnalyzer/views/android/xapk.py:64](), [mobsf/StaticAnalyzer/views/android/xapk.py:112]()

---

## Module and Import Map

**Code entity relationships for the format handling subsystem**

```mermaid
graph TD
    SA["static_analyzer.py\nstatic_analyzer()"] -->|"imports"| XA["xapk.py"]
    XA -->|"handle_xapk()"| HX["handle_xapk"]
    XA -->|"handle_split_apk()"| HS["handle_split_apk"]
    XA -->|"handle_aab()"| HA["handle_aab"]
    XA -->|"uses"| SHF["shared_func.py\nunzip()"]
    XA -->|"uses"| UTIL["utils.py\nappend_scan_status()\nfind_java_binary()\nis_file_exists()\nis_safe_path()"]
    XA -->|"uses"| BT["bundletool JAR\n(subprocess)"]
    SA -->|"on success"| APK["apk.py\napk_analysis()"]
```

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:1-18](), [mobsf/StaticAnalyzer/views/android/static_analyzer.py:22-26]()

---

# Page: iOS Static Analysis

# iOS Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/views/common/shared.py](mobsf/DynamicAnalyzer/views/common/shared.py)
- [mobsf/StaticAnalyzer/models.py](mobsf/StaticAnalyzer/models.py)
- [mobsf/StaticAnalyzer/views/android/apk.py](mobsf/StaticAnalyzer/views/android/apk.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/code_analysis.py](mobsf/StaticAnalyzer/views/android/code_analysis.py)
- [mobsf/StaticAnalyzer/views/android/db_interaction.py](mobsf/StaticAnalyzer/views/android/db_interaction.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/so.py](mobsf/StaticAnalyzer/views/android/so.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/common/appsec.py](mobsf/StaticAnalyzer/views/common/appsec.py)
- [mobsf/StaticAnalyzer/views/common/async_task.py](mobsf/StaticAnalyzer/views/common/async_task.py)
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py](mobsf/StaticAnalyzer/views/ios/db_interaction.py)
- [mobsf/StaticAnalyzer/views/ios/ipa.py](mobsf/StaticAnalyzer/views/ios/ipa.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)
- [mobsf/templates/general/tasks.html](mobsf/templates/general/tasks.html)
- [mobsf/templates/pdf/android_report.html](mobsf/templates/pdf/android_report.html)
- [mobsf/templates/pdf/ios_report.html](mobsf/templates/pdf/ios_report.html)
- [mobsf/templates/static_analysis/android_binary_analysis.html](mobsf/templates/static_analysis/android_binary_analysis.html)
- [mobsf/templates/static_analysis/android_source_analysis.html](mobsf/templates/static_analysis/android_source_analysis.html)
- [mobsf/templates/static_analysis/ios_binary_analysis.html](mobsf/templates/static_analysis/ios_binary_analysis.html)
- [mobsf/templates/static_analysis/ios_source_analysis.html](mobsf/templates/static_analysis/ios_source_analysis.html)

</details>



This page documents the iOS static analysis subsystem in MobSF, which processes iOS applications (IPA files) and source code archives (ZIP) to identify security vulnerabilities, insecure configurations, and privacy concerns without executing the application. The analysis is coordinated by `mobsf/StaticAnalyzer/views/ios/static_analyzer.py`, which orchestrates the various analysis modules. For runtime testing, see page 3.2 (iOS Dynamic Analysis).

## Supported File Types

The iOS static analyzer processes the following file types:

| Format | Description | Primary Analysis Modules |
|--------|-------------|--------------------------|
| IPA | iOS Application Package Archive | `ipa.py`, `binary_analysis.py`, `plist_analysis.py` |
| ZIP | iOS Source Code Archive | `plist_analysis.py`, `code_analysis.py` |
| Dylib | Dynamic Library Binary | `binary_analysis.py` |
| Framework | iOS Framework Bundle | `binary_analysis.py` |
| A | Static Library Archive | `binary_analysis.py` |

The file type is detected based on file extension and magic bytes in the upload handler before routing to the appropriate analyzer.

Sources: [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](), [mobsf/StaticAnalyzer/views/ios/ipa.py]()

## Analysis Workflow

The iOS static analysis pipeline is executed through `static_analyzer_ios()` function in [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](). The workflow varies based on file type:

```mermaid
graph TD
    Upload["File Upload"] --> Router["static_analyzer_ios()"]
    Router --> TypeCheck{"scan_type"}
    
    TypeCheck -->|"ipa"| IPA["ipa_analysis()"]
    TypeCheck -->|"zip"| ZIP["ios_source_analysis()"]
    TypeCheck -->|"dylib,a"| LIB["library_analysis()"]
    
    IPA --> Extract["unzip_ipa()"]
    Extract --> PlistIPA["plist_analysis(scan_type='ipa')"]
    ZIP --> PlistZIP["plist_analysis(scan_type='zip')"]
    
    PlistIPA --> BinInfo["get_bin_info()"]
    BinInfo --> BinAnalysis["binary_analysis()"]
    BinAnalysis --> MachO["run_otool() / class_dump()"]
    
    PlistZIP --> CodeAnalysis["ios_source_analysis()"]
    PlistIPA --> CodeAnalysis
    
    LIB --> BinAnalysis
    
    CodeAnalysis --> SAST["ios_rules_check()"]
    SAST --> Strings["get_strings_from_ipa()"]
    Strings --> URLs["extract_urls_n_email()"]
    
    URLs --> Firebase["firebase_analysis()"]
    Firebase --> Trackers["Trackers.get_trackers()"]
    Trackers --> Secrets["get_plist_secrets()"]
    
    Secrets --> SaveDB["save_or_update()"]
    SaveDB --> Context["get_context_from_analysis()"]
    Context --> Render["Template Rendering"]
```

**Key Functions:**
- `plist_analysis()` at [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:109-218]() - Extracts metadata, permissions, ATS config
- `binary_analysis()` - Performs Mach-O binary inspection
- `ios_rules_check()` - YAML-based SAST rules engine
- `get_plist_secrets()` at [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:237-261]() - Detects hardcoded secrets in plists
- `save_or_update()` at [mobsf/StaticAnalyzer/views/ios/db_interaction.py:148-220]() - Persists results to `StaticAnalyzerIOS` model

Sources: [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](), [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:109-218](), [mobsf/StaticAnalyzer/views/ios/db_interaction.py:148-220]()

## System Architecture

The iOS static analysis subsystem integrates with MobSF's shared analysis infrastructure:

```mermaid
graph TB
    StaticAnalyzer["static_analyzer_ios()<br/>views/ios/static_analyzer.py"]
    
    StaticAnalyzer --> PlistParser["plist_analysis()<br/>views/ios/plist_analysis.py"]
    StaticAnalyzer --> BinaryAnalyzer["binary_analysis()<br/>views/ios/binary_analysis.py"]
    StaticAnalyzer --> CodeAnalyzer["ios_source_analysis()<br/>views/ios/code_analysis.py"]
    
    PlistParser --> PermCheck["check_permissions()<br/>views/ios/kb/permission_analysis.py"]
    PlistParser --> ATSCheck["check_transport_security()<br/>views/ios/app_transport_security.py"]
    PlistParser --> BundleID["get_bundle_id()<br/>plist_analysis.py:40-93"]
    
    BinaryAnalyzer --> OTool["run_otool()"]
    BinaryAnalyzer --> ClassDump["class_dump()"]
    BinaryAnalyzer --> Checksec["checksec binary protection analysis"]
    
    CodeAnalyzer --> RulesEngine["ios_rules_check()<br/>YAML-based SAST"]
    CodeAnalyzer --> StringExtract["get_strings_from_ipa()"]
    
    StaticAnalyzer --> TrackerDetect["Trackers.get_trackers()<br/>MalwareAnalyzer/views/Trackers.py"]
    StaticAnalyzer --> FirebaseCheck["firebase_analysis()<br/>views/common/firebase.py"]
    StaticAnalyzer --> SecretScan["get_plist_secrets()<br/>plist_analysis.py:237-261"]
    
    StaticAnalyzer --> DBSave["save_or_update()<br/>views/ios/db_interaction.py:148-220"]
    DBSave --> StaticAnalyzerIOS["StaticAnalyzerIOS Model<br/>models.py:88-131"]
    
    StaticAnalyzerIOS --> Dashboard["get_ios_dashboard()<br/>views/common/appsec.py:272-361"]
    StaticAnalyzerIOS --> PDFReport["PDF Generation"]
    
    StaticAnalyzer -.-> AppStore["App Store Metadata API"]
    StaticAnalyzer -.-> VirusTotal["VirusTotal API<br/>(Optional)"]
```

**Core Modules:**
- `plist_analysis.py` - Parses Info.plist, entitlements, .pbxproj files using `plistlib` and `openstep_parser`
- `binary_analysis.py` - Analyzes Mach-O binaries for security features (PIE, NX, Stack Canary, ARC)
- `code_analysis.py` - Pattern-based source code security analysis
- `db_interaction.py` - Database CRUD operations for `StaticAnalyzerIOS` model

Sources: [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:1-261](), [mobsf/StaticAnalyzer/views/ios/db_interaction.py:1-245](), [mobsf/StaticAnalyzer/models.py:88-131]()

## Key Analysis Components

### 1. Plist Analysis (`plist_analysis.py`)

The `plist_analysis()` function at [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:109-218]() extracts metadata and security configuration from Info.plist files:

**Core Operations:**
- Locates Info.plist using `os.walk()` for ZIP sources or `.app` directory for IPA
- Parses binary plist using Python's `plistlib.load()` at [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:169-170]()
- Converts to XML with `plistlib.dumps()` at [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:172]()

**Bundle Identifier Resolution:**
The `get_bundle_id()` function at [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:40-93]() employs multi-source fuzzy logic:
1. Extracts `CFBundleIdentifier` from Info.plist
2. Searches `.entitlements` files for `com.apple.security.application-groups`
3. Parses `.pbxproj` files using `OpenStepDecoder` for `PRODUCT_BUNDLE_IDENTIFIER`
4. Returns shortest valid identifier (avoids template variables like `$(PRODUCT_NAME)`)

**Metadata Extracted:**
| Plist Key | Python Variable | Purpose |
|-----------|-----------------|---------|
| `CFBundleDisplayName` / `CFBundleName` | `bin_name` | App display name |
| `CFBundleExecutable` | `bin` | Binary executable name |
| `CFBundleVersion` | `build` | Build number |
| `DTSDKName` | `sdk` | SDK version |
| `MinimumOSVersion` | `min` | Minimum iOS version |
| `CFBundleURLTypes` | `bundle_url_types` | URL schemes |

**Permission Analysis:**
Invokes `check_permissions()` from [mobsf/StaticAnalyzer/views/ios/kb/permission_analysis.py]() at line 206 to map iOS permission keys (e.g., `NSCameraUsageDescription`) to security implications.

**ATS Configuration:**
Calls `check_transport_security()` from [mobsf/StaticAnalyzer/views/ios/app_transport_security.py]() at line 208 to analyze:
- `NSAppTransportSecurity` global settings
- `NSExceptionDomains` for cleartext exceptions
- `NSAllowsArbitraryLoads` flag
- Domain-specific TLS requirements

Returns `ats_findings` array with severity levels (`high`, `warning`, `info`, `secure`) and `ats_summary` counts.

**Secret Detection:**
The `get_plist_secrets()` function at [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:237-261]() scans all `.plist` files:
- Uses regex `sub('<[^<]+>', '', data)` to strip XML tags
- Checks `<key>` elements with `is_secret_key()` from [mobsf/StaticAnalyzer/views/common/shared_func.py]()
- Extracts adjacent `<string>` values (single-token, non-spaced values)

Sources: [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:1-261](), [mobsf/StaticAnalyzer/views/ios/kb/permission_analysis.py](), [mobsf/StaticAnalyzer/views/ios/app_transport_security.py]()

### 2. Binary Analysis

Analyzes Mach-O binaries using system tools (`otool`, `class-dump`, `nm`, `codesign`):

**Security Feature Detection:**
- **PIE (Position Independent Executable)** - Checks for `__PAGEZERO` segment
- **Stack Canary** - Searches for `__stack_chk_guard` symbol
- **ARC (Automatic Reference Counting)** - Detects `_objc_release` symbols
- **NX bit** - Validates non-executable stack/heap segments
- **RPath** - Identifies `@rpath` in `LC_LOAD_DYLIB` commands
- **Code Signing** - Verifies signature with `codesign -dv`

**Library Enumeration:**
- Extracts dynamic libraries from `LC_LOAD_DYLIB` load commands
- Identifies frameworks in `Frameworks/` directory
- Lists weak-linked libraries from `LC_LOAD_WEAK_DYLIB`

**Symbol Analysis:**
- Dumps Objective-C classes using `class-dump`
- Extracts method signatures for API analysis
- Identifies Swift vs Objective-C based on symbol mangling

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py]()

### 3. Code Analysis

YAML-based SAST rules engine (similar to Android analysis page 2.1.4):

**Rule Matching:**
- Regex pattern matching on decompiled source
- RegexAnd/RegexOr combinators for complex patterns
- Severity classification (high/warning/info)

**Detection Categories:**
- Insecure data storage (`NSUserDefaults`, keychain misuse)
- Weak cryptography (`MD5`, `SHA1`, `CCCrypt` with static keys)
- Insecure communication (hardcoded HTTP URLs, certificate pinning bypass)
- Sensitive API usage (debugging functions, private APIs)

Sources: [mobsf/StaticAnalyzer/views/ios/code_analysis.py](), [mobsf/StaticAnalyzer/views/sast_core/rules]()

### 4. Tracker Detection

Leverages shared `Trackers` class from [mobsf/MalwareAnalyzer/views/Trackers.py:27-281](). For iOS:

**Detection Method:**
1. Loads Exodus tracker signatures from `settings.SIGNATURE_DIR/exodus_trackers`
2. Compiles regex patterns for `code_signature` and `network_signature` at [mobsf/MalwareAnalyzer/views/Trackers.py:89-108]()
3. For iOS, analyzes:
   - Extracted class names from Mach-O binaries
   - Domains from URL extraction
   - Framework bundle identifiers

**Update Mechanism:**
- Fetches latest tracker DB from `settings.EXODUS_URL/api/trackers` at [mobsf/MalwareAnalyzer/views/Trackers.py:43-87]()
- Validates JSON structure before updating local DB
- Compares SHA256 to avoid redundant updates

**Output Format:**
```python
{
    'detected_trackers': int,
    'total_trackers': int,
    'trackers': [
        {'name': str, 'categories': str, 'url': str}
    ]
}
```

Sources: [mobsf/MalwareAnalyzer/views/Trackers.py:27-281](), [mobsf/StaticAnalyzer/models.py:130]()

### 5. Firebase Analysis

Checks for insecure Firebase configuration (implemented in shared module, see page 2.5).

Sources: [mobsf/StaticAnalyzer/views/common/firebase.py]()

### 6. Malware Domain Check

Validates extracted domains against maltrail database (see page 2.4).

Sources: [mobsf/MalwareAnalyzer/views/domain_check.py]()

## Data Model: `StaticAnalyzerIOS`

Results are persisted by `save_or_update()` at [mobsf/StaticAnalyzer/views/ios/db_interaction.py:148-220]() to the `StaticAnalyzerIOS` Django model defined at [mobsf/StaticAnalyzer/models.py:88-131](). The model uses JSON fields for structured data:

| Field | Type | Source Function | Description |
|-------|------|-----------------|-------------|
| `FILE_NAME` | CharField | app_dict | Original filename |
| `APP_NAME` | CharField | plist_analysis | `CFBundleDisplayName` or `CFBundleName` |
| `APP_TYPE` | CharField | binary_analysis | Binary type (ipa/dylib/a) |
| `MD5`, `SHA1`, `SHA256` | CharField | File hashing | Checksums |
| `SIZE` | CharField | File stat | File size in bytes |
| `BUNDLE_ID` | CharField | get_bundle_id() | iOS bundle identifier |
| `APP_VERSION` | CharField | plist_analysis | `CFBundleShortVersionString` |
| `BUILD` | CharField | plist_analysis | `CFBundleVersion` |
| `SDK_NAME` | CharField | plist_analysis | `DTSDKName` |
| `PLATFORM` | CharField | plist_analysis | `DTPlatformVersion` |
| `MIN_OS_VERSION` | CharField | plist_analysis | `MinimumOSVersion` |
| `BUNDLE_URL_TYPES` | JSONField | plist_analysis | `CFBundleURLTypes` array |
| `BUNDLE_SUPPORTED_PLATFORMS` | JSONField | plist_analysis | `CFBundleSupportedPlatforms` |
| `INFO_PLIST` | TextField | plist_analysis | XML dump of Info.plist |
| `PERMISSIONS` | JSONField | check_permissions() | Permission mapping dict |
| `ATS_ANALYSIS` | JSONField | check_transport_security() | `{ats_findings: [], ats_summary: {}}` |
| `BINARY_INFO` | JSONField | binary_analysis | Mach-O metadata |
| `BINARY_ANALYSIS` | JSONField | binary_analysis | Code security findings |
| `MACHO_ANALYSIS` | JSONField | checksec | `{pie, nx, stack_canary, arc, rpath, symbol}` |
| `DYLIB_ANALYSIS` | JSONField | binary_analysis | Dynamic libraries list |
| `FRAMEWORK_ANALYSIS` | JSONField | binary_analysis | Frameworks list |
| `CODE_ANALYSIS` | JSONField | ios_rules_check() | SAST findings dict |
| `IOS_API` | JSONField | code_analysis | Detected API usage |
| `FILE_ANALYSIS` | JSONField | file_analysis | Special files (certs, configs) |
| `URLS` | JSONField | extract_urls_n_email() | Extracted URLs with files |
| `DOMAINS` | JSONField | domain analysis | Domain metadata with geolocation |
| `EMAILS` | JSONField | extract_urls_n_email() | Extracted email addresses |
| `STRINGS` | JSONField | get_strings_from_ipa() | Extracted strings from binary |
| `LIBRARIES` | JSONField | binary_analysis | Linked libraries |
| `FILES` | JSONField | file enumeration | All files in IPA/ZIP |
| `FIREBASE_URLS` | JSONField | firebase_analysis() | Firebase URLs with severity |
| `APPSTORE_DETAILS` | JSONField | App Store API | Metadata from App Store |
| `SECRETS` | JSONField | get_plist_secrets() | Hardcoded secrets |
| `TRACKERS` | JSONField | Trackers.get_trackers() | `{detected_trackers, total_trackers, trackers: []}` |

**Retrieval:**
- `get_context_from_db_entry()` at [mobsf/StaticAnalyzer/views/ios/db_interaction.py:22-81]() converts model to template context
- Applies suppression filters via `process_suppression()` for `CODE_ANALYSIS` and `BINARY_ANALYSIS`
- Uses `python_dict()` and `python_list()` helpers to deserialize JSON fields

**Updates:**
- Concurrent scans use `StaticAnalyzerIOS.objects.filter(MD5=checksum).update(**values)` to avoid race conditions
- Also updates `RecentScansDB` with app name and version at [mobsf/StaticAnalyzer/views/ios/db_interaction.py:209-219]()

Sources: [mobsf/StaticAnalyzer/models.py:88-131](), [mobsf/StaticAnalyzer/views/ios/db_interaction.py:1-245]()

## AppSec Dashboard and Security Scoring

The `get_ios_dashboard()` function at [mobsf/StaticAnalyzer/views/common/appsec.py:272-361]() aggregates iOS findings for the AppSec Dashboard (page 2.7):

**Scoring Algorithm:**
Implemented in `common_fields()` at [mobsf/StaticAnalyzer/views/common/appsec.py:31-203](). The algorithm calculates:

```python
high_count = len(findings['high'])
warning_count = len(findings['warning'])
secure_count = len(findings['secure'])
total = high_count + warning_count + secure_count

if total > 0:
    score = int(100 - (((high * 1) + (warn * .5) - (sec * .2)) / total) * 100)
score = min(score, 100)  # Cap at 100
```

**iOS-Specific Finding Categories:**

1. **Transport Security** (lines 288-296):
   - Iterates `ats_analysis['ats_findings']`
   - Maps severity to dashboard categories
   - Includes ATS exceptions and cleartext domains

2. **Binary Analysis** (lines 298-309):
   - Extracts from `binary_analysis['findings']`
   - Converts `severity='good'` to `'secure'` category
   - Includes binary protection findings (PIE, NX, Stack Canary)

3. **Mach-O Analysis** (lines 310-358):
   - Evaluates `macho_analysis` dict for:
     - `nx['severity']` - NX bit configuration
     - `pie['severity']` - PIE flag status
     - `stack_canary['severity']` - Stack protection
     - `arc['severity']` - ARC compilation flag
     - `rpath['severity']` - Runtime search path
     - `symbol['severity']` - Symbol stripping
   - Only includes findings with severity in `{'high', 'warning'}`

4. **Common Findings** (via `common_fields()` at line 359):
   - Code analysis findings from SAST rules
   - Dangerous permissions (status='dangerous')
   - Certificate/key files (>0 detected)
   - Malicious domains (bad='yes')
   - OFAC sanctioned country communication
   - Firebase misconfigurations
   - Privacy trackers (severity based on count)
   - Hardcoded secrets (>1 detected)

**Output Structure:**
```python
{
    'high': [],          # Critical findings
    'warning': [],       # Important findings
    'info': [],          # Informational
    'secure': [],        # Positive security controls
    'hotspot': [],       # EFR_01 configurable severity
    'security_score': int,  # 0-100
    'total_trackers': int,
    'app_name': str,
    'version_name': str,
    'hash': str
}
```

**EFR_01 Configuration:**
When `settings.EFR_01 == '1'`, findings categorized as `hotspot` instead of default severity (affects trackers, secrets).

Sources: [mobsf/StaticAnalyzer/views/common/appsec.py:31-361]()

## Report Generation

Analysis results are rendered through Django templates with distinct views for binary vs source analysis:

**Template Routing:**
- IPA files → [mobsf/templates/static_analysis/ios_binary_analysis.html]()
- ZIP source → [mobsf/templates/static_analysis/ios_source_analysis.html]()
- PDF export → [mobsf/templates/pdf/ios_report.html]()

**Report Sections:**

| Section | Template Blocks | Key Data |
|---------|----------------|----------|
| App Info | `basic_info`, `bundle_info` | `app_name`, `bundle_id`, `app_version`, `min_os_version` |
| Binary Security | `binary_analysis`, `macho_analysis` | `checksec` results, binary protections |
| Plist Analysis | `plist_analysis` | `permissions`, `bundle_url_types` |
| ATS Configuration | `ats_analysis` | `inseccon['ats_findings']`, `ats_summary` |
| Code Analysis | `code_analysis` | SAST findings with file paths and line numbers |
| File Analysis | `file_analysis` | Special files (certs, configs, databases) |
| Network Analysis | `url_analysis`, `domain_analysis` | Extracted URLs, domains with geolocation |
| Trackers | `tracker_analysis` | `trackers['trackers']` array |
| Firebase | `firebase_analysis` | Firebase URLs with security findings |
| Libraries | `library_analysis` | `dylib_analysis`, `framework_analysis` |

**Context Assembly:**
The `get_context_from_analysis()` function at [mobsf/StaticAnalyzer/views/ios/db_interaction.py:84-146]() builds the template context by combining:
- `app_dict['infoplist']` from `plist_analysis()`
- `code_dict['code_anal']` from `ios_rules_check()`
- `bin_dict['bin_code_analysis']` from `binary_analysis()`
- `bin_dict['checksec']` for Mach-O security features

**Suppression Processing:**
Both `code_anal` and `bin_code_analysis` pass through `process_suppression()` at lines 92-96 before rendering to filter false positives based on `bundle_id`.

**PDF Generation:**
Uses wkhtmltopdf to convert HTML template to PDF. PDF-specific template includes:
- Condensed layout for print optimization
- Severity color coding (high=red, warning=orange, info=blue, secure=green)
- Summary statistics at header

Sources: [mobsf/StaticAnalyzer/views/ios/db_interaction.py:84-146](), [mobsf/templates/static_analysis/ios_binary_analysis.html](), [mobsf/templates/pdf/ios_report.html]()

## Integration with Other MobSF Components

The iOS Static Analysis component integrates with other MobSF systems:

1. **AppSec Dashboard** - Aggregates findings for a high-level security overview
2. **VirusTotal Integration** - Optional additional malware scanning
3. **App Store Intelligence** - Retrieves app metadata from the App Store
4. **PDF Report Generation** - Creates downloadable reports
5. **Dynamic Analysis** - Links to the dynamic analysis option when available

Sources: [mobsf/StaticAnalyzer/views/common/appsec.py:31-167](), [mobsf/templates/static_analysis/ios_binary_analysis.html:329-332]()

## iOS Analysis vs Android Analysis

While both iOS and Android analysis share similar goals, they differ in implementation due to platform differences:

| Feature | iOS Analysis | Android Analysis |
|---------|--------------|------------------|
| Binary Format | Mach-O (IPA, Dylib, A) | DEX/ODEX (APK, AAR, JAR) |
| Configuration Files | Info.plist, Entitlements | AndroidManifest.xml |
| Security Mechanisms | ATS, App Sandbox | Network Security Config, Permissions |
| Code Analysis | Objective-C, Swift | Java, Kotlin |
| Component Analysis | URL Schemes, Frameworks | Activities, Services, Receivers, Providers |

Sources: [mobsf/StaticAnalyzer/models.py:34-86](), [mobsf/StaticAnalyzer/models.py:88-131]()

---

# Page: IPA Processing

# IPA Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-compose_swarm.yml](docker/docker-compose_swarm.yml)
- [docker/nginx.conf](docker/nginx.conf)
- [mobsf/DynamicAnalyzer/tools/webproxy.py](mobsf/DynamicAnalyzer/tools/webproxy.py)
- [mobsf/DynamicAnalyzer/views/android/frida_server_download.py](mobsf/DynamicAnalyzer/views/android/frida_server_download.py)
- [mobsf/DynamicAnalyzer/views/common/shared.py](mobsf/DynamicAnalyzer/views/common/shared.py)
- [mobsf/StaticAnalyzer/views/android/apk.py](mobsf/StaticAnalyzer/views/android/apk.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/common/async_task.py](mobsf/StaticAnalyzer/views/common/async_task.py)
- [mobsf/StaticAnalyzer/views/common/firebase.py](mobsf/StaticAnalyzer/views/common/firebase.py)
- [mobsf/StaticAnalyzer/views/ios/icon_analysis.py](mobsf/StaticAnalyzer/views/ios/icon_analysis.py)
- [mobsf/StaticAnalyzer/views/ios/ipa.py](mobsf/StaticAnalyzer/views/ios/ipa.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)
- [mobsf/templates/general/tasks.html](mobsf/templates/general/tasks.html)

</details>



This page documents how MobSF processes iOS IPA files: extraction, icon retrieval, app name resolution, and how `ipa_analysis()` orchestrates all sub-tasks. For downstream analysis stages, see page 2.2.2 (Plist and Configuration Analysis) and page 2.2.3 (Binary Analysis).

## Overview

IPA processing begins in `mobsf/StaticAnalyzer/views/ios/static_analyzer.py` via `static_analyzer_ios()`, which validates the checksum, builds the initial `app_dict`, and dispatches to `ipa_analysis()` in `mobsf/StaticAnalyzer/views/ios/ipa.py`.

The IPA pipeline covers:

- Checksum validation and `app_dict` initialization
- IPA archive extraction (ZIP format) and Payload directory discovery
- Plist, file listing, and app store metadata collection
- Binary and library analysis
- String metadata and domain extraction
- Icon retrieval (CgBI PNG conversion)
- Firebase, tracker detection, and database persistence

Sources: [mobsf/StaticAnalyzer/views/ios/static_analyzer.py:37-101](), [mobsf/StaticAnalyzer/views/ios/ipa.py:72-270]()

## IPA File Structure

An IPA file is a ZIP archive with an Apple-mandated directory layout.

```
application.ipa  (ZIP archive)
├── Payload/
│   └── AppName.app/
│       ├── AppName              (main executable, named by CFBundleExecutable)
│       ├── Info.plist
│       ├── PkgInfo
│       ├── embedded.mobileprovision
│       ├── Assets.car
│       ├── Frameworks/
│       │   └── *.framework/
│       └── PlugIns/
│           └── *.appex/
├── iTunesArtwork
├── iTunesMetadata.plist
└── META-INF/
```

| Component | Description |
|-----------|-------------|
| `Payload/` | Root directory containing the `.app` bundle |
| `*.app/` | Application bundle directory |
| Main executable | Binary named by `CFBundleExecutable` in `Info.plist` |
| `Info.plist` | App metadata, permissions, ATS config |
| `Frameworks/` | Embedded frameworks and dynamic libraries |
| `embedded.mobileprovision` | Code signing provisioning profile |

## Entry Point and Dispatch

`static_analyzer_ios()` in `mobsf/StaticAnalyzer/views/ios/static_analyzer.py` is the Django view that handles all iOS scan types. For an IPA it:

1. Validates the MD5 checksum against `RecentScansDB`
2. Constructs `app_dict` with `app_dirp`, `app_dir`, `tools_dir`, and `icon_path`
3. Calls `ipa_analysis(request, app_dict, rescan, api)`

**Diagram: IPA Entry Point and Dispatch**

```mermaid
flowchart TD
    URLRouter["URL Router\n/static_analyzer_ios/<checksum>/"] --> static_analyzer_ios["static_analyzer_ios()\nstatic_analyzer.py"]
    static_analyzer_ios --> ValidateMD5["Validate MD5\nis_md5(checksum)"]
    ValidateMD5 --> LookupDB["RecentScansDB.objects.filter(MD5=checksum)"]
    LookupDB --> BuildAppDict["Build app_dict\n(app_dirp, app_dir, tools_dir)"]
    BuildAppDict --> RouteType{"file_type?"}
    RouteType -->|"ipa"| ipa_analysis["ipa_analysis()\nipa.py"]
    RouteType -->|"dylib"| dylib_analysis["dylib_analysis()\ndylib.py"]
    RouteType -->|"a"| a_analysis["a_analysis()\na.py"]
    RouteType -->|"zip/ios"| ios_analysis["ios_analysis()\nipa.py"]
```

Sources: [mobsf/StaticAnalyzer/views/ios/static_analyzer.py:37-101]()

## `ipa_analysis()` — DB Check and Task Dispatch

`ipa_analysis()` in `mobsf/StaticAnalyzer/views/ios/ipa.py` performs the following:

1. Calls `initialize_app_dic(app_dic, 'ipa')` to set `app_file`, `app_path`, and `checksum`
2. Queries `StaticAnalyzerIOS.objects.filter(MD5=checksum)` — if a result exists and `rescan` is false, returns the cached context
3. If `ASYNC_ANALYSIS` is enabled, dispatches to `async_analysis()` with `ipa_analysis_task` as the callable
4. Otherwise calls `ipa_analysis_task(checksum, app_dic, rescan)` synchronously

**Diagram: `ipa_analysis()` Control Flow**

```mermaid
flowchart TD
    ipa_analysis["ipa_analysis()"] --> initialize_app_dic["initialize_app_dic(app_dic, 'ipa')"]
    initialize_app_dic --> DBCheck["StaticAnalyzerIOS.objects.filter(MD5=checksum)"]
    DBCheck -->|"exists and not rescan"| get_context_from_db_entry["get_context_from_db_entry(ipa_db)"]
    DBCheck -->|"new scan or rescan"| PermCheck["has_permission(Permissions.SCAN)"]
    PermCheck -->|"ASYNC_ANALYSIS=True"| async_analysis["async_analysis()\nasync_task.py"]
    PermCheck -->|"synchronous"| ipa_analysis_task["ipa_analysis_task()"]
    get_context_from_db_entry --> generate_dynamic_context["generate_dynamic_context()"]
    ipa_analysis_task --> generate_dynamic_context
    async_analysis --> RedirectTasks["/tasks"]
```

Sources: [mobsf/StaticAnalyzer/views/ios/ipa.py:250-270](), [mobsf/StaticAnalyzer/views/ios/ipa.py:72-77]()

## IPA Extraction — `extract_and_check_ipa()`

`extract_and_check_ipa()` unpacks the IPA (which is a ZIP) and locates the `Payload/` directory:

1. Calls `unzip(checksum, app_dic['app_path'], app_dic['app_dir'])` from `shared_func.py`
2. Iterates `app_dic['app_dirp'].glob('**/*')` searching for a path containing `payload` (case-insensitive)
3. Stores the found directory as `app_dic['bin_dir']` with a trailing slash
4. Returns `False` if no Payload directory is found (malformed IPA)

If the function returns `False`, the scan is aborted with the message: `IPA is malformed! MobSF cannot find Payload directory`.

Sources: [mobsf/StaticAnalyzer/views/ios/ipa.py:86-105]()

## `ipa_analysis_task()` — Full Orchestration

`ipa_analysis_task()` is the core function that sequences all sub-analysis steps. It can run synchronously or as a Django Q async task (when `queue=True`).

**Diagram: `ipa_analysis_task()` Orchestration Sequence**

```mermaid
flowchart TD
    start["ipa_analysis_task(checksum, app_dic, rescan, queue=False)"] --> mark_started["mark_task_started(checksum)\n[if queue=True]"]
    mark_started --> size_hashes["get_size_and_hashes(app_dic)\nfile_size + hash_gen"]
    size_hashes --> extract["extract_and_check_ipa(checksum, app_dic)\nunzip + Payload discovery"]
    extract -->|"Payload not found"| abort["mark_task_completed('Failed')\nor return error"]
    extract -->|"OK"| common["common_analysis('ipa', app_dic, checksum)\nfile listing + plist + appstore + secrets"]
    common --> bin_analysis["binary_analysis(checksum, bin_dir, tools_dir, ...)\nbinary_analysis.py"]
    bin_analysis --> lib_analysis["library_analysis(checksum, bin_dir, 'macho')\nlib_analysis.py"]
    lib_analysis --> strings_meta["get_strings_metadata(app_dic, bin_dict, all_files, macho_strings)\nstrings.py"]
    strings_meta --> domain_check["MalwareDomainCheck().scan(checksum, urls_list)"]
    domain_check --> icon["get_icon_from_ipa(app_dic)\nicon_analysis.py"]
    icon --> firebase_trackers["common_firebase_and_trackers(code_dict, app_dic, checksum)"]
    firebase_trackers --> save["save_get_ctx(app_dic, code_dict, bin_dict, rescan)\ndb_interaction.py"]
    save --> mark_done["mark_task_completed(checksum, subject, 'Success')\n[if queue=True]"]
```

Sources: [mobsf/StaticAnalyzer/views/ios/ipa.py:167-235]()

### `common_analysis()` Sub-steps

`common_analysis('ipa', app_dic, checksum)` runs shared setup for both IPA and ZIP source analysis:

| Step | Function | Output stored in |
|------|----------|-----------------|
| File listing | `ios_list_files(checksum, bin_dir, 'ipa')` | `app_dic['all_files']` |
| Plist analysis | `plist_analysis(checksum, bin_dir, 'ipa')` | `app_dic['infoplist']` |
| App Store lookup | `app_search(checksum, infoplist.get('id'))` | `app_dic['appstore']` |
| Plist secret scan | `get_plist_secrets(checksum, bin_dir)` | `app_dic['secrets']` |

For IPA scans, `location` is set to `app_dic['bin_dir']` (the `Payload/` path). For ZIP source scans, `app_dic['app_dir']` is used instead.

Sources: [mobsf/StaticAnalyzer/views/ios/ipa.py:108-143]()

## Icon Retrieval — `get_icon_from_ipa()`

`get_icon_from_ipa()` in `mobsf/StaticAnalyzer/views/ios/icon_analysis.py` extracts and converts the app icon:

1. Reads `infoplist.get('bin')` to get the binary/bundle name
2. Constructs the `.app` directory path: `bin_dir/<binary>.app`
3. Uses `glob.glob(bin_path + '/AppIcon*png')` to find candidate icon files
4. Converts the CgBI-optimized PNG (Apple's proprietary PNG format) to standard PNG

### CgBI PNG Conversion

iOS optimizes PNG files at compile time into the CgBI format. MobSF converts them back using platform-specific tools:

| Platform | Tool | Method |
|----------|------|--------|
| macOS | `xcrun pngcrush -revert-iphone-optimizations` | Subprocess |
| Linux x86_64 | `CgbiPngFix_amd64` (bundled) | Subprocess |
| Linux aarch64 | `CgbiPngFix_arm64` (bundled) | Subprocess |
| Windows | `CgbiPngFix.exe` (bundled) | Subprocess |

If the PNG is already in standard format (not CgBI), the conversion fails gracefully and the file is copied as-is using `shutil.copy2()`. The output icon is saved to `settings.DWD_DIR/<md5>-icon.png` and the path is stored in `app_dict['icon_path']`.

Sources: [mobsf/StaticAnalyzer/views/ios/icon_analysis.py:22-82]()

## App Name Resolution — `get_scan_subject()`

`get_scan_subject()` constructs a human-readable label for the scan from two sources:

| Source | Key | Example |
|--------|-----|---------|
| Binary path | `bin_dict['bin_path'].name` | `MyApp` |
| Bundle ID from plist | `app_dic['infoplist'].get('id')` | `com.example.myapp` |

The resulting subject format is `AppName (com.example.myapp)`, falling back to whichever is available. This subject is stored in the `EnqueuedTask` record when running async.

Sources: [mobsf/StaticAnalyzer/views/ios/ipa.py:146-164]()

## IPA Extraction Process Summary

**Diagram: IPA Extraction and Payload Discovery**

```mermaid
flowchart TD
    IPA["<checksum>.ipa\n(on disk)"] --> unzip["unzip(checksum, app_path, app_dir)\nshared_func.py"]
    unzip --> ExtractedDir["uploads/<checksum>/\n(extracted contents)"]
    ExtractedDir --> GlobPayload["app_dirp.glob('**/*')\ncase-insensitive 'payload' match"]
    GlobPayload -->|"found"| bin_dir["app_dic['bin_dir']\n= Payload/<AppName>.app/"]
    GlobPayload -->|"not found"| Malformed["Return False\n-> abort scan"]
    bin_dir --> plist_analysis["plist_analysis(checksum, bin_dir, 'ipa')"]
    bin_dir --> binary_analysis["binary_analysis(checksum, bin_dir, ...)"]
    bin_dir --> get_icon_from_ipa["get_icon_from_ipa(app_dic)"]
```

Sources: [mobsf/StaticAnalyzer/views/ios/ipa.py:86-105](), [mobsf/StaticAnalyzer/views/ios/ipa.py:167-235]()

## Plist Analysis

### Info.plist Analysis

The `plist_analysis` function examines the app's Info.plist file to extract crucial metadata and security-relevant configurations.

```mermaid
flowchart TD
    FindPlist["Locate Info.plist"] --> LoadPlist["Parse Plist File"]
    LoadPlist --> ExtractMetadata["Extract App Metadata"]
    LoadPlist --> ExtractPermissions["Extract Permission Declarations"]
    LoadPlist --> CheckATS["Analyze App Transport Security"]
    ExtractMetadata --> GetBundleID["Extract Bundle ID"]
    ExtractMetadata --> GetVersion["Extract App Version"]
    ExtractMetadata --> GetURLSchemes["Extract URL Schemes"]
    ExtractMetadata --> GetPlatformInfo["Extract Platform Info"]
    CheckATS --> IdentifyInsecureConfig["Identify Insecure Configurations"]
```

The plist analysis extracts the following information:

- App name and bundle identifier
- App version and build number
- Minimum iOS version required
- Supported platforms and SDK version
- Declared permissions
- URL schemes for deep linking
- App Transport Security (ATS) configuration

Sources:
- [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:40-260]()

### Permission Analysis

The plist analysis identifies permission declarations and evaluates their potential privacy implications:

| Permission Type | Purpose |
|-----------------|---------|
| Camera | Access to device camera |
| Microphone | Access to device microphone |
| Location | Access to device location |
| Contacts | Access to user contacts |
| Calendar | Access to user calendar |
| Photos | Access to photo library |
| Bluetooth | Access to Bluetooth functionality |
| Health | Access to health data |
| HomeKit | Access to HomeKit data |
| Media Library | Access to media library |
| Motion | Access to motion and fitness data |
| Speech Recognition | Use of speech recognition |
| NFC | Access to NFC capabilities |

Sources:
- [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:110-138]()

### App Transport Security Analysis

The plist analysis examines the App Transport Security configurations to identify potentially insecure network settings:

- Detection of `NSAllowsArbitraryLoads` (disables ATS)
- Detection of domain-specific exceptions
- Identification of insecure connection settings
- Analysis of TLS version requirements

Sources:
- [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:196-234]()

## Secret Detection

MobSF searches for hardcoded secrets in various files, including plists:

```mermaid
flowchart LR
    ScanPlistFiles["Scan Plist Files"] --> PatternMatching["Apply Secret Pattern Matching"]
    PatternMatching --> ExtractSecrets["Extract Potential Secrets"]
    ExtractSecrets --> ClassifyFindings["Classify Secret Findings"]
```

The `get_plist_secrets` function searches for API keys, authentication tokens, and other sensitive information in the application's plist files.

Sources:
- [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:237-260]()

## Binary Analysis

### Mach-O Analysis

MobSF analyzes the iOS application binary (Mach-O format) to identify security features and potential weaknesses:

- Extraction of strings from the binary
- Identification of security features (ASLR, stack canaries, etc.)
- Analysis of dynamic library dependencies
- Identification of potentially insecure API calls

### Certificate Analysis

The framework examines the code signing certificates to:

- Verify the app is properly signed
- Extract certificate details (issuer, expiration, etc.)
- Identify potential issues with certificate validity or configuration

### Analysis of Embedded Frameworks

MobSF analyzes the frameworks and dynamic libraries embedded in the IPA:

```mermaid
flowchart TD
    LocateFrameworks["Locate Frameworks"] --> AnalyzeDylibs["Analyze Dynamic Libraries"]
    LocateFrameworks --> AnalyzeFrameworks["Analyze Frameworks"]
    AnalyzeDylibs --> IdentifyUnsafeApis["Identify Unsafe APIs"]
    AnalyzeFrameworks --> DetermineVersions["Determine Framework Versions"]
    AnalyzeFrameworks --> CheckVulnerabilities["Check for Known Vulnerabilities"]
```

This analysis helps identify outdated or vulnerable frameworks and libraries that could introduce security risks.

## Tracker Detection

MobSF integrates with the Exodus Privacy database to identify tracking libraries in iOS applications:

```mermaid
flowchart LR
    ExtractDomains["Extract Domains from Code"] --> TrackerDetection["Tracker Detection"]
    TrackerDetection --> CompareWithDatabase["Compare with Exodus Database"]
    CompareWithDatabase --> ClassifyTrackers["Classify Trackers by Category"]
    ClassifyTrackers --> ReportFindings["Report Privacy Findings"]
```

The tracker detection functionality:
1. Extracts domain names from the application code
2. Matches domains with known tracker domains in the Exodus database
3. Classifies trackers by category (analytics, advertising, etc.)
4. Reports privacy implications based on the identified trackers

Sources:
- [mobsf/MalwareAnalyzer/views/Trackers.py:1-281]()

## Database Storage and Report Generation

After completing the analysis, MobSF stores the results in the database for future reference and generates a comprehensive report:

```mermaid
flowchart LR
    Results["Analysis Results"] --> DatabaseStorage["Database Storage"]
    DatabaseStorage --> CheckRescan["Check for Rescan"]
    CheckRescan -->|New Scan| SaveData["Save Data"]
    CheckRescan -->|Rescan| UpdateData["Update Data"]
    SaveData --> GenerateContext["Generate Report Context"]
    UpdateData --> GenerateContext
    GenerateContext --> RenderTemplate["Render Report Template"]
```

The report includes:
- App metadata
- Security findings categorized by severity
- Permissions and privacy implications
- Security configuration issues
- Insecure code patterns
- Certificate information
- Identified trackers

Sources:
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py:22-244]()

## Integration with Other Analysis Components

IPA analysis is integrated with other MobSF components:

- Malware Analysis: Checks for malicious domains
- Virus Total (if enabled): Provides additional threat intelligence
- Dynamic Analysis: Links to dynamic analysis capabilities for iOS apps

## Conclusion

MobSF's IPA analysis provides comprehensive security assessment of iOS applications by examining multiple components and configurations. The findings help developers and security professionals identify and address security issues in iOS applications before deployment.

---

# Page: Plist and Configuration Analysis

# Plist and Configuration Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSES/backsmali.txt](LICENSES/backsmali.txt)
- [mobsf/MalwareAnalyzer/views/Trackers.py](mobsf/MalwareAnalyzer/views/Trackers.py)
- [mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar](mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar)
- [mobsf/StaticAnalyzer/views/android/converter.py](mobsf/StaticAnalyzer/views/android/converter.py)
- [mobsf/StaticAnalyzer/views/ios/plist_analysis.py](mobsf/StaticAnalyzer/views/ios/plist_analysis.py)

</details>



## Purpose and Scope

This page documents the iOS property list (plist) analysis subsystem within MobSF's static analysis engine. The plist analyzer extracts and validates application metadata, permissions, security configurations, and potential secrets from `Info.plist` and related configuration files. This analysis phase identifies the bundle identifier, version information, App Transport Security (ATS) settings, and permission declarations that govern iOS application behavior.

For information about the broader IPA extraction process that precedes plist analysis, see [2.2.1](#2.2.1). For binary security analysis of Mach-O executables, see [2.2.3](#2.2.3).

---

## Analysis Workflow Overview

The plist analysis subsystem processes iOS applications in both IPA (binary) and ZIP (source code) formats. The primary entry point is the `plist_analysis()` function, which orchestrates file discovery, parsing, permission checks, and security configuration validation.

```mermaid
flowchart TD
    Start["plist_analysis(checksum, src, scan_type)"]
    Start --> FileDiscovery{"scan_type"}
    
    FileDiscovery -->|"'zip'"| SourceScan["Walk source directory<br/>Find all .plist files<br/>Identify Info.plist"]
    FileDiscovery -->|"'ipa'"| BinaryScan["Locate .app directory<br/>Direct path to Info.plist"]
    
    SourceScan --> LoadPlist["load(fp) - plistlib<br/>Parse Info.plist"]
    BinaryScan --> LoadPlist
    
    LoadPlist --> ExtractMeta["Extract Metadata<br/>CFBundleDisplayName<br/>CFBundleExecutable<br/>CFBundleVersion"]
    
    ExtractMeta --> BundleID["get_bundle_id(plist_obj, src)<br/>Resolve Bundle Identifier"]
    
    BundleID --> IteratePlists["Iterate all .plist files"]
    
    IteratePlists --> PermCheck["check_permissions(plist_obj)<br/>Analyze iOS Permissions"]
    IteratePlists --> ATSCheck["check_transport_security(plist_obj)<br/>ATS Configuration Analysis"]
    
    PermCheck --> Aggregate["Aggregate Results"]
    ATSCheck --> Aggregate
    
    Aggregate --> Summary["get_summary(ats)<br/>Summarize by Severity"]
    
    Summary --> Return["Return plist_info dict<br/>bin_name, id, permissions<br/>inseccon, bundle_url_types"]
    
    style LoadPlist fill:#f9f9f9
    style BundleID fill:#f9f9f9
    style PermCheck fill:#f9f9f9
    style ATSCheck fill:#f9f9f9
```

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:109-218]()

---

## File Discovery and Loading

The plist analyzer employs different discovery strategies based on the scan type:

### ZIP (Source Code) Analysis

For iOS source code analysis, the system recursively walks the source directory to locate all `.plist` files while excluding specific paths:

| Excluded Path | Reason |
|--------------|--------|
| `__MACOSX` | macOS metadata directory |
| `Pods` | CocoaPods dependency directory |

The analyzer prioritizes files named `Info.plist` or matching the pattern `*-Info.plist`, skipping `GoogleService-Info.plist` as it requires separate Firebase-specific analysis.

### IPA (Binary) Analysis

For compiled IPA files, the analyzer directly accesses the Info.plist within the `.app` bundle structure:

```
Payload/
└── ApplicationName.app/
    └── Info.plist
```

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:135-160]()

---

## Bundle Identifier Resolution

Bundle identifier resolution employs a multi-source strategy to handle dynamic bundle IDs and Xcode build configurations. The `get_bundle_id()` function examines three sources in priority order:

```mermaid
flowchart TB
    Start["get_bundle_id(pobj, src)"]
    Start --> Source1["Source 1: Info.plist<br/>CFBundleIdentifier"]
    
    Source1 --> Check1{"Contains $( or ${ ?"}
    Check1 -->|No| Add1["Add to possible_ids set"]
    Check1 -->|Yes| Source2
    
    Add1 --> Source2["Source 2: Entitlements<br/>*.entitlements files"]
    
    Source2 --> Rglob1["path.rglob('*.entitlements')"]
    Rglob1 --> ParseEnt["Parse plist<br/>Extract application-groups"]
    ParseEnt --> Transform["Transform:<br/>'.group' → ''<br/>'group.' → ''"]
    Transform --> Add2["Add to possible_ids"]
    
    Add2 --> Source3["Source 3: Xcode Project<br/>*.pbxproj files"]
    
    Source3 --> Rglob2["path.rglob('*.pbxproj')"]
    Rglob2 --> ParseProj["OpenStepDecoder.ParseFromString<br/>Find PRODUCT_BUNDLE_IDENTIFIER"]
    ParseProj --> FilterVar["Filter template variables<br/>$( and ${"]
    FilterVar --> Add3["Add to possible_ids"]
    
    Add3 --> Dedupe["Filter None values"]
    Dedupe --> Select["min(possible_ids, key=len)<br/>Return shortest ID"]
    
    Select --> Return["Return Bundle Identifier"]
    
    style ParseEnt fill:#f9f9f9
    style ParseProj fill:#f9f9f9
    style Select fill:#f9f9f9
```

### Template Variable Handling

The function explicitly filters Xcode template variables to avoid returning unresolved identifiers:

| Pattern | Example | Filtered |
|---------|---------|----------|
| `$(VAR)` | `$(PRODUCT_BUNDLE_IDENTIFIER)` | Yes |
| `${VAR}` | `${BUNDLE_ID}` | Yes |
| Static value | `com.example.app` | No |

The "shortest bundle ID" heuristic assumes that the most specific (shortest) identifier is the actual app bundle ID, filtering out longer variants that may include additional suffixes for extensions or test targets.

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:40-93]()

---

## Metadata Extraction

The analyzer extracts essential application metadata from the Info.plist dictionary structure:

```mermaid
graph LR
    Plist["plist_obj dictionary"]
    
    Plist --> Name["CFBundleDisplayName<br/>or CFBundleName<br/>→ bin_name"]
    Plist --> Exec["CFBundleExecutable<br/>→ bin"]
    Plist --> Version["CFBundleVersion<br/>→ build"]
    Plist --> ShortVer["CFBundleShortVersionString<br/>→ bundle_version_name"]
    Plist --> SDK["DTSDKName<br/>→ sdk"]
    Plist --> Platform["DTPlatformVersion<br/>→ pltfm"]
    Plist --> MinOS["MinimumOSVersion<br/>→ min"]
    Plist --> URLTypes["CFBundleURLTypes<br/>→ bundle_url_types"]
    Plist --> SupportPlat["CFBundleSupportedPlatforms<br/>→ bundle_supported_platforms"]
    
    style Name fill:#f9f9f9
    style Exec fill:#f9f9f9
    style Version fill:#f9f9f9
```

### Fallback Logic for App Name

The system implements fallback logic to ensure an application name is always available:

1. `CFBundleDisplayName` (user-facing display name)
2. `CFBundleName` (technical bundle name)
3. For IPA files: Extract from `.app` directory name

This ensures that even minimal or malformed plists produce usable metadata.

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:177-197]()

---

## Permission Analysis

The plist analyzer delegates permission analysis to the `check_permissions()` function, which maps iOS usage description keys to their security implications. The system aggregates permission declarations across all plist files in the application bundle:

### Permission Dictionary Structure

Each analyzed plist contributes to a consolidated permission dictionary:

```python
{
    'permissions': {
        'NSCameraUsageDescription': {
            'status': 'dangerous',
            'info': 'Camera access',
            'description': 'Allows the app to access the device camera',
            'reason': 'User-provided reason string'
        },
        'NSLocationWhenInUseUsageDescription': {
            'status': 'dangerous',
            'info': 'Location when in use',
            'description': 'Allows location access while app is in use',
            'reason': 'User-provided reason string'
        }
        // ... additional permissions
    }
}
```

The `status` field categorizes permissions as:
- `dangerous`: Sensitive data or capabilities
- `normal`: Standard, low-risk permissions

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:198-206](), [mobsf/StaticAnalyzer/views/ios/kb/permission_analysis.py]()

---

## App Transport Security (ATS) Analysis

App Transport Security analysis examines network security configurations declared in Info.plist. The `check_transport_security()` function evaluates ATS settings and identifies insecure configurations:

```mermaid
flowchart TD
    Start["check_transport_security(plist_obj)"]
    Start --> Extract["Extract NSAppTransportSecurity"]
    
    Extract --> CheckGlobal{"NSAllowsArbitraryLoads<br/>exists?"}
    CheckGlobal -->|Yes| GlobalInsecure["Finding: HIGH<br/>Arbitrary loads allowed globally"]
    
    CheckGlobal -->|No| CheckExceptions["Check NSExceptionDomains"]
    GlobalInsecure --> CheckExceptions
    
    CheckExceptions --> IterDomains["Iterate domains"]
    
    IterDomains --> DomainChecks{"Per-domain settings"}
    
    DomainChecks --> InsecureHTTP["NSExceptionAllowsInsecureHTTPLoads<br/>→ WARNING"]
    DomainChecks --> MinTLS["NSExceptionMinimumTLSVersion<br/>→ INFO"]
    DomainChecks --> ForwardSecrecy["NSExceptionRequiresForwardSecrecy<br/>→ WARNING if false"]
    
    InsecureHTTP --> Findings["ats_findings list"]
    MinTLS --> Findings
    ForwardSecrecy --> Findings
    
    Findings --> Summary["get_summary(ats)<br/>Count by severity:<br/>HIGH, WARNING, INFO, SECURE"]
    
    Summary --> Return["inseccon dict:<br/>ats_findings<br/>ats_summary"]
    
    style Extract fill:#f9f9f9
    style Summary fill:#f9f9f9
```

### ATS Finding Severity Levels

| Severity | Condition | Security Impact |
|----------|-----------|-----------------|
| `HIGH` | `NSAllowsArbitraryLoads: true` | Disables ATS globally, allows cleartext HTTP |
| `WARNING` | Domain-specific insecure HTTP | Allows HTTP for specific domains |
| `WARNING` | `NSExceptionRequiresForwardSecrecy: false` | Weakens cipher suite requirements |
| `INFO` | Minimum TLS version specified | Informational configuration detail |
| `SECURE` | Proper ATS configuration | No security issues detected |

The summary aggregator counts findings by severity to provide dashboard metrics:

```python
{
    'ats_findings': [
        {
            'severity': 'high',
            'issue': 'Arbitrary Loads Allowed',
            'description': '...',
            'affected': ['example.com']
        }
    ],
    'ats_summary': {
        'high': 1,
        'warning': 0,
        'info': 0,
        'secure': 0
    }
}
```

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:199-212](), [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:220-234](), [mobsf/StaticAnalyzer/views/ios/app_transport_security.py]()

---

## Hardcoded Secret Detection

The `get_plist_secrets()` function scans all plist files in the application directory for potential hardcoded secrets. This analysis complements code-based secret detection by examining configuration files:

```mermaid
flowchart LR
    Start["get_plist_secrets(checksum, app_dir)"]
    
    Start --> Rglob["Path(app_dir).rglob('*.plist')"]
    
    Rglob --> ReadXML["Read as UTF-8 text<br/>xml_string = i.read_text()"]
    
    ReadXML --> ParseLines["Split into lines<br/>xml_list = xml_string.split('\\n')"]
    
    ParseLines --> IterLines["Iterate lines with index"]
    
    IterLines --> FindKey{"Line contains <key>?"}
    
    FindKey -->|Yes| RemoveTags["_remove_tags(line)<br/>Extract key name"]
    
    RemoveTags --> CheckSecret{"is_secret_key(key)?"}
    
    CheckSecret -->|Yes| NextLine["Get next line (index + 1)<br/>Extract value"]
    CheckSecret -->|No| IterLines
    
    NextLine --> ValidateValue{"value exists AND<br/>no spaces in value?"}
    
    ValidateValue -->|Yes| AddResult["Add 'key : value'<br/>to result_list set"]
    ValidateValue -->|No| IterLines
    
    AddResult --> IterLines
    
    IterLines --> Return["Return list(result_list)"]
    
    style RemoveTags fill:#f9f9f9
    style CheckSecret fill:#f9f9f9
```

### Secret Detection Logic

The analyzer uses the `is_secret_key()` function (imported from `shared_func`) to identify suspicious key names. Common patterns include:

- API keys: `api_key`, `apiKey`, `API_KEY`
- Tokens: `auth_token`, `access_token`, `token`
- Secrets: `secret`, `password`, `passwd`
- Credentials: `client_secret`, `app_secret`

### XML Tag Removal

The `_remove_tags()` helper function strips XML markup to extract plain text:

```python
def _remove_tags(data):
    """Remove tags from input."""
    return sub('<[^<]+>', '', data).strip()
```

This converts:
```xml
<key>api_key</key>
<string>AIzaSyABC123DEF456</string>
```

To:
```
api_key : AIzaSyABC123DEF456
```

### Validation Rules

To reduce false positives, the function applies validation:

1. **No spaces in value**: Filters out descriptive text
2. **Next line exists**: Prevents index errors
3. **Set deduplication**: Uses `set()` to eliminate duplicate findings

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:237-261](), [mobsf/StaticAnalyzer/views/common/shared_func.py]()

---

## Binary Plist Conversion

iOS applications may contain binary-encoded plist files that require conversion before text-based analysis. The `convert_bin_xml()` function handles this transformation:

```mermaid
graph LR
    BinFile["Binary .plist file"]
    BinFile --> Load["plistlib.load(fp)<br/>Parse binary format"]
    Load --> Serialize["plistlib.dumps(plist_obj, fmt=FMT_XML)<br/>Serialize to XML"]
    Serialize --> Write["Path.write_bytes(data)<br/>Overwrite with XML"]
    Write --> Result["Readable XML .plist"]
    
    style Load fill:#f9f9f9
    style Serialize fill:#f9f9f9
```

The conversion is idempotent—XML plists remain unchanged, while binary plists are converted in-place. This ensures all subsequent analysis operates on human-readable XML format.

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:96-107]()

---

## Data Structure and Database Persistence

The plist analyzer returns a comprehensive dictionary structure that integrates with the database layer:

### plist_info Dictionary Structure

```python
{
    'bin_name': str,                    # CFBundleDisplayName or CFBundleName
    'bin': str,                         # CFBundleExecutable
    'id': str,                          # Resolved bundle identifier
    'version': str,                     # (Unused in current implementation)
    'build': str,                       # CFBundleVersion
    'sdk': str,                         # DTSDKName
    'pltfm': str,                       # DTPlatformVersion
    'min': str,                         # MinimumOSVersion
    'plist_xml': str,                   # Full Info.plist as XML string
    'permissions': dict,                # Permission analysis results
    'inseccon': {                       # Insecure connection findings
        'ats_findings': list,
        'ats_summary': dict
    },
    'bundle_name': str,                 # CFBundleName
    'build_version_name': str,          # (Unused)
    'bundle_url_types': list,           # CFBundleURLTypes
    'bundle_supported_platforms': list, # CFBundleSupportedPlatforms
    'bundle_version_name': str          # CFBundleShortVersionString
}
```

### Database Mapping

The database interaction layer maps plist data to the `StaticAnalyzerIOS` model:

| plist_info Key | Database Field | Type |
|----------------|----------------|------|
| `bin_name` | `APP_NAME` | CharField |
| `id` | `BUNDLE_ID` | CharField |
| `build` | `BUILD` | CharField |
| `bundle_version_name` | `APP_VERSION` | CharField |
| `sdk` | `SDK_NAME` | CharField |
| `pltfm` | `PLATFORM` | CharField |
| `min` | `MIN_OS_VERSION` | CharField |
| `plist_xml` | `INFO_PLIST` | TextField |
| `permissions` | `PERMISSIONS` | TextField (JSON) |
| `inseccon` | `ATS_ANALYSIS` | TextField (JSON) |
| `bundle_url_types` | `BUNDLE_URL_TYPES` | TextField (JSON) |
| `bundle_supported_platforms` | `BUNDLE_SUPPORTED_PLATFORMS` | TextField (JSON) |

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:115-132](), [mobsf/StaticAnalyzer/views/ios/db_interaction.py:148-195]()

---

## Integration with Analysis Pipeline

The plist analysis subsystem integrates with the broader iOS static analysis workflow:

```mermaid
flowchart TB
    IPA["IPA/ZIP Upload"]
    IPA --> Extract["IPA Extraction<br/>See 2.2.1"]
    
    Extract --> PlistAnalysis["plist_analysis(checksum, src, scan_type)"]
    
    PlistAnalysis --> BundleID["Bundle ID Resolution<br/>get_bundle_id()"]
    PlistAnalysis --> Permissions["Permission Analysis<br/>check_permissions()"]
    PlistAnalysis --> ATS["ATS Analysis<br/>check_transport_security()"]
    
    BundleID --> Context["get_context_from_analysis()"]
    Permissions --> Context
    ATS --> Context
    
    Context --> Suppression["Suppression Filtering<br/>process_suppression(bundle_id)"]
    
    Suppression --> DB["save_or_update()<br/>StaticAnalyzerIOS model"]
    
    DB --> Dashboard["AppSec Dashboard<br/>get_ios_dashboard()"]
    DB --> Report["Report Generation<br/>HTML/PDF/JSON"]
    
    PlistSecrets["get_plist_secrets(checksum, app_dir)"]
    PlistSecrets --> SecretsList["Secrets List"]
    SecretsList --> Context
    
    style PlistAnalysis fill:#f9f9f9
    style Context fill:#f9f9f9
    style DB fill:#f9f9f9
```

### Concurrent Analysis Components

Plist analysis executes alongside other iOS analysis modules:

1. **Binary Analysis** (see [2.2.3](#2.2.3)): Mach-O binary security checks
2. **Code Analysis**: SAST rule application on source/decompiled code
3. **File Analysis**: Special file detection (certificates, databases)
4. **Network Analysis**: URL and domain extraction

The bundle identifier resolved during plist analysis serves as the suppression key for filtering false positives across all analysis modules.

**Sources:** [mobsf/StaticAnalyzer/views/ios/db_interaction.py:84-146](), [mobsf/StaticAnalyzer/views/common/appsec.py:272-361]()

---

## Error Handling and Logging

The plist analysis subsystem implements comprehensive error handling with status tracking:

### Scan Status Updates

Key operations log progress messages via `append_scan_status()`:

```python
append_scan_status(checksum, 'iOS Info.plist Analysis Started')
append_scan_status(checksum, 'Finding Info.plist in iOS Source')
append_scan_status(checksum, 'Checking Permissions')
append_scan_status(checksum, 'Searching for secrets in plist files')
```

### Exception Handling Strategy

| Exception Type | Handler Location | Behavior |
|----------------|------------------|----------|
| `plist_analysis()` general | Line 214-217 | Log exception, append to scan status with repr |
| Bundle ID parsing | Line 67, 87 | Log warning, continue with empty string |
| Binary XML conversion | Line 105 | Log warning, skip conversion |

### Fallback Behavior

When Info.plist is missing or invalid:

1. Log warning: `Cannot find Info.plist file. Skipping Plist Analysis.`
2. Return empty `plist_info` dictionary with default values
3. Allow analysis pipeline to continue with minimal metadata

This defensive approach ensures that malformed applications don't block the entire static analysis workflow.

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:214-218](), [mobsf/MobSF/utils.py]()

---

# Page: Binary Analysis

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSES/backsmali.txt](LICENSES/backsmali.txt)
- [mobsf/DynamicAnalyzer/views/common/device.py](mobsf/DynamicAnalyzer/views/common/device.py)
- [mobsf/DynamicAnalyzer/views/common/frida/views.py](mobsf/DynamicAnalyzer/views/common/frida/views.py)
- [mobsf/MalwareAnalyzer/views/Trackers.py](mobsf/MalwareAnalyzer/views/Trackers.py)
- [mobsf/StaticAnalyzer/forms.py](mobsf/StaticAnalyzer/forms.py)
- [mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar](mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar)
- [mobsf/StaticAnalyzer/views/android/converter.py](mobsf/StaticAnalyzer/views/android/converter.py)
- [mobsf/StaticAnalyzer/views/android/views/view_source.py](mobsf/StaticAnalyzer/views/android/views/view_source.py)
- [mobsf/StaticAnalyzer/views/android/xapk.py](mobsf/StaticAnalyzer/views/android/xapk.py)
- [mobsf/StaticAnalyzer/views/ios/binary_analysis.py](mobsf/StaticAnalyzer/views/ios/binary_analysis.py)
- [mobsf/StaticAnalyzer/views/ios/plist_analysis.py](mobsf/StaticAnalyzer/views/ios/plist_analysis.py)
- [mobsf/StaticAnalyzer/views/ios/views/view_source.py](mobsf/StaticAnalyzer/views/ios/views/view_source.py)

</details>



## Purpose and Scope

This document describes the iOS binary analysis subsystem within MobSF's static analysis engine. Binary analysis examines Mach-O executables extracted from IPA files to identify security features, extract symbols and libraries, detect the programming language (Swift vs Objective-C), perform class dumping, and apply pattern-based security rules.

For iOS package extraction and orchestration, see page 2.2.1. For Info.plist and entitlements analysis, see page 2.2.2. For overall iOS static analysis workflow, see page 2.2.

## Binary Analysis Workflow

The binary analysis process is orchestrated by the `binary_analysis()` function in [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:78-146]().

```mermaid
flowchart TD
    Start["binary_analysis()"] --> LocateApp["Locate .app directory\nPath(src).glob('**/*.app')"]
    LocateApp --> FindBin["Resolve executable name\ndot_app_path.stem or executable_name"]
    FindBin --> CheckExists{"Binary file\nexists?"}

    CheckExists -->|No| SkipAnalysis["Log warning\nappend_scan_status()\nReturn empty bin_dict"]
    CheckExists -->|Yes| MachoAnalysis["ipa_macho_analysis(bin_path)\nMachOChecksec"]

    MachoAnalysis --> GetBinInfo["get_bin_info(bin_path)\nmacholib.MachO"]
    GetBinInfo --> DetectType["detect_bin_type(libraries)\nSwift vs Objective-C"]
    DetectType --> ClassDump["get_class_dump()\nclassdump module"]
    ClassDump --> RuleMatcher["binary_rule_matcher()\nbinary_rule_matcher module"]
    RuleMatcher --> Strings["strings_on_binary()\nbinary.strings module"]
    Strings --> BuildDict["Populate bin_dict\nchecksec, libraries,\nbin_code_analysis, strings"]
    BuildDict --> Return["Return bin_dict"]
    SkipAnalysis --> Return
```
</thinking>

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:78-146]()

**Sources:** [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:78-146]()

## Mach-O Binary Processing

The `ipa_macho_analysis()` function at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:58-75]() orchestrates Mach-O analysis by instantiating `MachOChecksec` (from `mobsf.StaticAnalyzer.views.common.binary.lib_analysis`) on the located binary. It calls three methods in sequence — `checksec()`, `get_symbols()`, and `get_libraries()` — and returns their results under fixed keys in a dictionary.

The function returns three key data structures:

| Key | Type | Description |
|-----|------|-------------|
| `checksec` | `dict` | Security feature flags |
| `symbols` | `list` | Exported symbols from the binary |
| `libraries` | `list` | Linked dynamic libraries (`.dylib`) |

The following diagram shows the module-level relationships involved in binary analysis:

**Module and Class Dependencies**

```mermaid
graph LR
    BA["binary_analysis.py"] --> MachOChecksec["MachOChecksec\ncommon/binary/lib_analysis.py"]
    BA --> get_class_dump["get_class_dump()\nios/classdump.py"]
    BA --> strings_on_binary["strings_on_binary()\ncommon/binary/strings.py"]
    BA --> binary_rule_matcher["binary_rule_matcher()\nios/binary_rule_matcher.py"]
    BA --> MachO["MachO\nmacholib.MachO"]
    BA --> CPU_TYPE_NAMES["CPU_TYPE_NAMES\nmacholib.mach_o"]

    MachOChecksec --> checksec["checksec()"]
    MachOChecksec --> get_symbols["get_symbols()"]
    MachOChecksec --> get_libraries["get_libraries()"]
```

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:1-27](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:58-75]()

## Binary Information Extraction

The `get_bin_info()` function at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:39-55]() uses `macholib.MachO` and `macholib.mach_o` to extract architecture and endianness information from the Mach-O header. It iterates over headers in the binary and reads the magic value, CPU type, and CPU subtype fields.

| `bin_info` Key | Description | Source |
|---|---|---|
| `endian` | Byte order (little/big endian) | `header.endian` |
| `bit` | Architecture width (`'32-bit'` or `'64-bit'`) | Checked against `MH_MAGIC_64` / `MH_CIGAM_64` magic values |
| `arch` | CPU architecture name | `CPU_TYPE_NAMES.get(header.header.cputype)` |
| `subarch` | CPU subtype | `get_cpu_subtype(cputype, cpusubtype)` |

Magic value mapping used for `bit` detection:
- `MH_MAGIC_64` or `MH_CIGAM_64` → `'64-bit'`
- Any other magic → `'32-bit'`

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:39-55](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:8-9]()

## Checksec Security Analysis

The `MachOChecksec` class (imported from `mobsf.StaticAnalyzer.views.common.binary.lib_analysis` at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:15-17]()) performs security feature detection on Mach-O binaries. It is instantiated with the path to the binary and exposes three methods called from `ipa_macho_analysis()`.

**MachOChecksec Methods and Outputs**

```mermaid
graph LR
    Binary["Mach-O binary file"] --> CS["MachOChecksec(binary)\nlib_analysis.py"]
    CS --> checksec_m["checksec()"]
    CS --> get_symbols_m["get_symbols()"]
    CS --> get_libraries_m["get_libraries()"]

    checksec_m --> PIE["PIE\nASLR support"]
    checksec_m --> NX["NX\nno-execute stack/heap"]
    checksec_m --> StackCanary["Stack Canary\nbuffer overflow protection"]
    checksec_m --> ARC["ARC\nmemory management"]
    checksec_m --> Encryption["Encryption\nApp Store encryption"]

    get_symbols_m --> SymbolList["list of exported symbols"]
    get_libraries_m --> LibraryList["list of linked .dylib paths"]
```

Security features detected by `checksec()`:

| Feature | Security Purpose |
|---|---|
| PIE (Position Independent Executable) | Enables ASLR |
| NX (No-Execute) | Prevents code execution on stack/heap |
| Stack Canary | Buffer overflow protection |
| ARC (Automatic Reference Counting) | Memory management security |
| Encryption | App Store encryption status |

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:15-17](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:58-75]()

## Binary Type Detection

The `detect_bin_type()` function at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:31-36]() determines the primary programming language by inspecting the list of linked libraries returned by `get_libraries()`. It searches the library paths for the string `'libswiftCore.dylib'`:

- If found → returns `'Swift'`
- Otherwise → returns `'Objective C'`

This classification is passed to `get_class_dump()` and influences how class header extraction is performed downstream.

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:31-36](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:123-124]()

## Class Dumping

The `get_class_dump()` function (imported from `mobsf.StaticAnalyzer.views.ios.classdump` at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:12-14]()) extracts class headers from the binary. It is called at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:124-129]() with the following arguments:

| Parameter | Description |
|---|---|
| `checksum` | MD5 hash of the IPA — used for scan status updates |
| `tools_dir` | Path to MobSF tools directory |
| `bin_path` | `Path` object to the Mach-O executable |
| `app_dir` | Application analysis working directory |
| `bin_type` | `'Swift'` or `'Objective C'` from `detect_bin_type()` |

The output is class dump text containing Objective-C/Swift class declarations, method signatures, and properties. This text is subsequently passed to `binary_rule_matcher()` for pattern-based security analysis.

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:12-14](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:124-129]()

## String Extraction

The `strings_on_binary()` function (imported from `mobsf.StaticAnalyzer.views.common.binary.strings` at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:18-20]()) is called with the binary path at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:139-140](). Its output is stored in `bin_dict['strings']` as a list of human-readable strings extracted from the Mach-O binary.

These strings are surfaced in the report and may indicate:
- Hardcoded credentials or API keys
- Embedded URLs or endpoints
- File system paths
- Debug or error messages

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:18-20](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:139-140]()

## Binary Rule Matching

The `binary_rule_matcher()` function (imported from `mobsf.StaticAnalyzer.views.ios.binary_rule_matcher` at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:21-23]()) is called at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:130-133](). It mutates the `binary_findings` dictionary in-place and does not return a value.

| Argument | Description |
|---|---|
| `checksum` | Scan identifier used by `append_scan_status()` |
| `binary_findings` | Empty `dict` populated with security findings |
| `macho['symbols']` | Exported symbols from `MachOChecksec.get_symbols()` |
| `classdump` | Class header text from `get_class_dump()` |

The rule matcher scans both inputs for security-sensitive patterns:
- **Exported symbols**: Identifies dangerous APIs, debug functions, and insecure cryptography usage
- **Class dump text**: Detects insecure configurations and security bypass patterns

The populated `binary_findings` dict is stored in `bin_dict['bin_code_analysis']` and included in the final report. See page 2.2.4 for the rule file structures that define these patterns.

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:21-23](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:130-136]()

## Binary Analysis Data Structure

The `binary_analysis()` function returns a `bin_dict` dictionary. The dictionary is initialized with empty/default values at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:80-88]() and populated as each sub-analysis step succeeds.

**`bin_dict` structure returned by `binary_analysis()`**

```mermaid
graph TD
    bin_dict["bin_dict"] --> checksec["checksec: dict\nfrom MachOChecksec.checksec()"]
    bin_dict --> libraries["libraries: list\nfrom MachOChecksec.get_libraries()"]
    bin_dict --> bin_code_analysis["bin_code_analysis: dict\nfrom binary_rule_matcher()"]
    bin_dict --> strings["strings: list\nfrom strings_on_binary()"]
    bin_dict --> bin_info["bin_info: dict\nfrom get_bin_info()"]
    bin_dict --> bin_type["bin_type: str\nfrom detect_bin_type()"]
    bin_dict --> bin_path["bin_path: Path\nexecutable location"]

    bin_info --> endian["endian"]
    bin_info --> bit["bit: '32-bit' or '64-bit'"]
    bin_info --> arch["arch: CPU type name"]
    bin_info --> subarch["subarch: CPU subtype"]
```

The dictionary is returned with empty defaults when:

| Condition | Location |
|---|---|
| `.app` directory not found | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:97-99]() |
| Binary executable file missing | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:114-119]() |
| Unhandled exception during analysis | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:142-145]() |

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:80-88](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:134-141]()

## Error Handling and Status Updates

The binary analysis process calls `append_scan_status()` (from `mobsf.MobSF.utils`) at key points to record progress in the scan log.

| Event | Message | Location |
|---|---|---|
| Analysis start | `'Starting Binary Analysis'` | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:91-93]() |
| No `.app` directory | Warning logged, no status update | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:98]() |
| Binary file not found | `'Skipping binary analysis'` with path detail | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:115-119]() |
| Unhandled exception | `'Failed to run IPA Binary Analysis'` with `repr(exp)` | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:143-145]() |

In all failure cases, the function returns the `bin_dict` initialized at the start of the function (empty defaults), so the caller always receives a dictionary with the expected keys.

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:89-146]()

## Integration with iOS Static Analysis

Binary analysis is invoked as part of the broader iOS static analysis pipeline. The results are aggregated with:
- Plist analysis findings
- Entitlements evaluation
- Code analysis results
- Firebase configuration checks

The `bin_dict` returned by `binary_analysis()` is stored in the database and used to generate the final iOS static analysis report.

**Sources:** [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:78-146]()

---

# Page: iOS Code Analysis and SAST Rules

# iOS Code Analysis and SAST Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py](mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py)
- [mobsf/StaticAnalyzer/models.py](mobsf/StaticAnalyzer/models.py)
- [mobsf/StaticAnalyzer/views/android/code_analysis.py](mobsf/StaticAnalyzer/views/android/code_analysis.py)
- [mobsf/StaticAnalyzer/views/android/db_interaction.py](mobsf/StaticAnalyzer/views/android/db_interaction.py)
- [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml](mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml)
- [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml](mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml)
- [mobsf/StaticAnalyzer/views/android/so.py](mobsf/StaticAnalyzer/views/android/so.py)
- [mobsf/StaticAnalyzer/views/common/appsec.py](mobsf/StaticAnalyzer/views/common/appsec.py)
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py](mobsf/StaticAnalyzer/views/ios/db_interaction.py)
- [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml](mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml)
- [mobsf/install/windows/setup.py](mobsf/install/windows/setup.py)
- [mobsf/templates/pdf/android_report.html](mobsf/templates/pdf/android_report.html)
- [mobsf/templates/pdf/ios_report.html](mobsf/templates/pdf/ios_report.html)
- [mobsf/templates/static_analysis/android_binary_analysis.html](mobsf/templates/static_analysis/android_binary_analysis.html)
- [mobsf/templates/static_analysis/android_source_analysis.html](mobsf/templates/static_analysis/android_source_analysis.html)
- [mobsf/templates/static_analysis/ios_binary_analysis.html](mobsf/templates/static_analysis/ios_binary_analysis.html)
- [mobsf/templates/static_analysis/ios_source_analysis.html](mobsf/templates/static_analysis/ios_source_analysis.html)

</details>



## Purpose and Scope

This page documents the iOS static code analysis (SAST) engine: the three YAML rule files that drive it, how they are structured, how findings are produced, and how they are stored and surfaced in the report. It covers analysis of Swift source files, Objective-C source files, and iOS API usage pattern detection.

This page is limited to source-level and extracted-code analysis. For the binary-level security checks performed on MachO binaries (checksec, symbol extraction, binary rule matching), see [Binary Analysis](#2.2.3). For plist and ATS analysis, see [Plist and Configuration Analysis](#2.2.2). For the overall iOS analysis orchestration, see [iOS Static Analysis](#2.2).

---

## How iOS Code Analysis Fits Into the Pipeline

**iOS Code Analysis Flow**

```mermaid
flowchart TD
    ipa_analysis["ipa_analysis()"]
    zip_analysis["zip source analysis"]
    sast_engine["SastEngine"]
    swift_rules["swift_rules.yaml"]
    objc_rules["objective_c_rules.yaml"]
    ios_apis["ios_apis.yaml"]
    CODE_ANALYSIS["StaticAnalyzerIOS.CODE_ANALYSIS"]
    IOS_API["StaticAnalyzerIOS.IOS_API"]
    report_ctx["get_context_from_analysis()"]
    ui_src["ios_source_analysis.html"]
    ui_bin["ios_binary_analysis.html"]

    ipa_analysis --> sast_engine
    zip_analysis --> sast_engine
    sast_engine --> |".swift files"| swift_rules
    sast_engine --> |".m files"| objc_rules
    sast_engine --> |"API scan"| ios_apis
    swift_rules --> CODE_ANALYSIS
    objc_rules --> CODE_ANALYSIS
    ios_apis --> IOS_API
    CODE_ANALYSIS --> report_ctx
    IOS_API --> report_ctx
    report_ctx --> ui_src
    report_ctx --> ui_bin
```

Sources: [mobsf/StaticAnalyzer/views/ios/db_interaction.py:84-160](), [mobsf/StaticAnalyzer/models.py:88-130](), [mobsf/templates/static_analysis/ios_source_analysis.html:79-122](), [mobsf/templates/static_analysis/ios_binary_analysis.html:100-107]()

---

## Rule Files

iOS code analysis uses three YAML rule files, all located in `mobsf/StaticAnalyzer/views/ios/rules/`.

| File | Purpose | Applied To |
|---|---|---|
| `swift_rules.yaml` | Vulnerability detection in Swift source | `.swift` files |
| `objective_c_rules.yaml` | Vulnerability detection in Objective-C source | `.m` files |
| `ios_apis.yaml` | API usage pattern detection | All iOS source files |

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-10](), [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-10](), [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-10]()

---

## SAST Rule Structure (`swift_rules.yaml` and `objective_c_rules.yaml`)

Each entry in the vulnerability rule files follows this schema:

```yaml
- id: <unique_rule_id>
  message: <human-readable finding description>
  input_case: exact | lower
  pattern: <regex string> | [list of regex strings]
  severity: high | warning | info | good
  type: Regex | RegexOr | RegexAnd | RegexAndOr
  metadata:
    cvss: <float>
    cwe: <cwe-id or ''>
    masvs: <masvs-id>
    owasp-mobile: <owasp-id or ''>
    ref: <optional documentation URL>
```

### Field Definitions

| Field | Description |
|---|---|
| `id` | Unique string identifier for suppression and deduplication |
| `message` | The finding title displayed in the report |
| `input_case` | `exact` uses the file content as-is; `lower` lowercases it before matching |
| `pattern` | Regex string, or a list of regexes (semantics depend on `type`) |
| `severity` | `high` / `warning` / `info` / `good` — `good` indicates a positive security control |
| `type` | Controls how multiple patterns in `pattern` are combined (see below) |
| `metadata.cvss` | CVSS score used in security scoring |
| `metadata.cwe` | Associated CWE identifier |
| `metadata.masvs` | OWASP MASVS control reference |
| `metadata.owasp-mobile` | OWASP Mobile Top 10 reference |

### Rule Types

| Type | Match Logic |
|---|---|
| `Regex` | Single pattern; matches if the regex is found anywhere in the file |
| `RegexOr` | List of patterns; matches if **any** pattern is found |
| `RegexAnd` | List of patterns; matches only if **all** patterns are found in the same file |
| `RegexAndOr` | First element must match AND at least one element from the second list must match |

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-52](), [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-55]()

---

## Vulnerability Rules Catalog

Both `swift_rules.yaml` and `objective_c_rules.yaml` define the same set of rule IDs, with patterns tuned for their respective language syntax.

### Shared Rules (Swift and Objective-C)

| Rule ID | Severity | Type | CWE | Description |
|---|---|---|---|---|
| `ios_ip_disclosure` | warning | `Regex` | CWE-200 | IP address literals hardcoded in source |
| `ios_hardcoded_info` | high | `Regex` | CWE-312 | Hardcoded passwords, keys, secrets |
| `ios_sqlite` | info | `RegexOr` | — | SQLite API usage (`sqlite3_exec`, `sqlite3_finalize`) |
| `ios_load_html_string` | warning | `RegexAnd` | CWE-95 | `loadHTMLString` + `webView` — JavaScript injection risk |
| `ios_jailbreak_detect` | good | `RegexOr` | — | Known jailbreak artifact path checks |

### Additional Objective-C Rules

| Rule ID | Severity | Type | CWE | Description |
|---|---|---|---|---|
| `ios_banned_api` | high | `Regex` | CWE-676 | Unsafe C functions: `strcpy`, `memcpy`, `strcat`, `sprintf`, `gets` |
| `ios_self_signed_ssl` | high | `Regex` | CWE-295 | `kCFStreamSSLAllowsAnyRoot`, `allowInvalidCertificates=YES`, etc. |
| `ios_webview_ignore_ssl` | high | `Regex` | CWE-295 | UIWebView configured to accept any HTTPS certificate |
| `ios_app_logging` | info | `Regex` | CWE-532 | `NSLog(`, `NSAssert(`, `fprintf(` |
| `ios_clipboard_listen` | warning | `Regex` | — | `UIPasteboardChangedNotification`, `generalPasteboard].string` |
| `ios_temp_dir` | warning | `Regex` | — | Untrusted input to `NSTemporaryDirectory()` (path traversal) |

> **Note:** The Swift rules file contains additional rules beyond those shown in the truncated view above. Both files are substantially longer and cover additional vulnerability categories consistent with the Objective-C set.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-182](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-103]()

---

## API Usage Rules (`ios_apis.yaml`)

`ios_apis.yaml` is a separate rule file used exclusively for API detection — it identifies which iOS framework APIs are in use. All rules have `severity: info`. Results are stored in `IOS_API` rather than `CODE_ANALYSIS`.

### API Rule Schema

API rules follow the same YAML schema as SAST rules but omit `metadata` fields (no CWE, CVSS, or MASVS):

```yaml
- id: <api_rule_id>
  message: <display label>
  input_case: exact
  pattern: <regex or list>
  type: Regex | RegexAnd
  severity: info
```

### API Rules Catalog

| Rule ID | Pattern(s) | Description |
|---|---|---|
| `api_network_calls` | `URLSession\|CFStream\|NSStream` | Network communication APIs |
| `api_keychain_access` | `Keychain\|SecItemAdd\|SecItemUpdateSecItemCopy\|kSecAttr` | Keychain read/write operations |
| `api_webview` | `UIWebView\|WKWebView` | WebView component usage |
| `api_safari_view` | `SFSafariViewController` | In-app browser component |
| `api_encryption` | `CommonCrypto\|CryptoKit` | Encryption framework usage |
| `api_webview_load` | `loadRequest` + `webView` | WebView URL load calls |
| `api_webview_load_string` | `loadHTMLString` + `webView` | WebView HTML string load |
| `api_cookie` | `HTTPCookieStorage` + `shared\|sharedHTTPCookieStorage` | Cookie storage access |
| `api_ui_pasteboard` | `UIPasteboard` | Pasteboard/clipboard access |
| `api_userdefaults` | `UserDefaults` | UserDefaults storage |
| `api_core_data` | `CoreData` | CoreData persistence |
| `api_local_auth` | `LAContext` | Biometric/local authentication |
| `api_uiactivity_share` | `UIActivity` | Share sheet invocation |

Sources: [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-85]()

---

## SAST Engine Integration

The iOS code analysis runs through the shared `SastEngine` class (from `mobsf/StaticAnalyzer/views/sast_engine.py`), the same engine used by Android analysis. The Android code analysis in [mobsf/StaticAnalyzer/views/android/code_analysis.py]() demonstrates the pattern:

```
options = {
    'match_rules': <rule_file_path>,
    'match_extensions': {'.swift'} or {'.m'},
    'ignore_paths': skp,
}
sast = SastEngine(options, src)
file_data = sast.read_files()
findings = sast.run_rules(file_data, rule_file_path)
```

For iOS, the engine is invoked twice: once with `swift_rules.yaml` or `objective_c_rules.yaml` to produce vulnerability `findings`, and once with `ios_apis.yaml` to produce `ios_api` results.

**Engine and Storage Mapping**

```mermaid
flowchart LR
    SastEngine["SastEngine.run_rules()"]
    swift_rules["swift_rules.yaml\n(.swift files)"]
    objc_rules["objective_c_rules.yaml\n(.m files)"]
    ios_apis_yaml["ios_apis.yaml\n(all iOS source)"]

    CODE_ANALYSIS["StaticAnalyzerIOS\n.CODE_ANALYSIS"]
    IOS_API["StaticAnalyzerIOS\n.IOS_API"]

    code_analysis_ctx["context['code_analysis']\n['findings']"]
    ios_api_ctx["context['ios_api']"]

    SastEngine --> swift_rules
    SastEngine --> objc_rules
    SastEngine --> ios_apis_yaml

    swift_rules --> CODE_ANALYSIS
    objc_rules --> CODE_ANALYSIS
    ios_apis_yaml --> IOS_API

    CODE_ANALYSIS --> code_analysis_ctx
    IOS_API --> ios_api_ctx
```

Sources: [mobsf/StaticAnalyzer/views/android/code_analysis.py:86-130](), [mobsf/StaticAnalyzer/models.py:118-119](), [mobsf/StaticAnalyzer/views/ios/db_interaction.py:62-63]()

---

## Findings Data Structure

After rules are matched, each finding is keyed by rule `id` and contains:

```
{
  "<rule_id>": {
    "metadata": {
      "description": "<message>",
      "severity": "high|warning|info|good",
      "cvss": <float>,
      "cwe": "<cwe-id>",
      "masvs": "<masvs-id>",
      "owasp-mobile": "<owasp-id>",
      "ref": "<optional url>"
    },
    "files": {
      "<relative_file_path>": "<matching_line_numbers>"
    }
  }
}
```

This dictionary is stored as JSON in `StaticAnalyzerIOS.CODE_ANALYSIS` and retrieved via `python_dict()` in `get_context_from_db_entry()`.

The `appsec.py` `common_fields()` function iterates `data['code_analysis']['findings'].values()` to build the AppSec scorecard, mapping `good` severity to `secure` and all other severities directly to score buckets.

Sources: [mobsf/StaticAnalyzer/views/common/appsec.py:31-56](), [mobsf/StaticAnalyzer/views/ios/db_interaction.py:22-80](), [mobsf/StaticAnalyzer/models.py:119]()

---

## Severity Levels and Score Impact

| Severity | Display Color | AppSec Bucket | Score Effect |
|---|---|---|---|
| `high` | Danger (red) | `high` | Negative (weight 1.0) |
| `warning` | Warning (yellow) | `warning` | Negative (weight 0.5) |
| `info` | Info (blue) | `info` | Neutral |
| `good` | Success (green) | `secure` | Positive (weight −0.2) |

The security score formula in `common_fields()` is:

```
score = int(100 - (((high * 1) + (warning * 0.5) - (secure * 0.2)) / total) * 100)
```

Sources: [mobsf/StaticAnalyzer/views/common/appsec.py:188-199]()

---

## Suppression of Findings

Code analysis findings can be suppressed per-rule or per-file using the `SuppressFindings` model. When the context is assembled from the database, `process_suppression()` filters the `CODE_ANALYSIS` dict before it is passed to templates or returned by the API.

```
get_context_from_db_entry()
  → process_suppression(CODE_ANALYSIS, bundle_id)
  → context['code_analysis']
```

Similarly, `binary_analysis` results are also passed through `process_suppression()`.

Sources: [mobsf/StaticAnalyzer/views/ios/db_interaction.py:27-33](), [mobsf/StaticAnalyzer/models.py:162-170]()

---

## Report Rendering

Code analysis results appear in two iOS report templates:

- **`ios_source_analysis.html`** — used for ZIP source scans; renders a `#code_analysis` section and a separate `#ios_api` section.
- **`ios_binary_analysis.html`** — used for IPA/DYLIB/`.a` scans; renders a `#binary_code_analysis` section.

Both templates iterate `code_analysis.findings` with severity-colored badges and link each finding to its source file via the view-source URL.

Sources: [mobsf/templates/static_analysis/ios_source_analysis.html:104-122](), [mobsf/templates/static_analysis/ios_binary_analysis.html:100-107]()

---

# Page: Windows Static Analysis

# Windows Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py](mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml](mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml)
- [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml](mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml](mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/install/windows/setup.py](mobsf/install/windows/setup.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)

</details>



This page documents the Windows static analysis pipeline in MobSF, covering the `staticanalyzer_windows()` entry point, local binary inspection, and the optional Windows VM integration for running BinSkim and BinScope. For the general static analysis routing that dispatches to this pipeline, see [Static Analysis](#2). For VirusTotal integration referenced at the end of this pipeline, see [Malware and Tracker Detection](#2.4).

---

## Overview

MobSF supports static analysis of Windows **APPX** packages. The pipeline:

1. Validates the upload and extracts the APPX archive.
2. Parses the APPX XML manifest.
3. Performs local binary analysis (string extraction, unsafe function scanning).
4. Optionally delegates deeper binary checks (BinSkim, BinScope) to a Windows VM via XML-RPC, or runs them locally if MobSF itself is running on Windows.
5. Persists results to the `StaticAnalyzerWindows` database model.
6. Renders the results page and optionally queries VirusTotal.

The sole supported file type is `appx`, controlled by `settings.WINDOWS_EXTS`.

---

## Entry Point

**Function:** `staticanalyzer_windows(request, checksum, api=False)`
**File:** [mobsf/StaticAnalyzer/views/windows/windows.py:69-182]()

Decorated with `@login_required`. Accepts both web UI and REST API requests (`api=False`/`api=True`).

**Validation steps:**

| Check | Failure Response |
|---|---|
| `checksum` is a valid MD5 | `'Invalid Hash'` error |
| File exists in `RecentScansDB` | `'The file is not uploaded/available'` error |
| `SCAN_TYPE` is in `settings.WINDOWS_EXTS` | `'File type not supported'` error |
| User has `Permissions.SCAN` | `'Permission Denied'` error |

If a `StaticAnalyzerWindows` record already exists for the checksum and `rescan` is not set, results are fetched from the database and the scan is skipped.

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:69-182]()

---

## Analysis Pipeline

**Overall flow diagram:**

```mermaid
flowchart TD
    A["staticanalyzer_windows()"] --> B{"DB entry exists\nand not rescan?"}
    B -- "Yes" --> C["get_context_from_db_entry()"]
    B -- "No" --> D["hash_gen() - SHA1/SHA256"]
    D --> E["unzip() - extract APPX"]
    E --> F["_parse_xml() - manifest parsing"]
    F --> G["_binary_analysis()"]
    G --> H["strings_util() - extract strings"]
    H --> I["regex scan for unsafe C functions"]
    I --> J{"Platform?"}
    J -- "non-Windows\nor WINDOWS_VM_IP set" --> K["_upload_sample() via XML-RPC"]
    K --> L["binskim() via proxy.binskim()"]
    L --> M["binscope() via proxy.binscope()"]
    J -- "Windows host\nlocal run" --> N["binskim() run_local=True"]
    N --> O["binscope() run_local=True"]
    M --> P["save_or_update()"]
    O --> P
    P --> Q["get_context_from_analysis()"]
    C --> R["VirusTotal check\n(if VT_ENABLED)"]
    Q --> R
    R --> S["Render windows_binary_analysis.html\nor return context dict"]
```

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:69-286]()

---

## XML Manifest Parsing

**Function:** `_parse_xml(checksum, app_dir)`
[mobsf/StaticAnalyzer/views/windows/windows.py]()

Called after APPX extraction. Parses the APPX manifest XML (typically `AppxManifest.xml`) using `lxml.etree`. Returns an `xml_dic` dictionary containing manifest metadata (package identity, capabilities, etc.) that is later persisted alongside binary analysis results.

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:141-143]()

---

## Binary Analysis

**Function:** `_binary_analysis(app_dic)`
[mobsf/StaticAnalyzer/views/windows/windows.py:195-286]()

Returns a `bin_an_dic` dictionary with keys:

| Key | Description |
|---|---|
| `bin` | Filename of the first `.exe` found in the extracted APPX |
| `bin_name` | Executable name without `.exe` |
| `strings` | HTML-escaped list of strings extracted by `strings_util()` |
| `results` | List of finding dicts (rule_id, status, desc) |
| `warnings` | List of warning dicts |

### Local String and Unsafe Function Scanning

`strings_util()` (from `mobsf/StaticAnalyzer/tools/strings`) extracts printable strings from the executable binary. The result list is deduplicated.

A compiled regex then scans each string for known unsafe C/C++ functions:

```
alloca, gets, memcpy, printf, scanf, sprintf, sscanf,
strcat, StrCat, strcpy, StrCpy, strlen, StrLen, strncat,
StrNCat, strncpy, StrNCpy, strtok, swprintf, vsnprintf,
vsprintf, vswprintf, wcscat, wcscpy, wcslen, wcsncat,
wcsncpy, wcstok, wmemcpy
```

Each match produces a result entry with `rule_id = 'Possible Insecure Function'` and `status = 'Insecure'`.

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:195-235]()

---

## Windows VM Integration (XML-RPC)

When MobSF is **not** running on Windows, or when `settings.WINDOWS_VM_IP` is configured, BinSkim and BinScope are run on a remote Windows VM over XML-RPC.

**Execution mode decision:**

```mermaid
flowchart LR
    A{"platform.system()\n== 'Windows'\nand 'CI' not in env?"}
    A -- "No" --> B{"WINDOWS_VM_IP\nconfigured?"}
    B -- "Yes" --> C["XML-RPC to VM\nproxy = ServerProxy(WINDOWS_VM_IP:WINDOWS_VM_PORT)"]
    B -- "No" --> D["Skip BinSkim/BinScope\nLog warning"]
    A -- "Yes" --> E["Local execution\nread config.txt from ~\\MobSF\\Config\\"]
```

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:238-285]()

### Authentication

**Function:** `_get_token()`
[mobsf/StaticAnalyzer/views/windows/windows.py:185-192]()

Uses RSA challenge-response:

1. Calls `proxy.get_challenge()` to retrieve a server-issued challenge string.
2. Loads the private key from the path at `settings.WINDOWS_VM_SECRET` (PKCS#1 format).
3. Signs the challenge with SHA-512 using the `rsa` library.
4. Returns a Base64-encoded signature as the authentication token.

This token is passed to each subsequent XML-RPC call (`proxy.binskim(name, token)`, `proxy.binscope(name, token)`).

### Sample Upload

**Function:** `_upload_sample(bin_path)`
[mobsf/StaticAnalyzer/views/windows/windows.py:289-299]()

Reads the executable binary as bytes, wraps it in `xmlrpc.client.Binary`, and calls `proxy.upload_file(binary_data, token)`. The remote VM returns a server-side name for the uploaded sample.

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:185-299]()

---

## BinSkim Analysis

**Function:** `binskim(checksum, name, bin_an_dic, run_local=False, app_dir=None)`
[mobsf/StaticAnalyzer/views/windows/windows.py:302-349]()

- **Remote mode:** calls `proxy.binskim(name, _get_token())`, parses the JSON response.
- **Local mode:** runs the BinSkim executable via `subprocess.Popen`, reads the output JSON file.

BinSkim produces output in two possible formats, handled by `parse_binskim()`:

**Function:** `parse_binskim(bin_an_dic, output)`
[mobsf/StaticAnalyzer/views/windows/windows.py:352-358]()

Tries to detect which format by accessing `output['runs'][0]['rules']`. Falls back to SARIF if that key is absent.

| Format | Parser function |
|---|---|
| Old (pre-SARIF) | `parse_binskim_old()` |
| SARIF | `parse_binskim_sarif()` |

**`parse_binskim_sarif()`** [mobsf/StaticAnalyzer/views/windows/windows.py:368-]()

Iterates over `output['runs'][0]['results']`. For non-passing results, extracts `ruleId`, message arguments, and the short description from the driver rules list (via `get_short_desc()`). Passing results are also recorded with `status = 'Secure'`.

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:302-358]()

---

## BinScope Analysis

**Function:** `binscope(checksum, name, bin_an_dic, run_local=False, app_dir=None)`
[mobsf/StaticAnalyzer/views/windows/windows.py]()

- **Remote mode:** calls `proxy.binscope(name, _get_token())`, parses the XML response using `lxml.etree`.
- **Local mode:** runs BinScope executable directly.

BinScope output is XML. The parser extracts check results and appends them to `bin_an_dic['results']` and `bin_an_dic['warnings']`.

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:302-]()

---

## Database Model and Persistence

**Model:** `StaticAnalyzerWindows`
**Imported from:** `mobsf/StaticAnalyzer/models`

DB operations are handled by three functions in `mobsf/StaticAnalyzer/views/windows/db_interaction.py`:

| Function | Purpose |
|---|---|
| `save_or_update('save', ...)` | Creates a new `StaticAnalyzerWindows` record |
| `save_or_update('update', ...)` | Updates an existing record; also calls `update_scan_timestamp()` |
| `get_context_from_db_entry(db_entry)` | Reads a queryset entry back into a template context dict |
| `get_context_from_analysis(app_dic, xml_dic, bin_an_dic)` | Builds context dict from freshly computed analysis |

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:43-47](), [mobsf/StaticAnalyzer/views/windows/windows.py:108-162]()

---

## Report Rendering

The analysis result is rendered using:

- **Template:** `static_analysis/windows_binary_analysis.html`
- **API mode:** returns the context dictionary directly

If `settings.VT_ENABLED` is set, the `.appx` file is submitted to VirusTotal via `VirusTotal.VirusTotal(checksum).get_result(...)` and the result is attached to the context as `virus_total`.

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:163-173]()

---

## Windows VM Setup

**File:** `mobsf/install/windows/setup.py`

This script is run on the Windows VM (or locally on a Windows MobSF host) to prepare the environment for binary analysis.

**Remote VM installation:** call `python setup.py` directly on the VM. This invokes `_install_remote()`.

**Local installation (MobSF on Windows):** `windows_config_local(path)` is invoked automatically on first run if `platform.system() == 'Windows'` and no lock file exists. It invokes `install_locally(mobsf_home)`.

### Setup Steps

```mermaid
flowchart TD
    R["_install_remote()"] --> A["download_config()\nfetch config.txt from GitHub"]
    L["install_locally(mobsf_home)"] --> B["local_config()\ncopy config.txt from repo"]
    A --> C["read_config()\nparse into configparser.ConfigParser"]
    B --> C
    C --> D["rewrite_config() / rewrite_local_config()\nresolve absolute paths"]
    D --> E["create_folders()\ncreate downloads/, tools/, samples/, key_path/"]
    E --> F["tools_nuget()\ndownload nuget.exe"]
    F --> G["tools_binskim()\nnuget install Microsoft.CodeAnalysis.BinSkim"]
    G --> H["tools_binscope()\ndownload and msiexec install BinScope.exe"]
    H --> I_remote{"Remote?"}
    I_remote -- "Yes" --> J["tools_rpcclient()\ndownload rpc_server.py"]
    J --> K["generate_secret()\nrsa.newkeys(2048)\nsave priv/pub key pair"]
    K --> M["autostart()\ncreate batch file in Windows Startup folder\nrun RPC server"]
    I_remote -- "No" --> N["_place_lockfile()\ncreate setup_done.txt"]
```

### Configuration File

The config file (`config.txt`, a `.ini`-style file read by `configparser`) controls:

- Paths to BinSkim x86/x64 executables (`binskim.file_x86`, `binskim.file_x64`)
- Path to BinScope executable (`binscope.file`)
- NuGet URL and local path (`nuget.url`, `nuget.file`)
- RSA key paths (`MobSF.priv_key`, `MobSF.pub_key`)
- Working directories (`MobSF.downloads`, `MobSF.tools`, `MobSF.samples`)

On local Windows runs, MobSF reads this config from `~\MobSF\Config\config.txt` at analysis time [mobsf/StaticAnalyzer/views/windows/windows.py:270-272]().

### RSA Key Exchange

`generate_secret()` creates a 2048-bit RSA keypair. The **public key** stays on the VM (read by the RPC server). The **private key** must be manually copied to the MobSF host at the path specified by `settings.WINDOWS_VM_SECRET`. MobSF uses the private key in `_get_token()` to sign challenges.

Sources: [mobsf/install/windows/setup.py:1-433]()

---

## Settings Summary

| Setting | Purpose |
|---|---|
| `settings.WINDOWS_EXTS` | Allowed file extensions for Windows analysis (e.g., `['appx']`) |
| `settings.WINDOWS_VM_IP` | IP address of the Windows VM; if unset, BinSkim/BinScope are skipped on non-Windows hosts |
| `settings.WINDOWS_VM_PORT` | Port for the XML-RPC server on the Windows VM |
| `settings.WINDOWS_VM_SECRET` | Path to the RSA private key file used to authenticate with the VM |
| `settings.VT_ENABLED` | Enables VirusTotal scan at the end of analysis |

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:239-256]()

---

## Code Entity Map

```mermaid
flowchart LR
    subgraph "windows.py"
        EP["staticanalyzer_windows()"]
        BA["_binary_analysis()"]
        UP["_upload_sample()"]
        TOK["_get_token()"]
        BS["binskim()"]
        BSC["binscope()"]
        PB["parse_binskim()"]
        PBS["parse_binskim_sarif()"]
        PBO["parse_binskim_old()"]
        PX["_parse_xml()"]
    end

    subgraph "db_interaction.py"
        SOU["save_or_update()"]
        GCD["get_context_from_db_entry()"]
        GCA["get_context_from_analysis()"]
    end

    subgraph "models.py"
        SAW["StaticAnalyzerWindows"]
    end

    subgraph "tools/strings.py"
        SU["strings_util()"]
    end

    subgraph "Windows VM (XML-RPC)"
        proxy_bs["proxy.binskim()"]
        proxy_bsc["proxy.binscope()"]
        proxy_up["proxy.upload_file()"]
        proxy_ch["proxy.get_challenge()"]
    end

    EP --> BA
    EP --> PX
    BA --> SU
    BA --> BS
    BA --> BSC
    BA --> UP
    UP --> proxy_up
    TOK --> proxy_ch
    BS --> proxy_bs
    BSC --> proxy_bsc
    BS --> PB
    PB --> PBS
    PB --> PBO
    EP --> SOU
    SOU --> SAW
    EP --> GCD
    EP --> GCA
```

Sources: [mobsf/StaticAnalyzer/views/windows/windows.py:1-286](), [mobsf/StaticAnalyzer/views/windows/db_interaction.py]()

---

# Page: Malware and Tracker Detection

# Malware and Tracker Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/mobsf-test.yml](.github/workflows/mobsf-test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [LICENSES/backsmali.txt](LICENSES/backsmali.txt)
- [README.md](README.md)
- [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py](mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py)
- [mobsf/MalwareAnalyzer/views/Trackers.py](mobsf/MalwareAnalyzer/views/Trackers.py)
- [mobsf/MalwareAnalyzer/views/VirusTotal.py](mobsf/MalwareAnalyzer/views/VirusTotal.py)
- [mobsf/MobSF/tools_download.py](mobsf/MobSF/tools_download.py)
- [mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar](mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar)
- [mobsf/StaticAnalyzer/views/android/converter.py](mobsf/StaticAnalyzer/views/android/converter.py)
- [mobsf/StaticAnalyzer/views/android/playstore.py](mobsf/StaticAnalyzer/views/android/playstore.py)
- [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml](mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml)
- [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml](mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml)
- [mobsf/StaticAnalyzer/views/ios/appstore.py](mobsf/StaticAnalyzer/views/ios/appstore.py)
- [mobsf/StaticAnalyzer/views/ios/plist_analysis.py](mobsf/StaticAnalyzer/views/ios/plist_analysis.py)
- [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml](mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml)
- [mobsf/install/windows/setup.py](mobsf/install/windows/setup.py)
- [mobsf/signatures/exodus_trackers](mobsf/signatures/exodus_trackers)
- [mobsf/signatures/maltrail-malware-domains.txt](mobsf/signatures/maltrail-malware-domains.txt)
- [scripts/clean.bat](scripts/clean.bat)
- [scripts/clean.sh](scripts/clean.sh)
- [scripts/update_android_permissions.py](scripts/update_android_permissions.py)
- [setup.bat](setup.bat)
- [setup.sh](setup.sh)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This section documents MobSF's malware and tracker detection capabilities during static analysis. These features identify known malicious patterns, domains, and privacy-invasive components embedded in mobile applications through integration with external threat intelligence sources and signature databases.

Key capabilities covered:
- VirusTotal API integration for malware signature scanning
- Malicious domain detection using malwaredomainlist and Maltrail databases
- IP geolocation and OFAC sanctions compliance checking
- Tracker library detection using Exodus Privacy signatures

For code-level security analysis (SAST rules), see [Code Analysis and SAST Rules](#2.1.4). For other external service integrations like Firebase and app stores, see [Firebase and External Service Analysis](#2.5).

## Architecture Overview

Malware detection operates as an enrichment layer within the static analysis pipeline, processing extracted URLs, domains, and binary signatures against multiple threat intelligence sources.

```mermaid
graph TB
    subgraph "Static Analysis Context"
        AndroidAnalysis["Android Static Analysis"]
        iOSAnalysis["iOS Static Analysis"]
    end
    
    subgraph "Malware Detection Components"
        VirusTotal["VirusTotal<br/>mobsf/MalwareAnalyzer/views/VirusTotal.py"]
        MalwareDomainCheck["MalwareDomainCheck<br/>mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py"]
        TrackerDetection["Tracker Detection<br/>Exodus Database"]
    end
    
    subgraph "Threat Intelligence Sources"
        VTAPI["VirusTotal API<br/>VIRUS_TOTAL_BASE_URL"]
        MalwareDB["malwaredomainlist<br/>SIGNATURE_DIR/malwaredomainlist"]
        MaltrailDB["Maltrail DB<br/>SIGNATURE_DIR/maltrail-malware-domains.txt"]
        ExodusDB["Exodus Signatures"]
        IP2LocDB["IP2LOCATION-LITE-DB5.IPV6.BIN"]
    end
    
    AndroidAnalysis -->|"file_path, checksum"| VirusTotal
    iOSAnalysis -->|"file_path, checksum"| VirusTotal
    
    AndroidAnalysis -->|"extracted URLs"| MalwareDomainCheck
    iOSAnalysis -->|"extracted URLs"| MalwareDomainCheck
    
    AndroidAnalysis -->|"package signatures"| TrackerDetection
    iOSAnalysis -->|"library signatures"| TrackerDetection
    
    VirusTotal -->|"get_report()<br/>upload_file()"| VTAPI
    
    MalwareDomainCheck -->|"malware_check()"| MalwareDB
    MalwareDomainCheck -->|"maltrail_check()"| MaltrailDB
    MalwareDomainCheck -->|"gelocation()"| IP2LocDB
    
    TrackerDetection --> ExodusDB
    
    VirusTotal -->|"VT results"| Results["Analysis Results<br/>StaticAnalyzerAndroid/iOS DB"]
    MalwareDomainCheck -->|"domain analysis"| Results
    TrackerDetection -->|"tracker findings"| Results
```

**Malware Detection Pipeline Flow**

```mermaid
sequenceDiagram
    participant SA as "Static Analyzer"
    participant VT as "VirusTotal"
    participant MD as "MalwareDomainCheck"
    participant TR as "Tracker Detection"
    participant DB as "Results Database"
    
    SA->>VT: get_result(file_path)
    VT->>VT: get_report() or upload_file()
    VT-->>SA: VT results
    
    SA->>MD: scan(checksum, urls)
    MD->>MD: update() - check DB freshness
    MD->>MD: malware_check()
    MD->>MD: maltrail_check()
    MD->>MD: gelocation() + OFAC check
    MD-->>SA: domain analysis results
    
    SA->>TR: detect_trackers(signatures)
    TR-->>SA: tracker findings
    
    SA->>DB: Store aggregated malware results
```

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:1-181](), [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:1-320]()

## VirusTotal Integration

The `VirusTotal` class at [mobsf/MalwareAnalyzer/views/VirusTotal.py:17-181]() provides integration with VirusTotal's public API for malware scanning of uploaded applications.

### Class Structure

```mermaid
classDiagram
    class VirusTotal {
        +String base_url
        +String checksum
        +String API_KEY_ERROR
        +String API_KEY_ERROR_SHORT
        +String API_CONN_ERROR
        +__init__(checksum)
        +get_report() dict
        +upload_file(file_path) dict
        +get_result(file_path) dict
    }
    
    class Settings {
        +VIRUS_TOTAL_BASE_URL
        +VT_API_KEY
        +VT_UPLOAD
    }
    
    class utils {
        +append_scan_status()
        +file_size()
        +upstream_proxy()
    }
    
    VirusTotal --> Settings : "reads configuration"
    VirusTotal --> utils : "uses utilities"
```

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:17-26]()

### Key Methods

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `get_report()` | Uses `self.checksum` | JSON response / None | Queries VirusTotal for existing scan report using file hash (MD5/SHA1/SHA256) |
| `upload_file(file_path)` | `file_path` (Path) | JSON response / None | Uploads file to VirusTotal for scanning (max 32MB for public API) |
| `get_result(file_path)` | `file_path` (Path) | VirusTotal result JSON / None | Orchestrates report checking and conditional file upload |

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:27-181]()

### Scanning Workflow

```mermaid
flowchart TD
    Start["get_result(file_path)"] --> Status1["append_scan_status:<br/>Check for existing report"]
    Status1 --> GetReport["get_report()"]
    
    GetReport --> HasReport{Report exists?<br/>response_code == 1}
    
    HasReport -->|Yes| Status2["append_scan_status:<br/>verbose_msg"]
    Status2 --> ReturnReport["return report"]
    
    HasReport -->|No| CheckUpload{VT_UPLOAD<br/>enabled?}
    
    CheckUpload -->|Yes| Status3["append_scan_status:<br/>file upload"]
    Status3 --> ValidateSize{file_size > 31MB?}
    
    ValidateSize -->|Yes| LogWarn["logger.warning:<br/>File too large"]
    LogWarn --> ReturnNone["return None"]
    
    ValidateSize -->|No| Upload["upload_file(file_path)"]
    Upload --> Status4["append_scan_status:<br/>verbose_msg"]
    Status4 --> ReturnUpload["return upload_response"]
    
    CheckUpload -->|No| Status5["append_scan_status:<br/>upload disabled"]
    Status5 --> ReturnDefault["return default report<br/>positives: 0, total: 0"]
```

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:132-181]()

### API Communication

The `get_report()` method at [mobsf/MalwareAnalyzer/views/VirusTotal.py:27-78]() constructs requests to the VirusTotal API:

```python
url = self.base_url + 'report'
params = {
    'apikey': settings.VT_API_KEY,
    'resource': file_hash
}
headers = {'Accept-Encoding': 'gzip, deflate'}
```

Error handling includes:
- **403 Status**: API key error, logs `API_KEY_ERROR` and returns None
- **Connection Errors**: Caught and logged with `API_CONN_ERROR`
- **JSON Parse Errors**: Returns None for invalid responses

The `upload_file()` method at [mobsf/MalwareAnalyzer/views/VirusTotal.py:80-130]() performs file uploads:

```python
url = self.base_url + 'scan'
files = {'file': open(file_path, 'rb')}
headers = {'apikey': settings.VT_API_KEY}
```

Both methods use `upstream_proxy('https')` for proxy support.

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:27-130]()

### Configuration

Required settings:

| Setting | Type | Purpose |
|---------|------|---------|
| `VIRUS_TOTAL_BASE_URL` | String | VirusTotal API endpoint (default: `https://www.virustotal.com/vtapi/v2/file/`) |
| `VT_API_KEY` | String | API key for authentication (empty disables scanning) |
| `VT_UPLOAD` | Boolean | Enable/disable file uploads (default: False) |

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:24-25]()

## Malware Domain Checking

The `MalwareDomainCheck` class at [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:28-242]() analyzes URLs and domains extracted from applications against malware databases and performs geolocation with sanctions compliance checking.

### Class Initialization

```mermaid
classDiagram
    class MalwareDomainCheck {
        +Path sig_dir
        +Path malwaredomainlist
        +Path maltrail
        +Path iplocbin
        +dict result
        +set domainlist
        +IP2Location IP2Loc
        +__init__()
        +update_maltrail_db()
        +gelocation()
        +malware_check()
        +maltrail_check()
        +update()
        +scan(checksum, urls) dict
    }
    
    class IP2Location {
        +open(bin_path)
        +get_all(ip)
        +close()
    }
    
    class HelperFunctions {
        +verify_domain(checkeddom) bool
        +get_netloc(url) str
        +sanitize_domain(domain) str
        +get_domains(urls) set
    }
    
    MalwareDomainCheck --> IP2Location : "uses for geolocation"
    MalwareDomainCheck --> HelperFunctions : "calls static methods"
```

Initialization at [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:30-37]():

```python
self.sig_dir = Path(settings.SIGNATURE_DIR)
self.malwaredomainlist = self.sig_dir / 'malwaredomainlist'
self.maltrail = self.sig_dir / 'maltrail-malware-domains.txt'
self.iplocbin = self.sig_dir / 'IP2LOCATION-LITE-DB5.IPV6.BIN'
self.result = {}
self.domainlist = None
self.IP2Loc = IP2Location.IP2Location()
```

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:28-37]()

### Database Structure

| Database File | Format | Purpose | Update Method |
|--------------|--------|---------|---------------|
| `malwaredomainlist` | CSV: `"field1","domain_or_url","ip","field4","desc","field6"` | Historical malware domains with metadata | Static file (manual updates) |
| `maltrail-malware-domains.txt` | Plain text (one domain per line) | Active malware domains from Maltrail project | Auto-update from `MALTRAIL_DB_URL` |
| `IP2LOCATION-LITE-DB5.IPV6.BIN` | Binary IP2Location format | IP to country/region/city mapping | Manual update (IP2Location database) |

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:31-34]()

### Scan Execution Flow

```mermaid
flowchart TD
    Start["scan(checksum, urls)"] --> CheckEnabled{"settings_enabled<br/>DOMAIN_MALWARE_SCAN?"}
    
    CheckEnabled -->|No| LogDisabled["logger.info:<br/>Domain Malware check disabled"]
    LogDisabled --> ReturnEmpty["return empty result dict"]
    
    CheckEnabled -->|Yes| AppendStatus["append_scan_status:<br/>Performing Malware check"]
    AppendStatus --> LowerUrls["urls = [u.lower() for u in urls]"]
    LowerUrls --> ExtractDomains["self.domainlist = get_domains(urls)"]
    
    ExtractDomains --> HasDomains{domainlist<br/>not empty?}
    HasDomains -->|No| LogNoDomains["logger.info:<br/>No domains found"]
    HasDomains -->|Yes| LogCount["logger.info:<br/>Analyzing N domains"]
    
    LogNoDomains --> ReturnEmpty
    LogCount --> Update["self.update()"]
    
    Update --> MalwareCheck["self.malware_check()"]
    MalwareCheck --> MaltrailCheck["self.maltrail_check()"]
    MaltrailCheck --> Geolocation["self.gelocation()"]
    
    Geolocation --> CountMalicious["Count domains where<br/>result[domain]['bad'] == 'yes'"]
    CountMalicious --> LogResults["logger.info:<br/>N malicious domains found"]
    LogResults --> ReturnResults["return self.result"]
```

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:209-242]()

### Domain Extraction Pipeline

The domain extraction process uses helper functions at [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:245-319]():

```mermaid
flowchart LR
    subgraph "get_domains(urls)"
        Input["URLs list"] --> Loop["For each URL"]
        Loop --> Parse["urlparse(url)<br/>extract hostname"]
        Parse --> Sanitize["sanitize_domain()"]
        Sanitize --> Verify["verify_domain()"]
        Verify -->|Valid| AddSet["Add to domains set"]
        Verify -->|Invalid| Skip["Skip"]
        AddSet --> Next["Next URL"]
        Skip --> Next
        Next -->|More URLs| Loop
        Next -->|Done| Return["return domains"]
    end
    
    subgraph "sanitize_domain(domain)"
        S1["Split on underscore,<br/>take first part"]
        S1 --> S2["Remove non-alphanumeric<br/>except dot and hyphen"]
        S2 --> S3["Strip leading/trailing<br/>hyphens recursively"]
    end
    
    subgraph "verify_domain(domain)"
        V1{len > 2?}
        V1 -->|Yes| V2{contains dot?}
        V2 -->|Yes| V3{not ends with dot?}
        V3 -->|Yes| V4{contains alphanumeric?}
        V4 -->|Yes| Valid["return True"]
        V1 -->|No| Invalid
        V2 -->|No| Invalid
        V3 -->|No| Invalid
        V4 -->|No| Invalid["return False"]
    end
```

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:247-319]()

### Malware Database Checking

#### malwaredomainlist Check

The `malware_check()` method at [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:110-155]() processes the CSV database:

```mermaid
flowchart TD
    Start["malware_check()"] --> CheckFile{malwaredomainlist<br/>exists and<br/>readable?}
    
    CheckFile -->|No| LogError["logger.warning/error"]
    LogError --> Return["return"]
    
    CheckFile -->|Yes| ReadFile["Open file with UTF-8,<br/>errors='ignore'"]
    ReadFile --> ParseLines["entry_list = flip.readlines()"]
    
    ParseLines --> CheckEmpty{entry_list<br/>not empty?}
    CheckEmpty -->|No| LogEmpty["logger.warning:<br/>Database is empty"]
    LogEmpty --> Return
    
    CheckEmpty -->|Yes| LoopEntries["For each entry"]
    LoopEntries --> SplitEntry["enlist = entry.split('\",\"')"]
    SplitEntry --> CheckFields{len(enlist) > 5?}
    
    CheckFields -->|No| NextEntry
    CheckFields -->|Yes| BuildDict["Create details_dict:<br/>domain_or_url = enlist[1]<br/>ip = enlist[2]<br/>desc = enlist[4]<br/>bad = 'yes'"]
    
    BuildDict --> CheckMatch["For each domain in domainlist:<br/>Check if matches"]
    CheckMatch --> IsMatch{Match found?}
    IsMatch -->|Yes| SetResult["self.result[domain] = details_dict"]
    IsMatch -->|No| NextEntry["Next entry"]
    SetResult --> NextEntry
    NextEntry -->|More| LoopEntries
    NextEntry -->|Done| Return
```

Matching logic at [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:142-147]():

```python
dmn_neturl = get_netloc(dmn_url)
if (((dmn_neturl == domain or dmn_neturl == domain[4:])
        and (len(dmn_url) > 1))
        or details_dict['ip'].startswith(domain)):
    self.result[domain] = details_dict
```

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:110-155]()

#### Maltrail Check

The `maltrail_check()` method at [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:157-195]() uses simpler line-based matching:

```mermaid
flowchart TD
    Start["maltrail_check()"] --> CheckFile{maltrail DB<br/>exists and<br/>readable?}
    
    CheckFile -->|No| LogError["logger.warning/error"]
    LogError --> Return["return"]
    
    CheckFile -->|Yes| ReadFile["Open file with UTF-8"]
    ReadFile --> ParseLines["entry_list = flip.read().splitlines()"]
    
    ParseLines --> CheckEmpty{entry_list<br/>not empty?}
    CheckEmpty -->|No| LogEmpty["logger.warning:<br/>Database is empty"]
    LogEmpty --> Return
    
    CheckEmpty -->|Yes| LoopDomains["For each domain in domainlist"]
    LoopDomains --> InList{domain in<br/>entry_list?}
    
    InList -->|Yes| SetResult["self.result[domain] = {<br/>  domain_or_url: domain,<br/>  ip: 'N/A',<br/>  desc: 'Malicious Domain...',<br/>  bad: 'yes'<br/>}"]
    InList -->|No| NextDomain
    
    SetResult --> NextDomain["Next domain"]
    NextDomain -->|More| LoopDomains
    NextDomain -->|Done| Return["return"]
```

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:157-195]()

### Geolocation and OFAC Compliance

The `gelocation()` method at [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:60-108]() performs IP geolocation and sanctions checking:

```mermaid
flowchart TD
    Start["gelocation()"] --> DefineOFAC["Define OFAC list:<br/>cuba, iran, north korea,<br/>russia, syria, etc."]
    DefineOFAC --> OpenDB["IP2Loc.open(iplocbin)"]
    
    OpenDB --> LoopDomains["For each domain in domainlist"]
    LoopDomains --> CheckExists{domain in<br/>self.result?}
    
    CheckExists -->|No| TagGood["self.result[domain] = {<br/>  'bad': 'no'<br/>}"]
    CheckExists -->|Yes| ResolveIP
    TagGood --> ResolveIP["Try:<br/>ip = gethostbyname(domain)"]
    
    ResolveIP --> HasIP{IP resolved?}
    HasIP -->|No| SetNullGeo["self.result[domain]['geolocation'] = None"]
    HasIP -->|Yes| GetGeo["rec = IP2Loc.get_all(ip)"]
    
    GetGeo --> StoreGeo["self.result[domain]['geolocation'] = rec.__dict__"]
    StoreGeo --> ExtractLoc["Extract:<br/>country = rec.country_long<br/>region = rec.region<br/>city = rec.city"]
    
    ExtractLoc --> CheckOFAC{"country.lower() in ofac_list<br/>OR region.lower() in ofac_list<br/>OR city.lower() in ofac_list?"}
    
    CheckOFAC -->|Yes| SetOFACTrue["self.result[domain]['ofac'] = True"]
    CheckOFAC -->|No| SetOFACFalse["self.result[domain]['ofac'] = False"]
    
    SetOFACTrue --> NextDomain
    SetOFACFalse --> NextDomain
    SetNullGeo --> NextDomain["Next domain"]
    
    NextDomain -->|More| LoopDomains
    NextDomain -->|Done| CloseDB["Finally:<br/>IP2Loc.close()"]
```

**OFAC Sanctions List** at [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:63-75]():

```python
ofac_list = {
    'cuba', 'iran', 'north korea',
    'russia', 'syria', 'balkans',
    'belarus', 'myanmar', 'congo',
    'ethiopia', 'hong kong', 'iraq',
    'lebanon', 'libya', 'sudan',
    'venezuela', 'yemen', 'zimbabwe',
    'crimea', 'donetsk', 'luhansk',
    # ... additional countries/regions
}
```

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:60-108]()

### Database Update Mechanism

```mermaid
sequenceDiagram
    participant Scan as "scan()"
    participant Update as "update()"
    participant Check as "update_maltrail_db()"
    participant Util as "update_local_db()"
    participant Remote as "MALTRAIL_DB_URL"
    participant File as "maltrail file"
    
    Scan->>Update: self.update()
    Update->>Update: is_internet_available()
    
    alt Internet Available
        Update->>Update: logger.info: Checking for updates
        Update->>Check: update_maltrail_db()
        Check->>Util: update_local_db('Maltrail',<br/>MALTRAIL_DB_URL, mal_db)
        
        Util->>Remote: HTTP HEAD: check Last-Modified
        
        alt DB Modified
            Util->>Remote: HTTP GET: download new DB
            Remote-->>Util: response bytes
            Util->>Util: Validate: len(lines) > 100
            
            alt Valid
                Util->>File: Write response to file
                Util-->>Check: DB updated
                Check->>Check: logger.info: Updating Maltrail Database
            else Invalid
                Check->>Check: logger.warning: Unable to Update
            end
        else DB Current
            Util-->>Check: No update needed
        end
    else No Internet
        Update->>Update: logger.warning: Internet not available
    end
```

The `update_maltrail_db()` method at [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:39-58]():

```python
def update_maltrail_db(self):
    try:
        mal_db = self.maltrail
        resp = update_local_db(
            'Maltrail',
            settings.MALTRAIL_DB_URL, mal_db)
        if not resp:
            return
        # DB needs update
        lines = resp.decode('utf-8', 'ignore').splitlines()
        if len(lines) > 100:
            logger.info('Updating Maltrail Database')
            with open(mal_db, 'wb') as wfp:
                wfp.write(resp)
        else:
            logger.warning('Unable to Update Maltrail DB')
```

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:39-58](), [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:197-207]()

### Result Structure

The `scan()` method returns a dictionary with domain analysis results:

```python
{
    'malicious.example': {
        'bad': 'yes',
        'domain_or_url': 'malicious.example',
        'ip': '192.0.2.1',
        'desc': 'Malware distribution site',
        'geolocation': {
            'country_short': 'US',
            'country_long': 'United States',
            'region': 'California',
            'city': 'San Francisco',
            'latitude': 37.7749,
            'longitude': -122.4194
        },
        'ofac': False
    },
    'clean.example': {
        'bad': 'no',
        'geolocation': {...},
        'ofac': False
    }
}
```

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:79-103]()

## Tracker Detection

Tracker detection identifies privacy-invasive third-party libraries and SDKs embedded in applications. While the implementation details are not in the provided files, the architecture indicates integration with the Exodus Privacy database for signature-based detection.

### Common Tracker Categories

| Category | Examples | Detection Method |
|----------|----------|------------------|
| **Advertising** | Google AdMob, Facebook Audience Network | Package name signatures |
| **Analytics** | Google Analytics, Mixpanel, Firebase Analytics | Library signatures |
| **Attribution** | AppsFlyer, Adjust, Kochava | SDK signatures |
| **Crash Reporting** | Crashlytics, Sentry | Framework detection |
| **Social Media** | Facebook SDK, Twitter Kit | Library identification |

### Integration Points

Tracker detection operates on:
- **Android**: Package names extracted from APK (`com.google.android.gms.ads`, etc.)
- **iOS**: Framework and library names from IPA bundles
- **Native Libraries**: SO/DYLIB file analysis for embedded SDKs

Results are aggregated with other malware findings in the final static analysis report.

Sources: Based on architecture diagrams and system context

## Configuration Settings

### VirusTotal Configuration

Configure in MobSF settings file:

```python
VIRUS_TOTAL_BASE_URL = 'https://www.virustotal.com/vtapi/v2/file/'
VT_API_KEY = ''  # Set your API key
VT_UPLOAD = False  # Enable file uploads
```

### Domain Malware Configuration

```python
SIGNATURE_DIR = Path('~/.MobSF/signatures/')
MALTRAIL_DB_URL = 'https://raw.githubusercontent.com/...'
DOMAIN_MALWARE_SCAN = True  # Enable domain scanning
```

### Upstream Proxy Support

Both VirusTotal and domain checking support proxy configuration:

```python
MOBSF_UPSTREAM_PROXY_ENABLED = True
MOBSF_UPSTREAM_PROXY_TYPE = 'http'  # or 'https'
MOBSF_UPSTREAM_PROXY_IP = '127.0.0.1'
MOBSF_UPSTREAM_PROXY_PORT = 3128
MOBSF_UPSTREAM_PROXY_SSL_VERIFY = True
```

The `upstream_proxy()` utility at [mobsf/MalwareAnalyzer/views/VirusTotal.py:42]() and [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:19]() returns `(proxies, verify)` tuples for `requests` library integration.

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:24-25](), [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:14-23]()

## Security Considerations

### API Key Protection

- VirusTotal API keys stored in `settings.VT_API_KEY` have rate limits
- 403 responses logged as generic errors to avoid key exposure
- Keys should be environment variables in production deployments

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:19-21](), [mobsf/MalwareAnalyzer/views/VirusTotal.py:55-60]()

### File Size Validation

VirusTotal public API enforces 32MB limit:

```python
if file_size(file_path) > 31:
    logger.warning('VirusTotal Public API does not support files above 32 MB')
    return None
```

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:89-92]()

### Domain Validation

Multi-layer validation prevents false positives:

1. **URL Parsing**: `urlparse()` extracts hostnames safely
2. **Sanitization**: RFC1034 compliance via `sanitize_domain()`
3. **Verification**: Length, format, and character validation
4. **Lowercase Normalization**: Case-insensitive matching

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:247-296]()

### Error Handling

Comprehensive exception handling:

- **File I/O**: `FileNotFoundError`, `PermissionError`, `IOError`
- **Network**: Connection timeouts, proxy errors
- **DNS**: `gaierror` for unresolvable domains
- **API**: HTTP status code validation

All errors logged with `logger.exception()` and reported via `append_scan_status()`.

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:148-155](), [mobsf/MalwareAnalyzer/views/VirusTotal.py:62-78]()

## Scan Status Tracking

Both malware detection components provide real-time feedback during analysis using `append_scan_status(checksum, message, error=None)`:

### VirusTotal Status Messages

```python
append_scan_status(file_hash, 'VirusTotal: Check for existing report')
append_scan_status(file_hash, 'VirusTotal: file upload')
append_scan_status(file_hash, f'VirusTotal: {report["verbose_msg"]}')
```

Sources: [mobsf/MalwareAnalyzer/views/VirusTotal.py:144-162]()

### Domain Check Status Messages

```python
append_scan_status(checksum, 'Performing Malware check on extracted domains')
append_scan_status(checksum, 'Domain malware check failed', repr(exp))
```

Sources: [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py:215-240]()

These status updates appear in the web UI during asynchronous scans and are useful for monitoring analysis progress and debugging failures.

---

# Page: Firebase and External Service Analysis

# Firebase and External Service Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-compose_swarm.yml](docker/docker-compose_swarm.yml)
- [docker/nginx.conf](docker/nginx.conf)
- [manage.py](manage.py)
- [mobsf/DynamicAnalyzer/tools/webproxy.py](mobsf/DynamicAnalyzer/tools/webproxy.py)
- [mobsf/DynamicAnalyzer/views/android/frida_server_download.py](mobsf/DynamicAnalyzer/views/android/frida_server_download.py)
- [mobsf/MalwareAnalyzer/views/VirusTotal.py](mobsf/MalwareAnalyzer/views/VirusTotal.py)
- [mobsf/MobSF/tools_download.py](mobsf/MobSF/tools_download.py)
- [mobsf/StaticAnalyzer/views/android/playstore.py](mobsf/StaticAnalyzer/views/android/playstore.py)
- [mobsf/StaticAnalyzer/views/common/firebase.py](mobsf/StaticAnalyzer/views/common/firebase.py)
- [mobsf/StaticAnalyzer/views/ios/appstore.py](mobsf/StaticAnalyzer/views/ios/appstore.py)
- [mobsf/StaticAnalyzer/views/ios/icon_analysis.py](mobsf/StaticAnalyzer/views/ios/icon_analysis.py)
- [scripts/clean.bat](scripts/clean.bat)
- [scripts/clean.sh](scripts/clean.sh)
- [scripts/update_android_permissions.py](scripts/update_android_permissions.py)

</details>



## Purpose and Scope

This document describes MobSF's external service analysis capabilities, which enrich static analysis results by querying live external APIs. The system performs Firebase security checks (open database detection and Remote Config status) and fetches application metadata from the Google Play Store and Apple iTunes Store.

For static analysis workflows that invoke these checks, see page 2. For malware domain checking and tracker detection, see page 2.4.

---

## Firebase Analysis

MobSF automatically detects and analyzes Firebase configurations in mobile applications, identifying potential security vulnerabilities in Firebase Realtime Database and Remote Config setups.

### Analysis Entry Point

Firebase analysis is triggered during static analysis through the `firebase_analysis` function, which coordinates two primary checks:

```mermaid
graph TB
    CodeAnalysis["Code Analysis<br/>(SAST/URL Extraction)"] --> FirebaseAnalysis["firebase_analysis()<br/>firebase.py:63-77"]
    
    FirebaseAnalysis --> DBCheck["firebase_db_check()<br/>firebase.py:112-145"]
    FirebaseAnalysis --> RemoteConfigCheck["firebase_remote_config()<br/>firebase.py:148-222"]
    
    DBCheck --> URLExtraction["Extract URLs from<br/>code_an_dic['urls_list']"]
    URLExtraction --> FilterFirebase["Filter .firebaseio.com URLs"]
    FilterFirebase --> OpenFirebase["open_firebase()<br/>firebase.py:80-109"]
    
    OpenFirebase --> ValidateHost["valid_host()<br/>Check URL validity"]
    ValidateHost --> TestAccess["HTTP GET /.json<br/>(200 = Open Database)"]
    
    RemoteConfigCheck --> ExtractCreds["Extract Firebase Credentials<br/>code_an_dic['firebase_creds']"]
    ExtractCreds --> BuildURL["Construct Remote Config URL<br/>firebaseremoteconfig.googleapis.com"]
    BuildURL --> TestConfig["HTTP POST with<br/>google_api_key + google_app_id"]
    
    TestAccess --> GenerateFindings["Generate Security Findings"]
    TestConfig --> GenerateFindings
    
    GenerateFindings --> ReturnResults["Return findings list<br/>(title, severity, description)"]
```

**Sources:** [mobsf/StaticAnalyzer/views/common/firebase.py:63-77](), [mobsf/StaticAnalyzer/views/common/firebase.py:80-109]()

### Firebase Database Security Check

The `firebase_db_check` function scans for Firebase Realtime Database URLs and tests their security configuration:

| Function | Purpose | Finding Type |
|----------|---------|--------------|
| `firebase_db_check` | Iterates through extracted URLs to identify `.firebaseio.com` endpoints | Generates findings for each detected Firebase DB |
| `open_firebase` | Tests if database allows unauthenticated access via `GET /.json` | Returns (url, is_open) tuple |
| URL validation | Uses `valid_host` and `urlparse` to ensure valid Firebase URLs | Rejects malformed or non-Firebase URLs |

The security test constructs a base URL by appending `/.json` to the Firebase database URL and performs an HTTP GET request. A 200 status code indicates the database is publicly accessible without authentication:

```mermaid
sequenceDiagram
    participant Scanner as Static Analysis
    participant FB as firebase_db_check
    participant Open as open_firebase
    participant Net as HTTP Client
    participant FBServer as Firebase Server
    
    Scanner->>FB: code_an_dic with urls_list
    FB->>FB: Filter .firebaseio.com URLs
    
    loop For each Firebase URL
        FB->>Open: open_firebase(checksum, url)
        Open->>Open: valid_host(url)<br/>Check URL validity
        Open->>Open: urlparse(url)<br/>Extract netloc
        Open->>Open: Construct {scheme}://{netloc}/.json
        
        Open->>Net: upstream_proxy('https')<br/>Get proxy config
        Open->>FBServer: GET base_url (5s timeout)
        FBServer-->>Open: HTTP Status Code
        
        alt Status == 200
            Open-->>FB: (base_url, True)<br/>Database is OPEN
            FB->>FB: Create HIGH severity finding
        else Status != 200
            Open-->>FB: (url, False)<br/>Database exists
            FB->>FB: Create INFO severity finding
        end
    end
    
    FB-->>Scanner: List of findings
```

**Sources:** [mobsf/StaticAnalyzer/views/common/firebase.py:112-145](), [mobsf/StaticAnalyzer/views/common/firebase.py:80-109]()

### Firebase Remote Config Detection

Firebase Remote Config allows dynamic modification of app behavior without requiring updates. MobSF checks if Remote Config is enabled and accessible:

**Credential Extraction:**
The analysis requires two Firebase credentials extracted during code analysis:
- `google_api_key`: API key for Firebase services
- `google_app_id`: Application identifier in format `{platform}:{project_id}:{app_id}`

**Remote Config Endpoint Construction:**
1. Extract `project_id` from `google_app_id` (split by `:`, index 1)
2. Validate `project_id` is numeric
3. Construct URL: `https://firebaseremoteconfig.googleapis.com/v1/projects/{project_id}/namespaces/firebase:fetch?key={google_api_key}`

**Testing Process:**
```python
# Request body structure (firebase.py:173-176)
body = {
    'appId': google_app_id,
    'appInstanceId': 'required_but_unused_value',
}
# POST request with JSON body
```

**Finding Classification:**

| Response | State | Severity | Interpretation |
|----------|-------|----------|----------------|
| 200 + `state: "NO_TEMPLATE"` | `firebase_remote_config_disabled` | `SECURE` | Remote Config not configured |
| 200 + other state | `firebase_remote_config_enabled` | `WARNING` | Remote Config active; review configurations |
| Non-200 status | `firebase_remote_config_disabled` | `SECURE` | Remote Config likely disabled |
| Exception | `firebase_remote_config_failed` | `INFO` | Check failed; manual verification needed |

**Sources:** [mobsf/StaticAnalyzer/views/common/firebase.py:148-222]()

### Firebase Findings Structure

All Firebase findings follow a standardized format defined in `FIREBASE_FINDINGS` dictionary:

```python
# Firebase finding template (firebase.py:19-60)
{
    'title': str,           # Human-readable title
    'severity': str,        # 'high', 'warning', 'info', 'secure'
    'description': str,     # Detailed description with format placeholders
}
```

Example finding for open database:
```python
{
    'title': 'Open Firebase database',
    'severity': 'high',
    'description': 'The Firebase database at https://example.firebaseio.com/.json '
                   'is exposed to internet without any authentication'
}
```

**Sources:** [mobsf/StaticAnalyzer/views/common/firebase.py:19-60]()

---

## App Store Metadata Enrichment

MobSF enriches analysis results by fetching application metadata from official app stores, providing context about the app's public presence, developer information, and user ratings.

### Google Play Store Integration

The Play Store integration provides metadata for Android applications using the `google-play-scraper` library:

```mermaid
graph TB
    AndroidAnalysis["Android Static Analysis"] --> GetAppDetails["get_app_details()<br/>playstore.py:20-62"]
    
    GetAppDetails --> CheckReachable["Check Play Store Reachability<br/>GET settings.PLAYSTORE"]
    CheckReachable --> ReachableCheck{Store<br/>Reachable?}
    
    ReachableCheck -->|No| SkipLookup["Skip Play Store lookup<br/>Log warning"]
    
    ReachableCheck -->|Yes| ExtractPackage["Extract Package Name"]
    ExtractPackage --> PackageSource{Package<br/>Source?}
    
    PackageSource -->|Manifest| UseManifestPkg["man_data['packagename']"]
    PackageSource -->|APK Features| UseApkPkg["app_dic['apk_features']['package']"]
    
    UseManifestPkg --> Scrape["app(package_id)<br/>google_play_scraper"]
    UseApkPkg --> Scrape
    
    Scrape --> ScrapResult{Success?}
    ScrapResult -->|Yes| ProcessData["Process Response:<br/>- Remove descriptionHTML<br/>- Remove comments<br/>- Parse description HTML"]
    ScrapResult -->|No| FallbackAppMonsta["app_search()<br/>playstore.py:64-113"]
    
    ProcessData --> StoreResult["app_dic['playstore'] = det"]
    FallbackAppMonsta --> CheckAPIKey{APPMONSTA_API<br/>configured?}
    
    CheckAPIKey -->|No| StoreError["Store error: True"]
    CheckAPIKey -->|Yes| QueryAppMonsta["GET settings.APPMONSTA_URL<br/>/{app_id}.json?country=US"]
    
    QueryAppMonsta --> ParseAppMonsta["Parse AppMonsta Response:<br/>Map to standard format"]
    ParseAppMonsta --> StoreResult
    StoreError --> StoreResult
    
    StoreResult --> UpdateAppDict["Update app_dic with metadata"]
```

**Sources:** [mobsf/StaticAnalyzer/views/android/playstore.py:20-62](), [mobsf/StaticAnalyzer/views/android/playstore.py:64-113]()

### Google Play Store Data Fields

The `get_app_details` function populates the `app_dic['playstore']` dictionary with the following fields:

| Field | Description | Source |
|-------|-------------|--------|
| `error` | Boolean indicating if fetch failed | Both |
| `title` | Application name | Play Store / AppMonsta |
| `description` | App description (HTML stripped) | Play Store / AppMonsta |
| `score` | Average user rating | `averageUserRating` / `all_rating` |
| `installs` | Install count or range | `installs` / `downloads` |
| `price` | App price (0 for free) | `price` |
| `androidVersionText` | Minimum Android version | `androidVersionText` / `requires_os` |
| `genre` | App category/genre | `genre` |
| `url` | Play Store URL | `url` / `store_url` |
| `developer` | Developer name | `developer` / `publisher_name` |
| `developerId` | Developer identifier | `developerId` / `publisher_id` |
| `developerAddress` | Developer physical address | `developerAddress` / `publisher_address` |
| `developerWebsite` | Developer website URL | `developerWebsite` / `publisher_url` |
| `developerEmail` | Developer contact email | `developerEmail` / `publisher_email` |
| `released` | Release date | `released` / `release_date` |
| `privacyPolicy` | Privacy policy URL | `privacyPolicy` / `privacy_url` |

**AppMonsta Fallback:**
When Play Store scraping fails (network issues, package not found, or rate limiting), MobSF attempts to fetch data from AppMonsta API if `settings.APPMONSTA_API` is configured. The authentication uses HTTP Basic Auth with the API key as username and 'X' as password.

**Sources:** [mobsf/StaticAnalyzer/views/android/playstore.py:64-113]()

### Apple App Store Integration

iOS applications are enriched with metadata from the iTunes Search API:

```mermaid
graph LR
    IOSAnalysis["iOS Static Analysis"] --> AppSearch["app_search()<br/>appstore.py:16-65"]
    
    AppSearch --> ConstructURL["Build iTunes API URL<br/>settings.ITUNES_URL"]
    ConstructURL --> QueryParams["Query Parameters:<br/>?bundleId={app_id}<br/>&country=us<br/>&entity=software"]
    
    QueryParams --> HTTPRequest["GET Request<br/>with upstream_proxy"]
    HTTPRequest --> ParseResponse{results<br/>present?}
    
    ParseResponse -->|Yes| ExtractFirst["resp['results'][0]"]
    ParseResponse -->|No| ReturnError["Return {'error': True}"]
    
    ExtractFirst --> MapFields["Map iTunes Fields:<br/>- features<br/>- artworkUrl512<br/>- artistId/Name<br/>- bundleId<br/>- description<br/>- price<br/>- averageUserRating"]
    
    MapFields --> ReturnDetails["Return app details dict"]
    ReturnError --> End["End"]
    ReturnDetails --> End
```

**iTunes API Response Mapping:**

| MobSF Field | iTunes API Field | Type |
|-------------|------------------|------|
| `features` | `features` | List |
| `icon` | `artworkUrl512` / `artworkUrl100` / `artworkUrl60` | String (URL) |
| `developer_id` | `artistId` | Integer |
| `developer` | `artistName` | String |
| `developer_url` | `artistViewUrl` | String (URL) |
| `developer_website` | `sellerUrl` | String (URL) |
| `supported_devices` | `supportedDevices` | List |
| `title` | `trackName` | String |
| `app_id` | `bundleId` | String |
| `category` | `genres` | List |
| `description` | `description` | String |
| `price` | `price` | Number |
| `itunes_url` | `trackViewUrl` | String (URL) |
| `score` | `averageUserRating` | Number |

**Sources:** [mobsf/StaticAnalyzer/views/ios/appstore.py:16-65]()

---

## Integration Architecture

### Proxy and Network Configuration

All external service integrations support upstream proxy configuration through the `upstream_proxy` utility:

```mermaid
graph TB
    ExternalCall["External Service Call<br/>(Firebase/Play Store/App Store)"] --> UpstreamProxy["upstream_proxy(protocol)<br/>MobSF.utils"]
    
    UpstreamProxy --> CheckEnabled{MOBSF_UPSTREAM_PROXY_ENABLED<br/>environment variable}
    
    CheckEnabled -->|No| SystemProxy["Check system proxies<br/>(http_proxy, https_proxy)"]
    SystemProxy --> ReturnConfig["Return (proxies, verify)"]
    
    CheckEnabled -->|Yes| ReadConfig["Read proxy configuration:<br/>- PROXY_USERNAME<br/>- PROXY_PASSWORD<br/>- PROXY_TYPE<br/>- PROXY_IP<br/>- PROXY_PORT"]
    
    ReadConfig --> DockerCheck{MOBSF_PLATFORM<br/>== 'docker'?}
    
    DockerCheck -->|Yes & IP is localhost| TranslateIP["Translate IP:<br/>127.0.0.1 → host.docker.internal"]
    DockerCheck -->|No| ConstructURL["Construct proxy URL"]
    TranslateIP --> ConstructURL
    
    ConstructURL --> CheckAuth{Credentials<br/>provided?}
    CheckAuth -->|Yes| AuthURL["proxy_type://user:pass@ip:port"]
    CheckAuth -->|No| NoAuthURL["proxy_type://ip:port"]
    
    AuthURL --> SetProxies["proxies = {'http': url, 'https': url}"]
    NoAuthURL --> SetProxies
    
    SetProxies --> SSLVerify["Read PROXY_SSL_VERIFY<br/>(default: True)"]
    SSLVerify --> ReturnConfig
    
    ReturnConfig --> UsageFirebase["Firebase:<br/>requests.get/post(proxies, verify)"]
    ReturnConfig --> UsagePlayStore["Play Store:<br/>requests.get(proxies, verify)"]
    ReturnConfig --> UsageAppStore["App Store:<br/>requests.get(proxies, verify)"]
```

**Configuration Environment Variables:**

| Variable | Purpose | Default |
|----------|---------|---------|
| `MOBSF_UPSTREAM_PROXY_ENABLED` | Enable upstream proxy | `False` |
| `MOBSF_UPSTREAM_PROXY_TYPE` | Protocol (http/https/socks5) | `http` |
| `MOBSF_UPSTREAM_PROXY_IP` | Proxy server IP | `127.0.0.1` |
| `MOBSF_UPSTREAM_PROXY_PORT` | Proxy server port | `3128` |
| `MOBSF_UPSTREAM_PROXY_USERNAME` | Authentication username | None |
| `MOBSF_UPSTREAM_PROXY_PASSWORD` | Authentication password | None |
| `MOBSF_UPSTREAM_PROXY_SSL_VERIFY` | Verify SSL certificates | `True` |

**Sources:** [mobsf/MobSF/utils.py]() (referenced in all integration files)

### Status Tracking and Error Handling

All external service operations report progress and errors through the `append_scan_status` utility:

```python
# Usage pattern in firebase.py:66-69
logger.info('Starting Firebase Analysis')
append_scan_status(checksum, 'Starting Firebase Analysis')

# Error handling in playstore.py:59-61
except Exception:
    det = app_search(checksum, package_id)
app_dic['playstore'] = det

# Status update in appstore.py:18-20
msg = f'Fetching Details from App Store: {app_id}'
logger.info(msg)
append_scan_status(checksum, msg)
```

The status tracking enables real-time progress monitoring in the web UI and provides detailed error context when external services fail.

**Sources:** [mobsf/StaticAnalyzer/views/common/firebase.py:66](), [mobsf/StaticAnalyzer/views/android/playstore.py:48-50](), [mobsf/StaticAnalyzer/views/ios/appstore.py:18-20]()

### Integration Points in Analysis Pipeline

External service checks integrate at specific points in the static analysis workflow:

**Integration Points Across Static Analysis**

```mermaid
graph LR
    StaticAnalysis["Static Analysis Entry Point"] --> CodeAnalysis["Code Analysis\n(Extract URLs, credentials)"]

    CodeAnalysis --> FirebaseCheck["firebase_analysis()\nfirebase.py"]
    CodeAnalysis --> PlatformBranch{"Platform?"}

    PlatformBranch -->|"Android"| PlayStoreCheck["get_app_details()\nplaystore.py"]
    PlatformBranch -->|"iOS"| AppStoreCheck["app_search()\nappstore.py"]

    FirebaseCheck --> AggregateFindings["Aggregate Results"]
    PlayStoreCheck --> AggregateFindings
    AppStoreCheck --> AggregateFindings

    AggregateFindings --> ReportGeneration["Report Generation\nHTML/PDF/JSON"]
```

Each check has independent exception handling so that a failure in one service (e.g., Play Store unreachable) does not abort the rest of the analysis. All network calls apply a 5-second timeout.

Sources: [mobsf/StaticAnalyzer/views/common/firebase.py:63-77](), [mobsf/StaticAnalyzer/views/android/playstore.py:20-62](), [mobsf/StaticAnalyzer/views/ios/appstore.py:16-65]()

### Configuration Settings

External service integrations are controlled by Django settings:

| Setting | Purpose | File Location |
|---------|---------|---------------|
| `PLAYSTORE` | Google Play Store base URL for reachability check | settings.py |
| `APPMONSTA_API` | AppMonsta API key for fallback | settings.py |
| `APPMONSTA_URL` | AppMonsta API endpoint | settings.py |
| `ITUNES_URL` | iTunes Search API endpoint | settings.py |
| `FRIDA_SERVER` | Frida server release URL | settings.py |
| `VIRUS_TOTAL_BASE_URL` | VirusTotal API base URL | settings.py |
| `VT_API_KEY` | VirusTotal API key | settings.py |
| `VT_UPLOAD` | Enable file upload to VirusTotal | settings.py |

**Sources:** Referenced in [mobsf/StaticAnalyzer/views/android/playstore.py:32](), [mobsf/StaticAnalyzer/views/ios/appstore.py:21]()

---

# Page: Asynchronous Analysis

# Asynchronous Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/views/common/shared.py](mobsf/DynamicAnalyzer/views/common/shared.py)
- [mobsf/StaticAnalyzer/views/android/apk.py](mobsf/StaticAnalyzer/views/android/apk.py)
- [mobsf/StaticAnalyzer/views/common/async_task.py](mobsf/StaticAnalyzer/views/common/async_task.py)
- [mobsf/StaticAnalyzer/views/ios/ipa.py](mobsf/StaticAnalyzer/views/ios/ipa.py)
- [mobsf/templates/general/tasks.html](mobsf/templates/general/tasks.html)

</details>



## Purpose and Overview

The Asynchronous Analysis system in Mobile Security Framework (MobSF) enables processing of time-intensive mobile app analysis tasks in the background. This allows users to upload multiple apps for scanning without waiting for each analysis to complete before submitting the next one. This page covers the architecture, implementation, and flow of the asynchronous analysis system, including how tasks are queued, tracked, and executed.

For details about the specific static analysis techniques implemented within these asynchronous tasks, see [Static Analysis](#2) and its subpages.

Sources: [mobsf/StaticAnalyzer/views/common/async_task.py:1-7]()

## System Architecture

The asynchronous analysis system in MobSF uses Django Q, a task queueing library, to handle background processing. The system is designed to manage task execution, tracking, and status reporting efficiently.

Here's a diagram showing the architecture of the asynchronous analysis system:

```mermaid
flowchart TD
    User("User/API Client") -->|"Upload App"| WebUI("Web UI / REST API")
    WebUI -->|"Check for duplicates"| AsyncAnalysis("async_analysis()")
    AsyncAnalysis -->|"Queue task"| DjangoQ("Django Q Task Queue")
    AsyncAnalysis -->|"Create record"| EnqueuedTaskDB[("EnqueuedTask DB")]
    AsyncAnalysis -->|"Return task ID"| WebUI
    
    DjangoQ -->|"Execute"| AnalysisTasks("Analysis Tasks")
    AnalysisTasks -->|"mark_task_started()"| EnqueuedTaskDB
    AnalysisTasks -->|"Process app"| StaticAnalysis("Static Analysis Engine")
    AnalysisTasks -->|"mark_task_completed()"| EnqueuedTaskDB
    
    User -->|"View status"| TasksList("Tasks List View")
    TasksList -->|"Query task status"| EnqueuedTaskDB
    
    TimeoutSignal("Timeout Signal") -->|"Update status"| EnqueuedTaskDB
    StaticAnalysis -->|"Store results"| AnalysisDB[("StaticAnalyzerAndroid/iOS DB")]
    
    AnalysisDB -->|"View results"| ReportView("Analysis Report View")
    User -->|"View results"| ReportView
```

### Key Components:

1. **Entry Point**: The `async_analysis()` function which initiates asynchronous tasks
2. **Task Queue**: Django Q for queuing and executing tasks
3. **Database Models**: 
   - `EnqueuedTask`: Stores task status and metadata
   - `RecentScansDB`: Contains information about completed scans
4. **Task Status Management**: Functions to mark tasks as started and completed
5. **Task List View**: Interface for users to monitor task status

Sources: [mobsf/StaticAnalyzer/views/common/async_task.py:17-30](), [mobsf/StaticAnalyzer/views/common/async_task.py:49-125]()

## Task Lifecycle

The following diagram illustrates the lifecycle of an asynchronous analysis task:

```mermaid
stateDiagram-v2
    [*] --> Validation: async_analysis() called
    Validation --> AlreadyCompleted: Scan already completed recently
    Validation --> AlreadyQueued: Task already in queue
    Validation --> QueueTask: Valid new task
    
    AlreadyCompleted --> [*]: Return to user
    AlreadyQueued --> [*]: Return to user
    
    QueueTask --> Queued: Task added to Django Q
    Queued --> Starting: Task picked by worker
    Starting --> InProgress: mark_task_started()
    InProgress --> Analyzing: Analysis running
    
    Analyzing --> Success: Analysis completes
    Analyzing --> Failed: Error in analysis
    Analyzing --> Timeout: Task exceeds timeout
    
    Success --> Completed: mark_task_completed()
    Failed --> Completed: mark_task_completed()
    Timeout --> Completed: detect_timeout()
    
    Completed --> [*]: Results available
```

### Task States:

1. **Validation**: Checks if task should be queued
2. **Queued**: Task is in the queue waiting to be processed
3. **Starting**: Task has been picked up by a worker
4. **In Progress**: Analysis is actively running
5. **Completed**: Task has finished (either success or failure)

Sources: [mobsf/StaticAnalyzer/views/common/async_task.py:49-125](), [mobsf/StaticAnalyzer/views/common/async_task.py:128-142]()

## Task Queue Management

### Duplicate Task Prevention

The system prevents duplicate scans of the same application within a configurable time period (default 60 minutes) by checking:

1. If a successful scan exists for the checksum in `RecentScansDB`
2. If a task was completed, queued, or started for the same checksum recently

```mermaid
flowchart TD
    Start -->|"Get app checksum"| CheckRecentScans
    CheckRecentScans -->|"Check RecentScansDB"| RecentScanExists
    RecentScanExists -->|"Yes"| CheckRecentCompletion
    RecentScanExists -->|"No"| CheckQueuedTasks
    
    CheckRecentCompletion -->|"Completed recently?"| CompletedRecently
    CompletedRecently -->|"Yes"| ReturnCompleted
    CompletedRecently -->|"No"| CheckQueuedTasks
    
    CheckQueuedTasks -->|"Check EnqueuedTask"| QueuedRecently
    QueuedRecently -->|"Yes"| ReturnQueued
    QueuedRecently -->|"No"| CheckStartedTasks
    
    CheckStartedTasks -->|"Started but not completed?"| StartedRecently
    StartedRecently -->|"Yes"| ReturnQueued
    StartedRecently -->|"No"| QueueTask
    
    QueueTask -->|"Add to queue"| End
    ReturnCompleted -->|"Return already completed"| End
    ReturnQueued -->|"Return already queued"| End
```

### Queue Size Management

To prevent unbounded growth of the task queue:

1. The system monitors the current number of tasks in the `EnqueuedTask` table
2. When the count exceeds `QUEUE_MAX_SIZE` (configured in settings), the oldest tasks are deleted
3. This ensures the queue remains within manageable limits

Sources: [mobsf/StaticAnalyzer/views/common/async_task.py:52-96](), [mobsf/StaticAnalyzer/views/common/async_task.py:98-108]()

## Task Status Tracking

### Task Status Database Schema

The task status is tracked in the `EnqueuedTask` model with the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| task_id | String | Unique identifier for the task |
| checksum | String | MD5 hash of the analyzed file |
| file_name | String | Name of the uploaded file |
| app_name | String | Name of the application (populated on completion) |
| created_at | DateTime | When the task was queued |
| started_at | DateTime | When the task started execution |
| completed_at | DateTime | When the task completed |
| status | String | Current status of the task |

### Status Updates

The system provides functions to update task status at different stages:

1. `mark_task_started(checksum)`: Marks tasks with the given checksum as started
2. `mark_task_completed(checksum, app_name, status)`: Updates tasks as completed with app name and status
3. `get_live_status(enq)`: Gets the current status from either the database or scan logs

Sources: [mobsf/StaticAnalyzer/views/common/async_task.py:128-152]()

## Integration with Analysis Tasks

The asynchronous system integrates with the main analysis tasks for different app types. The following diagram shows how the asynchronous analysis flow integrates with specific analysis tasks:

```mermaid
flowchart TD
    AsyncAnalysis("async_analysis()") -->|"Android APK"| ApkTask["apk_analysis_task()"]
    AsyncAnalysis -->|"Android Source"| SrcTask["src_analysis_task()"]
    AsyncAnalysis -->|"iOS IPA"| IpaTask["ipa_analysis_task()"]
    AsyncAnalysis -->|"iOS Source"| IOSTask["ios_analysis_task()"]
    
    ApkTask -->|"mark_task_started()"| ApkAnalysis["Android APK Analysis"]
    SrcTask -->|"mark_task_started()"| SrcAnalysis["Android Source Analysis"]
    IpaTask -->|"mark_task_started()"| IpaAnalysis["iOS IPA Analysis"]
    IOSTask -->|"mark_task_started()"| IOSsrcAnalysis["iOS Source Analysis"]
    
    ApkAnalysis -->|"mark_task_completed()"| CompletedTask["Task Completed"]
    SrcAnalysis -->|"mark_task_completed()"| CompletedTask
    IpaAnalysis -->|"mark_task_completed()"| CompletedTask
    IOSsrcAnalysis -->|"mark_task_completed()"| CompletedTask
```

### Analysis Task Functions

Each analysis task function follows a similar pattern:

1. Accept a `queue` parameter indicating if running asynchronously
2. Call `mark_task_started()` if in queue mode
3. Perform the actual analysis
4. Call `mark_task_completed()` with success or failure status
5. Return appropriate results based on execution mode

This pattern is implemented in:

- `apk_analysis_task()` for Android APK files
- `src_analysis_task()` for Android source code
- `ipa_analysis_task()` for iOS IPA files
- `ios_analysis_task()` for iOS source code

Sources: [mobsf/StaticAnalyzer/views/android/apk.py:145-242](), [mobsf/StaticAnalyzer/views/ios/ipa.py:167-325]()

## User Interface for Task Management

The asynchronous analysis system provides a dedicated interface for users to monitor their queued tasks. This interface is implemented in the tasks.html template and populated by the `list_tasks()` function.

### Task List View

The task list view displays:

1. Task ID and checksum
2. Filename of the analyzed app
3. Timeline information (queued, started, completed times)
4. Current status with visual indicators
5. Links to reports for completed tasks

```mermaid
sequenceDiagram
    participant User
    participant TaskUI as "Tasks Page"
    participant Server
    participant DB as "EnqueuedTask DB"
    
    User->>TaskUI: Visit /tasks
    TaskUI->>Server: GET request
    Server->>TaskUI: Render empty table
    
    TaskUI->>Server: POST list_tasks (AJAX)
    Server->>DB: Query tasks
    DB->>Server: Return task data
    Server->>TaskUI: Return JSON data
    
    TaskUI->>TaskUI: Populate table
    
    loop Every 5 seconds
        TaskUI->>Server: POST list_tasks (AJAX)
        Server->>DB: Query tasks
        DB->>Server: Return task data
        Server->>TaskUI: Return JSON data
        TaskUI->>TaskUI: Update task statuses
    end
    
    User->>TaskUI: Click "View Report" link
    TaskUI->>Server: Navigate to scan results
```

The task list is automatically refreshed every 5 seconds to show the latest status without requiring page reloads.

Sources: [mobsf/StaticAnalyzer/views/common/async_task.py:155-180](), [mobsf/templates/general/tasks.html:3-290]()

## Error Handling

### Timeout Detection

The system uses Django Q's signal system to detect tasks that exceed the maximum timeout:

1. A signal receiver `detect_timeout` listens for the `post_execute` signal
2. It checks if the task result indicates a timeout occurred
3. If a timeout is detected, it updates the task status accordingly

### Exception Handling

Each analysis task function has error handling that:

1. Catches any exceptions that occur during analysis
2. Logs the error details
3. Updates the task status to indicate failure
4. Returns appropriate error responses to the caller

This ensures that failures in one task don't affect the processing of other tasks in the queue.

Sources: [mobsf/StaticAnalyzer/views/common/async_task.py:35-46](), [mobsf/StaticAnalyzer/views/android/apk.py:238-242](), [mobsf/StaticAnalyzer/views/ios/ipa.py:231-235]()

## Configuration Options

The asynchronous analysis system can be configured through settings in the MobSF configuration:

| Setting | Default | Description |
|---------|---------|-------------|
| ASYNC_ANALYSIS | False | Enable/disable asynchronous analysis |
| ASYNC_ANALYSIS_TIMEOUT | 60 | Timeout period in minutes for duplicate detection |
| QUEUE_MAX_SIZE | 100 | Maximum number of tasks to keep in the queue |

When `ASYNC_ANALYSIS` is enabled, all analysis requests are processed asynchronously through the task queue instead of synchronously in the web request.

Sources: [mobsf/StaticAnalyzer/views/common/async_task.py:60-62](), [mobsf/StaticAnalyzer/views/common/async_task.py:100]()

## Practical Example Flow

Below is an example flow of how a complete asynchronous analysis works from the user's perspective:

1. User uploads an APK file for analysis through the web UI
2. The system checks if this APK was recently analyzed or is in the queue
3. If not already queued, the file is added to the analysis queue
4. User is redirected to the task list page
5. The APK waits in the queue until a worker is available
6. When processing begins, the task status changes to "In Progress"
7. The system performs all the static analysis steps asynchronously
8. Upon completion, the task status changes to "Success" or "Failed"
9. User can click on "View Report" to see the analysis results
10. The analysis results are the same as if the analysis was performed synchronously

This asynchronous approach significantly improves user experience when dealing with large applications or when submitting multiple applications for analysis at once.

Sources: [mobsf/StaticAnalyzer/views/android/apk.py:262-282](), [mobsf/StaticAnalyzer/views/ios/ipa.py:250-270]()

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/models.py](mobsf/StaticAnalyzer/models.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/code_analysis.py](mobsf/StaticAnalyzer/views/android/code_analysis.py)
- [mobsf/StaticAnalyzer/views/android/db_interaction.py](mobsf/StaticAnalyzer/views/android/db_interaction.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/android/so.py](mobsf/StaticAnalyzer/views/android/so.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/StaticAnalyzer/views/common/appsec.py](mobsf/StaticAnalyzer/views/common/appsec.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py](mobsf/StaticAnalyzer/views/ios/db_interaction.py)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [mobsf/templates/pdf/android_report.html](mobsf/templates/pdf/android_report.html)
- [mobsf/templates/pdf/ios_report.html](mobsf/templates/pdf/ios_report.html)
- [mobsf/templates/static_analysis/android_binary_analysis.html](mobsf/templates/static_analysis/android_binary_analysis.html)
- [mobsf/templates/static_analysis/android_source_analysis.html](mobsf/templates/static_analysis/android_source_analysis.html)
- [mobsf/templates/static_analysis/ios_binary_analysis.html](mobsf/templates/static_analysis/ios_binary_analysis.html)
- [mobsf/templates/static_analysis/ios_source_analysis.html](mobsf/templates/static_analysis/ios_source_analysis.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes MobSF's report generation system, which transforms raw analysis data into consumable outputs including HTML reports, PDF exports, JSON responses, and the AppSec Dashboard. Report generation aggregates findings from static and dynamic analysis, applies suppression filters to reduce false positives, calculates security scores, and renders results through Django templates.

For information about the analysis processes that produce the data for reports, see [Static Analysis](#2) and [Dynamic Analysis](#3). For API endpoints that expose report data programmatically, see [Static Analysis APIs](#4.1).

## Report Generation Pipeline

The report generation process follows a consistent pipeline across all analysis types (Android, iOS, Windows):

```mermaid
flowchart TD
    AnalysisComplete["Analysis Complete"] --> FetchResults["Fetch Results from Database"]
    
    FetchResults --> Aggregate["Result Aggregation<br/>mobsf/StaticAnalyzer/views/<br/>common/shared_func.py"]
    
    Aggregate --> ApplySuppression["Apply Suppression Rules<br/>mobsf/StaticAnalyzer/views/<br/>common/suppression.py"]
    
    ApplySuppression --> CalculateScore["Calculate Security Score<br/>CVSS-based scoring<br/>Severity categorization"]
    
    CalculateScore --> RenderDecision{"Report Type?"}
    
    RenderDecision -->|HTML| HTMLRender["Template Rendering<br/>Django Templates<br/>templates/static_analysis/"]
    
    RenderDecision -->|PDF| PDFGen["PDF Generation<br/>wkhtmltopdf<br/>mobsf/StaticAnalyzer/views/<br/>common/pdf.py"]
    
    RenderDecision -->|JSON| JSONExport["JSON Serialization<br/>API Response"]
    
    RenderDecision -->|Dashboard| DashboardView["AppSec Dashboard<br/>mobsf/MobSF/views/<br>home.py"]
    
    HTMLRender --> DBStore[("StaticAnalyzerAndroid<br/>StaticAnalyzerIOS<br/>StaticAnalyzerWindows<br/>DynamicAnalyzer*")]
    PDFGen --> DBStore
    JSONExport --> DBStore
    DashboardView --> DBStore
    
    DBStore --> OutputDelivery["Output Delivery<br/>Web UI or API Response"]
```

**Sources:** Architecture diagrams (Diagram 4: Data Flow and Processing), typical Django view structure in MobSF

## Report Types

MobSF generates four primary report types, each serving different use cases:

| Report Type | Format | Primary Use Case | Generation Endpoint |
|------------|--------|------------------|-------------------|
| HTML Report | Interactive web page | Human review via browser | `/static_analyzer/` or `/android_binary_analysis/` |
| PDF Report | Portable document | Archival, compliance documentation | `/api/v1/download_pdf` |
| JSON Report | Structured data | API integration, automation | `/api/v1/report_json` |
| AppSec Dashboard | Aggregated view | Multi-app security overview | `/dashboard/` |

### HTML Report Structure

HTML reports are rendered using Django templates and provide interactive, detailed views of analysis results:

```mermaid
graph TB
    subgraph "HTML Report Components"
        ReportView["Report View Handler<br/>StaticAnalyzer/views/<br/>android/static_analyzer.py<br/>ios/static_analyzer.py<br/>windows/staticanalyzer_windows.py"]
        
        ReportView --> TemplateContext["Template Context<br/>Dictionary of findings"]
        
        TemplateContext --> BaseTemplate["Base Template<br/>templates/general/base.html"]
        
        BaseTemplate --> ReportSections["Report Sections"]
        
        ReportSections --> AppInfo["Application Information<br/>Name, Package, Version<br/>Permissions, Components"]
        
        ReportSections --> SecurityFindings["Security Findings<br/>Tabulated by severity<br/>CWE mappings"]
        
        ReportSections --> CodeAnalysis["Code Analysis Results<br/>SAST findings<br/>Hardcoded secrets"]
        
        ReportSections --> BinaryAnalysis["Binary Analysis<br/>Certificate info<br/>Library details"]
        
        ReportSections --> NetworkSecurity["Network Security<br/>Domain findings<br/>SSL/TLS analysis"]
        
        ReportSections --> Malware["Malware Analysis<br/>VirusTotal results<br/>Tracker detection"]
        
        AppInfo --> Renderer["Django Template Renderer"]
        SecurityFindings --> Renderer
        CodeAnalysis --> Renderer
        BinaryAnalysis --> Renderer
        NetworkSecurity --> Renderer
        Malware --> Renderer
        
        Renderer --> HTMLOutput["HTML Output<br/>Interactive tables<br/>Collapsible sections<br/>Search/filter capability"]
    end
```

**Sources:** Common MobSF template structure patterns, static analyzer view implementations

The HTML report context includes:

- **title**: Application name and scan type
- **hash**: MD5 hash of the analyzed file
- **file_name**: Original filename
- **size**: File size in bytes
- **version**: Application version
- **package**: Package/bundle identifier
- **findings**: Dictionary of security findings categorized by severity
- **manifest_analysis**: Parsed manifest/plist data
- **cert_analysis**: Certificate validation results
- **binary_analysis**: Native library/binary security features
- **permissions**: Application permissions with risk assessments
- **network_security**: Domain findings, SSL/TLS configurations

### PDF Report Generation

PDF reports are generated by converting HTML reports using `wkhtmltopdf`:

```mermaid
flowchart LR
    Request["PDF Request<br/>/api/v1/download_pdf"] --> ValidateAuth["Validate API Key<br/>Authentication"]
    
    ValidateAuth --> FetchData["Fetch Report Data<br/>from Database"]
    
    FetchData --> RenderHTML["Render HTML Template<br/>pdf_report.html or<br/>report template"]
    
    RenderHTML --> SaveTemp["Save Temporary HTML<br/>/tmp/mobsf_pdf_*.html"]
    
    SaveTemp --> InvokeWK["Invoke wkhtmltopdf<br/>subprocess call<br/>--enable-local-file-access<br/>--page-size A4"]
    
    InvokeWK --> GeneratePDF["Generate PDF<br/>/tmp/mobsf_report_*.pdf"]
    
    GeneratePDF --> Cleanup["Cleanup Temp Files"]
    
    Cleanup --> ReturnPDF["Return PDF<br/>Content-Disposition: attachment"]
```

**Sources:** PDF generation patterns in MobSF, wkhtmltopdf integration from high-level architecture

PDF generation parameters include:
- Page size: A4
- Orientation: Portrait
- Margins: Default (typically 10mm)
- Header/Footer: Optional company branding
- Table of contents: Auto-generated from section headings

### JSON Report Export

JSON reports provide structured data for programmatic consumption:

```python
# Typical JSON report structure
{
  "file_name": "com.example.app.apk",
  "hash": "d41d8cd98f00b204e9800998ecf8427e",
  "app_name": "Example App",
  "package_name": "com.example.app",
  "version_name": "1.0.0",
  "version_code": "1",
  "target_sdk": "33",
  "min_sdk": "21",
  
  "security_score": 42,
  "findings": {
    "high": [
      {
        "title": "Finding Title",
        "severity": "high",
        "description": "Detailed description",
        "cvss": 7.5,
        "cwe": "CWE-79",
        "owasp": "M1",
        "files": ["path/to/file.java"],
        "metadata": {}
      }
    ],
    "medium": [...],
    "low": [...],
    "info": [...]
  },
  
  "permissions": {
    "android.permission.INTERNET": {
      "status": "dangerous",
      "description": "Full network access"
    }
  },
  
  "manifest": {...},
  "certificate": {...},
  "libraries": [...],
  "trackers": {...},
  "malware": {...}
}
```

**Sources:** API response structures in MobSF, JSON serialization patterns

The JSON endpoint (`/api/v1/report_json`) accepts:
- **hash**: MD5 hash of the analyzed file (required)
- **scan_type**: Type of scan (apk, ipa, appx) (required)

## AppSec Dashboard

The AppSec Dashboard (`/dashboard/`) provides a consolidated view across multiple applications:

```mermaid
graph TB
    DashboardView["Dashboard View<br/>mobsf/MobSF/views/home.py"] --> QueryDB["Query Recent Scans<br/>RecentScansDB.objects.all()"]
    
    QueryDB --> FetchAnalysis["Fetch Analysis Results<br/>StaticAnalyzerAndroid<br/>StaticAnalyzerIOS<br/>StaticAnalyzerWindows"]
    
    FetchAnalysis --> AggregateMetrics["Aggregate Metrics"]
    
    AggregateMetrics --> TotalApps["Total Applications<br/>Count by platform"]
    
    AggregateMetrics --> AvgScore["Average Security Score<br/>Grouped by severity"]
    
    AggregateMetrics --> FindingStats["Finding Statistics<br/>Top vulnerabilities<br/>Risk distribution"]
    
    AggregateMetrics --> Timeline["Scan Timeline<br/>Recent activity"]
    
    TotalApps --> RenderDash["Render Dashboard Template<br/>templates/general/dashboard.html"]
    AvgScore --> RenderDash
    FindingStats --> RenderDash
    Timeline --> RenderDash
    
    RenderDash --> Charts["Interactive Charts<br/>Chart.js visualizations"]
    RenderDash --> AppList["Application List<br/>Sortable, filterable table"]
```

**Sources:** Dashboard functionality from architecture diagrams (Diagram 4), typical MobSF dashboard patterns

### Dashboard Metrics

The dashboard displays:

| Metric Category | Description | Calculation |
|----------------|-------------|-------------|
| **Platform Distribution** | Android vs iOS vs Windows app counts | COUNT(*) GROUP BY platform |
| **Average Security Score** | Mean score across all apps | AVG(security_score) |
| **High-Severity Findings** | Total count of high-risk issues | SUM(high_severity_count) |
| **Medium-Severity Findings** | Total count of medium-risk issues | SUM(medium_severity_count) |
| **Low-Severity Findings** | Total count of low-risk issues | SUM(low_severity_count) |
| **Top Vulnerabilities** | Most common finding types | GROUP BY finding_type ORDER BY count DESC LIMIT 10 |
| **Risk Score Distribution** | Histogram of security scores | Bucketed score ranges (0-20, 21-40, etc.) |
| **Recent Scans** | Latest 20 scans with metadata | ORDER BY timestamp DESC LIMIT 20 |

## Finding Suppression

MobSF implements a suppression mechanism to filter false positives and reduce noise in reports:

```mermaid
flowchart TD
    Findings["Raw Findings<br/>from Analysis"] --> CheckSuppression{"Suppression<br/>Enabled?"}
    
    CheckSuppression -->|No| AllFindings["Return All Findings"]
    
    CheckSuppression -->|Yes| LoadRules["Load Suppression Rules<br/>.mobsf/suppression_rules.yaml"]
    
    LoadRules --> RuleTypes["Rule Types"]
    
    RuleTypes --> PathRule["Path-based Suppression<br/>Ignore specific files/paths"]
    
    RuleTypes --> RuleIDSuppress["Rule ID Suppression<br/>Ignore specific rule IDs"]
    
    RuleTypes --> PatternSuppress["Pattern Suppression<br/>Regex matching on content"]
    
    PathRule --> ApplyFilters["Apply Suppression Filters"]
    RuleIDSuppress --> ApplyFilters
    PatternSuppress --> ApplyFilters
    
    ApplyFilters --> FilteredFindings["Filtered Findings<br/>False positives removed"]
    
    FilteredFindings --> LogSuppressed["Log Suppressed Findings<br/>suppression.log"]
    
    LogSuppressed --> ReturnFiltered["Return Filtered Findings"]
    AllFindings --> ReturnFiltered
```

**Sources:** Suppression functionality described in TOC, common MobSF patterns

### Suppression Rule Structure

Suppression rules are defined in YAML format:

```yaml
# Example suppression rules
suppressions:
  - type: path
    pattern: "*/test/*"
    reason: "Test code excluded from analysis"
    
  - type: path
    pattern: "*/build/*"
    reason: "Build artifacts excluded"
    
  - type: rule_id
    id: "android_webview_debug_enabled"
    files:
      - "com/example/debug/*"
    reason: "WebView debugging only in debug builds"
    
  - type: content_pattern
    rule_id: "android_hardcoded_secret"
    pattern: "EXAMPLE_API_KEY"
    reason: "Public demo API key, not a real secret"
    
  - type: severity
    severity: "info"
    max_count: 50
    reason: "Limit info-level findings to reduce noise"
```

### Suppression API

MobSF provides REST APIs for managing suppressions:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/suppress` | POST | Add new suppression rule |
| `/api/v1/suppressions` | GET | List all suppression rules |
| `/api/v1/suppress/<id>` | DELETE | Remove suppression rule |
| `/api/v1/suppress/reset` | POST | Clear all suppressions for a scan |

**Sources:** API structure from TOC section 4.1

## Security Scoring

MobSF calculates a security score for each analyzed application based on finding severity and count:

```mermaid
graph LR
    Findings["Categorized Findings<br/>High/Medium/Low/Info"] --> WeightCalc["Weight Calculation"]
    
    WeightCalc --> HighWeight["High: -10 points each<br/>CVSS >= 7.0"]
    WeightCalc --> MediumWeight["Medium: -5 points each<br/>CVSS 4.0-6.9"]
    WeightCalc --> LowWeight["Low: -2 points each<br/>CVSS 1.0-3.9"]
    WeightCalc --> InfoWeight["Info: -0.5 points each<br/>CVSS < 1.0"]
    
    HighWeight --> BaseScore["Base Score: 100"]
    MediumWeight --> BaseScore
    LowWeight --> BaseScore
    InfoWeight --> BaseScore
    
    BaseScore --> Deductions["Apply Deductions<br/>sum(weights)"]
    
    Deductions --> BoundScore["Bound Score<br/>max(0, min(100, score))"]
    
    BoundScore --> Grade["Security Grade"]
    
    Grade --> A["A: 90-100<br/>Excellent"]
    Grade --> B["B: 75-89<br/>Good"]
    Grade --> C["C: 50-74<br/>Fair"]
    Grade --> D["D: 25-49<br/>Poor"]
    Grade --> F["F: 0-24<br/>Critical"]
```

**Sources:** Security scoring patterns from architecture (Diagram 4: Result Processing)

### Scoring Formula

```
Initial Score = 100

For each finding:
  If severity == "high":
    Score -= 10
  Else if severity == "medium":
    Score -= 5
  Else if severity == "low":
    Score -= 2
  Else if severity == "info":
    Score -= 0.5

Final Score = max(0, min(100, Score))

Grade:
  90-100: A (Excellent)
  75-89:  B (Good)
  50-74:  C (Fair)
  25-49:  D (Poor)
  0-24:   F (Critical)
```

### Additional Scoring Factors

Beyond finding counts, the score may be adjusted for:

| Factor | Impact | Description |
|--------|--------|-------------|
| **Outdated SDK** | -5 points | Target SDK < (current - 2) |
| **Debug Certificate** | -10 points | Production app signed with debug key |
| **Weak Encryption** | -5 points | MD5/SHA1 certificate signatures |
| **No Code Obfuscation** | -3 points | ProGuard/R8 not applied (Android) |
| **Excessive Permissions** | -1 per excessive | More than 15 dangerous permissions |
| **Known Malware** | -50 points | Positive VirusTotal detection |
| **Hardcoded Secrets** | -10 per secret | API keys, passwords in code |

## Severity Categorization

Findings are categorized into severity levels based on CVSS scoring and OWASP Mobile Top 10 mappings:

### Severity Levels

| Severity | CVSS Range | Color | OWASP Mobile | Example Findings |
|----------|-----------|-------|--------------|------------------|
| **High** | 7.0 - 10.0 | Red | M1-M3 | SQL Injection, Command Injection, Hardcoded Secrets |
| **Medium** | 4.0 - 6.9 | Orange | M4-M6 | Insecure Data Storage, Weak Cryptography, SSL Pinning Missing |
| **Low** | 1.0 - 3.9 | Yellow | M7-M9 | Code Quality Issues, Improper Error Handling, Debug Enabled |
| **Info** | 0.1 - 0.9 | Blue | M10 | Best Practice Violations, Documentation Issues, Minor Config |
| **Secure** | 0.0 | Green | N/A | Positive security features detected |

**Sources:** Severity categorization from architecture diagrams

### CVSS Vector Mapping

MobSF maps findings to CVSS 3.1 vectors:

```
Example: SQL Injection in Android App
CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H
Score: 9.8 (Critical)

- AV:N - Attack Vector: Network
- AC:L - Attack Complexity: Low
- PR:N - Privileges Required: None
- UI:N - User Interaction: None
- S:U - Scope: Unchanged
- C:H - Confidentiality Impact: High
- I:H - Integrity Impact: High
- A:H - Availability Impact: High
```

### CWE and OWASP Mappings

Each finding includes:

| Attribute | Description | Example |
|-----------|-------------|---------|
| **CWE** | Common Weakness Enumeration | CWE-89 (SQL Injection) |
| **OWASP Mobile** | OWASP Mobile Top 10 category | M1 (Improper Platform Usage) |
| **MASVS** | Mobile App Security Verification Standard | MSTG-STORAGE-1 |
| **CVSS Score** | Numeric severity score | 9.8 |
| **CVSS Vector** | Full CVSS vector string | CVSS:3.1/AV:N/AC:L/... |

**Sources:** Standard security framework mappings used in security tools

## Template System

MobSF uses Django's template engine for rendering reports:

```mermaid
graph TB
    ViewFunction["View Function<br/>static_analyzer()"] --> GatherContext["Gather Template Context<br/>findings, metadata, scores"]
    
    GatherContext --> ContextDict["Context Dictionary<br/>Python dict with all data"]
    
    ContextDict --> DjangoRender["django.shortcuts.render()<br/>render(request, template, context)"]
    
    DjangoRender --> LoadTemplate["Load Template<br/>templates/static_analysis/<br/>android_binary_analysis.html<br/>ios_binary_analysis.html<br/>windows_binary_analysis.html"]
    
    LoadTemplate --> TemplateInheritance["Template Inheritance"]
    
    TemplateInheritance --> BaseTemplate["base.html<br/>Common structure, CSS, JS"]
    
    TemplateInheritance --> BlockOverrides["Block Overrides<br/>{% block content %}<br/>{% block scripts %}"]
    
    BlockOverrides --> IncludeTags["Include Tags<br/>{% include 'partials/...' %}"]
    
    IncludeTags --> Partials["Partial Templates<br/>finding_table.html<br/>permission_list.html<br/>cert_info.html"]
    
    Partials --> RenderHTML["Render Final HTML"]
    
    RenderHTML --> ResponseHTTP["HTTP Response<br/>Content-Type: text/html"]
```

**Sources:** Django template rendering architecture, MobSF template patterns

### Template Context Variables

Key context variables passed to templates:

```python
context = {
    'title': app_name,
    'hash': file_hash,
    'file_name': filename,
    'app_name': application_name,
    'package_name': package_id,
    'version': version_name,
    'version_code': version_code,
    
    # Security findings
    'findings': {
        'high': [],
        'medium': [],
        'low': [],
        'info': [],
        'secure': []
    },
    
    # Scores and metadata
    'security_score': calculated_score,
    'grade': security_grade,
    'scan_type': 'apk' | 'ipa' | 'appx',
    
    # Analysis results
    'manifest': manifest_data,
    'permissions': permission_analysis,
    'certificate': cert_info,
    'binary_analysis': binary_features,
    'code_analysis': sast_findings,
    'network_security': domain_findings,
    
    # External checks
    'trackers': tracker_detections,
    'malware': virustotal_results,
    'firebase': firebase_findings,
    
    # Report metadata
    'timestamp': scan_timestamp,
    'analyst': user_name,
    'suppressed_count': suppressed_findings_count
}
```

**Sources:** Typical MobSF context structures

### Custom Template Tags and Filters

MobSF implements custom Django template tags for report generation:

| Tag/Filter | Purpose | Example Usage |
|------------|---------|---------------|
| `severity_badge` | Render colored severity badge | `{{ finding.severity\|severity_badge }}` |
| `cvss_color` | Color-code CVSS score | `{{ finding.cvss\|cvss_color }}` |
| `truncate_hash` | Shorten hash display | `{{ hash\|truncate_hash }}` |
| `format_permission` | Format Android permission name | `{{ perm\|format_permission }}` |
| `code_highlight` | Syntax highlighting for code snippets | `{{ code\|code_highlight:'java' }}` |
| `cwe_link` | Generate CWE reference link | `{{ cwe_id\|cwe_link }}` |

## Report Comparison

MobSF supports comparing two scans to identify regression or improvements:

```mermaid
flowchart LR
    Compare["Compare Request<br/>/compare/"] --> ValidateHashes["Validate Hash Parameters<br/>hash1 and hash2"]
    
    ValidateHashes --> FetchReports["Fetch Both Reports<br/>from Database"]
    
    FetchReports --> DiffFindings["Diff Findings"]
    
    DiffFindings --> NewFindings["New Findings<br/>in hash2 but not hash1"]
    
    DiffFindings --> FixedFindings["Fixed Findings<br/>in hash1 but not hash2"]
    
    DiffFindings --> UnchangedFindings["Unchanged Findings<br/>present in both"]
    
    NewFindings --> ScoreDelta["Calculate Score Delta<br/>score2 - score1"]
    FixedFindings --> ScoreDelta
    
    ScoreDelta --> RenderComparison["Render Comparison Template<br/>templates/general/compare.html"]
    UnchangedFindings --> RenderComparison
    
    RenderComparison --> ComparisonReport["Comparison Report<br/>Side-by-side view<br/>Diff highlighting"]
```

**Sources:** Comparison functionality implied by architecture

### Comparison Metrics

The comparison report displays:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| **Score Change** | Delta in security score | score2 - score1 |
| **New High-Severity** | High findings added | count(high2) - count(high1) where high1 ∩ high2 = ∅ |
| **Fixed High-Severity** | High findings resolved | count(high1) - count(high2) where high1 ∩ high2 = ∅ |
| **Regression Count** | Total new vulnerabilities | count(findings2 - findings1) |
| **Improvement Count** | Total fixed vulnerabilities | count(findings1 - findings2) |
| **Net Change** | Overall finding delta | regression_count - improvement_count |

## Report Storage and Retrieval

Generated reports are stored in the database for historical access:

```mermaid
graph TB
    GeneratedReport["Generated Report Data"] --> SerializeJSON["Serialize to JSON<br/>json.dumps()"]
    
    SerializeJSON --> StoreDB["Store in Database"]
    
    StoreDB --> AndroidDB[("StaticAnalyzerAndroid<br/>Fields:<br/>- FILE_NAME<br/>- APP_NAME<br/>- SIZE<br/>- MD5<br/>- SHA1<br/>- SHA256<br/>- FINDINGS<br/>- MANIFEST<br/>- PERMISSIONS<br/>- TIMESTAMP")]
    
    StoreDB --> iOSDB[("StaticAnalyzerIOS<br/>Similar schema<br/>iOS-specific fields")]
    
    StoreDB --> WindowsDB[("StaticAnalyzerWindows<br/>Similar schema<br/>Windows-specific fields")]
    
    StoreDB --> DynamicDB[("DynamicAnalyzer*<br/>Runtime findings<br/>Network captures<br/>Frida logs")]
    
    RetrieveRequest["Report Request<br/>/static_analyzer/<br/>/api/v1/report_json"] --> QueryDB["Query Database<br/>filter(MD5=hash)"]
    
    QueryDB --> AndroidDB
    QueryDB --> iOSDB
    QueryDB --> WindowsDB
    QueryDB --> DynamicDB
    
    AndroidDB --> DeserializeData["Deserialize JSON<br/>json.loads()"]
    iOSDB --> DeserializeData
    WindowsDB --> DeserializeData
    DynamicDB --> DeserializeData
    
    DeserializeData --> ReturnReport["Return Report Data<br/>HTML/PDF/JSON format"]
```

**Sources:** Database models from architecture (Diagram 4), typical Django ORM patterns

### Database Schema for Report Storage

Each analyzer model stores comprehensive report data:

```python
# Simplified schema representation
{
  "primary_key": "MD5",
  "fields": {
    "FILE_NAME": "CharField",
    "APP_NAME": "CharField",
    "PACKAGE_NAME": "CharField",
    "VERSION_NAME": "CharField",
    "VERSION_CODE": "CharField",
    
    # Binary data
    "SIZE": "CharField",
    "MD5": "CharField(32, unique)",
    "SHA1": "CharField(40)",
    "SHA256": "CharField(64)",
    
    # Analysis results (stored as JSON)
    "FINDINGS": "TextField",  # JSON serialized
    "MANIFEST": "TextField",  # JSON serialized
    "PERMISSIONS": "TextField",  # JSON serialized
    "CERTIFICATE": "TextField",  # JSON serialized
    "BINARY_ANALYSIS": "TextField",  # JSON serialized
    "CODE_ANALYSIS": "TextField",  # JSON serialized
    
    # Scores
    "SECURITY_SCORE": "IntegerField",
    
    # Timestamps
    "TIMESTAMP": "DateTimeField",
    
    # Suppression tracking
    "SUPPRESSED_FINDINGS": "TextField"  # JSON serialized
  }
}
```

**Sources:** Typical Django model structure for MobSF analyzers

This report generation system enables MobSF to deliver comprehensive security analysis results in multiple formats, supporting both manual review and automated integration workflows.

---

# Page: Dynamic Analysis

# Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js)
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py](mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py)
- [mobsf/DynamicAnalyzer/views/android/environment.py](mobsf/DynamicAnalyzer/views/android/environment.py)
- [mobsf/DynamicAnalyzer/views/android/frida_core.py](mobsf/DynamicAnalyzer/views/android/frida_core.py)
- [mobsf/DynamicAnalyzer/views/android/tests_common.py](mobsf/DynamicAnalyzer/views/android/tests_common.py)
- [mobsf/DynamicAnalyzer/views/android/tests_frida.py](mobsf/DynamicAnalyzer/views/android/tests_frida.py)
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py](mobsf/DynamicAnalyzer/views/ios/frida_core.py)
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py](mobsf/DynamicAnalyzer/views/ios/tests_frida.py)
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html)

</details>



Dynamic Analysis performs runtime testing of mobile applications through device instrumentation, network traffic interception, and behavioral monitoring. This page documents the runtime analysis framework for Android and iOS platforms.

For static code analysis, see [Static Analysis](#2).

## Architecture Overview

The dynamic analysis subsystem consists of platform-specific execution environments (Android via ADB, iOS via Corellium/SSH), a Frida-based instrumentation layer, and an HTTP proxy for traffic interception.

### Core Components and Classes

```mermaid
graph TB
    subgraph "Entry Points"
        android_dynamic_analysis["android_dynamic_analysis()"]
        dynamic_analyzer["dynamic_analyzer()"]
        ios_dynamic_analyzer["ios_dynamic_analyzer()"]
    end
    
    subgraph "Android Environment - Environment class"
        connect_n_mount["connect_n_mount()"]
        mobsfy_init["mobsfy_init()"]
        install_apk["install_apk()"]
        configure_proxy["configure_proxy()"]
        frida_setup["frida_setup()"]
        xposed_setup["xposed_setup()"]
        adb_command["adb_command()"]
    end
    
    subgraph "Instrumentation Layer"
        FridaAndroid["Frida class (Android)"]
        FridaiOS["Frida class (iOS)"]
        spawn["spawn()"]
        session["session()"]
        get_script["get_script()"]
    end
    
    subgraph "Network Proxy"
        start_proxy["start_proxy()"]
        stop_httptools["stop_httptools()"]
        create_ca["create_ca()"]
        install_mobsf_ca["install_mobsf_ca()"]
    end
    
    subgraph "Testing Operations"
        start_activity["start_activity()"]
        activity_tester["activity_tester()"]
        start_deeplink["start_deeplink()"]
        tls_tests["tls_tests()"]
        collect_logs["collect_logs()"]
        download_data["download_data()"]
    end
    
    android_dynamic_analysis --> connect_n_mount
    dynamic_analyzer --> mobsfy_init
    dynamic_analyzer --> install_apk
    dynamic_analyzer --> configure_proxy
    
    mobsfy_init --> frida_setup
    mobsfy_init --> xposed_setup
    
    configure_proxy --> start_proxy
    configure_proxy --> install_mobsf_ca
    
    FridaAndroid --> spawn
    FridaAndroid --> session
    FridaAndroid --> get_script
    
    FridaiOS --> spawn
    FridaiOS --> session
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:43-735]()
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:52-347]()
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:1-292]()
- [mobsf/DynamicAnalyzer/tools/webproxy.py]()

## Android Dynamic Analysis

Android dynamic analysis executes applications on Android devices/emulators with runtime instrumentation via Frida (Android 5+) or Xposed (Android 4.x). The subsystem requires ADB connectivity and root access for system-level operations.

### Environment Class and Setup

The `Environment` class [mobsf/DynamicAnalyzer/views/android/environment.py:43-735]() manages device lifecycle, proxy configuration, and instrumentation framework installation.

#### MobSFy Initialization Sequence

```mermaid
sequenceDiagram
    participant DynAnalyzer as "dynamic_analyzer()"
    participant Env as "Environment"
    participant ADB as "ADB Command"
    participant Device as "Android Device"
    participant Proxy as "Web Proxy"
    
    DynAnalyzer->>Env: connect_n_mount()
    Env->>ADB: adb kill-server
    Env->>ADB: adb start-server
    Env->>ADB: adb connect <identifier>
    Env->>ADB: adb root
    Env->>ADB: adb remount
    Env->>Device: system_check()
    
    DynAnalyzer->>Env: is_mobsfyied(version)
    alt Not MobSFyed
        DynAnalyzer->>Env: mobsfy_init()
        alt Android < 5
            Env->>Env: xposed_setup()
            Env->>Device: Install Xposed APKs
            Env->>Device: Install Droidmon, JustTrustMe, etc.
        else Android >= 5
            Env->>Env: frida_setup()
            Env->>Device: Download frida-server binary
            Env->>Device: Push to /system/fd_server
            Env->>Device: chmod 755 /system/fd_server
        end
        Env->>Env: mobsf_agents_setup()
        Env->>Env: create_ca()
        Env->>Env: install_mobsf_ca('install')
        Env->>Device: Push CA cert to /system/etc/security/cacerts/
    end
    
    DynAnalyzer->>Env: configure_proxy(package, request)
    Env->>Proxy: start_proxy(PROXY_PORT, project)
    DynAnalyzer->>Env: set_global_proxy(version)
    DynAnalyzer->>Env: enable_adb_reverse_tcp(version)
    
    DynAnalyzer->>Env: install_apk(apk_path, package, reinstall)
    Env->>Device: adb install -r -t -d <apk>
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:82-115]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:585-600]()
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:119-236]()

#### Key Environment Methods

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `connect_n_mount()` | ADB connection, root restart, remount /system | [82-115]() |
| `mobsfy_init()` | Initialize Frida/Xposed based on Android version | [585-600]() |
| `frida_setup()` | Download and install frida-server binary | [683-713]() |
| `xposed_setup()` | Install Xposed framework and modules | [619-682]() |
| `install_mobsf_ca()` | Install MobSF CA certificate to /system | [199-228]() |
| `set_global_proxy()` | Configure device global HTTP proxy | [230-251]() |
| `install_apk()` | Install APK with verification disabled | [131-158]() |
| `adb_command()` | Wrapper for subprocess ADB execution | [159-176]() |
| `is_mobsfyied()` | Check if device has MobSF agents installed | [563-584]() |

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:43-735]()

#### Android Version Detection

The system identifies three runtime environments:

```python
# mobsf/DynamicAnalyzer/views/android/environment.py:350-383
def get_environment(self):
    """Identify the environment."""
    # Checks ro.boot.serialno, ro.serialno, ro.build.user
    # Returns: 'emulator', 'genymotion', 'corellium', or ''
```

For Android < 5.0, Xposed modules are installed:
- ClipDump.apk (clipboard monitoring)
- Droidmon.apk (API monitoring)
- JustTrustMe.apk (SSL pinning bypass)
- RootCloak (root detection bypass)
- SSLUnpinning, ProxyOn, AndroidBluePill

For Android >= 5.0, Frida server is used. The binary is downloaded based on device architecture (arm, arm64, x86, x86_64) and pushed to `/system/fd_server`.

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:350-383]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:619-682]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:683-713]()

### Frida Instrumentation Layer

The `Frida` class manages script injection and process instrumentation for Android applications.

#### Script Loading and Execution

```mermaid
graph TB
    subgraph "Frida Class Methods"
        Frida["Frida class"]
        Frida --> spawn["spawn(package)"]
        Frida --> session["session(package)"]
        Frida --> get_script["get_script(src_type)"]
        Frida --> frida_response["frida_response(message, data)"]
    end
    
    subgraph "Script Types - get_script()"
        default_hooks["default_hooks"]
        auxiliary_hooks["auxiliary_hooks"]
        custom_hooks["custom_hooks"]
    end
    
    subgraph "Default Scripts Location"
        api_monitor["/frida_scripts/android/default/api-monitor.js"]
        ssl_pinning_bypass["/frida_scripts/android/default/ssl-pinning-bypass.js"]
        root_bypass["/frida_scripts/android/default/root-bypass.js"]
        debugger_checks["/frida_scripts/android/default/debugger-checks.js"]
        clipboard_monitor["/frida_scripts/android/default/clipboard-monitor.js"]
    end
    
    subgraph "Auxiliary Scripts Location"
        enum_classes["/frida_scripts/android/auxiliary/enum-classes.js"]
        string_catch["/frida_scripts/android/auxiliary/string-catch.js"]
        string_compare["/frida_scripts/android/auxiliary/string-compare.js"]
        enum_methods["/frida_scripts/android/auxiliary/enum-methods.js"]
        class_pattern["/frida_scripts/android/auxiliary/class-pattern.js"]
        class_trace["/frida_scripts/android/auxiliary/class-trace.js"]
    end
    
    get_script --> default_hooks
    get_script --> auxiliary_hooks
    get_script --> custom_hooks
    
    default_hooks --> api_monitor
    default_hooks --> ssl_pinning_bypass
    default_hooks --> root_bypass
    default_hooks --> debugger_checks
    default_hooks --> clipboard_monitor
    
    auxiliary_hooks --> enum_classes
    auxiliary_hooks --> string_catch
    auxiliary_hooks --> string_compare
    auxiliary_hooks --> enum_methods
    auxiliary_hooks --> class_pattern
    auxiliary_hooks --> class_trace
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/frida_core.py:27-281]()
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/]()

#### Frida Process Lifecycle

The `spawn()` method launches the application in suspended mode, injects scripts, and resumes execution:

```python
# mobsf/DynamicAnalyzer/views/android/frida_core.py
def spawn(self, package):
    """Spawn and instrument a process."""
    # 1. Get combined script from default + auxiliary + custom
    # 2. device = frida.get_usb_device()
    # 3. pid = device.spawn([package])
    # 4. session = device.attach(pid)
    # 5. script = session.create_script(js_code)
    # 6. script.on('message', self.frida_response)
    # 7. script.load()
    # 8. device.resume(pid)
```

The `session()` method attaches to a running process:

```python
def session(self, package):
    """Attach to a running process."""
    # Similar to spawn but uses device.get_process(package).pid
    # and attaches instead of spawning
```

Message handling via `frida_response()` processes intercepted data and logs to `frida_out.txt`.

Sources:
- [mobsf/DynamicAnalyzer/views/android/frida_core.py:27-281]()

#### Default Script Capabilities

| Script | File | Functionality |
|--------|------|---------------|
| API Monitor | `api-monitor.js` | Hooks sensitive Android APIs (crypto, network, storage) |
| SSL Pinning Bypass | `ssl-pinning-bypass.js` | Disables certificate validation in common libraries |
| Root Detection Bypass | `root-bypass.js` | Hooks root checking methods |
| Debugger Checks | `debugger-checks.js` | Bypasses anti-debugging checks |
| Clipboard Monitor | `clipboard-monitor.js` | Monitors clipboard read/write operations |

Sources:
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/]()

### Testing Operations

Testing functions are exposed through REST endpoints and the web UI. Each operation is protected by `@login_required` and `@permission_required(Permissions.SCAN)` decorators.

#### Core Testing Functions

| Function | Endpoint | Purpose | Implementation |
|----------|----------|---------|----------------|
| `start_activity()` | POST | Launch specific activity and capture screenshot | [mobsf/DynamicAnalyzer/views/android/tests_common.py:53-79]() |
| `start_deeplink()` | POST | Launch app via deeplink URI | [mobsf/DynamicAnalyzer/views/android/tests_common.py:87-105]() |
| `activity_tester()` | POST | Iterate through exported/all activities | [mobsf/DynamicAnalyzer/views/android/tests_common.py:113-168]() |
| `download_data()` | POST | Archive and download /data/data/package/ | [mobsf/DynamicAnalyzer/views/android/tests_common.py:176-205]() |
| `collect_logs()` | POST | Download logcat and dumpsys output | [mobsf/DynamicAnalyzer/views/android/tests_common.py:213-251]() |
| `tls_tests()` | POST | Execute TLS/SSL security tests | [mobsf/DynamicAnalyzer/views/android/tests_common.py:259-291]() |
| `logcat()` | GET/POST | Stream logcat in real-time via SSE | [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:264-304]() |

Sources:
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:1-292]()
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:264-304]()

#### Activity Testing Flow

The `activity_tester()` function retrieves activities from `StaticAnalyzerAndroid` model:

```python
# Exported activities test
activities = python_list(static_android_db.EXPORTED_ACTIVITIES)

# All activities test
activities = python_list(static_android_db.ACTIVITIES)

# For each activity:
env.launch_n_capture(package, activity, outfile)
```

The `launch_n_capture()` method [mobsf/DynamicAnalyzer/views/android/environment.py:543-552]() uses:
```python
adb_command(['am', 'start', '-n', package + '/' + activity], shell=True)
# Wait ACTIVITY_TESTER_SLEEP seconds (default: 3)
screen_shot(outfile)
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:113-168]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:543-552]()

#### Screen Capture Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `screen_shot()` | Single screenshot to file | `adb shell screencap -p`, `adb pull` |
| `screen_stream()` | Base64-encoded stream for UI | `adb shell screencap -p`, `adb cat`, base64 encode |

Both methods write to `/data/local/` on the device, then retrieve the PNG file.

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:309-327]()

#### Data Collection and Cleanup

The `collect_logs()` function performs teardown operations:

```python
# Download logcat filtered by package
logcat = env.adb_command(['logcat', '-d', package + ':V', '*:*'])

# Download dumpsys output
dumpsys = env.adb_command(['dumpsys'], True)

# Stop application
env.adb_command(['am', 'force-stop', package], True)

# Remove global proxy
env.unset_global_proxy()
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:213-251]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:252-276]()

### Network Traffic Interception

MobSF includes an HTTP/HTTPS proxy for traffic analysis. The proxy is configured during environment setup via `configure_proxy()`.

#### Proxy Architecture

```mermaid
graph LR
    App["Android App"]
    GlobalProxy["Device Global Proxy<br/>settings global http_proxy"]
    ADBReverse["ADB Reverse TCP<br/>tcp:1337 -> tcp:1337"]
    HTTPTools["httptools Proxy<br/>Port 1337"]
    ProxyUI["httptools Web UI<br/>Dashboard"]
    
    App --> GlobalProxy
    GlobalProxy --> ADBReverse
    ADBReverse --> HTTPTools
    HTTPTools --> ProxyUI
    HTTPTools --> Internet["Internet"]
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:191-198]()
- [mobsf/DynamicAnalyzer/tools/webproxy.py]()

#### Proxy Configuration Steps

```python
# mobsf/DynamicAnalyzer/views/android/environment.py:191-198
def configure_proxy(self, project, request):
    """HTTPS Proxy."""
    self.install_mobsf_ca('install')  # Push CA cert
    proxy_port = settings.PROXY_PORT  # Default: 1337
    stop_httptools(get_http_tools_url(request))
    start_proxy(proxy_port, project)
```

The `install_mobsf_ca()` method [mobsf/DynamicAnalyzer/views/android/environment.py:199-228]() calculates the CA certificate hash and pushes it to `/system/etc/security/cacerts/{hash}.0`.

For Android 5+, ADB reverse TCP forwards traffic from the device to the host:
```python
# mobsf/DynamicAnalyzer/views/android/environment.py:277-301
def enable_adb_reverse_tcp(self, version):
    tcp = 'tcp:{}'.format(proxy_port)
    subprocess.Popen([get_adb(), '-s', self.identifier, 'reverse', tcp, tcp])
```

Global proxy is set via Android settings:
```python
# mobsf/DynamicAnalyzer/views/android/environment.py:230-251
adb_command(['settings', 'put', 'global', 'http_proxy', 
             '{}:{}'.format(proxy_ip, proxy_port)], True)
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:191-301]()
- [mobsf/DynamicAnalyzer/tools/webproxy.py]()

### Device Package Management

The `Environment` class includes methods for managing packages on the connected device:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_device_packages()` | List installed 3rd-party packages with MD5 hashes | `dict[md5] = (package, apk_path)` |
| `get_apk()` | Download APK from device by checksum | `'apk'` or `'apks'` or `False` |
| `get_apk_packages()` | Get APK file paths for a package | `str` (package: path) |
| `download_apk_packages()` | Pull APK(s) from device, handle split APKs | `'apk'` or `'apks'` |

The `get_device_packages()` method [mobsf/DynamicAnalyzer/views/android/environment.py:410-438]() executes:
```bash
adb shell pm list packages -f -3  # Third-party packages only
adb shell md5sum -b <apk_path>
```

This enables on-device static analysis by downloading installed APKs via `trigger_static_analysis()` [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:309-347]().

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:410-505]()
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:309-347]()

## iOS Dynamic Analysis

iOS dynamic analysis operates on Corellium virtual devices or jailbroken physical devices via SSH. The system uses Frida for instrumentation and supports iOS-specific monitoring capabilities.

### Corellium Integration

Corellium provides on-demand iOS virtual machines accessible via REST API. MobSF interfaces with Corellium for VM provisioning, app installation, and network capture.

#### Corellium API Operations

```mermaid
graph TB
    subgraph "Corellium API Endpoints"
        authenticate["POST /api/v1/tokens<br/>authenticate()"]
        create_instance["POST /api/v1/instances<br/>create_instance()"]
        list_instances["GET /api/v1/instances<br/>instances()"]
        instance_info["GET /api/v1/instances/{id}<br/>instance_info()"]
        start_instance["POST /api/v1/instances/{id}/start"]
        install_app["POST /api/v1/instances/{id}/apps<br/>install_app()"]
        console_url["GET /api/v1/instances/{id}/console<br/>console_url()"]
        network_capture["GET /api/v1/instances/{id}/agent/v1/pcap<br/>start_stream()"]
    end
    
    subgraph "SSH Operations"
        ssh_jumphost["SSH Jumphost<br/>Port 22"]
        ssh_tunnel["SSH Port Forward<br/>tcp:27042 -> localhost:27042"]
        frida_connection["Frida Connection<br/>frida.get_device_manager()"]
    end
    
    authenticate --> create_instance
    create_instance --> start_instance
    start_instance --> install_app
    start_instance --> console_url
    console_url --> ssh_jumphost
    ssh_jumphost --> ssh_tunnel
    ssh_tunnel --> frida_connection
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/corellium.py]()
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:30-321]()

The Corellium integration is managed through several API wrapper functions. The `authenticate()` function obtains a token, `create_instance()` provisions an iOS VM with specified iOS version, and `install_app()` deploys the IPA file.

SSH connectivity is established through Corellium's jumphost. The `console_url()` function returns SSH connection details including host, port, and credentials. Port forwarding enables Frida communication:

```python
# SSH tunnel for Frida server (port 27042)
ssh -L 27042:localhost:27042 <user>@<jumphost> -p <port>
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/corellium.py]()

### iOS Frida Instrumentation

The iOS `Frida` class [mobsf/DynamicAnalyzer/views/ios/frida_core.py:30-321]() provides similar functionality to Android but with iOS-specific scripts and device management.

#### iOS Script Organization

```mermaid
graph TB
    subgraph "iOS Frida Class"
        Frida_iOS["Frida class"]
        spawn_ios["spawn(bundle_id)"]
        session_ios["session(bundle_id)"]
        get_script_ios["get_script(src_type)"]
        ssh_frida_server["ssh_frida_server()"]
    end
    
    subgraph "Script Categories"
        default_scripts["default_scripts"]
        dump_scripts["dump_scripts"]
        auxiliary_scripts["auxiliary_scripts"]
        custom_scripts["custom_script"]
    end
    
    subgraph "Default Scripts"
        jailbreak_bypass["/ios/default/jailbreak-bypass.js"]
    end
    
    subgraph "Dump Scripts"
        network_dump["/ios/dump/network.js"]
        crypto_dump["/ios/dump/crypto.js"]
        cookies_dump["/ios/dump/cookies.js"]
        file_access["/ios/dump/file-access.js"]
        json_dump["/ios/dump/json.js"]
        sqlite_dump["/ios/dump/sqlite.js"]
        keychain_dump["/ios/dump/keychain.js"]
        text_inputs["/ios/dump/text-inputs.js"]
    end
    
    subgraph "Auxiliary Scripts"
        enum_classes_ios["/ios/auxiliary/enum-classes.js"]
        enum_class_methods["/ios/auxiliary/enum-class-methods.js"]
        string_capture_ios["/ios/auxiliary/string-capture.js"]
        string_compare_ios["/ios/auxiliary/string-compare.js"]
        class_trace_ios["/ios/auxiliary/class-trace.js"]
    end
    
    Frida_iOS --> spawn_ios
    Frida_iOS --> session_ios
    Frida_iOS --> get_script_ios
    
    get_script_ios --> default_scripts
    get_script_ios --> dump_scripts
    get_script_ios --> auxiliary_scripts
    get_script_ios --> custom_scripts
    
    default_scripts --> jailbreak_bypass
    
    dump_scripts --> network_dump
    dump_scripts --> crypto_dump
    dump_scripts --> cookies_dump
    dump_scripts --> file_access
    dump_scripts --> json_dump
    dump_scripts --> sqlite_dump
    dump_scripts --> keychain_dump
    dump_scripts --> text_inputs
    
    auxiliary_scripts --> enum_classes_ios
    auxiliary_scripts --> enum_class_methods
    auxiliary_scripts --> string_capture_ios
    auxiliary_scripts --> string_compare_ios
    auxiliary_scripts --> class_trace_ios
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:30-321]()
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/]()

#### iOS-Specific Monitoring

The dump scripts intercept iOS-specific APIs:

| Script | Target APIs | Purpose |
|--------|-------------|---------|
| `keychain.js` | `SecItemAdd`, `SecItemCopyMatching`, `SecItemUpdate`, `SecItemDelete` | Monitor keychain operations |
| `network.js` | `NSURLSession`, `NSURLConnection` methods | Track HTTP/HTTPS requests |
| `sqlite.js` | `sqlite3_prepare_v2`, `sqlite3_bind_*` | Log SQL queries and parameters |
| `cookies.js` | `NSHTTPCookieStorage` methods | Monitor cookie read/write |
| `file-access.js` | `NSFileManager` methods | Track filesystem operations |

The `string-compare.js` auxiliary script [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js:1-27]() hooks Objective-C string comparison:

```javascript
// Intercept __NSCFString isEqualToString:
ObjC.classes.__NSCFString['- isEqualToString:'].implementation
// Also hooks NSTaggedPointerString isEqualToString:
```

Sources:
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/]()
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js:1-27]()

#### Device Connection and Frida Server

For physical devices, Frida server is started via SSH:

```python
# mobsf/DynamicAnalyzer/views/ios/frida_core.py
def ssh_frida_server(self):
    """Start frida-server via SSH."""
    # SSH to device, kill existing frida-server, restart
    # Uses paramiko SSHClient
```

The `spawn()` and `session()` methods use `frida.get_device_manager()` to connect via USB or remote device.

Sources:
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:30-321]()

### iOS Testing Operations

iOS testing functions follow a similar structure to Android, exposed through REST endpoints.

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `instrument()` | Spawn app with Frida instrumentation | [mobsf/DynamicAnalyzer/views/ios/tests_frida.py]() |
| `live_api()` | Attach to running process | [mobsf/DynamicAnalyzer/views/ios/tests_frida.py]() |
| `list_apps()` | List installed applications | Queries device via SSH |
| `dump_data()` | Download application data directory | SCP transfer from device |
| `screenshot()` | Capture screen via `xcuitest` or `devicectl` | SSH command execution |

iOS-specific capabilities include WebInspector enablement for Safari debugging and data directory extraction via SCP.

Sources:
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py]()
- [mobsf/DynamicAnalyzer/views/ios/operations.py]()

## Common Features and Capabilities

### Frida Scripting

Both Android and iOS dynamic analysis rely heavily on Frida for instrumentation. The systems provide several types of scripts:

1. **Default Scripts**: Basic instrumentation for common tasks
   - API monitoring
   - Security bypass (SSL pinning, root/jailbreak detection)
   - Debugger detection bypass
   
2. **Auxiliary Scripts**: Additional analysis capabilities
   - Class enumeration
   - Method tracing
   - String monitoring
   - Pattern matching

3. **Custom Scripts**: User-provided JavaScript for specific testing needs

The UI includes a code editor for custom Frida scripts and checkboxes to enable/disable built-in scripts.

Sources:
- [mobsf/DynamicAnalyzer/views/android/frida_core.py:43-96]()
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:62-119]()
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:177-247]()

### Security Testing

Dynamic Analysis in MobSF provides several security-focused testing capabilities:

| Security Test | Android | iOS | Description |
|---------------|---------|-----|-------------|
| API Monitoring | ✓ | ✓ | Track sensitive API calls |
| SSL Pinning Bypass | ✓ | ✓ | Bypass certificate pinning |
| Root/Jailbreak Detection Bypass | ✓ | ✓ | Bypass platform security checks |
| TLS/SSL Security Tests | ✓ | - | Test network security configurations |
| Runtime Cryptography Analysis | ✓ | ✓ | Monitor cryptographic operations |
| Deeplink Testing | ✓ | - | Test URL scheme handling |
| File System Access Monitoring | ✓ | ✓ | Track file operations |
| Data Storage Analysis | ✓ | ✓ | Examine stored data |

These tests help identify security vulnerabilities that may not be apparent in static analysis.

Sources:
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:209-291]()
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:177-202]()
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html:167-231]()

## Integration with Static Analysis

Dynamic Analysis complements Static Analysis in MobSF, providing runtime verification of potential issues identified in static code review. The system allows:

1. Triggering static analysis from dynamic analysis (downloading APK from device)
2. Cross-referencing dynamic findings with static analysis results
3. Combining both approaches in a comprehensive security assessment

This integration provides a more complete view of application security by examining both code and runtime behavior.

Sources:
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:307-347]()

## Conclusion

MobSF's Dynamic Analysis provides a comprehensive framework for testing mobile applications at runtime, enabling security assessments that go beyond static code analysis. By supporting both Android and iOS platforms with platform-specific features and a common set of security testing capabilities, it offers a powerful tool for identifying security vulnerabilities in mobile applications.

The combination of device environment setup, Frida instrumentation, and specialized testing features creates a flexible system that can adapt to various testing requirements and application types.

---

# Page: Android Dynamic Analysis

# Android Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js)
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py](mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py)
- [mobsf/DynamicAnalyzer/views/android/environment.py](mobsf/DynamicAnalyzer/views/android/environment.py)
- [mobsf/DynamicAnalyzer/views/android/tests_common.py](mobsf/DynamicAnalyzer/views/android/tests_common.py)

</details>



This page covers the Android dynamic analysis subsystem: the dashboard view, session setup flow, supported device environments, proxy configuration, and the actions available during a live analysis session. For details on Frida instrumentation during Android analysis, see [3.1.2](#3.1.2). For the runtime testing actions (activity testing, log collection, TLS tests), see [3.1.3](#3.1.3). For Environment setup internals (MobSFying, CA installation, proxy), see [3.1.1](#3.1.1).

---

## Subsystem Overview

Android dynamic analysis runs an APK on a connected Android device or emulator, intercepts its network traffic via mitmproxy/httptools, instruments it with Frida, and collects logs, screenshots, and runtime data. The subsystem is rooted in two primary Django views located in [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py]().

**Diagram: Android Dynamic Analysis — High-Level Flow**

```mermaid
flowchart TD
    Browser["Web Browser / REST Client"]
    DB[("StaticAnalyzerAndroid DB")]
    DeviceADB["ADB-Connected Device\n(Emulator / Genymotion / Corellium)"]
    mitmproxy["mitmproxy / httptools\n(PROXY_PORT)"]
    FridaServer["frida-server\n(/system/fd_server)"]

    Browser --> |"GET /android_dynamic_analysis"| android_dynamic_analysis["android_dynamic_analysis()"]
    android_dynamic_analysis --> |"reads APK records"| DB
    android_dynamic_analysis --> |"Environment.connect()\nget_device_packages()"| DeviceADB

    Browser --> |"GET /dynamic_analyzer/<checksum>"| dynamic_analyzer["dynamic_analyzer()"]
    dynamic_analyzer --> |"reads ACTIVITIES\nEXPORTED_ACTIVITIES\nBROWSABLE_ACTIVITIES"| DB
    dynamic_analyzer --> |"connect_n_mount()\nis_mobsfyied()\nmobsfy_init()"| DeviceADB
    dynamic_analyzer --> |"configure_proxy()\nset_global_proxy()"| mitmproxy
    dynamic_analyzer --> |"frida_setup()\nrun_frida_server()"| FridaServer
```

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:56-236](), [mobsf/DynamicAnalyzer/views/android/environment.py:43-734]()

---

## Entry Point Views

Both views are decorated with `@login_required` and `@permission_required(Permissions.SCAN)` and support both browser (`api=False`) and REST API (`api=True`) modes.

| View Function | Route | Purpose |
|---|---|---|
| `android_dynamic_analysis()` | `/android_dynamic_analysis` | Dashboard: lists all analyzed APKs and device state |
| `dynamic_analyzer()` | `/dynamic_analyzer/<checksum>` | Per-app: sets up and arms the analysis environment |
| `httptools_start()` | `/httptools` | Launches the httptools Web UI and redirects |
| `logcat()` | `/logcat` | Streams live logcat via `StreamingHttpResponse` |
| `trigger_static_analysis()` | `/on_device_static_analyzer/<checksum>` | Pulls APK from device and triggers static analysis |

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:54-347]()

---

### `android_dynamic_analysis()` — Dashboard View

This is the landing page for Android dynamic analysis. It performs the following on each request:

1. Queries `StaticAnalyzerAndroid` for all records with `APP_TYPE='apk'`.
2. For each, checks whether `logcat.txt` exists in the upload directory to determine `DYNAMIC_REPORT_EXISTS`.
3. Calls `get_device()` to resolve the currently configured `MOBSF_DEVICE` identifier.
4. Instantiates `Environment(identifier)` and calls `env.connect()` and `env.get_device_packages()`.
5. Dumps the package list to `<DWD_DIR>/packages.json`.
6. Renders `dynamic_analysis/android/dynamic_analysis.html` with device metadata: `android_version`, `android_sdk`, `proxy_ip`, `proxy_port`, `device_packages`.

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:56-114]()

---

### `dynamic_analyzer()` — Session Setup View

This view is the core of a dynamic analysis session for a specific APK. It accepts `checksum` (MD5 of the APK) and optional query parameters `re_install` (default `1`) and `install` (default `1`).

**Diagram: `dynamic_analyzer()` Setup Sequence**

```mermaid
sequenceDiagram
    participant View as "dynamic_analyzer()"
    participant DB as "StaticAnalyzerAndroid"
    participant Env as "Environment"
    participant ADB as "ADB / Device"
    participant Proxy as "mitmproxy"

    View->>DB: "get(MD5=checksum)"
    DB-->>View: "ACTIVITIES, EXPORTED_ACTIVITIES, BROWSABLE_ACTIVITIES"
    View->>Env: "Environment(identifier)"
    View->>Env: "connect_n_mount()"
    Env->>ADB: "adb kill-server / start-server / connect / root / remount"
    Env->>Env: "get_environment()"
    Env->>Env: "system_check(runtime)"
    View->>Env: "get_android_version()"
    View->>Env: "is_mobsfyied(version)"
    alt "Not MobSFyed"
        View->>Env: "mobsfy_init()"
        Env->>ADB: "frida_setup() / xposed_setup()"
        Env->>ADB: "mobsf_agents_setup()"
    end
    View->>Env: "dz_cleanup(checksum)"
    View->>Proxy: "configure_proxy(package, request)"
    View->>Env: "enable_adb_reverse_tcp(version)"
    View->>Env: "set_global_proxy(version)"
    alt "install == 1"
        View->>Env: "install_apk(apk_path, package, reinstall)"
    end
    View-->>Browser: "render dynamic_analyzer.html"
```

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:117-236]()

---

## The `Environment` Class

The `Environment` class ([mobsf/DynamicAnalyzer/views/android/environment.py:43-734]()) is the central abstraction for all ADB and device interactions. All dynamic analysis views instantiate it directly.

**Diagram: `Environment` class — Key Method Groups**

```mermaid
graph TD
    subgraph "Connection"
        connect["connect()"]
        connect_n_mount["connect_n_mount()"]
        adb_command["adb_command(cmd_list, shell, silent)"]
    end

    subgraph "Device Identification"
        get_environment["get_environment()"]
        get_android_version["get_android_version()"]
        get_android_arch["get_android_arch()"]
        get_android_sdk["get_android_sdk()"]
    end

    subgraph "MobSFying"
        is_mobsfyied["is_mobsfyied(android_version)"]
        mobsfy_init["mobsfy_init()"]
        frida_setup["frida_setup()"]
        xposed_setup["xposed_setup(android_version)"]
        mobsf_agents_setup["mobsf_agents_setup(agent)"]
        run_frida_server["run_frida_server()"]
    end

    subgraph "Proxy Config"
        configure_proxy["configure_proxy(project, request)"]
        install_mobsf_ca["install_mobsf_ca(action)"]
        set_global_proxy["set_global_proxy(version)"]
        unset_global_proxy["unset_global_proxy()"]
        enable_adb_reverse_tcp["enable_adb_reverse_tcp(version)"]
    end

    subgraph "App & Data"
        install_apk["install_apk(apk_path, package, reinstall)"]
        get_device_packages["get_device_packages()"]
        get_apk["get_apk(checksum, package)"]
        android_component["android_component(bin_hash, comp)"]
        dz_cleanup["dz_cleanup(bin_hash)"]
        screen_shot["screen_shot(outfile)"]
        screen_stream["screen_stream()"]
        launch_n_capture["launch_n_capture(package, activity, outfile)"]
    end

    Environment --> Connection
    Environment --> DeviceIdentification
    Environment --> MobSFying
    Environment --> ProxyConfig
    Environment --> AppData
```

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:43-734]()

### Constructor

```
Environment(identifier=None)
```

- `identifier`: ADB device serial or IP:port. If `None`, resolved via `get_device()`.
- `self.frida_str`: versioned marker string `MobSF-Frida-<frida_version>`, written to `/system/.mobsf-f` on the device.
- `self.xposed_str`: marker `b'MobSF-Xposed'`, written to `/system/.mobsf-x` on the device.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:44-52]()

---

## Supported Device Environments

`get_environment()` detects the runtime by querying several device properties via `adb shell getprop`. The result drives environment-specific error messaging and logging.

| Detected Environment | Property Indicators | Returned String |
|---|---|---|
| Android Studio Emulator | `ro.boot.serialno` or `ro.serialno` contains `EMULATOR` | `"emulator"` |
| Genymotion | build props contain `genymotion` (case-insensitive) or `ro.genymotion.version` is set | `"genymotion"` |
| Corellium Android | build props contain `corellium` | `"corellium"` |
| Unknown | None of the above match | `""` (warning logged) |

The maximum supported Android API level is defined as `ANDROID_API_SUPPORTED = 30` ([mobsf/DynamicAnalyzer/views/android/environment.py:40]()). `system_check()` will return `False` and abort setup if the connected device reports a higher API level.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:350-383](), [mobsf/DynamicAnalyzer/views/android/environment.py:506-541]()

---

## MobSFying the Device

"MobSFying" is the one-time process of preparing a clean Android device for MobSF instrumentation. The flow is:

1. `is_mobsfyied(android_version)` — checks for the presence and correctness of `/system/.mobsf-f` (Frida) or `/system/.mobsf-x` (Xposed).
2. If not MobSFyed, `mobsfy_init()` is called, which branches on Android version:
   - **Android 5.0+**: calls `frida_setup()` then `mobsf_agents_setup('frida')`.
   - **Android < 5.0**: calls `xposed_setup(version)` then `mobsf_agents_setup('xposed')`.

**Diagram: MobSFying Decision**

```mermaid
flowchart TD
    A["dynamic_analyzer() called"]
    B["is_mobsfyied(version)"]
    C{"MobSFyed?"}
    D["Skip MobSFying"]
    E["mobsfy_init()"]
    F{"version >= 5?"}
    G["frida_setup()\nmobsf_agents_setup('frida')"]
    H["xposed_setup(version)\nmobsf_agents_setup('xposed')\nstart_clipmon()"]
    I["Warn: xposed_first_run\nReturn error to user"]

    A --> B --> C
    C -- "Yes" --> D
    C -- "No" --> E --> F
    F -- "Yes" --> G
    F -- "No" --> H --> I
```

### `frida_setup()`

- Reads device architecture via `get_android_arch()` → maps to Frida arch (`arm`, `arm64`, `x86`, `x86_64`).
- Downloads or verifies `frida-server-<version>-android-<arch>` binary via `fserver.update_frida_server()`.
- Pushes the binary to `/system/fd_server` and `chmod 755`.

### `mobsf_agents_setup(agent)`

- Calls `create_ca()` to generate the mitmproxy root CA if not present.
- Calls `install_mobsf_ca('install')` to push the CA PEM to `/system/etc/security/cacerts/<hash>.0`.
- Writes the versioned agent marker file (`/system/.mobsf-f` or `/system/.mobsf-x`) to the device.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:563-617](), [mobsf/DynamicAnalyzer/views/android/environment.py:683-712]()

---

## Network Proxy Configuration

MobSF intercepts HTTPS traffic using mitmproxy/httptools. The proxy is configured in `configure_proxy()` which orchestrates:

1. `install_mobsf_ca('install')` — pushes the root CA to the system trust store.
2. `stop_httptools()` — stops any existing httptools instance.
3. `start_proxy(proxy_port, project)` — starts mitmproxy on `PROXY_PORT`.

After the proxy starts, `dynamic_analyzer()` also calls:

- `enable_adb_reverse_tcp(version)` — for Android 5+, runs `adb reverse tcp:<PROXY_PORT> tcp:<PROXY_PORT>` so device traffic reaches the host proxy.
- `set_global_proxy(version)` — sets `http_proxy` in Android global settings to `PROXY_IP:PROXY_PORT`.

For Android versions below 5, `get_proxy_ip()` is used to determine the reachable proxy IP instead of the configured `PROXY_IP`.

At session end, `unset_global_proxy()` removes the proxy settings from the device.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:191-275](), [mobsf/DynamicAnalyzer/views/android/environment.py:277-300]()

---

## APK Installation

`install_apk(apk_path, package, reinstall)` handles installation with the following logic:

- If the package is already installed and `reinstall != '0'`, uninstalls it first.
- Disables install verification: sets `verifier_verify_adb_installs` to `0`.
- Runs `adb install -r -t -d <apk_path>`.
- Verifies installation by checking `pm list packages` output, with a `'\nSuccess'` fallback.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:131-157]()

---

## Runtime Actions

Actions available during an active session are defined in [mobsf/DynamicAnalyzer/views/android/tests_common.py](). Each is an AJAX-compatible POST endpoint.

| Function | Endpoint | Action |
|---|---|---|
| `start_activity()` | `/start_activity` | Launches a named activity via `am start -n` and takes a screenshot |
| `start_deeplink()` | `/start_deeplink` | Fires `am start -a android.intent.action.VIEW -d <url>` |
| `activity_tester()` | `/activity_tester` | Iterates over all exported or all activities, launching each and capturing a screenshot |
| `download_data()` | `/download_data` | Archives `/data/data/<package>/` via `tar` and pulls it to `<UPLD_DIR>/<md5>/` |
| `collect_logs()` | `/collect_logs` | Downloads logcat and dumpsys, force-stops the app, unsets proxy |
| `tls_tests()` | `/tls_tests` | Runs TLS/SSL tests via `run_tls_tests()` then re-enables HTTPS proxy |

The `activity_tester()` function sources the activity lists from `StaticAnalyzerAndroid.ACTIVITIES` and `StaticAnalyzerAndroid.EXPORTED_ACTIVITIES`, which were populated during static analysis. Screenshots are stored under `<UPLD_DIR>/<md5>/screenshots-apk/`.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:50-291]()

---

## Logcat Streaming

`logcat()` supports two modes:

- **HTML page mode**: if `package` query param is present, renders `dynamic_analysis/android/logcat.html`.
- **Streaming mode**: if `app_package` (GET) or `package` (POST) is present, uses `shelljob.proc.Group` to run `adb logcat <pkg>:V *:*` and returns a `StreamingHttpResponse` with `content_type='text/event-stream'` for server-sent events.

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:262-304]()

---

## On-Device Static Analysis

`trigger_static_analysis()` allows pulling an APK from the connected device and scanning it statically without a pre-uploaded file. The flow:

1. Resolves the `package` name from `checksum`.
2. Calls `env.get_apk(checksum, package)` which:
   - Locates the APK's parent directory via `pm path`.
   - Pulls via `adb pull`.
   - If multiple APKs exist (split APK), zips them and renames to `.apks`.
3. Adds the result to the recent scans list via `add_to_recent_scan()`.
4. Redirects to `/static_analyzer/<checksum>/`.

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:307-347](), [mobsf/DynamicAnalyzer/views/android/environment.py:487-504]()

---

## Context Data Passed to Templates

### `android_dynamic_analysis.html` context

| Key | Value |
|---|---|
| `apps` | List of dicts: `ICON_PATH`, `MD5`, `APP_NAME`, `VERSION_NAME`, `FILE_NAME`, `PACKAGE_NAME`, `DYNAMIC_REPORT_EXISTS` |
| `identifier` | ADB device serial |
| `android_version` | Float (e.g. `13.0`) |
| `android_sdk` | String (e.g. `"33"`) |
| `android_supported` | `ANDROID_API_SUPPORTED` constant (`30`) |
| `proxy_ip` | Resolved proxy IP |
| `proxy_port` | `settings.PROXY_PORT` |
| `settings_loc` | Path to MobSF config file |
| `device_packages` | Dict: `{md5: (package_name, apk_path)}` |

### `dynamic_analyzer.html` context

| Key | Value |
|---|---|
| `package` | Package name string |
| `hash` | MD5 checksum |
| `android_version` | Float |
| `activities` | List from `StaticAnalyzerAndroid.ACTIVITIES` |
| `exported_activities` | List from `StaticAnalyzerAndroid.EXPORTED_ACTIVITIES` |
| `deeplinks` | Dict from `StaticAnalyzerAndroid.BROWSABLE_ACTIVITIES` |

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:97-111](), [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:219-230]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-compose_swarm.yml](docker/docker-compose_swarm.yml)
- [docker/nginx.conf](docker/nginx.conf)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js)
- [mobsf/DynamicAnalyzer/tools/webproxy.py](mobsf/DynamicAnalyzer/tools/webproxy.py)
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py](mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py)
- [mobsf/DynamicAnalyzer/views/android/environment.py](mobsf/DynamicAnalyzer/views/android/environment.py)
- [mobsf/DynamicAnalyzer/views/android/frida_server_download.py](mobsf/DynamicAnalyzer/views/android/frida_server_download.py)
- [mobsf/DynamicAnalyzer/views/android/tests_common.py](mobsf/DynamicAnalyzer/views/android/tests_common.py)
- [mobsf/StaticAnalyzer/views/common/firebase.py](mobsf/StaticAnalyzer/views/common/firebase.py)
- [mobsf/StaticAnalyzer/views/ios/icon_analysis.py](mobsf/StaticAnalyzer/views/ios/icon_analysis.py)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)

</details>



This page documents the `Environment` class in `mobsf/DynamicAnalyzer/views/android/environment.py`, which is responsible for the full lifecycle of preparing an Android device or emulator for dynamic analysis. This includes ADB connectivity, device fingerprinting, MobSFying (agent installation), Root CA deployment, and proxy configuration.

For the higher-level view of how `dynamic_analyzer()` calls into this class, see [Android Dynamic Analysis](#3.1). For the Frida instrumentation that runs after the environment is set up, see [Frida Instrumentation (Android)](#3.1.2).

---

## Overview

Before any app can be analyzed dynamically, MobSF must connect to the Android runtime over ADB, verify it is writable, confirm or install MobSF agents, push a Root CA certificate for HTTPS interception, and configure a global HTTP proxy. All of this is orchestrated through the `Environment` class.

The constant `ANDROID_API_SUPPORTED = 30` (line 40) defines the maximum supported Android API level for dynamic analysis.

**Supported environments** detected by the class:

| Environment | Detection Criteria | `get_environment()` return value |
|---|---|---|
| Android Studio Emulator | `ro.boot.serialno` or `ro.build.user` contains `EMULATOR` | `'emulator'` |
| Genymotion | `ro.manufacturer.geny-def` or `ro.genymotion.version` set | `'genymotion'` |
| Corellium ARM Android | `ro.boot.serialno` contains `corellium` | `'corellium'` |
| Unknown | None of the above | `''` (warning logged) |

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:40-382]()

---

## Class Initialization

```
Environment(identifier=None)
```

[mobsf/DynamicAnalyzer/views/android/environment.py:43-52]()

| Attribute | Value |
|---|---|
| `self.identifier` | ADB device serial (from arg or `get_device()` utility) |
| `self.tools_dir` | `settings.TOOLS_DIR` — path to bundled tool assets |
| `self.frida_str` | `b'MobSF-Frida-{frida_version}'` — marker written to device |
| `self.xposed_str` | `b'MobSF-Xposed'` — marker written to device for Xposed environments |

The `identifier` is the ADB device serial (e.g., `emulator-5554` or `192.168.1.100:5555`). If not provided, `get_device()` from `mobsf.MobSF.utils` resolves it from `settings`.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:43-52]()

---

## ADB Command Wrapper

All ADB calls go through `adb_command(cmd_list, shell=False, silent=False)`.

[mobsf/DynamicAnalyzer/views/android/environment.py:159-175]()

It prepends `[adb, '-s', self.identifier]` to every command, optionally inserting `shell` between the device flag and the command. Failures are swallowed when `silent=True`. This wrapper is used by nearly every other method in the class.

**Title: ADB Command Wrapper Data Flow**

```mermaid
flowchart LR
    caller["caller method"]
    adb_command["adb_command(cmd_list, shell, silent)"]
    get_adb["get_adb()"]
    subprocess["subprocess.check_output"]
    result["raw bytes output"]

    caller --> adb_command
    adb_command --> get_adb
    get_adb -->|"adb binary path"| adb_command
    adb_command --> subprocess
    subprocess --> result
    result --> caller
```

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:159-175]()

---

## ADB Connection and System Check: `connect_n_mount()`

This is the primary entry point called by `dynamic_analyzer()` before any other setup.

[mobsf/DynamicAnalyzer/views/android/environment.py:82-115]()

**Title: connect_n_mount() Execution Sequence**

```mermaid
sequenceDiagram
    participant DA as "dynamic_analyzer()"
    participant E as "Environment"
    participant ADB as "adb subprocess"
    participant SYS as "system_check()"

    DA->>E: connect_n_mount()
    E->>ADB: kill-server
    E->>ADB: start-server
    E->>ADB: connect {identifier}
    ADB-->>E: output
    E->>E: check_connect_error(output)
    E->>ADB: adb root
    E->>ADB: connect {identifier}
    E->>E: get_environment()
    E->>ADB: remount
    E->>SYS: system_check(runtime)
    SYS-->>E: True / False
    E-->>DA: True / False
```

`system_check()` verifies:
1. Android API level is within `ANDROID_API_SUPPORTED` (≤ 30).
2. `/system` is writable by attempting `touch /system/test` and checking for `Read-only` in stderr.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:82-115](), [mobsf/DynamicAnalyzer/views/android/environment.py:506-541]()

---

## MobSFying: Checking and Initializing the Device

### `is_mobsfyied(android_version)`

[mobsf/DynamicAnalyzer/views/android/environment.py:563-583]()

Checks if the device was previously prepared by reading a marker file from `/system/`:

| Android Version | Marker File | Expected Content |
|---|---|---|
| `< 5` | `/system/.mobsf-x` | `self.xposed_str` (`b'MobSF-Xposed'`) |
| `>= 5` | `/system/.mobsf-f` | `self.frida_str` (`b'MobSF-Frida-{version}'`) |

If the file is absent or the content does not match, the device is considered not MobSFyed (e.g., outdated Frida version).

### `mobsfy_init()`

[mobsf/DynamicAnalyzer/views/android/environment.py:585-600]()

Dispatches based on Android version:

- **Android < 5**: calls `xposed_setup(version)` then `mobsf_agents_setup('xposed')`
- **Android ≥ 5**: calls `frida_setup()` then `mobsf_agents_setup('frida')`

**Title: mobsfy_init() Dispatch and Agent Setup**

```mermaid
flowchart TD
    mobsfy_init["mobsfy_init()"]
    get_ver["get_android_version()"]
    check["version < 5?"]
    xposed["xposed_setup(version)"]
    frida["frida_setup()"]
    agents_x["mobsf_agents_setup('xposed')"]
    agents_f["mobsf_agents_setup('frida')"]
    done["return version"]

    mobsfy_init --> get_ver
    get_ver --> check
    check -->|"Yes"| xposed
    check -->|"No"| frida
    xposed --> agents_x
    frida --> agents_f
    agents_x --> done
    agents_f --> done
```

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:563-600]()

---

## Frida Server Setup: `frida_setup()`

[mobsf/DynamicAnalyzer/views/android/environment.py:683-712]()

1. Reads device CPU ABI via `getprop ro.product.cpu.abi`.
2. Maps ABI to a Frida architecture string:

| ABI | Frida arch |
|---|---|
| `armeabi-v7a`, `armeabi` | `arm` |
| `arm64-v8a` | `arm64` |
| `x86` | `x86` |
| `x86_64` | `x86_64` |

3. Calls `fserver.update_frida_server(frida_arch, frida_version)` from `frida_server_download.py` to download the binary to `settings.DWD_DIR` if it does not already exist.
4. Pushes the binary to `/system/fd_server` on the device and sets permissions to `755`.

`run_frida_server()` [mobsf/DynamicAnalyzer/views/android/environment.py:714-734]() starts `/system/fd_server` in a background daemon thread via ADB shell. If it is already running in the process list, the start is skipped.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:683-734](), [mobsf/DynamicAnalyzer/views/android/frida_server_download.py:55-80]()

---

## Xposed Setup: `xposed_setup(android_version)`

[mobsf/DynamicAnalyzer/views/android/environment.py:619-681]()

Used only for Android < 5 (KitKat and below). Installs several APKs from `settings.TOOLS_DIR/onDevice/xposed/`:

| Package | Purpose |
|---|---|
| `ClipDump.apk` | Clipboard monitoring agent |
| `Xposed.apk` (< 5) or `XposedInstaller_3.1.5.apk` (≥ 5) | Xposed framework |
| `Droidmon.apk` | API call logging (KitKat only) |
| `JustTrustMe.apk` | SSL pinning bypass |
| `mobi.acpm.sslunpinning_v2_...apk` | Additional SSL unpinning |
| `mobi.acpm.proxyon_v1_...apk` | Proxy enablement |
| `com.devadvance.rootcloak2_...apk` | Root detection cloaking |
| `AndroidBluePill.apk` | Anti-detection |

After installation, the Xposed installer activity is launched. The `dynamic_analyzer()` caller then requires a manual device reboot to activate the framework.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:619-681]()

---

## Agent Marker Files: `mobsf_agents_setup(agent)`

[mobsf/DynamicAnalyzer/views/android/environment.py:602-617]()

After agent installation, this method:

1. Calls `create_ca()` to ensure the mitmproxy Root CA exists on the host.
2. Calls `install_mobsf_ca('install')` to push the CA to the device.
3. Writes an agent marker file to `/system/.mobsf-f` (Frida) or `/system/.mobsf-x` (Xposed) containing the agent version string. This file is read by `is_mobsfyied()` on subsequent analyses to detect stale installations.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:602-617]()

---

## Root CA Installation: `install_mobsf_ca(action)`

[mobsf/DynamicAnalyzer/views/android/environment.py:199-228]()

Pushes or removes the mitmproxy Root CA certificate so HTTPS traffic can be intercepted.

1. Reads the PEM file path via `get_ca_file()` from `mobsf/DynamicAnalyzer/tools/webproxy.py`.
2. Computes the Android-format CA filename hash from the certificate's subject using OpenSSL's MD5-based subject hash:
   ```
   /system/etc/security/cacerts/{hex_hash}.0
   ```
3. On `action='install'`: pushes the PEM file to the computed path and sets permissions `644`.
4. On `action='remove'`: removes the file via `adb shell rm`.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:199-228](), [mobsf/DynamicAnalyzer/tools/webproxy.py:59-77]()

---

## Proxy Configuration

### `configure_proxy(project, request)`

[mobsf/DynamicAnalyzer/views/android/environment.py:191-197]()

Orchestrates the full proxy setup:
1. Installs the MobSF Root CA (`install_mobsf_ca('install')`).
2. Stops any existing httptools instance (`stop_httptools`).
3. Starts httptools in capture mode on `settings.PROXY_PORT` for the given `project` (package name).

### `set_global_proxy(version)`

[mobsf/DynamicAnalyzer/views/android/environment.py:230-250]()

Sets the Android system-wide HTTP proxy via `adb shell settings put global http_proxy`:

| Android Version | Proxy IP Source |
|---|---|
| `< 5` | `get_proxy_ip(self.identifier)` (network-reachable IP) |
| `>= 5` | `settings.PROXY_IP` (direct setting) |

Versions below 4.4 are not supported — only a manual setup warning is logged.

### `unset_global_proxy()`

[mobsf/DynamicAnalyzer/views/android/environment.py:252-275]()

Clears the global proxy by deleting `http_proxy`, `global_http_proxy_host`, and `global_http_proxy_port` settings and resetting to `:0`.

### `enable_adb_reverse_tcp(version)`

[mobsf/DynamicAnalyzer/views/android/environment.py:277-300]()

Android 5+ only. Sets up `adb reverse tcp:{PROXY_PORT} tcp:{PROXY_PORT}` so that the device can reach MobSF's proxy on `localhost` without needing a routable IP. If the stderr contains `error: closed`, it logs a warning suggesting manual proxy configuration.

**Title: Proxy Setup Data Flow**

```mermaid
flowchart LR
    DA["dynamic_analyzer()"]
    configure_proxy["configure_proxy(project, request)"]
    install_ca["install_mobsf_ca('install')"]
    stop_httptools["stop_httptools()"]
    start_proxy["start_proxy(port, project)"]
    enable_tcp["enable_adb_reverse_tcp(version)"]
    set_proxy["set_global_proxy(version)"]
    device["/system/etc/security/cacerts/"]
    httptools["httptools capture process"]
    adb_reverse["adb reverse tcp"]

    DA --> configure_proxy
    configure_proxy --> install_ca
    configure_proxy --> stop_httptools
    configure_proxy --> start_proxy
    DA --> enable_tcp
    DA --> set_proxy
    install_ca --> device
    start_proxy --> httptools
    enable_tcp --> adb_reverse
```

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:191-300](), [mobsf/DynamicAnalyzer/tools/webproxy.py:40-56]()

---

## Dynamic Analyzer Integration

The `dynamic_analyzer()` view in `mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py` calls into `Environment` in the following sequence:

**Title: dynamic_analyzer() Environment Setup Call Sequence**

```mermaid
sequenceDiagram
    participant View as "dynamic_analyzer()"
    participant Env as "Environment"
    participant FS as "frida_server_download"

    View->>Env: Environment(identifier)
    View->>Env: connect_n_mount()
    Env-->>View: True / False

    View->>Env: get_android_version()
    Env-->>View: version (float)

    View->>Env: is_mobsfyied(version)
    Env-->>View: True / False

    alt "Not MobSFyed"
        View->>Env: mobsfy_init()
        Env->>FS: update_frida_server(arch, version)
        FS-->>Env: True / False
        Env-->>View: version / False
    end

    View->>Env: dz_cleanup(checksum)
    View->>Env: configure_proxy(package, request)
    View->>Env: enable_adb_reverse_tcp(version)
    View->>Env: set_global_proxy(version)
    View->>Env: install_apk(apk_path, package, reinstall)
    Env-->>View: status, output
```

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:119-236](), [mobsf/DynamicAnalyzer/views/android/environment.py:43-734]()

---

## Device Information Methods

These utility methods query device properties and are used throughout the setup and runtime phases:

| Method | ADB Command | Returns |
|---|---|---|
| `get_android_version()` | `getprop ro.build.version.release` | `float` (e.g., `12.0`) |
| `get_android_arch()` | `getprop ro.product.cpu.abi` | `str` (e.g., `arm64-v8a`) |
| `get_android_sdk()` | `getprop ro.build.version.sdk` | `str` (e.g., `'30'`) |
| `get_environment()` | multiple `getprop` calls | `'emulator'`, `'genymotion'`, `'corellium'`, or `''` |

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:350-408]()

---

## Additional Utility Methods

| Method | Description |
|---|---|
| `dz_cleanup(bin_hash)` | Removes screenshot cache and recreates the screenshots directory for a fresh analysis run. |
| `start_clipmon()` | Starts the `opensecurity.clipdump/.ClipDumper` service for clipboard monitoring (Xposed environments). |
| `screen_shot(outfile)` | Captures a screenshot to `/data/local/screen.png` and pulls it to a local path. |
| `screen_stream()` | Captures and returns a base64-encoded PNG for live screen streaming. |
| `install_apk(apk_path, package, reinstall)` | Installs an APK, optionally uninstalling first, and verifies installation via `pm list packages`. |
| `android_component(bin_hash, comp)` | Reads activities, services, receivers, providers, libraries, or exported activities from the `StaticAnalyzerAndroid` model for the given MD5. |
| `get_device_packages()` | Lists all third-party packages on the device with their APK paths and MD5 checksums. |
| `get_apk(checksum, package)` | Downloads the APK from the device to `settings.UPLD_DIR` for on-device static analysis. |
| `launch_n_capture(package, activity, outfile)` | Launches an activity via `am start` and captures a screenshot after a configurable sleep (`ACTIVITY_TESTER_SLEEP`, default 3s). |
| `run_app(package)` | Launches an app's main launcher activity via `monkey`. |

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:177-562]()

---

# Page: Frida Instrumentation (Android)

# Frida Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js)
- [mobsf/DynamicAnalyzer/views/android/frida_core.py](mobsf/DynamicAnalyzer/views/android/frida_core.py)
- [mobsf/DynamicAnalyzer/views/android/tests_frida.py](mobsf/DynamicAnalyzer/views/android/tests_frida.py)
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py](mobsf/DynamicAnalyzer/views/ios/frida_core.py)
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py](mobsf/DynamicAnalyzer/views/ios/tests_frida.py)
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)

</details>



This document describes iOS-specific Frida instrumentation capabilities in MobSF's dynamic analysis framework. It covers script organization, instrumentation modes, built-in security bypass scripts, auxiliary hooks for runtime analysis, and RPC-based dynamic class/method inspection. For Android Frida instrumentation, see [3.1.2](#3.1.2). For iOS Corellium integration and device management, see [3.2.1](#3.2.1).

## Overview

MobSF uses Frida to perform runtime instrumentation of iOS applications during dynamic analysis. The `Frida` class orchestrates script injection, manages the Frida session lifecycle, and handles communication with the Frida server running on the iOS device (physical jailbroken device or Corellium VM). The system supports multiple instrumentation modes and provides a library of pre-built scripts for jailbreak detection bypass, data dumping, and method tracing.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:1-340]()

## Architecture

```mermaid
graph TB
    subgraph "Web UI"
        UI["dynamic_analyzer.html<br/>Script Selection UI"]
    end
    
    subgraph "API Layer"
        API["ios_instrument()<br/>tests_frida.py:41-122"]
    end
    
    subgraph "Frida Core"
        FC["Frida Class<br/>frida_core.py:32-340"]
        
        FC --> spawn["spawn()<br/>Spawn app with PID"]
        FC --> session["session(pid, bundle_id)<br/>Attach to existing process"]
        FC --> ps["ps()<br/>Enumerate processes"]
        FC --> get_script["get_script()<br/>Assemble final script"]
        FC --> api_handler["api_handler(api)<br/>Call RPC functions"]
    end
    
    subgraph "Script Organization"
        default["default/<br/>jailbreak_bypass.js"]
        dump["dump/<br/>data-dir.js<br/>nsuserdefaults.js<br/>crypto.js, etc."]
        auxiliary["Auxiliary Scripts<br/>Generated in Python"]
        rpc["rpc/<br/>RPC export functions"]
        custom["Custom Code<br/>User-defined JS"]
    end
    
    subgraph "Frida Server"
        FServer["frida-server<br/>iOS Device/VM"]
        Device["get_remote_device()<br/>frida.get_remote_device()"]
    end
    
    subgraph "Output Files"
        frida_log["mobsf_frida_out.txt"]
        dump_file["mobsf_dump_file.txt"]
        container_file["mobsf_app_container_path.txt"]
        rpc_classes["mobsf_rpc_classes.txt"]
        rpc_methods["mobsf_rpc_methods.txt"]
    end
    
    UI --> API
    API --> FC
    
    get_script --> default
    get_script --> dump
    get_script --> auxiliary
    get_script --> rpc
    get_script --> custom
    
    spawn --> Device
    session --> Device
    ps --> Device
    Device --> FServer
    
    FC --> frida_log
    FC --> dump_file
    FC --> container_file
    api_handler --> rpc_classes
    api_handler --> rpc_methods
    
    style FC fill:#f9f9f9
    style get_script fill:#e8f4f8
```

**Diagram: iOS Frida Instrumentation Architecture**

The `Frida` class is initialized with connection parameters, bundle ID, and script selections. The `get_script()` method assembles the final JavaScript by combining default scripts, dump scripts, auxiliary scripts, RPC exports, and custom code. The assembled script is injected via `spawn()` (new app instance) or `session()` (existing process). Responses are handled by `frida_response()` which writes to output files based on message prefixes.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:32-340](), [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122]()

## Script Organization

Frida scripts are organized in the directory structure `TOOLS_DIR/frida_scripts/ios/` with the following subdirectories:

| Directory | Purpose | Selection Method |
|-----------|---------|------------------|
| `default/` | Built-in security bypass scripts (jailbreak detection) | Checkbox selection: `default_hooks` |
| `dump/` | Data extraction scripts (cookies, keychain, NSUserDefaults, etc.) | Checkbox selection: `dump_hooks` |
| `rpc/` | RPC function exports for dynamic class/method inspection | Automatically included (wildcard `*`) |
| N/A | Auxiliary scripts | Generated dynamically in Python based on `auxiliary_hooks` |
| N/A | Custom code | User-provided JavaScript from code editor |

The `get_scripts()` method loads scripts from disk:

```mermaid
graph LR
    A["get_scripts(script_type, selected_scripts)"] --> B["Iterate frida_dir/script_type/*.js"]
    B --> C{Selected?}
    C -->|Yes| D["Read script content"]
    C -->|No| E["Skip"]
    D --> F["Append to combined_script[]"]
    F --> G["Return header + combined_script"]
```

**Diagram: Script Loading Logic**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:65-78]()

## Instrumentation Modes

MobSF supports three instrumentation modes:

### Spawn Mode

Spawns a new instance of the target application and injects scripts immediately:

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant API as ios_instrument()
    participant Frida as Frida.spawn()
    participant Device as frida.get_remote_device()
    participant App as iOS App
    
    UI->>API: POST frida_action=spawn
    API->>Frida: spawn()
    Frida->>Frida: clean_up()
    Frida->>Device: spawn([bundle_id])
    Device-->>Frida: PID
    Note over Frida: Store in global _PID
    Frida->>API: Return
    API->>Frida: session(None, None)
    Frida->>Device: attach(_PID)
    Device-->>Frida: session
    Frida->>Frida: create_script(get_script())
    Frida->>App: Inject & load script
```

**Diagram: Spawn Mode Execution Flow**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:178-209](), [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:98-100]()

### Session Mode

Attaches to an already running process (frontmost app or existing spawn):

```mermaid
graph TD
    A["session(pid, bundle_id)"] --> B{pid provided?}
    B -->|Yes| C["Use provided pid and bundle_id"]
    B -->|No| D["Get frontmost app"]
    D --> E{Frontmost != _PID?}
    E -->|Yes| F["Update _PID to frontmost.pid"]
    E -->|No| G["Keep current _PID"]
    C --> H["device.attach(_PID)"]
    F --> H
    G --> H
    H --> I{Attach failed?}
    I -->|Yes| J["spawn() again"]
    J --> K["device.attach(_PID)"]
    I -->|No| L["create_script()"]
    K --> L
    L --> M["script.on('message', frida_response)"]
    M --> N["script.load()"]
    N --> O["device.resume(_PID)"]
    O --> P["api_handler(script.exports_sync)"]
```

**Diagram: Session Mode Logic Flow**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:210-254]()

### Process Enumeration

The `ps()` method enumerates running applications for attachment:

```mermaid
graph LR
    A["ps()"] --> B["device.enumerate_applications(scope='minimal')"]
    B --> C{ServerNotRunning?}
    C -->|Yes| D["frida_ssh_forward()"]
    D --> E["Retry enumerate"]
    C -->|No| F["Iterate processes"]
    E --> F
    F --> G["Filter PID != 0"]
    G --> H["Return list of<br/>{pid, name, identifier}"]
```

**Diagram: Process Enumeration Flow**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:256-277]()

## Script Assembly and Injection

The `get_script()` method assembles the final JavaScript code:

```mermaid
graph TD
    A["get_script()"] --> B["Initialize rpc_list, scripts[]"]
    B --> C["Append self.code (custom)"]
    C --> D["Extend get_scripts('default', self.defaults)"]
    D --> E["Extend get_scripts('dump', self.dump)"]
    E --> F["Extend get_scripts('rpc', ['*'])"]
    F --> G["Extend get_auxiliary()"]
    G --> H["Assemble RPC exports string"]
    H --> I["Combine all scripts"]
    I --> J{Bridge loader available?}
    J -->|Yes| K["inject_bridge_support(final, 'objc')"]
    J -->|No| L["Use final as-is"]
    K --> M["Return final script"]
    L --> M
```

**Diagram: Script Assembly Process**

The final script structure:
```javascript
rpc.exports = {
  getLoadedClasses: function() { ... },
  getMethods: function() { ... },
  // ... other RPC functions
};

setTimeout(function() {
  // Custom code
  // Default scripts
  // Dump scripts
  // Auxiliary scripts
}, 1000)
```

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:108-138](), [mobsf/DynamicAnalyzer/views/common/frida.py]()

## Default Scripts

### Jailbreak Detection Bypass

The primary default script is `jailbreak_bypass.js`, which hooks multiple jailbreak detection mechanisms:

| Hook Type | Implementation | Description |
|-----------|----------------|-------------|
| Native `stat64` | Intercepts `libSystem.B.dylib!stat64` | Returns `-1` for jailbreak-related paths |
| Native `stat` | Intercepts `libSystem.B.dylib!stat` | Returns `-1` for jailbreak-related paths |
| ObjC pattern | Enumerates `*[* *jail**]` | Replaces return value with `0x0` |
| File existence | Enumerates `*[* fileExistsAtPath*]` | Returns `0x0` for jailbreak paths |
| URL scheme | Enumerates `*[* canOpenURL*]` | Returns `0x0` for `cydia://` URLs |

**Protected Paths:**
The script maintains a comprehensive list of jailbreak-related paths including:
- `/Applications/Cydia.app`
- `/bin/bash`, `/bin/su`
- `/usr/sbin/frida-server`
- `/Library/MobileSubstrate/MobileSubstrate.dylib`
- `/private/var/lib/cydia`
- And 80+ additional paths

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js:1-220]()

## Dump Scripts

Dump scripts extract sensitive data from the running application and write to `mobsf_dump_file.txt` with the prefix `[MBSFDUMP]`:

### Data Directory Dumping

`data-dir.js` lists files in the app's home directory with their data protection keys:

```javascript
function getDataProtectionKeysForAllPaths() {
    // Lists NSFileProtectionKey for all files
    // Returns: [{path: "...", fileProtectionKey: "..."}]
}
```

Output format: `{'[MBSFDUMP] datadir': [{path: "...", fileProtectionKey: "..."}, ...]}`

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js:1-139]()

### NSUserDefaults Dumping

`nsuserdefaults.js` extracts application preferences:

```javascript
function ns_userdefaults() {
    var NSUserDefaults = ObjC.classes.NSUserDefaults;
    var NSDictionary = NSUserDefaults.alloc().init().dictionaryRepresentation();
    send(JSON.stringify({'[MBSFDUMP] nsuserdefaults': convertNsDictionaryToJson(NSDictionary)}));
}
```

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js:1-35]()

### Other Dump Scripts

Additional dump scripts follow the same pattern for:
- `crypto.js` - Crypto operations (CCCrypt, SecKey operations)
- `cookies.js` - HTTP cookies from NSHTTPCookieStorage
- `file-access.js` - File I/O operations
- `json.js` - JSON serialization/deserialization
- `keychain.js` - Keychain queries
- `network.js` - Network requests
- `nslog.js` - NSLog messages
- `pasteboard.js` - Clipboard data
- `sqlite.js` - SQLite queries
- `text-inputs.js` - Text field input
- `nsurlcredentialstorage.js` - Stored credentials

All dump scripts send data with the `[MBSFDUMP]` prefix for consistent parsing.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:65-78]()

## Auxiliary Scripts

Auxiliary scripts are generated dynamically in Python for runtime analysis:

```mermaid
graph TD
    A["get_auxiliary()"] --> B{auxiliary type?}
    B -->|enum_class| C["get_loaded_classes()"]
    B -->|enum_class_methods| D["get_loaded_classes_methods()"]
    B -->|string_capture| E["string_capture()"]
    B -->|string_compare| F["string_compare()"]
    B -->|enum_methods| G["get_methods(class_name)"]
    B -->|search_class| H["class_pattern(pattern)"]
    B -->|search_method| I["classes_with_method(method)"]
    B -->|trace_class| J["class_trace(class_list)"]
    
    C --> K["Return JavaScript string"]
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```

**Diagram: Auxiliary Script Selection**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:80-106]()

### Class Enumeration

```javascript
// get_loaded_classes()
send("[AUXILIARY] Enumerating Objective-C Classes");
Object.keys(ObjC.classes).forEach(function(className) {
    send("[AUXILIARY] " + className);
});
```

### Method Enumeration

```javascript
// get_methods(class_name)
var targetClass = ObjC.classes[className];
var methods = targetClass.$ownMethods;
methods.forEach(function(method) {
    send("[AUXILIARY] " + className + "." + method);
});
```

### Class Pattern Search

```javascript
// class_pattern(pattern)
Object.keys(ObjC.classes).forEach(function(className) {
    if (className.match(new RegExp(pattern))) {
        send("[AUXILIARY] Match: " + className);
    }
});
```

### Method Tracing

```javascript
// class_trace(class_list)
classes.forEach(function(className) {
    var targetClass = ObjC.classes[className];
    targetClass.$ownMethods.forEach(function(method) {
        Interceptor.attach(targetClass[method].implementation, {
            onEnter: function(args) {
                send("[AUXILIARY] Call: " + className + "." + method);
            }
        });
    });
});
```

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_auxiliary_scripts.py]()

## RPC Functions

RPC functions enable dynamic inspection via `script.exports_sync`:

| RPC Function | Purpose | Parameters | Output File |
|--------------|---------|------------|-------------|
| `getLoadedClasses` | List all loaded classes | Optional pattern (regex) | `mobsf_rpc_classes.txt` |
| `getMethods` | List methods in a class | `className`, optional `methodPattern` | `mobsf_rpc_methods.txt` |
| `getImplementations` | Find method implementations | `className`, `methodName` | `mobsf_rpc_impl.txt` |
| `get_container` | Get app container path | None | `mobsf_app_container_path.txt` |

### RPC Invocation Flow

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant API as ios_instrument()
    participant Frida as Frida.session()
    participant Script as Frida Script
    participant Handler as api_handler()
    
    UI->>API: POST with extras<br/>{rclass_action, rclass_pattern}
    API->>Frida: session()
    Frida->>Script: create_script(get_script())
    Script-->>Frida: script.exports_sync
    Frida->>Handler: api_handler(api)
    Handler->>Script: api.getLoadedClasses(pattern)
    Script-->>Handler: [class1, class2, ...]
    Handler->>Handler: Write to mobsf_rpc_classes.txt
```

**Diagram: RPC Function Invocation**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:279-325]()

### RPC Handler Implementation

The `api_handler()` method processes RPC requests based on `extras` parameters:

| Parameter | Action | RPC Call |
|-----------|--------|----------|
| `rclass_action=raction` | Enumerate all classes | `api.getLoadedClasses()` |
| `rclass_pattern` | Search classes by pattern | `api.getLoadedClasses('/pattern/i')` |
| `rclass_name + rmethod_name` | Get specific methods | `api.getMethods(class)` |
| `rmethod_pattern` | Get methods matching pattern | `api.getMethods(class, '/pattern/i')` |
| `rclass_name + rmethod_name` (impl) | Get implementations | `api.getImplementations(class, method)` |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:279-325]()

## Response Handling

The `frida_response()` method processes messages from injected scripts:

```mermaid
graph TD
    A["frida_response(message, data)"] --> B{Has payload?}
    B -->|No| C["Log error message"]
    B -->|Yes| D{Message prefix?}
    
    D -->|"[MBSFDUMP]"| E["Write to mobsf_dump_file.txt"]
    D -->|"[Jailbreak Detection Bypass]"| F["Write to mobsf_frida_out.txt"]
    D -->|"[AUXILIARY]"| G["Replace prefix with [*]<br/>Write to mobsf_frida_out.txt"]
    D -->|Other| H["Log debug message<br/>Write to mobsf_frida_out.txt"]
```

**Diagram: Message Routing Logic**

Output files:
- `mobsf_frida_out.txt` - General Frida logs, auxiliary output, bypass notifications
- `mobsf_dump_file.txt` - Structured data from dump scripts (JSON format)
- `mobsf_app_container_path.txt` - App container path from RPC
- `mobsf_rpc_classes.txt` - Class enumeration results
- `mobsf_rpc_methods.txt` - Method enumeration results
- `mobsf_rpc_impl.txt` - Implementation search results

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:140-161]()

## Bridge Loader (Frida 17.0.0+)

Starting with Frida 17.0.0, JavaScript bridges are required for Java/ObjC interop. The `BridgeLoader` class automatically injects bridge support:

```mermaid
graph TD
    A["get_script()"] --> B{Bridge required?}
    B -->|Yes| C["bridge_loader.is_required_and_available()"]
    C -->|True| D["bridge_loader.inject_bridge_support(script, 'objc')"]
    C -->|False| E["Use script as-is"]
    D --> F["Return augmented script"]
    E --> F
    
    B -->|No| E
```

**Diagram: Bridge Injection Logic**

The bridge loader prepends necessary bridge code to enable `ObjC.classes`, `ObjC.available`, and other Objective-C runtime APIs in Frida 17.0.0+.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:123-137](), [mobsf/DynamicAnalyzer/views/common/frida.py]()

## SSH Port Forwarding

For Corellium VMs (which use SSH bastion hosts), Frida server is not directly reachable. The `frida_ssh_forward()` method establishes an SSH tunnel:

```mermaid
graph LR
    A["spawn()"] --> B{ServerNotRunning?}
    B -->|Yes| C["frida_ssh_forward()"]
    C --> D["ssh_jumphost_port_forward(ssh_string)"]
    D --> E["Open SSH tunnel:<br/>localhost:27042 -> device:27042"]
    E --> F["time.sleep(3)"]
    F --> G["Retry frida.get_remote_device()"]
```

**Diagram: SSH Tunnel Setup for Corellium**

This enables Frida client to connect to `localhost:27042` which forwards to the Frida server on the Corellium VM.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:163-176](), [mobsf/DynamicAnalyzer/views/ios/corellium_ssh.py]()

## API Endpoint

The `ios_instrument()` function provides the REST API endpoint:

**Endpoint:** `POST /dynamic_analysis/ios_instrument`

**Parameters:**
- `frida_action` - `spawn`, `session`, `ps`, or `get`
- `instance_id` - Corellium instance ID
- `bundle_id` - iOS bundle identifier
- `hash` - MD5 hash of IPA
- `default_hooks` - Comma-separated list of default scripts
- `dump_hooks` - Comma-separated list of dump scripts
- `auxiliary_hooks` - Comma-separated list of auxiliary scripts
- `frida_code` - Custom JavaScript code
- `pid` - (Optional) PID to attach to
- `new_bundle_id` - (Optional) Different bundle ID to attach to
- `class_name`, `class_search`, `method_search`, `class_trace` - Auxiliary parameters

**Response:**
```json
{
  "status": "ok" | "failed",
  "message": "..." | [process_list] | injected_code
}
```

Sources: [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:38-122]()

## UI Integration

The dynamic analyzer UI provides script selection and code editing:

**Script Selection Checkboxes:**
- Default: `jailbreak_bypass`
- Dump: `network`, `crypto`, `cookies`, `file-access`, `json`, `sqlite`, `data-dir`, `keychain`, `nslog`, `text-inputs`, `nsurlcredentialstorage`, `nsuserdefaults`, `pasteboard`
- Auxiliary: `enum_class`, `enum_class_methods`, `string_capture`, `string_compare`, `enum_methods`, `search_class`, `search_method`, `trace_class`

**Code Editor:**
CodeMirror instance with JavaScript mode and JSHint linting for custom code entry.

**Action Buttons:**
- `Run` - Start app without instrumentation
- `Spawn & Inject` - Spawn new instance with scripts
- `Inject` - Inject into existing session
- `Attach` - Attach to selected process
- `Injected Code` - View assembled script

Sources: [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html:172-298]()

---

# Page: Runtime Testing and Data Collection

# Runtime Testing and Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js)
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py](mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py)
- [mobsf/DynamicAnalyzer/views/android/environment.py](mobsf/DynamicAnalyzer/views/android/environment.py)
- [mobsf/DynamicAnalyzer/views/android/frida_core.py](mobsf/DynamicAnalyzer/views/android/frida_core.py)
- [mobsf/DynamicAnalyzer/views/android/tests_common.py](mobsf/DynamicAnalyzer/views/android/tests_common.py)
- [mobsf/DynamicAnalyzer/views/android/tests_frida.py](mobsf/DynamicAnalyzer/views/android/tests_frida.py)
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py](mobsf/DynamicAnalyzer/views/ios/frida_core.py)
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py](mobsf/DynamicAnalyzer/views/ios/tests_frida.py)
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html)

</details>



This page documents the interactive testing actions available during an active Android dynamic analysis session: launching activities, firing deep links, automated activity traversal, capturing device data, collecting logs, and running TLS/SSL security tests.

For the environment setup that precedes these actions (ADB connection, MobSFying, proxy configuration), see [Environment Setup](#3.1.1). For Frida instrumentation and API monitoring, see [Frida Instrumentation (Android)](#3.1.2). For the overall dynamic analysis session entry point, see [Android Dynamic Analysis](#3.1).

---

## Session Context

After `dynamic_analyzer()` ([mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:119-236]()) sets up the environment and installs the APK, the user interacts with the app through a set of AJAX-driven testing actions rendered in `dynamic_analyzer.html`. Each action is handled by a dedicated view function in `tests_common.py`, all of which instantiate `Environment()` to run ADB commands against the connected device.

**Runtime testing actions flow:**

```mermaid
graph TD
    subgraph "Browser (dynamic_analyzer.html)"
        UI1["\"#expactt - Exported Activity Tester\""]
        UI2["\"#actt - Activity Tester\""]
        UI3["\"start_activity form\""]
        UI4["\"start_deeplink form\""]
        UI5["\"#logstream - Logcat Stream\""]
        UI6["\"#stop - Generate Report\""]
        UI7["\"#tls_test modal\""]
    end

    subgraph "View Functions (tests_common.py)"
        V1["\"activity_tester(test='exported')\""]
        V2["\"activity_tester(test='all')\""]
        V3["\"start_activity()\""]
        V4["\"start_deeplink()\""]
        V5["\"collect_logs()\""]
        V6["\"download_data()\""]
        V7["\"tls_tests()\""]
    end

    subgraph "Logcat Streaming (dynamic_analyzer.py)"
        V8["\"logcat() - SSE stream\""]
    end

    subgraph "Environment (environment.py)"
        E1["\"launch_n_capture()\""]
        E2["\"adb_command()\""]
    end

    subgraph "Output (UPLD_DIR/hash/):"
        O1["\"screenshots-apk/expact-N.png\""]
        O2["\"screenshots-apk/act-N.png\""]
        O3["\"screenshots-apk/act-{activity}.png\""]
        O4["\"logcat.txt\""]
        O5["\"dump.txt\""]
        O6["\"{package}.tar\""]
    end

    UI1 --> V1
    UI2 --> V2
    UI3 --> V3
    UI4 --> V4
    UI5 --> V8
    UI6 --> V5
    UI7 --> V7
    V1 --> E1 --> O1
    V2 --> E1 --> O2
    V3 --> E1 --> O3
    V4 --> E2
    V5 --> E2 --> O4
    V5 --> E2 --> O5
    V6 --> E2 --> O6
    V7 --> E2
```

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:1-291](), [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:262-304](), [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:96-115]()

---

## Testing Action Reference

All testing endpoints in `tests_common.py` require `@login_required`, `@permission_required(Permissions.SCAN)`, and `@require_http_methods(['POST'])`. They all accept an API mode flag and return JSON via `send_response()`.

| Function | URL parameter(s) | ADB/action | Output |
|---|---|---|---|
| `start_activity` | `hash`, `activity` | `am start -n package/activity` | `screenshots-apk/act-{activity}.png` |
| `start_deeplink` | `hash`, `url` | `am start -a VIEW -d url` | (none) |
| `activity_tester` | `hash`, `test` | `am start -n` per activity | `screenshots-apk/{expact\|act}-N.png` |
| `download_data` | `hash` | `tar + pull /data/data/package` | `{package}.tar` |
| `collect_logs` | `hash` | `logcat -d`, `dumpsys` | `logcat.txt`, `dump.txt` |
| `tls_tests` | `hash` | delegates to `run_tls_tests()` | TLS result dict |

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:50-291]()

---

## start_activity

**Function:** `start_activity()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:53-79]()

Launches a single named activity and captures a screenshot. The activity name is validated against the regex `^[\w]+(\.[\w]+)*$`.

**Flow:**
1. Receives `activity` (e.g. `com.example.MainActivity`) and `hash`.
2. Looks up `PACKAGE_NAME` from `StaticAnalyzerAndroid`.
3. Calls `env.launch_n_capture(package, activity, outfile)`.

`launch_n_capture()` — [mobsf/DynamicAnalyzer/views/android/environment.py:543-551]():

```
adb shell am start -n package/activity
→ wait ACTIVITY_TESTER_SLEEP seconds (default 3, configurable via settings)
→ adb shell screencap -p /data/local/screen.png
→ adb pull /data/local/screen.png <outfile>
```

Screenshot is saved to `{UPLD_DIR}/{hash}/screenshots-apk/act-{activity}.png`.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:53-79](), [mobsf/DynamicAnalyzer/views/android/environment.py:543-551]()

---

## start_deeplink

**Function:** `start_deeplink()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:87-105]()

Fires an `android.intent.action.VIEW` intent with the given URL to test deep link handling. The URL is checked via `cmd_injection_check()` before being passed to ADB.

```
adb shell am start -a android.intent.action.VIEW -d <url>
```

The deep link UI in the template ([mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:286-326]()) is populated from `deeplinks` (a dict parsed from `StaticAnalyzerAndroid.BROWSABLE_ACTIVITIES`), allowing scheme, host, and path to be assembled from dropdowns before firing.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:87-105](), [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:286-326]()

---

## activity_tester

**Function:** `activity_tester()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:113-168]()

Iterates through all exported activities (`test='exported'`) or all activities (`test='all'`) and launches each in sequence, capturing a screenshot per activity.

**Flow:**

```mermaid
sequenceDiagram
    participant "Browser" as B
    participant "activity_tester()" as AT
    participant "StaticAnalyzerAndroid" as DB
    participant "Environment.launch_n_capture()" as LC
    participant "Device" as D

    B->>AT: "POST hash, test='exported'|'all'"
    AT->>DB: "query EXPORTED_ACTIVITIES or ACTIVITIES"
    DB-->>AT: "list of activity names"
    loop "for each activity"
        AT->>LC: "launch_n_capture(package, activity, outfile)"
        LC->>D: "am start -n package/activity"
        LC->>D: "screencap + pull → expact-N.png or act-N.png"
    end
    AT-->>B: "{status: ok}"
```

- Exported activity screenshots: `expact-N.png`
- All-activity screenshots: `act-N.png`

The activity lists come from `StaticAnalyzerAndroid.EXPORTED_ACTIVITIES` and `StaticAnalyzerAndroid.ACTIVITIES` respectively, which are populated during static analysis.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:113-168](), [mobsf/DynamicAnalyzer/views/android/environment.py:543-551]()

---

## download_data

**Function:** `download_data()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:176-205]()

Pulls the app's private data directory from the device as a tar archive.

**Steps:**
1. Stops httptools proxy (`stop_httptools()`).
2. Archives the app data directory on-device:
   ```
   adb shell tar -cvf /data/local/{package}.tar /data/data/{package}/
   ```
3. Pulls the archive to the host:
   ```
   adb pull /data/local/{package}.tar {UPLD_DIR}/{hash}/{package}.tar
   ```
4. Stops the ADB server (`adb kill-server`).

The resulting `.tar` file can be inspected for files written by the app at runtime (databases, shared preferences, caches, etc.).

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:176-205]()

---

## collect_logs

**Function:** `collect_logs()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:213-251]()

Triggered by the **Generate Report** button (`#stop`). Collects logcat and dumpsys output, then tears down the session state.

**Steps in order:**

| Step | ADB command | Output file |
|---|---|---|
| Logcat dump | `adb logcat -d {package}:V *:*` | `{hash}/logcat.txt` |
| Dumpsys dump | `adb shell dumpsys` | `{hash}/dump.txt` |
| Xposed log (Android < 5 only) | via `download_xposed_log()` | `{hash}/` |
| Force-stop app | `adb shell am force-stop {package}` | — |
| Unset global proxy | `settings delete global http_proxy` | — |

The `logcat.txt` file is what `android_dynamic_analysis()` checks to determine whether a dynamic report exists for an app ([mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:68-70]()). Its presence sets `DYNAMIC_REPORT_EXISTS = True` in the dashboard listing.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:213-251](), [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:67-77]()

---

## tls_tests

**Function:** `tls_tests()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:259-291]()

Available only on Android 5+ (gated in the template at [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:100-103]()). Runs a structured suite of network security tests against the running app.

The function delegates to `run_tls_tests()` from `tests_tls.py` with a fixed `test_duration` of 25 seconds. After the tests complete (success or exception), the proxy is always re-enabled via `env.configure_proxy(package, request)`.

**The four tests run:**

| Test | Proxy State | CA State | What it detects |
|---|---|---|---|
| TLS Misconfiguration Test | MITM proxy on | No Root CA | App bypasses certificate errors (equivalent to no TLS) |
| TLS Pinning / CT Test | MITM proxy on | Root CA installed | Whether the app enforces pinning or certificate transparency |
| TLS Pinning / CT Bypass Test | MITM proxy on | Root CA installed + Frida bypass | Whether MobSF's generic bypass defeats pinning |
| Cleartext Traffic Test | MITM proxy on | — | HTTP (non-TLS) traffic detected |

Results are returned as the `tls_tests` field in the JSON response.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:259-291](), [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:490-563]()

---

## Logcat Streaming

**Function:** `logcat()` — [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:262-304]()

Two modes:

1. **Page mode** (`GET package=...`): renders `dynamic_analysis/android/logcat.html` template with the package name.
2. **Stream mode** (`GET app_package=...`): returns a `StreamingHttpResponse` with `content_type='text/event-stream'`. Uses `shelljob.proc.Group` to run `adb logcat {package}:V *:*` and yields each output line as an SSE event (`data:{line}\n\n`).

The live stream is initiated from the **Logcat Stream** button (`#logstream`) in the UI.

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:262-304]()

---

## Data Files Written to Disk

All output files are written under `{settings.UPLD_DIR}/{md5_hash}/`.

```mermaid
graph LR
    subgraph "UPLD_DIR/hash/"
        F1["\"logcat.txt\"\n(collect_logs)"]
        F2["\"dump.txt\"\n(collect_logs)"]
        F3["\"{package}.tar\"\n(download_data)"]
        F4["\"screenshots-apk/act-{activity}.png\"\n(start_activity)"]
        F5["\"screenshots-apk/act-N.png\"\n(activity_tester all)"]
        F6["\"screenshots-apk/expact-N.png\"\n(activity_tester exported)"]
        F7["\"mobsf_api_monitor.txt\"\n(Frida API monitor)"]
        F8["\"mobsf_frida_out.txt\"\n(Frida logs)"]
        F9["\"mobsf_app_clipboard.txt\"\n(clipboard dump)"]
        F10["\"mobsf_app_deps.txt\"\n(runtime deps)"]
    end

    subgraph "Producing functions"
        P1["\"collect_logs()\""]
        P2["\"download_data()\""]
        P3["\"launch_n_capture()\""]
        P4["\"Frida.frida_response()\"\n(frida_core.py)"]
    end

    P1 --> F1
    P1 --> F2
    P2 --> F3
    P3 --> F4
    P3 --> F5
    P3 --> F6
    P4 --> F7
    P4 --> F8
    P4 --> F9
    P4 --> F10
```

The `logcat.txt` file has special significance: `android_dynamic_analysis()` checks for its existence to set `DYNAMIC_REPORT_EXISTS` in the app listing, indicating that at least one full collection cycle was completed.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:65-68](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:191-198](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:227-240](), [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:68-70](), [mobsf/DynamicAnalyzer/views/android/frida_core.py:128-141]()

---

## Input Validation

Each endpoint performs validation before reaching `Environment.adb_command()`:

| Endpoint | Validation |
|---|---|
| `start_activity` | `is_md5(hash)`, regex `^[\w]+(\.[\w]+)*$` on activity name |
| `start_deeplink` | `is_md5(hash)`, `cmd_injection_check(url)` |
| `activity_tester` | `is_md5(hash)` |
| `download_data` | `is_md5(hash)`, package name from DB only |
| `collect_logs` | `is_md5(hash)`, package name from DB only |
| `tls_tests` | `is_md5(hash)`, package name from DB only |

All failing validations return via `invalid_params(api)`, which sends `{'status': 'failed', 'message': 'Invalid parameters'}`.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:60-63](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:93-96](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:120-122](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:184-189](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:222-228](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:268-275]()

---

# Page: iOS Dynamic Analysis

# iOS Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js)
- [mobsf/DynamicAnalyzer/views/android/frida_core.py](mobsf/DynamicAnalyzer/views/android/frida_core.py)
- [mobsf/DynamicAnalyzer/views/android/tests_frida.py](mobsf/DynamicAnalyzer/views/android/tests_frida.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py](mobsf/DynamicAnalyzer/views/ios/frida_core.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py](mobsf/DynamicAnalyzer/views/ios/tests_frida.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)

</details>



This page documents MobSF's iOS Dynamic Analysis system for runtime analysis of iOS applications. The system primarily uses Corellium virtual iOS devices for automated testing, but can also work with jailbroken physical iOS devices. The analysis includes Frida-based instrumentation, network traffic capture, jailbreak detection bypass, and behavioral monitoring. For static analysis of iOS applications, see page 2.2.

## System Architecture

The iOS Dynamic Analysis system consists of two main subsystems: Corellium Integration for device management and Frida Instrumentation for runtime analysis. The system communicates with Corellium virtual devices via REST API and SSH, while Frida scripts are injected through SSH port forwarding.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Web Interface"
        DynUI["dynamic_analysis.html"]
        DynAnalyzerUI["dynamic_analyzer.html"]
    end
    
    subgraph "View Layer"
        DynAnalyzer["dynamic_analyzer.py<br/>dynamic_analysis()"]
        InstOps["corellium_instance.py<br/>setup_environment()<br/>run_app(), stop_app()"]
        FridaOps["tests_frida.py<br/>ios_instrument()"]
        ReportGen["report.py<br/>ios_view_report()"]
    end
    
    subgraph "Corellium API Layer"
        CorelliumAPI["CorelliumAPI<br/>corellium_apis.py"]
        InstanceAPI["CorelliumInstanceAPI"]
        AgentAPI["CorelliumAgentAPI"]
    end
    
    subgraph "Frida Layer"
        FridaCore["Frida class<br/>frida_core.py"]
        SSHForward["frida_ssh_forward()"]
        SpawnSession["spawn(), session()"]
    end
    
    subgraph "External Systems"
        CorelliumCloud["Corellium Cloud<br/>app.corellium.com"]
        iOSVM["iOS VM Instance"]
        FridaServer["Frida Server<br/>:27042"]
    end
    
    DynUI --> DynAnalyzer
    DynAnalyzerUI --> FridaOps
    DynAnalyzerUI --> InstOps
    DynAnalyzer --> InstOps
    
    InstOps --> CorelliumAPI
    InstOps --> InstanceAPI
    InstOps --> AgentAPI
    FridaOps --> FridaCore
    
    CorelliumAPI --> CorelliumCloud
    InstanceAPI --> CorelliumCloud
    AgentAPI --> CorelliumCloud
    CorelliumCloud --> iOSVM
    
    FridaCore --> SSHForward
    SSHForward --> iOSVM
    SpawnSession --> FridaServer
    FridaServer --> iOSVM
    
    ReportGen --> DynUI
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/dynamic_analyzer.py]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py]()
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py]()
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py]()

## Corellium Integration

MobSF integrates with Corellium's cloud-based iOS virtualization platform to provide on-demand iOS devices for dynamic analysis. The integration is documented in detail on page 3.2.1. This section provides an overview of the key components.

### Corellium API Class Hierarchy

The Corellium integration uses four main classes defined in [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py]():

```mermaid
classDiagram
    class CorelliumInit {
        +api: str
        +api_key: str
        +headers: dict
        +proxies: dict
        +verify: bool
        +__init__()
    }
    
    class CorelliumAPI {
        +project_id: str
        +api_ready() bool
        +api_auth() bool
        +get_projects() bool
        +get_authorized_keys() dict
        +add_authorized_key(key) str
        +delete_authorized_key(key_id) str
        +get_instances() list
        +create_ios_instance(name, flavor, version) str
    }
    
    class CorelliumInstanceAPI {
        +instance_id: str
        +start_instance() str
        +stop_instance() str
        +unpause_instance() str
        +reboot_instance() str
        +remove_instance() str
        +poll_instance() dict
        +screenshot() bytes
        +start_network_capture() str
        +stop_network_capture() str
        +download_network_capture() bytes
        +console_log() str
        +get_ssh_connection_string() str
        +device_input(event, x, y, max_x, max_y) str
    }
    
    class CorelliumAgentAPI {
        +instance_id: str
        +agent_ready() bool
        +unlock_device() str
        +upload_ipa(ipa_file) str
        +install_ipa() str
        +run_app(bundle_id) str
        +stop_app(bundle_id) str
        +remove_app(bundle_id) str
        +list_apps() dict
        +get_icons(bundleids) dict
    }
    
    CorelliumInit <|-- CorelliumAPI
    CorelliumInit <|-- CorelliumInstanceAPI
    CorelliumInit <|-- CorelliumAgentAPI
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-46]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:48-186]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:225-497]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:500-644]()

### Configuration

Corellium integration requires two settings in MobSF configuration:

| Setting | Description | Default |
|---------|-------------|---------|
| `CORELLIUM_API_DOMAIN` | Corellium API endpoint URL | `https://app.corellium.com` |
| `CORELLIUM_API_KEY` | API authentication token | (empty) |

These are defined in [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:21-30]().

### Instance Lifecycle Operations

The `CorelliumInstanceAPI` class in [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:225-303]() provides instance lifecycle management:

| Method | Purpose | REST API Endpoint |
|--------|---------|-------------------|
| `start_instance()` | Boot an instance | `/api/v1/instances/{id}/start` |
| `stop_instance()` | Shutdown an instance | `/api/v1/instances/{id}/stop` |
| `unpause_instance()` | Resume from paused state | `/api/v1/instances/{id}/unpause` |
| `reboot_instance()` | Restart an instance | `/api/v1/instances/{id}/reboot` |
| `remove_instance()` | Destroy an instance | `/api/v1/instances/{id}` (DELETE) |
| `poll_instance()` | Get instance status | `/api/v1/instances/{id}` |

Sources:
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:231-314]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:67-205]()

### Application Management via Agent API

The `CorelliumAgentAPI` class in [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:500-644]() manages applications through Corellium's Agent API:

| Method | Purpose | Endpoint |
|--------|---------|----------|
| `upload_ipa()` | Upload IPA to `/tmp/app.ipa` | `/agent/v1/file/device/%2Ftmp%2Fapp.ipa` |
| `install_ipa()` | Install uploaded IPA | `/agent/v1/app/install` |
| `run_app()` | Launch app by bundle ID | `/agent/v1/app/apps/{bundle_id}/run` |
| `stop_app()` | Kill app by bundle ID | `/agent/v1/app/apps/{bundle_id}/kill` |
| `remove_app()` | Uninstall app | `/agent/v1/app/apps/{bundle_id}/uninstall` |
| `list_apps()` | List installed apps | `/agent/v1/app/apps` |

Sources:
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:538-628]()

## Frida Instrumentation Overview

MobSF uses Frida for runtime instrumentation of iOS applications. The Frida integration is documented in detail on page 3.2.2. This section provides an overview of the instrumentation architecture.

### Frida Class Structure

The `Frida` class in [mobsf/DynamicAnalyzer/views/ios/frida_core.py]() manages instrumentation:

```mermaid
classDiagram
    class Frida {
        +ssh_connection_string: str
        +app_container: str
        +hash: str
        +bundle_id: str
        +defaults: list
        +dump: list
        +auxiliary: list
        +extras: dict
        +code: str
        +frida_dir: Path
        +get_scripts(script_type, selected_scripts) list
        +get_auxiliary() list
        +get_script() str
        +frida_response(message, data) void
        +frida_ssh_forward() void
        +spawn() void
        +session(pid, bundle_id) void
        +ps() list
        +api_handler(api) void
        +clean_up() void
        +write_log(file_path, data) void
    }
```

### SSH Port Forwarding for Frida Server

Frida communicates with the iOS device through SSH port forwarding established by `frida_ssh_forward()`:

```mermaid
sequenceDiagram
    participant FridaCore as "Frida class"
    participant SSHTunnel as "SSH Tunnel"
    participant JumpHost as "Corellium Jumphost"
    participant iOSVM as "iOS VM"
    participant FridaServer as "Frida Server<br/>:27042"
    
    FridaCore->>SSHTunnel: Parse SSH connection string
    SSHTunnel->>JumpHost: Connect via ProxyJump
    JumpHost->>iOSVM: Forward to VM
    SSHTunnel->>FridaServer: Forward local :27042 to VM :27042
    FridaCore->>FridaServer: frida.get_device_manager()
    FridaServer-->>FridaCore: Device ready
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:30-58]()
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:144-157]()

### Frida Script Organization

MobSF organizes Frida scripts into three categories, defined in [mobsf/DynamicAnalyzer/views/ios/frida_core.py:62-103]():

| Category | Scripts | Purpose |
|----------|---------|---------|
| **Default Scripts** | `ios-default-jailbreak-bypass.js` | Bypass jailbreak detection |
| **Trace Scripts** | `ios-trace-network.js`<br/>`ios-trace-crypto.js`<br/>`ios-trace-cookies.js`<br/>`ios-trace-file.js`<br/>`ios-trace-json.js`<br/>`ios-trace-sqlite-query.js`<br/>`ios-trace-data-directory.js`<br/>`ios-trace-keychain.js`<br/>`ios-trace-nslog.js`<br/>`ios-trace-text-input.js`<br/>`ios-trace-nsurlcredentialstorage.js`<br/>`ios-trace-nsuserdefaults.js`<br/>`ios-trace-pasteboard.js` | Monitor API calls and data access |
| **Auxiliary Scripts** | `ios-auxiliary-enumerate-classes.js`<br/>`ios-auxiliary-enumerate-classes-methods.js`<br/>`ios-auxiliary-capture-strings.js`<br/>`ios-auxiliary-string-compare.js`<br/>`ios-auxiliary-enumerate-class-methods.js`<br/>`ios-auxiliary-search-class.js`<br/>`ios-auxiliary-find-classes-with-method.js`<br/>`ios-auxiliary-trace-class.js` | Class/method enumeration and tracing |

Script files are located in `DynamicAnalyzer/tools/frida_scripts/ios/`.

Sources:
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:62-103]()
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html:169-272]()

### Instrumentation Workflow

The instrumentation process uses either `spawn()` or `session()` methods:

```mermaid
sequenceDiagram
    participant UI as "dynamic_analyzer.html"
    participant TestsFrida as "tests_frida.py<br/>ios_instrument()"
    participant FridaClass as "Frida class"
    participant SSHTunnel as "SSH Tunnel"
    participant FridaServer as "Frida Server"
    
    UI->>TestsFrida: POST with script selections
    TestsFrida->>FridaClass: Initialize Frida(ssh_str, bundle_id, ...)
    FridaClass->>FridaClass: get_script() - combine scripts
    FridaClass->>SSHTunnel: frida_ssh_forward()
    SSHTunnel->>FridaServer: Forward :27042
    
    alt Spawn Mode
        FridaClass->>FridaServer: spawn(bundle_id)
        FridaServer-->>FridaClass: pid
        FridaClass->>FridaServer: session.attach(pid)
    else Attach Mode
        FridaClass->>FridaServer: session.attach(pid)
    end
    
    FridaClass->>FridaServer: script.load()
    loop Message Loop
        FridaServer-->>FridaClass: on_message callback
        FridaClass->>FridaClass: frida_response() - write logs
    end
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122]()
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:105-118]()
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:159-235]()

## Web Interface

The iOS Dynamic Analysis interface is split across two main templates:

### dynamic_analysis.html - Instance Management

The main interface at [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html]() provides:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| VM Instance Table | List Corellium instances with state, progress | DataTables with instance data from `get_instances()` |
| Instance Actions | Start, Stop, Unpause, Reboot, Destroy buttons | AJAX calls to `corellium_instance.py` view functions |
| Create VM Modal | Form to create new Corellium instance | Calls `get_supported_models()` and `create_vm_instance()` |
| Apps in Device | List apps installed on selected instance | Populated by `list_apps()` |
| Apps Available | IPAs from static analysis scans | From `StaticAnalyzerIOS` database model |
| Upload & Install | Install IPA to device | Calls `setup_environment()` |

Sources:
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html:1-443]()
- [mobsf/DynamicAnalyzer/views/ios/dynamic_analyzer.py]()

### dynamic_analyzer.html - Instrumentation Interface

The instrumentation UI provides:

| Component | Functionality | Key Operations |
|-----------|---------------|----------------|
| Device Screen | Real-time device display via screenshot API | `take_screenshot()` with polling |
| Network Capture | Start/stop PCAP capture | `network_capture()`, `live_pcap_download()` |
| Frida Script Selector | Checkboxes for default/trace/auxiliary scripts | Multi-select form submission |
| Custom Script Editor | CodeMirror JavaScript editor | User-provided code included in instrumentation |
| Instrumentation Controls | Spawn, Attach, Run buttons | Calls `ios_instrument()` via AJAX |
| Shell Command | Execute SSH commands on device | `ssh_execute()` |
| Frida Logs | Real-time log output | WebSocket or polling from `mobsf_frida_out.txt` |

Sources:
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html]()
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122]()

## Dynamic Analysis Workflow

The typical workflow involves instance setup, IPA installation, instrumentation, and report generation:

### Workflow Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "dynamic_analysis.html"
    participant DynAnalyzer as "dynamic_analyzer.py"
    participant CorelliumInst as "corellium_instance.py"
    participant CorelliumAPI as "CorelliumAgentAPI"
    participant FridaTests as "tests_frida.py"
    participant ReportView as "report.py"
    
    User->>WebUI: Select/Create Corellium instance
    User->>WebUI: Click Upload & Install for IPA
    WebUI->>CorelliumInst: setup_environment(checksum, instance_id)
    CorelliumInst->>CorelliumAPI: upload_ipa(ipa_path)
    CorelliumAPI-->>CorelliumInst: OK
    CorelliumInst->>CorelliumAPI: install_ipa()
    alt Install Success
        CorelliumAPI-->>CorelliumInst: OK
    else Install Failed (Re-sign needed)
        CorelliumInst->>CorelliumInst: appsync_ipa_install()
    end
    CorelliumInst-->>WebUI: Environment Ready
    
    User->>WebUI: Navigate to Dynamic Analyzer
    User->>WebUI: Select Frida scripts
    User->>WebUI: Click Spawn & Inject
    WebUI->>FridaTests: ios_instrument(instance_id, bundle_id, scripts)
    FridaTests->>FridaTests: Initialize Frida class
    FridaTests->>FridaTests: spawn() or session()
    FridaTests-->>WebUI: Instrumentation started
    
    User->>User: Interact with app
    User->>WebUI: Click Generate Report
    WebUI->>ReportView: ios_view_report(bundle_id, instance_id)
    ReportView->>ReportView: ios_api_analysis(), run_analysis()
    ReportView-->>User: Display dynamic_report.html
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:410-459]()
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122]()
- [mobsf/DynamicAnalyzer/views/ios/report.py:39-94]()

### Key Workflow Steps

| Step | View Function | API/Class Methods | Output |
|------|---------------|-------------------|--------|
| 1. List Instances | `dynamic_analysis()` | `CorelliumAPI.get_instances()` | Instance table populated |
| 2. Create Instance | `create_vm_instance()` | `CorelliumAPI.create_ios_instance()` | New instance created |
| 3. Setup Environment | `setup_environment()` | `CorelliumAgentAPI.upload_ipa()`<br/>`CorelliumAgentAPI.install_ipa()` | IPA installed on device |
| 4. Start Instrumentation | `ios_instrument()` | `Frida.spawn()` or `Frida.session()` | Frida scripts injected |
| 5. Generate Report | `ios_view_report()` | `ios_api_analysis()`, `run_analysis()` | `dynamic_report.html` |

Sources:
- [mobsf/DynamicAnalyzer/views/ios/dynamic_analyzer.py]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:410-459]()
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122]()
- [mobsf/DynamicAnalyzer/views/ios/report.py:39-94]()

## Network Monitoring

Corellium provides built-in network capture with SSL/TLS interception. The capture is controlled via:

| Operation | API Method | Corellium Endpoint | Notes |
|-----------|------------|-------------------|-------|
| Start Capture | `start_network_capture()` | `/instances/{id}/sslsplit/enable` | Enables SSL interception |
| Stop Capture | `stop_network_capture()` | `/instances/{id}/sslsplit/disable` | Disables capture |
| Download PCAP | `download_network_capture()` | `/instances/{id}/networkMonitor.pcap` | Returns PCAP file |

### Network Capture Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as "dynamic_analyzer.html"
    participant InstOps as "corellium_instance.py"
    participant InstAPI as "CorelliumInstanceAPI"
    participant CorelliumVM as "Corellium iOS VM"
    
    User->>UI: Click "Start Network Capture"
    UI->>InstOps: network_capture(instance_id, state='on')
    InstOps->>InstAPI: start_network_capture()
    InstAPI->>CorelliumVM: POST /sslsplit/enable
    CorelliumVM-->>InstAPI: 200 OK
    InstAPI-->>InstOps: 'ok'
    InstOps-->>UI: Network capture enabled
    
    Note over CorelliumVM: App traffic captured...
    
    User->>UI: Click "Download Live Packet Capture"
    UI->>InstOps: live_pcap_download(instance_id)
    InstOps->>InstAPI: download_network_capture()
    InstAPI->>CorelliumVM: GET /networkMonitor.pcap
    CorelliumVM-->>InstAPI: PCAP bytes
    InstAPI-->>InstOps: pcap_data
    InstOps-->>UI: PCAP file download
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:337-379]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:621-683]()

## REST API Endpoints

MobSF provides REST API endpoints for iOS Dynamic Analysis in [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](). Key endpoints include:

### Instance Management APIs

| Endpoint | HTTP Method | Parameters | View Function |
|----------|-------------|------------|---------------|
| `/api/v1/ios/corellium_supported_models` | POST | None | `api_corellium_get_supported_models()` |
| `/api/v1/ios/corellium_ios_versions` | POST | `model` | `api_corellium_get_supported_ios_versions()` |
| `/api/v1/ios/corellium_create_ios_instance` | POST | `name`, `project_id`, `flavor`, `version` | `api_corellium_create_ios_instance()` |
| `/api/v1/ios/corellium_start_instance` | POST | `instance_id` | `api_corellium_start_instance()` |
| `/api/v1/ios/corellium_stop_instance` | POST | `instance_id` | `api_corellium_stop_instance()` |
| `/api/v1/ios/corellium_destroy_instance` | POST | `instance_id` | `api_corellium_destroy_instance()` |
| `/api/v1/ios/corellium_list_apps` | POST | `instance_id` | `api_corellium_instance_list_apps()` |

### Dynamic Analysis APIs

| Endpoint | HTTP Method | Parameters | View Function |
|----------|-------------|------------|---------------|
| `/api/v1/ios/setup_environment` | POST | `instance_id`, `hash` | `api_setup_environment()` |
| `/api/v1/ios/dynamic_analyzer` | POST | `instance_id`, `bundle_id` | `api_ios_dynamic_analyzer()` |
| `/api/v1/ios/run_app` | POST | `instance_id`, `bundle_id` | `api_run_app()` |
| `/api/v1/ios/stop_app` | POST | `instance_id`, `bundle_id` | `api_stop_app()` |
| `/api/v1/frida/ios_instrument` | POST | `instance_id`, `bundle_id`, `hash`, `default_hooks`, `dump_hooks`, `auxiliary_hooks`, `frida_code` | `api_ios_instrument()` |
| `/api/v1/dynamic/ios_report_json` | POST | `instance_id`, `bundle_id` | `api_ios_view_report()` |

### Helper APIs

| Endpoint | HTTP Method | Parameters | Purpose |
|----------|-------------|------------|---------|
| `/api/v1/ios/network_capture` | POST | `instance_id`, `state` | Enable/disable network capture |
| `/api/v1/ios/take_screenshot` | POST | `instance_id` | Capture device screenshot |
| `/api/v1/ios/ssh_execute` | POST | `instance_id`, `cmd` | Execute SSH command on device |
| `/api/v1/ios/download_app_data` | POST | `instance_id`, `bundle_id` | Download app data directory |

Sources:
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-404]()
- [mobsf/templates/general/apidocs.html:72-101]()

## Report Generation

The dynamic analysis report is generated by [mobsf/DynamicAnalyzer/views/ios/report.py:39-94](). The report aggregates:

| Data Source | Processing Function | Output |
|-------------|---------------------|--------|
| Frida logs (`mobsf_frida_out.txt`) | `ios_api_analysis()` | API call analysis, security findings |
| Dumped data | `run_analysis()` | Domains, file operations, screenshots |
| Network capture | Analyzed separately | HTTP flows, domain list |
| Tracker signatures | `Trackers.get_trackers_domains_or_deps()` | Detected trackers |

The report is rendered using the template at [mobsf/templates/dynamic_analysis/ios/dynamic_report.html]().

Sources:
- [mobsf/DynamicAnalyzer/views/ios/report.py:39-94]()
- [mobsf/DynamicAnalyzer/views/ios/analysis.py]()

## Conclusion

MobSF's iOS Dynamic Analysis provides a comprehensive set of tools for analyzing iOS applications at runtime. By leveraging Corellium's virtualized iOS devices and Frida instrumentation, it enables security researchers and developers to:

1. Observe application behavior during execution
2. Monitor network traffic and API calls
3. Bypass security controls like jailbreak detection
4. Analyze data storage and processing patterns
5. Identify security vulnerabilities that might not be apparent in static analysis

The integration of Corellium with Frida creates a powerful platform for iOS application security testing, offering capabilities that would otherwise require jailbroken physical devices and complex setup processes.

---

# Page: Corellium Integration

# Corellium Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)

</details>



## Overview

This page documents the four Corellium API client classes defined in [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py]() that MobSF uses to communicate with the Corellium platform for iOS dynamic analysis. These classes cover:

- **`CorelliumAPI`** — project-level operations and instance creation
- **`CorelliumModelsAPI`** — querying supported device models and iOS versions
- **`CorelliumInstanceAPI`** — VM lifecycle, screenshots, network capture, and device input
- **`CorelliumAgentAPI`** — application install, run, stop, remove, and list

For the overall iOS dynamic analysis flow (including Frida instrumentation and report generation), see page 3.2. For Android dynamic analysis, see page 3.1.

## Prerequisites

Before using the Corellium integration, you need:

1. A Corellium account with API access
2. API key for authentication with appropriate project permissions
3. MobSF properly configured with Corellium settings
4. Network connectivity to Corellium API endpoint

### Configuration

The Corellium integration is configured through Django settings that can be set via environment variables:

| Setting | Environment Variable | Description | Default |
|---------|---------------------|-------------|---------|
| `CORELLIUM_API_DOMAIN` | `MOBSF_CORELLIUM_API_DOMAIN` | Corellium API domain URL | `https://app.corellium.com` |
| `CORELLIUM_API_KEY` | `MOBSF_CORELLIUM_API_KEY` | Your Corellium API key | None (required) |

The configuration is loaded in `CorelliumInit.__init__()` which sets up the API endpoint, authentication headers, and proxy settings:

```python
self.api = f'{CORELLIUM_API_DOMAIN}/api/v1'
self.api_key = CORELLIUM_API_KEY
self.headers = {
    'Accept': 'application/json',
    'Content-Type': 'application/json',
    'Authorization': f'Bearer {self.api_key}',
}
```

All API classes inherit from `CorelliumInit` to ensure consistent authentication and proxy handling.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:18-46]()

## Module-Level Constants

All four API classes share the following module-level constants defined at the top of [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:18-33]():

| Constant | Value | Description |
|----------|-------|-------------|
| `SUCCESS_RESP` | `(200, 204)` | HTTP status codes treated as success |
| `ERROR_RESP` | `(400, 403, 404, 409)` | HTTP status codes treated as client errors |
| `OK` | `'ok'` | String returned by methods on success |
| `CORELLIUM_DEFAULT` | `'https://app.corellium.com'` | Default API domain |
| `TIMEOUT` | `20` | Request timeout in seconds (applied to all `requests` calls) |

`CORELLIUM_API_DOMAIN` and `CORELLIUM_API_KEY` are resolved from Django settings (backed by environment variables `MOBSF_CORELLIUM_API_DOMAIN` and `MOBSF_CORELLIUM_API_KEY`).

Methods return `OK` on success, an error message string on API-level failures (`ERROR_RESP` codes), or `False` on network/connection failures.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:18-33]()

## Architecture Overview

The Corellium integration is implemented across multiple modules that handle API communication, SSH connectivity, instance management, and dynamic analysis orchestration.

### Component Architecture

**Corellium API Classes and Their Callers**

```mermaid
flowchart TB
    subgraph "Views: corellium_instance.py"
        setup_environment["setup_environment()"]
        run_app_view["run_app()"]
        stop_app_view["stop_app()"]
        remove_app_view["remove_app()"]
        list_apps_view["list_apps()"]
        take_screenshot_view["take_screenshot()"]
        network_capture_view["network_capture()"]
        create_vm_instance["create_vm_instance()"]
        get_supported_models["get_supported_models()"]
        get_supported_os["get_supported_os()"]
    end

    subgraph "REST API: api_ios_dynamic_analysis.py"
        rest_endpoints["/api/v1/ios/*"]
    end

    subgraph "API Client Layer: corellium_apis.py"
        CorelliumInit["CorelliumInit\n(base class)"]
        CorelliumAPI["CorelliumAPI\nproject_id\nget_instances()\ncreate_ios_instance()"]
        CorelliumModelsAPI["CorelliumModelsAPI\nget_models()\nget_supported_os()"]
        CorelliumInstanceAPI["CorelliumInstanceAPI\ninstance_id\nstart_instance()\nstop_instance()\nscreenshot()\ndevice_input()"]
        CorelliumAgentAPI["CorelliumAgentAPI\ninstance_id\nupload_ipa()\ninstall_ipa()\nrun_app()\nlist_apps()"]
    end

    subgraph "Corellium REST API"
        CorelliumREST["/api/v1/*"]
        CorelliumAgent["/agent/v1/app/*"]
    end

    rest_endpoints --> setup_environment
    rest_endpoints --> run_app_view
    rest_endpoints --> list_apps_view
    rest_endpoints --> get_supported_models

    setup_environment --> CorelliumAgentAPI
    setup_environment --> CorelliumInstanceAPI
    run_app_view --> CorelliumAgentAPI
    stop_app_view --> CorelliumAgentAPI
    remove_app_view --> CorelliumAgentAPI
    list_apps_view --> CorelliumAgentAPI
    take_screenshot_view --> CorelliumInstanceAPI
    network_capture_view --> CorelliumInstanceAPI
    create_vm_instance --> CorelliumAPI
    get_supported_models --> CorelliumModelsAPI
    get_supported_os --> CorelliumModelsAPI

    CorelliumInit --> CorelliumAPI
    CorelliumInit --> CorelliumModelsAPI
    CorelliumInit --> CorelliumInstanceAPI
    CorelliumInit --> CorelliumAgentAPI

    CorelliumAPI --> CorelliumREST
    CorelliumModelsAPI --> CorelliumREST
    CorelliumInstanceAPI --> CorelliumREST
    CorelliumAgentAPI --> CorelliumAgent
```

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:1-644](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:1-400](), [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-404]()

### Class Hierarchy

**Corellium API Classes**
```mermaid
classDiagram
    class CorelliumInit {
        +str api
        +str api_key
        +dict headers
        +dict proxies
        +bool verify
        +__init__()
    }
    
    class CorelliumAPI {
        +str project_id
        +__init__(project_id)
        +bool api_ready()
        +bool api_auth()
        +bool get_projects()
        +dict get_authorized_keys()
        +str add_authorized_key(key)
        +str delete_authorized_key(key_id)
        +list get_instances()
        +str create_ios_instance(name, flavor, version)
    }
    
    class CorelliumModelsAPI {
        +__init__()
        +list get_models()
        +list get_supported_os(model)
    }
    
    class CorelliumInstanceAPI {
        +str instance_id
        +__init__(instance_id)
        +str start_instance()
        +str stop_instance()
        +str unpause_instance()
        +str reboot_instance()
        +str remove_instance()
        +dict poll_instance()
        +bytes screenshot()
        +str start_network_capture()
        +str stop_network_capture()
        +bytes download_network_capture()
        +str console_log()
        +str get_ssh_connection_string()
        +str device_input(event, x, y, max_x, max_y)
    }
    
    class CorelliumAgentAPI {
        +str instance_id
        +__init__(instance_id)
        +bool agent_ready()
        +str unlock_device()
        +str upload_ipa(ipa_file)
        +str install_ipa()
        +str run_app(bundle_id)
        +str stop_app(bundle_id)
        +str remove_app(bundle_id)
        +dict list_apps()
        +dict get_icons(bundleids)
    }
    
    CorelliumInit <|-- CorelliumAPI
    CorelliumInit <|-- CorelliumModelsAPI
    CorelliumInit <|-- CorelliumInstanceAPI
    CorelliumInit <|-- CorelliumAgentAPI
```

All four API classes inherit from `CorelliumInit` to share authentication headers and proxy configuration. Classes are instantiated with a `project_id` (for `CorelliumAPI`) or `instance_id` (for `CorelliumInstanceAPI` and `CorelliumAgentAPI`) to scope their operations. `CorelliumModelsAPI` takes no additional arguments.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-644]()

## API Classes

All classes are defined in [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](). The inheritance chain means every subclass automatically gets the API base URL, Authorization header, and proxy settings from `CorelliumInit`.

### CorelliumInit

Base initialization class providing shared configuration:

| Property | Type | Description |
|----------|------|-------------|
| `api` | str | API base URL (`{CORELLIUM_API_DOMAIN}/api/v1`) |
| `api_key` | str | Bearer token from `CORELLIUM_API_KEY` setting |
| `headers` | dict | JSON content-type and Authorization header |
| `proxies` | dict | Upstream proxy configuration via `upstream_proxy()` |
| `verify` | bool | SSL verification flag |

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-46]()

### CorelliumAPI - Project Operations

Manages project-level resources and instances:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `api_ready()` | `GET /ready` | Checks API availability |
| `api_auth()` | `GET /projects` | Validates API key authentication |
| `get_projects()` | `GET /projects?ids_only=true` | Retrieves project IDs |
| `get_authorized_keys()` | `GET /projects/{project_id}/keys` | Lists SSH public keys |
| `add_authorized_key(key)` | `POST /projects/{project_id}/keys` | Adds SSH public key with label `MobSF SSH Key - {hostname}` |
| `delete_authorized_key(key_id)` | `DELETE /projects/{project_id}/keys/{key_id}` | Removes SSH key |
| `get_instances()` | `GET /instances` | Lists iOS instances with `type='ios'` and `'jailbroken' in patches` |
| `create_ios_instance(name, flavor, version)` | `POST /instances` | Creates jailbroken iOS instance |

Returns `OK` constant (`'ok'`) on success or error message string on failure.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:48-186]()

### CorelliumModelsAPI - Device Models

Queries available device models and iOS versions:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `get_models()` | `GET /models` | Returns list of all device models with type and flavor |
| `get_supported_os(model)` | `GET /models/{model}/software` | Returns supported iOS versions for model |

Used by the VM creation UI to populate device and iOS version dropdowns.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:188-223]()

### CorelliumInstanceAPI - Instance Control

Manages individual instance lifecycle and monitoring:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `start_instance()` | `POST /instances/{instance_id}/start` | Starts instance with `paused=False` |
| `stop_instance()` | `POST /instances/{instance_id}/stop` | Soft stops instance |
| `unpause_instance()` | `POST /instances/{instance_id}/unpause` | Unpauses instance |
| `reboot_instance()` | `POST /instances/{instance_id}/reboot` | Reboots instance |
| `remove_instance()` | `DELETE /instances/{instance_id}` | Destroys instance |
| `poll_instance()` | `GET /instances/{instance_id}` | Gets instance status |
| `screenshot()` | `GET /instances/{instance_id}/screenshot.png?scale=1` | Captures screen (returns bytes) |
| `start_network_capture()` | `POST /instances/{instance_id}/sslsplit/enable` | Enables SSL/TLS interception |
| `stop_network_capture()` | `POST /instances/{instance_id}/sslsplit/disable` | Disables network monitoring |
| `download_network_capture()` | `GET /instances/{instance_id}/networkMonitor.pcap` | Downloads PCAP file |
| `console_log()` | `GET /instances/{instance_id}/consoleLog` | Retrieves iOS console logs |
| `get_ssh_connection_string()` | `GET /instances/{instance_id}/quickConnectCommand` | Gets SSH connection command |
| `device_input(event, x, y, max_x, max_y)` | `POST /instances/{instance_id}/input` | Sends touch/button/text input |

The `device_input()` method supports events: `'text'`, `'home'`, `'enter'`, `'backspace'`, `'left'`, `'right'`, `'swipe_up'`, `'swipe_down'`, `'swipe_left'`, `'swipe_right'`, and coordinate-based touch.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:225-498]()

### CorelliumAgentAPI - Application Management

Interacts with Corellium Agent for app operations:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `agent_ready()` | `GET /instances/{instance_id}/agent/v1/app/ready` | Checks if agent is ready |
| `unlock_device()` | `POST /instances/{instance_id}/agent/v1/system/unlock` | Unlocks iOS device |
| `upload_ipa(ipa_file)` | `PUT /instances/{instance_id}/agent/v1/file/device/%2Ftmp%2Fapp.ipa` | Uploads IPA to `/tmp/app.ipa` |
| `install_ipa()` | `POST /instances/{instance_id}/agent/v1/app/install` | Installs IPA from `/tmp/app.ipa` |
| `run_app(bundle_id)` | `POST /instances/{instance_id}/agent/v1/app/apps/{bundle_id}/run` | Launches application |
| `stop_app(bundle_id)` | `POST /instances/{instance_id}/agent/v1/app/apps/{bundle_id}/kill` | Terminates application |
| `remove_app(bundle_id)` | `POST /instances/{instance_id}/agent/v1/app/apps/{bundle_id}/uninstall` | Uninstalls application |
| `list_apps()` | `GET /instances/{instance_id}/agent/v1/app/apps` | Lists installed apps |
| `get_icons(bundleids)` | `GET /instances/{instance_id}/agent/v1/app/icons?{bundleids}` | Retrieves app icons as base64 |

Returns `OK` on success or error dict `{'error': message}` on failure.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:500-644]()

## IPA Installation Flow

The `setup_environment()` view function in [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:410-459]() is the primary consumer of both `CorelliumAgentAPI` and `CorelliumInstanceAPI`. It handles two installation paths:

**IPA Installation via CorelliumAgentAPI and AppSync Fallback**

```mermaid
flowchart TD
    A["setup_environment()\ncorellium_instance.py:410"] --> B["CorelliumAgentAPI.agent_ready()"]
    B -->|"ready=True"| C["CorelliumAgentAPI.unlock_device()"]
    C --> D["CorelliumAgentAPI.upload_ipa(ipa_path)\nPUT to /tmp/app.ipa"]
    D --> E["CorelliumAgentAPI.install_ipa()\nPOST /agent/v1/app/install"]
    E -->|"OK"| F["Return: Testing Environment is Ready!"]
    E -->|"Please re-sign."| G["CorelliumInstanceAPI.get_ssh_connection_string()"]
    G --> H["appsync_ipa_install(ssh_string)\ncorellium_instance.py:383"]
    H --> I["check_appsync(target)\nverify ai.akemi.appinst installed"]
    I -->|"not installed"| J["apt install ai.akemi.appinst\nlaunchctl reboot userspace\nsleep 15s"]
    J --> K["appinst /tmp/app.ipa via SSH"]
    I -->|"installed"| K
    K -->|"Successfully installed"| F
    K -->|"failure"| L["Return error message"]
```

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:359-459]()

## SSH Integration

MobSF uses SSH for direct access to the iOS VM when operations beyond the Corellium Agent API are needed. The SSH module at [mobsf/DynamicAnalyzer/views/ios/corellium_ssh.py]() provides four key functions:

| Function | Parameters | Returns | Description |
|----------|------------|---------|-------------|
| `ssh_jump_host(ssh_string)` | SSH connection string from `get_ssh_connection_string()` | `(target, jumpbox)` Paramiko clients | Parses SSH command; handles jump host proxy format |
| `ssh_execute_cmd(target, cmd)` | Paramiko SSH client, command string | stdout string | Executes command and returns output |
| `ssh_file_upload(target, src, dst)` | SSH client, source file, dest path | None | Uploads file via SFTP |
| `ssh_file_download(target, src, dst)` | SSH client, source path, dest file | None | Downloads file via SFTP |

The SSH connection string returned by `CorelliumInstanceAPI.get_ssh_connection_string()` is in the format `ssh -J user@jumphost:port root@target:port`, which `ssh_jump_host()` parses to support Corellium's proxy architecture.

### Network Monitoring

Corellium's built-in SSL/TLS interception is controlled through the `CorelliumInstanceAPI`:

| Method | Endpoint | Behavior |
|--------|----------|----------|
| `start_network_capture()` | `/instances/{id}/sslsplit/enable` | Enables man-in-the-middle SSL interception |
| `stop_network_capture()` | `/instances/{id}/sslsplit/disable` | Disables network monitoring |
| `download_network_capture()` | `/instances/{id}/networkMonitor.pcap` | Returns PCAP file as bytes |

The PCAP file contains decrypted HTTPS traffic, enabling analysis of encrypted API communications. The `network_capture()` view at [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:621-656]() manages capture state.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_ssh.py:1-210](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:359-403](), [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:337-380]()

## REST API Endpoints

MobSF exposes the Corellium integration through REST APIs at [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py]() for programmatic access. All endpoints require authentication via `Authorization` or `X-Mobsf-Api-Key` header.

### Instance Management APIs

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/api/v1/ios/corellium_supported_models` | POST | None | Returns list of supported Corellium device models |
| `/api/v1/ios/corellium_ios_versions` | POST | `model` | Returns supported iOS versions for device model |
| `/api/v1/ios/corellium_create_ios_instance` | POST | `name`, `project_id`, `flavor`, `version` | Creates new jailbroken iOS VM |
| `/api/v1/ios/corellium_start_instance` | POST | `instance_id` | Starts iOS VM instance |
| `/api/v1/ios/corellium_stop_instance` | POST | `instance_id` | Stops iOS VM instance |
| `/api/v1/ios/corellium_unpause_instance` | POST | `instance_id` | Unpauses iOS VM instance |
| `/api/v1/ios/corellium_reboot_instance` | POST | `instance_id` | Reboots iOS VM instance |
| `/api/v1/ios/corellium_destroy_instance` | POST | `instance_id` | Destroys iOS VM instance |
| `/api/v1/ios/corellium_list_apps` | POST | `instance_id` | Lists installed apps with icons |

### Dynamic Analysis APIs

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/api/v1/ios/dynamic_analysis` | POST | `instance_id`, `bundle_id`, `hash` | Entrypoint for iOS dynamic analysis |
| `/api/v1/ios/setup_environment` | POST | `instance_id`, `hash` | Uploads and installs IPA on instance |
| `/api/v1/ios/dynamic_analyzer` | POST | `instance_id`, `bundle_id` | Performs runtime analysis with Frida |
| `/api/v1/ios/run_app` | POST | `instance_id`, `bundle_id` | Launches application |
| `/api/v1/ios/stop_app` | POST | `instance_id`, `bundle_id` | Terminates application |
| `/api/v1/ios/remove_app` | POST | `instance_id`, `bundle_id` | Uninstalls application |

### Data Collection APIs

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/api/v1/ios/take_screenshot` | POST | `instance_id`, `save`, `checksum` | Captures and optionally saves screenshot |
| `/api/v1/ios/get_app_container_path` | POST | `bundle_id` | Returns app container directory path |
| `/api/v1/ios/network_capture` | POST | `instance_id`, `state` | Enables/disables network capture (`state='on'/'off'`) |
| `/api/v1/ios/live_pcap_download` | POST | `instance_id` | Downloads network capture PCAP file |
| `/api/v1/ios/ssh_execute` | POST | `instance_id`, `cmd` | Executes command via SSH |
| `/api/v1/ios/download_app_data` | POST | `instance_id`, `bundle_id` | Downloads app data directory |
| `/api/v1/ios/system_logs` | POST | `instance_id` | Retrieves iOS console logs |
| `/api/v1/ios/file_upload` | POST | `instance_id`, file | Uploads file to device |
| `/api/v1/ios/file_download` | POST | `instance_id`, `file` | Downloads file from device |
| `/api/v1/ios/instance_input` | POST | `instance_id`, event params | Sends touch/swipe/text input |

### Frida and Reporting APIs

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/api/v1/frida/ios_instrument` | POST | `instance_id`, `bundle_id`, `hash`, hooks config | Instruments app with Frida |
| `/api/v1/dynamic/ios_report_json` | POST | `instance_id`, `bundle_id` | Generates JSON analysis report |

All APIs return JSON with `status` field (`'ok'` or `'failed'`) and `message` field containing result or error description.

Sources: [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-404](), [mobsf/templates/general/apidocs.html:72-101]()

## Web Interface

The Corellium integration includes a web UI at [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html]() for managing instances and analyzing apps.

### Instance Management UI

The dynamic analysis page displays:

- **Instance Table**: Lists all iOS instances with state (`on`, `off`, `paused`, `creating`, etc.), progress bars for restore operations, and action buttons
- **Action Buttons**: Start, Stop, Unpause, Reboot, Destroy (dynamically enabled based on instance state)
- **Create VM Modal**: Form to create new instances with device model and iOS version dropdowns populated from `get_supported_models()` and `get_supported_os()`
- **Instance Selector**: Dropdown of running instances for dynamic analysis

### Application Management UI

- **Apps in Device Table**: Dynamically populated by `list_apps()` showing installed apps with icons, bundle IDs, and action buttons
- **Apps Available Table**: Shows uploaded IPAs from MobSF database with "Upload & Install" button calling `setup_environment()`
- **View Report Button**: Links to dynamic analysis report if it exists

JavaScript AJAX calls at [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html:225-450]() handle:

- VM lifecycle operations (`start_vm()`, `stop_vm()`, `destroy_vm()`, etc.)
- Loading device models and iOS versions for VM creation
- Listing installed apps on instance selection change
- Installing IPAs with loader overlay during setup

The UI communicates with Django views which wrap the Corellium API classes.

Sources: [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html:1-463](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:1-796]()

## Error Handling

The Corellium integration implements comprehensive error handling across all API operations:

### API Response Codes

| Code | Constant | Meaning |
|------|----------|---------|
| 200, 204 | `SUCCESS_RESP` | Successful API operation |
| 400, 403, 404, 409 | `ERROR_RESP` | Client error responses |
| Other | - | Network or server errors |

Methods return:
- `OK` (`'ok'` string) for successful operations
- Error message string on failure
- `False` on network/connection errors
- Error dict `{'error': message}` for Agent API errors

### Common Error Scenarios

**Authentication Failures**
- `api_auth()` returns `False` if API key is invalid
- HTTP 401/403 responses indicate permission issues
- Empty `CORELLIUM_API_KEY` setting logged as error

**Instance Operations**
- State-dependent operations (e.g., start when already running) return error message from API response
- Timeout errors after 20 seconds (`TIMEOUT = 20`)
- Network unreachable logged as error

**App Installation**
- Re-sign errors trigger AppSync fallback at [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:441-447]()
- AppSync installation failures return stdout error message
- IPA upload failures return error from `upload_ipa()` response

**Agent Availability**
- `agent_ready()` checks if Corellium Agent is operational
- Returns `False` if agent not responding
- Setup operations wait for agent before proceeding

All API methods include try-except blocks with logging via Python's `logging` module for debugging.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:18-33](), [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:54-84](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:410-459]()

## Troubleshooting

### Common Issues

1. **API Authentication Failures**
   - Verify your API key is correctly configured
   - Ensure the Corellium API domain is accessible from your network

2. **Instance Creation Issues**
   - Check your Corellium account has available resources
   - Verify the selected device model and OS version are supported

3. **Network Connectivity Problems**
   - If using proxies, verify proxy settings in MobSF configuration
   - Check if upstream_proxy is correctly configured

4. **App Installation Failures**
   - Ensure the IPA file is valid and properly signed
   - Check the Corellium agent is running with `agent_ready()`

### Debug Logging

The Corellium integration includes extensive logging that can help diagnose issues:

- All API calls include error logging
- Network failures are captured and reported
- App installation and execution issues are logged with error details

Consult the MobSF logs for detailed error messages when troubleshooting Corellium integration issues.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-643]()

---

# Page: Frida Instrumentation (iOS)

# Frida Instrumentation (iOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js)
- [mobsf/DynamicAnalyzer/views/android/frida_core.py](mobsf/DynamicAnalyzer/views/android/frida_core.py)
- [mobsf/DynamicAnalyzer/views/android/tests_frida.py](mobsf/DynamicAnalyzer/views/android/tests_frida.py)
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py](mobsf/DynamicAnalyzer/views/ios/frida_core.py)
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py](mobsf/DynamicAnalyzer/views/ios/tests_frida.py)
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)

</details>



This page documents the iOS Frida instrumentation subsystem: the `Frida` class in `mobsf/DynamicAnalyzer/views/ios/frida_core.py`, the SSH tunnel mechanism for reaching Corellium-hosted Frida servers, the bundled script categories, and how `frida_response` routes messages to output files.

For Android Frida instrumentation, see [3.1.2](#3.1.2). For the Corellium API classes that provide the SSH connection string used here, see [3.2.1](#3.2.1). For the overall iOS dynamic analysis flow, see [3.2](#3.2).

---

## Overview

iOS dynamic analysis in MobSF runs against Corellium virtual devices. Because the Frida server inside a Corellium VM is not directly reachable from the host, the iOS `Frida` class sets up an SSH tunnel through the Corellium bastion host before attaching. The instrumentation entry point is the `ios_instrument` view in `mobsf/DynamicAnalyzer/views/ios/tests_frida.py`.

**Instrumentation flow diagram**

```mermaid
sequenceDiagram
    participant "Browser (dynamic_analyzer.html)" as UI
    participant "ios_instrument (tests_frida.py)" as View
    participant "CorelliumInstanceAPI" as CAPI
    participant "Frida (frida_core.py)" as FCore
    participant "ssh_jumphost_port_forward (corellium_ssh.py)" as SSH
    participant "frida.get_remote_device()" as FridaLib

    UI->>View: "POST /ios_instrument (action, bundle_id, instance_id, hooks, code)"
    View->>CAPI: "get_ssh_connection_string(instance_id)"
    CAPI-->>View: "ssh_string"
    View->>FCore: "Frida(ssh_string, hash, bundle_id, defaults, dump, auxiliary, extras, code)"
    View->>FCore: "spawn() or session(pid, bundle_id)"
    FCore->>FridaLib: "get_remote_device().spawn([bundle_id])"
    alt "ServerNotRunningError"
        FCore->>SSH: "ssh_jumphost_port_forward(ssh_string) [Thread]"
        FCore->>FridaLib: "retry get_remote_device().spawn()"
    end
    FCore->>FridaLib: "device.attach(_PID)"
    FCore->>FridaLib: "session.create_script(get_script())"
    FridaLib-->>FCore: "frida_response(message, data) [callback]"
```

Sources: [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122](), [mobsf/DynamicAnalyzer/views/ios/frida_core.py:178-254]()

---

## The `Frida` Class

**File:** `mobsf/DynamicAnalyzer/views/ios/frida_core.py`

### Constructor

```
Frida(ssh_string, app_hash, bundle_id, defaults, dump, auxiliary, extras, code)
```

| Parameter | Type | Purpose |
|---|---|---|
| `ssh_string` | `str` | SSH connection string from `CorelliumInstanceAPI.get_ssh_connection_string()` |
| `app_hash` | `str` | MD5 hash of the IPA; used as the upload directory name |
| `bundle_id` | `str` | iOS bundle identifier (e.g. `com.example.app`) |
| `defaults` | `list[str]` | Script stems to load from the `default/` directory |
| `dump` | `list[str]` | Script stems to load from the `dump/` directory |
| `auxiliary` | `list[str]` | Inline-generated auxiliary hook identifiers |
| `extras` | `dict` | Parameters for auxiliary scripts (e.g. `class_name`, `class_search`, `method_search`, `class_trace`) |
| `code` | `str` | Custom Frida JavaScript from the code editor |

The constructor sets up paths for output files relative to `settings.UPLD_DIR / hash`:

| Attribute | File | Purpose |
|---|---|---|
| `frida_log` | `mobsf_frida_out.txt` | General Frida log (shown in UI) |
| `dump_file` | `mobsf_dump_file.txt` | Data dumped by trace scripts (`[MBSFDUMP]` prefix) |
| `container_file` | `mobsf_app_container_path.txt` | App container path from RPC `get_container()` |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:32-63]()

### Key Methods

| Method | Description |
|---|---|
| `get_scripts(script_type, selected_scripts)` | Reads `.js` files from `frida_scripts/ios/{script_type}/`, returning matching file contents |
| `get_auxiliary()` | Generates inline Frida script strings for selected auxiliary actions |
| `get_script(nolog=False)` | Assembles the final combined script from all categories |
| `frida_ssh_forward()` | Launches `ssh_jumphost_port_forward` in a daemon thread |
| `spawn()` | Calls `frida.get_remote_device().spawn([bundle_id])`; falls back to SSH tunnel on `ServerNotRunningError` |
| `session(pid, bundle_id)` | Attaches to `_PID`, creates and loads the combined script, runs the session loop |
| `ps()` | Calls `frida.get_remote_device().enumerate_applications()` to list running PIDs |
| `api_handler(api)` | Invokes RPC exports (`get_container`, `getLoadedClasses`, `getMethods`, `getImplementations`) |
| `clean_up()` | Deletes `frida_log`, `dump_file`, and `container_file` before a fresh spawn |
| `write_log(file_path, data)` | Appends `data` to a file in UTF-8 with error replacement |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:65-339]()

---

## SSH Tunnel and Port Forwarding

Corellium instances expose the Frida server only over SSH. The `frida_ssh_forward()` method wraps `ssh_jumphost_port_forward` from `mobsf/DynamicAnalyzer/views/ios/corellium_ssh.py` in a daemon thread with a 3-second startup delay.

**When it triggers:** Inside `spawn()`, if `frida.get_remote_device().spawn()` raises `frida.ServerNotRunningError`, the method calls `frida_ssh_forward()` and retries the spawn. Similarly in `ps()`, if the initial device call fails, the SSH tunnel is established before retrying.

```mermaid
flowchart TD
    A["spawn() called"] --> B["frida.get_remote_device().spawn(bundle_id)"]
    B --> C{"Success?"}
    C -- "Yes" --> D["_PID set"]
    C -- "ServerNotRunningError" --> E["frida_ssh_forward() [Thread]"]
    E --> F["sleep(3)"]
    F --> G["retry: frida.get_remote_device().spawn()"]
    G --> D
    D --> H["session(None, None) [Thread]"]
    H --> I["device.attach(_PID)"]
    I --> J["session.create_script(get_script())"]
    J --> K["script.on('message', frida_response)"]
    K --> L["script.load()"]
    L --> M["api_handler(script.exports_sync)"]
    M --> N["sys.stdin.read() — blocks until report generation"]
    N --> O["script.unload(); session.detach()"]
```

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:163-254]()

---

## Script Assembly Pipeline

`get_script()` combines four categories in order, wrapped in an `rpc.exports` block and a 1-second `setTimeout`.

**Script assembly diagram**

```mermaid
flowchart LR
    subgraph "get_script() assembly"
        code["self.code (custom editor)"]
        default_scripts["get_scripts('default', self.defaults)"]
        dump_scripts["get_scripts('dump', self.dump)"]
        rpc_scripts["get_scripts('rpc', ['*'])"]
        aux_scripts["get_auxiliary()"]
        bridge["bridge_loader.inject_bridge_support(final, 'objc')"]
    end

    code --> combined["combined = join all scripts"]
    default_scripts --> combined
    dump_scripts --> combined
    aux_scripts --> combined
    rpc_scripts --> rpc_block["rpc.exports = { ... }"]
    rpc_block --> final["final = rpc_block + setTimeout(combined, 1000)"]
    combined --> final
    final --> bridge --> output["script string returned"]
```

The bridge injection (`inject_bridge_support` with `'objc'`) is only applied when Frida 17.0.0+ is detected via `get_bridge_loader().is_required_and_available()`. This differs from Android, which passes `'java'` to the same bridge loader.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:108-138]()

---

## Script Categories and Bundled Scripts

Scripts are stored under `mobsf/DynamicAnalyzer/tools/frida_scripts/ios/` and organized into subdirectories by category.

### Default Scripts (`default/`)

Loaded when the stem name appears in `self.defaults`. The UI exposes one default script:

| UI Label | Script Stem | File |
|---|---|---|
| Jailbreak Detection Bypass | `jailbreak_bypass` | `default/jailbreak_bypass.js` |

`jailbreak_bypass.js` hooks `stat64`, `stat` in `libSystem.B.dylib`, resolves all Objective-C methods with `*jail*` in their name via `ApiResolver('objc')`, intercepts `fileExistsAtPath` and `canOpenURL`, and replaces return values to prevent common jailbreak checks from succeeding.

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js:1-219]()

### Dump (Trace) Scripts (`dump/`)

Each script prefixes its output with `[MBSFDUMP]`, causing `frida_response` to route it to `mobsf_dump_file.txt` rather than the general Frida log.

| UI Label | Script Stem | What It Captures |
|---|---|---|
| Network | `network` | Network calls |
| Crypto | `crypto` | Cryptographic operations |
| Cookies | `cookies` | HTTP cookie access |
| File Access | `file-access` | File system reads/writes |
| Json Data | `json` | JSON serialization/deserialization |
| Sqlite Query | `sqlite` | SQLite database queries |
| Data Directory | `data-dir` | File paths + `NSFileProtectionKey` values for app home directory |
| Keychain | `keychain` | Keychain read/write operations |
| NSLog | `nslog` | `NSLog` output |
| Text Inputs | `text-inputs` | Text field values |
| URL Credential Storage | `nsurlcredentialstorage` | `NSURLCredentialStorage` access |
| User Defaults | `nsuserdefaults` | All keys/values from `NSUserDefaults` |
| Pasteboard | `pasteboard` | `UIPasteboard` access |

`data-dir.js` enumerates `NSFileManager` contents of the app home directory via `NSProcessInfo.processInfo().environment()["HOME"]` and reports the `NSFileProtectionKey` attribute for each file.

`nsuserdefaults.js` reads the full `dictionaryRepresentation()` of the default `NSUserDefaults` store and sends it as a JSON object.

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js:1-65](), [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js:1-35]()

### RPC Scripts (`rpc/`)

All files in `rpc/` are loaded unconditionally (`['*']`). These define the `rpc.exports` object that `api_handler` calls via `script.exports_sync`. The `get_container()` RPC export retrieves the app's sandbox container path, written to `mobsf_app_container_path.txt`.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:65-78](), [mobsf/DynamicAnalyzer/views/ios/frida_core.py:279-325]()

### Auxiliary Scripts (inline-generated)

Auxiliary scripts are generated as strings by functions imported from `mobsf/DynamicAnalyzer/views/ios/frida_auxiliary_scripts.py`. They do not correspond to `.js` files on disk.

| UI Label | `auxiliary` Value | Generator Function | `extras` Key Required |
|---|---|---|---|
| Enumerate Classes | `enum_class` | `get_loaded_classes()` | — |
| Enumerate Classes & Methods | `enum_class_methods` | `get_loaded_classes_methods()` | — |
| Capture Strings | `string_capture` | `string_capture()` | — |
| Capture String Comparisons | `string_compare` | `string_compare()` | — |
| Enumerate Class Methods | `enum_methods` | `get_methods(class_name)` | `class_name` |
| Search Class Pattern | `search_class` | `class_pattern(class_search)` | `class_search` |
| Find Classes with Specific Method | `search_method` | `classes_with_method(method_search)` | `method_search` |
| Trace Class Methods | `trace_class` | `class_trace(class_trace)` | `class_trace` |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:80-106]()

---

## `frida_response` Callback

The `frida_response` method is registered as the Frida `message` event handler. It routes output to different files based on message prefixes.

**Message routing diagram**

```mermaid
flowchart TD
    msg["message from Frida script (frida_response)"]
    msg --> check_payload{"'payload' in message?"}
    check_payload -- "No" --> log_error["logger.error('[Frida] ...')"]
    check_payload -- "Yes" --> get_msg["msg = message['payload']"]
    get_msg --> check_dump{"'[MBSFDUMP]' in msg?"}
    check_dump -- "Yes" --> write_dump["write_log(dump_file, msg)"]
    check_dump -- "No" --> check_jb{"msg.startswith('[Jailbreak Detection Bypass]')?"}
    check_jb -- "Yes" --> write_frida1["write_log(frida_log, msg)"]
    check_jb -- "No" --> check_aux{"msg.startswith('[AUXILIARY]')?"}
    check_aux -- "Yes" --> reformat["replace '[AUXILIARY]' with '[*]'"]
    reformat --> write_frida2["write_log(frida_log, msg)"]
    check_aux -- "No" --> debug_log["logger.debug('[Frida] ...')"]
    debug_log --> write_frida3["write_log(frida_log, msg)"]
```

| Prefix | Destination File | Notes |
|---|---|---|
| `[MBSFDUMP]` | `mobsf_dump_file.txt` | All dump/trace scripts use this prefix |
| `[Jailbreak Detection Bypass]` | `mobsf_frida_out.txt` | From `jailbreak_bypass.js` |
| `[AUXILIARY]` | `mobsf_frida_out.txt` | Reformatted to `[*]` before writing |
| (anything else) | `mobsf_frida_out.txt` | Also logged at DEBUG level |
| (no payload) | — | Logged at ERROR level only |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:140-161]()

---

## `ios_instrument` View

**File:** `mobsf/DynamicAnalyzer/views/ios/tests_frida.py`

The `ios_instrument` view handles `POST /ios_instrument`. It is the HTTP entry point for all Frida actions from the iOS dynamic analyzer UI.

| POST Parameter | Description |
|---|---|
| `frida_action` | `spawn`, `session`, `ps`, or `get` |
| `instance_id` | Corellium instance ID |
| `bundle_id` | App bundle identifier |
| `hash` | MD5 hash of the IPA |
| `default_hooks` | Comma-separated default script stems |
| `dump_hooks` | Comma-separated dump script stems |
| `auxiliary_hooks` | Comma-separated auxiliary identifiers |
| `frida_code` | Custom JavaScript from code editor |
| `pid` | (Optional) PID for attach action |
| `new_bundle_id` | (Optional) Bundle ID for attach-to-different-process |
| `class_name`, `class_search`, `method_search`, `class_trace` | (Optional) extras for auxiliary scripts |

Actions:

| `frida_action` | Behavior |
|---|---|
| `spawn` | Calls `Frida.spawn()`, then starts `Frida.session(None, None)` in a daemon thread |
| `session` | Starts `Frida.session(None, None)` in a daemon thread (no re-spawn) |
| `ps` | Calls `Frida.ps()` synchronously, returns process list |
| `get` | Calls `Frida.get_script(nolog=True)` and returns the assembled script text |

When `pid` is provided, `session()` is passed `(int(pid), new_bundle_id)` to attach to a different process.

Sources: [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122]()

---

## UI Integration

The iOS dynamic analyzer template at `mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html` renders the Frida control panel in the center column.

**Script selection panels:**

| Panel | HTML name attribute | Maps to constructor argument |
|---|---|---|
| Default Frida Scripts | `default_hooks` | `defaults` |
| Trace Frida Scripts | `dump_hooks` | `dump` |
| Auxiliary Frida Scripts | `auxiliary` | `auxiliary` |

**Instrumentation buttons:**

| Button ID | Action sent | Description |
|---|---|---|
| `#run` | `spawn` | Run button (app install + spawn) |
| `#frida_spawn` | `spawn` | Spawn & Inject |
| `#frida_session` | `session` | Re-inject into existing session |
| `#frida_attach` | `ps` + modal | Opens process list, then attaches |

The **Frida Logs** section polls `{% url 'frida_logs' %}?hash={{ hash }}&stream=1` every 3 seconds via `setInterval` and renders the contents of `mobsf_frida_out.txt` into the `#frida-logs` `<pre>` element.

The **Frida Code Editor** uses CodeMirror with JavaScript mode and JSHint linting. The editor content is saved to `sessionStorage` under the key `"code"` and restored on page load. The "Available Scripts" `<select>` is populated by calling `{% url 'list_frida_scripts' %}` with `device: 'ios'`.

Sources: [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html:173-298](), [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html:783-806]()

---

## Differences from Android Frida Instrumentation

| Aspect | iOS (`frida_core.py`) | Android (`frida_core.py`) |
|---|---|---|
| Device target | `frida.get_remote_device()` | `frida.get_device(get_device(), FRIDA_TIMEOUT)` |
| SSH tunnel | Required for Corellium; `frida_ssh_forward()` on `ServerNotRunningError` | Not applicable |
| Script categories | `default`, `dump`, `rpc`, auxiliary | `default`, `rpc`, auxiliary (no `dump` category) |
| Bridge type | `'objc'` | `'java'` |
| Output files | `frida_log`, `dump_file`, `container_file` | `frida_log`, `api_mon`, `deps`, `clipboard` |
| API monitor | Not present | `mobsf_api_monitor.txt` + Live API Monitor page |
| Constructor `ssh_string` param | Required | Not present |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:32-63](), [mobsf/DynamicAnalyzer/views/android/frida_core.py:30-46]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive details on the MobSF REST API, which enables programmatic interaction with the Mobile Security Framework's capabilities for mobile application security testing.

## Overview

MobSF provides a REST API that allows you to automate mobile app security testing workflows, integrate with CI/CD pipelines, and access all core functionality including static analysis, dynamic analysis, and report generation. This reference covers API authentication, available endpoints, required parameters, and response formats.

### API Authentication

All API requests are validated by `RestApiAuthMiddleware` ([mobsf/MobSF/views/api/api_middleware.py]()), registered as the first entry in the `MIDDLEWARE` tuple in `settings.py`. The middleware checks for the API key in either of two request headers:

| Header Name | Example |
|---|---|
| `Authorization` | `Authorization: <api_key>` |
| `X-Mobsf-Api-Key` | `X-Mobsf-Api-Key: <api_key>` |

The API key is resolved at startup by the `api_key()` function in [mobsf/MobSF/init.py:193-214](), which checks in order:

1. Docker secret file (`MOBSF_API_KEY_FILE` env var pointing to a file path)
2. Environment variable `MOBSF_API_KEY`
3. SHA-256 hash of the `secret` file in `MOBSF_HOME`

The current API key is displayed in the web UI at `/api_docs` (rendered by `api_docs()` in [mobsf/MobSF/views/home.py:195-211]()) and printed to stdout on startup via `print_version()`.

Sources:
- [mobsf/MobSF/init.py:193-214]()
- [mobsf/MobSF/views/home.py:195-211]()
- [mobsf/MobSF/settings.py:206-212]()

## API Architecture

**REST API routing and module structure**

```mermaid
flowchart TD
    Client["REST API Client"] --> |"Authorization or X-Mobsf-Api-Key header"| Middleware["RestApiAuthMiddleware\n(api_middleware.py)"]
    Middleware --> URLs["urls.py\n/api/v1/..."]

    URLs --> SA["api_static_analysis.py\n/api/v1/upload\n/api/v1/scan\n/api/v1/report_json\netc."]
    URLs --> ADZ["api_android_dynamic_analysis.py\n/api/v1/dynamic/...\n/api/v1/android/...\n/api/v1/frida/..."]
    URLs --> AIDZ["api_ios_dynamic_analysis.py\n/api/v1/ios/...\n/api/v1/frida/ios_instrument\n/api/v1/dynamic/ios_report_json"]

    SA --> StaticAnalyzer["StaticAnalyzer views\n(android / ios / windows)"]
    SA --> |"make_api_response()"| Resp1["JSON Response"]
    ADZ --> DynamicAnalyzer["DynamicAnalyzer views\n(android operations / frida)"]
    ADZ --> |"make_api_response()"| Resp2["JSON Response"]
    AIDZ --> CorelliumViews["Corellium views\n(corellium_instance.py\ntests_frida.py)"]
    AIDZ --> |"make_api_response()"| Resp3["JSON Response"]

    StaticAnalyzer --> DB["RecentScansDB\nStaticAnalyzerAndroid\nStaticAnalyzerIOS"]
    StaticAnalyzer --> FS["UPLD_DIR / DWD_DIR\n(uploads / downloads)"]
```

All API responses are constructed with `make_api_response()` from `api_middleware.py`, which wraps a Python dict as a JSON `HttpResponse` with the appropriate HTTP status code.

Sources:
- [mobsf/MobSF/urls.py:83-180]()
- [mobsf/MobSF/settings.py:206-212]()
- [mobsf/MobSF/views/api/api_static_analysis.py:1-45]()
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-45]()

## API Authentication Flow

**How `RestApiAuthMiddleware` validates requests**

```mermaid
sequenceDiagram
    participant C as "REST Client"
    participant M as "RestApiAuthMiddleware\n(api_middleware.py)"
    participant I as "api_key()\n(init.py)"
    participant E as "API Endpoint\n(api_static_analysis.py etc.)"

    C->>M: "HTTP Request\nAuthorization: <key>\nor X-Mobsf-Api-Key: <key>"
    M->>I: "Resolve expected API key\n(Docker secret / env var / secret file)"
    I->>M: "Expected key value"

    alt "Key matches"
        M->>E: "Forward request"
        E->>C: "JSON response via make_api_response()"
    else "Key missing or wrong"
        M->>C: "HTTP 401 Unauthorized"
    end
```

Sources:
- [mobsf/MobSF/settings.py:206-212]()
- [mobsf/MobSF/init.py:193-214]()

## API Endpoints

The API endpoints are organized into the following categories:

### Static Analysis Endpoints

Implemented in `mobsf/MobSF/views/api/api_static_analysis.py`. See page [4.1]() for full parameter and response documentation.

| Endpoint | Method | View Function | Description |
|---|---|---|---|
| `/api/v1/upload` | POST | `api_upload` | Upload a file for analysis |
| `/api/v1/scan` | POST | `api_scan` | Trigger scan on an uploaded file |
| `/api/v1/scan_logs` | POST | `api_scan_logs` | Stream live scan log output |
| `/api/v1/search` | GET/POST | `api_search` | Search scans by hash, name, or package |
| `/api/v1/scans` | GET | `api_recent_scans` | List recent scans |
| `/api/v1/tasks` | GET | `api_tasks` | List async scan task queue |
| `/api/v1/delete_scan` | POST | `api_delete_scan` | Delete a scan and its files |
| `/api/v1/scorecard` | POST | `api_scorecard` | Get AppSec scorecard for a scan |
| `/api/v1/download_pdf` | POST | `api_pdf_report` | Download PDF report |
| `/api/v1/report_json` | POST | `api_json_report` | Get full JSON report |
| `/api/v1/view_source` | POST | `api_view_source` | View a decompiled source file |
| `/api/v1/compare` | POST | `api_compare` | Compare two scans |
| `/api/v1/suppress_by_rule` | POST | `api_suppress_by_rule_id` | Suppress findings by rule ID |
| `/api/v1/suppress_by_files` | POST | `api_suppress_by_files` | Suppress findings by file path |
| `/api/v1/list_suppressions` | POST | `api_list_suppressions` | List active suppressions |
| `/api/v1/delete_suppression` | POST | `api_delete_suppression` | Delete a suppression |

Sources:
- [mobsf/MobSF/urls.py:85-102]()
- [mobsf/MobSF/views/api/api_static_analysis.py:39-250]()
- [mobsf/templates/general/apidocs.html:28-46]()

### Android Dynamic Analysis Endpoints

Implemented in `mobsf/MobSF/views/api/api_android_dynamic_analysis.py`. See page [4.2]() for full parameter and response documentation.

| Endpoint | Method | View Function | Description |
|---|---|---|---|
| `/api/v1/dynamic/get_apps` | POST | `api_get_apps` | List installed apps available for dynamic analysis |
| `/api/v1/dynamic/start_analysis` | POST | `api_start_analysis` | Start dynamic analysis session |
| `/api/v1/dynamic/stop_analysis` | POST | `api_stop_analysis` | Stop dynamic analysis session |
| `/api/v1/dynamic/report_json` | POST | `api_dynamic_report` | Get Android dynamic analysis JSON report |
| `/api/v1/android/logcat` | POST | `api_logcat` | Stream logcat output |
| `/api/v1/android/mobsfy` | POST | `api_mobsfy` | MobSFy the connected VM/emulator/device |
| `/api/v1/android/adb_command` | POST | `api_adb_execute` | Execute an ADB shell command |
| `/api/v1/android/root_ca` | POST | `api_root_ca` | Install or remove MobSF Root CA |
| `/api/v1/android/global_proxy` | POST | `api_global_proxy` | Set or unset global HTTP(S) proxy |
| `/api/v1/android/activity` | POST | `api_act_tester` | Trigger exported activity tester |
| `/api/v1/android/start_activity` | POST | `api_start_activity` | Start a specific activity |
| `/api/v1/android/tls_tests` | POST | `api_tls_tester` | Run TLS/SSL security tests |
| `/api/v1/frida/instrument` | POST | `api_instrument` | Instrument app with Frida scripts |
| `/api/v1/frida/api_monitor` | POST | `api_api_monitor` | Start Frida API monitor |
| `/api/v1/frida/get_dependencies` | POST | `api_get_dependencies` | Get Frida script dependencies |
| `/api/v1/frida/logs` | POST | `api_frida_logs` | Get Frida instrumentation logs |
| `/api/v1/frida/list_scripts` | POST | `api_list_frida_scripts` | List available Frida scripts |
| `/api/v1/frida/get_script` | POST | `api_get_script_content` | Retrieve content of a Frida script |
| `/api/v1/dynamic/view_source` | POST | `api_dynamic_view_file` | View a file from a dynamic analysis session |

Sources:
- [mobsf/MobSF/urls.py:104-125]()
- [mobsf/templates/general/apidocs.html:49-69]()

### iOS Dynamic Analysis Endpoints

Implemented in `mobsf/MobSF/views/api/api_ios_dynamic_analysis.py`. These endpoints wrap Corellium instance operations via `CorelliumAPI`, `CorelliumInstanceAPI`, and `CorelliumAgentAPI` (see [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py]()). See page [4.2]() for full parameter and response documentation.

| Endpoint | Method | View Function | Description |
|---|---|---|---|
| `/api/v1/ios/corellium_supported_models` | POST | `api_corellium_get_supported_models` | List supported Corellium device models |
| `/api/v1/ios/corellium_ios_versions` | POST | `api_corellium_get_supported_ios_versions` | List supported iOS versions for a model |
| `/api/v1/ios/corellium_create_ios_instance` | POST | `api_corellium_create_ios_instance` | Create a jailbroken iOS VM in Corellium |
| `/api/v1/ios/dynamic_analysis` | POST | `api_ios_dynamic_analysis` | Run iOS dynamic analysis |
| `/api/v1/ios/corellium_start_instance` | POST | `api_corellium_start_instance` | Start a Corellium iOS VM |
| `/api/v1/ios/corellium_stop_instance` | POST | `api_corellium_stop_instance` | Stop a Corellium iOS VM |
| `/api/v1/ios/corellium_unpause_instance` | POST | `api_corellium_unpause_instance` | Unpause a Corellium iOS VM |
| `/api/v1/ios/corellium_reboot_instance` | POST | `api_corellium_reboot_instance` | Reboot a Corellium iOS VM |
| `/api/v1/ios/corellium_destroy_instance` | POST | `api_corellium_destroy_instance` | Destroy a Corellium iOS VM |
| `/api/v1/ios/corellium_list_apps` | POST | `api_corellium_instance_list_apps` | List apps installed on a Corellium instance |
| `/api/v1/ios/setup_environment` | POST | `api_setup_environment` | Setup Frida/SSH environment for dynamic analysis |
| `/api/v1/ios/dynamic_analyzer` | POST | `api_ios_dynamic_analyzer` | Render iOS dynamic analyzer state |
| `/api/v1/ios/run_app` | POST | `api_run_app` | Run an app on the Corellium instance |
| `/api/v1/ios/stop_app` | POST | `api_stop_app` | Stop a running app |
| `/api/v1/ios/remove_app` | POST | `api_remove_app` | Uninstall an app |
| `/api/v1/ios/take_screenshot` | POST | `api_take_screenshot` | Capture a screenshot of the device |
| `/api/v1/ios/get_app_container_path` | POST | `api_get_app_container_path` | Get the on-device container path for an app |
| `/api/v1/ios/network_capture` | POST | `api_network_capture` | Start or stop network capture (PCAP) |
| `/api/v1/ios/live_pcap_download` | POST | `api_live_pcap_download` | Download a live PCAP file |
| `/api/v1/ios/ssh_execute` | POST | `api_ssh_execute` | Execute a command over SSH |
| `/api/v1/ios/download_app_data` | POST | `api_download_app_data` | Download app data directory |
| `/api/v1/ios/instance_input` | POST | `api_instance_input` | Send touch/input events to the instance |
| `/api/v1/ios/system_logs` | POST | `api_system_logs` | Get device system logs |
| `/api/v1/ios/file_upload` | POST | `api_device_file_upload` | Upload a file to the device |
| `/api/v1/ios/file_download` | POST | `api_device_file_download` | Download a file from the device |
| `/api/v1/frida/ios_instrument` | POST | `api_ios_instrument` | Instrument iOS app with Frida |
| `/api/v1/dynamic/ios_report_json` | POST | `api_ios_view_report` | Get iOS dynamic analysis JSON report |

Sources:
- [mobsf/MobSF/urls.py:127-180]()
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:21-100]()
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:64-89]()
- [mobsf/templates/general/apidocs.html:73-93]()

## API Request/Response Flow

**Static analysis scan lifecycle via the REST API**

```mermaid
sequenceDiagram
    participant C as "REST Client"
    participant U as "api_upload()\n(api_static_analysis.py)"
    participant S as "api_scan()\n(api_static_analysis.py)"
    participant SA as "static_analyzer() or\nstatic_analyzer_ios()\nor staticanalyzer_windows()"
    participant DB as "RecentScansDB\nStaticAnalyzerAndroid\nStaticAnalyzerIOS"
    participant R as "api_json_report() or\napi_pdf_report()"

    C->>U: "POST /api/v1/upload\nfile=<binary>"
    U->>DB: "add_to_recent_scan()\nhandle_uploaded_file()"
    U->>C: "{hash, scan_type, file_name, analyzer}"

    C->>S: "POST /api/v1/scan\nhash=<md5>"
    S->>SA: "Dispatch to platform analyzer"
    SA->>DB: "Store analysis results"
    SA->>C: "Full analysis JSON via make_api_response()"

    C->>R: "POST /api/v1/report_json\nhash=<md5>"
    R->>DB: "Read stored results"
    R->>C: "JSON report"
```

Sources:
- [mobsf/MobSF/views/api/api_static_analysis.py:39-100]()
- [mobsf/MobSF/views/scanning.py:16-60]()

## Key API Request Examples

### 1. Upload a File

**Endpoint:** `POST /api/v1/upload` — handled by `api_upload()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `file`: binary file content (APK, IPA, XAPK, AAB, APPX, etc.)

**Response:**
```json
{
  "hash": "<md5_of_file>",
  "scan_type": "apk",
  "file_name": "example.apk",
  "analyzer": "static_analyzer"
}
```

### 2. Scan a File

**Endpoint:** `POST /api/v1/scan` — handled by `api_scan()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `hash`: MD5 hash returned from `/api/v1/upload`

**Response:** Full JSON analysis report (same structure as `api_json_report()`).

### 3. Download PDF Report

**Endpoint:** `POST /api/v1/download_pdf` — handled by `api_pdf_report()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `hash`: MD5 hash of a completed scan

**Response:** `application/pdf` binary content.

### 4. Start Android Dynamic Analysis

**Endpoint:** `POST /api/v1/dynamic/start_analysis` — handled by `api_start_analysis()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `hash`: MD5 hash of the APK to analyze

**Response:**
```json
{
  "status": "ok",
  "message": "Dynamic Analysis Started"
}
```

### 5. Get JSON Report

**Endpoint:** `POST /api/v1/report_json` — handled by `api_json_report()`

**Headers:** `Authorization: <API_KEY>`

**Form Data:**
- `hash`: MD5 hash of a completed scan

**Response:** Complete JSON report object from the database model (`StaticAnalyzerAndroid` or `StaticAnalyzerIOS`).

## Error Handling

API errors are returned with appropriate HTTP status codes:

- `400 Bad Request`: Invalid parameters
- `401 Unauthorized`: Invalid or missing API key
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Missing required parameters
- `500 Internal Server Error`: Server-side error

Error responses include a JSON body with an error message:

```json
{
  "error": "Error message description"
}
```

Sources:
- [mobsf/MobSF/views/api/api_static_analysis.py:64-73]()
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:36-44]()

## Async Analysis

When `MOBSF_ASYNC_ANALYSIS=1` is set, scans are queued via Django Q rather than executed synchronously. The API workflow in async mode:

1. `POST /api/v1/upload` — stores the file, returns `hash`
2. `POST /api/v1/scan` — enqueues a task via `async_analysis()`, returns immediately
3. `GET /api/v1/tasks` — handled by `api_tasks()`, polls `EnqueuedTask` model for status
4. `POST /api/v1/report_json` — retrieve results once the task reaches `Success` state

**Async scan task lifecycle**

```mermaid
flowchart TD
    Upload["POST /api/v1/upload\napi_upload()"] --> |"handle_uploaded_file()\nadd_to_recent_scan()"| UploadDir["UPLD_DIR/<hash>/"]
    Scan["POST /api/v1/scan\napi_scan()"] --> |"async_analysis()\ndjango_q task"| Queue["Q_CLUSTER\n(scan_queue)"]
    Queue --> Worker["DjangoQ Worker\nasync_task.py"]
    Worker --> |"static_analyzer()\nor static_analyzer_ios()"| Analyzer["Platform Analyzer"]
    Analyzer --> DB["StaticAnalyzerAndroid\nor StaticAnalyzerIOS"]
    Worker --> |"Scan Queued -> Started ->\nSuccess or Failed"| TaskDB["EnqueuedTask model"]

    Client["REST Client"] --> |"GET /api/v1/tasks\napi_tasks()"| TaskDB
    Client --> |"POST /api/v1/report_json\napi_json_report()"| DB
```

Sources:
- [mobsf/MobSF/settings.py:349-363]()

## API Usage Notes

| Topic | Detail |
|---|---|
| **Rate limiting** | Default `RATELIMIT = '7/m'` (7 requests/minute), configured via `MOBSF_RATELIMIT` env var |
| **Upload size limit** | `DATA_UPLOAD_MAX_MEMORY_SIZE = 256 MB` (configurable in `settings.py`) |
| **API-only mode** | Set `MOBSF_API_ONLY=1` to disable the web UI and serve only `/api/v1/` routes |
| **Async analysis** | `MOBSF_ASYNC_ANALYSIS=1` enables task queuing; `MOBSF_ASYNC_ANALYSIS_TIMEOUT` (default 60 min) controls worker timeout |
| **HTTPS** | In production deployments behind Nginx, the API is served over HTTPS. The `SECURE_PROXY_SSL_HEADER` setting is pre-configured for reverse proxy use. |

Sources:
- [mobsf/MobSF/settings.py:124-127]()
- [mobsf/MobSF/settings.py:246-246]()
- [mobsf/MobSF/settings.py:349-363]()
- [mobsf/MobSF/settings.py:370-370]()

## Integration with CI/CD Pipelines

MobSF's REST API is designed to integrate with continuous integration and continuous deployment pipelines. You can:

1. Upload and scan apps automatically as part of your build process
2. Fail builds based on security findings
3. Generate reports for security reviews
4. Compare new versions with previous ones for security regression

The API can be used with popular CI/CD tools like Jenkins, GitHub Actions, GitLab CI, etc.

For complete API documentation with examples, you can access the `/api_docs` endpoint in your MobSF installation.

Sources:
- [mobsf/templates/general/apidocs.html:15-26]()
- [mobsf/MobSF/views/home.py:195-211]()

---

# Page: Static Analysis APIs

# Static Analysis APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the REST API endpoints for programmatic access to MobSF's static analysis functionality. These endpoints enable automation of mobile application security analysis workflows, including file upload, scan initiation, report generation, and result management.

For dynamic analysis API endpoints, see [Dynamic Analysis APIs](#4.2). For general information about MobSF's architecture and static analysis capabilities, see [Static Analysis](#2) and [Architecture](#1.2).

---

## Authentication

All static analysis API endpoints require authentication using an API key. The API key is generated during MobSF initialization and stored in the `.MobSF/secret` file within the configured home directory.

**Supported Authentication Methods:**

1. **Authorization Header:** `Authorization: <api_key>`
2. **Custom Header:** `X-Mobsf-Api-Key: <api_key>`

Both methods are equivalent and supported across all endpoints. The API key is validated by the `@api_required` decorator applied to all API view functions.

**Authentication Middleware:**

Authentication is enforced globally by `RestApiAuthMiddleware`, registered in `MIDDLEWARE` in [mobsf/MobSF/settings.py:207](), not by a per-view decorator. Individual API view functions are decorated with `@csrf_exempt` and `@request_method()`.

```mermaid
graph LR
    Request["HTTP Request"] --> RestApiAuthMiddleware["RestApiAuthMiddleware\n(api_middleware.py)"]
    RestApiAuthMiddleware --> AuthCheck{"API Key\nValid?"}
    AuthCheck -->|"Yes"| Handler["API Handler\n(@csrf_exempt,\n@request_method)"]
    AuthCheck -->|"No"| Error401["401 Unauthorized"]
    Handler --> make_api_response["make_api_response()"]
    make_api_response --> Response["JSON HTTP Response"]
```

Sources: [mobsf/MobSF/settings.py:206-212](), [mobsf/MobSF/views/api/api_static_analysis.py:39-45]()

---

## API Endpoints Overview

The following table summarizes all static analysis API endpoints:

| Endpoint | Method | Purpose | Parameters |
|----------|--------|---------|------------|
| `/api/v1/upload` | POST | Upload application file | `file` (multipart) |
| `/api/v1/scan` | POST | Perform static analysis scan | `hash`, `re_scan` (optional) |
| `/api/v1/scan_logs` | POST | Retrieve live scan logs | `hash` |
| `/api/v1/search` | POST | Search scan by MD5 or text | `query` |
| `/api/v1/scans` | GET | List recent scans | `page`, `page_size` (optional) |
| `/api/v1/tasks` | POST | Display scan queue tasks | None |
| `/api/v1/delete_scan` | POST | Delete scan results | `hash` |
| `/api/v1/scorecard` | POST | Generate security scorecard | `hash` |
| `/api/v1/download_pdf` | POST | Download PDF report | `hash` |
| `/api/v1/report_json` | POST | Generate JSON report | `hash` |
| `/api/v1/view_source` | POST | View source file contents | `hash`, `file`, `type` |
| `/api/v1/compare` | POST | Compare two applications | `hash1`, `hash2` |
| `/api/v1/suppress_by_rule` | POST | Suppress finding by rule ID | `hash`, `rule`, `type` |
| `/api/v1/suppress_by_files` | POST | Suppress finding by files | `hash`, `rule` |
| `/api/v1/list_suppressions` | POST | List all suppressions | `hash` |
| `/api/v1/delete_suppression` | POST | Delete suppression | `hash`, `rule`, `type`, `kind` |

**Sources:** [mobsf/templates/general/apidocs.html:28-46](), [mobsf/MobSF/views/api/api_static_analysis.py:1-339]()

---

## Upload and Scan Workflow

The typical workflow for analyzing an application via the REST API involves two sequential steps: upload and scan.

```mermaid
sequenceDiagram
    participant Client
    participant api_upload
    participant Upload
    participant handle_uploaded_file
    participant RecentScansDB
    participant api_scan
    participant static_analyzer
    participant Database

    Client->>api_upload: POST /api/v1/upload<br/>(multipart file)
    api_upload->>Upload: Upload(request)
    Upload->>Upload: validate_file_type()
    Upload->>handle_uploaded_file: process_upload()
    handle_uploaded_file->>handle_uploaded_file: generate_md5_hash()
    handle_uploaded_file-->>Upload: hash, scan_type
    Upload->>RecentScansDB: add_to_recent_scan()
    RecentScansDB-->>api_upload: success
    api_upload-->>Client: {"hash": "...", "scan_type": "apk"}

    Client->>api_scan: POST /api/v1/scan<br/>(hash=...)
    api_scan->>RecentScansDB: filter(MD5=hash)
    RecentScansDB-->>api_scan: scan_type
    api_scan->>static_analyzer: static_analyzer(request, hash)
    static_analyzer->>static_analyzer: parse_apk()
    static_analyzer->>static_analyzer: run_sast_rules()
    static_analyzer->>Database: save_results()
    static_analyzer-->>api_scan: analysis_results
    api_scan-->>Client: {"findings": [...], "api": {...}}
```

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:39-99](), [mobsf/StaticAnalyzer/tests.py:175-219]()

---

## Core Analysis Endpoints

### Upload File API

**Endpoint:** `/api/v1/upload`  
**Method:** `POST`  
**Handler:** `api_upload(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:39-45]()

Uploads an application file for analysis. Supported file types include:
- **Android:** `.apk`, `.xapk`, `.apks`, `.jar`, `.aar`, `.so`
- **iOS:** `.ipa`, `.dylib`, `.a`
- **Windows:** `.appx`

**Request Parameters:**
- `file`: Multipart form data containing the application binary

**Response (Success - 200):**
```json
{
  "file_name": "diva-beta.apk",
  "hash": "82ab8b2193b3cfb1c737e3a786be363a",
  "scan_type": "apk"
}
```

**Response (Error - 422/500):**
```json
{
  "error": "error message"
}
```

The `hash` value is the MD5 checksum used to identify the scan throughout subsequent API calls. The upload process validates file magic bytes, generates the hash, and creates an entry in `RecentScansDB`.

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:39-45](), [mobsf/templates/general/apidocs.html:103-181]()

---

### Scan File API

**Endpoint:** `/api/v1/scan`  
**Method:** `POST`  
**Handler:** `api_scan(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:60-99]()

Initiates static analysis on a previously uploaded file. The endpoint routes to platform-specific analyzers based on the scan type stored in `RecentScansDB`.

**Request Parameters:**
- `hash`: MD5 checksum from upload response (required)
- `re_scan`: Set to `1` to force re-analysis (optional, default: `0`)

**Platform Routing:**

```mermaid
graph TD
    api_scan["api_scan()"] --> ValidateHash{"is_md5(hash)?"}
    ValidateHash -->|No| Error422["422 Invalid Checksum"]
    ValidateHash -->|Yes| QueryDB["RecentScansDB.filter(MD5=hash)"]
    QueryDB --> CheckExists{"Record<br/>Exists?"}
    CheckExists -->|No| Error500["500 File Not Uploaded"]
    CheckExists -->|Yes| GetType["Get scan_type"]
    GetType --> Route{"scan_type"}
    Route -->|"apk, zip, jar, aar, so"| AndroidAnalyzer["static_analyzer()"]
    Route -->|"ipa, dylib, a"| iOSAnalyzer["static_analyzer_ios()"]
    Route -->|"appx"| WindowsAnalyzer["staticanalyzer_windows()"]
    AndroidAnalyzer --> Return200["200 JSON Response"]
    iOSAnalyzer --> Return200
    WindowsAnalyzer --> Return200
```

**Response (Success - 200):**
Returns comprehensive analysis results including:
- `api`: Detected API usage with file paths
- `manifest_analysis`: Permissions, components, vulnerabilities
- `code_analysis`: SAST findings organized by severity
- `certificate_analysis`: Signature scheme and certificate details
- `binary_analysis`: Native library security features

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:60-99](), [mobsf/templates/general/apidocs.html:183-275]()

---

### Scan Logs API

**Endpoint:** `/api/v1/scan_logs`  
**Method:** `POST`  
**Handler:** `api_scan_logs(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:102-113]()

Retrieves real-time scan progress logs for monitoring long-running analysis operations. Logs are stored during the scan process and include timestamps, status messages, and exception information.

**Request Parameters:**
- `hash`: MD5 checksum of the scan

**Response (Success - 200):**
```json
{
  "logs": [
    {
      "timestamp": "2024-08-04 00:23:35",
      "status": "Generating Hashes",
      "exception": null
    },
    {
      "timestamp": "2024-08-04 00:23:35",
      "status": "Extracting APK",
      "exception": null
    }
  ]
}
```

Logs are retrieved by `get_scan_logs(hash)` from [mobsf/MobSF/utils.py](), which reads log entries persisted during analysis.

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:102-113](), [mobsf/templates/general/apidocs.html:277-361]()

---

## Query and Management Endpoints

### Recent Scans API

**Endpoint:** `/api/v1/scans`  
**Method:** `GET`  
**Handler:** `api_recent_scans(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:48-57]()

Lists all recent scans with pagination support. Useful for dashboard integration and scan history management.

**Request Parameters (Query String):**
- `page`: Page number (optional, default: 1)
- `page_size`: Results per page (optional, default: all)

**Response (Success - 200):**
Returns array of scan objects from `RecentScansDB` model containing:
- `MD5`: Scan identifier
- `FILE_NAME`: Original filename
- `APP_NAME`: Application name
- `PACKAGE_NAME`: Package/bundle identifier
- `SCAN_TYPE`: File type (apk, ipa, appx)
- `TIMESTAMP`: Scan date/time

**Implementation Flow:**

```mermaid
graph LR
    Request["GET /api/v1/scans"] --> RecentScans["RecentScans(request)"]
    RecentScans --> recent_scans["recent_scans()"]
    recent_scans --> Query["RecentScansDB.objects.all()"]
    Query --> Paginate["Apply pagination"]
    Paginate --> Response["200 JSON Array"]
```

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:48-57](), [mobsf/StaticAnalyzer/tests.py:220-248]()

---

### Search API

**Endpoint:** `/api/v1/search`  
**Method:** `POST`  
**Handler:** `api_search(request)` in [mobsf/MobSF/views/api/api_static_analysis.py](), delegates to `search()` in [mobsf/MobSF/views/home.py:343-366]()

Searches for scans by MD5 hash, application name, package name, or filename.

**Request Parameters:**
- `query`: Search term (MD5, app name, package name, or filename)

**Search Logic:**
1. If `query` matches `MD5_REGEX`, queries `RecentScansDB` directly by MD5.
2. Otherwise, calls `find_checksum(query)` which searches `FILE_NAME`, `PACKAGE_NAME`, and `APP_NAME` fields for a case-insensitive match, returning the first result's MD5.
3. If no match is found, returns an error.

**Response (Success - 200):**
```json
{
  "checksum": "82ab8b2193b3cfb1c737e3a786be363a"
}
```

**Response (Error - 500):**
```json
{
  "error": "You can search by MD5, app name, package name, or file name."
}
```

Use the returned `checksum` value with `/api/v1/report_json` to fetch the full report.

Sources: [mobsf/MobSF/views/home.py:343-378](), [mobsf/MobSF/views/api/api_static_analysis.py](), [mobsf/templates/general/apidocs.html:363-441]()

---

### Delete Scan API

**Endpoint:** `/api/v1/delete_scan`  
**Method:** `POST`  
**Handler:** `api_delete_scan(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:127-139]()

Deletes scan results including database entries, uploaded files, analysis artifacts, and generated reports.

**Request Parameters:**
- `hash`: MD5 checksum of the scan to delete

**Response (Success - 200):**
```json
{
  "deleted": "yes"
}
```

or if hash not found:
```json
{
  "deleted": "scan hash not found"
}
```

The deletion process handled by `delete_scan()` removes:
- `RecentScansDB` entry
- Platform-specific database records (StaticAnalyzerAndroid, StaticAnalyzerIOS, StaticAnalyzerWindows)
- Uploaded files directory
- Extracted source code
- Generated reports

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:127-139](), [mobsf/templates/general/apidocs.html:444-522]()

---

### Tasks API

**Endpoint:** `/api/v1/tasks`  
**Method:** `POST`  
**Handler:** `api_tasks(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:116-124]()

Displays the asynchronous scan queue when Django-Q is enabled (see [Asynchronous Analysis](#2.6)). Returns information about queued, running, and completed tasks.

**Request Parameters:** None

**Response (Success - 200):**
Returns task information from `EnqueuedTask` model including task IDs, status, and queue position.

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:116-124](), [mobsf/templates/general/apidocs.html:34-35]()

---

## Report Generation Endpoints

### PDF Report API

**Endpoint:** `/api/v1/download_pdf`  
**Method:** `POST`  
**Handler:** `api_pdf_report(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:142-167]()

Generates and downloads a PDF report for static analysis results. The PDF is generated on-demand using `wkhtmltopdf` tool.

**Request Parameters:**
- `hash`: MD5 checksum of the scan

**Response (Success - 200):**
- **Content-Type:** `application/pdf`
- **Content:** Binary PDF data

**PDF Generation Process:**

```mermaid
graph TD
    Request["POST /api/v1/download_pdf"] --> pdf_func["pdf(request, hash, api=True)"]
    pdf_func --> ValidateHash{"Validate<br/>Hash"}
    ValidateHash -->|Invalid| Error400["400 Invalid scan hash"]
    ValidateHash -->|Valid| QueryDB["Query database for scan"]
    QueryDB --> CheckReport{"Report<br/>Exists?"}
    CheckReport -->|No| Error404["404 Report not Found"]
    CheckReport -->|Yes| RenderHTML["Render HTML template"]
    RenderHTML --> wkhtmltopdf["wkhtmltopdf conversion"]
    wkhtmltopdf --> PDFResponse["HTTP Response<br/>application/pdf"]
```

**Error Responses:**
- 400: Invalid scan hash
- 404: Report not found
- 500: PDF generation error

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:142-167](), [mobsf/templates/general/apidocs.html:607-685]()

---

### JSON Report API

**Endpoint:** `/api/v1/report_json`  
**Method:** `POST`  
**Handler:** `api_json_report(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:170-194]()

Returns complete static analysis results in JSON format. This is the primary endpoint for programmatic access to analysis data.

**Request Parameters:**
- `hash`: MD5 checksum of the scan

**Response Structure (Success - 200):**
The JSON report aggregates data from platform-specific database models and includes:

**Common Fields:**
- `file_name`, `hash`, `scan_type`, `app_name`, `package_name`
- `version`, `version_name`, `target_sdk`, `min_sdk`
- `manifest_analysis`, `permissions`, `components`
- `code_analysis` (organized by severity: high, warning, info, secure)
- `api_analysis`, `urls`, `domains`, `emails`
- `binary_analysis`, `certificate_analysis`
- `trackers`, `firebase`, `network_security`

**Platform-Specific Fields:**

For Android (from `StaticAnalyzerAndroid` model):
- `activities`, `services`, `receivers`, `providers`
- `libraries`, `android_api`, `code_analysis`
- `apkid`, `quark`, `malware_permissions`

For iOS (from `StaticAnalyzerIOS` model):
- `binary_analysis`, `code_analysis`, `plist_analysis`
- `libraries`, `entitlements`, `provisioning_profile`

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:170-194](), [mobsf/templates/general/apidocs.html:688-766]()

---

### Scorecard API

**Endpoint:** `/api/v1/scorecard`  
**Method:** `POST`  
**Handler:** `api_scorecard(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:252-275]()

Generates a security scorecard with overall security score and categorized findings. This endpoint is used by the AppSec Dashboard (see [Report Generation](#2.7)).

**Request Parameters:**
- `hash`: MD5 checksum of the scan

**Response (Success - 200):**
```json
{
  "hash": "82ab8b2193b3cfb1c737e3a786be363a",
  "security_score": 45,
  "appsec_score": "Needs Improvement",
  "total_trackers": 3,
  "trackers": [...],
  "summary": {
    "total_findings": 89,
    "high": 12,
    "warning": 45,
    "info": 28,
    "secure": 4
  },
  "averages": {
    "cvss": 5.2,
    "owasp_mstg": 3.8
  }
}
```

The scoring algorithm in `appsec_dashboard()` weighs severity levels and calculates an overall security score from 0-100.

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:252-275](), [mobsf/templates/general/apidocs.html:525-603](), [mobsf/StaticAnalyzer/tests.py:329-350]()

---

## Source Code Inspection

### View Source API

**Endpoint:** `/api/v1/view_source`  
**Method:** `POST`  
**Handler:** `api_view_source(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:212-229]()

Retrieves the contents of a specific source file from the decompiled/extracted application. Supports both Android (Java/Smali) and iOS (Objective-C/Swift) source files.

**Request Parameters:**
- `hash`: MD5 checksum of the scan
- `file`: Relative file path within the decompiled source directory
- `type`: Source type identifier

**Supported Types:**

| Type | Platform | Description |
|------|----------|-------------|
| `apk` | Android | Decompiled Java from APK |
| `studio` | Android | Android Studio project source |
| `eclipse` | Android | Eclipse project source |
| `java` | Android | Java source files |
| `smali` | Android | Smali disassembly |
| `ios` | iOS | Objective-C/Swift source |
| `ipa` | iOS | IPA extracted files |

**Response (Success - 200):**
```json
{
  "title": "MainActivity.java",
  "file": "jakhar/aseem/diva/MainActivity.java",
  "data": "package jakhar.aseem.diva;\n\nimport android.app.Activity;\n..."
}
```

**Routing Logic:**

```mermaid
graph TD
    Request["POST /api/v1/view_source"] --> ValidateParams{"Required<br/>params?"}
    ValidateParams -->|Missing| Error422["422 Missing Parameters"]
    ValidateParams -->|Present| CheckType{"type in<br/>Android types?"}
    CheckType -->|Yes| AndroidHandler["view_source.run()<br/>(Android)"]
    CheckType -->|No| iOSHandler["ios_view_source.run()<br/>(iOS)"]
    AndroidHandler --> FindSource["find_java_source_folder()"]
    iOSHandler --> ExtractSource["Extract from IPA"]
    FindSource --> ReadFile["Read file contents"]
    ExtractSource --> ReadFile
    ReadFile --> Response["200 JSON"]
```

The handler performs path traversal validation to prevent directory escape attacks.

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:212-229](), [mobsf/templates/general/apidocs.html:769-807](), [mobsf/StaticAnalyzer/tests.py:351-384]()

---

## Comparison and Suppression APIs

### Compare Apps API

**Endpoint:** `/api/v1/compare`  
**Method:** `POST`  
**Handler:** `api_compare(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:232-249]()

Performs side-by-side comparison of static analysis results between two applications. Useful for detecting changes between app versions or comparing similar apps.

**Request Parameters:**
- `hash1`: MD5 hash of first application
- `hash2`: MD5 hash of second application

**Response (Success - 200):**
Returns comparison results including:
- **Common findings:** Issues present in both apps
- **Unique to app1:** Findings only in first app
- **Unique to app2:** Findings only in second app
- **Diff summary:** Statistical comparison of severity counts
- **Metadata comparison:** Version info, permissions, components

The comparison is performed by `compare_apps()` which queries both scans and performs delta analysis.

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:232-249](), [mobsf/templates/general/apidocs.html:810-843](), [mobsf/StaticAnalyzer/tests.py:385-408]()

---

### Suppression Management APIs

MobSF provides APIs to suppress false positive findings either by rule ID or by specific files. Suppressions are stored in a JSON file and applied during report generation.

#### Suppress by Rule API

**Endpoint:** `/api/v1/suppress_by_rule`  
**Method:** `POST`  
**Handler:** `api_suppress_by_rule_id(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:278-291]()

Suppresses all occurrences of a specific finding rule across all files.

**Request Parameters:**
- `hash`: MD5 checksum
- `rule`: Rule identifier (e.g., `app_is_debuggable`)
- `type`: Finding category (`manifest`, `code`, `binary`)

**Example:**
```json
{
  "hash": "82ab8b2193b3cfb1c737e3a786be363a",
  "rule": "app_is_debuggable",
  "type": "manifest"
}
```

**Response (Success - 200):**
```json
{
  "status": "ok"
}
```

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:278-291](), [mobsf/templates/general/apidocs.html:846-876]()

---

#### Suppress by Files API

**Endpoint:** `/api/v1/suppress_by_files`  
**Method:** `POST`  
**Handler:** `api_suppress_by_files(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:294-307]()

Suppresses a specific finding rule only in particular files. More granular than rule-level suppression.

**Request Parameters:**
- `hash`: MD5 checksum
- `rule`: Rule identifier

After the initial call, the API presents a list of files where the rule triggered, allowing selective suppression.

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:294-307](), [mobsf/templates/general/apidocs.html:879-908]()

---

#### List Suppressions API

**Endpoint:** `/api/v1/list_suppressions`  
**Method:** `POST`  
**Handler:** `api_list_suppressions(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:310-322]()

Lists all active suppressions for a scan.

**Request Parameters:**
- `hash`: MD5 checksum

**Response (Success - 200):**
Returns suppression configuration including rule IDs and affected files.

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:310-322](), [mobsf/templates/general/apidocs.html:911-938]()

---

#### Delete Suppression API

**Endpoint:** `/api/v1/delete_suppression`  
**Method:** `POST`  
**Handler:** `api_delete_suppression(request)` in [mobsf/MobSF/views/api/api_static_analysis.py:325-338]()

Removes a suppression entry, re-enabling the finding in reports.

**Request Parameters:**
- `hash`: MD5 checksum
- `rule`: Rule identifier
- `type`: Finding category
- `kind`: Suppression type (`rule` or `file`)

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:325-338](), [mobsf/templates/general/apidocs.html:941-970](), [mobsf/StaticAnalyzer/tests.py:410-524]()

---

## Error Handling

All API endpoints return standardized error responses with appropriate HTTP status codes:

**Common Error Codes:**

| Code | Meaning | Common Causes |
|------|---------|---------------|
| 401 | Unauthorized | Missing or invalid API key |
| 404 | Not Found | Scan hash not found, report not available |
| 405 | Method Not Allowed | Wrong HTTP method used |
| 422 | Unprocessable Entity | Missing required parameters |
| 500 | Internal Server Error | Analysis failure, database error |

**Error Response Format:**
```json
{
  "error": "Descriptive error message"
}
```

**Example Error Scenarios:**

1. **Invalid Hash:**
```json
{
  "error": "Invalid Checksum"
}
```

2. **File Not Uploaded:**
```json
{
  "error": "The file is not uploaded/available"
}
```

3. **Missing Parameters:**
```json
{
  "error": "Missing Parameters"
}
```

The `make_api_response()` function in [mobsf/MobSF/views/api/api_middleware.py]() standardizes all API responses with proper HTTP status codes and JSON formatting.

**Sources:** [mobsf/MobSF/views/api/api_static_analysis.py:60-99](), [mobsf/templates/general/apidocs.html:148-164]()

---

## Implementation Architecture

### Request Processing Pipeline

**Title: API Request Processing — from URLs to Response**

```mermaid
graph TD
    HTTPRequest["HTTP Request\n/api/v1/*"] --> URLRouter["urls.py\nURL Router"]
    URLRouter --> RestApiAuthMiddleware["RestApiAuthMiddleware\napi_middleware.py"]
    RestApiAuthMiddleware --> ValidateKey{"API Key\nValid?"}
    ValidateKey -->|"No"| Unauthorized["401 Unauthorized"]
    ValidateKey -->|"Yes"| request_method["@request_method()\nHTTP verb check"]
    request_method --> csrf_exempt["@csrf_exempt\nCSRF bypass"]
    csrf_exempt --> APIHandler["api_static_analysis.py\nHandler Function"]
    APIHandler --> ValidateParams{"Required\nParams?"}
    ValidateParams -->|"No"| Error422["422 Missing Parameters"]
    ValidateParams -->|"Yes"| CoreFunction["Core Function\ne.g. static_analyzer(),\npdf(), compare_apps()"]
    CoreFunction --> ProcessResult["Process Result"]
    ProcessResult --> make_api_response["make_api_response()"]
    make_api_response --> JSONResponse["JSON HTTP Response"]
```

**Key Components:**

| Component | Location | Role |
|---|---|---|
| URL Router | [mobsf/MobSF/urls.py:85-102]() | Maps `/api/v1/*` paths to handler functions |
| `RestApiAuthMiddleware` | `mobsf/MobSF/views/api/api_middleware.py` | Validates API key globally for all requests |
| `@request_method()` | `mobsf/MobSF/views/helpers.py` | Enforces correct HTTP verb per endpoint |
| `@csrf_exempt` | Django built-in | Disables CSRF checks for API endpoints |
| `api_static_analysis.py` | [mobsf/MobSF/views/api/api_static_analysis.py]() | Contains all static analysis API handler functions |
| `make_api_response()` | `mobsf/MobSF/views/api/api_middleware.py` | Serializes responses to JSON with correct status codes |

Sources: [mobsf/MobSF/urls.py:85-102](), [mobsf/MobSF/settings.py:206-212](), [mobsf/MobSF/views/api/api_static_analysis.py:1-45]()

---

### Database Models

API endpoints interact with several Django ORM models to store and retrieve analysis results.

**Title: Static Analysis API — Database Model Relationships**

```mermaid
graph TD
    api_upload["api_upload()\n/api/v1/upload"] --> RecentScansDB["RecentScansDB\n- MD5\n- FILE_NAME\n- SCAN_TYPE\n- ANALYZER\n- TIMESTAMP"]
    api_recent_scans["api_recent_scans()\n/api/v1/scans"] --> RecentScansDB
    api_search["api_search()\n/api/v1/search"] --> RecentScansDB
    api_delete_scan["api_delete_scan()\n/api/v1/delete_scan"] --> RecentScansDB

    api_scan["api_scan()\n/api/v1/scan"] --> StaticAnalyzerAndroid["StaticAnalyzerAndroid\n- MANIFEST\n- CODE_ANALYSIS\n- PERMISSIONS"]
    api_scan --> StaticAnalyzerIOS["StaticAnalyzerIOS\n- PLIST_ANALYSIS\n- BINARY_ANALYSIS\n- ENTITLEMENTS"]
    api_scan --> StaticAnalyzerWindows["StaticAnalyzerWindows\n- MANIFEST_XML\n- BINARY_ANALYSIS"]

    api_json_report["api_json_report()\n/api/v1/report_json"] --> StaticAnalyzerAndroid
    api_json_report --> StaticAnalyzerIOS
    api_scorecard["api_scorecard()\n/api/v1/scorecard"] --> StaticAnalyzerAndroid
    api_scorecard --> StaticAnalyzerIOS

    api_tasks["api_tasks()\n/api/v1/tasks"] --> EnqueuedTask["EnqueuedTask\n- task_id\n- status\n- checksum"]
```

**Model Usage in APIs:**

| Model | Used by Endpoints |
|---|---|
| `RecentScansDB` | `/upload`, `/scans`, `/search`, `/delete_scan`, `/scan` |
| `StaticAnalyzerAndroid` | `/scan`, `/report_json`, `/scorecard`, `/download_pdf` |
| `StaticAnalyzerIOS` | `/scan`, `/report_json`, `/scorecard`, `/download_pdf` |
| `StaticAnalyzerWindows` | `/scan`, `/report_json` |
| `EnqueuedTask` | `/tasks` |

Sources: [mobsf/MobSF/views/api/api_static_analysis.py:7-36](), [mobsf/MobSF/views/home.py:42-48]()

---

### Testing

The test suite in [mobsf/StaticAnalyzer/tests.py:175-561]() provides comprehensive coverage of all API endpoints through the `api_test()` function. The tests demonstrate proper API usage patterns and expected responses.

**Test Coverage Includes:**
- Authentication with both header types
- File upload for all supported formats
- Scan execution and result validation
- PDF and JSON report generation
- Search functionality
- Scorecard generation
- Source file viewing
- App comparison
- Suppression management
- Scan deletion

**Example Test Pattern:**
```python
# Upload
resp = http_client.post(
    '/api/v1/upload',
    {'file': file_pointer},
    HTTP_AUTHORIZATION=auth)

# Scan
resp = http_client.post(
    '/api/v1/scan',
    {'hash': uploaded_hash},
    HTTP_AUTHORIZATION=auth)

# Get Report
resp = http_client.post(
    '/api/v1/report_json',
    {'hash': uploaded_hash},
    HTTP_AUTHORIZATION=auth)
```

**Sources:** [mobsf/StaticAnalyzer/tests.py:175-561]()

---

# Page: Dynamic Analysis APIs

# Dynamic Analysis APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)

</details>



## Purpose and Scope

This document describes the REST API endpoints for programmatic control of MobSF's dynamic analysis capabilities. Dynamic analysis APIs enable runtime testing of Android and iOS applications through device/emulator interaction, Frida instrumentation, network traffic capture, and automated security testing.

For static analysis APIs, see [Static Analysis APIs](#4.1). For information about the underlying dynamic analysis engine architecture, see [Dynamic Analysis](#3).

**Sources:** [mobsf/templates/general/apidocs.html:48-101]()

---

## API Architecture Overview

### Authentication

All dynamic analysis APIs require authentication via API key, passed in the HTTP header using one of two methods:

- `Authorization: <api_key>` (standard header)
- `X-Mobsf-Api-Key: <api_key>` (custom header)

The API key is generated during MobSF initialization and can be retrieved from the API documentation page at `/api_docs`.

**Sources:** [mobsf/templates/general/apidocs.html:113-114](), [mobsf/StaticAnalyzer/tests.py:178]()

### Response Format

APIs return JSON responses with standard structure:

```json
{
  "status": "ok" | "failed",
  "message": "<response_data_or_error>"
}
```

HTTP status codes:
- `200`: Success
- `400`: Bad Request / Invalid Parameters
- `401`: Unauthorized (invalid API key)
- `422`: Unprocessable Entity (missing parameters)
- `500`: Internal Server Error

**Sources:** [mobsf/MobSF/views/api/api_middleware.py](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:67-89]()

---

## API Request Flow

Each REST endpoint handler is decorated with `@request_method` and `@csrf_exempt`. Authentication is enforced by `make_api_response()` from `api_middleware.py` before returning any response. Android endpoints are handled in `api_android_dynamic_analysis.py`; iOS endpoints in `api_ios_dynamic_analysis.py`.

**Endpoint-to-Handler Routing**

```mermaid
graph TB
    Client["API Client"]

    subgraph "REST API Layer"
        AndroidAPI["api_android_dynamic_analysis.py"]
        iOSAPI["api_ios_dynamic_analysis.py"]
        Middleware["api_middleware.py<br/>make_api_response()"]
    end

    subgraph "Android View Layer"
        AndroidDynView["android/dynamic_analyzer.py<br/>android_dynamic_analysis()<br/>dynamic_analyzer()"]
        AndroidFridaView["android/tests_frida.py<br/>frida_instrument()"]
        AndroidEnvView["android/environment.py<br/>Environment class"]
    end

    subgraph "iOS View Layer"
        iOSInstView["ios/corellium_instance.py<br/>setup_environment()<br/>run_app() / stop_app()"]
        iOSFridaView["ios/tests_frida.py<br/>ios_instrument()"]
        iOSReportView["ios/report.py<br/>ios_view_report()"]
    end

    subgraph "Corellium Layer"
        CorelliumAPIs["corellium_apis.py<br/>CorelliumAPI<br/>CorelliumInstanceAPI<br/>CorelliumAgentAPI"]
        SSHLayer["corellium_ssh.py<br/>ssh_execute_cmd()<br/>ssh_file_upload/download()"]
    end

    CorelliumCloud["https://app.corellium.com/api/v1"]

    Client -->|"POST /api/v1/android/*"| AndroidAPI
    Client -->|"POST /api/v1/frida/instrument"| AndroidAPI
    Client -->|"POST /api/v1/ios/*"| iOSAPI
    Client -->|"POST /api/v1/frida/ios_instrument"| iOSAPI

    AndroidAPI --> Middleware
    iOSAPI --> Middleware

    AndroidAPI --> AndroidDynView
    AndroidAPI --> AndroidFridaView
    AndroidDynView --> AndroidEnvView

    iOSAPI --> iOSInstView
    iOSAPI --> iOSFridaView
    iOSAPI --> iOSReportView

    iOSInstView --> CorelliumAPIs
    iOSInstView --> SSHLayer
    CorelliumAPIs -->|"HTTPS REST"| CorelliumCloud
```

Sources: [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-404](), [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-644](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:1-60]()

---

## Android Dynamic Analysis APIs

### Environment Setup

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/dynamic/get_apps` | POST | List apps available for dynamic analysis | `hash` (scan MD5) |
| `/api/v1/android/mobsfy` | POST | Configure device for MobSF testing | - |
| `/api/v1/android/root_ca` | POST | Install/remove MobSF CA certificate | `action`: `install` or `remove` |
| `/api/v1/android/global_proxy` | POST | Configure global HTTP(S) proxy | `action`: `set` or `unset` |

### Analysis Control

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/dynamic/start_analysis` | POST | Begin dynamic analysis session | `hash`, `package` |
| `/api/v1/dynamic/stop_analysis` | POST | End analysis and generate report | `hash` |
| `/api/v1/android/start_activity` | POST | Launch specific activity | `package`, `activity` |

### Instrumentation APIs

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/frida/instrument` | POST | Inject Frida hooks | `hash`, `default_hooks`, `auxiliary_hooks`, `frida_code` |
| `/api/v1/frida/api_monitor` | POST | Enable API call monitoring | `hash` |
| `/api/v1/frida/logs` | POST | Retrieve Frida hook logs | `hash` |
| `/api/v1/frida/list_scripts` | POST | List available Frida scripts | - |
| `/api/v1/frida/get_script` | POST | Download Frida script content | `script` |
| `/api/v1/frida/get_dependencies` | POST | Extract app dependencies via Frida | `hash` |

### Device Interaction

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/android/logcat` | POST | Stream Android system logs | - |
| `/api/v1/android/adb_command` | POST | Execute arbitrary ADB commands | `cmd` |
| `/api/v1/android/activity` | POST | Test exported activities | `hash`, `test_type` |
| `/api/v1/android/tls_tests` | POST | Perform TLS/SSL security tests | `hash` |

### Reporting

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/dynamic/report_json` | POST | Generate JSON report | `hash` |
| `/api/v1/dynamic/view_source` | POST | View source from dynamic analysis | `hash`, `file`, `type` |

**Sources:** [mobsf/templates/general/apidocs.html:48-70]()

---

## Android API Implementation

**Android API Handler to View Layer**

```mermaid
graph LR
    subgraph "API Layer"
        AAPI["api_android_dynamic_analysis.py<br/>REST endpoint handlers"]
    end

    subgraph "View Layer"
        DynAnalyzer["android/dynamic_analyzer.py<br/>android_dynamic_analysis()<br/>dynamic_analyzer()"]
        FridaView["android/tests_frida.py<br/>frida_instrument()<br/>api_monitor()"]
        Operations["android/operations.py<br/>start_activity()<br/>collect_logs()"]
    end

    subgraph "Tool / Environment Layer"
        Env["android/environment.py<br/>Environment<br/>connect_n_mount()<br/>mobsfy()"]
        ADB["tools/adb_tools.py<br/>ADB command wrapper"]
        FridaServer["tools/frida_server.py<br/>Frida server management"]
    end

    subgraph "Device"
        Device["Android Device / Emulator<br/>ADB Interface"]
        FridaD["frida-server<br/>(running on device)"]
    end

    AAPI --> DynAnalyzer
    AAPI --> FridaView
    AAPI --> Operations

    DynAnalyzer --> Env
    Operations --> ADB
    FridaView --> FridaServer

    Env --> ADB
    ADB --> Device
    FridaServer --> FridaD
    FridaD --> Device
```

Sources: [mobsf/DynamicAnalyzer/views/android/](), [mobsf/DynamicAnalyzer/tools/]()

---

## iOS Dynamic Analysis APIs

iOS dynamic analysis requires Corellium cloud service or jailbroken physical devices. MobSF provides comprehensive APIs for VM lifecycle management and runtime testing.

### Corellium VM Management

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/ios/corellium_supported_models` | POST | List available iOS device models | - |
| `/api/v1/ios/corellium_ios_versions` | POST | Get iOS versions for a model | `model` |
| `/api/v1/ios/corellium_create_ios_instance` | POST | Create new iOS VM | `project_id`, `name`, `flavor`, `version` |
| `/api/v1/ios/corellium_start_instance` | POST | Boot iOS VM | `instance_id` |
| `/api/v1/ios/corellium_stop_instance` | POST | Shutdown iOS VM | `instance_id` |
| `/api/v1/ios/corellium_unpause_instance` | POST | Resume paused VM | `instance_id` |
| `/api/v1/ios/corellium_reboot_instance` | POST | Reboot iOS VM | `instance_id` |
| `/api/v1/ios/corellium_destroy_instance` | POST | Delete iOS VM | `instance_id` |
| `/api/v1/ios/corellium_list_apps` | POST | List installed apps in VM | `instance_id` |

**Sources:** [mobsf/templates/general/apidocs.html:72-101](), [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:48-161]()

### Environment Setup

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/ios/setup_environment` | POST | Upload IPA and install to VM | `instance_id`, `hash` |
| `/api/v1/ios/dynamic_analysis` | POST | Entry point for dynamic analysis | `hash`, `instance_id` |
| `/api/v1/ios/dynamic_analyzer` | POST | Main analysis orchestrator | `instance_id`, `bundle_id` |

### App Control

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/ios/run_app` | POST | Launch application | `instance_id`, `bundle_id` |
| `/api/v1/ios/stop_app` | POST | Terminate application | `instance_id`, `bundle_id` |
| `/api/v1/ios/remove_app` | POST | Uninstall application | `instance_id`, `bundle_id` |

### Instrumentation

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/frida/ios_instrument` | POST | Inject Frida hooks (iOS) | `instance_id`, `bundle_id`, `hash`, `default_hooks`, `dump_hooks`, `auxiliary_hooks`, `frida_code` |

### Device Interaction

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/ios/take_screenshot` | POST | Capture VM screen | `instance_id`, `save`, `checksum` |
| `/api/v1/ios/get_app_container_path` | POST | Get app sandbox path | `bundle_id` |
| `/api/v1/ios/instance_input` | POST | Send touch/swipe/text events | `instance_id`, `event`, `x`, `y` |
| `/api/v1/ios/ssh_execute` | POST | Run SSH commands in VM | `instance_id`, `cmd` |
| `/api/v1/ios/system_logs` | POST | Retrieve console logs | `instance_id` |

### Network Analysis

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/ios/network_capture` | POST | Enable/disable traffic capture | `instance_id`, `state`: `on` or `off` |
| `/api/v1/ios/live_pcap_download` | POST | Download PCAP file | `instance_id` |

### File Operations

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/ios/file_upload` | POST | Upload file to VM | `instance_id`, `file` |
| `/api/v1/ios/file_download` | POST | Download file from VM | `instance_id`, `file` |
| `/api/v1/ios/download_app_data` | POST | Extract app data directory | `instance_id`, `bundle_id` |

### Reporting

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/v1/dynamic/ios_report_json` | POST | Generate analysis report | `instance_id`, `bundle_id` |

**Sources:** [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-404](), [mobsf/templates/general/apidocs.html:72-101]()

---

## iOS API Implementation Architecture

Each function in `api_ios_dynamic_analysis.py` delegates directly to the corresponding view function. The mapping below shows how REST API handlers resolve to view layer functions and ultimately to Corellium API calls.

**iOS API Layer to View Layer to Corellium**

```mermaid
graph TB
    subgraph "api_ios_dynamic_analysis.py"
        apiDynAnalysis["api_ios_dynamic_analysis()"]
        apiDynAnalyzer["api_ios_dynamic_analyzer()"]
        apiCorelliumOps["api_corellium_start_instance()<br/>api_corellium_stop_instance()<br/>api_corellium_reboot_instance()<br/>api_corellium_destroy_instance()"]
        apiAppOps["api_setup_environment()<br/>api_run_app()<br/>api_stop_app()<br/>api_remove_app()"]
        apiDeviceOps["api_ssh_execute()<br/>api_instance_input()<br/>api_network_capture()<br/>api_take_screenshot()"]
        apiFrida["api_ios_instrument()"]
        apiReport["api_ios_view_report()"]
    end

    subgraph "ios/dynamic_analyzer.py"
        dynAnalysis["dynamic_analysis()"]
        dynAnalyzer["dynamic_analyzer()"]
    end

    subgraph "ios/corellium_instance.py"
        instOps["start_instance()<br/>stop_instance()<br/>reboot_instance()<br/>destroy_instance()"]
        envOps["setup_environment()<br/>run_app()<br/>stop_app()<br/>remove_app()"]
        devOps["ssh_execute()<br/>touch()<br/>network_capture()<br/>take_screenshot()"]
    end

    subgraph "ios/tests_frida.py"
        fridaInst["ios_instrument()"]
    end

    subgraph "ios/report.py"
        reportView["ios_view_report()"]
    end

    subgraph "corellium_apis.py"
        CorelliumAPI["CorelliumAPI<br/>CorelliumInstanceAPI<br/>CorelliumAgentAPI"]
    end

    subgraph "corellium_ssh.py"
        SSHLayer["ssh_execute_cmd()<br/>ssh_file_upload()<br/>ssh_file_download()<br/>ssh_jump_host()"]
    end

    apiDynAnalysis --> dynAnalysis
    apiDynAnalyzer --> dynAnalyzer
    apiCorelliumOps --> instOps
    apiAppOps --> envOps
    apiDeviceOps --> devOps
    apiFrida --> fridaInst
    apiReport --> reportView

    instOps --> CorelliumAPI
    envOps --> CorelliumAPI
    devOps --> SSHLayer
    devOps --> CorelliumAPI

    CorelliumAPI -->|"HTTPS REST"| CorelliumCloud["https://app.corellium.com/api/v1"]
    SSHLayer -->|"SSH tunnel"| iOSVM["iOS VM SSH port 22"]
```

Sources: [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-404](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:64-460](), [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-644]()

---

## Corellium API Integration

### Class Hierarchy

```mermaid
classDiagram
    class CorelliumInit {
        +String api
        +String api_key
        +Dict headers
        +Dict proxies
        +Bool verify
        +__init__()
    }
    
    class CorelliumAPI {
        +String project_id
        +api_ready()
        +api_auth()
        +get_projects()
        +get_authorized_keys()
        +add_authorized_key(key)
        +delete_authorized_key(key_id)
        +get_instances()
        +create_ios_instance(name, flavor, version)
    }
    
    class CorelliumInstanceAPI {
        +String instance_id
        +start_instance()
        +stop_instance()
        +unpause_instance()
        +reboot_instance()
        +remove_instance()
        +poll_instance()
        +screenshot()
        +start_network_capture()
        +stop_network_capture()
        +download_network_capture()
        +console_log()
        +get_ssh_connection_string()
        +device_input(event, x, y, max_x, max_y)
    }
    
    class CorelliumAgentAPI {
        +String instance_id
        +agent_ready()
        +unlock_device()
        +upload_ipa(ipa_file)
        +install_ipa()
        +run_app(bundle_id)
        +stop_app(bundle_id)
        +remove_app(bundle_id)
        +list_apps()
        +get_icons(bundleids)
    }
    
    class CorelliumModelsAPI {
        +get_models()
        +get_supported_os(model)
    }
    
    CorelliumInit <|-- CorelliumAPI
    CorelliumInit <|-- CorelliumInstanceAPI
    CorelliumInit <|-- CorelliumAgentAPI
    CorelliumInit <|-- CorelliumModelsAPI
```

**Configuration:**

The Corellium API domain and key are read from Django settings at module load time:
- `CORELLIUM_API_DOMAIN` — defaults to `'https://app.corellium.com'` if not set
- `CORELLIUM_API_KEY` — must be set for API authentication

See [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:21-31]() for the settings resolution logic.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-50]()

### API Request Pattern

All Corellium API classes follow this pattern:

1. Initialize with required IDs (`project_id` or `instance_id`) via `__init__`
2. Make a REST request to the Corellium endpoint using `requests`
3. Handle success HTTP codes `(200, 204)` defined as `SUCCESS_RESP`, or error codes `(400, 403, 404, 409)` defined as `ERROR_RESP`
4. Return the string constant `OK` (`'ok'`) on success, or the error message string on failure, or `False` on unexpected failure

The `CorelliumInit` base class sets up `self.api`, `self.api_key`, `self.headers`, `self.proxies`, and `self.verify` for all subclasses. Upstream proxy configuration is applied via `upstream_proxy()` from `mobsf.MobSF.utils`.

See `start_instance()`, `stop_instance()`, and similar methods for the concrete pattern: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:231-302]()

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-50](), [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:231-302]()

---

## Frida Instrumentation APIs

### Instrumentation Flow

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant API as "REST API<br/>/api/v1/frida/*"
    participant Frida as "tests_frida.py<br/>frida_instrument()"
    participant Scripts as "DynamicAnalyzer/tools/<br/>frida_scripts/"
    participant Server as "frida-server<br/>(on device)"
    participant App as "Target App"
    
    Client->>API: POST /api/v1/frida/instrument
    Note over Client,API: Parameters: hash, default_hooks,<br/>auxiliary_hooks, frida_code
    
    API->>Frida: frida_instrument(request)
    
    Frida->>Scripts: Load default scripts
    Note over Scripts: api_monitor.js<br/>ssl_pinning_bypass.js<br/>root_bypass.js
    
    Frida->>Scripts: Load auxiliary scripts
    Note over Scripts: dump_class_methods.js<br/>dump_classes.js<br/>string_capture.js
    
    Frida->>Frida: Compile custom frida_code
    
    Frida->>Server: session.create(app)
    Server->>App: Attach to process
    
    Frida->>Server: script.load()
    Server->>App: Inject hooks
    
    App-->>Server: Runtime data
    Server-->>Frida: Hook results
    Frida-->>API: Log to mobsf_frida_out.txt
    API-->>Client: {"status": "ok"}
```

**Sources:** [mobsf/DynamicAnalyzer/views/android/tests_frida.py](), [mobsf/DynamicAnalyzer/views/ios/tests_frida.py]()

### Available Hook Collections

| Hook Type | Parameter | Purpose | Scripts |
|-----------|-----------|---------|---------|
| Default Hooks | `default_hooks` | API monitoring, SSL bypass, root detection | `api_monitor.js`, `ssl_pinning_bypass.js`, `root_bypass.js` (Android), `jailbreak_bypass.js` (iOS) |
| Auxiliary Hooks | `auxiliary_hooks` | Class/method enumeration, string capture | `dump_classes.js`, `dump_class_methods.js`, `string_capture.js`, `dump_methods.js` |
| Dump Hooks | `dump_hooks` | Memory dumping, data extraction | `dump_app_storage.js` (iOS) |
| Custom Code | `frida_code` | User-provided JavaScript | Direct injection |

**Example Payload:**

```json
{
  "hash": "82ab8b2193b3cfb1c737e3a786be363a",
  "default_hooks": ["api_monitor", "ssl_pinning_bypass"],
  "auxiliary_hooks": ["string_capture"],
  "dump_hooks": [],
  "frida_code": "console.log('Custom hook loaded');"
}
```

**Sources:** [mobsf/DynamicAnalyzer/tools/frida_scripts/](), [mobsf/templates/general/apidocs.html:61-66]()

---

## API Usage Examples

### Example 1: Android Dynamic Analysis Workflow

```python
import requests

API_KEY = 'your_api_key_here'
BASE_URL = 'http://localhost:8000'
HEADERS = {'Authorization': API_KEY}

# 1. Get apps available for analysis
response = requests.post(
    f'{BASE_URL}/api/v1/dynamic/get_apps',
    headers=HEADERS
)
apps = response.json()

# 2. Start dynamic analysis
hash_value = '82ab8b2193b3cfb1c737e3a786be363a'
response = requests.post(
    f'{BASE_URL}/api/v1/dynamic/start_analysis',
    data={'hash': hash_value},
    headers=HEADERS
)

# 3. Inject Frida instrumentation
response = requests.post(
    f'{BASE_URL}/api/v1/frida/instrument',
    data={
        'hash': hash_value,
        'default_hooks': 'api_monitor,ssl_pinning_bypass',
        'auxiliary_hooks': 'string_capture',
        'frida_code': ''
    },
    headers=HEADERS
)

# 4. Retrieve Frida logs
response = requests.post(
    f'{BASE_URL}/api/v1/frida/logs',
    data={'hash': hash_value},
    headers=HEADERS
)
logs = response.json()

# 5. Stop analysis and generate report
response = requests.post(
    f'{BASE_URL}/api/v1/dynamic/stop_analysis',
    data={'hash': hash_value},
    headers=HEADERS
)

# 6. Download JSON report
response = requests.post(
    f'{BASE_URL}/api/v1/dynamic/report_json',
    data={'hash': hash_value},
    headers=HEADERS
)
report = response.json()
```

**Sources:** [mobsf/StaticAnalyzer/tests.py:175-560]()

### Example 2: iOS Corellium VM Lifecycle

```python
import requests

API_KEY = 'your_api_key_here'
BASE_URL = 'http://localhost:8000'
HEADERS = {'Authorization': API_KEY}

# 1. Get supported models
response = requests.post(
    f'{BASE_URL}/api/v1/ios/corellium_supported_models',
    headers=HEADERS
)
models = response.json()['message']

# 2. Get iOS versions for iPhone 12
response = requests.post(
    f'{BASE_URL}/api/v1/ios/corellium_ios_versions',
    data={'model': 'iphone12'},
    headers=HEADERS
)
versions = response.json()['message']

# 3. Create iOS VM
response = requests.post(
    f'{BASE_URL}/api/v1/ios/corellium_create_ios_instance',
    data={
        'name': 'MobSF Test Device',
        'project_id': 'your_project_id',
        'flavor': 'iphone12',
        'version': '15.0'
    },
    headers=HEADERS
)
instance_id = response.json()['message'].split(': ')[1]

# 4. Start instance
response = requests.post(
    f'{BASE_URL}/api/v1/ios/corellium_start_instance',
    data={'instance_id': instance_id},
    headers=HEADERS
)

# Wait for boot...

# 5. List installed apps
response = requests.post(
    f'{BASE_URL}/api/v1/ios/corellium_list_apps',
    data={'instance_id': instance_id},
    headers=HEADERS
)
apps = response.json()['message']

# 6. Setup environment (upload and install IPA)
hash_value = '57bb5be0ea44a755ada4a93885c3825e'
response = requests.post(
    f'{BASE_URL}/api/v1/ios/setup_environment',
    data={
        'instance_id': instance_id,
        'hash': hash_value
    },
    headers=HEADERS
)

# 7. Run app
bundle_id = 'com.example.app'
response = requests.post(
    f'{BASE_URL}/api/v1/ios/run_app',
    data={
        'instance_id': instance_id,
        'bundle_id': bundle_id
    },
    headers=HEADERS
)

# 8. Enable network capture
response = requests.post(
    f'{BASE_URL}/api/v1/ios/network_capture',
    data={
        'instance_id': instance_id,
        'state': 'on'
    },
    headers=HEADERS
)

# 9. Take screenshot
response = requests.post(
    f'{BASE_URL}/api/v1/ios/take_screenshot',
    data={
        'instance_id': instance_id,
        'save': '1',
        'checksum': hash_value
    },
    headers=HEADERS
)

# 10. Download PCAP
response = requests.post(
    f'{BASE_URL}/api/v1/ios/live_pcap_download',
    data={'instance_id': instance_id},
    headers=HEADERS
)
# response.content contains PCAP file

# 11. Generate report
response = requests.post(
    f'{BASE_URL}/api/v1/dynamic/ios_report_json',
    data={
        'instance_id': instance_id,
        'bundle_id': bundle_id
    },
    headers=HEADERS
)
report = response.json()

# 12. Cleanup - destroy instance
response = requests.post(
    f'{BASE_URL}/api/v1/ios/corellium_destroy_instance',
    data={'instance_id': instance_id},
    headers=HEADERS
)
```

**Sources:** [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html:238-411](), [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-404]()

---

## Error Handling

### Common Error Responses

**Missing Parameters:**
```json
{
  "error": "Missing Parameters"
}
```
HTTP Status: `422 Unprocessable Entity`

**Invalid Hash:**
```json
{
  "error": "Invalid scan hash"
}
```
HTTP Status: `400 Bad Request`

**Unauthorized:**
```json
{
  "error": "You are unauthorized to make this request."
}
```
HTTP Status: `401 Unauthorized`

**Corellium API Errors:**
```json
{
  "status": "failed",
  "message": "Agent is not ready with <instance_id>, please wait."
}
```
HTTP Status: `200` (status field indicates failure)

**Sources:** [mobsf/MobSF/views/api/api_middleware.py](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:410-459]()

---

## Database Models

Dynamic analysis results are stored in the following models:

| Model | File | Purpose |
|-------|------|---------|
| `DynamicAnalyzerAndroid` | `mobsf/DynamicAnalyzer/models.py` | Android dynamic analysis results |
| `DynamicAnalyzerIOS` | `mobsf/DynamicAnalyzer/models.py` | iOS dynamic analysis results |
| `RecentScansDB` | `mobsf/StaticAnalyzer/models.py` | Scan metadata and status |

**Key Fields:**

- `MD5`: Scan identifier (primary key)
- `PACKAGE_NAME` / `BUNDLE_ID`: App identifier
- `NETWORK_TRAFFIC`: Captured network data
- `FRIDA_LOGS`: Instrumentation output
- `SCREENSHOTS`: Base64-encoded images
- `EXPORTED_ACTIVITIES`: Activity testing results

**Sources:** [mobsf/DynamicAnalyzer/models.py](), [mobsf/StaticAnalyzer/models.py]()

---

## Network Traffic Analysis

### Traffic Capture Flow

```mermaid
graph LR
    App["Target App"]
    Proxy["HTTP Proxy<br/>mitmproxy/httptools<br/>port 1337"]
    Capture["Traffic Capture<br/>Network module"]
    DB["Database<br/>NETWORK_TRAFFIC field"]
    PCAP["PCAP File<br/>Corellium only"]
    
    App -->|"HTTP/HTTPS traffic"| Proxy
    Proxy --> Capture
    
    Capture -->|"Android"| DB
    
    App -->|"iOS VM"| PCAP
    PCAP --> DB
    
    DB --> Report["JSON Report<br/>domains, urls"]
```

**Android Traffic Interception:**
- MobSF proxy listens on `0.0.0.0:1337`
- CA certificate installed via `/api/v1/android/root_ca`
- Global proxy configured via `/api/v1/android/global_proxy`
- Traffic logged to database

**iOS Traffic Capture:**
- Corellium built-in network monitoring via `/api/v1/ios/network_capture`
- PCAP download via `/api/v1/ios/live_pcap_download`
- SSL/TLS decryption in VM

**Sources:** [mobsf/DynamicAnalyzer/tools/webproxy.py](), [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:337-380]()

---

## SSH Command Execution (iOS)

The `/api/v1/ios/ssh_execute` endpoint enables arbitrary shell command execution inside Corellium VMs. The API handler is `api_ssh_execute()` in [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:279-290](), which delegates to `corellium_instance.ssh_execute()`.

**Required parameters:** `instance_id`, `cmd`

**SSH Connection Pattern:**

1. Retrieve the SSH connection string via `CorelliumInstanceAPI.get_ssh_connection_string()`, which calls `GET /instances/{instance_id}/quickConnectCommand`
2. Parse host, port, and user from the connection string
3. Establish an SSH session via `ssh_jump_host()` in `corellium_ssh.py` (supports optional Corellium jump host)
4. Execute `cmd` via `ssh_execute_cmd()`
5. Return stdout/stderr as the response `message`

The underlying SSH helpers (`ssh_execute_cmd`, `ssh_file_upload`, `ssh_file_download`, `ssh_jump_host`) are implemented using `paramiko`.

Sources: [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:279-290](), [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:396-408](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:36-56]()

---

## File Transfer APIs

### iOS File Upload/Download

**Upload:**
```python
# Upload file to iOS VM
response = requests.post(
    f'{BASE_URL}/api/v1/ios/file_upload',
    files={'file': open('test.txt', 'rb')},
    data={
        'instance_id': instance_id,
        'path': '/tmp/test.txt'
    },
    headers=HEADERS
)
```

**Download:**
```python
# Download file from iOS VM
response = requests.post(
    f'{BASE_URL}/api/v1/ios/file_download',
    data={
        'instance_id': instance_id,
        'file': '/tmp/test.txt'
    },
    headers=HEADERS
)
# response.content contains file data
```

**App Data Extraction:**
```python
# Extract entire app data directory
response = requests.post(
    f'{BASE_URL}/api/v1/ios/download_app_data',
    data={
        'instance_id': instance_id,
        'bundle_id': 'com.example.app'
    },
    headers=HEADERS
)
# Downloads compressed archive of app container
```

**Sources:** [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:710-889](), [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:336-363]()

---

## Testing

API integration tests are located in [mobsf/StaticAnalyzer/tests.py:175-560]() and executed via:

```bash
python manage.py test mobsf.StaticAnalyzer.tests.StaticAnalyzerAndAPI.test_rest_api
```

The test suite validates:
- Authentication mechanisms (both header types)
- Upload and scan operations
- PDF/JSON report generation
- Search functionality
- Suppression APIs
- Scan deletion

**Sources:** [mobsf/StaticAnalyzer/tests.py:175-560]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [.github/workflows/auto-comment.yml](.github/workflows/auto-comment.yml)
- [.github/workflows/mobsf-test.yml](.github/workflows/mobsf-test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [mobsf/signatures/exodus_trackers](mobsf/signatures/exodus_trackers)
- [mobsf/signatures/maltrail-malware-domains.txt](mobsf/signatures/maltrail-malware-domains.txt)
- [setup.bat](setup.bat)
- [setup.sh](setup.sh)
- [tox.ini](tox.ini)

</details>



This page is the entry point for contributors to MobSF. It covers the development environment setup, project layout, code quality standards, and the overall contribution workflow. Detailed sub-topics are covered in the following child pages:

| Page | Title | Contents |
|------|-------|----------|
| 5.1 | Contributing | Bug reporting, feature requests, PR process, Slack channel |
| 5.2 | CI/CD Pipeline | GitHub Actions workflows, Docker builds, PyPI publishing |
| 5.3 | Testing | Tox environments, end-to-end test suites, running tests locally |
| 5.4 | Tool Management | JADX, Frida server, upstream proxy, hash verification, `clean.sh` |

## Development Environment Overview

MobSF follows a standardized development workflow using Poetry for dependency management, Tox for testing automation, and GitHub Actions for continuous integration. The project supports Python 3.12 and 3.13 across Ubuntu, macOS, and Windows platforms.

### Development Workflow Architecture

```mermaid
flowchart TB
    Fork["Fork Repository<br/>github.com/MobSF/Mobile-Security-Framework-MobSF"]
    Clone["Clone Fork<br/>git clone"]
    Setup["Setup Environment<br/>poetry install"]
    
    subgraph "Local Development"
        Branch["Create Feature Branch<br/>git checkout -b feature/name"]
        Code["Write Code"]
        Lint["Run Linting<br/>tox -e lint"]
        Test["Run Tests<br/>tox -e test"]
        Commit["Commit Changes<br/>git commit"]
    end
    
    subgraph "Quality Gates"
        AutoPEP8["autopep8<br/>Auto-formatting"]
        Flake8["flake8<br/>Style Checking"]
        Codespell["codespell<br/>Spell Checking"]
        UnitTests["Unit Tests<br/>manage.py test mobsf"]
    end
    
    subgraph "CI/CD Pipeline"
        Push["Push to Fork<br/>git push origin"]
        PR["Open Pull Request"]
        GHActions["GitHub Actions<br/>mobsf-test.yml"]
        MultiOS["Multi-OS Testing<br/>Ubuntu/macOS/Windows"]
        MultiPy["Multi-Python Testing<br/>3.12/3.13"]
        Review["Code Review"]
    end
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Branch
    Branch --> Code
    Code --> Lint
    Lint --> AutoPEP8
    AutoPEP8 --> Flake8
    Flake8 --> Codespell
    Codespell --> Test
    Test --> UnitTests
    UnitTests --> Commit
    Commit --> Code
    Commit --> Push
    Push --> PR
    PR --> GHActions
    GHActions --> MultiOS
    GHActions --> MultiPy
    MultiOS --> Review
    MultiPy --> Review
    
    style Lint fill:#f9f9f9
    style Test fill:#f9f9f9
    style GHActions fill:#f9f9f9
```

**Sources:** [.github/CONTRIBUTING.md:98-131](), [.github/workflows/mobsf-test.yml:1-87]()

### Directory Structure and Ignored Files

The development environment excludes specific directories and files from version control and Docker builds:

| Pattern Type | Files/Directories | Purpose |
|-------------|-------------------|---------|
| Python Build | `__pycache__/`, `*.pyc`, `*.egg-info/`, `build/`, `dist/` | Compiled Python and build artifacts |
| Virtual Environments | `.venv/`, `venv/`, `env/` | Python virtual environment directories |
| IDE | `.vscode/`, `.idea/`, `.DS_Store` | Editor-specific configuration |
| Testing | `.tox/`, `.coverage`, `htmlcov/` | Test framework and coverage artifacts |
| MobSF Runtime | `mobsf/uploads/`, `mobsf/downloads/`, `mobsf/debug.log`, `mobsf/db.sqlite3` | Runtime data and logs |
| Migration Files | `mobsf/StaticAnalyzer/migrations/` | Django migration files |
| Secrets | `mobsf/secret`, `mobsf/MobSF/windows_vm_priv_key.asc` | Sensitive configuration files |

**Sources:** [.gitignore:1-82](), [.dockerignore:1-29]()

## Code Quality Standards

MobSF enforces strict code quality standards through automated linting and formatting tools configured in `tox.ini`.

### Linting Configuration

```mermaid
flowchart LR
    subgraph "Tox Lint Environment"
        ToxLint["tox -e lint"]
    end
    
    subgraph "Formatting Stage"
        AutoPEP8["autopep8<br/>--recursive --in-place"]
    end
    
    subgraph "Style Checking Stage"
        Flake8["flake8<br/>Max Complexity: 42<br/>Max Line Length: 88"]
        
        subgraph "Flake8 Plugins"
            BrokenLine["flake8-broken-line"]
            Bugbear["flake8-bugbear"]
            Builtins["flake8-builtins"]
            Commas["flake8-commas"]
            Comprehensions["flake8-comprehensions"]
            Docstrings["flake8-docstrings"]
            ImportOrder["flake8-import-order"]
            Quotes["flake8-quotes"]
            Naming["pep8-naming"]
            Radon["radon<br/>Max CC: 10"]
        end
    end
    
    subgraph "Spell Checking Stage"
        Codespell["codespell<br/>Ignore Words List<br/>Skip Directories"]
    end
    
    ToxLint --> AutoPEP8
    AutoPEP8 --> Flake8
    Flake8 --> BrokenLine
    Flake8 --> Bugbear
    Flake8 --> Builtins
    Flake8 --> Commas
    Flake8 --> Comprehensions
    Flake8 --> Docstrings
    Flake8 --> ImportOrder
    Flake8 --> Quotes
    Flake8 --> Naming
    Flake8 --> Radon
    Flake8 --> Codespell
```

**Sources:** [tox.ini:17-43]()

### Flake8 Configuration Details

The flake8 configuration enforces PEP 8 compliance with specific exceptions:

**Excluded Directories:**
- `.tox`, `.git`, `__pycache__`
- `mobsf/uploads`, `mobsf/downloads`, `mobsf/static`, `mobsf/templates`
- `venv`, `.venv`, `build`
- `mobsf/DynamicAnalyzer/tools/adb/`
- `mobsf/StaticAnalyzer/migrations/`

**Ignored Error Codes:**
| Code | Description | Rationale |
|------|-------------|-----------|
| D100-D105, D107 | Missing docstrings | Technical documentation in separate wiki |
| D401 | First line should be imperative | Style preference |
| W503 | Line break before binary operator | Conflicts with PEP 8 update |
| Q003 | String quote consistency | Allow single quotes |
| SF01 | Self import check | Allow private member access |
| I100 | Import order | Use Python sort imports |
| R701 | Function complexity | To be addressed incrementally |
| C901 | Function complexity | Maximum set to 42 |
| N400 | ASCII art compatibility | Allow invalid escape sequences |
| W605 | Invalid escape sequences | For ASCII art support |

**Complexity Thresholds:**
- `max-complexity = 42` - Maximum cyclomatic complexity per function
- `radon_max_cc = 10` - Radon complexity threshold
- `max-line-length = 88` - Maximum characters per line (Black-compatible)

**Sources:** [tox.ini:62-104]()

### Codespell Configuration

Spell checking ignores specific technical terms and file patterns:

**Ignored Words:**
`doubleclick`, `dout`, `ne`, `upto`, `lief`, `afile`

**Skipped Paths:**
- `./mobsf/StaticAnalyzer/tools/*` - External tools
- `./mobsf/signatures/*` - Signature databases (e.g., [mobsf/signatures/maltrail-malware-domains.txt:1-14761915]())
- `./mobsf/StaticAnalyzer/views/android/rules/*` - SAST rule definitions
- `.*.map`, `*.js`, `*.svg` - Generated and frontend files
- `./build/*`, `./.tox/*`, `./venv/*`, `./.git/*` - Build and environment directories
- `./poetry.lock` - Dependency lock file

**Sources:** [tox.ini:41-42]()

## Testing Framework

MobSF uses Tox to manage test environments across multiple Python versions, with Django's test framework for unit and integration tests.

### Test Environment Architecture

```mermaid
flowchart TB
    subgraph "Tox Test Environments"
        ToxIni["tox.ini<br/>envlist: py312, py313"]
    end
    
    subgraph "Test Environment Setup"
        GitSubmodules["git submodule update<br/>--init --recursive"]
        PoetryInstall["poetry install<br/>--no-root --only main"]
    end
    
    subgraph "Test Execution"
        DjangoTest["poetry run python manage.py<br/>test mobsf"]
        
        subgraph "Test Modules"
            StaticTests["StaticAnalyzer/tests.py<br/>Android/iOS/Windows Tests"]
            APITests["REST API Tests<br/>Upload/Scan/Report"]
            DynamicTests["DynamicAnalyzer Tests<br/>Instrumentation/Proxy"]
        end
    end
    
    subgraph "Test Artifacts"
        Coverage["Coverage Reports<br/>.coverage"]
        TestDB["Test Database<br/>test_db.sqlite3"]
        Logs["Test Logs<br/>debug.log"]
    end
    
    ToxIni --> GitSubmodules
    GitSubmodules --> PoetryInstall
    PoetryInstall --> DjangoTest
    DjangoTest --> StaticTests
    DjangoTest --> APITests
    DjangoTest --> DynamicTests
    StaticTests --> Coverage
    APITests --> Coverage
    DynamicTests --> Coverage
    DjangoTest --> TestDB
    DjangoTest --> Logs
```

**Sources:** [tox.ini:1-15](), [.github/workflows/mobsf-test.yml:75-79]()

### Test Execution Commands

| Command | Purpose | Python Versions |
|---------|---------|----------------|
| `tox -e test` | Run full test suite | py312, py313 |
| `tox -e lint` | Run linting checks | N/A |
| `tox -e clean` | Clean build artifacts | N/A |
| `poetry run python manage.py test mobsf` | Run tests directly | Current Python |
| `poetry run python manage.py test mobsf.StaticAnalyzer` | Run static analysis tests only | Current Python |

**Sources:** [tox.ini:6-15]()

## CI/CD Pipeline

The continuous integration pipeline executes on GitHub Actions across multiple platforms and Python versions.

### GitHub Actions Workflow Structure

```mermaid
flowchart TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PullRequest["Pull Request to master"]
    end
    
    subgraph "Build Matrix"
        Matrix["Strategy Matrix<br/>fail-fast: false"]
        
        subgraph "Operating Systems"
            Ubuntu["ubuntu-22.04"]
            MacOS["macos-latest"]
            Windows["windows-latest"]
        end
        
        subgraph "Python Versions"
            Py312["Python 3.12"]
            Py313["Python 3.13"]
        end
    end
    
    subgraph "Setup Steps"
        Checkout["actions/checkout@v3"]
        SetupPython["actions/setup-python@v3"]
        SetupTools["pip install pip poetry==1.8.4<br/>setuptools tox"]
    end
    
    subgraph "Platform-Specific Dependencies"
        UbuntuDeps["Ubuntu:<br/>wkhtmltopdf 0.12.6.1-2"]
        MacDeps["macOS:<br/>wkhtmltopdf 0.12.6-2"]
        WinDeps["Windows:<br/>choco install wkhtmltopdf"]
    end
    
    subgraph "Lint Stage"
        LintCheck["tox -e lint<br/>Ubuntu only"]
    end
    
    subgraph "Database Setup"
        Makemigrations["python manage.py<br/>makemigrations"]
        MakemigrationsStatic["makemigrations StaticAnalyzer"]
        Migrate["python manage.py migrate"]
        CreateRoles["python manage.py create_roles"]
    end
    
    subgraph "Test Execution"
        SetupJava["Setup Java 21 Temurin"]
        JavaVersion["java -version"]
        GitSubmodules["git submodule update"]
        RunTests["poetry run python<br/>manage.py test mobsf"]
    end
    
    subgraph "Package Test"
        BuildPackage["poetry build"]
        InstallWhl["pip install dist/*.whl"]
        MobsfDB["mobsf db"]
    end
    
    PushMaster --> Matrix
    PullRequest --> Matrix
    Matrix --> Ubuntu
    Matrix --> MacOS
    Matrix --> Windows
    Matrix --> Py312
    Matrix --> Py313
    
    Ubuntu --> Checkout
    MacOS --> Checkout
    Windows --> Checkout
    
    Checkout --> SetupPython
    SetupPython --> SetupTools
    SetupTools --> LintCheck
    SetupTools --> UbuntuDeps
    SetupTools --> MacDeps
    SetupTools --> WinDeps
    
    LintCheck --> Makemigrations
    UbuntuDeps --> Makemigrations
    MacDeps --> Makemigrations
    WinDeps --> Makemigrations
    
    Makemigrations --> MakemigrationsStatic
    MakemigrationsStatic --> Migrate
    Migrate --> CreateRoles
    CreateRoles --> SetupJava
    SetupJava --> JavaVersion
    JavaVersion --> GitSubmodules
    GitSubmodules --> RunTests
    RunTests --> BuildPackage
    BuildPackage --> InstallWhl
    InstallWhl --> MobsfDB
```

**Sources:** [.github/workflows/mobsf-test.yml:1-87]()

### CI/CD Environment Configuration

The workflow sets the following environment variable:

```python
MOBSF_DISABLE_AUTHENTICATION: "1"
```

This disables authentication requirements during testing to allow automated test execution without manual login.

**Platform-Specific Dependencies:**

| Platform | Dependency | Installation Method | Version |
|----------|-----------|---------------------|---------|
| Ubuntu 22.04 | xfonts-75dpi, xfonts-base, libssl3 | apt | Latest |
| Ubuntu 22.04 | wkhtmltopdf | wget + dpkg | 0.12.6.1-2.jammy |
| macOS | wkhtmltopdf | curl + installer | 0.12.6-2.macos-cocoa |
| Windows | wkhtmltopdf | chocolatey | Latest |
| All | Java Temurin | actions/setup-java@v4 | 21 |
| All | Poetry | pip | 1.8.4 |

**Sources:** [.github/workflows/mobsf-test.yml:9-58]()

### Test Execution Matrix

The pipeline creates a test matrix with 6 combinations:

| OS | Python 3.12 | Python 3.13 |
|----|------------|------------|
| Ubuntu 22.04 | ✓ | ✓ |
| macOS Latest | ✓ | ✓ |
| Windows Latest | ✓ | ✓ |

Each combination executes:
1. Linting (Ubuntu only)
2. Dependency installation via Poetry
3. Database migrations
4. Role creation
5. Unit tests
6. Package build and installation test (Unix only)

**Sources:** [.github/workflows/mobsf-test.yml:14-87]()

## Maintenance Utilities

MobSF provides utilities for cleaning build artifacts and maintaining a development environment.

### Cleanup Operations

```mermaid
flowchart LR
    subgraph "Tox Clean Environment"
        ToxClean["tox -e clean"]
    end
    
    subgraph "Python Artifact Cleanup"
        PyCache["find . -name '*.py[co]'<br/>-delete"]
        PyCacheDir["find . -name '__pycache__'<br/>-exec rm -fr"]
        EggInfo["find . -name '*.egg-info'<br/>-exec rm -fr"]
    end
    
    subgraph "Build Directory Cleanup"
        BuildDist["rm -rf build dist"]
    end
    
    subgraph "MobSF-Specific Cleanup"
        CleanScript["./scripts/clean.sh y"]
    end
    
    ToxClean --> PyCache
    ToxClean --> PyCacheDir
    ToxClean --> EggInfo
    ToxClean --> BuildDist
    ToxClean --> CleanScript
```

**Sources:** [tox.ini:44-56]()

### Cleanup Commands

The `tox -e clean` environment executes the following operations:

1. **Python Bytecode Removal:**
   - Deletes `*.pyc` and `*.pyo` compiled Python files
   - Removes all `__pycache__` directories

2. **Package Metadata Removal:**
   - Deletes all `*.egg-info` directories
   - Removes `build/` and `dist/` directories

3. **MobSF-Specific Cleanup:**
   - Executes `./scripts/clean.sh y` for application-specific cleanup

**Allowed External Commands:**
- `bash` - Shell script execution
- `find` - File system search
- `rm` - File removal

**Sources:** [tox.ini:44-56]()

## Issue Tracking and Support

MobSF uses GitHub Issues exclusively for bug reports and feature requests. Support questions should be directed to the Slack channel.

### Bug Report Requirements

Bug reports must include the following information:

| Field | Description | Required |
|-------|-------------|----------|
| Environment | OS, Python version, MobSF version | Yes |
| Explanation | What happens, under what conditions, expected behavior | Yes |
| Steps to Reproduce | Numbered list of reproduction steps | Yes |
| Log File | Contents of `~/.MobSF/debug.log` | Yes |
| Timely Response | Additional information when requested (25-day window) | Yes |

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:16-55]()

### Issue Template Structure

```mermaid
flowchart TB
    subgraph "Issue Submission"
        Template["Bug Report Template"]
    end
    
    subgraph "Required Sections"
        Environment["ENVIRONMENT<br/>OS/Python/MobSF Version"]
        Explanation["EXPLANATION<br/>What/When/Expected"]
        Steps["STEPS TO REPRODUCE<br/>Numbered List"]
        LogFile["LOG FILE<br/>~/.MobSF/debug.log"]
    end
    
    subgraph "Review Process"
        Initial["Initial Review"]
        RequestInfo["Request Additional Info"]
        Timeout["25-Day Response Window"]
        Close["Close Without Response"]
    end
    
    Template --> Environment
    Template --> Explanation
    Template --> Steps
    Template --> LogFile
    
    Environment --> Initial
    Explanation --> Initial
    Steps --> Initial
    LogFile --> Initial
    
    Initial --> RequestInfo
    RequestInfo --> Timeout
    Timeout --> Close
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-56](), [.github/CONTRIBUTING.md:42-44]()

### Automated Issue Management

GitHub Actions automatically comments on new issues and pull requests:

**Issue Opened Auto-Comment:**
```
👋 @{{ author }}

Issues is only for reporting a bug/feature request. For limited support, questions, and discussions, please join MobSF Slack channel

Please include all the requested and relevant information when opening a bug report. Improper reports will be closed without any response.
```

**Pull Request Opened Auto-Comment:**
```
👋 @{{ author }}

Thank you for sending this pull request ❤️.

Please make sure you have followed our contribution guidelines. We will review it as soon as possible
```

**Sources:** [.github/workflows/auto-comment.yml:1-25]()

## Contribution Workflow

Contributors must follow a structured workflow to ensure code quality and compatibility.

### Pull Request Process

```mermaid
flowchart TB
    subgraph "Repository Setup"
        Fork["Fork MobSF Repository"]
        Clone["git clone<br/>https://github.com/YOUR_USERNAME/Mobile-Security-Framework-MobSF.git"]
        Remote["git remote add upstream<br/>https://github.com/MobSF/Mobile-Security-Framework-MobSF.git"]
    end
    
    subgraph "Development Cycle"
        Sync["git checkout master<br/>git pull upstream master"]
        Branch["git checkout -b feature/name"]
        Code["Write Code<br/>Follow PEP 8"]
        Commit["git commit<br/>Follow Commit Guidelines"]
    end
    
    subgraph "Quality Assurance"
        LocalLint["tox -e lint"]
        LocalTest["tox -e test"]
    end
    
    subgraph "Pull Request Submission"
        Push["git push origin feature/name"]
        OpenPR["Open Pull Request<br/>Clear Title & Description"]
        CIChecks["GitHub Actions CI/CD"]
        CodeReview["Code Review by Maintainers"]
    end
    
    subgraph "Merge Decision"
        Approved["Approved"]
        ChangesRequested["Changes Requested"]
        Merged["Merged to master"]
    end
    
    Fork --> Clone
    Clone --> Remote
    Remote --> Sync
    Sync --> Branch
    Branch --> Code
    Code --> Commit
    Commit --> LocalLint
    LocalLint --> LocalTest
    LocalTest --> Push
    Push --> OpenPR
    OpenPR --> CIChecks
    CIChecks --> CodeReview
    CodeReview --> Approved
    CodeReview --> ChangesRequested
    ChangesRequested --> Code
    Approved --> Merged
```

**Sources:** [.github/CONTRIBUTING.md:98-131]()

### Commit Message Guidelines

Commits should follow these guidelines:

1. **Logical Chunks:** Commit changes in logical, self-contained units
2. **Message Format:** Follow [Tim Pope's guidelines](http://tbaggery.com/2008/04/19/a-note-about-git-commit-messages.html):
   - First line: 50 characters or less, imperative mood
   - Blank line
   - Detailed explanation wrapped at 72 characters
3. **Interactive Rebase:** Use `git rebase -i` to clean up commits before pushing

**Sources:** [.github/CONTRIBUTING.md:120-124]()

### Code Conventions

Contributors must adhere to:

- **Indentation:** Consistent with existing code (4 spaces for Python)
- **Comments:** Accurate and descriptive, explaining "why" not "what"
- **Style:** PEP 8 compliance enforced by flake8
- **Complexity:** Maximum cyclomatic complexity of 42
- **Line Length:** Maximum 88 characters
- **Testing:** Maintain or improve test coverage

**Sources:** [.github/CONTRIBUTING.md:95-96](), [tox.ini:102-104]()

### Communication Channels

| Channel | Purpose | URL |
|---------|---------|-----|
| GitHub Issues | Bug reports, feature requests | Repository issues tab |
| MobSF Slack | Support, questions, discussions | [Join Slack](https://join.slack.com/t/mobsf/shared_invite/zt-3ephptj6c-OuDMatJ9z9MT0T_Vb~l2pg) |
| Stack Overflow | Technical questions | Tag: `mobsf` |

**Important:** Do not use GitHub Issues for personal support requests. Issues used for support will be closed without response.

**Sources:** [.github/CONTRIBUTING.md:18-19](), [.github/SUPPORT.md:1-2](), [.github/workflows/auto-comment.yml:12-17]()

## Signature Database Maintenance

MobSF maintains several signature databases that require periodic updates:

### Malware Domain Signatures

The malware domain list is sourced from the Maltrail project and stored at `mobsf/signatures/maltrail-malware-domains.txt`. This file contains thousands of known malicious domains used for malware communication, phishing, and tracking.

**Example entries:**
```
wjcqsstycdujc.eu
ww1-filecloud.com
query.network
track.amishbrand.com
```

The database includes:
- Malware C&C domains
- Phishing domains
- Tracking domains
- Ad fraud domains
- Cryptojacking domains

**Sources:** [mobsf/signatures/maltrail-malware-domains.txt:1-100]()

### Tracker Signatures

The Exodus tracker database is maintained at `mobsf/signatures/exodus_trackers` and contains detailed information about mobile tracking libraries including:

- Tracker ID and name
- Code signatures (package names)
- Network signatures (domains)
- Privacy policy details
- Data collection methods
- Relationships with data brokers

**Example tracker entry structure:**
```json
{
  "id": 1,
  "name": "Tracker Name",
  "code_signature": "com.example.tracker.",
  "network_signature": "tracker\\.example\\.com",
  "website": "https://example.com",
  "categories": ["Analytics"]
}
```

**Sources:** [mobsf/signatures/exodus_trackers:1-100]()

For detailed tool management and signature update procedures, see [Tool Management](#5.4).

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [.github/workflows/auto-comment.yml](.github/workflows/auto-comment.yml)

</details>



## Purpose and Scope

This document provides guidelines for contributing to the Mobile Security Framework (MobSF) project. It covers bug reporting procedures, feature request processes, pull request workflows, and communication channels. This guide is intended for developers who want to report issues, suggest improvements, or contribute code to the project.

For information about setting up a development environment and testing procedures, see [Testing](#5.3). For CI/CD pipeline details and automated quality checks, see [CI/CD Pipeline](#5.2).

## Communication Channels

MobSF uses a tiered communication model to ensure efficient issue tracking and support:

| Channel | Purpose | Use Case |
|---------|---------|----------|
| GitHub Issues | Bug reports and feature requests only | Demonstrable code problems or enhancement proposals |
| MobSF Slack | Support, questions, discussions | Installation help, usage questions, general discussion |
| Stack Overflow | Technical Q&A | Searchable troubleshooting questions |

**Important**: GitHub Issues are **NOT** for support requests, questions, or discussions. Support requests posted as issues will be closed without response [.github/CONTRIBUTING.md:18-19]().

### Slack Channel Access

Join the MobSF Slack workspace at: `https://join.slack.com/t/mobsf/shared_invite/zt-3ephptj6c-OuDMatJ9z9MT0T_Vb~l2pg`

This channel provides limited community support for:
- Installation and setup problems
- Configuration questions
- Usage guidance
- General discussions

Sources: [.github/CONTRIBUTING.md:18-19](), [.github/SUPPORT.md:1](), [.github/ISSUE_TEMPLATE/bug_report.md:11]()

## Issue Tracker Usage

**Issue tracker routing — `auto-comment.yml` fires on all `issues` and `pull_request` events:**

```mermaid
flowchart TD
    Start["Contributor has an issue"] --> CheckType{"Issue Type?"}

    CheckType -->|"Bug / Feature"| SearchExisting["Search GitHub Issues\n(avoid duplicates)"]
    CheckType -->|"Support / Question"| SlackChannel["Post in MobSF Slack\n(see SUPPORT.md)"]

    SearchExisting --> IssueExists{"Already reported?"}
    IssueExists -->|"Yes"| AddComment["Add comment with additional info"]
    IssueExists -->|"No"| CheckMaster["Reproduce on latest master branch"]

    CheckMaster --> StillExists{"Still reproducible?"}
    StillExists -->|"No"| CloseNoAction["Resolved in master — no action needed"]
    StillExists -->|"Yes"| FileIssue["File GitHub Issue\nusing ISSUE_TEMPLATE/bug_report.md"]

    FileIssue --> AutoComment["auto-comment.yml triggers\nauto-comment on issuesOpened"]
    AutoComment --> MaintainerReview["Maintainer triages issue"]

    MaintainerReview --> NeedsInfo{"Needs more info?"}
    NeedsInfo -->|"Yes"| WaitResponse["Wait for contributor response\n(10-day guideline per CONTRIBUTING.md)"]
    NeedsInfo -->|"No"| ValidIssue["Issue accepted and labeled"]

    WaitResponse --> ResponseProvided{"Response received?"}
    ResponseProvided -->|"No"| AutoClose["Issue closed without further communication"]
    ResponseProvided -->|"Yes"| ValidIssue

    ValidIssue --> Resolution["Fix developed and merged"]

    SlackChannel --> SupportProvided["Community provides limited support"]
```

**Key workflow steps:**

| Step | Detail | Source |
|------|--------|--------|
| Type classification | Bugs and feature requests → GitHub Issues; support → Slack | [.github/CONTRIBUTING.md:12-19]() |
| Search first | Check for existing duplicates before opening | [.github/CONTRIBUTING.md:33-34]() |
| Verify on master | Confirm bug exists on latest `master` branch | [.github/CONTRIBUTING.md:36-37]() |
| Auto-comment | `auto-comment.yml` posts a guidance comment on every new issue | [.github/workflows/auto-comment.yml:12-17]() |
| Response timeout | Maintainers may close issues if follow-up is not provided | [.github/CONTRIBUTING.md:44]() |

Sources: [.github/CONTRIBUTING.md:12-22](), [.github/workflows/auto-comment.yml:1-25](), [.github/ISSUE_TEMPLATE/bug_report.md:46-55]()

## Bug Reports

A bug is a demonstrable problem caused by code in the repository. Good bug reports must follow a structured format defined in the issue template.

### Bug Report Template Structure

The bug report template located at `.github/ISSUE_TEMPLATE/bug_report.md` requires the following sections:

```mermaid
flowchart TD
    BugReport["Bug Report Template"] --> Environment["ENVIRONMENT Section"]
    BugReport --> Explanation["EXPLANATION Section"]
    BugReport --> Steps["STEPS TO REPRODUCE"]
    BugReport --> LogFile["LOG FILE Section"]
    
    Environment --> EnvFields["• OS and Version<br/>• Python Version<br/>• MobSF Version"]
    
    Explanation --> ExplainFields["• What happens<br/>• Under which versions<br/>• Under what conditions<br/>• Expected behavior"]
    
    Steps --> StepsFormat["1. First step<br/>2. Second step<br/>3. Further steps"]
    
    LogFile --> LogPath["~/.MobSF/debug.log contents<br/>or attached file"]
    
    EnvFields --> Validation["Required for valid bug report"]
    ExplainFields --> Validation
    StepsFormat --> Validation
    LogPath --> Validation
    
    Validation --> SubmitIssue["Submit GitHub Issue"]
    
    SubmitIssue --> ReviewCheck{"Contains All<br/>Required Info?"}
    
    ReviewCheck -->|"No"| ClosedNoResponse["Closed without response"]
    ReviewCheck -->|"Yes"| Triaged["Issue triaged and investigated"]
```

**Template Field Mapping:**

| Section | Template Lines | Required Information |
|---------|----------------|---------------------|
| **ENVIRONMENT** | [.github/ISSUE_TEMPLATE/bug_report.md:16-22]() | OS and version, Python version, MobSF version |
| **EXPLANATION** | [.github/ISSUE_TEMPLATE/bug_report.md:24-28]() | What happens, under what conditions, expected vs actual behavior |
| **STEPS TO REPRODUCE** | [.github/ISSUE_TEMPLATE/bug_report.md:31-37]() | Numbered reproduction steps |
| **LOG FILE** | [.github/ISSUE_TEMPLATE/bug_report.md:40-44]() | Full contents of `~/.MobSF/debug.log` or file attachment |

### Bug Report Requirements

1. **Use GitHub Issue Search**: Check if the issue already exists [.github/CONTRIBUTING.md:33-34]()
2. **Test on Latest Master**: Verify the bug reproduces on the `master` branch [.github/CONTRIBUTING.md:36-37]()
3. **Isolate the Problem**: Create a minimal reproduction case [.github/CONTRIBUTING.md:39-40]()
4. **Include Log File**: Always attach the contents of `~/.MobSF/debug.log` [.github/CONTRIBUTING.md:42](), [.github/ISSUE_TEMPLATE/bug_report.md:40-44]()
5. **Provide Timely Response**: Respond to information requests; `CONTRIBUTING.md` states a 10-day window [.github/CONTRIBUTING.md:44]()

### What NOT to Report as Bugs

The following should NOT be reported as GitHub Issues:

- **Setup/Installation Errors**: Join Slack for troubleshooting [.github/ISSUE_TEMPLATE/bug_report.md:13-14]()
- **Dependency Issues**: Verify dependencies match documentation requirements [.github/ISSUE_TEMPLATE/bug_report.md:13-14]()
- **Support Requests**: Use Slack channel instead [.github/ISSUE_TEMPLATE/bug_report.md:11]()
- **General Questions**: Use Slack or Stack Overflow [.github/CONTRIBUTING.md:18-19]()

**Warning**: Reports without sufficient information will be closed without response [.github/ISSUE_TEMPLATE/bug_report.md:3]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-56](), [.github/CONTRIBUTING.md:26-71]()

## Feature Requests

Feature requests are welcome but must align with the project's scope and aims. Contributors must make a strong case for why a feature should be added.

### Feature Request Guidelines

1. **Check Project Scope**: Ensure the feature aligns with MobSF's mobile security testing focus [.github/CONTRIBUTING.md:77-79]()
2. **Provide Context**: Include detailed use cases and implementation context [.github/CONTRIBUTING.md:80]()
3. **Make Strong Case**: Convince maintainers of the feature's merit [.github/CONTRIBUTING.md:78-79]()
4. **Search First**: Check if the feature has already been requested [.github/CONTRIBUTING.md:33-34]()

### Feature Request Process

```mermaid
sequenceDiagram
    participant C as Contributor
    participant GH as GitHub Issues
    participant M as Maintainers
    
    C->>C: Research existing issues
    C->>C: Prepare detailed proposal
    C->>GH: Submit feature request
    GH->>GH: auto-comment.yml triggers
    GH->>C: Auto-comment with guidelines
    M->>GH: Review feature request
    
    alt Feature aligns with project scope
        M->>GH: Label as "enhancement"
        M->>C: Request additional details if needed
        C->>M: Provide clarifications
        M->>GH: Approve for development
    else Feature out of scope
        M->>GH: Explain scope mismatch
        M->>GH: Close with explanation
    end
```

Sources: [.github/CONTRIBUTING.md:74-81]()

## Pull Request Workflow

Pull requests must remain focused in scope and follow the project's coding conventions. Large changes require prior discussion with maintainers.

### Pull Request Process

The contribution workflow is defined in [.github/CONTRIBUTING.md:98-131]():

```mermaid
flowchart TD
    Start["Want to contribute code"] --> CheckSize{"Significant<br/>change?"}
    
    CheckSize -->|"Yes<br/>(features, refactoring)"| DiscussFirst["Ask maintainers first<br/>via GitHub Issue"]
    CheckSize -->|"No<br/>(bug fix, small improvement)"| ForkRepo["Fork repository"]
    
    DiscussFirst --> Approved{"Approved?"}
    Approved -->|"No"| DontProceed["Don't proceed"]
    Approved -->|"Yes"| ForkRepo
    
    ForkRepo --> CloneSetup["git clone<br/>git remote add upstream"]
    
    CloneSetup --> SyncMaster["git checkout master<br/>git pull upstream master"]
    
    SyncMaster --> MakeChanges["Make changes in logical chunks"]
    
    MakeChanges --> FollowConventions["Follow coding conventions:<br/>• Indentation<br/>• Comments<br/>• Test coverage"]
    
    FollowConventions --> CommitMessages["Write clear commit messages<br/>Follow git guidelines"]
    
    CommitMessages --> InteractiveRebase["git rebase -i<br/>Clean up commits"]
    
    InteractiveRebase --> OpenPR["Open Pull Request<br/>Clear title and description"]
    
    OpenPR --> AutoCommentPR["auto-comment.yml triggers<br/>Thank you message"]
    
    AutoCommentPR --> ReviewProcess["Maintainer code review"]
    
    ReviewProcess --> ChangesRequested{"Changes<br/>Requested?"}
    
    ChangesRequested -->|"Yes"| MakeRevisions["Address feedback<br/>Push updates"]
    ChangesRequested -->|"No"| Approved2["PR approved"]
    
    MakeRevisions --> ReviewProcess
    
    Approved2 --> Merge["Merged to master"]
    
    DontProceed --> End["End"]
    Merge --> End
```

### Step-by-Step Instructions

#### 1. Fork and Clone

```bash
# Clone your fork
git clone https://github.com/<YOUR_USERNAME>/Mobile-Security-Framework-MobSF.git

# Navigate to directory
cd Mobile-Security-Framework-MobSF

# Add upstream remote
git remote add upstream https://github.com/MobSF/Mobile-Security-Framework-MobSF.git
```

[.github/CONTRIBUTING.md:101-111]()

#### 2. Sync with Upstream

```bash
# Get latest changes
git checkout master
git pull upstream master
```

[.github/CONTRIBUTING.md:113-118]()

#### 3. Commit Guidelines

Commits must follow [git commit message guidelines](http://tbaggery.com/2008/04/19/a-note-about-git-commit-messages.html):

- Use clear, descriptive commit messages
- Organize changes in logical chunks
- Use interactive rebase to clean up commits before pushing

[.github/CONTRIBUTING.md:120-124]()

#### 4. Open Pull Request

Open PR with:
- Clear title describing the change
- Detailed description of what and why
- Reference to related issues (if applicable)

[.github/CONTRIBUTING.md:127-128]()

### Pull Request Requirements

| Requirement | Description | Reference |
|-------------|-------------|-----------|
| **Ask First** | Discuss significant changes before implementation | [.github/CONTRIBUTING.md:90-93]() |
| **Stay Focused** | Avoid unrelated commits in single PR | [.github/CONTRIBUTING.md:87-88]() |
| **Follow Conventions** | Match project's indentation, commenting style | [.github/CONTRIBUTING.md:95-96]() |
| **Test Coverage** | Include tests for new functionality | [.github/CONTRIBUTING.md:96]() |
| **License Agreement** | By submitting, you agree to project's license | [.github/CONTRIBUTING.md:130-131]() |

### Auto-Comment System

The `auto-comment.yml` workflow triggers on both `issues` and `pull_request` GitHub events [.github/workflows/auto-comment.yml:3]() and posts pre-defined messages automatically.

**Trigger mapping:**

| Trigger event | Handler key | Message content |
|---------------|-------------|-----------------|
| `issuesOpened` | `issuesOpened` | Redirects to Slack for support; reminds about required info [.github/workflows/auto-comment.yml:16-19]() |
| `pullRequestOpened` | `pullRequestOpened` | Thanks contributor; links to `CONTRIBUTING.md` [.github/workflows/auto-comment.yml:23-28]() |

The workflow runs on `ubuntu-latest` using the `wow-actions/auto-comment@v1` action with write permissions to `issues` and `pull-requests` [.github/workflows/auto-comment.yml:5-8]().

Sources: [.github/CONTRIBUTING.md:83-132](), [.github/workflows/auto-comment.yml:1-28]()

## Code Style and Conventions

The `CONTRIBUTING.md` references the following coding requirements without prescribing a specific style guide [.github/CONTRIBUTING.md:95-96]():

| Requirement | Description |
|-------------|-------------|
| **Indentation** | Match the existing project style |
| **Comments** | Write accurate, contextual inline comments |
| **Test coverage** | Include tests for any new functionality |
| **Commit hygiene** | Use `git rebase -i` to clean up commits before pushing |

### Additional Quality Checks

Automated quality enforcement is handled in CI. See:
- Page [5.2]() — CI/CD Pipeline: tox-based linting (`lint` environment) and multi-Python testing
- Page [5.3]() — Testing: `static_analysis_test()` and `api_test()` end-to-end test suites

Sources: [.github/CONTRIBUTING.md:95-96]()

## Response Expectations and Timelines

### Issue Response Timeline

| Event | Timeline | Consequence |
|-------|----------|-------------|
| **Auto-comment on open** | Immediate | `auto-comment.yml` posts guidance via `issuesOpened` handler [.github/workflows/auto-comment.yml:16-19]() |
| **Information request** | Variable | Maintainer asks for clarification |
| **Contributor response window** | **10 days** per `CONTRIBUTING.md` [.github/CONTRIBUTING.md:44]() | Issue closed without further communication |
| **Note on bug template** | The `bug_report.md` template comment mentions 25 days [.github/ISSUE_TEMPLATE/bug_report.md:54-55]() | Treat the `CONTRIBUTING.md` value as authoritative |

> **Note:** There is a discrepancy between the 10-day guideline in `CONTRIBUTING.md` and the 25-day comment inside `bug_report.md`. When in doubt, respond as promptly as possible.

### Pull Request Response

- Review timelines vary based on maintainer availability.
- Address requested changes promptly to keep the PR active.
- Stale PRs may be closed if left unresponsive for an extended period.

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:52-55](), [.github/CONTRIBUTING.md:44](), [.github/workflows/auto-comment.yml:16-19]()

## Summary Checklist

### Before Submitting a Bug

- [ ] Searched existing issues
- [ ] Tested on latest `master` branch
- [ ] Created minimal reproduction case
- [ ] Collected `~/.MobSF/debug.log` file
- [ ] Prepared environment details (OS, Python version, MobSF version)
- [ ] Written clear reproduction steps

### Before Submitting a Feature Request

- [ ] Searched existing feature requests
- [ ] Verified alignment with project scope
- [ ] Prepared detailed use case and context
- [ ] Ready to discuss implementation approach

### Before Submitting a Pull Request

- [ ] Discussed significant changes with maintainers first
- [ ] Forked and synced with upstream master
- [ ] Followed coding conventions
- [ ] Written logical, clean commits
- [ ] Added tests for new functionality
- [ ] Prepared clear PR title and description
- [ ] Understood license agreement implications

Sources: [.github/CONTRIBUTING.md:1-132](), [.github/ISSUE_TEMPLATE/bug_report.md:1-56]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-latest.yml](.github/workflows/docker-latest.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/docker-test.yml](.github/workflows/docker-test.yml)
- [.github/workflows/mobsf-test.yml](.github/workflows/mobsf-test.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js)
- [mobsf/signatures/exodus_trackers](mobsf/signatures/exodus_trackers)
- [mobsf/signatures/maltrail-malware-domains.txt](mobsf/signatures/maltrail-malware-domains.txt)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)
- [setup.bat](setup.bat)
- [setup.sh](setup.sh)
- [tox.ini](tox.ini)

</details>



This page documents the GitHub Actions workflows, tox configuration, Docker build system, and PyPI publishing pipeline used to test and release MobSF. It covers how code changes are validated and how build artifacts are produced and distributed.

For details on the test suites themselves (what they test and how to run them locally), see [Testing](#5.3). For installation and deployment with Docker Compose, see [Installation and Setup](#1.1).

---

## Overview

MobSF uses five GitHub Actions workflows located in `.github/workflows/`. They cover four concerns:

| Workflow file | Trigger | Purpose |
|---|---|---|
| `mobsf-test.yml` | Push/PR to `master` | Run lint and unit tests across OS/Python matrix |
| `docker-test.yml` | PR to `master` | Build (but do not push) AMD64 and ARM64 images |
| `docker-latest.yml` | Push to `master` | Build and push `:latest` tag to DockerHub |
| `docker-release.yml` | GitHub Release created | Build and push versioned tag to DockerHub |
| `python-publish.yml` | GitHub Release created | Build and publish Python package to PyPI |

**Workflow trigger diagram**

```mermaid
flowchart TD
    PR["Pull Request\nto master"] --> TW["mobsf-test.yml\n(lint + tests)"]
    PR --> DT["docker-test.yml\n(build only, no push)"]
    PUSH["Push to master"] --> TW2["mobsf-test.yml\n(lint + tests)"]
    PUSH --> DL["docker-latest.yml\n(push :latest)"]
    REL["GitHub Release\ncreated"] --> DR["docker-release.yml\n(push :vX.Y.Z)"]
    REL --> PP["python-publish.yml\n(publish to PyPI)"]
```

Sources: [.github/workflows/mobsf-test.yml:1-8](), [.github/workflows/docker-test.yml:1-6](), [.github/workflows/docker-latest.yml:1-8](), [.github/workflows/docker-release.yml:1-6](), [.github/workflows/python-publish.yml:1-6]()

---

## Test Workflow (`mobsf-test.yml`)

### Matrix Strategy

The test job runs across a 3×2 matrix:

| OS | Python versions |
|---|---|
| `ubuntu-22.04` | 3.12, 3.13 |
| `macos-latest` | 3.12, 3.13 |
| `windows-latest` | 3.12, 3.13 |

`fail-fast: false` is set, so a failure in one matrix cell does not cancel others.

The environment variable `MOBSF_DISABLE_AUTHENTICATION=1` is set globally so tests can call API endpoints without auth.

Sources: [.github/workflows/mobsf-test.yml:9-23]()

### Step Sequence

**Test workflow step diagram**

```mermaid
flowchart TD
    A["actions/checkout@v3"] --> B["actions/setup-python@v3\nmatrix python-version"]
    B --> C["pip install poetry==1.8.4 tox"]
    C --> D{"ubuntu only?"}
    D -- yes --> E["tox -e lint"]
    D -- no --> F["Install OS-specific\nwkhtmltopdf"]
    E --> F
    F --> G["poetry install\n--only main --no-root"]
    G --> H["manage.py makemigrations\nmanage.py migrate\nmanage.py create_roles"]
    H --> I["actions/setup-java@v4\ntemurin 21"]
    I --> J["git submodule update\n--init --recursive"]
    J --> K["poetry run python\nmanage.py test mobsf"]
    K --> L{"ubuntu or macOS?"}
    L -- yes --> M["poetry build\npip install dist/*.whl\nmobsf db"]
```

Sources: [.github/workflows/mobsf-test.yml:24-89]()

### Key Steps Explained

- **Lint (Ubuntu only):** Runs `tox -e lint`, which invokes `autopep8`, `flake8`, and `codespell`. See [tox.ini:17-42]() for the full linter list.
- **wkhtmltopdf installation:** Each OS installs a platform-specific binary from the upstream packaging releases. This is required for PDF report generation tests.
- **Java setup:** `temurin 21` JDK is installed via `actions/setup-java@v4` because JADX and other Android tools require it.
- **Submodule update:** `git submodule update --init --recursive` pulls the tool submodules before testing.
- **Django migration:** `makemigrations`, `migrate`, and `create_roles` are run to initialize the test database.
- **Python package test:** On Ubuntu and macOS, the wheel built by `poetry build` is installed and `mobsf db` is invoked to confirm the package entry point works.

Sources: [.github/workflows/mobsf-test.yml:37-89]()

---

## Tox Configuration (`tox.ini`)

`tox.ini` defines the local/CI test environments. The `envlist` is `py312, py313`.

```
[tox]
envlist = py312, py313
skipsdist = True
isolated_build = true
```

### Environments

| Environment | Key commands | Purpose |
|---|---|---|
| `test` (default) | `git submodule update`, `poetry install`, `manage.py test mobsf` | Run Django unit test suite |
| `lint` | `autopep8`, `flake8`, `codespell` | Style and spelling checks |
| `clean` | `find` + `rm`, `scripts/clean.sh y` | Remove bytecode, eggs, build artifacts |

### Flake8 Configuration

Key `[flake8]` settings from [tox.ini:62-103]():

| Setting | Value | Notes |
|---|---|---|
| `max-line-length` | 88 | Matches Black default |
| `max-complexity` | 42 | Permissive; known high-complexity functions exist |
| `radon_max_cc` | 10 | Cyclomatic complexity for `radon` |
| `exclude` | `.tox`, `__pycache__`, `mobsf/uploads`, `mobsf/static`, `mobsf/StaticAnalyzer/migrations/`, etc. | Generated or vendor paths |
| Disabled codes | `D100-D105, D107, D401, W503, Q003, SF01, I100, R701, C901, N400, W605` | Docstring, import order, and complexity rules |

`codespell` skips tool files, signatures, rule files, map files, JS/SVG files, and build artifacts via `--skip`.

Sources: [tox.ini:1-103]()

---

## Docker Build Workflows

All three Docker workflows share the same step structure, differing only in push target and trigger.

### Common Docker Steps

```mermaid
flowchart LR
    A["actions/checkout@v3"] --> B["docker/setup-qemu-action@v3"]
    B --> C["docker/setup-buildx-action@v3"]
    C --> D["docker/login-action@v3\nDOCKER_USERNAME / DOCKER_TOKEN secrets"]
    D --> E["docker/build-push-action@v5\nplatforms: linux/amd64,linux/arm64"]
```

QEMU is used to enable cross-compilation for `linux/arm64` on the `ubuntu-latest` runner.

Sources: [.github/workflows/docker-latest.yml:1-38](), [.github/workflows/docker-release.yml:1-47](), [.github/workflows/docker-test.yml:1-41]()

### Per-Workflow Differences

| Workflow | `push` | Tag |
|---|---|---|
| `docker-test.yml` | `false` | `opensecurity/mobile-security-framework-mobsf:latest` (never pushed) |
| `docker-latest.yml` | `true` | `opensecurity/mobile-security-framework-mobsf:latest` |
| `docker-release.yml` | `true` | `opensecurity/mobile-security-framework-mobsf:v${VERSION}` (from `refs/tags/v*`) |

The release tag is computed by stripping `refs/tags/v` from `GITHUB_REF`:

```
VERSION=${GITHUB_REF#refs/tags/v}
TAG="${DOCKER_IMAGE}:v${VERSION}"
```

Sources: [.github/workflows/docker-release.yml:32-38]()

---

## Dockerfile Build Process

The `Dockerfile` uses `python:3.13-slim-bookworm` as base and builds in stages.

**Dockerfile layer diagram**

```mermaid
flowchart TD
    BASE["FROM python:3.13-slim-bookworm"] --> APT["apt install\nadb, build-essential, curl,\nfontconfig, sqlite3, unzip, wget,\nxfonts-75dpi, xfonts-base, etc."]
    APT --> POETRY["curl install python-poetry"]
    POETRY --> DEPS["COPY scripts/dependencies.sh\nmobsf/MobSF/tools_download.py\nRUN ./dependencies.sh\n(wkhtmltopdf, OpenJDK, JADX)"]
    DEPS --> PYINSTALL["COPY pyproject.toml\npoetry install --only main --no-root"]
    PYINSTALL --> CLEANUP["apt remove git, python3-dev, wget\napt clean / autoremove"]
    CLEANUP --> SRC["WORKDIR /home/mobsf/...\nCOPY . ."]
    SRC --> USER["groupadd / useradd mobsf (uid 9901)\nchown -R mobsf"]
    USER --> CMD["CMD scripts/entrypoint.sh"]
```

Key environment variables baked into the image:

| Variable | Value |
|---|---|
| `MOBSF_PLATFORM` | `docker` |
| `JAVA_HOME` | `/jdk-22.0.2` |
| `MOBSF_ADB_BINARY` | `/usr/bin/adb` |
| `DJANGO_SUPERUSER_USERNAME` | `mobsf` |
| `DJANGO_SUPERUSER_PASSWORD` | `mobsf` |

The `TARGETPLATFORM` build argument is passed through by Docker Buildx to `dependencies.sh`, which selects the correct `wkhtmltopdf` and JDK binary for the platform.

The `.dockerignore` file excludes `.git`, `.github`, `.tox`, `tox.ini`, `Dockerfile`, `dist`, `build`, test files, uploads, and downloads from the build context.

Sources: [Dockerfile:1-99](), [.dockerignore:1-30]()

### Container Startup (`entrypoint.sh`)

[scripts/entrypoint.sh:1-13]() runs Django migrations then starts `gunicorn`:

```
python3 manage.py makemigrations
python3 manage.py makemigrations StaticAnalyzer
python3 manage.py migrate
python3 manage.py createsuperuser --noinput --email ""
python3 manage.py create_roles
exec gunicorn -b 0.0.0.0:8000 "mobsf.MobSF.wsgi:application" \
    --workers=1 --threads=10 --timeout=3600 ...
```

Exposed ports are `8000` (application) and `1337` (proxy).

---

## PyPI Publishing Workflow (`python-publish.yml`)

Triggered on GitHub Release creation. Runs on `ubuntu-latest`.

Steps:
1. `actions/checkout@v3`
2. `actions/setup-python@v3` with `python-version: '3.x'`
3. `pip install poetry==1.8.4`
4. Configure PyPI token: `poetry config pypi-token.pypi ${PYPI_TOKEN}` (sourced from secret `PYPI_PASSWORD`)
5. `poetry build` — produces wheel and sdist in `dist/`
6. `poetry publish` — uploads to PyPI

The package metadata and entry points are defined in `pyproject.toml`. The `mobsf db` command tested in the test workflow verifies the installed package's console script entry point works correctly.

Sources: [.github/workflows/python-publish.yml:1-31]()

---

## Secrets Reference

| Secret name | Used by | Purpose |
|---|---|---|
| `DOCKER_USERNAME` | `docker-latest.yml`, `docker-release.yml` | DockerHub login |
| `DOCKER_TOKEN` | `docker-latest.yml`, `docker-release.yml` | DockerHub login |
| `PYPI_PASSWORD` | `python-publish.yml` | PyPI API token |

---

## End-to-End Pipeline Summary

**Full pipeline flow diagram**

```mermaid
flowchart TD
    DEV["Developer pushes\nbranch / opens PR"] --> GHA1["mobsf-test.yml\ntox -e lint\nmanage.py test mobsf\n(matrix: ubuntu/macos/windows × py3.12/py3.13)"]
    DEV --> GHA2["docker-test.yml\nbuild-push-action push=false\n(linux/amd64, linux/arm64)"]
    GHA1 --> MERGE["Merge to master"]
    GHA2 --> MERGE
    MERGE --> GHA3["mobsf-test.yml\n(same as PR)"]
    MERGE --> GHA4["docker-latest.yml\nopensecurity/mobile-security-framework-mobsf:latest"]
    GHA3 --> OK["CI Green"]
    GHA4 --> OK
    OK --> RELEASE["GitHub Release\ncreated (refs/tags/v*)"]
    RELEASE --> GHA5["docker-release.yml\nopensecurity/mobile-security-framework-mobsf:vX.Y.Z\n(linux/amd64, linux/arm64)"]
    RELEASE --> GHA6["python-publish.yml\npoetry build + poetry publish\n→ PyPI mobsf package"]
```

Sources: [.github/workflows/mobsf-test.yml:1-89](), [.github/workflows/docker-test.yml:1-41](), [.github/workflows/docker-latest.yml:1-38](), [.github/workflows/docker-release.yml:1-47](), [.github/workflows/python-publish.yml:1-31]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/mobsf-test.yml](.github/workflows/mobsf-test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/signatures/exodus_trackers](mobsf/signatures/exodus_trackers)
- [mobsf/signatures/maltrail-malware-domains.txt](mobsf/signatures/maltrail-malware-domains.txt)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)
- [setup.bat](setup.bat)
- [setup.sh](setup.sh)
- [tox.ini](tox.ini)

</details>



This page documents MobSF's testing infrastructure: the tox configuration, the two end-to-end test suites in `mobsf/StaticAnalyzer/tests.py`, the test fixture set, and how to run tests locally. For CI/CD pipeline configuration including Docker builds and PyPI publishing, see [CI/CD Pipeline](#5.2).

---

## Overview

MobSF's test suite exercises the full static analysis stack end-to-end: files are uploaded, scanned, reported, compared, and deleted. Both the web UI request flow and the REST API are covered by separate test functions. Tests run inside Django's standard test runner via `manage.py test mobsf`.

The environment variable `MOBSF_DISABLE_AUTHENTICATION=1` must be set for tests to run without login credentials.

Sources: [mobsf/StaticAnalyzer/tests.py:1-20](), [.github/workflows/mobsf-test.yml:12-14]()

---

## tox Environments

`tox.ini` defines the following named environments:

| Environment | Key Commands | Purpose |
|---|---|---|
| `py312`, `py313` | `poetry run python manage.py test mobsf` | End-to-end test run under each Python version |
| `lint` | `autopep8`, `flake8`, `codespell` | Code style and spelling checks |
| `clean` | `find`/`rm`, `bash scripts/clean.sh y` | Remove compiled files and build artifacts |

The `lint` environment ([tox.ini:17-43]()) applies `autopep8` in-place, then runs `flake8` with a suite of plugins (`flake8-bugbear`, `flake8-comprehensions`, `flake8-docstrings`, etc.) and `codespell` with a custom ignore-word list. It excludes `mobsf/uploads`, `mobsf/static`, `mobsf/StaticAnalyzer/migrations`, and other generated directories.

The `clean` environment ([tox.ini:44-56]()) deletes `*.py[co]` files, `__pycache__` directories, `*.egg-info`, and `build/dist`, then calls `scripts/clean.sh y`.

In the CI pipeline, `tox -e lint` is used on Ubuntu only. Test execution itself uses `poetry run python manage.py test mobsf` directly rather than `tox -e test`.

Sources: [tox.ini:1-56]()

---

## Running Tests Locally

Prerequisites: Python 3.12 or 3.13, Poetry, JDK 21, wkhtmltopdf.

```sh
# Dependencies
poetry install --only main --no-root --no-interaction --no-ansi
git submodule update --init --recursive

# Database setup
poetry run python manage.py makemigrations
poetry run python manage.py makemigrations StaticAnalyzer
poetry run python manage.py migrate
poetry run python manage.py create_roles

# Run tests (authentication must be disabled)
MOBSF_DISABLE_AUTHENTICATION=1 poetry run python manage.py test mobsf

# Lint only
tox -e lint
```

Sources: [tox.ini:6-16](), [.github/workflows/mobsf-test.yml:62-82]()

---

## Test Discovery and Entry Points

`manage.py test mobsf` triggers Django's test discovery across all apps under the `mobsf` package. The primary test module is `mobsf/StaticAnalyzer/tests.py`.

**Diagram: Test Module Structure**

```mermaid
flowchart TD
    CLI["\"manage.py test mobsf\""] --> Runner["\"Django Test Runner\""]
    Runner --> File["\"mobsf/StaticAnalyzer/tests.py\""]
    File --> TC["\"MobSFTests (TestCase)\""]
    TC --> SF["\"static_analysis_test()\""]
    TC --> AF["\"api_test()\""]
    File --> RESCAN["\"RESCAN: bool = False\""]
    File --> EXTS["\"EXTS = ANDROID_EXTS + IOS_EXTS + WINDOWS_EXTS\""]
```

- `static_analysis_test()` and `api_test()` each return `False` on success and `True` on failure. The `TestCase` subclass asserts `False` from each.
- `RESCAN` ([mobsf/StaticAnalyzer/tests.py:15]()): When set to `True`, appends `?rescan=1` to analysis URLs. Set this when modifying static analyzer code to force re-analysis of already-scanned fixtures.
- `EXTS` ([mobsf/StaticAnalyzer/tests.py:17]()): The union of all supported extensions used to filter files from the fixture directory.

Sources: [mobsf/StaticAnalyzer/tests.py:1-19]()

---

## Test Fixtures

Test binaries are stored in `mobsf/StaticAnalyzer/test_files/`. This directory is excluded from Docker image builds via [.dockerignore:28]().

The tests reference specific MD5 hashes that correspond to the files in this directory:

| MD5 | Platform | Notes |
|---|---|---|
| `02e7989c457ab67eb514a8328779f256` | Android | |
| `82ab8b2193b3cfb1c737e3a786be363a` | Android | DIVA APK; used in library analysis (`libdivajni.so`) and as first app in compare |
| `52c50ae824e329ba8b5b7a0f523efffe` | Android | Second app in compare test |
| `57bb5be0ea44a755ada4a93885c3825e` | All | |
| `8179b557433835827a70510584f3143e` | All | |
| `7b0a23bffc80bac05739ea1af898daad` | All | |
| `6c23c2970551be15f32bbab0b5db0c71` | iOS (IPA) | Excluded on Windows |

IPA files are skipped on Windows because the iOS analysis pipeline depends on Unix tools. The platform check uses `platform.system()` at [mobsf/StaticAnalyzer/tests.py:31](), [mobsf/StaticAnalyzer/tests.py:61](), and [mobsf/StaticAnalyzer/tests.py:121]().

Sources: [mobsf/StaticAnalyzer/tests.py:27-135]()

---

## static_analysis_test()

`static_analysis_test()` ([mobsf/StaticAnalyzer/tests.py:20-172]()) exercises the web UI request path using Django's `Client`. It proceeds through seven sequential stages, failing fast on any non-200 response.

**Diagram: static_analysis_test() Sequential Flow**

```mermaid
flowchart TD
    Upload["\"1. Upload\nPOST /upload/\nCollects: analyzer, hash\""] --> Scan
    Scan["\"2. Static Analysis\nGET /{analyzer}/{hash}/\""] --> PDF
    PDF["\"3. PDF Generation\nGET /pdf/{hash}/\ncontent-type: application/pdf\""] --> Compare
    Compare["\"4. App Compare\nGET /compare/{h1}/{h2}/\""] --> Library
    Library["\"5. Library Analysis\nGET /scan_library/{md5}?library={path}\""] --> Search
    Search["\"6. Search\nGET /search?query={md5|text}\""] --> Delete
    Delete["\"7. Delete Scans\nPOST /delete_scan/ {md5}\""]
```

**Stage details:**

| Stage | URL | What is verified |
|---|---|---|
| Upload | `POST /upload/` | HTTP 200, `obj['status'] == 'success'` |
| Static Analysis | `GET /{analyzer}/{hash}/` | HTTP 200; `analyzer` comes from upload response |
| PDF Generation | `GET /pdf/{hash}/` | HTTP 200, `content-type: application/pdf` |
| App Compare | `GET /compare/82ab8b.../{52c50a.../` | HTTP 200 |
| Library Analysis | `GET /scan_library/82ab8b...?library=apktool_out/lib/arm64-v8a/libdivajni.so` | HTTP 200 |
| Search | `GET /search?query=...` | HTTP 200 for each MD5 and text queries `'diva'`, `'webview'` |
| Delete | `POST /delete_scan/` | HTTP 200, `{"deleted": "yes"}` |

Sources: [mobsf/StaticAnalyzer/tests.py:20-172]()

---

## api_test()

`api_test()` ([mobsf/StaticAnalyzer/tests.py:175-]()) mirrors the web UI test but uses REST API endpoints under `/api/v1/`. It retrieves the API key via `api_key(settings.MOBSF_HOME)` and passes it in either `HTTP_AUTHORIZATION` or `HTTP_X_MOBSF_API_KEY` headers.

**Diagram: api_test() Sequential Flow**

```mermaid
flowchart TD
    Upload["\"1. Upload\nPOST /api/v1/upload\nHTTP_AUTHORIZATION: {key}\""] --> Scan
    Scan["\"2. Scan\nPOST /api/v1/scan\n{hash}\""] --> ScanList
    ScanList["\"3. Scan List\nGET /api/v1/scans\n?page=1&page_size=10\""] --> ScanLogs
    ScanLogs["\"4. Scan Logs\nPOST /api/v1/scan_logs\n{hash}\""] --> SearchAPI
    SearchAPI["\"5. Search\nPOST /api/v1/search\n{query}\""] --> PDF
    PDF["\"6. PDF Report\nPOST /api/v1/download_pdf\nboth auth header variants\""] --> JSON
    JSON["\"7. JSON Report\nPOST /api/v1/report_json\nboth auth header variants\""] --> Suppress
    Suppress["\"8. Suppression CRUD\nsuppress_by_rule\nsuppress_by_files\nlist_suppressions\ndelete_suppression\""] --> Delete
    Delete["\"9. Delete Scan\nPOST /api/v1/delete_scan\n{hash}\""]
```

Key differences from `static_analysis_test()`:

- **Dual auth headers**: PDF and JSON report endpoints are tested twice — once with `HTTP_AUTHORIZATION` and once with `HTTP_X_MOBSF_API_KEY` — to verify both are accepted.
- **Suppression CRUD**: `api_test()` tests four suppression endpoints (`/api/v1/suppress_by_rule`, `/api/v1/suppress_by_files`, `/api/v1/list_suppressions`, `/api/v1/delete_suppression`) that have no equivalent in the web UI test.
- **Paginated scan list**: The `/api/v1/scans` endpoint is tested both without parameters and with `?page=1&page_size=10`.
- **Scan logs**: Verifies the `logs` key is present and non-empty in the response from `/api/v1/scan_logs`.

The API handler implementations being tested are in [mobsf/MobSF/views/api/api_static_analysis.py]().

Sources: [mobsf/StaticAnalyzer/tests.py:175-344](), [mobsf/MobSF/views/api/api_static_analysis.py:1-339]()

---

## Platform Considerations

| Behavior | Linux / macOS | Windows |
|---|---|---|
| IPA fixture files | Included | Skipped (`filename.endswith('.ipa')`) |
| IPA PDF generation | Hash `6c23c2970551be15f32bbab0b5db0c71` included | Excluded from `pdfs` list |
| IPA API test | Included | Skipped |
| wkhtmltopdf installation | `apt`/`curl` pkg installer | `choco install wkhtmltopdf` |

Sources: [mobsf/StaticAnalyzer/tests.py:31-32](), [mobsf/StaticAnalyzer/tests.py:61-79](), [.github/workflows/mobsf-test.yml:43-61]()

---

## CI/CD Integration

The GitHub Actions workflow ([.github/workflows/mobsf-test.yml]()) runs on every push and pull request to `master`.

**Diagram: GitHub Actions Test Matrix**

```mermaid
flowchart TD
    Trigger["\"Push / PR to master\""] --> Matrix["\"Strategy Matrix\""]
    Matrix --> UB["\"ubuntu-22.04\""]
    Matrix --> MAC["\"macos-latest\""]
    Matrix --> WIN["\"windows-latest\""]

    UB --> Lint["\"tox -e lint\n(Ubuntu only)\""]
    UB --> MigrateU["\"makemigrations + migrate\ncreate_roles\""]
    MAC --> MigrateM["\"makemigrations + migrate\ncreate_roles\""]
    WIN --> MigrateW["\"makemigrations + migrate\ncreate_roles\""]

    MigrateU --> TestU["\"manage.py test mobsf\n(Python 3.12 and 3.13)\""]
    MigrateM --> TestM["\"manage.py test mobsf\n(Python 3.12 and 3.13)\""]
    MigrateW --> TestW["\"manage.py test mobsf\n(Python 3.12 and 3.13)\""]

    TestU --> PkgU["\"poetry build + pip install *.whl\nmobsf db (Ubuntu only)\""]
    TestM --> PkgM["\"poetry build + pip install *.whl\nmobsf db (macOS only)\""]
```

The key steps in each job are:

1. `python -m pip install pip poetry==1.8.4 setuptools tox`
2. `tox -e lint` (Ubuntu only)
3. Install wkhtmltopdf for the platform
4. `poetry install --only main --no-root`
5. `makemigrations`, `migrate`, `create_roles`
6. `actions/setup-java@v4` with temurin JDK 21
7. `git submodule update --init --recursive`
8. `poetry run python manage.py test mobsf`
9. `poetry build && pip install dist/*.whl && mobsf db` (Linux and macOS)

`MOBSF_DISABLE_AUTHENTICATION` is set to `"1"` as a workflow-level environment variable ([.github/workflows/mobsf-test.yml:13]()).

Sources: [.github/workflows/mobsf-test.yml:1-90]()

---

# Page: Tool Management

# Tool Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-compose_swarm.yml](docker/docker-compose_swarm.yml)
- [docker/nginx.conf](docker/nginx.conf)
- [mobsf/DynamicAnalyzer/tools/webproxy.py](mobsf/DynamicAnalyzer/tools/webproxy.py)
- [mobsf/DynamicAnalyzer/views/android/frida_server_download.py](mobsf/DynamicAnalyzer/views/android/frida_server_download.py)
- [mobsf/MalwareAnalyzer/views/VirusTotal.py](mobsf/MalwareAnalyzer/views/VirusTotal.py)
- [mobsf/MobSF/security.py](mobsf/MobSF/security.py)
- [mobsf/MobSF/tools_download.py](mobsf/MobSF/tools_download.py)
- [mobsf/StaticAnalyzer/tools/androguard4/apk.py](mobsf/StaticAnalyzer/tools/androguard4/apk.py)
- [mobsf/StaticAnalyzer/tools/androguard4/axml.py](mobsf/StaticAnalyzer/tools/androguard4/axml.py)
- [mobsf/StaticAnalyzer/tools/androguard4/resources/public.py](mobsf/StaticAnalyzer/tools/androguard4/resources/public.py)
- [mobsf/StaticAnalyzer/tools/androguard4/types.py](mobsf/StaticAnalyzer/tools/androguard4/types.py)
- [mobsf/StaticAnalyzer/views/android/app.py](mobsf/StaticAnalyzer/views/android/app.py)
- [mobsf/StaticAnalyzer/views/android/icon_analysis.py](mobsf/StaticAnalyzer/views/android/icon_analysis.py)
- [mobsf/StaticAnalyzer/views/android/playstore.py](mobsf/StaticAnalyzer/views/android/playstore.py)
- [mobsf/StaticAnalyzer/views/android/strings.py](mobsf/StaticAnalyzer/views/android/strings.py)
- [mobsf/StaticAnalyzer/views/common/firebase.py](mobsf/StaticAnalyzer/views/common/firebase.py)
- [mobsf/StaticAnalyzer/views/ios/appstore.py](mobsf/StaticAnalyzer/views/ios/appstore.py)
- [mobsf/StaticAnalyzer/views/ios/icon_analysis.py](mobsf/StaticAnalyzer/views/ios/icon_analysis.py)
- [scripts/clean.bat](scripts/clean.bat)
- [scripts/clean.sh](scripts/clean.sh)
- [scripts/update_android_permissions.py](scripts/update_android_permissions.py)

</details>



This page describes how MobSF manages its external tool dependencies: how tools are downloaded and updated, how downloads are routed through an upstream proxy, how the integrity of all executables is verified at runtime, and how to fully reset the environment. For general infrastructure setup see page [1.1](#1.1), and for how Android dynamic analysis uses these tools in practice see page [3.1](#3.1).

---

## Overview

MobSF depends on several external binaries that are either shipped with the project, installed by setup scripts, or downloaded on demand at runtime. Tool management covers three distinct concerns:

| Concern | Mechanism | Key File(s) |
|---|---|---|
| JADX download and update | `install_jadx()` in `tools_download.py` | `mobsf/MobSF/tools_download.py` |
| Frida server download | `update_frida_server()` in `frida_server_download.py` | `mobsf/DynamicAnalyzer/views/android/frida_server_download.py` |
| Tampering detection | `EXECUTABLE_HASH_MAP` + `subprocess_hook` | `mobsf/MobSF/security.py` |
| Environment reset | `clean.sh` / `clean.bat` | `scripts/clean.sh`, `scripts/clean.bat` |

---

## JADX Download and Update

JADX is the primary Java decompiler used during Android static analysis. It is not bundled in the repository and must be downloaded on first run.

**Entry point:** `install_jadx(mobsf_home, version='1.5.0')` in [mobsf/MobSF/tools_download.py:128-166]()

**Installation path:** `{mobsf_home}/tools/jadx/jadx-{version}/`

**Source URL:** `https://github.com/skylot/jadx/releases/download/v{version}/jadx-{version}.zip`

### Installation Flow

**JADX Installation Process**

```mermaid
flowchart TD
    A["install_jadx(mobsf_home, version)"] --> B{"extract_dir exists?"}
    B -- "Yes" --> C["Log: already installed, return"]
    B -- "No" --> D["shutil.rmtree(jadx_dir)"]
    D --> E["download_file(url, tmp_zip_file)"]
    E --> F["zipfile.ZipFile.extractall → extract_dir"]
    F --> G["set_rwxr_xr_x_permission_recursively(extract_dir)"]
    G --> H["Log: installed successfully"]
    E --> I{"Download error?"}
    I -- "Yes" --> J["logger.exception, unlink tmp file"]
```

Sources: [mobsf/MobSF/tools_download.py:128-186]()

### `download_file` Proxy Resolution Order

The `download_file(url, file_path)` function [mobsf/MobSF/tools_download.py:64-125]() determines proxy settings as follows:

1. Check for system-level proxies (`http_proxy`, `https_proxy` env vars via `getproxies()`).
2. If none, check `MOBSF_UPSTREAM_PROXY_ENABLED`; if set, call `standalone_upstream_proxy()`.
3. If neither, connect directly.

SSL verification is always enabled for system proxies. For MobSF-configured proxies it is controlled by `MOBSF_UPSTREAM_PROXY_SSL_VERIFY`.

---

## Upstream Proxy Configuration

All tool downloads route through the same proxy layer, configured via environment variables. The function `standalone_upstream_proxy()` [mobsf/MobSF/tools_download.py:25-61]() reads these at download time.

| Environment Variable | Default | Purpose |
|---|---|---|
| `MOBSF_UPSTREAM_PROXY_ENABLED` | _(empty = disabled)_ | Enable upstream proxy |
| `MOBSF_UPSTREAM_PROXY_TYPE` | `http` | Proxy protocol (`http`/`https`/`socks5`) |
| `MOBSF_UPSTREAM_PROXY_IP` | `127.0.0.1` | Proxy host IP |
| `MOBSF_UPSTREAM_PROXY_PORT` | `3128` | Proxy port |
| `MOBSF_UPSTREAM_PROXY_USERNAME` | _(empty)_ | Auth username (optional) |
| `MOBSF_UPSTREAM_PROXY_PASSWORD` | _(empty)_ | Auth password (optional) |
| `MOBSF_UPSTREAM_PROXY_SSL_VERIFY` | `1` | Verify proxy SSL (`1` = verify) |

**Docker-specific behavior:** When `MOBSF_PLATFORM=docker` is set and the proxy IP is `127.0.0.1` or `localhost`, the IP is automatically rewritten to `host.docker.internal` [mobsf/MobSF/tools_download.py:37-40]().

The resulting proxy URL format is:
- Without auth: `{type}://{ip}:{port}`
- With auth: `{type}://{username}:{password}@{ip}:{port}`

---

## Frida Server Download

The Frida server binary for Android is downloaded on demand when a dynamic analysis session is started. It is architecture-specific and version-tracked.

**Entry point:** `update_frida_server(arch, version)` in [mobsf/DynamicAnalyzer/views/android/frida_server_download.py:55-80]()

**Storage location:** `settings.DWD_DIR` (the MobSF downloads directory)

**Binary naming convention:** `frida-server-{version}-android-{arch}`

**Release metadata endpoint:** `settings.FRIDA_SERVER` + `{version}` (GitHub releases API)

### Frida Server Download Flow

**Frida Server Download and Cleanup**

```mermaid
flowchart TD
    A["update_frida_server(arch, version)"] --> B{"frida_bin file exists?"}
    B -- "Yes" --> C["return True"]
    B -- "No" --> D{"is_internet_available()?"}
    D -- "No" --> E["return False"]
    D -- "Yes" --> F["upstream_proxy('https')"]
    F --> G["GET settings.FRIDA_SERVER + version"]
    G --> H{"asset name matches\nfrida-server-version-android-arch.xz?"}
    H -- "Yes" --> I["download_frida_server(url, version, fname)"]
    I --> J["LZMAFile decompress → DWD_DIR/fname"]
    J --> K["clean_up_old_binaries(DWD_DIR, version)"]
    K --> L["return True"]
    H -- "No" --> M["return False"]
    I --> N["Exception → return False"]
```

Sources: [mobsf/DynamicAnalyzer/views/android/frida_server_download.py:1-80]()

### `clean_up_old_binaries`

After a successful download, `clean_up_old_binaries(dirc, version)` [mobsf/DynamicAnalyzer/views/android/frida_server_download.py:21-31]() removes all files matching `frida-server*` in `DWD_DIR` that do **not** contain the current version string. This ensures only one version is resident at a time.

---

## Executable Hash Tampering Detection

MobSF implements runtime detection of binary tampering. At startup, SHA256 hashes are recorded for every executable MobSF may invoke. Each subsequent `subprocess.Popen` call verifies that the binary on disk matches its recorded hash.

All logic lives in [mobsf/MobSF/security.py]().

### Key Symbols

| Symbol | Type | Role |
|---|---|---|
| `EXECUTABLE_HASH_MAP` | `dict` (module-level global) | Maps file paths → SHA256 hashes, plus a `'signature'` key |
| `store_exec_hashes_at_first_run()` | function | Called at startup; populates `EXECUTABLE_HASH_MAP` |
| `get_executable_hashes()` | function | Enumerates all tracked executables and calls `generate_hashes()` |
| `generate_hashes(dirlocs)` | function | Walks directories/files in parallel using `ThreadPoolExecutor`, returns `(exec_hashes, signature)` |
| `subprocess_hook(oldfunc, *args, **kwargs)` | function | Intercepts every `subprocess.Popen` call |
| `init_exec_hooks()` | function | Wraps `subprocess.Popen` with `subprocess_hook` via `wrap_function()` |
| `wrap_function(oldfunction, newfunction)` | function | `functools.wraps`-based decorator factory |

### Executables Tracked

**Executable Hash Map: What Gets Tracked**

```mermaid
flowchart LR
    GEH["get_executable_hashes()"] --> DIR1["DynamicAnalyzer/tools/ (dir)"]
    GEH --> DIR2["StaticAnalyzer/tools/ (dir)"]
    GEH --> DIR3["DOWNLOADED_TOOLS_DIR (dir, includes JADX)"]
    GEH --> FILE1["manage.py"]
    GEH --> AAPT["find_aapt('aapt'), find_aapt('aapt2')"]
    GEH --> SYSBINS["System bins via which()\n(adb, wkhtmltopdf, httptools, mitmdump, etc.)"]
    GEH --> USERBINS["User-defined settings:\nJADX_BINARY, BACKSMALI_BINARY,\nVD2SVG_BINARY, APKTOOL_BINARY,\nADB_BINARY, JTOOL_BINARY,\nCLASSDUMP_BINARY, BUNDLE_TOOL, etc."]
    GEH --> RUNT["sys.executable (Python)\nget_adb(), find_java_binary()"]
    GEH --> GH["generate_hashes(dirlocs)"]
    GH --> HM["EXECUTABLE_HASH_MAP\n{path: sha256, 'signature': hash_of_hashes}"]
```

Sources: [mobsf/MobSF/security.py:68-146]()

### `subprocess_hook` Logic

Every call to `subprocess.Popen` passes through `subprocess_hook`. The check sequence is:

1. Extract the primary executable (`exec1`) from args — resolves to an absolute path via `which()` if needed.
2. If the command includes a `.jar` file, extract it as `exec2`.
3. If `exec1` is in `EXECUTABLE_HASH_MAP`: recompute `sha256(exec1)` and compare. Mismatch → raise `Exception`.
4. If `exec2` is in the map: same check.
5. If neither is found in the map (unknown binary): recompute the full `signature` hash over all tracked files and compare to `EXECUTABLE_HASH_MAP['signature']`. Mismatch → raise `Exception`.

**Tampering Detection Decision Flow**

```mermaid
flowchart TD
    SP["subprocess.Popen call (intercepted)"] --> EX["resolve exec1 (primary binary)\nresolve exec2 (.jar if present)"]
    EX --> C1{"exec1 in\nEXECUTABLE_HASH_MAP?"}
    C1 -- "Yes" --> V1{"sha256(exec1) ==\nstored hash?"}
    V1 -- "Yes" --> C2{"exec2 in\nEXECUTABLE_HASH_MAP?"}
    V1 -- "No" --> ERR1["raise Exception:\nExecutable Tampering Detected"]
    C2 -- "Yes" --> V2{"sha256(exec2) ==\nstored hash?"}
    V2 -- "Yes" --> OK["call original Popen"]
    V2 -- "No" --> ERR2["raise Exception:\nJAR Tampering Detected"]
    C2 -- "No" --> OK
    C1 -- "No (unknown binary)" --> SIG["recompute full signature\nget_executable_hashes()"]
    SIG --> VS{"new_signature ==\nEXECUTABLE_HASH_MAP['signature']?"}
    VS -- "Yes" --> OK
    VS -- "No" --> ERR3["raise Exception:\nExecutable/Library Tampering Detected"]
```

Sources: [mobsf/MobSF/security.py:162-206]()

### Files Excluded from Hashing

The `_SKIP` list [mobsf/MobSF/security.py:28-30]() excludes non-executable file types from directory walks:

```python
_SKIP = ['.pyc', '.js', '.json', '.txt', '.md']
```

---

## Environment Reset

Two scripts are provided to fully reset a MobSF installation to a clean state. Running them deletes all scan data, uploaded files, generated files, migrations, and the `~/.MobSF` data directory.

> **Warning:** These operations are irreversible. All scan history and uploaded apps will be lost.

### `scripts/clean.sh` (Unix/macOS)

[scripts/clean.sh:1-47]()

What it removes:

| Target | Path |
|---|---|
| Uploads | `mobsf/uploads/*` |
| Downloads | `mobsf/downloads/*` |
| Migrations | `mobsf/StaticAnalyzer/migrations/*`, `mobsf/DynamicAnalyzer/migrations/*`, `mobsf/MobSF/migrations/*` |
| Python cache | `**/*.pyc`, `**/__pycache__/` |
| Log file | `mobsf/debug.log` |
| Decompiled classes | `./classes*` |
| SQLite database | `mobsf/db.sqlite3` |
| Secret key file | `mobsf/secret` |
| MobSF home | `~/.MobSF/` |

**Usage:**

```
./scripts/clean.sh
```

The script prompts for confirmation unless invoked as `./scripts/clean.sh y`.

### `scripts/clean.bat` (Windows)

[scripts/clean.bat:1-35]()

Performs the same operations as `clean.sh` using Windows commands. Must be invoked as:

```
scripts\clean.bat y
```

The `y` argument is required to trigger deletion (there is no interactive prompt).

In addition to the Unix targets, it also removes `%UserProfile%\MobSF\` and `mobsf\setup_done.txt`.

---

## Component Relationships

**Tool Management: Module and Call Graph**

```mermaid
flowchart TD
    subgraph "Startup (init)"
        SER["store_exec_hashes_at_first_run()"]
        IEH["init_exec_hooks()"]
        SER --> EHMAP["EXECUTABLE_HASH_MAP (global dict)"]
        IEH --> SPW["subprocess.Popen (monkey-patched)"]
    end

    subgraph "tools_download.py"
        IJ["install_jadx(mobsf_home, version)"]
        DF["download_file(url, file_path)"]
        SUP["standalone_upstream_proxy()"]
        IJ --> DF
        DF --> SUP
    end

    subgraph "frida_server_download.py"
        UFS["update_frida_server(arch, version)"]
        DFS["download_frida_server(url, version, fname)"]
        CUB["clean_up_old_binaries(dirc, version)"]
        UFS --> DFS
        DFS --> CUB
    end

    subgraph "security.py"
        GEH["get_executable_hashes()"]
        GH["generate_hashes(dirlocs)"]
        SH["subprocess_hook(oldfunc, ...)"]
        SER --> GEH
        GEH --> GH
        GH --> EHMAP
        SPW --> SH
        SH --> EHMAP
    end

    IJ -.->|"adds to DOWNLOADED_TOOLS_DIR"| GEH
    UFS -.->|"adds to DWD_DIR"| EHMAP
```

Sources: [mobsf/MobSF/tools_download.py](), [mobsf/DynamicAnalyzer/views/android/frida_server_download.py](), [mobsf/MobSF/security.py]()