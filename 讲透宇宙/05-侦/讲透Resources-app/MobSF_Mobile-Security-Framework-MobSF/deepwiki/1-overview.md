<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · page 1 Overview · fetched 2026-11-16 -->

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

