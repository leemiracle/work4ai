<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/Douyin_TikTok_Download_API · page 6 Deployment Options · fetched 2026-11-17 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [app/main.py](app/main.py)
- [bash/install.sh](bash/install.sh)
- [bash/update.sh](bash/update.sh)
- [daemon/Douyin_TikTok_Download_API.service](daemon/Douyin_TikTok_Download_API.service)
- [docker-compose.yml](docker-compose.yml)
- [start.py](start.py)
- [start.sh](start.sh)

</details>



This page documents the various methods to deploy the Douyin_TikTok_Download_API service to make it available for use. For information about system configuration after deployment, see [Configuration](#2.3). For API reference documentation, see [API Reference](#3).

## Overview of Deployment Methods

The Douyin_TikTok_Download_API system can be deployed in multiple ways, each with its own advantages for different use cases:

| Deployment Method | Advantages | Recommended For |
|-------------------|------------|-----------------|
| Linux Service     | Full system integration, automatic startup | Production environments, dedicated servers |
| Docker Container  | Environment isolation, easy setup | Development, testing, cross-platform deployment |
| Docker Compose    | Multiple container management, simplified configuration | Complex deployments with additional services |

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Linux["Linux Service Deployment"]
        Docker["Docker Container Deployment"]
        DockerCompose["Docker Compose Deployment"]
    end
    
    User["User/Developer"] --> Linux
    User --> Docker
    User --> DockerCompose
    
    Linux --> LinuxSetup["Install dependencies, \n create service file, \n enable service"]
    Docker --> DockerSetup["Pull image, \n run container"]
    DockerCompose --> ComposeSetup["Configure docker-compose.yml, \n run docker-compose up"]
    
    LinuxSetup --> Service["System Service: \n Douyin_TikTok_Download_API.service"]
    DockerSetup --> Container["Docker Container: \n evil0ctal/douyin_tiktok_download_api"]
    ComposeSetup --> ComposeService["Compose Service: \n douyin_tiktok_download_api"]
    
    Service --> Application["Running Application"]
    Container --> Application
    ComposeService --> Application
    
    Application --> API["FastAPI Endpoints \n (/api/...)"]
    Application --> WebUI["PyWebIO Web Interface \n (/)"]
```

Sources: [bash/install.sh](), [Dockerfile](), [docker-compose.yml](), [daemon/Douyin_TikTok_Download_API.service]()

## Prerequisites for All Deployment Methods

Before deploying the system, ensure you have:

1. A server or machine with internet access
2. Proper network connectivity to access Douyin and TikTok services
   - Preferably deploy on servers located in regions with access to these services
   - Using US-based servers is recommended to avoid regional restrictions

Additionally, you'll need to prepare:

- **Cookies and authentication**: Required for accessing Douyin and TikTok APIs
  - You'll need to replace the default cookie values in configuration files after deployment
  - See [Configuration](#2.3) page for more details on cookie setup

Sources: [README.md:331-342]()

## Linux Service Deployment

This method uses a bash script to automate the installation process and set up the application as a system service.

### Step 1: Download and Run Installation Script

```bash
wget -O install.sh https://raw.githubusercontent.com/Evil0ctal/Douyin_TikTok_Download_API/main/bash/install.sh && sudo bash install.sh
```

The installation script performs the following operations:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "install.sh"
    participant System as "Linux System"
    participant Git as "Git Repository"
    participant Python as "Python Environment"
    participant SystemD as "Systemd Service"
    
    User->>Script: Execute script
    Script->>System: Update package lists
    Script->>System: Install dependencies<br>(git, python3, pip3, venv)
    Script->>System: Create directory structure<br>(/www/wwwroot)
    Script->>Git: Clone repository
    Script->>Python: Create virtual environment
    Script->>Python: Activate virtual environment
    Script->>Python: Install pip dependencies
    Script->>SystemD: Copy service file to<br>/etc/systemd/system/
    Script->>SystemD: Enable service
    Script->>SystemD: Start service
    Script-->>User: Display completion message
```

Sources: [bash/install.sh:1-62]()

### Step 2: Service Management

After installation, you can control the service using systemd commands:

| Operation | Command |
|-----------|---------|
| Start service | `sudo systemctl start Douyin_TikTok_Download_API.service` |
| Stop service | `sudo systemctl stop Douyin_TikTok_Download_API.service` |
| Enable at boot | `sudo systemctl enable Douyin_TikTok_Download_API.service` |
| Disable at boot | `sudo systemctl disable Douyin_TikTok_Download_API.service` |
| Check status | `sudo systemctl status Douyin_TikTok_Download_API.service` |
| Restart service | `sudo systemctl restart Douyin_TikTok_Download_API.service` |

### Step 3: Updating the Application

To update the application to the latest version:

```bash
cd /www/wwwroot/Douyin_TikTok_Download_API/bash && sudo bash update.sh
```

The update script will:
1. Pull the latest changes from GitHub
2. Update dependencies if needed
3. Restart the service to apply changes

Sources: [bash/update.sh:1-32](), [README.md:365-380]()

## Docker Deployment

Docker deployment offers an isolated environment and simpler setup process.

### Step 1: Pull the Docker Image

```bash
docker pull evil0ctal/douyin_tiktok_download_api:latest
```

### Step 2: Run the Docker Container

```bash
docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api
```

Command options explained:
- `-d`: Run container in detached mode (background)
- `--name douyin_tiktok_api`: Name the container
- `-p 80:80`: Map host port 80 to container port 80

```mermaid
flowchart TD
    subgraph "Docker Deployment Process"
        Pull["Pull Image: \n docker pull evil0ctal/douyin_tiktok_download_api"]
        Run["Run Container: \n docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api"]
        Verify["Verify Container: \n docker ps"]
    end
    
    Pull --> Run
    Run --> Verify
    
    subgraph "Docker Container Internals"
        Container["Container: douyin_tiktok_api"]
        Entrypoint["Entrypoint: start.sh"]
        App["Python Application: start.py"]
        Services["FastAPI + PyWebIO Services"]
    end
    
    Container --> Entrypoint
    Entrypoint --> App
    App --> Services
    
    Client["Web Client"] --> |"HTTP Port 80"| Services
```

Sources: [Dockerfile:1-27](), [start.sh:1-4](), [README.md:394-408]()

### Step 3: Container Management

Common Docker container management commands:

| Operation | Command |
|-----------|---------|
| Check running containers | `docker ps` |
| Stop container | `docker stop douyin_tiktok_api` |
| Start container | `docker start douyin_tiktok_api` |
| Remove container | `docker rm douyin_tiktok_api` |
| View container logs | `docker logs douyin_tiktok_api` |

### Step 4: Advanced Docker Configuration

For more advanced deployments, you can use volume mounts to persist configuration:

```bash
docker run -d --name douyin_tiktok_api -p 80:80 \
  -v /path/to/douyin_config:/app/crawlers/douyin/web \
  -v /path/to/tiktok_web_config:/app/crawlers/tiktok/web \
  -v /path/to/tiktok_app_config:/app/crawlers/tiktok/app \
  evil0ctal/douyin_tiktok_download_api
```

This allows you to modify configuration files without rebuilding the container.

Sources: [README.md:430-443]()

## Docker Compose Deployment

Docker Compose provides a way to define and run multi-container Docker applications.

### Step 1: Create docker-compose.yml

Create a file named `docker-compose.yml` with the following content:

```yaml
version: "3.9"
services:
  douyin_tiktok_download_api:
    image: evil0ctal/douyin_tiktok_download_api
    network_mode: host
    container_name: douyin_tiktok_download_api
    restart: always
    volumes:
      - ./douyin_tiktok_download_api/douyin_web/config.yaml:/app/crawlers/douyin/web/config.yaml
      - ./douyin_tiktok_download_api/tiktok_web/config.yaml:/app/crawlers/tiktok/web/config.yaml
      - ./douyin_tiktok_download_api/tiktok_app/config.yaml:/app/crawlers/tiktok/app/config.yaml
    environment:
      TZ: Asia/Shanghai
      PUID: 1026
      PGID: 100
    privileged: true
```

### Step 2: Create Configuration Directories

Before starting, create the necessary directory structure for configuration files:

```bash
mkdir -p ./douyin_tiktok_download_api/douyin_web/
mkdir -p ./douyin_tiktok_download_api/tiktok_web/
mkdir -p ./douyin_tiktok_download_api/tiktok_app/
```

### Step 3: Run Docker Compose

```bash
docker-compose up -d
```

To stop the services:

```bash
docker-compose down
```

Sources: [docker-compose.yml:1-18]()

## Application Structure and Connections

Understanding how the application components connect is helpful for deployment troubleshooting:

```mermaid
graph TD
    subgraph "Douyin_TikTok_Download_API System"
        Main["start.py - Main Entry Point"]
        AppMain["app/main.py - FastAPI App"]
        APIRouter["app/api/router.py - API Routes"]
        PyWebIO["app/web/app.py - Web Interface"]
        Config["config.yaml - Main Configuration"]
        
        subgraph "Platform Configurations"
            DouyinConfig["crawlers/douyin/web/config.yaml"]
            TikTokWebConfig["crawlers/tiktok/web/config.yaml"]
            TikTokAppConfig["crawlers/tiktok/app/config.yaml"]
        end
    end
    
    Main --> AppMain
    AppMain --> APIRouter
    AppMain --> PyWebIO
    AppMain --> Config
    APIRouter --> DouyinConfig
    APIRouter --> TikTokWebConfig
    APIRouter --> TikTokAppConfig
    
    External["External Systems (Browser/Client)"] --> |"HTTP/PORT 80"| Main
```

Sources: [app/main.py:36-147](), [start.py:36-41]()

## Post-Deployment Steps

After successful deployment, regardless of the method chosen:

1. **Verify the installation**: Access the API documentation at `http://your-server-ip/docs`
2. **Configure cookies**: Update the cookie values in the platform configuration files
   - `/crawlers/douyin/web/config.yaml`
   - `/crawlers/tiktok/web/config.yaml`
   - `/crawlers/tiktok/app/config.yaml`
3. **Restart the service**: Apply changes by restarting the service or container

Sources: [README.md:331-342]()

## Deployment Recommendations

For production environments:
- Use Docker deployment for better isolation and easier updates
- Set up a reverse proxy (like Nginx) for SSL termination and additional security
- Deploy in a region with good access to TikTok and Douyin services (US-based servers recommended)
- Implement proper monitoring and logging for the service

For development environments:
- The Linux service deployment is simpler for debugging
- Use Docker with volume mounts for configuration files to test changes quickly

Sources: [README.md:346-348]()

---

