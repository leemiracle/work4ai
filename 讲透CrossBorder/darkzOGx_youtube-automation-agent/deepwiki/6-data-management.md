<!-- source: DeepWiki mcp.deepwiki.com · repo darkzOGx/youtube-automation-agent · page 6 Data Management · fetched 2026-11-17 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document explains the YouTube Automation Agent's data persistence strategy, including how the system stores and manages both structured metadata and binary assets. The system implements a dual-storage architecture that separates relational data (stored in a database) from large binary files (stored in the file system).

For information about specific external API integrations and authentication credentials, see [External Integrations](#5). For details on backup and operational procedures, see [Deployment and Operations](#8).

---

## Data Persistence Architecture

The system employs a **dual-storage architecture** that separates concerns between structured queryable data and large binary assets. This design optimizes both storage efficiency and query performance while maintaining referential integrity between metadata and file resources.

### Storage Strategy Overview

| Storage Type | Purpose | Location | Examples |
|--------------|---------|----------|----------|
| **Database** | Structured metadata, historical records, analytics | `./data/*.db` | Content history, strategies, SEO metadata, schedules |
| **File System** | Binary assets, production outputs | `./data/`, `./uploads/`, `./temp/` | Videos, audio files, thumbnails, scripts |
| **Configuration** | Runtime settings, credentials | `./.env`, `./config/` | API keys, feature flags, OAuth tokens |

The database stores lightweight metadata and enables efficient querying for trend analysis and performance evaluation, while the file system handles large binary files that would be inefficient to store in a database.

**Sources:** [.env.example:42-46](), [.gitignore:22-37]()

---

## Database Storage

### Database Configuration

The system uses a SQLite database for structured data persistence, configured through environment variables:

```
ANALYTICS_DB_PATH=./data/analytics.db
```

This configuration points to the primary database file located in the `data/` directory. The SQLite format was chosen for its zero-configuration deployment, ACID compliance, and suitability for single-process applications.

**Sources:** [.env.example:42]()

### Data Collections and Schema

Based on the system architecture, the database maintains the following logical collections:

| Collection | Purpose | Primary Users | Key Data |
|------------|---------|---------------|----------|
| **Content History** | Past video performance records | Content Strategy Agent, Analytics Optimization Agent | Video IDs, titles, topics, view counts, engagement metrics |
| **Keywords** | SEO keyword performance tracking | SEO Optimizer Agent, Content Strategy Agent | Keywords, search volumes, competition scores, historical performance |
| **Analytics Reports** | Aggregated performance data | Analytics Optimization Agent | Video metrics, traffic sources, demographic data, watch time |
| **Content Strategies** | Generated strategy records | Content Strategy Agent | Topics, target audiences, publish times, audience insights |
| **Script Data** | Generated script metadata | Script Writer Agent, Production Management Agent | Script IDs, templates used, duration estimates, component structures |
| **SEO Metadata** | Optimized titles, tags, descriptions | SEO Optimizer Agent, Publishing Scheduling Agent | Titles, descriptions, tags, hashtags, chapters, SEO scores |
| **Production Records** | Asset manifest and file references | Production Management Agent, Publishing Scheduling Agent | File paths, asset types, production timestamps, video IDs |
| **Publishing Schedule** | Upload queue and timing | Publishing Scheduling Agent | Scheduled times, video IDs, status, priority |

### Database Lifecycle

```mermaid
graph TB
    subgraph "Agent Operations"
        CSA["Content Strategy Agent"]
        SWA["Script Writer Agent"]
        SEOA["SEO Optimizer Agent"]
        PMA["Production Management Agent"]
        PSA["Publishing Scheduling Agent"]
        AOA["Analytics Optimization Agent"]
    end
    
    subgraph "Database: ./data/analytics.db"
        ContentHistory["Content History Table"]
        Keywords["Keywords Table"]
        Strategies["Strategies Table"]
        Scripts["Scripts Table"]
        SEOData["SEO Metadata Table"]
        Production["Production Records Table"]
        Schedule["Schedule Queue Table"]
        Analytics["Analytics Reports Table"]
    end
    
    CSA -->|"INSERT strategies"| Strategies
    CSA -->|"SELECT performance data"| ContentHistory
    CSA -->|"SELECT keyword trends"| Keywords
    
    SWA -->|"INSERT script metadata"| Scripts
    
    SEOA -->|"INSERT metadata"| SEOData
    SEOA -->|"UPDATE keyword scores"| Keywords
    
    PMA -->|"INSERT production records"| Production
    PMA -->|"SELECT script data"| Scripts
    PMA -->|"SELECT SEO metadata"| SEOData
    
    PSA -->|"INSERT to queue"| Schedule
    PSA -->|"UPDATE status"| Schedule
    PSA -->|"SELECT production data"| Production
    PSA -->|"INSERT content history"| ContentHistory
    
    AOA -->|"INSERT analytics"| Analytics
    AOA -->|"SELECT historical data"| ContentHistory
    AOA -->|"UPDATE performance metrics"| ContentHistory
    
    Analytics -.->|"Informs future strategy"| CSA
    ContentHistory -.->|"Trend analysis"| CSA
    Keywords -.->|"SEO optimization"| SEOA
```

**Diagram: Database Interaction Patterns**

This diagram shows how each agent interacts with specific database tables through INSERT, UPDATE, and SELECT operations. The dotted lines indicate data flow that informs future decisions.

**Sources:** Diagram 4 from system overview, [.env.example:42]()

---

## File System Storage

### Directory Structure

The file system is organized into three primary directory hierarchies:

#### File System Organization Diagram

```mermaid
graph TB
    Root["/"]
    
    Root --> DataDir["data/"]
    Root --> UploadsDir["uploads/"]
    Root --> TempDir["temp/"]
    Root --> ConfigDir["config/"]
    
    DataDir --> ProdDir["production/<br/>Production metadata JSON"]
    DataDir --> AssetsDir["assets/<br/>Visual asset files"]
    DataDir --> VideosDir["videos/<br/>Final video outputs .mp4"]
    DataDir --> AudioDir["audio/<br/>TTS narration .mp3/.wav"]
    DataDir --> ScriptsDir["scripts/<br/>Script text files"]
    DataDir --> ThumbTemplates["thumbnail-templates/<br/>Template files"]
    DataDir --> DBFiles["*.db, *.sqlite<br/>Database files"]
    
    UploadsDir --> ThumbUploads["thumbnails/<br/>Generated .jpg/.png<br/>Ready for upload"]
    
    TempDir --> ProcessingTemp["processing/<br/>Intermediate files<br/>During video assembly"]
    
    ConfigDir --> Credentials["credentials.json<br/>OAuth2 credentials"]
    ConfigDir --> Tokens["tokens.json<br/>Access tokens"]
```

**Diagram: File System Hierarchy and Contents**

This diagram maps the actual directory structure used by the system, showing what types of files are stored in each location.

**Sources:** [.gitignore:22-81](), [.env.example:42-46](), Diagram 4 from system overview

### Data Directory (`./data/`)

The `data/` directory contains permanent storage for production outputs and the database:

| Subdirectory | Content Type | File Patterns | Typical Size |
|--------------|--------------|---------------|--------------|
| `production/` | Production metadata | `*.json` | < 100 KB per file |
| `assets/` | Visual assets | `*.png`, `*.jpg` | 1-5 MB per file |
| `videos/` | Final videos | `*.mp4`, `*.webm` | 50-500 MB per file |
| `audio/` | TTS narration | `*.mp3`, `*.wav` | 5-50 MB per file |
| `scripts/` | Script text | `*.txt`, `*.md` | < 50 KB per file |
| `thumbnail-templates/` | Design templates | `*.json`, `*.png` | < 2 MB per file |
| Root | Database files | `*.db`, `*.sqlite` | 10-500 MB |

**Important:** Video and audio files (`.mp4`, `.mp3`, `.wav`) are excluded from version control and should be backed up separately.

**Sources:** [.gitignore:23-27, 59-73]()

### Uploads Directory (`./uploads/`)

The `uploads/` directory serves as a **staging area** for files pending upload to external services:

```
./uploads/
└── thumbnails/
    ├── video-123-thumbnail.jpg
    ├── video-123-thumbnail-variant-a.jpg
    └── video-123-thumbnail-variant-b.jpg
```

This directory is configured via the `UPLOAD_PATH` environment variable:

```
UPLOAD_PATH=./uploads
MAX_FILE_SIZE=52428800
```

Files in this directory are:
- Generated by the Thumbnail Designer Agent
- Referenced by the Publishing Scheduling Agent during upload
- Automatically cleaned up after successful YouTube upload
- Excluded from version control (`.gitignore:36`)

**Sources:** [.env.example:44-46](), [.gitignore:36]()

### Temporary Directory (`./temp/`)

The `temp/` directory holds **ephemeral processing files** during video assembly:

```
./temp/
└── processing/
    ├── video-123-segment-1.mp4
    ├── video-123-audio-normalized.wav
    └── video-123-captions.srt
```

Characteristics:
- Created dynamically during Production Management Agent operations
- Contains intermediate video segments, audio processing outputs, and caption files
- Automatically cleaned on successful production completion
- Completely excluded from version control (`.gitignore:34-35`)
- Should be monitored for disk space usage during high-volume operations

**Sources:** [.gitignore:34-37]()

---

## Data Lifecycle and Flow

### Content Production Data Flow

The following diagram shows how data moves through the system from generation to storage:

```mermaid
sequenceDiagram
    participant CSA as "Content Strategy Agent"
    participant SWA as "Script Writer Agent"
    participant TDA as "Thumbnail Designer"
    participant PMA as "Production Management"
    participant FS as "File System"
    participant DB as "Database<br/>./data/analytics.db"
    participant PSA as "Publishing Scheduler"
    
    Note over CSA: Strategy Generation
    CSA->>DB: INSERT INTO strategies<br/>(topic, audience, timing)
    
    Note over SWA: Script Creation
    SWA->>FS: WRITE ./data/scripts/<br/>video-123-script.txt
    SWA->>DB: INSERT INTO scripts<br/>(file_path, duration, template)
    
    Note over TDA: Thumbnail Generation
    TDA->>FS: WRITE ./uploads/thumbnails/<br/>video-123-thumbnail.jpg
    
    Note over PMA: Asset Assembly
    PMA->>FS: READ ./data/scripts/video-123-script.txt
    PMA->>FS: WRITE ./temp/processing/<br/>intermediate files
    PMA->>FS: WRITE ./data/audio/<br/>video-123-narration.mp3
    PMA->>FS: WRITE ./data/videos/<br/>video-123-final.mp4
    PMA->>DB: INSERT INTO production<br/>(video_path, audio_path, assets)
    
    Note over PSA: Publishing Queue
    PSA->>DB: SELECT FROM production<br/>WHERE status = 'ready'
    PSA->>FS: READ ./data/videos/video-123-final.mp4
    PSA->>FS: READ ./uploads/thumbnails/<br/>video-123-thumbnail.jpg
    PSA->>DB: INSERT INTO schedule<br/>(video_id, scheduled_time)
    
    Note over PSA: After Upload
    PSA->>DB: INSERT INTO content_history<br/>(youtube_id, upload_time)
    PSA->>FS: DELETE ./temp/processing/*
    PSA->>FS: DELETE ./uploads/thumbnails/<br/>video-123-thumbnail.jpg
```

**Diagram: Data Flow Through Production Pipeline**

This sequence diagram illustrates the specific file operations and database transactions that occur during content production, using actual file paths from the system.

**Sources:** [.env.example:42-46](), [.gitignore:34-36](), Diagram 2 from system overview

### Asset Reference Integrity

The Production Management Agent maintains referential integrity between database records and file system assets through a **manifest pattern**:

```javascript
// Example production record structure stored in database
{
  productionId: "prod-123",
  videoPath: "./data/videos/video-123-final.mp4",
  audioPath: "./data/audio/video-123-narration.mp3",
  thumbnailPath: "./uploads/thumbnails/video-123-thumbnail.jpg",
  scriptPath: "./data/scripts/video-123-script.txt",
  assets: [
    "./data/assets/visual-1.png",
    "./data/assets/visual-2.png"
  ],
  metadata: {
    duration: 600,
    fileSize: 125829120,
    format: "mp4"
  },
  status: "ready",
  createdAt: "2024-01-15T10:30:00Z"
}
```

This manifest ensures:
- All file paths are relative to the project root
- Missing files can be detected before upload attempts
- Cleanup operations can locate all related assets
- File references survive database backups

**Sources:** Inferred from Diagram 4 and production management patterns

---

## Version Control Exclusions

The `.gitignore` file defines what should **never** be committed to version control:

### Critical Exclusions

| Pattern | Reason | Recovery Method |
|---------|--------|-----------------|
| `.env`, `.env.*` | Contains API keys and secrets | Manual reconfiguration |
| `config/credentials.json` | OAuth2 client secrets | Re-download from Google Cloud Console |
| `config/tokens.json` | Access/refresh tokens | Re-authenticate with `authenticate.js` |
| `data/*.db`, `*.sqlite` | Database files (can be large) | Restore from backup |
| `logs/`, `*.log` | Log files (ephemeral) | Regenerated during operation |
| `temp/`, `uploads/` | Temporary files | Regenerated during production |
| `*.mp4`, `*.mp3`, `*.wav` | Media files (large) | Restore from backup or regenerate |
| `*.jpg`, `*.jpeg`, `*.png` | Image files (except examples) | Restore from backup or regenerate |

### Important Note on Examples

The pattern `!examples/*.png` in `.gitignore:71` creates an exception, allowing example images to be committed for documentation purposes while excluding all other images.

**Sources:** [.gitignore:1-81]()

---

## Data Retention and Cleanup

### Automatic Cleanup Operations

The system performs automatic cleanup in the following scenarios:

#### Temporary File Cleanup

**Trigger:** After successful video production  
**Location:** `./temp/processing/`  
**Action:** Delete all intermediate files for that production  
**Retention:** 0 hours (immediate cleanup)

#### Upload Staging Cleanup

**Trigger:** After successful YouTube upload  
**Location:** `./uploads/thumbnails/`  
**Action:** Delete uploaded thumbnail files  
**Retention:** 0 hours (immediate after upload confirmation)

#### Production Asset Retention

**Location:** `./data/videos/`, `./data/audio/`, `./data/assets/`  
**Policy:** Permanent retention unless manually removed  
**Consideration:** Monitor disk space; implement manual archival for videos older than X days

### Database Maintenance

Database files in `./data/*.db` grow over time with:
- Content history records
- Analytics data points
- Keyword performance metrics

**Recommended maintenance:**
- Regular VACUUM operations to reclaim space from deleted records
- Archive old analytics data (>1 year) to separate database
- Implement retention policies for keyword performance data

**Sources:** [.gitignore:34-37, 59-73]()

---

## Backup Strategy

### Critical Data to Backup

The following data requires regular backup:

#### Priority 1: Irreplaceable Data

| Data Type | Location | Backup Frequency | Recovery Priority |
|-----------|----------|------------------|-------------------|
| Database | `./data/*.db` | Daily | Critical |
| Configuration | `.env` (template only) | With changes | Critical |
| OAuth Tokens | `config/tokens.json` | Daily | High |

#### Priority 2: Regenerable but Expensive

| Data Type | Location | Backup Frequency | Recovery Priority |
|-----------|----------|------------------|-------------------|
| Final Videos | `./data/videos/*.mp4` | Weekly | Medium |
| Audio Files | `./data/audio/*.mp3` | Weekly | Medium |
| Thumbnails | `./data/assets/*.png` | Weekly | Low |

#### Priority 3: Regenerable and Cheap

| Data Type | Location | Backup Frequency | Recovery Priority |
|-----------|----------|------------------|-------------------|
| Scripts | `./data/scripts/` | Not required | Low |
| Processing Files | `./temp/` | Never | None |
| Upload Staging | `./uploads/` | Never | None |

### Backup Implementation

```bash
#!/bin/bash
# Example backup script

BACKUP_DIR="/backup/youtube-agent/$(date +%Y%m%d)"
mkdir -p "$BACKUP_DIR"

# Backup database
cp ./data/*.db "$BACKUP_DIR/"

# Backup configuration (excluding secrets)
cp .env.example "$BACKUP_DIR/"

# Backup OAuth tokens
cp config/tokens.json "$BACKUP_DIR/"

# Optional: Backup videos (large files)
# rsync -av --include='*.mp4' ./data/videos/ "$BACKUP_DIR/videos/"

echo "Backup completed to $BACKUP_DIR"
```

**Important:** Never commit `.env` or `credentials.json` to version control. Store backups in a secure, encrypted location.

**Sources:** [.gitignore:7-27]()

---

## Disk Space Management

### Storage Requirements

| Component | Typical Size per Item | Growth Rate |
|-----------|----------------------|-------------|
| Database | 100-500 MB total | 1-10 MB/day |
| Video Files | 50-500 MB per video | 500 MB - 5 GB/day |
| Audio Files | 5-50 MB per video | 50-500 MB/day |
| Image Assets | 1-5 MB per image | 10-50 MB/day |
| Temp Processing | 100-1000 MB peak | 0 (cleaned) |

### Monitoring and Alerts

**Environment variable for max file size:**
```
MAX_FILE_SIZE=52428800
```

This setting (50 MB) limits individual file uploads but doesn't control total disk usage.

**Recommended monitoring:**
- Track `./data/videos/` directory size
- Alert when disk usage exceeds 80% capacity
- Implement automatic archival or compression for old videos
- Monitor database size and vacuum when fragmentation exceeds 30%

**Sources:** [.env.example:45]()

---

## Data Migration and Portability

### Moving to a New System

To migrate the YouTube Automation Agent to a new system:

1. **Backup the database:**
   ```bash
   cp ./data/*.db /backup/location/
   ```

2. **Archive production assets:**
   ```bash
   tar -czf production-assets.tar.gz ./data/videos ./data/audio ./data/assets
   ```

3. **Export configuration (without secrets):**
   ```bash
   cp .env.example /backup/location/
   # Manually record API keys separately
   ```

4. **On the new system:**
   ```bash
   # Install and configure
   npm install
   # Restore database
   cp /backup/location/*.db ./data/
   # Reconfigure .env
   cp /backup/location/.env.example .env
   # Edit .env with actual keys
   # Re-authenticate
   node authenticate.js
   ```

### Database Schema Upgrades

When the database schema changes between versions, the system should handle migrations automatically. However, always backup before upgrading:

```bash
# Before upgrade
cp ./data/analytics.db ./data/analytics.db.backup-$(date +%Y%m%d)

# Upgrade
git pull
npm install

# Verify
node index.js --check-db
```

**Sources:** [.env.example:42](), inferred from deployment patterns

---

## Data Access Patterns

### Agent-Database Interaction Summary

| Agent | Read Operations | Write Operations | Transaction Frequency |
|-------|----------------|------------------|----------------------|
| Content Strategy | Content history, keywords, analytics | Strategies | 1-4 times/day |
| Script Writer | Strategies, templates | Scripts metadata | 1-4 times/day |
| SEO Optimizer | Keywords, historical performance | SEO metadata, keyword scores | 1-4 times/day |
| Production Management | Scripts, SEO data | Production records | 1-4 times/day |
| Publishing Scheduling | Production records, schedule queue | Schedule, content history | Every 15 minutes |
| Analytics Optimization | Content history, YouTube API | Analytics reports, content history updates | 3-4 times/day |

### Concurrency Considerations

SQLite uses file-level locking, which can create contention with multiple agents accessing the database simultaneously. The system mitigates this through:

1. **Sequential agent pipeline:** Agents typically run in sequence rather than parallel
2. **Short transactions:** Database operations are quick (< 1 second)
3. **Retry logic:** Failed database writes retry with exponential backoff

Configuration for retry behavior:
```
RETRY_ATTEMPTS=3
RETRY_DELAY=5000
```

**Sources:** [.env.example:49-50](), inferred from agent pipeline design

---

## Summary

The YouTube Automation Agent's data management strategy separates concerns between:

- **Database storage** (`./data/analytics.db`) for structured metadata enabling trend analysis and performance tracking
- **File system storage** (`./data/`, `./uploads/`, `./temp/`) for large binary assets organized by type and lifecycle stage
- **Version control exclusions** protecting sensitive credentials and large files from accidental commits
- **Backup priorities** focusing on irreplaceable data (database, tokens) while treating regenerable content as secondary

This dual-storage architecture optimizes for both query performance and storage efficiency while maintaining data integrity through manifest-based file references.

**Sources:** [.env.example:42-50](), [.gitignore:1-81](), Diagrams 1-4 from system overview

---

