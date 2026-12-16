<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/Douyin_TikTok_Download_API · page 2 Installation and Setup · fetched 2026-11-17 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/main.py](app/main.py)
- [bash/install.sh](bash/install.sh)
- [bash/update.sh](bash/update.sh)
- [daemon/Douyin_TikTok_Download_API.service](daemon/Douyin_TikTok_Download_API.service)
- [requirements.txt](requirements.txt)
- [start.sh](start.sh)

</details>



This document provides detailed instructions for installing and configuring the Douyin_TikTok_Download_API system. For an overview of the system's architecture and features, see [Overview](#1) and [System Architecture](#1.1).

## System Requirements

Before installing the Douyin_TikTok_Download_API, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (recommended), macOS, or Windows |
| Python | Python 3.8 or higher |
| Network | Access to Douyin, TikTok, and Bilibili services |
| Server Location | US-based server recommended for optimal performance |

### Required Python Dependencies

The system requires several Python libraries that will be automatically installed during setup:

```
fastapi==0.110.2
httpx==0.27.0
pywebio==1.8.3
uvicorn==0.29.0
pydantic==2.7.0
PyYAML==6.0.1
```

A complete list of dependencies can be found in the requirements.txt file.

Sources: [requirements.txt:1-37]()

## Installation Methods

The Douyin_TikTok_Download_API can be installed using three different methods, depending on your needs and environment.

```mermaid
flowchart LR
    subgraph "Installation Methods"
        direction TB
        A["1. Linux One-Click Script"] --> A1["System Service"]
        B["2. Docker Container"] --> B1["Isolated Container"]
        C["3. Python Package"] --> C1["Library Integration"]
    end

    A1 --> D["Full API + Web Interface"]
    B1 --> D
    C1 --> E["API Functions Only"]

    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [README.md:342-462](), [bash/install.sh:1-62]()

### Method 1: Linux One-Click Installation

This method provides a complete system service installation using a bash script.

1. Run the installation script:

```bash
wget -O install.sh https://raw.githubusercontent.com/Evil0ctal/Douyin_TikTok_Download_API/main/bash/install.sh && sudo bash install.sh
```

2. The script will:
   - Install required packages (Git, Python3, PIP)
   - Clone the repository to `/www/wwwroot/Douyin_TikTok_Download_API`
   - Create a Python virtual environment
   - Install dependencies
   - Set up and start a system service

3. After installation, the service will be running at `http://localhost:80`

#### Service Management

Control the service using the following commands:

```bash
# Start the service
sudo systemctl start Douyin_TikTok_Download_API.service

# Stop the service
sudo systemctl stop Douyin_TikTok_Download_API.service

# Enable auto-start at boot
sudo systemctl enable Douyin_TikTok_Download_API.service

# Disable auto-start
sudo systemctl disable Douyin_TikTok_Download_API.service
```

#### Updating the Installation

To update an existing installation:

```bash
cd /www/wwwroot/Douyin_TikTok_Download_API/bash && sudo bash update.sh
```

Sources: [bash/install.sh:1-62](), [bash/update.sh:1-32](), [daemon/Douyin_TikTok_Download_API.service:1-15]()

### Method 2: Docker Deployment

Docker provides a simple, isolated deployment option that works across platforms.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Docker as "Docker Engine"
    participant Image as "evil0ctal/douyin_tiktok_download_api"
    participant Container as "douyin_tiktok_api Container"
    participant API as "API Server (port 80)"
    
    User->>Docker: docker pull evil0ctal/douyin_tiktok_download_api:latest
    Docker->>Image: Pull image
    User->>Docker: docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api
    Docker->>Container: Create and start container
    Container->>API: Start API server
    User->>API: Access API at http://localhost
```

1. Pull the Docker image:

```bash
docker pull evil0ctal/douyin_tiktok_download_api:latest
```

2. Run the container:

```bash
docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api
```

3. Verify the container is running:

```bash
docker ps
```

#### Advanced Docker Configuration

For advanced users, you can customize the Docker deployment:

```bash
docker run -d --name douyin_tiktok_api -p 80:80 \
  -v /path/to/your/data:/data \
  evil0ctal/douyin_tiktok_download_api
