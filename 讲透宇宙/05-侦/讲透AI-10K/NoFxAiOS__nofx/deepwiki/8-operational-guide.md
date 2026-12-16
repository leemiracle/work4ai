<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 8 Operational Guide · fetched 2026-11-19 -->

# Operational Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.zh-CN.md](CHANGELOG.zh-CN.md)
- [LICENSE](LICENSE)
- [docs/MIGRATION_GUIDE.md](docs/MIGRATION_GUIDE.md)
- [docs/getting-started/README.md](docs/getting-started/README.md)
- [docs/getting-started/README.zh-CN.md](docs/getting-started/README.zh-CN.md)
- [docs/guides/TROUBLESHOOTING.md](docs/guides/TROUBLESHOOTING.md)
- [docs/guides/TROUBLESHOOTING.zh-CN.md](docs/guides/TROUBLESHOOTING.zh-CN.md)

</details>



This guide provides practical instructions for day-to-day operation of the NOFX AI Trading System. It covers system lifecycle management (starting, stopping, restarting), monitoring, health checks, log analysis, maintenance procedures, and troubleshooting common operational issues.

**Scope:** This page focuses on operational tasks after initial deployment. For installation and initial setup, see [Installation & Deployment](#2.1). For system architecture and component details, see [System Architecture](#3).

---

## Quick Reference

The primary tool for system operations is the `start.sh` convenience script, which wraps Docker Compose commands with validation and automation.

| Command | Purpose | Use Case |
|---------|---------|----------|
| `./start.sh start` | Start all services | Initial startup |
| `./start.sh stop` | Stop all services | Graceful shutdown |
| `./start.sh restart` | Restart services | Apply config changes |
| `./start.sh logs` | View all logs | Real-time monitoring |
| `./start.sh status` | Check service status | Health verification |
| `./start.sh update` | Update and rebuild | Apply git updates |
| `./start.sh clean` | Remove all containers/data | Complete reset |

**Sources:** [docs/getting-started/README.zh-CN.md:25-26](), [docs/getting-started/README.md:27-28]()

---

## Starting, Stopping & Updating

This section provides a high-level overview of managing the NOFX system's lifecycle. For detailed instructions on starting, stopping, and updating your NOFX instance, including `start.sh` commands, Makefile targets, Docker Compose lifecycle management, and key regeneration procedures, refer to the dedicated child page.

For details, see [Starting, Stopping & Updating](#8.1).

### Starting the System

The `start.sh` script performs automated validation and setup before launching containers via `docker compose`. It checks for the existence of `.env`, validates encryption keys, and ensures the `data/` directory exists for SQLite persistence.

**Startup Validation Flow:**

```mermaid
flowchart TD
    Start["./start.sh start"] --> CheckDocker["check_docker()"]
    CheckDocker --> DetectCompose["detect_compose_cmd()"]
    DetectCompose --> CheckEnv["check_env()"]
    CheckEnv --> CheckEncryption["check_encryption()"]
    CheckEncryption --> CheckDatabase["check_database()"]
    CheckDatabase --> StartFunc["start() function"]
    StartFunc --> ReadEnvVars["read_env_vars()"]
    ReadEnvVars --> BuildCheck{"--build flag?"}
    BuildCheck -->|Yes| ComposeUpBuild["$COMPOSE_CMD up -d --build"]
    BuildCheck -->|No| ComposeUp["$COMPOSE_CMD up -d"]
    
    subgraph "Key Generation (check_encryption)"
    CheckEncryption --> JWTMissing{"JWT_SECRET missing?"}
    JWTMissing -->|Yes| GenJWT["openssl rand -base64 32"]
    JWTMissing -->|No| AESCheck{"DATA_ENCRYPTION_KEY missing?"}
    GenJWT --> AESCheck
    AESCheck -->|Yes| GenAES["openssl rand -base64 32"]
    AESCheck -->|No| RSACheck{"RSA_PRIVATE_KEY missing?"}
    GenAES --> RSACheck
    RSACheck -->|Yes| GenRSA["openssl genrsa 2048"]
    end
```

**Sources:** [docs/getting-started/README.md:27-28]()

### Stopping the System

The system implements a graceful shutdown period, allowing the Go backend to trigger clean exit routines for all active `AutoTrader` instances and close database connections.

**Sources:** [docs/getting-started/README.zh-CN.md:25-26]()

---

## Monitoring, Logs & Debugging

NOFX provides built-in health monitoring through HTTP endpoints and Docker-native health checks. Logs are the primary tool for diagnosing trading anomalies and system errors. For detailed monitoring best practices, log locations, and advanced debugging techniques, refer to the dedicated child page.

For details, see [Monitoring, Logs & Debugging](#8.2).

### Service Status

The system uses `wget` to probe the internal API health endpoint.

| Service | Health Check Command | Interval | Start Period |
|---------|----------------------|----------|--------------|
| **Backend (nofx)** | `wget ... http://localhost:8080/api/health` | 30s | 60s |
| **Frontend (nofx-frontend)** | `wget ... http://127.0.0.1/health` | 30s | 5s |

**Sources:** [docs/guides/TROUBLESHOOTING.md:13]()

### Backend Health Entity Mapping

The backend's health status is determined by the availability of its REST API.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
    "Health Status"
    "API Availability"
    "Container Liveness"
    end

    subgraph "Code Entity Space"
    HEALTH_ROUTE["/api/health"]
    DOCKER_HC["docker-compose.yml: healthcheck"]
    WGET["wget --spider"]
    end

    "Health Status" --- HEALTH_ROUTE
    "API Availability" --- HEALTH_ROUTE
    "Container Liveness" --- DOCKER_HC
    DOCKER_HC --- WGET
```

**Sources:** [docs/guides/TROUBLESHOOTING.md:13]()

### Log Storage
*   **Console Logs:** Streamed via Docker.
*   **File Logs:** Written to `data/nofx_YYYY-MM-DD.log`.
*   **Decision Logs:** Raw AI decision JSON files are stored in `decision_logs/` [docs/guides/TROUBLESHOOTING.md:88-92]().

### Log Access Commands

| Command | Description |
|---------|-------------|
| `docker compose logs -f nofx` | Follow backend API and trading engine logs |
| `docker compose logs nofx-frontend` | View frontend Nginx and proxy logs |
| `tail -f data/*.log` | Follow the persisted log file on host |

**Sources:** [docs/guides/TROUBLESHOOTING.md:59-64]()

---

## Troubleshooting Common Issues

Trading in volatile markets requires quick resolution of operational blockers. This section provides a high-level overview of common issues. For a comprehensive list of errors, their root causes, and detailed solutions, refer to the dedicated child page.

For details, see [Troubleshooting Common Issues](#8.3).

### Common Trading Blockers

| Symptom | Root Cause | Resolution |
|---------|------------|------------|
| **Only Shorting** | Binance One-way Mode active | Switch to **Hedge Mode** [docs/guides/TROUBLESHOOTING.md:22-33]() |
| **Code -4061** | Position Side Mismatch | Switch to **Hedge Mode** [docs/guides/TROUBLESHOOTING.md:46-51]() |
| **Leverage Error** | Subaccount limits | Reduce leverage to <= 5x [docs/guides/TROUBLESHOOTING.md:54-67]() |
| **Timestamp Error** | System clock drift | Sync time via `ntpdate` [docs/guides/TROUBLESHOOTING.md:276-302]() |

**Sources:** [docs/guides/TROUBLESHOOTING.md:20-229]()

### Security Configuration Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Space"
    "API Key Protection"
    "Session Security"
    "Transport Security"
    end

    subgraph "Code Entity Space"
    AES_KEY["DATA_ENCRYPTION_KEY"]
    JWT["JWT_SECRET"]
    RSA_KEY["RSA_PRIVATE_KEY"]
    TRANS_ENC["TRANSPORT_ENCRYPTION"]
    end

    "API Key Protection" --- AES_KEY
    "Session Security" --- JWT
    "Transport Security" --- RSA_KEY
    "Transport Security" --- TRANS_ENC
```

**Sources:** [docs/getting-started/README.md:79-83]()

---

