<!-- source: DeepWiki mcp.deepwiki.com · repo chrisleekr/binance-trading-bot · page 7 Deployment and Operations · fetched 2026-11-12 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push.yml](.github/workflows/push.yml)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [app/helpers/logger.js](app/helpers/logger.js)
- [docker-compose.rpi.yml](docker-compose.rpi.yml)
- [docker-compose.server.yml](docker-compose.server.yml)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tradingview/main.py](tradingview/main.py)
- [tradingview/requirements.txt](tradingview/requirements.txt)

</details>



This document describes the deployment options and operational aspects of the Binance Trading Bot. It covers how to deploy the bot in various environments, configure it correctly, and maintain it during operation. For information about the system architecture, see [Core Architecture](#3).

## 1. Deployment Overview

The Binance Trading Bot is designed to be deployed using Docker containers, making it portable across different environments. The system supports three main deployment scenarios:

1. **Development Environment** - For testing and development
2. **Production Server Environment** - For stable production deployment
3. **Raspberry Pi Environment** - Optimized for ARM-based devices

```mermaid
flowchart TB
    subgraph "Deployment Options"
        dev["Development Environment"]
        prod["Production Server Environment"]
        rpi["Raspberry Pi Environment"]
    end

    subgraph "Docker Components"
        botContainer["binance-bot Container"]
        tradingViewContainer["tradingview Container"]
        redisContainer["binance-redis Container"]
        mongoContainer["binance-mongo Container"]
        mongoExpressContainer["binance-mongo-express Container<br>(Development Only)"]
    end

    dev --> |"docker-compose.yml"| botContainer
    prod --> |"docker-compose.server.yml"| botContainer
    rpi --> |"docker-compose.rpi.yml"| botContainer

    botContainer --> redisContainer
    botContainer --> mongoContainer
    botContainer --> tradingViewContainer
    mongoContainer <--> mongoExpressContainer
```

Sources: [docker-compose.yml](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml), [docker-compose.server.yml](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.server.yml), [docker-compose.rpi.yml](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.rpi.yml)

## 2. System Components

The bot consists of several containerized components that work together:

| Component | Image | Purpose |
|-----------|-------|---------|
| binance-bot | chrisleekr/binance-trading-bot:latest | Main application (Node.js backend + React frontend) |
| tradingview | chrisleekr/binance-trading-bot:tradingview | TradingView technical analysis service (Python) |
| binance-redis | redis:6.2.4 | Cache for real-time data |
| binance-mongo | mongo:3.2.20-jessie (or apcheamitru/arm32v7-mongo:3.2.20 for RPi) | Persistent database storage |
| binance-mongo-express | mongo-express:0.54 (dev only) | MongoDB administration interface |

Sources: [docker-compose.yml:4-91](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml), [docker-compose.server.yml:4-62](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.server.yml), [docker-compose.rpi.yml:4-63](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.rpi.yml)

## 3. Deployment Options

### 3.1 Prerequisites

Before deploying the bot, ensure you have:

1. Docker and Docker Compose installed
2. Git installed (for pulling the source code)
3. Binance API keys (either test or live)
4. Minimum system requirements:
   - 1GB RAM
   - 10GB storage space
   - Internet connection

### 3.2 Development Deployment

The development deployment is suitable for testing and modifying the bot's source code.

1. Clone the repository:
   ```bash
   git clone https://github.com/chrisleekr/binance-trading-bot.git
   cd binance-trading-bot
   ```

2. Create environment configuration file:
   ```bash
   cp .env.dist .env
   ```

3. Edit `.env` file to add your API keys and other settings

4. Launch using docker-compose:
   ```bash
   docker-compose up -d
   ```

This configuration mounts source code volumes, enabling hot-reloading for development.

Sources: [README.md:301-303](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.yml:4-91](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

### 3.3 Production Server Deployment

For production deployment, use the pre-built Docker images from DockerHub:

1. Clone the repository:
   ```bash
   git clone https://github.com/chrisleekr/binance-trading-bot.git
   cd binance-trading-bot
   ```

2. Create environment configuration file:
   ```bash
   cp .env.dist .env
   ```

3. Edit `.env` file to add your API keys and other settings

4. Pull and launch the production containers:
   ```bash
   docker-compose -f docker-compose.server.yml pull
   docker-compose -f docker-compose.server.yml up -d
   ```

The production deployment doesn't mount code volumes and uses pre-built images for better stability.

Sources: [README.md:292-297](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.server.yml:4-62](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.server.yml)

### 3.4 Raspberry Pi Deployment

For Raspberry Pi (ARM architecture) deployment:

1. Clone the repository:
   ```bash
   git clone https://github.com/chrisleekr/binance-trading-bot.git
   cd binance-trading-bot
   ```

2. Create environment configuration file:
   ```bash
   cp .env.dist .env
   ```

3. Edit `.env` file to add your API keys and other settings

4. Launch using the Raspberry Pi specific docker-compose file:
   ```bash
   docker-compose -f docker-compose.rpi.yml pull
   docker-compose -f docker-compose.rpi.yml up -d
   ```

This configuration uses ARM-compatible MongoDB container (version 3.2.20) and compatible Redis version.

Sources: [docker-compose.rpi.yml:4-63](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.rpi.yml)

### 3.5 Stackfile Deployment (Portainer)

For deployment using Portainer:

1. In Portainer, create a new Stack
2. Copy content of `docker-stack.yml` or upload the file
3. Set environment variables for `binance-bot` service
4. Launch the stack

Sources: [README.md:320-328](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md)

## 4. Environment Configuration

### 4.1 Essential Environment Variables

The bot is configured through environment variables. The most important ones are:

| Environment Variable | Description | Example Value |
|----------------------|-------------|---------------|
| BINANCE_LIVE_API_KEY | Binance API key (live trading) | (from Binance) |
| BINANCE_LIVE_SECRET_KEY | Binance API secret (live trading) | (from Binance) |
| BINANCE_TEST_API_KEY | Binance test network API key | (from Binance test network) |
| BINANCE_TEST_SECRET_KEY | Binance test network API secret | (from Binance test network) |
| BINANCE_MODE | Trading mode (test or live) | test |
| BINANCE_LOG_LEVEL | Logging verbosity | INFO |
| BINANCE_AUTHENTICATION_ENABLED | Enable frontend password protection | true |
| BINANCE_AUTHENTICATION_PASSWORD | Frontend password | (your secure password) |

Sources: [README.md:282-296](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.yml:18-29](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

### 4.2 Advanced Configuration

Additional environment variables for advanced configuration:

| Environment Variable | Description | Example Value |
|----------------------|-------------|---------------|
| BINANCE_SLACK_ENABLED | Enable Slack notifications | true |
| BINANCE_SLACK_WEBHOOK_URL | Slack webhook URL | (from Slack) |
| BINANCE_SLACK_CHANNEL | Slack channel name | #binance |
| BINANCE_LOCAL_TUNNEL_ENABLED | Enable local tunnel for external access | true |
| BINANCE_LOCAL_TUNNEL_SUBDOMAIN | Local tunnel subdomain | binance |
| BINANCE_TRADINGVIEW_LOG_LEVEL | TradingView service log level | INFO |

Sources: [README.md:282-296](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.yml:18-29](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml), [docker-compose.yml:44-48](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

## 5. Continuous Integration and Deployment

The bot uses GitHub Actions for continuous integration and deployment of Docker images.

```mermaid
flowchart TD
    push["Code Push to GitHub"]
    test["Run Tests & Linting"]
    build["Build Docker Images"]
    docker["Push to Docker Hub"]
    deploy["Deploy to Environment"]

    push --> test
    test --> build
    build --> docker
    docker --> deploy

    subgraph "Docker Hub Images"
        mainImage["chrisleekr/binance-trading-bot:latest<br>Main Application"]
        tvImage["chrisleekr/binance-trading-bot:tradingview<br>TradingView Service"]
        devImage["chrisleekr/binance-trading-bot:development<br>Development Image"]
    end

    build --> mainImage
    build --> tvImage
    build --> devImage
```

Sources: [.github/workflows/push.yml:1-83](https://github.com/chrisleekr/binance-trading-bot/blob/master/.github/workflows/push.yml), [package.json:13-22](https://github.com/chrisleekr/binance-trading-bot/blob/master/package.json)

### 5.1 Docker Build Commands

The following scripts are available in `package.json` for building Docker images:

| Command | Description |
|---------|-------------|
| `npm run docker:build` | Build production Docker images |
| `npm run docker:build:dev` | Build development Docker images |
| `npm run docker:build:win` | Build Docker images on Windows |
| `npm run docker:buildx` | Build multi-platform Docker images |

Sources: [package.json:13-22](https://github.com/chrisleekr/binance-trading-bot/blob/master/package.json)

## 6. Operational Tasks

### 6.1 Accessing the Web Interface

After successful deployment, the web interface is accessible at:

- `http://[your-host]:8080` (default port)

If local tunnel is enabled, the application will generate a public URL, which will be sent to your configured Slack channel.

For security, use the authentication password configured in `BINANCE_AUTHENTICATION_PASSWORD`.

Sources: [README.md:322](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.yml:30-31](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

### 6.2 Logging

#### 6.2.1 Bot Logs

The bot logs are managed using Bunyan and configured by the `BINANCE_LOG_LEVEL` environment variable:

- `ERROR` - Only errors
- `WARN` - Warnings and errors
- `INFO` - Informational messages (default for production)
- `DEBUG` - Detailed information for debugging
- `TRACE` - Very verbose logging (default if not specified)

Logs are stored in MongoDB for persistence and displayed in the web interface.

```mermaid
flowchart LR
    subgraph "Logging System"
        logger["Logger (Bunyan)"]
        stdout["Standard Output"]
        mongodb["MongoDB (trailing-trade-logs)"]
        frontend["Web UI Logs View"]
    end

    appEvent["Application Event"] --> logger
    logger --> stdout
    logger --> mongodb
    mongodb --> frontend
```

Sources: [app/helpers/logger.js:50-65](https://github.com/chrisleekr/binance-trading-bot/blob/master/app/helpers/logger.js), [docker-compose.yml:32-35](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

#### 6.2.2 TradingView Service Logs

The TradingView service logs are configured using the `BINANCE_TRADINGVIEW_LOG_LEVEL` environment variable:

- `CRITICAL` - Critical errors only
- `ERROR` - Error messages
- `WARNING` - Warnings and errors
- `INFO` - Informational messages (default)
- `DEBUG` - Detailed debugging information

Sources: [tradingview/main.py:11-16](https://github.com/chrisleekr/binance-trading-bot/blob/master/tradingview/main.py), [docker-compose.yml:47](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

### 6.3 Backup and Restore

For backup and restoration of the bot's configuration and data:

#### 6.3.1 Manual Database Backup

The bot stores its configuration in MongoDB. To back up:

1. Use the web interface's Backup/Restore feature (recommended)
2. Or manually extract data from MongoDB container:
   ```bash
   docker exec -it binance-mongo mongodump --out /data/db/backup
   docker cp binance-mongo:/data/db/backup ./backup
   ```

#### 6.3.2 Volume Backup

Docker volumes contain persistent data. Back them up with:

```bash
docker run --rm -v binance-trading-bot_mongo_data:/source:ro -v $(pwd):/backup alpine tar -czf /backup/mongo-data-backup.tar.gz -C /source .
docker run --rm -v binance-trading-bot_redis_data:/source:ro -v $(pwd):/backup alpine tar -czf /backup/redis-data-backup.tar.gz -C /source .
```

#### 6.3.3 Configuration Backup

Save your `.env` file and docker-compose configuration files to back up your environment settings.

Sources: [README.md:30](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md)

### 6.4 Upgrading the Bot

To upgrade the bot to a newer version:

1. Back up your configuration (see above)
2. Pull the latest code:
   ```bash
   git pull
   ```
3. Pull latest Docker images:
   ```bash
   docker-compose -f docker-compose.server.yml pull
   ```
4. Restart containers:
   ```bash
   docker-compose -f docker-compose.server.yml up -d
   ```

**Important**: Record the last buy price in a note before upgrading as it might get lost during the upgrade process.

Sources: [README.md:30](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [README.md:306-308](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md)

## 7. Troubleshooting

### 7.1 Common Issues

1. **Container fails to start**:
   - Check logs: `docker logs binance-bot`
   - Verify environment variables in `.env`
   - Ensure MongoDB and Redis are running

2. **Web interface inaccessible**:
   - Verify port mapping in docker-compose file
   - Check if container is running: `docker ps`
   - Ensure no firewall is blocking port 8080

3. **API connection errors**:
   - Verify Binance API keys are correct
   - Check network connectivity to Binance
   - Ensure correct `BINANCE_MODE` (test/live)

4. **TradingView service errors**:
   - Check TradingView container logs: `docker logs tradingview`
   - Verify connectivity between containers

For more detailed troubleshooting, refer to the project's Wiki Troubleshooting page.

### 7.2 Docker Container Management

Some useful Docker commands for managing the bot:

```bash
# View container logs
docker logs binance-bot
docker logs tradingview

# Restart containers
docker-compose -f docker-compose.server.yml restart

# Stop containers
docker-compose -f docker-compose.server.yml stop

# Remove containers (preserving data)
docker-compose -f docker-compose.server.yml down

# Completely remove containers and data (caution!)
docker-compose -f docker-compose.server.yml down -v
```

## 8. Security Considerations

To secure your bot deployment:

1. **Strong authentication password**: Change the default password using `BINANCE_AUTHENTICATION_PASSWORD`
2. **API key restrictions**: Apply IP and function restrictions to your Binance API keys
3. **Local tunnel security**: If using local tunnel, set a unique subdomain using `BINANCE_LOCAL_TUNNEL_SUBDOMAIN`
4. **Firewall configuration**: Restrict access to bot ports (8080, 8081, 8082)
5. **Regular updates**: Keep the bot updated to the latest version
6. **Secure host environment**: Ensure the host system is patched and secured

Sources: [README.md:299](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md)

---

