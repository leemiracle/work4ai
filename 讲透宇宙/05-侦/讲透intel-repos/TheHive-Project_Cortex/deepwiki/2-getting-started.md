<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/org/thp/cortex/controllers/AuthenticationCtrl.scala](app/org/thp/cortex/controllers/AuthenticationCtrl.scala)
- [app/org/thp/cortex/services/AccessLogFilter.scala](app/org/thp/cortex/services/AccessLogFilter.scala)
- [app/org/thp/cortex/services/CustomWSAPI.scala](app/org/thp/cortex/services/CustomWSAPI.scala)
- [app/org/thp/cortex/services/mappers/GroupUserMapper.scala](app/org/thp/cortex/services/mappers/GroupUserMapper.scala)
- [app/org/thp/cortex/services/mappers/MultiUserMapperSrv.scala](app/org/thp/cortex/services/mappers/MultiUserMapperSrv.scala)
- [app/org/thp/cortex/services/mappers/SimpleUserMapper.scala](app/org/thp/cortex/services/mappers/SimpleUserMapper.scala)
- [app/org/thp/cortex/services/mappers/UserMapper.scala](app/org/thp/cortex/services/mappers/UserMapper.scala)
- [app/org/thp/cortex/util/docker/DockerClient.scala](app/org/thp/cortex/util/docker/DockerClient.scala)
- [app/org/thp/cortex/util/docker/DockerLogsStringBuilder.scala](app/org/thp/cortex/util/docker/DockerLogsStringBuilder.scala)
- [build.sbt](build.sbt)
- [conf/application.sample](conf/application.sample)
- [project/Common.scala](project/Common.scala)
- [project/Dependencies.scala](project/Dependencies.scala)
- [project/DockerSettings.scala](project/DockerSettings.scala)
- [project/FrontEnd.scala](project/FrontEnd.scala)
- [project/PackageSettings.scala](project/PackageSettings.scala)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)

</details>



This page guides you through installing Cortex, configuring essential settings, and performing the initial setup. It covers installation methods, core configuration options, and first-run procedures to get Cortex operational.

