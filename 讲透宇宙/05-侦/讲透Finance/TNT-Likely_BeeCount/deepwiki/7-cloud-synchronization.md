<!-- source: DeepWiki mcp.deepwiki.com · repo TNT-Likely/BeeCount · page 7 Cloud Synchronization · fetched 2026-11-12 -->

# Cloud Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/data/repositories/category_repository.dart](lib/data/repositories/category_repository.dart)
- [lib/data/repositories/cloud/cloud_category_repository.dart](lib/data/repositories/cloud/cloud_category_repository.dart)
- [lib/data/repositories/cloud/cloud_repository.dart](lib/data/repositories/cloud/cloud_repository.dart)
- [lib/data/repositories/local/local_category_repository.dart](lib/data/repositories/local/local_category_repository.dart)
- [lib/data/repositories/local/local_repository.dart](lib/data/repositories/local/local_repository.dart)
- [lib/l10n/app_en.arb](lib/l10n/app_en.arb)
- [lib/l10n/app_localizations.dart](lib/l10n/app_localizations.dart)
- [lib/l10n/app_localizations_en.dart](lib/l10n/app_localizations_en.dart)
- [lib/l10n/app_localizations_zh.dart](lib/l10n/app_localizations_zh.dart)
- [lib/l10n/app_zh.arb](lib/l10n/app_zh.arb)
- [lib/l10n/app_zh_TW.arb](lib/l10n/app_zh_TW.arb)

</details>



## Purpose and Scope

This document describes BeeCount's multi-provider cloud synchronization system, which enables users to back up and sync their financial data across multiple devices while maintaining data sovereignty. The system supports four cloud backend types: Supabase, WebDAV, iCloud Drive, and S3-compatible storage.