```

To stop and remove the container:

```bash
docker stop douyin_tiktok_api
docker rm douyin_tiktok_api
```

Sources: [README.md:382-462]()

### Method 3: Python Package (Library Usage)

To use the API as a library in your Python projects:

1. Install the package:

```bash
pip install douyin-tiktok-scraper
```

2. Basic usage example:

```python
import asyncio
from douyin_tiktok_scraper.scraper import Scraper

api = Scraper()

async def hybrid_parsing(url: str) -> dict:
    # Hybrid parsing (Douyin/TikTok URL)
    result = await api.hybrid_parsing(url)
    print(f"The hybrid parsing result:\n {result}")
    return result

asyncio.run(hybrid_parsing(url=input("Paste Douyin/TikTok/Bilibili share URL here: ")))
```

Sources: [README.md:242-261]()

## Configuration

After installation, you'll need to configure the system for optimal performance. The system uses YAML configuration files for different components.

```mermaid
graph TD
    subgraph "Configuration Files Structure"
        MainConfig["config.yaml\n(Main configuration)"]
        
        MainConfig --> WebConfig["app/web/config.yaml\n(Web interface settings)"]
        MainConfig --> APIConfig["app/api/config.yaml\n(API settings)"]
        
        subgraph "Crawler Configurations"
            DouyinConfig["crawlers/douyin/web/config.yaml\n(Douyin crawler settings)"]
            TikTokWebConfig["crawlers/tiktok/web/config.yaml\n(TikTok web crawler settings)"]
            TikTokAppConfig["crawlers/tiktok/app/config.yaml\n(TikTok app crawler settings)"]
            BilibiliConfig["crawlers/bilibili/web/config.yaml\n(Bilibili crawler settings)"]
        end
    end
    
    style MainConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
    style DouyinConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
    style TikTokWebConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
    style TikTokAppConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [app/main.py:52-56](), [README.md:446-451]()

### Critical Configuration: Platform Cookies

**Important:** For the API to function correctly, you must update the cookie configurations for each platform:

1. Obtain the cookies from your browser after logging into:
   - Douyin website
   - TikTok website

2. Update the following cookie configuration files:
   - `/crawlers/douyin/web/config.yaml`
   - `/crawlers/tiktok/web/config.yaml`
   - `/crawlers/tiktok/app/config.yaml`

**Note:** Without valid cookies, the API will encounter rate limiting and may not function correctly.

Sources: [README.md:331-337]()

### Server Configuration

The main server settings are in `config.yaml` at the project root:

```yaml
API:
  Host_IP: "0.0.0.0"  # Change to specific IP if needed
  Host_Port: 80       # Web server port
  Version: "4.0.0"    # Current version
  Docs_URL: "/docs"   # API documentation URL
  Redoc_URL: "/redoc" # Redoc documentation URL

Web:
  PyWebIO_Enable: true  # Enable/disable web interface
```

After changing configuration, restart the service to apply changes:

```bash
sudo systemctl restart Douyin_TikTok_Download_API.service
```

Sources: [app/main.py:52-146]()

## Deployment Recommendations

### Server Location

It's recommended to deploy the service on US-based servers for optimal access to TikTok services. Some regions may experience connectivity issues or rate limiting.

### Resource Requirements

Minimum recommended server specifications:

| Resource | Minimum Requirement |
|----------|---------------------|
| CPU | 1 core |
| RAM | 1 GB |
| Disk | 10 GB |
| Network | 5 Mbps |

For high-traffic deployments, consider scaling resources accordingly.

### Security Considerations

Since the API works with third-party authentication credentials (cookies):

1. Restrict access to your API server if deployed publicly
2. Use HTTPS if exposing the API endpoint over the internet
3. Regularly update cookies as they expire

Sources: [README.md:342-345]()

## Troubleshooting

If you encounter issues after installation:

1. Check if the service is running:
   ```bash
   sudo systemctl status Douyin_TikTok_Download_API.service
   ```

2. Verify API accessibility:
   ```bash
   curl http://localhost/api/hybrid/video_data?url=https://www.douyin.com/video/7126745726494821640
   ```

3. Update cookies if you receive authentication errors

4. Check logs for detailed error information:
   ```bash
   journalctl -u Douyin_TikTok_Download_API.service -f
   ```

For further troubleshooting assistance, see [Troubleshooting and FAQ](#7).

Sources: [README.md:331-341]()

---

