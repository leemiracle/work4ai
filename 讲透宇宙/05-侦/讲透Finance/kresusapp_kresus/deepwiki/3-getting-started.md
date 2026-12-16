<!-- source: DeepWiki mcp.deepwiki.com · repo kresusapp/kresus · page 3 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/kresus.js](bin/kresus.js)
- [config.example.ini](config.example.ini)

</details>



This document provides a comprehensive guide for installing, configuring, and initially setting up Kresus. It covers the CLI interface, configuration file setup, server orchestration, and user management to get a functional Kresus instance running.

For information about the overall system architecture, see [System Architecture](#2). For deployment strategies and production setup, see [Deployment](#7).

## Overview

Kresus uses a CLI-based setup process centered around the `bin/kresus.js` entry point. The system requires proper configuration through INI files or environment variables, database setup, and user management before the web server can be started.

## CLI Command Structure

The Kresus CLI provides several commands for system management:

```mermaid
graph TD
    CLI["bin/kresus.js<br/>Main CLI Entry"]
    
    CLI --> HELP["help / -h / --help<br/>Display usage"]
    CLI --> CONFIG["--config / -c<br/>Specify config file"]
    CLI --> SERVER["(default)<br/>Start server"]
    CLI --> CREATE_CONFIG["create:config<br/>Generate config template"]
    CLI --> CREATE_USER["create:user<br/>Add new user"]
    CLI --> DELETE_USER["delete:user<br/>Remove user"]
    
    CONFIG --> SERVER
    CREATE_USER --> ADMIN_FLAG["--admin<br/>Create admin user"]
    
    SERVER --> VALIDATE_CONFIG["readConfigFromFile()<br/>Parse and validate INI"]
    SERVER --> SETUP_SECURITY["File permissions<br/>Security setup"]
    SERVER --> START_SERVER["runServer()<br/>Launch application"]
```

**Sources:** [bin/kresus.js:11-21](), [bin/kresus.js:154-216]()

## Configuration Setup

### Creating a Configuration File

Generate a sample configuration file using the CLI:

```bash
./bin/kresus.js create:config > config.ini
```

This command outputs a complete configuration template with all available options and documentation.

**Sources:** [bin/kresus.js:208-210]()

### Configuration File Structure

The configuration follows INI format with several main sections:

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `[kresus]` | Core application settings | `datadir`, `port`, `host`, `userid` |
| `[woob]` | Bank integration settings | `srcdir`, `sources_list` |
| `[email]` | Email notification setup | `transport`, `host`, `user`, `password` |
| `[notifications]` | Push notification config | `appriseApiBaseUrl` |
| `[logs]` | Logging configuration | `log_file` |
| `[db]` | Database connection | `type`, `host`, `username`, `password` |

**Sources:** [config.example.ini:5-272]()

### Essential Configuration Options

```ini
[kresus]
datadir=/home/user/.kresus
port=9876
host=127.0.0.1

[db]
type=postgres
host=localhost
port=5432
username=kresus
password=secretpassword
name=kresus
```

**Sources:** [config.example.ini:6-24](), [config.example.ini:201-271]()

## Server Startup Process

The server startup involves several initialization steps:

```mermaid
sequenceDiagram
    participant CLI as "bin/kresus.js"
    participant Config as "configurator"
    participant Security as "File System"
    participant Server as "Server Module"
    participant DB as "Database"
    
    CLI->>Config: "readConfigFromFile()"
    Config->>Config: "Parse INI format"
    Config->>Config: "Validate file permissions"
    
    CLI->>Config: "configurator.apply()"
    Config->>Config: "Set process.kresus.*"
    
    CLI->>Security: "Check datadir exists"
    Security->>Security: "Create if missing"
    Security->>Security: "recursiveChmod()"
    Security->>Security: "Set umask 0o0077"
    
    CLI->>Server: "require('server')"
    Server->>DB: "Initialize connection"
    Server->>Server: "Start HTTP listener"
```

**Sources:** [bin/kresus.js:111-136](), [bin/kresus.js:56-106](), [bin/kresus.js:225-229]()

### Security and File Permissions

Kresus implements strict file security during startup:

- Configuration files must have restrictive permissions (readable by owner and group only)
- Data directory is automatically secured with `0o0077` umask
- All files in data directory are recursively set to user-only read/write permissions

**Sources:** [bin/kresus.js:73-79](), [bin/kresus.js:120-132](), [bin/kresus.js:38-54]()

## User Management

### Creating Users

Create a new user with the CLI:

```bash
./bin/kresus.js --config config.ini create:user john_doe
```

Create an administrator user:

```bash
./bin/kresus.js --config config.ini create:user admin_user --admin
```

**Sources:** [bin/kresus.js:179-195](), [bin/kresus.js:138-144]()

### User Management Flow

```mermaid
graph TD
    CMD["create:user command"]
    
    CMD --> PARSE["Parse login parameter"]
    PARSE --> ADMIN_CHECK["Check --admin flag"]
    ADMIN_CHECK --> CLI_MODULE["require('server/cli')"]
    CLI_MODULE --> CREATE["cli.createUser(login, admin)"]
    CREATE --> DB_USER["Insert user record"]
    
    DELETE_CMD["delete:user command"] --> DELETE_PARSE["Parse login parameter"]
    DELETE_PARSE --> DELETE_CLI["cli.deleteUser(login)"]
    DELETE_CLI --> DB_DELETE["Remove user record"]
    
    CREATE --> ERROR_HANDLE["Catch errors"]
    DELETE_CLI --> ERROR_HANDLE
    ERROR_HANDLE --> EXIT["process.exit(-1)"]
```

**Sources:** [bin/kresus.js:179-195](), [bin/kresus.js:196-207](), [bin/kresus.js:138-151]()

## Database Configuration

### Supported Database Types

Kresus supports two database backends:

- **PostgreSQL** (recommended): Full production support with proper migrations
- **SQLite**: Development only, limited migration support

### PostgreSQL Setup Example

```ini
[db]
type=postgres
host=localhost
port=5432
username=kresus
password=your_password
name=kresus
log=error
```

### SQLite Setup Example (Development Only)

```ini
[db]
type=sqlite
sqlite_path=/path/to/kresus.db
log=error
```

**Sources:** [config.example.ini:201-232](), [config.example.ini:226-232](), [config.example.ini:234-270]()

## Environment Variable Override

All configuration options can be overridden using environment variables with the `KRESUS_` prefix:

| Config Option | Environment Variable |
|---------------|---------------------|
| `datadir` | `KRESUS_DIR` |
| `port` | `PORT` |
| `host` | `HOST` |
| `db.type` | `KRESUS_DB_TYPE` |
| `db.host` | `KRESUS_DB_HOST` |
| `woob.srcdir` | `KRESUS_WOOB_DIR` |

**Sources:** [config.example.ini:11](), [config.example.ini:30](), [config.example.ini:37](), [config.example.ini:210]()

## Starting Kresus

### Basic Server Start

```bash
./bin/kresus.js --config /path/to/config.ini
```

### With Environment Variables

```bash
export KRESUS_DB_TYPE=postgres
export KRESUS_DB_HOST=localhost
export PORT=9876
./bin/kresus.js
```

### Development Mode

```bash
export NODE_ENV=development
./bin/kresus.js --config config.ini
```

**Sources:** [bin/kresus.js:170-178](), [bin/kresus.js:218-223]()

## Verification and Next Steps

Once Kresus starts successfully:

1. **Access the web interface** at `http://localhost:9876` (or your configured host/port)
2. **Check the data directory** for proper file creation and permissions
3. **Verify database connectivity** through the web interface
4. **Configure bank connections** using the Woob integration

For detailed information about configuring bank integrations, see [Bank Integration](#4.6). For frontend usage and UI components, see [Frontend System](#5).

**Sources:** [bin/kresus.js:133-136]()

---