For information about the underlying data repository pattern that enables cloud sync, see [Data Layer](#4). For details about configuration export/import functionality, see [Configuration Export and Import](#4.4).

## Architecture Overview

BeeCount implements an **offline-first architecture** where all data operations occur locally first, then optionally sync to cloud backends. The system uses a repository abstraction layer that allows runtime switching between local and cloud data access modes through an `AppMode` flag.

### Repository Abstraction Pattern

```mermaid
graph TB
    subgraph "Application Layer"
        UI["UI Components<br/>(Pages, Widgets)"]
        Providers["Riverpod Providers<br/>(database_providers)"]
    end
    
    subgraph "Repository Abstraction"
        BaseRepo["BaseRepository<br/>(Abstract Interface)"]
        AppModeSwitch{"AppMode Flag<br/>runtime switch"}
    end
    
    subgraph "Local Implementation"
        LocalRepo["LocalRepository"]
        BeeDB["BeeDatabase<br/>(Drift/SQLite)"]
    end
    
    subgraph "Cloud Implementation"
        CloudRepo["CloudRepository"]
        SupabaseProvider["SupabaseProvider"]
        WebDAVService["WebDAV Service"]
        ICloudService["iCloud Service"]
        S3Service["S3 Service"]
    end
    
    subgraph "Sync Management"
        SyncManager["TransactionsSyncManager"]
        SyncStatus["Sync Status Logic<br/>(8 states)"]
    end
    
    UI --> Providers
    Providers --> BaseRepo
    BaseRepo --> AppModeSwitch
    
    AppModeSwitch -->|"local mode"| LocalRepo
    AppModeSwitch -->|"cloud mode"| CloudRepo
    
    LocalRepo --> BeeDB
    CloudRepo --> SupabaseProvider
    CloudRepo -.alternative.-> WebDAVService
    CloudRepo -.alternative.-> ICloudService
    CloudRepo -.alternative.-> S3Service
    
    LocalRepo <-.bidirectional sync.-> SyncManager
    CloudRepo <-.bidirectional sync.-> SyncManager
    SyncManager --> SyncStatus
```

**Sources:** [lib/data/repositories/base_repository.dart](), [lib/data/repositories/local/local_repository.dart:1-46](), [lib/data/repositories/cloud/cloud_repository.dart:1-30]()

### Core Components

| Component | Type | Purpose | File Location |
|-----------|------|---------|---------------|
| `BaseRepository` | Abstract Interface | Defines all data operations | `lib/data/repositories/base_repository.dart` |
| `LocalRepository` | Concrete Class | Drift/SQLite implementation | `lib/data/repositories/local/local_repository.dart` |
| `CloudRepository` | Concrete Class | Cloud provider implementation | `lib/data/repositories/cloud/cloud_repository.dart` |
| `SupabaseProvider` | Service | Supabase backend integration | `flutter_cloud_sync_supabase` package |
| `TransactionsSyncManager` | Service | Background sync orchestration | Referenced in sync logic |
| `AppMode` | Configuration | Runtime repository selection | Settings and providers |

**Sources:** [lib/data/repositories/local/local_repository.dart:15-46](), [lib/data/repositories/cloud/cloud_repository.dart:15-30]()

### Repository Interface Coverage

Both `LocalRepository` and `CloudRepository` implement the complete `BaseRepository` interface, ensuring feature parity across sync modes. The interface includes:

- **Ledger operations**: Create, read, update, delete ledgers; get statistics
- **Transaction operations**: CRUD operations, batch inserts, filtering, watching changes
- **Category operations**: Hierarchical management, migration, icon management
- **Account operations**: Balance tracking, transaction associations
- **Statistics operations**: Aggregations, trend analysis, period summaries
- **Budget operations**: Budget tracking and monitoring
- **Tag operations**: Multi-tag support for transactions
- **Attachment operations**: File associations with transactions

**Sources:** [lib/data/repositories/local/local_repository.dart:48-295](), [lib/data/repositories/cloud/cloud_repository.dart:32-387]()

## Multi-Provider Architecture

BeeCount's cloud sync system abstracts cloud storage operations behind a common interface, allowing users to choose their preferred backend while maintaining consistent application behavior.

### Provider Selection Flow

```mermaid
graph LR
    Start["User Opens Cloud Settings"]
    Start --> SelectType{"Select Cloud Type"}
    
    SelectType -->|"Local Storage"| LocalMode["AppMode: local<br/>No cloud sync"]
    SelectType -->|"Supabase"| SupabaseConfig["Configure Supabase<br/>URL + Anon Key"]
    SelectType -->|"WebDAV"| WebDAVConfig["Configure WebDAV<br/>URL + Credentials"]
    SelectType -->|"iCloud Drive"| ICloudConfig["iOS Only<br/>Zero Config"]
    SelectType -->|"S3 Protocol"| S3Config["Configure S3<br/>Endpoint + Keys"]
    
    SupabaseConfig --> TestConn["Test Connection"]
    WebDAVConfig --> TestConn
    S3Config --> TestConn
    ICloudConfig --> ApplyConfig["Apply Configuration"]
    
    TestConn --> TestResult{"Test Result"}
    TestResult -->|"Success"| ApplyConfig
    TestResult -->|"Failure"| ShowError["Show Error Message"]
    ShowError --> SelectType
    
    ApplyConfig --> SwitchMode["Switch AppMode to cloud"]
    LocalMode --> KeepLocal["Keep AppMode local"]
    
    SwitchMode --> EnableSync["Enable Background Sync"]
    KeepLocal --> DisableSync["Disable Background Sync"]
```

**Sources:** [lib/l10n/app_zh.arb:879-934]()

### Cloud Service Configuration Strings

The application provides localized configuration UI for each cloud backend:

| Cloud Type | Configuration Fields | Localization Keys |
|------------|---------------------|-------------------|
| **Supabase** | URL, Anon Key, Bucket Name | `cloudSupabaseUrlLabel`, `cloudAnonKeyLabel`, `cloudSupabaseBucketLabel` |
| **WebDAV** | Server URL, Username, Password, Remote Path | `cloudWebdavUrlLabel`, `cloudWebdavUsernameLabel`, `cloudWebdavPasswordLabel` |
| **S3** | Endpoint, Region, Access Key, Secret Key, Bucket | `cloudS3EndpointLabel`, `cloudS3RegionLabel`, `cloudS3AccessKeyLabel`, `cloudS3SecretKeyLabel`, `cloudS3BucketLabel` |
| **iCloud Drive** | None (auto-configured on iOS) | Platform-specific implementation |

**Sources:** [lib/l10n/app_zh.arb:882-909](), [lib/l10n/app_en.arb:650-680]()

### AppMode Switching Logic

When users switch cloud providers, the application:

1. **Validates Configuration**: Tests connection before switching
2. **Logs Out**: Clears current cloud session if switching from another cloud provider
3. **Updates AppMode**: Modifies the repository selection flag
4. **Reloads Data**: Refreshes Riverpod providers to use new repository
5. **Notifies User**: Displays confirmation with localized message (`cloudSwitchedTo`)

**Sources:** [lib/l10n/app_zh.arb:920-934]()

## Supabase Integration

Supabase serves as the primary cloud backend, offering a complete backend-as-a-service solution with PostgreSQL database, authentication, real-time subscriptions, and object storage.

### Authentication Flow

```mermaid
graph TD
    LoginPage["Login/Signup Page"]
    LoginPage --> EmailInput["Enter Email + Password"]
    
    EmailInput --> ValidateInput{"Validate Input"}
    ValidateInput -->|"Invalid"| ShowError["Show Error:<br/>authErrorEmailInvalid<br/>authPasswordRequirementShort"]
    ShowError --> EmailInput
    
    ValidateInput -->|"Valid"| SubmitAction{"User Action"}
    SubmitAction -->|"Login"| LoginAPI["supabase.auth.signInWithPassword"]
    SubmitAction -->|"Signup"| SignupAPI["supabase.auth.signUp"]
    
    LoginAPI --> LoginResult{"Login Result"}
    LoginResult -->|"Success"| StoreSession["Store Session"]
    LoginResult -->|"Invalid Credentials"| ShowLoginError["authErrorInvalidCredentials"]
    LoginResult -->|"Email Not Confirmed"| ShowNotConfirmed["authErrorEmailNotConfirmed"]
    LoginResult -->|"Rate Limit"| ShowRateLimit["authErrorRateLimit"]
    
    SignupAPI --> SignupResult{"Signup Result"}
    SignupResult -->|"Success"| SendVerification["Send Verification Email"]
    SignupResult -->|"Email Exists"| ShowEmailExists["authErrorEmailExists"]
    SignupResult -->|"Weak Password"| ShowWeakPassword["authErrorWeakPassword"]
    
    SendVerification --> ShowVerificationMsg["authVerificationEmailSent"]
    ShowVerificationMsg --> WaitVerification["User Verifies Email"]
    
    WaitVerification --> LoginPage
    StoreSession --> EnableCloudSync["Enable Cloud Sync Features"]
    
    ShowLoginError --> LoginPage
    ShowNotConfirmed --> ResendOption["authResendVerification"]
    ResendOption --> SendVerification
```

**Sources:** [lib/l10n/app_zh.arb:939-986]()

### Supabase Configuration

Users configure Supabase by providing:

1. **Supabase URL** (`cloudSupabaseUrlLabel`): Project URL in format `https://xxx.supabase.co`
2. **Anon Key** (`cloudAnonKeyLabel`): Public anonymous key for client-side operations
3. **Storage Bucket** (`cloudSupabaseBucketLabel`): Optional bucket name, defaults to `beecount-backups`

The system validates configuration by testing connectivity with the `cloudTest` action before allowing the switch.

**Sources:** [lib/l10n/app_zh.arb:882-909](), [lib/l10n/app_en.arb:650-658]()

### Row Level Security (RLS)

Supabase uses PostgreSQL Row Level Security to ensure users can only access their own data. The implementation follows this pattern:

- Each table includes a `user_id` column referencing the authenticated user
- RLS policies restrict SELECT, INSERT, UPDATE, DELETE operations to rows where `user_id = auth.uid()`
- Anonymous key allows client-side operations while RLS enforces data isolation
- Authentication state determines data visibility

**Sources:** Referenced in cloud repository implementation patterns

### Real-time Subscriptions

The `CloudRepository` implementations support real-time updates through Supabase's real-time channels:

```mermaid
graph LR
    UI["UI Components"]
    Provider["Riverpod StreamProvider"]
    CloudRepo["CloudRepository"]
    Supabase["SupabaseProvider.stream()"]
    RealtimeChannel["Supabase Realtime Channel"]
    
    UI -->|"watches"| Provider
    Provider -->|"subscribes"| CloudRepo
    CloudRepo -->|"creates stream"| Supabase
    Supabase -->|"listens to"| RealtimeChannel
    
    RealtimeChannel -.->|"INSERT/UPDATE/DELETE"| Supabase
    Supabase -.->|"emits changes"| CloudRepo
    CloudRepo -.->|"updates stream"| Provider
    Provider -.->|"rebuilds"| UI
```

For example, `watchLedgers()` creates a stream that automatically updates when ledger data changes:

**Sources:** [lib/data/repositories/cloud/cloud_repository.dart:37]()

### Storage Bucket Operations

Supabase Storage provides object storage for attachments and backups:

- **Bucket Creation**: Automatically created on first use with configured name
- **File Upload**: Attachments uploaded with transaction associations
- **File Download**: Retrieved by file path for display
- **RLS Policies**: Storage bucket inherits user-based access restrictions

**Sources:** [lib/l10n/app_zh.arb:908-909]()

### Authentication Error Handling

The system provides detailed error messages for authentication failures:

| Error Scenario | Localization Key | User Action |
|----------------|------------------|-------------|
| Invalid email format | `authErrorEmailInvalid` | Correct email format |
| Weak password | `authErrorWeakPassword` | Use letters + numbers, 6+ chars |
| Email exists | `authErrorEmailExists` | Login or reset password |
| Email not verified | `authErrorEmailNotConfirmed` | Check email, click verification link |
| Invalid credentials | `authErrorInvalidCredentials` | Verify email/password |
| Rate limit exceeded | `authErrorRateLimit` | Wait before retrying |

**Sources:** [lib/l10n/app_zh.arb:954-986](), [lib/l10n/app_en.arb:719-742]()

## WebDAV, iCloud, and S3 Providers

### WebDAV Configuration

WebDAV support enables self-hosted cloud sync through services like Nextcloud, ownCloud, or NAS devices:

**Configuration Parameters:**

| Field | Localization Key | Example Value | Purpose |
|-------|------------------|---------------|---------|
| Server URL | `cloudWebdavUrlLabel` | `https://dav.jianguoyun.com/dav/` | WebDAV endpoint |
| Username | `cloudWebdavUsernameLabel` | User's account name | Authentication |
| Password | `cloudWebdavPasswordLabel` | User's password | Authentication |
| Remote Path | `cloudWebdavPathHint` | `/BeeCount` | Data storage directory |

**Use Cases:**
- Self-hosted Nextcloud or ownCloud instances
- NAS devices with WebDAV support (Synology, QNAP)
- Third-party WebDAV services (坚果云 in China)

**Sources:** [lib/l10n/app_zh.arb:890-894](), [lib/l10n/app_en.arb:661-665]()

### iCloud Drive Integration

iCloud Drive provides zero-configuration cloud sync for iOS devices:

**Characteristics:**
- **Platform**: iOS only (not available on Android)
- **Configuration**: Automatic when user is signed into iCloud
- **Location**: App-specific container in iCloud Drive
- **Access**: Managed through iOS iCloud settings
- **Privacy**: Data isolated per Apple ID

**Implementation Notes:**
- Uses iOS native `FileManager` iCloud container APIs
- No manual configuration required in app settings
- Automatically syncs when device is connected to Wi-Fi
- Subject to iCloud storage quota limits

**Sources:** Diagram references and platform-specific implementation

### S3 Protocol Support

S3-compatible storage enables flexible cloud deployment options:

**Configuration Parameters:**

| Field | Localization Key | Example Value | Purpose |
|-------|------------------|---------------|---------|
| Endpoint | `cloudS3EndpointLabel` | `s3.amazonaws.com` | S3 API endpoint |
| Region | `cloudS3RegionLabel` | `us-east-1` | AWS region (optional) |
| Access Key | `cloudS3AccessKeyLabel` | Access key ID | Authentication |
| Secret Key | `cloudS3SecretKeyLabel` | Secret access key | Authentication |
| Bucket | `cloudS3BucketLabel` | `beecount-data` | Storage bucket name |
| Use HTTPS | `cloudS3UseSSLLabel` | true/false | Enable SSL/TLS |
| Port | `cloudS3PortLabel` | Optional | Custom port number |

**Compatible Services:**
- **AWS S3**: Amazon's object storage
- **Cloudflare R2**: Zero egress fees
- **MinIO**: Self-hosted S3-compatible storage
- **Alibaba Cloud OSS**: With S3 compatibility mode
- **Other S3-compatible providers**

**Sources:** [lib/l10n/app_zh.arb:895-907](), [lib/l10n/app_en.arb:666-678]()

## Sync Operations and Status

### Sync Status States

The sync system tracks 8 distinct states to provide clear feedback about data synchronization:

```mermaid
stateDiagram-v2
    [*] --> NotLoggedIn: App starts in cloud mode
    
    NotLoggedIn --> NotConfigured: User configures cloud<br/>but not authenticated
    NotConfigured --> NotLoggedIn: User logs in
    NotConfigured --> NoRemote: User authenticates
    NotLoggedIn --> NoRemote: User authenticates
    
    NoRemote --> InSync: First upload completes
    NoRemote --> CloudNewer: Cloud has data,<br/>local is empty
    
    InSync --> LocalNewer: Local transactions added
    InSync --> CloudNewer: Cloud updated from<br/>another device
    InSync --> Different: Conflict detected
    
    LocalNewer --> InSync: Upload completes
    CloudNewer --> InSync: Download & merge completes
    Different --> InSync: Manual resolution
    
    NotLoggedIn --> Error: Authentication fails
    NotConfigured --> Error: Configuration invalid
    InSync --> Error: Network/server error
    LocalNewer --> Error: Upload fails
    CloudNewer --> Error: Download fails
    
    Error --> NotLoggedIn: Fix auth issue
    Error --> NotConfigured: Fix config
    Error --> InSync: Retry succeeds
```

**State Definitions:**

| State | Localization Key | Meaning | User Action |
|-------|------------------|---------|-------------|
| **Not Logged In** | `mineSyncNotLoggedIn` | Cloud mode active but no authentication | Login or switch to local mode |
| **Not Configured** | `mineSyncNotConfigured` | Cloud provider not configured | Configure cloud settings |
| **No Remote** | `mineSyncNoRemote` | Authenticated but no cloud backup exists | Upload local data |
| **In Sync** | `mineSyncInSync`, `mineSyncInSyncSimple` | Local and cloud data match (shows count) | None required |
| **Local Newer** | `mineSyncLocalNewer`, `mineSyncLocalNewerSimple` | Local has newer transactions | Upload to cloud |
| **Cloud Newer** | `mineSyncCloudNewer`, `mineSyncCloudNewerSimple` | Cloud has newer transactions | Download and merge |
| **Different** | `mineSyncDifferent` | Data diverged, needs resolution | Manual sync/merge |
| **Error** | `mineSyncError` | Failed to determine status | Check connection/config |

**Sources:** [lib/l10n/app_zh.arb:1221-1258](), [lib/l10n/app_en.arb:813-848]()

### Sync Operations

#### Upload Operation

```mermaid
graph TD
    UserAction["User Triggers Upload<br/>(mineUploadTitle)"]
    CheckAuth{"Check Authentication"}
    CheckAuth -->|"Not Logged In"| ShowAuthError["mineUploadNeedLogin"]
    CheckAuth -->|"Logged In"| CheckMode{"Check AppMode"}
    
    CheckMode -->|"Local Mode"| ShowModeError["mineUploadNeedCloudService"]
    CheckMode -->|"Cloud Mode"| StartUpload["Start Upload Process<br/>(mineUploadInProgress)"]
    
    StartUpload --> GetLocalData["Fetch All Local Transactions"]
    GetLocalData --> PreparePayload["Prepare Sync Payload"]
    PreparePayload --> UploadToCloud["CloudRepository.insertTransactionsBatch"]
    
    UploadToCloud --> UploadResult{"Upload Result"}
    UploadResult -->|"Success"| ShowSuccess["mineUploadSuccess<br/>mineUploadSuccessMessage"]
    UploadResult -->|"Failure"| ShowError["Show Error Message"]
    
    ShowSuccess --> RefreshStatus["Refresh Sync Status"]
    RefreshStatus --> UpdateUI["Update UI to 'In Sync'"]
```

**Sources:** [lib/l10n/app_zh.arb:1528-1535](), [lib/l10n/app_en.arb:869-876]()

#### Download Operation

```mermaid
graph TD
    UserAction["User Triggers Download<br/>(mineDownloadTitle)"]
    CheckMode{"Check AppMode"}
    CheckMode -->|"Local Mode"| ShowError["mineDownloadNeedCloudService"]
    CheckMode -->|"Cloud Mode"| FetchCloud["Fetch Cloud Transactions"]
    
    FetchCloud --> CompareData["Compare with Local Data"]
    CompareData --> MergeLogic{"Merge Strategy"}
    
    MergeLogic -->|"New Records"| InsertNew["Insert New Transactions"]
    MergeLogic -->|"Conflicts"| ResolveConflict["Conflict Resolution<br/>(newest wins)"]
    
    InsertNew --> BatchInsert["LocalRepository.insertTransactionsBatch"]
    ResolveConflict --> BatchInsert
    
    BatchInsert --> DownloadResult{"Download Result"}
    DownloadResult -->|"Success"| ShowResult["mineDownloadResult<br/>(inserted count)"]
    DownloadResult -->|"Failure"| ShowErrorMsg["Show Error Message"]
    
    ShowResult --> MarkComplete["mineDownloadComplete"]
    MarkComplete --> RefreshUI["Refresh Transaction List"]
```

**Sources:** [lib/l10n/app_zh.arb:1536-1539](), [lib/l10n/app_en.arb:877-880]()

### Background Auto-Sync

When enabled, the auto-sync feature automatically uploads new transactions to the cloud:

**Configuration:**
- **Toggle**: `mineAutoSyncTitle` - "自动同步账本"
- **Description**: `mineAutoSyncSubtitle` - "记账后自动上传到云端"
- **Requirement**: Must be logged in (`mineAutoSyncNeedLogin`)

**Behavior:**
1. After creating/updating a transaction, check if auto-sync is enabled
2. If enabled and in cloud mode, trigger background upload
3. Upload happens asynchronously without blocking UI
4. Show notification on success/failure

**Sources:** [lib/l10n/app_zh.arb:1547-1549](), [lib/l10n/app_en.arb:887-889]()

### Sync Status Detail View

Users can view detailed sync information through `mineSyncDetailTitle`:

**Displayed Information:**

| Field | Localization Key | Data Source |
|-------|------------------|-------------|
| Local record count | `mineSyncLocalRecords` | `LocalRepository.transactionCount()` |
| Cloud record count | `mineSyncCloudRecords` | `CloudRepository.transactionCount()` |
| Cloud latest transaction time | `mineSyncCloudLatest` | Max `happened_at` from cloud |
| Local data fingerprint | `mineSyncLocalFingerprint` | Hash of local transaction IDs |
| Cloud data fingerprint | `mineSyncCloudFingerprint` | Hash of cloud transaction IDs |
| Status explanation | `mineSyncMessage` | Human-readable sync state |

**Sources:** [lib/l10n/app_zh.arb:1261-1266](), [lib/l10n/app_en.arb:849-854]()

### Conflict Resolution Strategy

When `mineSyncDifferent` state is detected, the system follows this resolution approach:

1. **Detect Conflict**: Fingerprints don't match but counts differ
2. **User Notification**: Display "本地与云端不同步" status
3. **Manual Intervention**: User chooses to upload or download
4. **Merge Operation**: Combine datasets using transaction `id` as key
5. **Duplicate Handling**: Keep transaction with latest `updated_at` timestamp
6. **Status Update**: Transition to `InSync` after successful merge

**Sources:** [lib/l10n/app_zh.arb:1255]()

### Multi-Device Sync Warning

The system displays a warning about multi-device limitations:

**Warning Messages:**
- **Title**: `cloudMultiDeviceWarningTitle` - "多设备同步提示"
- **Message**: `cloudMultiDeviceWarningMessage` - Current limitations of concurrent editing
- **Detail**: `cloudMultiDeviceWarningDetail` - Step-by-step migration guide

**Current Behavior:**
1. **Device A** creates/edits transactions and uploads to cloud
2. **Device B** must first clear all local ledgers
3. **Device B** downloads latest data from cloud
4. Cannot simultaneously edit same ledger on multiple devices

**Future Enhancement**: True multi-device collaborative editing with operational transforms or CRDTs

**Sources:** [lib/l10n/app_zh.arb:886-889](), [lib/l10n/app_en.arb:657-660]()

### Logout and Session Management

**Logout Flow:**

```mermaid
graph LR
    UserAction["User Clicks Logout"]
    Confirm["Show Confirmation<br/>mineLogoutConfirmTitle"]
    Confirm --> UserDecision{"User Decision"}
    
    UserDecision -->|"Cancel"| CloseDialog["Close Dialog"]
    UserDecision -->|"Confirm"| ClearSession["Clear Supabase Session"]
    
    ClearSession --> ClearLocalAuth["Clear Stored Credentials"]
    ClearLocalAuth --> SwitchToLocal["Switch to Local Mode"]
    SwitchToLocal --> UpdateUI["Update Status to<br/>mineLogoutSubtitle"]
```

**Impact of Logout:**
- Cloud sync becomes unavailable
- App continues working in local-only mode
- Local data remains intact
- Can re-login anytime to restore cloud sync

**Sources:** [lib/l10n/app_zh.arb:1544-1546](), [lib/l10n/app_en.arb:884-886]()

### Remember Account Feature

Supabase mode supports credential storage for convenience:

- **Toggle**: `authRememberAccount` - "记住账号密码"
- **Description**: `authRememberAccountHint` - "下次登录时自动填充（仅Supabase）"
- **Storage**: Credentials encrypted in secure storage (Keychain/Keystore)
- **Scope**: Only available for Supabase, not WebDAV/S3

**Sources:** [lib/l10n/app_zh.arb:910-911](), [lib/l10n/app_en.arb:683-684]()

## Ledger Management in Cloud Mode

### Cloud Ledger Download

```mermaid
graph TD
    ViewLedgers["View Ledger Management"]
    SwitchTab["Switch to 'Cloud Ledgers' Tab<br/>(ledgersRemote)"]
    
    ViewLedgers --> SwitchTab
    SwitchTab --> FetchRemote["Fetch Cloud Ledgers"]
    
    FetchRemote --> DisplayList["Display Remote Ledgers"]
    DisplayList --> UserAction{"User Action"}
    
    UserAction -->|"Download Single"| ConfirmDownload["Show Confirmation<br/>ledgersDownloadMessage"]
    UserAction -->|"Restore All"| ConfirmBatch["Show Confirmation<br/>ledgersRestoreAllMessage"]
    
    ConfirmDownload --> DownloadLedger["Download Ledger<br/>(ledgersDownloading)"]
    ConfirmBatch --> BatchDownload["Batch Restore<br/>(ledgersRestoring)"]
    
    DownloadLedger --> DownloadResult{"Result"}
    DownloadResult -->|"Success"| ShowSuccess["ledgersDownloadSuccess"]
    DownloadResult -->|"Failure"| ShowError["Show Error"]
    
    BatchDownload --> BatchResult["ledgersRestoreComplete<br/>ledgersRestoreResult"]
```

**Sources:** [lib/l10n/app_zh.arb:544-616](), [lib/l10n/app_en.arb:387-441]()

### Local vs Cloud Ledger Distinction

The ledger management UI distinguishes between:

| Tab | Localization Key | Description |
|-----|------------------|-------------|
| **Local Ledgers** | `ledgersLocal` | Ledgers stored on device |
| **Cloud Ledgers** | `ledgersRemote` | Ledgers available in cloud but not downloaded |

Users can delete local ledgers while preserving cloud backups using `ledgersDeleteLocal` action.

**Sources:** [lib/l10n/app_zh.arb:544-548](), [lib/l10n/app_en.arb:387-391]()

## Security and Privacy

### Data Sovereignty

BeeCount's multi-provider architecture ensures users maintain control over their data:

- **Self-Hosted Options**: WebDAV, MinIO allow complete self-hosting
- **Provider Choice**: Users select backend based on trust and requirements
- **Local-First**: All operations work offline, cloud is optional
- **Encryption**: Data encrypted in transit (HTTPS/TLS)
- **No Vendor Lock-in**: Can export data and switch providers

### Authentication Security

**Supabase Authentication:**
- JWT-based session tokens with expiration
- Password requirements enforced (`authPasswordRequirementShort`)
- Email verification required before first login
- Rate limiting prevents brute force attacks

**WebDAV/S3 Authentication:**
- Credentials stored in secure device storage
- HTTPS required for credential transmission
- Optional port configuration for custom deployments

**Sources:** [lib/l10n/app_zh.arb:943-962]()

### Row Level Security (RLS)

Supabase RLS ensures:
- Users can only access their own transactions, ledgers, categories
- Database-level enforcement, not just application-level
- Prevents data leakage even if client is compromised
- Anonymous key safe to embed in app because RLS restricts access

**Sources:** Referenced in Supabase integration patterns

---

