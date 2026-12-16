<!-- source: DeepWiki mcp.deepwiki.com · repo songquanpeng/one-api · page 6 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page provides a comprehensive overview of the different ways to deploy One API, a system that provides unified access to various AI models through a standardized OpenAI-compatible API. This document covers deployment methods, configuration options, and best practices to help you successfully set up One API in various environments.

For specific details about building One API from source, see [Building from Source](#6.1). For Docker deployment details, see [Docker Deployment](#6.2). For CI/CD pipeline information, see [CI/CD Pipeline](#6.3).

## Deployment Options Overview

One API can be deployed using several methods to accommodate different use cases and environments:

```mermaid
flowchart TD
    OneAPI["One API System"]
    
    OneAPI --> DockerDeploy["Docker Deployment"]
    OneAPI --> DockerCompose["Docker Compose Deployment"]
    OneAPI --> ManualDeploy["Manual Deployment"]
    OneAPI --> MultiMachine["Multi-Machine Deployment"]
    OneAPI --> ThirdParty["Third-Party Platform Deployment"]
    
    DockerDeploy --> SingleContainer["Single Container Setup"]
    DockerDeploy --> WithNginx["With Nginx Proxy"]
    
    ManualDeploy --> BuildSource["Build from Source"]
    ManualDeploy --> RunBinary["Run Binary"]
    
    MultiMachine --> MasterNode["Master Node"]
    MultiMachine --> SlaveNodes["Slave Nodes"]
    
    ThirdParty --> Sealos["Sealos"]
    ThirdParty --> Zeabur["Zeabur"]
    ThirdParty --> Render["Render"]
```

Sources: README.md

## Docker Deployment

Docker provides the simplest deployment method for One API, offering easy setup and isolation.

### Basic Docker Deployment

The following command deploys One API using Docker with SQLite:

```bash
docker run --name one-api -d --restart always -p 3000:3000 -e TZ=Asia/Shanghai -v /home/ubuntu/data/one-api:/data justsong/one-api
```

For MySQL deployment, add the SQL_DSN environment variable:

```bash
docker run --name one-api -d --restart always -p 3000:3000 -e SQL_DSN="root:123456@tcp(localhost:3306)/oneapi" -e TZ=Asia/Shanghai -v /home/ubuntu/data/one-api:/data justsong/one-api
```

Key parameters:
- `--name one-api`: Sets the container name
- `-d`: Runs container in detached mode
- `--restart always`: Automatically restarts the container
- `-p 3000:3000`: Maps port 3000 from container to host
- `-v /home/ubuntu/data/one-api:/data`: Mount point for persistent data

If the default Docker image is unavailable, use the GitHub Docker image: `ghcr.io/songquanpeng/one-api`

To update your Docker deployment:

```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock containrrr/watchtower -cR
```

Sources: README.md, Dockerfile

## Docker Compose Deployment

Docker Compose simplifies deployment with multiple services. Create a docker-compose.yml file and run:

```bash
docker-compose up -d
```

This method supports MySQL by default and stores data in the `./data/mysql` folder.

To check deployment status:

```bash
docker-compose ps
```

Sources: README.md

## System Architecture in Deployment

The following diagram illustrates the main components in a typical One API deployment:

```mermaid
flowchart TB
    Client["Client Applications"] 
    
    subgraph "One API Deployment"
        OneAPIService["One API Service\n(main.go)"]
        DB[(Database\nSQLite/MySQL)]
        Redis[(Redis Cache\nOptional)]
        Config["Configuration\n(environment variables)"]
        
        OneAPIService <--> DB
        OneAPIService <--> Redis
        Config --> OneAPIService
    end
    
    subgraph "External Components"
        Nginx["Nginx Proxy\n(Optional)"]
        LetsEncrypt["Let's Encrypt\n(For HTTPS)"]
        AIProviders["AI Providers\n(OpenAI, Azure, etc.)"]
    end
    
    Client --> Nginx
    Nginx --> OneAPIService
    LetsEncrypt --> Nginx
    OneAPIService --> AIProviders
```

Sources: README.md, go.mod, Dockerfile

## Manual Deployment

For manual deployment, you need to either compile the application from source or download pre-built binaries.

### Building from Source

1. Clone the repository:
   ```bash
   git clone https://github.com/songquanpeng/one-api.git
   ```

2. Build the frontend:
   ```bash
   cd one-api/web/default
   npm install
   npm run build
   ```

3. Build the backend:
   ```bash
   cd ../..
   go mod download
   go build -ldflags "-s -w" -o one-api
   ```

### Running the Binary

After building or downloading:

```bash
chmod u+x one-api
./one-api --port 3000 --log-dir ./logs
```

Access One API at http://localhost:3000/ with initial credentials:
- Username: `root`
- Password: `123456`

Sources: README.md, go.mod

## Multi-Machine Deployment

One API supports multi-machine deployment for high availability and load balancing.

```mermaid
flowchart TB
    Clients["Client Applications"]
    
    subgraph "Master Node"
        MasterService["One API Master\n(NODE_TYPE=master)"]
        WebUI["Web Interface\n(./web)"]
    end
    
    subgraph "Slave Nodes"
        SlaveService1["One API Slave 1\n(NODE_TYPE=slave)"]
        SlaveService2["One API Slave 2\n(NODE_TYPE=slave)"]
    end
    
    subgraph "Shared Resources"
        SharedDB[(MySQL Database)]
        RedisCache1[(Redis Cache\nSlave 1)]
        RedisCache2[(Redis Cache\nSlave 2)]
    end
    
    Clients --> MasterService
    Clients --> SlaveService1
    Clients --> SlaveService2
    
    MasterService <--> SharedDB
    SlaveService1 <--> SharedDB
    SlaveService2 <--> SharedDB
    
    SlaveService1 <--> RedisCache1
    SlaveService2 <--> RedisCache2
    
    SlaveService1 -.-> MasterService
    SlaveService2 -.-> MasterService
```

### Multi-Machine Deployment Requirements

1. All servers must use the same `SESSION_SECRET` value
2. MySQL database is required (via `SQL_DSN`), not SQLite
3. All slave servers must set `NODE_TYPE=slave`
4. Set `SYNC_FREQUENCY` for periodic configuration synchronization
5. Slave servers can set `FRONTEND_BASE_URL` to redirect UI requests to master
6. Each slave server should have its own Redis instance configured with `REDIS_CONN_STRING`
7. Master server may also need Redis if database latency is high

Sources: README.md

## Deployment to Third-Party Platforms

### Sealos Deployment

Sealos provides international servers with high concurrency and dynamic scaling. Deploy by clicking the "Deploy on Sealos" button in the repository readme.

### Zeabur Deployment

To deploy on Zeabur:

1. Fork the repository
2. Create a new project in Zeabur
3. Add MySQL service and create database: `create database one-api`
4. Add your fork as a Git service
5. Configure environment variables:
   - `PORT`: 3000
   - `SQL_DSN`: MySQL connection string
6. Redeploy and configure domain settings

### Render Deployment

Render supports direct Docker image deployment without forking. Visit https://dashboard.render.com to deploy.

Sources: README.md

## Nginx Configuration

For production deployments, using Nginx as a reverse proxy is recommended:

```nginx
server{
   server_name openai.justsong.cn;  # Modify with your domain

   location / {
          client_max_body_size  64m;
          proxy_http_version 1.1;
          proxy_pass http://localhost:3000;  # Modify port if needed
          proxy_set_header Host $host;
          proxy_set_header X-Forwarded-For $remote_addr;
          proxy_cache_bypass $http_upgrade;
          proxy_set_header Accept-Encoding gzip;
          proxy_read_timeout 300s;  # Longer timeout for GPT-4
   }
}
```

### HTTPS Configuration with Let's Encrypt

After setting up Nginx, configure HTTPS using Let's Encrypt:

```bash
# Install certbot on Ubuntu
sudo snap install --classic certbot
sudo ln -s /snap/bin/certbot /usr/bin/certbot
# Generate certificate and update Nginx config
sudo certbot --nginx
# Follow prompts
sudo service nginx restart
```

Sources: README.md

## Configuration Options

### Key Environment Variables

One API supports configuration through environment variables, which can be set in a `.env` file.

| Variable | Description | Example |
|----------|-------------|---------|
| REDIS_CONN_STRING | Redis connection string | redis://default:redispw@localhost:49153 |
| SESSION_SECRET | Session encryption key | random_string |
| SQL_DSN | Database connection string | root:123456@tcp(localhost:3306)/oneapi |
| LOG_SQL_DSN | Separate database for logs | root:123456@tcp(localhost:3306)/oneapi-logs |
| NODE_TYPE | Node type (master/slave) | slave |
| SYNC_FREQUENCY | Config sync interval (seconds) | 60 |
| FRONTEND_BASE_URL | Frontend redirect URL | https://openai.justsong.cn |
| MEMORY_CACHE_ENABLED | Enable memory caching | true |
| BATCH_UPDATE_ENABLED | Enable batch DB updates | true |
| CHANNEL_UPDATE_FREQUENCY | Balance update interval (minutes) | 1440 |
| CHANNEL_TEST_FREQUENCY | Channel test interval (minutes) | 1440 |
| INITIAL_ROOT_TOKEN | Initial root user token | sk-xxxxxxxx |
| INITIAL_ROOT_ACCESS_TOKEN | Initial system access token | sk-xxxxxxxx |

### Command Line Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| --port | Server listening port | --port 3000 |
| --log-dir | Log directory | --log-dir ./logs |
| --version | Print version and exit | --version |
| --help | Show help | --help |

Sources: README.md

## Request Flow in Deployment

The following diagram shows how client requests flow through the One API system:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Nginx as "Nginx Proxy"
    participant OneAPI as "One API Service"
    participant DB as "Database"
    participant Redis as "Redis Cache"
    participant AI as "AI Provider API"

    Client->>Nginx: API Request
    Nginx->>OneAPI: Forward Request
    
    OneAPI->>Redis: Check Token/Rate Limit
    Redis-->>OneAPI: Cache Result
    
    alt Cache Miss
        OneAPI->>DB: Query Information
        DB-->>OneAPI: Database Result
    end
    
    OneAPI->>AI: Forward to AI Provider
    AI-->>OneAPI: AI Response
    
    OneAPI->>DB: Log Request/Update Quota
    OneAPI-->>Nginx: Return Response
    Nginx-->>Client: Return Response
```

Sources: README.md

## Deployment Security Considerations

When deploying One API:

1. **Change default credentials** immediately after deployment (default: root/123456)
2. **Use HTTPS** for all production deployments
3. Configure appropriate **rate limits** using environment variables
4. Restrict access to the admin interface using firewall rules
5. Keep the system updated with security patches

## Troubleshooting Deployment Issues

| Issue | Solution |
|-------|----------|
| Docker startup failure | Add `--privileged=true` to Docker command |
| Cannot pull Docker image | Try GitHub mirror: `ghcr.io/songquanpeng/one-api` |
| Blank page after deployment | Check Nginx configuration and proxy settings |
| "Too many connections" error | Reduce `SQL_MAX_OPEN_CONNS` or enable `BATCH_UPDATE_ENABLED` |
| Database consistency error | Clean up invalid channel references in ability table |

Sources: README.md

## Monitoring Deployed Instances

For monitoring:

1. Configure `CHANNEL_UPDATE_FREQUENCY` and `CHANNEL_TEST_FREQUENCY` for health checks
2. Check logs in the configured log directory
3. Use Docker commands to view container logs: `docker logs one-api`
4. Set up [Message Pusher](https://github.com/songquanpeng/message-pusher) to receive alerts

Sources: README.md

---

