<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 8 CLI and Tools · fetched 2026-11-13 -->

# CLI and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/features/architecture.md](docs/features/architecture.md)
- [docs/features/databases.md](docs/features/databases.md)
- [docs/getting-started/basic-usage.md](docs/getting-started/basic-usage.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [examples/oceanbase/README.md](examples/oceanbase/README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the Memori command-line interface (CLI) and associated administrative tools. The CLI provides operational capabilities including environment setup, API key management, database infrastructure provisioning, and quota monitoring. These tools enable developers to configure, deploy, and manage Memori installations without writing additional code.

For information about database setup and schema management using the Python API, see [Database Setup](#2.4). For details about the Advanced Augmentation service that these tools help configure, see [Advanced Augmentation](#7.1).

---

## CLI Entry Point

The Memori CLI is invoked as a Python module using the command:

```bash
python -m memori
```

Executing this command without arguments displays an interactive menu of available operations. To execute a specific command, provide the operation name and any required parameters:

```bash
python -m memori <command> [parameters]
```

The CLI is implemented as a module-level entry point, allowing it to be executed from any directory where Memori is installed.

**Sources:** [README.md:247-256](), [docs/cli.md:9-22]()

---

## CLI Command Architecture

The following diagram illustrates the CLI command structure and how each command maps to specific system operations:

```mermaid
graph TD
    CLI["python -m memori"]
    
    CLI --> SETUP["setup"]
    CLI --> SIGNUP["sign-up &lt;email&gt;"]
    CLI --> QUOTA["quota"]
    CLI --> CRDB["cockroachdb cluster &lt;action&gt;"]
    
    SETUP --> SETUP_OP["Environment Cache<br/>Initialization"]
    SIGNUP --> SIGNUP_OP["API Key<br/>Registration"]
    QUOTA --> QUOTA_OP["Usage Limit<br/>Check"]
    
    CRDB --> START["start"]
    CRDB --> CLAIM["claim"]
    CRDB --> DELETE["delete"]
    
    START --> START_OP["Provision Serverless<br/>Cluster"]
    CLAIM --> CLAIM_OP["Obtain Connection<br/>URL"]
    DELETE --> DELETE_OP["Remove Cluster<br/>and Data"]
    
    SETUP_OP --> ENV_VAR["Environment Variables<br/>MEMORI_API_KEY<br/>MEMORI_ENTERPRISE"]
    SIGNUP_OP --> ENV_VAR
    
    START_OP --> CONN_STR["Connection String"]
    CLAIM_OP --> CONN_STR
    CONN_STR --> SCHEMA["config.storage.build()"]
```

**Sources:** [README.md:247-256](), [docs/cli.md:9-27](), [docs/Infrastructure.md:17-41]()

---

## Command Reference

### setup Command

The `setup` command prepares the runtime environment for optimal Memori performance by pre-caching necessary data.

```bash
python -m memori setup
```

**Purpose:**
- Downloads and caches embedding models (sentence-transformers)
- Initializes local data structures
- Reduces first-execution latency

**Behavior:**
This command is optional. If not executed manually, the setup process runs automatically during the first Memori operation, which increases latency for that initial execution only. Subsequent executions operate at normal speed.

**Use Cases:**
- CI/CD pipeline initialization
- Container image pre-warming
- Development environment setup
- Production deployment preparation

**Sources:** [README.md:102-110](), [docs/cli.md:44-50](), [docs/getting-started/basic-usage.md:9-17]()

---

### sign-up Command

The `sign-up` command registers a user email address for Advanced Augmentation API key allocation.

```bash
python -m memori sign-up <email_address>
```

**Parameters:**
- `email_address` (required): Email address for account registration

**Output:**
The command returns an API key that enables increased rate limits for the Advanced Augmentation service.

**Rate Limiting Context:**

| Tier | Rate Limit | Identification |
|------|-----------|----------------|
| Free | IP-based limits | No API key required |
| Developer | Increased limits | API key via `sign-up` |
| Enterprise | Custom limits | `MEMORI_ENTERPRISE` flag |

The Advanced Augmentation service is always free for developers. Signing up removes IP-based rate limiting and associates usage with your account.

**Configuration:**
After obtaining an API key, set the environment variable:

```bash
export MEMORI_API_KEY=your-api-key-here
```

**Sources:** [README.md:220-233](), [docs/cli.md:52-58](), [docs/getting-started/Installation.md:86-117]()

---

### quota Command

The `quota` command displays current usage statistics and available limits for the Advanced Augmentation service.

```bash
python -m memori quota
```

**Output:**
- Current usage count
- Available quota remaining
- Time period for quota reset
- Account status (if API key is configured)

**Alternative Access:**
Quota information is also available via the web interface at [https://memorilabs.ai/](https://memorilabs.ai/) for users with API keys.

**Quota Exceeded:**
When quota limits are reached with an API key configured, Memori sends email notifications to the registered address.

**Sources:** [README.md:235-245](), [docs/cli.md:36-42](), [CONTRIBUTING.md:254-264]()

---

### cockroachdb cluster Commands

The CockroachDB cluster management commands provide serverless database infrastructure provisioning for users without existing database infrastructure.

```bash
python -m memori cockroachdb cluster <action>
```

**Actions:**

#### start

Provisions a new serverless CockroachDB cluster with pre-configured Memori schema.

```bash
python -m memori cockroachdb cluster start
```

**Operations performed:**
1. Provisions serverless CockroachDB cluster
2. Generates connection credentials
3. Executes `config.storage.build()` to create schema
4. Returns connection string for application use

**Output:**
- Cluster provisioning status
- Database connection URL
- Integration instructions
- Claim reminder (7-day window)

#### claim

Retrieves the connection URL for an existing unclaimed cluster and marks it as claimed.

```bash
python -m memori cockroachdb cluster claim
```

**Purpose:**
Prevents automatic deletion of the cluster. Unclaimed clusters are automatically deleted after 7 days.

**Output:**
- Cluster connection URL
- Claim confirmation
- Usage instructions

#### delete

Permanently removes a CockroachDB cluster and all associated data.

```bash
python -m memori cockroachdb cluster delete
```

**Warning:** This operation is irreversible. All conversations, facts, embeddings, and knowledge graph data stored in the cluster are permanently deleted.

**Sources:** [README.md:247-256](), [docs/cli.md:23-34](), [docs/Infrastructure.md:17-41]()

---

## CLI Integration Architecture

The following diagram shows how CLI commands integrate with core Memori components and external services:

```mermaid
graph TB
    subgraph "CLI Layer"
        CLI_ENTRY["__main__.py<br/>CLI Entry Point"]
    end
    
    subgraph "Command Handlers"
        SETUP_CMD["setup<br/>Cache Initialization"]
        SIGNUP_CMD["sign-up<br/>API Registration"]
        QUOTA_CMD["quota<br/>Usage Check"]
        CRDB_CMD["cockroachdb<br/>Cluster Management"]
    end
    
    subgraph "Core Memori Components"
        CONFIG["config.Config"]
        STORAGE["config.storage.build()"]
        API_CLIENT["api.MemoriAPI"]
    end
    
    subgraph "External Services"
        MEMORI_API["Advanced Augmentation<br/>API Service"]
        CRDB_INFRA["CockroachDB<br/>Serverless Infrastructure"]
    end
    
    subgraph "Local Environment"
        ENV_VARS["Environment Variables<br/>MEMORI_API_KEY<br/>MEMORI_ENTERPRISE"]
        CACHE["Local Cache<br/>Embedding Models<br/>Transformers Data"]
    end
    
    CLI_ENTRY --> SETUP_CMD
    CLI_ENTRY --> SIGNUP_CMD
    CLI_ENTRY --> QUOTA_CMD
    CLI_ENTRY --> CRDB_CMD
    
    SETUP_CMD --> CACHE
    SETUP_CMD --> CONFIG
    
    SIGNUP_CMD --> API_CLIENT
    API_CLIENT --> MEMORI_API
    MEMORI_API --> ENV_VARS
    
    QUOTA_CMD --> API_CLIENT
    API_CLIENT --> MEMORI_API
    
    CRDB_CMD --> CRDB_INFRA
    CRDB_INFRA --> STORAGE
    STORAGE --> CONFIG
```

**Sources:** [docs/cli.md:1-59](), [docs/Infrastructure.md:1-42](), [CONTRIBUTING.md:249-272]()

---

## Environment Variables

The CLI interacts with and configures the following environment variables:

| Variable | Purpose | Set By | Used By |
|----------|---------|--------|---------|
| `MEMORI_API_KEY` | Advanced Augmentation API authentication | `sign-up` command or manual | `api.MemoriAPI`, augmentation service |
| `MEMORI_ENTERPRISE` | Enterprise feature flag | Manual configuration | Core Memori components |

**Configuration Methods:**

**Method 1: Shell Export**
```bash
export MEMORI_API_KEY="your-api-key-here"
export MEMORI_ENTERPRISE="true"
```

**Method 2: .env File**
```
MEMORI_API_KEY=your-api-key-here
MEMORI_ENTERPRISE=true
```

**Method 3: CI/CD Secrets**
Configure as encrypted secrets in GitHub Actions, GitLab CI, or other CI/CD platforms.

**Sources:** [README.md:229-233](), [docs/getting-started/Installation.md:86-117](), [docs/features/Architecture.md:152-157]()

---

## CLI and Storage Integration

The following diagram illustrates the interaction between CLI commands and the Memori storage layer:

```mermaid
sequenceDiagram
    participant User
    participant CLI["python -m memori"]
    participant CRDBInfra["CockroachDB<br/>Infrastructure API"]
    participant Storage["config.storage"]
    participant Database["PostgreSQL-compatible<br/>Database"]
    
    Note over User,Database: cockroachdb cluster start
    User->>CLI: cockroachdb cluster start
    CLI->>CRDBInfra: Provision cluster
    CRDBInfra-->>CLI: Connection credentials
    CLI->>Storage: build()
    Storage->>Database: CREATE TABLE memori_*
    Database-->>Storage: Schema created
    Storage-->>CLI: Build complete
    CLI-->>User: Connection string + instructions
    
    Note over User,Database: setup command
    User->>CLI: setup
    CLI->>CLI: Download embedding models
    CLI->>CLI: Initialize cache
    CLI-->>User: Environment ready
    
    Note over User,Database: quota check
    User->>CLI: quota
    CLI->>CRDBInfra: GET /quota
    CRDBInfra-->>CLI: Usage statistics
    CLI-->>User: Display quota info
```

**Sources:** [docs/Infrastructure.md:15-41](), [docs/cli.md:9-59](), [docs/features/Databases.md:129-138]()

---

## CLI Command Flow

The following table summarizes each CLI command's execution flow and side effects:

| Command | Input | External Dependencies | Side Effects | Output |
|---------|-------|----------------------|--------------|--------|
| `setup` | None | Internet connection (for model download) | Creates local cache, downloads models | Status messages |
| `sign-up <email>` | Email address | Memori API service | Registers email, generates API key | API key string |
| `quota` | None (optional API key) | Memori API service | None (read-only) | Usage statistics |
| `cockroachdb cluster start` | None | CockroachDB infrastructure API | Creates cluster, builds schema | Connection string |
| `cockroachdb cluster claim` | None | CockroachDB infrastructure API | Marks cluster as claimed | Connection URL |
| `cockroachdb cluster delete` | None | CockroachDB infrastructure API | Destroys cluster and data | Confirmation message |

**Sources:** [docs/cli.md:1-59](), [README.md:102-256]()

---

## Schema Building via CLI Workflow

While the CLI primarily provides administrative commands, it integrates with the Python API for schema management. The following workflow shows how CLI-provisioned databases are prepared for use:

```mermaid
graph LR
    subgraph "CLI Provisioning"
        START["cockroachdb<br/>cluster start"]
        CONN["Connection<br/>String"]
    end
    
    subgraph "Python API Usage"
        MEMORI["Memori(conn=factory)"]
        BUILD["config.storage.build()"]
    end
    
    subgraph "Database Schema"
        TABLES["memori_* tables:<br/>entity<br/>process<br/>session<br/>conversation<br/>conversation_message<br/>entity_fact<br/>knowledge_graph<br/>etc."]
    end
    
    START --> CONN
    CONN --> MEMORI
    MEMORI --> BUILD
    BUILD --> TABLES
```

**Note:** The `cockroachdb cluster start` command automatically executes `config.storage.build()` during cluster provisioning. For other databases, this must be called manually from Python code.

**Python Example:**
```python
from memori import Memori
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Use connection string from CLI
engine = create_engine("postgresql://...")
SessionLocal = sessionmaker(bind=engine)

# Build schema (one-time operation)
Memori(conn=SessionLocal).config.storage.build()
```

**Sources:** [README.md:112-128](), [docs/getting-started/basic-usage.md:19-35](), [docs/features/Databases.md:129-138]()

---

## CLI Development and Testing

The CLI is included in the Memori package but excluded from unit tests that mock external services. Integration testing for CLI commands requires:

- Internet connectivity for API calls
- Valid API credentials for `quota` and `sign-up`
- CockroachDB infrastructure access for cluster commands

**Development Usage:**

The CLI can be invoked from a development environment using:

```bash
# From repository root with virtual environment active
uv run python -m memori <command>
```

**Testing Considerations:**

- Unit tests mock CLI command handlers to avoid external dependencies
- Integration tests require actual API keys set via environment variables
- CockroachDB commands are tested against provisioned infrastructure

**Sources:** [CONTRIBUTING.md:58-109](), [CONTRIBUTING.md:249-272]()

---

## Summary

The Memori CLI provides five primary capabilities:

1. **Environment Setup** (`setup`): Pre-cache models and data for optimal performance
2. **API Registration** (`sign-up`): Obtain API keys for increased rate limits
3. **Quota Monitoring** (`quota`): Track usage and limits
4. **Database Provisioning** (`cockroachdb cluster start`): Create serverless database infrastructure
5. **Database Management** (`cockroachdb cluster claim/delete`): Claim or remove provisioned clusters

All commands are designed to minimize friction in deployment and operation, enabling developers to focus on building AI applications rather than managing infrastructure.

**Sources:** [README.md:102-256](), [docs/cli.md:1-59](), [docs/Infrastructure.md:1-42]()

---