For information about deploying to production environments, see [Deployment Strategies](#10.5). For detailed authentication configuration, see [Authentication Methods](#7.1). For worker setup, see [Worker Catalog & Discovery](#6.1).

---

## Overview

Cortex requires the following components to function:

| Component | Purpose | Version Requirements |
|-----------|---------|---------------------|
| **Elasticsearch** | Data persistence and search | 6.x or 7.x |
| **Java Runtime** | Application runtime | Java 11 (Amazon Corretto recommended) |
| **Docker** (optional) | Worker execution in containers | 19.03+ |
| **Kubernetes** (optional) | Worker execution at scale | 1.20+ |

The installation process involves:
1. Choosing and deploying an installation method
2. Configuring `application.conf` with Elasticsearch and other settings
3. Starting Cortex and creating the initial superAdmin user
4. Setting up your first organization

---

## Installation Methods

Cortex provides multiple deployment options. The build system generates all artifacts from a single codebase using SBT multi-project configuration.

### Build Artifact Generation

```mermaid
graph TD
    ScalaSource["Scala Source Code<br/>app/"]
    FrontendSource["Angular.js Frontend<br/>www/"]
    BuildSBT["build.sbt<br/>Multi-project Build"]
    
    ScalaCompile["Scala Compilation<br/>Play Framework 2.9.5"]
    FrontendBuild["Frontend Build<br/>npm + webpack"]
    
    UniversalZip["Universal Package<br/>cortex-{version}.zip"]
    
    DebianPackage["Debian Package<br/>cortex_{version}_all.deb"]
    RPMPackage["RPM Package<br/>cortex-{version}.noarch.rpm"]
    DockerBase["Docker Image<br/>thehiveproject/cortex:{version}"]
    DockerDeps["Docker Image<br/>cortex:{version}-withdeps"]
    
    ScalaSource --> ScalaCompile
    FrontendSource --> FrontendBuild
    BuildSBT --> ScalaCompile
    
    ScalaCompile --> UniversalZip
    FrontendBuild --> UniversalZip
    
    UniversalZip --> DebianPackage
    UniversalZip --> RPMPackage
    UniversalZip --> DockerBase
    UniversalZip --> DockerDeps
    
    DebianPackage --> BareMetalDeb["Debian/Ubuntu<br/>systemd service"]
    RPMPackage --> BareMetalRPM["RHEL/CentOS<br/>systemd service"]
    DockerBase --> DockerRun["Docker Host"]
    DockerDeps --> DockerRun
    DockerBase --> K8sCluster["Kubernetes Cluster"]
    DockerDeps --> K8sCluster
```

**Sources:** [build.sbt:1-83](), [project/PackageSettings.scala:1-116](), [project/DockerSettings.scala:1-113](), [project/FrontEnd.scala:1-28]()

---

### Docker Installation (Recommended for Evaluation)

Cortex provides two Docker image variants:

| Image Tag | Base Layer | Purpose |
|-----------|------------|---------|
| `cortex:latest` | Minimal | Requires workers to bring their own dependencies |
| `cortex:latest-withdeps` | Full toolkit | Pre-installed Python 2/3, Manalyze, FLOSS, analyzer dependencies |

**Base Image Structure:**

```mermaid
graph TB
    BaseLayer["ghcr.io/strangebee/<br/>cortex-baselayer:rolling"]
    JavaCorretto["Java 11<br/>Amazon Corretto"]
    CortexBin["Cortex Application<br/>/opt/cortex/"]
    
    BaseLayer --> JavaCorretto
    BaseLayer --> CortexBin
    
    CortexUser["User: cortex (uid 1001)<br/>Group: cortex, docker"]
    Entrypoint["/opt/cortex/entrypoint"]
    Port["Exposed Port: 9001"]
    
    CortexBin --> CortexUser
    CortexBin --> Entrypoint
    CortexBin --> Port
    
    WithDeps["withdeps variant adds:"]
    Python23["Python 2.7 + 3.x"]
    AnalysisTools["Manalyze, FLOSS"]
    PipPackages["Cortex-Analyzers<br/>Python dependencies"]
    
    WithDeps -.-> Python23
    WithDeps -.-> AnalysisTools
    WithDeps -.-> PipPackages
```

**Quick Start with Docker Compose:**

```yaml
version: '3'
services:
  elasticsearch:
    image: elasticsearch:7.17.10
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
    ports:
      - "9200:9200"
    
  cortex:
    image: thehiveproject/cortex:latest
    depends_on:
      - elasticsearch
    ports:
      - "9001:9001"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - ./application.conf:/etc/cortex/application.conf
```

**Sources:** [project/DockerSettings.scala:22-56](), [project/DockerSettings.scala:58-112]()

---

### Debian/Ubuntu Installation

**Install from Package:**

```bash
# Add TheHive Project repository
curl https://raw.githubusercontent.com/TheHive-Project/TheHive/master/PGP-PUBLIC-KEY | sudo apt-key add -
echo 'deb https://deb.thehive-project.org release main' | sudo tee /etc/apt/sources.list.d/thehive-project.list

# Install Cortex
sudo apt update
sudo apt install cortex

# Configure
sudo vim /etc/cortex/application.conf

# Start service
sudo systemctl enable cortex
sudo systemctl start cortex
```

The Debian package installs:
- Application to `/opt/cortex/`
- Configuration to `/etc/cortex/application.conf`
- Systemd service unit to `/etc/systemd/system/cortex.service`
- Init script to `/etc/init.d/cortex`

**Sources:** [project/PackageSettings.scala:59-69](), [project/PackageSettings.scala:100-114]()

---

### RPM Installation (RHEL/CentOS)

**Install from Package:**

```bash
# Add TheHive Project repository
sudo rpm --import https://raw.githubusercontent.com/TheHive-Project/TheHive/master/PGP-PUBLIC-KEY
sudo yum install yum-utils
sudo yum-config-manager --add-repo https://rpm.thehive-project.org/release/noarch

# Install Cortex
sudo yum install cortex

# Configure
sudo vim /etc/cortex/application.conf

# Start service
sudo systemctl enable cortex
sudo systemctl start cortex
```

**Sources:** [project/PackageSettings.scala:17-56]()

---

### Bare Metal Installation

For custom deployments, you can run Cortex directly from the universal package:

```bash
# Extract universal package
unzip cortex-3.2.1.zip
cd cortex-3.2.1

# Create configuration
cp conf/application.conf /etc/cortex/application.conf
vim /etc/cortex/application.conf

# Run
bin/cortex -Dconfig.file=/etc/cortex/application.conf
```

**Sources:** [project/PackageSettings.scala:71-91]()

---

## Configuration Guide

Cortex uses HOCON (Human-Optimized Config Object Notation) format for configuration. The primary configuration file is `application.conf`.

### Configuration File Structure

```mermaid
graph TB
    AppConf["application.conf"]
    
    Secret["play.http.secret.key<br/>Cryptographic key"]
    
    SearchConf["search { }<br/>Elasticsearch Configuration"]
    SearchIndex["index: cortex"]
    SearchURI["uri: http://127.0.0.1:9200"]
    SearchAuth["user, password"]
    SearchSSL["keyStore, trustStore"]
    
    CacheConf["cache.job<br/>Job Cache Duration"]
    
    AuthConf["auth { }<br/>Authentication Configuration"]
    AuthProvider["provider: [local, ldap, ad, oauth2]"]
    AuthAD["ad { } - Active Directory"]
    AuthLDAP["ldap { } - LDAP"]
    AuthOAuth["oauth2 { } - OAuth2/OIDC"]
    AuthSSO["sso { } - SSO Mapping"]
    
    AnalyzerConf["analyzer { }<br/>Analyzer Configuration"]
    AnalyzerURLs["urls: [catalogs]"]
    AnalyzerExec["fork-join-executor"]
    
    ResponderConf["responder { }<br/>Responder Configuration"]
    ResponderURLs["urls: [catalogs]"]
    
    DockerConf["docker { }<br/>Docker Configuration"]
    DockerHost["host, tlsVerify, certPath"]
    DockerRegistry["registry { }"]
    DockerContainer["container { } - limits/caps"]
    
    AppConf --> Secret
    AppConf --> SearchConf
    AppConf --> CacheConf
    AppConf --> AuthConf
    AppConf --> AnalyzerConf
    AppConf --> ResponderConf
    AppConf --> DockerConf
    
    SearchConf --> SearchIndex
    SearchConf --> SearchURI
    SearchConf --> SearchAuth
    SearchConf --> SearchSSL
    
    AuthConf --> AuthProvider
    AuthConf --> AuthAD
    AuthConf --> AuthLDAP
    AuthConf --> AuthOAuth
    AuthConf --> AuthSSO
    
    AnalyzerConf --> AnalyzerURLs
    AnalyzerConf --> AnalyzerExec
    
    ResponderConf --> ResponderURLs
    
    DockerConf --> DockerHost
    DockerConf --> DockerRegistry
    DockerConf --> DockerContainer
```

**Sources:** [conf/application.sample:1-262]()

---

### Essential Configuration: Secret Key

The secret key is used for cryptographic functions including session management. **This must be changed in production.**

```hocon
play.http.secret.key="***CHANGEME***"
```

Generate a secure key:
```bash
cat /dev/urandom | tr -dc 'a-zA-Z0-9' | fold -w 64 | head -n 1
```

**Sources:** [conf/application.sample:3-9]()

---

### Essential Configuration: Elasticsearch

Cortex requires Elasticsearch 6.x or 7.x for data persistence.

```hocon
search {
  # Index name
  index = cortex
  
  # Elasticsearch URI(s)
  # For cluster: "http://ip1:9200,ip2:9200,ip3:9200"
  uri = "http://127.0.0.1:9200"
  
  # Authentication (if enabled)
  #user = "cortex_user"
  #password = "cortex_password"
  
  # Advanced settings
  #keepalive = 1m
  #pagesize = 50
  #nbshards = 5
  #nbreplicas = 1
}
```

**Elasticsearch Connection Flow:**

```mermaid
sequenceDiagram
    participant Cortex as "Cortex Application"
    participant E4PIndex as "DBIndex Service<br/>elastic4play.database.DBIndex"
    participant ES as "Elasticsearch<br/>search.uri"
    
    Note over Cortex: Startup
    Cortex->>E4PIndex: Initialize
    E4PIndex->>ES: Check connection (search.uri)
    ES-->>E4PIndex: Connection established
    
    E4PIndex->>ES: Check index exists (search.index)
    alt Index does not exist
        E4PIndex->>ES: Create index with mappings
        ES-->>E4PIndex: Index created
    else Index exists
        E4PIndex->>ES: Verify schema version
        alt Schema outdated
            E4PIndex->>ES: Run migration
        end
    end
    
    E4PIndex-->>Cortex: Ready
    Note over Cortex: Application operational
```

**Sources:** [conf/application.sample:11-49](), [elastic4play/]()

---

### Essential Configuration: Authentication

By default, Cortex uses local authentication (passwords stored in Elasticsearch). Configure authentication providers in the `auth` section:

```hocon
auth {
  # Authentication provider(s) - can be multi-valued
  provider = [local]
  # Options: local, ldap, ad, oauth2
  
  # Local authentication - no additional config needed
  
  # LDAP configuration
  ldap {
    serverName = "ldap.example.com:389"
    bindDN = "cn=cortex,ou=services,dc=example,dc=com"
    bindPW = "password"
    baseDN = "ou=users,dc=example,dc=com"
    filter = "(cn={0})"
    useSSL = false
  }
  
  # Active Directory configuration
  ad {
    domainFQDN = "domain.local"
    domainName = "DOMAIN"
    useSSL = false
  }
  
  # OAuth2/OIDC configuration
  oauth2 {
    clientId = "cortex-client"
    clientSecret = "secret"
    redirectUri = "https://cortex.example.com/api/ssoLogin"
    authorizationUrl = "https://auth.example.com/oauth/authorize"
    tokenUrl = "https://auth.example.com/oauth/token"
    userUrl = "https://auth.example.com/api/user"
    scope = "openid profile"
  }
  
  # SSO user mapping
  sso {
    autocreate = false  # Auto-create users
    autoupdate = false  # Auto-update user profiles
    
    # Simple mapper - direct attribute mapping
    mapper = simple
    attributes {
      login = "email"
      name = "displayName"
      roles = "roles"
      organization = "organization"
    }
    defaultRoles = ["read"]
    defaultOrganization = "default"
  }
}
```

**Authentication Provider Flow:**

```mermaid
graph LR
    LoginReq["Login Request"]
    AuthSrv["AuthSrv<br/>elastic4play.services.AuthSrv"]
    
    LocalAuth["LocalAuthSrv<br/>Local Password Check"]
    LDAPAuth["LDAPAuthSrv<br/>LDAP Bind"]
    ADAuth["ADAuthSrv<br/>Active Directory"]
    OAuth2Auth["OAuth2Srv<br/>OAuth2/OIDC Flow"]
    
    UserMapper["UserMapper<br/>SimpleUserMapper<br/>GroupUserMapper"]
    
    UserSrv["UserSrv<br/>org.thp.cortex.services.UserSrv"]
    AuthContext["AuthContext<br/>Session Created"]
    
    LoginReq --> AuthSrv
    AuthSrv --> LocalAuth
    AuthSrv --> LDAPAuth
    AuthSrv --> ADAuth
    AuthSrv --> OAuth2Auth
    
    OAuth2Auth --> UserMapper
    UserMapper --> UserSrv
    
    LocalAuth --> UserSrv
    LDAPAuth --> UserSrv
    ADAuth --> UserSrv
    
    UserSrv --> AuthContext
```

**Sources:** [conf/application.sample:57-171](), [app/org/thp/cortex/services/mappers/SimpleUserMapper.scala:1-51](), [app/org/thp/cortex/services/mappers/GroupUserMapper.scala:1-124](), [app/org/thp/cortex/controllers/AuthenticationCtrl.scala:1-66]()

---

### Essential Configuration: Worker Catalogs

Cortex discovers analyzers and responders from catalog URLs or local directories:

```hocon
analyzer {
  urls = [
    "https://download.thehive-project.org/analyzers.json"
    #"/opt/custom-analyzers"  # Local directory
  ]
  
  # Executor configuration
  fork-join-executor {
    parallelism-min = 2
    parallelism-factor = 2.0
    parallelism-max = 4
  }
}

responder {
  urls = [
    "https://download.thehive-project.org/responders.json"
    #"/opt/custom-responders"
  ]
  
  fork-join-executor {
    parallelism-min = 2
    parallelism-factor = 2.0
    parallelism-max = 4
  }
}
```

**Worker Discovery Process:**

```mermaid
sequenceDiagram
    participant Startup as "Application Startup"
    participant WorkerSrv as "WorkerSrv<br/>org.thp.cortex.services.WorkerSrv"
    participant CatalogURL as "Catalog URL<br/>analyzer.urls"
    participant LocalDir as "Local Directory<br/>analyzer.urls"
    participant ES as "Elasticsearch<br/>WorkerDefinition Index"
    
    Startup->>WorkerSrv: Initialize
    
    loop For each analyzer.urls entry
        alt URL (HTTP/HTTPS)
            WorkerSrv->>CatalogURL: GET JSON catalog
            CatalogURL-->>WorkerSrv: Worker definitions[]
        else Local directory
            WorkerSrv->>LocalDir: Scan for JSON files
            LocalDir-->>WorkerSrv: Worker definitions[]
        end
        
        WorkerSrv->>ES: Store WorkerDefinition
        Note over WorkerSrv,ES: name, version, dataTypeList,<br/>command, dockerImage, etc.
    end
    
    WorkerSrv-->>Startup: Workers discovered and indexed
```

**Sources:** [conf/application.sample:173-214]()

---

### Optional Configuration: Docker Runner

If using Docker for worker execution, configure Docker connection and container options:

```hocon
docker {
  # Docker daemon connection
  host = "unix:///var/run/docker.sock"
  # Or remote: "tcp://docker.example.com:2376"
  
  tlsVerify = false
  certPath = "/path/to/certs"
  
  # Registry authentication (if using private images)
  registry {
    user = "username"
    password = "password"
    email = "user@example.com"
    url = "https://registry.example.com"
  }
  
  # HTTP client settings
  httpClient {
    maxConnections = 100
    connectionTimeout = 30000  # milliseconds
    responseTimeout = 45000
  }
  
  # Container resource limits and capabilities
  container {
    capAdd = []
    capDrop = ["NET_ADMIN", "SYS_ADMIN"]
    privileged = false
    
    # Resource limits
    cpuPeriod = 100000
    cpuQuota = 50000
    memory = 4294967296  # 4GB
    memorySwap = 1073741824  # 1GB
    
    # Networking
    networkMode = "bridge"
    dns = ["8.8.8.8"]
    extraHosts = ["example.com=192.168.1.1"]
  }
  
  # Auto-update images
  autoUpdate = false
  pullImageTimeout = 10 minutes
}
```

**Sources:** [conf/application.sample:222-259](), [app/org/thp/cortex/util/docker/DockerClient.scala:1-216]()

---

### Optional Configuration: HTTP Proxy

If Cortex needs to access external resources through a proxy:

```hocon
play.ws.proxy {
  host = "proxy.example.com"
  port = 3128
  protocol = "http"
  user = "username"
  password = "password"
  nonProxyHosts = ["localhost", "127.0.0.1"]
}
```

**Proxy Configuration Flow:**

```mermaid
graph TB
    CortexApp["Cortex Application"]
    CustomWSAPI["CustomWSAPI<br/>org.thp.cortex.services.CustomWSAPI"]
    PlayWSConfig["play.ws.proxy configuration"]
    
    WorkerCatalog["Worker Catalog Download"]
    OAuth2["OAuth2 Token Endpoint"]
    ExternalAPI["External API Calls"]
    
    CortexApp --> CustomWSAPI
    PlayWSConfig --> CustomWSAPI
    
    CustomWSAPI --> WorkerCatalog
    CustomWSAPI --> OAuth2
    CustomWSAPI --> ExternalAPI
```

**Sources:** [conf/application.sample:216-220](), [app/org/thp/cortex/services/CustomWSAPI.scala:1-118]()

---

### Optional Configuration: Job Cache

Control how long job results are cached to avoid re-running identical analyses:

```hocon
cache.job = 10 minutes
```

When a job is submitted, Cortex checks if an identical job (same worker, same observable, same parameters) has been run recently. If found within the cache period, the cached result is returned immediately.

**Sources:** [conf/application.sample:51-55]()

---

## First Run & Initial Setup

After installation and configuration, follow these steps to initialize Cortex:

### Startup Sequence

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant Cortex as "Cortex Process<br/>bin/cortex or systemd"
    participant DBIndex as "DBIndex<br/>elastic4play.database.DBIndex"
    participant ES as "Elasticsearch"
    participant Migration as "Migration System"
    participant Browser as "Web Browser"
    
    Admin->>Cortex: Start application
    Cortex->>DBIndex: Initialize
    DBIndex->>ES: Check connection
    ES-->>DBIndex: Connected
    
    DBIndex->>ES: Check index 'cortex'
    alt Index missing
        DBIndex->>ES: Create index
        ES-->>DBIndex: Index created
    end
    
    DBIndex->>Migration: Check schema version
    alt Schema outdated
        Migration->>ES: Apply migrations
        ES-->>Migration: Migrations applied
    end
    
    DBIndex-->>Cortex: Database ready
    Cortex-->>Admin: Application listening on port 9001
    
    Admin->>Browser: Navigate to http://localhost:9001
    Browser->>Cortex: GET /
    
    alt First run (no users exist)
        Cortex-->>Browser: Show admin creation form
        Admin->>Browser: Fill admin credentials
        Browser->>Cortex: POST /api/user (create superAdmin)
        Cortex->>ES: Create user with role=superAdmin
        ES-->>Cortex: User created
        Cortex-->>Browser: Login successful
    else Users exist
        Cortex-->>Browser: Show login form
    end
```

**Sources:** [app/org/thp/cortex/controllers/AuthenticationCtrl.scala:29-60]()

---

### Step 1: Start Cortex

**Using systemd (Debian/RPM):**
```bash
sudo systemctl start cortex
sudo systemctl status cortex

# View logs
sudo journalctl -u cortex -f
```

**Using Docker:**
```bash
docker run -d \
  --name cortex \
  -p 9001:9001 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v $(pwd)/application.conf:/etc/cortex/application.conf \
  thehiveproject/cortex:latest
  
# View logs
docker logs -f cortex
```

**Using binary:**
```bash
cd cortex-3.2.1
bin/cortex -Dconfig.file=/etc/cortex/application.conf

# Or with custom JVM options
bin/cortex \
  -Dconfig.file=/etc/cortex/application.conf \
  -J-Xms1G \
  -J-Xmx4G
```

**Sources:** [project/PackageSettings.scala:87-113](), [project/DockerSettings.scala:42-55]()

---

### Step 2: Access Web Interface

Open your browser and navigate to:
```
http://localhost:9001
```

If this is the first run (no users exist in the database), you will see the **Initial Setup** form.

---

### Step 3: Create SuperAdmin User

On first run, create the initial superAdmin user:

| Field | Description | Example |
|-------|-------------|---------|
| **Login** | Username (will be lowercased) | `admin` |
| **Name** | Display name | `System Administrator` |
| **Password** | Strong password | `(generate secure password)` |

This user will be created with:
- **Role:** `superAdmin` (full system access)
- **Organization:** `cortex` (special system organization)

**User Creation Process:**

```mermaid
graph TD
    InitialForm["Initial Setup Form<br/>No users exist"]
    SubmitForm["Submit credentials"]
    
    UserSrv["UserSrv.create()<br/>org.thp.cortex.services.UserSrv"]
    
    ValidateInput["Validate input<br/>- login required<br/>- name required<br/>- password required"]
    
    CheckNoUsers["Check: No users exist?"]
    
    CreateUser["Create User entity<br/>- login (lowercased)<br/>- name<br/>- password (hashed)<br/>- roles: [superAdmin]<br/>- organization: cortex<br/>- status: Ok"]
    
    SaveES["Save to Elasticsearch<br/>index: cortex<br/>type: user"]
    
    GenAPIKey["Generate API key<br/>UUID-based"]
    
    AuthContext["Create AuthContext<br/>Session established"]
    
    Redirect["Redirect to /index.html"]
    
    InitialForm --> SubmitForm
    SubmitForm --> UserSrv
    UserSrv --> ValidateInput
    ValidateInput --> CheckNoUsers
    
    CheckNoUsers -->|Yes| CreateUser
    CheckNoUsers -->|No| Error["Error: Not first run"]
    
    CreateUser --> SaveES
    SaveES --> GenAPIKey
    GenAPIKey --> AuthContext
    AuthContext --> Redirect
```

**Sources:** [app/org/thp/cortex/controllers/AuthenticationCtrl.scala:29-40]()

---

### Step 4: Create First Organization

After logging in as superAdmin, create your first organization:

1. Navigate to **Administration** → **Organizations**
2. Click **Add Organization**
3. Fill in details:
   - **Name:** e.g., `security-team`
   - **Description:** e.g., `Primary security operations team`
   - **Status:** `Active`

**Organization Model:**

```mermaid
erDiagram
    Organization ||--o{ User : "contains"
    Organization ||--o{ Worker : "has enabled workers"
    Organization ||--o{ Job : "owns jobs"
    
    Organization {
        string id PK
        string name UK
        enum status
        string description
    }
    
    User {
        string id PK
        string login UK
        string name
        array roles
        string organization FK
        enum status
        string apiKey
    }
    
    Worker {
        string id PK
        string workerDefinitionId FK
        string organization FK
        json configuration
        int rate
        string rateUnit
    }
    
    Job {
        string id PK
        string workerId FK
        string organization FK
        enum status
        string dataType
    }
```

**Sources:** [conf/application.sample](), core data models in elastic4play

---

### Step 5: Create Organization Users

Create users within your organization:

1. Navigate to **Administration** → **Users**
2. Click **Add User**
3. Fill in details:
   - **Login:** Username
   - **Name:** Display name
   - **Organization:** Select your organization
   - **Roles:** Choose from:
     - `read` - View jobs and reports only
     - `analyze` - Run analyses (includes read)
     - `orgAdmin` - Manage organization (includes analyze)
   - **Status:** `Active`

**Role Hierarchy:**

```mermaid
graph TB
    SuperAdmin["superAdmin<br/>System-wide access<br/>All organizations"]
    
    OrgAdmin["orgAdmin<br/>Organization management<br/>User management<br/>Worker configuration"]
    
    Analyze["analyze<br/>Submit jobs<br/>Run analyses<br/>View results"]
    
    Read["read<br/>View jobs<br/>View reports<br/>No execution"]
    
    SuperAdmin --> OrgAdmin
    OrgAdmin --> Analyze
    Analyze --> Read
    
    Note1["Permissions are cumulative:<br/>analyze includes read<br/>orgAdmin includes analyze"]
```

**Sources:** [app/org/thp/cortex/services/UserSrv.scala]() (implied), authentication/authorization flow

---

### Step 6: Enable Workers

Before you can run analyses, enable workers for your organization:

1. Navigate to **Organization** → **Analyzers** (or **Responders**)
2. Browse available workers from catalogs
3. For each worker you want to enable:
   - Click **Enable**
   - Configure parameters (API keys, URLs, etc.)
   - Set rate limiting if needed
   - Save configuration

**Worker Enablement Flow:**

```mermaid
sequenceDiagram
    participant Admin as "orgAdmin User"
    participant UI as "Web Interface"
    participant WorkerSrv as "WorkerSrv"
    participant ES as "Elasticsearch"
    
    Admin->>UI: Navigate to Analyzers
    UI->>WorkerSrv: List available WorkerDefinitions
    WorkerSrv->>ES: Query WorkerDefinitions
    ES-->>WorkerSrv: Definition list
    WorkerSrv-->>UI: Show available workers
    
    Admin->>UI: Click Enable on worker
    UI->>WorkerSrv: Enable worker for organization
    
    WorkerSrv->>ES: Create Worker instance<br/>- workerDefinitionId<br/>- organization<br/>- configuration (empty)
    ES-->>WorkerSrv: Worker instance created
    
    Admin->>UI: Configure worker parameters
    UI->>WorkerSrv: Update Worker configuration
    WorkerSrv->>ES: Update Worker document
    ES-->>WorkerSrv: Configuration saved
    
    WorkerSrv-->>UI: Worker ready
    UI-->>Admin: Worker enabled for org
```

**Sources:** [conf/application.sample:173-214]()

---

### Step 7: Verify Installation

Run a test analysis to verify everything is working:

1. Navigate to **Analyzers**
2. Select a simple analyzer (e.g., `MaxMind_GeoIP`)
3. Enter an observable (e.g., IP address `8.8.8.8`)
4. Click **Run**
5. Wait for results

**Initial Job Execution:**

```mermaid
graph LR
    SubmitJob["Submit Job<br/>dataType: ip<br/>data: 8.8.8.8"]
    
    JobSrv["JobSrv.create()<br/>org.thp.cortex.services.JobSrv"]
    
    ValidateWorker["Validate:<br/>- Worker enabled?<br/>- Supports dataType?<br/>- Under rate limit?"]
    
    CreateJob["Create Job entity<br/>status: Waiting"]
    
    SelectRunner["Select Runner:<br/>1. Kubernetes?<br/>2. Docker?<br/>3. Process?"]
    
    Execute["Execute Job"]
    
    ParseOutput["Parse output.json"]
    
    CreateReport["Create Report<br/>- summary<br/>- full<br/>- artifacts"]
    
    UpdateJob["Update Job<br/>status: Success"]
    
    SubmitJob --> JobSrv
    JobSrv --> ValidateWorker
    ValidateWorker --> CreateJob
    CreateJob --> SelectRunner
    SelectRunner --> Execute
    Execute --> ParseOutput
    ParseOutput --> CreateReport
    CreateReport --> UpdateJob
```

**Sources:** Job execution flow across multiple services

---

## Post-Installation Tasks

After successful initial setup:

| Task | Documentation Page |
|------|-------------------|
| Configure additional authentication methods | [Authentication Methods](#7.1) |
| Set up OAuth2/SSO | [OAuth2 & SSO Configuration](#7.2) |
| Enable and configure more workers | [Enabling & Configuring Workers](#6.2) |
| Set up worker rate limiting | [Rate Limiting & Caching](#6.3) |
| Configure Docker for worker execution | [Docker Runner](#5.4) |
| Set up Kubernetes for scale | [Kubernetes Runner](#5.5) |
| Integrate with TheHive | [TheHive Integration](#12.1) |
| Configure MISP integration | [MISP Integration](#12.2) |
| Set up TLS/SSL | [Proxy & SSL Configuration](#11.3) |
| Plan for production deployment | [Deployment Strategies](#10.5) |

---

## Troubleshooting Initial Setup

### Elasticsearch Connection Issues

**Symptom:** Cortex returns HTTP 520 on startup

**Check:**
```bash
# Verify Elasticsearch is running
curl http://localhost:9200

# Check Cortex logs for connection errors
sudo journalctl -u cortex -n 50
```

**Solution:** Ensure `search.uri` in `application.conf` matches your Elasticsearch endpoint.

**Sources:** [app/org/thp/cortex/controllers/AuthenticationCtrl.scala:31-32](), [conf/application.sample:11-18]()

---

### Cannot Create Initial User

**Symptom:** First-run form does not appear

**Cause:** Users already exist in database (from previous installation)

**Solution:**
```bash
# Delete Elasticsearch index to reset
curl -X DELETE http://localhost:9200/cortex

# Restart Cortex
sudo systemctl restart cortex
```

---

### Docker Workers Not Running

**Symptom:** Jobs fail with "Cannot connect to Docker daemon"

**Check:**
```bash
# Verify Docker socket is accessible
ls -la /var/run/docker.sock

# If using systemd, check user permissions
sudo usermod -aG docker cortex
sudo systemctl restart cortex
```

**Sources:** [app/org/thp/cortex/util/docker/DockerClient.scala:1-216](), [project/DockerSettings.scala:17-20]()

---

### Workers Not Appearing

**Symptom:** No workers shown in UI after enabling catalogs

**Check:**
```bash
# Verify catalog URLs are accessible
curl https://download.thehive-project.org/analyzers.json

# Check Cortex logs for download errors
sudo journalctl -u cortex | grep -i catalog
```

**Solution:** If behind a proxy, configure `play.ws.proxy` as shown in [Optional Configuration: HTTP Proxy](#optional-configuration-http-proxy).

**Sources:** [conf/application.sample:173-220](), [app/org/thp/cortex/services/CustomWSAPI.scala:21-33]()

---

## Next Steps

Once Cortex is running and you've created your first organization and users:

1. **Enable workers:** See [Worker Catalog & Discovery](#6.1)
2. **Run your first analysis:** See [Running Analyses](#9.2)
3. **Configure authentication:** See [Authentication Methods](#7.1)
4. **Integrate with TheHive:** See [TheHive Integration](#12.1)
5. **Set up production deployment:** See [Deployment Strategies](#10.5)

For development and customization:
- **Create custom analyzers:** See [Creating Custom Workers](#6.4)
- **Use the REST API:** See [Job Management API](#8.1)
- **Understand the architecture:** See [System Components](#3.1)

---

