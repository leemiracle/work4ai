<!-- source: DeepWiki mcp.deepwiki.com · repo fdrechsler/mcp-server-idapro · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides comprehensive instructions for installing and configuring the IDA Pro MCP Server system. It covers prerequisites, component installation, configuration, and verification procedures for all three main system components: the IDA Pro Remote Control Plugin, the Node.js MCP Server, and the MongoDB string database.

For general system overview information, see [Overview](#1). For detailed architecture information, see [Architecture](#3). For development and build instructions, see [Development](#5).

## Prerequisites

The IDA Pro MCP Server requires specific software versions and dependencies to function correctly. Ensure all prerequisites are met before proceeding with installation.

### Required Software

| Component | Version Requirement | Purpose |
|-----------|-------------------|---------|
| IDA Pro | 8.3 or later | Binary analysis platform |
| Node.js | 18 or later | JavaScript runtime for MCP server |
| TypeScript | Latest stable | TypeScript compilation |
| MongoDB | 4.0 or later | String database for optimized searches |

### Platform Support

The system supports the following platforms with IDA Pro installation paths:

```mermaid
graph TB
    subgraph "Platform Support"
        WIN["Windows Platform"]
        MAC["macOS Platform"] 
        LIN["Linux Platform"]
    end
    
    subgraph "IDA Pro Plugin Paths"
        WIN_PATH["%PROGRAMFILES%\IDA Pro\plugins"]
        MAC_PATH["/Applications/IDA Pro.app/Contents/MacOS/plugins"]
        LIN_PATH["/opt/idapro/plugins"]
    end
    
    WIN --> WIN_PATH
    MAC --> MAC_PATH
    LIN --> LIN_PATH
    
    subgraph "Required Files"
        PLUGIN["ida_remote_server.py"]
        PLUGIN --> WIN_PATH
        PLUGIN --> MAC_PATH
        PLUGIN --> LIN_PATH
    end
```

Sources: [README.md:54-57]()

## System Architecture Overview

Understanding the installation flow requires knowledge of how components interact during setup and runtime.

```mermaid
sequenceDiagram
    participant USER as "User/Administrator"
    participant FS as "File System"
    participant IDA as "IDA Pro"
    participant NODE as "Node.js Runtime"
    participant MONGO as "MongoDB Instance"
    
    Note over USER,MONGO: Installation Phase
    USER->>FS: "Copy ida_remote_server.py to plugins directory"
    USER->>NODE: "npm install dependencies"
    USER->>NODE: "npm run build (TypeScript compilation)"
    USER->>MONGO: "Setup string database"
    
    Note over USER,MONGO: Runtime Phase
    USER->>IDA: "Start IDA Pro with binary"
    IDA->>IDA: "Auto-load ida_remote_server.py"
    IDA->>IDA: "Start HTTP server on 127.0.0.1:9045"
    USER->>NODE: "Start MCP server via AI assistant config"
    NODE->>IDA: "Connect to HTTP endpoints"
    NODE->>MONGO: "Query string database"
```

Sources: [README.md:13-15](), [README.md:52-93]()

## Component Installation

### 1. IDA Pro Remote Control Plugin Installation

The `ida_remote_server.py` plugin must be installed in IDA Pro's plugins directory to enable HTTP API access.

#### Installation Steps

1. **Locate Plugin File**: The plugin file is `ida_remote_server.py` in the project repository.

2. **Copy to Plugins Directory**: Copy the plugin to the appropriate platform-specific directory:
   - **Windows**: `%PROGRAMFILES%\IDA Pro\plugins`
   - **macOS**: `/Applications/IDA Pro.app/Contents/MacOS/plugins`
   - **Linux**: `/opt/idapro/plugins`

3. **Verify Plugin Loading**: Start IDA Pro and open any binary file. The plugin automatically starts an HTTP server on `127.0.0.1:9045`.

#### Verification Test

```bash
# Test plugin HTTP server availability
curl -X GET http://127.0.0.1:9045/api/info
```

Expected response should contain plugin information indicating successful installation.

Sources: [README.md:52-62]()

### 2. Node.js MCP Server Installation

The MCP server requires Node.js dependencies and TypeScript compilation before use.

#### Installation Commands

```bash
# Clone repository
git clone <repository-url>
cd ida-server

# Install Node.js dependencies
npm install

# Compile TypeScript to JavaScript
npm run build
```

#### Dependency Analysis

The `package.json` file defines critical dependencies:

| Dependency | Purpose |
|------------|---------|
| `@modelcontextprotocol/sdk` | MCP protocol implementation |
| `mongodb` | MongoDB driver for string database |
| `typescript` | TypeScript compiler |
| `zod-to-json-schema` | Schema validation |

```mermaid
graph LR
    subgraph "Build Process"
        SRC["src/index.ts<br/>src/idaremoteclient.ts"]
        TSC["TypeScript Compiler"]
        DIST["dist/index.js<br/>dist/idaremoteclient.js"]
        EXEC["Executable Files"]
    end
    
    SRC --> TSC
    TSC --> DIST
    DIST --> EXEC
    
    subgraph "Dependencies"
        MCP_SDK["@modelcontextprotocol/sdk"]
        MONGO_DRIVER["mongodb"]
        ZOD["zod-to-json-schema"]
    end
    
    MCP_SDK --> TSC
    MONGO_DRIVER --> TSC  
    ZOD --> TSC
```

Sources: [README.md:65-79](), [package.json:8-14](), [package.json:19-21]()

### 3. MongoDB String Database Setup

MongoDB provides optimized string search capabilities for the system.

#### Database Configuration

1. **Install MongoDB**: Install MongoDB 4.0 or later following platform-specific instructions.

2. **Create String Database**: The system uses a dedicated database for storing and searching strings extracted from binaries.

3. **Connection Configuration**: The MCP server connects to MongoDB using standard connection parameters.

#### Database Schema

The string database stores extracted strings with metadata for efficient searching, bypassing IDA Pro's API for improved performance.

Sources: Architecture diagrams showing MongoDB integration for string searches

## Configuration

### AI Assistant MCP Configuration

Configure the MCP server in your AI assistant's settings file:

```json
{
  "mcpServers": {
    "ida-pro": {
      "command": "node",
      "args": ["path/to/ida-server/dist/index.js"],
      "env": {}
    }
  }
}
```

#### Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `command` | Node.js executable | `"node"` |
| `args` | Path to compiled MCP server | `["dist/index.js"]` |
| `env` | Environment variables | `{}` |

Sources: [README.md:81-92]()

### Security Configuration

The system implements localhost-only access by default for security.

```mermaid
graph TB
    subgraph "Security Boundaries"
        LOCAL["127.0.0.1 (Localhost)"]
        EXTERNAL["External Network"]
    end
    
    subgraph "HTTP Server Configuration"
        DEFAULT_HOST["DEFAULT_HOST = 127.0.0.1"]
        PORT["PORT = 9045"]
    end
    
    subgraph "Access Control"
        ALLOWED["AI Assistant via MCP"]
        BLOCKED["Direct External Access"]
    end
    
    LOCAL --> DEFAULT_HOST
    DEFAULT_HOST --> PORT
    PORT --> ALLOWED
    EXTERNAL --> BLOCKED
    
    ALLOWED --> HTTP_ENDPOINTS["HTTP API Endpoints<br/>/api/execute<br/>/api/functions<br/>/api/strings"]
```

**Security Note**: The `DEFAULT_HOST` variable in `ida_remote_server.py` restricts access to localhost only. Modifying this setting introduces security risks.

Sources: [README.md:310-314]()

## Installation Verification

### Component Status Check

Verify each component is properly installed and functional:

#### 1. IDA Pro Plugin Verification

```bash
# Check if HTTP server is running
curl -X GET http://127.0.0.1:9045/api/info

# Test basic script execution
curl -X POST -H "Content-Type: application/json" \
     -d '{"script":"print(\"Plugin test successful\")"}' \
     http://127.0.0.1:9045/api/execute
```

#### 2. MCP Server Verification

```bash
# Verify compiled output exists
ls -la dist/index.js dist/idaremoteclient.js

# Check Node.js can execute the server
node dist/index.js --help
```

#### 3. Integration Test

Test complete system integration by configuring an AI assistant and executing a simple MCP tool call.

### Troubleshooting Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Plugin not loading | No HTTP server on port 9045 | Verify plugin file in correct directory |
| Build failures | TypeScript compilation errors | Check Node.js version and dependencies |
| Connection refused | Cannot reach IDA HTTP server | Ensure IDA Pro is running with binary loaded |
| Permission errors | File system access denied | Check file permissions and user privileges |

Sources: [README.md:39-44](), [README.md:294-309]()

## Post-Installation Configuration

After successful installation, the system requires runtime configuration for optimal operation:

1. **Binary Analysis Workflow**: Load target binary in IDA Pro to activate the HTTP server
2. **MCP Tool Access**: Configure AI assistant with appropriate tool permissions
3. **Database Population**: Allow initial binary analysis to populate string database

The installation is complete when all three components can communicate successfully and the AI assistant can execute MCP tools against IDA Pro.

Sources: [README.md:94-137]()

---

