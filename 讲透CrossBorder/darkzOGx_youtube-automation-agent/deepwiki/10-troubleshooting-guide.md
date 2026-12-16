<!-- source: DeepWiki mcp.deepwiki.com · repo darkzOGx/youtube-automation-agent · page 10 Troubleshooting Guide · fetched 2026-11-17 -->

# Troubleshooting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [authenticate.js](authenticate.js)

</details>



This document provides a systematic approach to diagnosing and resolving common issues in the YouTube Automation Agent system. It covers general troubleshooting methodology, diagnostic tools, and common error patterns across all system components.

For detailed troubleshooting of specific subsystems:
- **Authentication issues** (OAuth2, API keys, tokens): See [Authentication Issues](#10.1)
- **Content generation failures** (AI services, asset creation): See [Content Generation Failures](#10.2)  
- **Publishing and upload problems** (YouTube API, quota limits): See [Publishing and Upload Problems](#10.3)

For configuration guidance, see [Configuration](#2.2). For operational issues like scheduling and performance, see [Deployment and Operations](#8).

---

## System Health Monitoring

### Health Check Endpoint

The system provides a health check endpoint at `GET /health` that reports overall system status.

```bash
# Check system health
curl http://localhost:3456/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "uptime": 86400,
  "components": {
    "database": "connected",
    "youtube_api": "authenticated",
    "ai_service": "ready",
    "file_system": "accessible"
  }
}
```

**Sources:** [README.md:376-378]()

### Log Files Location

The system writes logs to multiple locations based on severity and component:

| Log Type | Location | Purpose |
|----------|----------|---------|
| Application Logs | `logs/app.log` | General system operations |
| Error Logs | `logs/error.log` | Errors and exceptions |
| Agent Logs | `logs/agents/` | Individual agent execution logs |
| API Logs | `logs/api.log` | External API requests/responses |
| Debug Logs | `logs/debug.log` | Detailed debugging information |

**Log Levels:** Configured via `LOG_LEVEL` environment variable: `error`, `warn`, `info`, `debug`.

**Sources:** [.env.example:10]()

### Debug Mode

Enable comprehensive logging for troubleshooting:

```bash
# Enable debug mode
NODE_ENV=development DEBUG_MODE=true npm start
```

This activates:
- Verbose logging of all agent operations
- Full API request/response logging
- Detailed error stack traces
- File system operation logging

**Sources:** [README.md:370-373]()

---

## Troubleshooting Decision Flow

```mermaid
flowchart TD
    Start["System Issue Detected"]
    
    Start --> CheckHealth["Check /health endpoint"]
    
    CheckHealth --> HealthOK{Health<br/>Check OK?}
    
    HealthOK -->|Yes| CheckLogs["Review Recent Logs"]
    HealthOK -->|No| IdentifyComponent["Identify Failed Component"]
    
    IdentifyComponent --> AuthFail{Authentication<br/>Failed?}
    IdentifyComponent --> AIFail{AI Service<br/>Failed?}
    IdentifyComponent --> DBFail{Database<br/>Failed?}
    IdentifyComponent --> FSFail{File System<br/>Failed?}
    
    AuthFail -->|Yes| AuthGuide["See Section 10.1:<br/>Authentication Issues"]
    AIFail -->|Yes| GenGuide["See Section 10.2:<br/>Content Generation"]
    DBFail -->|Yes| DBTrouble["Check Database Connection<br/>Verify ANALYTICS_DB_PATH"]
    FSFail -->|Yes| FSTrouble["Check File Permissions<br/>Verify UPLOAD_PATH exists"]
    
    CheckLogs --> ErrorType{Error<br/>Type?}
    
    ErrorType --> AuthError["Authentication Error"]
    ErrorType --> QuotaError["Quota/Rate Limit"]
    ErrorType --> GenError["Generation Error"]
    ErrorType --> UploadError["Upload Error"]
    
    AuthError --> AuthGuide
    QuotaError --> QuotaGuide["Check API Quotas<br/>Review Rate Limits"]
    GenError --> GenGuide
    UploadError --> UploadGuide["See Section 10.3:<br/>Publishing Problems"]
    
    DBTrouble --> Resolved{Issue<br/>Resolved?}
    FSTrouble --> Resolved
    QuotaGuide --> Resolved
    
    Resolved -->|No| ContactSupport["Check GitHub Issues<br/>Open New Issue"]
    Resolved -->|Yes| End["System Operational"]
```

**Sources:** [README.md:350-378]()

---

## Common Error Patterns and Quick Fixes

### Configuration Errors

| Symptom | Likely Cause | Quick Fix |
|---------|--------------|-----------|
| `Error: Missing OPENAI_API_KEY` | Environment variable not set | Verify `.env` file exists and contains valid key |
| `Error: Cannot find module 'config/credentials.json'` | Missing credentials file | Copy `config/credentials.example.json` to `config/credentials.json` |
| `Invalid PORT configuration` | Port already in use or invalid | Change `PORT` in `.env` or stop conflicting process |
| `ANALYTICS_DB_PATH not accessible` | Database directory missing | Create `data/` directory with write permissions |

**Configuration Check:**
```bash
# Verify environment variables are loaded
node -e "require('dotenv').config(); console.log(process.env.OPENAI_API_KEY ? 'API Key loaded' : 'Missing API Key')"
```

**Sources:** [.env.example:1-51](), [README.md:105-120]()

### Network and Connectivity Issues

| Error Message | Cause | Solution |
|---------------|-------|----------|
| `ECONNREFUSED` | Service not reachable | Check internet connection, verify API endpoints |
| `ETIMEDOUT` | Request timeout | Increase timeout values in configuration |
| `ENOTFOUND` | DNS resolution failure | Verify DNS settings, check firewall rules |
| `SSL/TLS errors` | Certificate validation failure | Update Node.js, check system time/date |

**Network Diagnostics:**
```bash
# Test OpenAI API connectivity
curl https://api.openai.com/v1/models

# Test YouTube API connectivity  
curl "https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true"
```

**Sources:** [README.md:359-367]()

### Rate Limiting and Quota Issues

```mermaid
graph TB
    subgraph "Rate Limit Configuration"
        EnvConfig[".env Configuration"]
        
        EnvConfig --> GlobalLimit["GLOBAL_RATE_LIMIT_PER_HOUR<br/>Default: 50"]
        EnvConfig --> PostDelay["DEFAULT_DELAY_BETWEEN_POSTS<br/>Default: 60000ms"]
        EnvConfig --> RetryAttempts["RETRY_ATTEMPTS<br/>Default: 3"]
        EnvConfig --> RetryDelay["RETRY_DELAY<br/>Default: 5000ms"]
    end
    
    subgraph "API Quotas"
        YouTubeQuota["YouTube Data API<br/>10,000 units/day"]
        OpenAIQuota["OpenAI API<br/>Token-based pricing"]
        GeminiQuota["Gemini API<br/>60 requests/minute"]
    end
    
    subgraph "Quota Exceeded Response"
        QuotaError["HTTP 429 or Quota Error"]
        
        QuotaError --> CheckQuota["Check Google Cloud Console<br/>or API Dashboard"]
        CheckQuota --> IncreaseDelay["Increase DEFAULT_DELAY_BETWEEN_POSTS"]
        CheckQuota --> ReduceFreq["Reduce Publishing Frequency"]
        CheckQuota --> RequestIncrease["Request Quota Increase"]
    end
    
    GlobalLimit -.->|Prevents| QuotaError
    PostDelay -.->|Prevents| QuotaError
    
    YouTubeQuota -->|Exceeds| QuotaError
    OpenAIQuota -->|Exceeds| QuotaError
    GeminiQuota -->|Exceeds| QuotaError
```

**Quota Status Check:**
```bash
# Check current quota usage
curl http://localhost:3456/analytics | jq '.quotaUsage'
```

**Sources:** [.env.example:30-32](), [.env.example:48-50](), [README.md:354-357]()

---

## File System Troubleshooting

### Directory Structure Validation

The system requires specific directory structures to function properly:

```mermaid
graph TB
    Root["Project Root"]
    
    Root --> ConfigDir["config/"]
    Root --> DataDir["data/"]
    Root --> LogsDir["logs/"]
    Root --> UploadsDir["uploads/"]
    Root --> TempDir["temp/"]
    
    ConfigDir --> Credentials["credentials.json<br/>REQUIRED"]
    
    DataDir --> Production["production/<br/>Metadata files"]
    DataDir --> Assets["assets/<br/>Visual assets"]
    DataDir --> Videos["videos/<br/>Final videos"]
    DataDir --> Audio["audio/<br/>Narration files"]
    DataDir --> Scripts["scripts/<br/>Script files"]
    DataDir --> ThumbTemplates["thumbnail-templates/<br/>Templates"]
    
    UploadsDir --> Thumbnails["thumbnails/<br/>Generated images"]
    
    LogsDir --> AppLog["app.log"]
    LogsDir --> ErrorLog["error.log"]
    LogsDir --> AgentLogs["agents/"]
    
    TempDir --> Processing["processing/<br/>Intermediate files"]
    
    style Credentials fill:#ffcccc
    style AppLog fill:#ccffcc
    style ErrorLog fill:#ffcccc
```

### Common File System Errors

| Error | Cause | Resolution |
|-------|-------|------------|
| `ENOENT: no such file or directory` | Directory not created | Create directory manually or check `UPLOAD_PATH` config |
| `EACCES: permission denied` | Insufficient permissions | Run `chmod -R 755 data/ uploads/ logs/` |
| `ENOSPC: no space left on device` | Disk full | Clean temp files, archive old videos |
| `File size exceeds MAX_FILE_SIZE` | File too large | Check `MAX_FILE_SIZE` setting (default: 50MB) |

**Automatic Directory Creation:**
Most directories are created automatically on first run. If errors persist, manually create:

```bash
mkdir -p data/{production,assets,videos,audio,scripts,thumbnail-templates}
mkdir -p uploads/thumbnails
mkdir -p logs/agents
mkdir -p temp/processing
```

**Sources:** [.env.example:44-46](), [README.md:291-302]()

---

## Error Message Decoder

### Authentication Error Codes

| Error Code | Message Pattern | Meaning | Fix Reference |
|------------|-----------------|---------|---------------|
| `401` | `Invalid authentication credentials` | Invalid or expired OAuth2 token | [10.1](#10.1) |
| `403` | `The request cannot be completed because you have exceeded your quota` | API quota exceeded | [10.3](#10.3) |
| `403` | `Forbidden` | Missing required scopes | Re-run `authenticate.js` |
| `invalid_grant` | `Token has been expired or revoked` | Refresh token expired | Delete tokens, re-authenticate |

**Sources:** [authenticate.js:1-58]()

### OpenAI Error Codes

| Error Code | Meaning | Solution |
|------------|---------|----------|
| `invalid_api_key` | API key missing or incorrect | Verify `OPENAI_API_KEY` in `.env` |
| `insufficient_quota` | No credits remaining | Add credits to OpenAI account |
| `rate_limit_exceeded` | Too many requests | Increase `DEFAULT_DELAY_BETWEEN_POSTS` |
| `model_not_found` | Invalid model specification | Check model names in agent code |

### YouTube API Error Codes

| Error Code | Meaning | Solution |
|------------|---------|----------|
| `uploadLimitExceeded` | Daily upload limit reached | Wait 24 hours or request quota increase |
| `videoNotFound` | Video ID invalid | Check production records |
| `forbidden` | Insufficient permissions | Verify OAuth2 scopes in `authenticate.js` |
| `invalidMetadata` | Title/description violates policies | Review content for policy compliance |

**Sources:** [authenticate.js:21-26]()

---

## Environment-Specific Troubleshooting

### Development vs Production Differences

| Aspect | Development | Production | Troubleshooting |
|--------|-------------|------------|-----------------|
| `NODE_ENV` | `development` | `production` | Set explicitly in `.env` |
| Logging | Verbose | Error/Warn only | Adjust `LOG_LEVEL` |
| Error Handling | Full stack traces | Sanitized errors | Check `logs/error.log` |
| Rate Limiting | Relaxed | Strict | Review `.env` rate limits |

```bash
# Check current environment
node -e "console.log(process.env.NODE_ENV)"
```

**Sources:** [.env.example:8-10]()

### Port Conflicts

If port 3456 is already in use:

```bash
# Find process using port 3456
lsof -i :3456

# Kill the process
kill -9 <PID>

# Or change port in .env
echo "PORT=3457" >> .env
```

**Sources:** [.env.example:9](), [README.md:127]()

---

## Agent-Specific Error Patterns

```mermaid
graph LR
    subgraph "Agent Error Classification"
        CSAError["Content Strategy Agent<br/>• Trend API failures<br/>• Data analysis errors<br/>• Topic selection failures"]
        
        SWAError["Script Writer Agent<br/>• Template loading errors<br/>• AI generation timeouts<br/>• Duration estimation failures"]
        
        TDAError["Thumbnail Designer Agent<br/>• DALL-E API errors<br/>• Image processing failures<br/>• Size limit exceeded"]
        
        SEOError["SEO Optimizer Agent<br/>• Keyword API failures<br/>• Tag generation errors<br/>• Metadata validation failures"]
        
        PMAError["Production Management Agent<br/>• TTS generation failures<br/>• Video assembly errors<br/>• Asset missing errors"]
        
        PSAError["Publishing Scheduling Agent<br/>• Upload failures<br/>• Queue processing errors<br/>• Scheduling conflicts"]
        
        AOAError["Analytics Optimization Agent<br/>• Analytics API failures<br/>• Metric collection errors<br/>• Report generation failures"]
    end
    
    CSAError --> LogCheck["Check logs/agents/content-strategy.log"]
    SWAError --> LogCheck
    TDAError --> LogCheck
    SEOError --> LogCheck
    PMAError --> LogCheck
    PSAError --> LogCheck
    AOAError --> LogCheck
    
    LogCheck --> Categorize{Error<br/>Category}
    
    Categorize -->|API Related| APITrouble["Check API credentials<br/>Verify quotas<br/>Test connectivity"]
    Categorize -->|Data Related| DataTrouble["Check database<br/>Verify file system<br/>Review data integrity"]
    Categorize -->|Logic Related| LogicTrouble["Review agent code<br/>Check configuration<br/>Validate inputs"]
```

**Sources:** [README.md:39-66]()

---

## Retry and Recovery Mechanisms

The system implements automatic retry logic for transient failures:

| Operation | Retry Attempts | Retry Delay | Configuration |
|-----------|---------------|-------------|---------------|
| API Calls | 3 (default) | 5000ms | `RETRY_ATTEMPTS`, `RETRY_DELAY` |
| Video Upload | 3 | 10000ms | Hardcoded in Publishing Agent |
| File Operations | 2 | 2000ms | Hardcoded in utilities |
| Database Operations | 3 | 1000ms | Hardcoded in database layer |

**Retry Logic Flow:**
```mermaid
sequenceDiagram
    participant Agent
    participant API as "External API"
    participant Retry as "Retry Handler"
    
    Agent->>API: Initial Request
    API-->>Agent: Error (500/429/503)
    
    Agent->>Retry: Handle Error
    
    Note over Retry: Wait RETRY_DELAY (5000ms)
    
    Retry->>API: Retry Attempt 1
    API-->>Retry: Error
    
    Note over Retry: Wait RETRY_DELAY (5000ms)
    
    Retry->>API: Retry Attempt 2
    API-->>Retry: Error
    
    Note over Retry: Wait RETRY_DELAY (5000ms)
    
    Retry->>API: Retry Attempt 3 (Final)
    
    alt Success
        API-->>Retry: Success Response
        Retry-->>Agent: Return Result
    else All Attempts Failed
        Retry-->>Agent: Throw Error
        Agent->>Agent: Log Error
        Agent->>Agent: Skip or Queue for Manual Review
    end
```

**Configuration:**
```env
RETRY_ATTEMPTS=3
RETRY_DELAY=5000
```

**Sources:** [.env.example:48-50]()

---

## Pre-Flight Checks

Run these checks before starting the system to prevent common issues:

### Configuration Checklist

```bash
# 1. Verify .env file exists and is valid
[ -f .env ] && echo "✓ .env exists" || echo "✗ .env missing"

# 2. Check credentials file
[ -f config/credentials.json ] && echo "✓ credentials.json exists" || echo "✗ credentials.json missing"

# 3. Verify required directories
for dir in data logs uploads temp; do
  [ -d "$dir" ] && echo "✓ $dir/ exists" || echo "✗ $dir/ missing"
done

# 4. Test API connectivity
node -e "
const https = require('https');
https.get('https://api.openai.com/v1/models', (res) => {
  console.log(res.statusCode === 200 ? '✓ OpenAI API reachable' : '✗ OpenAI API unreachable');
});
"

# 5. Verify Node.js version
node -v | grep -E "v(1[8-9]|[2-9][0-9])" && echo "✓ Node.js version OK" || echo "✗ Node.js version too old"
```

**Sources:** [README.md:89-94](), [README.md:105-120]()

---

## Getting Help

When troubleshooting doesn't resolve the issue:

### 1. Collect Diagnostic Information

```bash
# Generate diagnostic report
cat > diagnostic-report.txt <<EOF
System Information:
- Node.js Version: $(node -v)
- OS: $(uname -a)
- Disk Space: $(df -h | grep '/')

Configuration:
- PORT: $(grep PORT .env)
- NODE_ENV: $(grep NODE_ENV .env)
- LOG_LEVEL: $(grep LOG_LEVEL .env)

Recent Errors:
$(tail -50 logs/error.log)

Health Check:
$(curl -s http://localhost:3456/health)
EOF
```

### 2. Search GitHub Issues

Check [GitHub Issues](https://github.com/darkzOGx/youtube-automation-agent/issues) for similar problems.

### 3. Open New Issue

Include:
- Diagnostic report
- Steps to reproduce
- Expected vs actual behavior
- Relevant log excerpts
- Configuration (sanitized, no API keys)

**Sources:** [README.md:408-410]()

---

## System Recovery Procedures

### Complete Reset (Nuclear Option)

If the system is in an unrecoverable state:

```bash
# 1. Backup data
cp -r data/ data.backup/
cp -r logs/ logs.backup/

# 2. Clean temporary files
rm -rf temp/*
rm -rf uploads/*

# 3. Reset database (WARNING: deletes all data)
rm -f data/*.db

# 4. Re-authenticate
node authenticate.js

# 5. Restart system
npm start
```

### Partial Reset (Soft Recovery)

To reset specific components without losing data:

```bash
# Reset publishing queue only
rm -f data/publish-queue.json

# Clear temporary processing files
rm -rf temp/processing/*

# Reset error logs
truncate -s 0 logs/error.log

# Restart system
npm start
```

**Sources:** [README.md:291-302]()

---

**Sources for this document:** [README.md:350-378](), [.env.example:1-51](), [authenticate.js:1-58]()

---

