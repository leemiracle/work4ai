<!-- source: DeepWiki mcp.deepwiki.com · repo chrisleekr/binance-trading-bot · page 2 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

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



This page provides detailed instructions for installing and configuring the Binance Trading Bot on various platforms. The guide covers environment setup, deployment options, and initial configuration steps. For information about the bot's architecture and functionality, see [Core Architecture](#3).

## Prerequisites

Before installing the Binance Trading Bot, ensure you have the following:

1. **Docker and Docker Compose** - The entire application is containerized
2. **Binance API Keys**:
   - For live trading: [Create API keys on Binance](https://binance.zendesk.com/hc/en-us/articles/360002502072-How-to-create-API)
   - For testing: [Obtain test keys from Binance Testnet](https://testnet.binance.vision/)
3. **System Requirements**:
   - Linux, macOS, Windows with Docker support, or Raspberry Pi
   - At least 1GB RAM and 5GB storage space

Sources: [README.md:273-287](), [package.json:3-41]()

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "Docker Environment"
        subgraph "External Access"
            Browser["Web Browser"]
            LocalTunnel["Local Tunnel\n(Optional)"]
        end

        subgraph "Application Containers"
            BinanceBot["binance-bot\n(Node.js Backend + Frontend)"]
            TradingView["tradingview\n(Python Service)"]
        end

        subgraph "Data Containers"
            Redis["binance-redis\n(Cache & Pub/Sub)"]
            MongoDB["binance-mongo\n(Database)"]
            MongoExpress["binance-mongo-express\n(DB Admin - Development Only)"]
        end

        Browser -->|"Port 8080"| BinanceBot
        Browser -->|"Port 8081\n(Dev Only)"| MongoExpress
        LocalTunnel --> BinanceBot
        BinanceBot -->|"WebSocket"| Browser
        BinanceBot <-->|"Internal Network"| Redis
        BinanceBot <-->|"Internal Network"| MongoDB
        BinanceBot <-->|"Internal Network"| TradingView
    end

    subgraph "External Services"
        BinanceAPI["Binance API"]
        SlackNotification["Slack Notifications\n(Optional)"]
    end

    BinanceBot -->|"API Calls"| BinanceAPI
    BinanceBot -->|"Webhook"| SlackNotification
```

This diagram illustrates how the Binance Trading Bot is deployed using Docker. The application consists of several containers that communicate with each other through an internal Docker network. The main container (`binance-bot`) hosts both the backend Node.js application and serves the frontend React application. The bot interfaces with external services including the Binance API and optional Slack notifications.

Sources: [docker-compose.yml:1-101](), [docker-compose.server.yml:1-72](), [README.md:273-288]()

## Environment Configuration

Before deploying the bot, you need to create and configure the environment file:

1. Create a `.env` file based on `.env.dist` in the project root directory
2. Configure the following key parameters:

| Environment Variable | Description | Example |
|----------------------|-------------|---------|
| BINANCE_LIVE_API_KEY | Binance API key for live trading | (from Binance) |
| BINANCE_LIVE_SECRET_KEY | Binance API secret for live trading | (from Binance) |
| BINANCE_TEST_API_KEY | Binance API key for test network | (from Binance Testnet) |
| BINANCE_TEST_SECRET_KEY | Binance API secret for test network | (from Binance Testnet) |
| BINANCE_SLACK_ENABLED | Enable/disable Slack notifications | true |
| BINANCE_SLACK_WEBHOOK_URL | Slack webhook URL | (from Slack) |
| BINANCE_SLACK_CHANNEL | Slack channel name | "#binance" |
| BINANCE_SLACK_USERNAME | Slack display username | TradingBot |
| BINANCE_LOCAL_TUNNEL_ENABLED | Enable/disable public URL access | true |
| BINANCE_LOCAL_TUNNEL_SUBDOMAIN | Local tunnel subdomain | binance-bot-unique-name |
| BINANCE_AUTHENTICATION_ENABLED | Enable frontend password protection | true |
| BINANCE_AUTHENTICATION_PASSWORD | Frontend password | (choose a secure password) |
| BINANCE_LOG_LEVEL | Logging level | INFO |

**Important Security Notes:**
- Choose a unique subdomain for the local tunnel to prevent unauthorized access
- Always change the default authentication password
- Keep your API keys secure and never share them

Sources: [README.md:282-288](), [app/helpers/logger.js:50-58](), [docker-compose.yml:18-29]()

## Installation Methods

The Binance Trading Bot can be installed in several ways, depending on your environment and requirements.

### Standard Development Installation

For development or testing purposes:

```bash
git clone https://github.com/chrisleekr/binance-trading-bot.git
cd binance-trading-bot
cp .env.dist .env
# Edit .env file with appropriate values
docker-compose up -d --build
```

This method builds the containers locally and mounts code directories as volumes, allowing for code changes without rebuilding.

Sources: [docker-compose.yml:1-101](), [README.md:302-303]()

### Production Installation

For production deployment, use the pre-built Docker images:

```bash
git clone https://github.com/chrisleekr/binance-trading-bot.git
cd binance-trading-bot
cp .env.dist .env
# Edit .env file with appropriate values
docker-compose -f docker-compose.server.yml pull
docker-compose -f docker-compose.server.yml up -d
```

This method uses the official pre-built images from Docker Hub, which are optimized for production use.

Sources: [docker-compose.server.yml:1-72](), [README.md:293-296]()

### Raspberry Pi Installation

For deployment on Raspberry Pi:

```bash
git clone https://github.com/chrisleekr/binance-trading-bot.git
cd binance-trading-bot
cp .env.dist .env
# Edit .env file with appropriate values
docker-compose -f docker-compose.rpi.yml up -d
```

This method uses container images compatible with ARM architecture and specifically configured for Raspberry Pi.

Sources: [docker-compose.rpi.yml:1-74](), [README.md:45-48]()

### Portainer Installation via Stackfile

For users with Portainer:

1. In Portainer, create a new Stack
2. Copy content from `docker-stack.yml` or upload the file
3. Set environment variables in the stack configuration
4. Deploy the stack

Sources: [README.md:327-329]()

## Deployment Process

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant Docker
    participant Binance
    participant Frontend
    
    User->>Shell: Clone repository
    User->>Shell: Create .env file
    User->>Shell: Run docker-compose
    Shell->>Docker: Build/pull images
    Docker->>Docker: Create containers
    Docker->>Docker: Set up internal network
    Docker->>Docker: Mount volumes
    Docker->>Binance: Validate API credentials
    Docker->>Frontend: Start web server
    Frontend->>User: Display login page
    User->>Frontend: Enter authentication password
    Frontend->>User: Show dashboard
```

This diagram illustrates the deployment process from cloning the repository to accessing the trading bot interface.

Sources: [README.md:263-309](), [docker-compose.yml:1-101](), [docker-compose.server.yml:1-72]()

## Component Architecture

The Binance Trading Bot consists of several interconnected components:

```mermaid
flowchart LR
    subgraph "Web Interface"
        WebUI["React Frontend"]
    end
    
    subgraph "Backend Services"
        NodeBackend["Node.js Backend"]
        TrailingTrade["Trailing Trade Job"]
        TradingViewService["TradingView Service\n(Python Flask)"]
    end
    
    subgraph "Data Storage"
        MongoDB[(MongoDB)]
        Redis[(Redis)]
    end
    
    subgraph "External Services"
        BinanceAPI["Binance Exchange API"]
        SlackAPI["Slack Notifications"]
    end
    
    WebUI <-->|"WebSocket"| NodeBackend
    NodeBackend --> TrailingTrade
    NodeBackend <--> TradingViewService
    NodeBackend <--> MongoDB
    NodeBackend <--> Redis
    TrailingTrade <--> BinanceAPI
    TradingViewService -->|"Technical Analysis"| TrailingTrade
    NodeBackend --> SlackAPI
```

The system is built around a Node.js backend that interfaces with various services. The React frontend communicates with the backend via WebSockets. Trading functionality is handled by the Trailing Trade process, which gets technical analysis data from the TradingView service. Redis provides caching and pub/sub capabilities, while MongoDB handles persistent storage.

Sources: [docker-compose.yml:4-90](), [tradingview/main.py:1-79](), [docker-compose.server.yml:4-62]()

## Post-Installation Configuration

### Accessing the Web Interface

After successful deployment, access the web interface at:
- Local access: `http://localhost:8080`
- Remote access (if local tunnel enabled): URL will be displayed in the logs and sent to Slack if configured

Sources: [README.md:322-323]()

### Initial Setup

1. **Authentication**: The first screen requires the password set in the `.env` file
2. **Trading Mode**: Verify whether the bot is running in test or live mode (top menu)
3. **Global Settings**: Configure global parameters for the trading bot:
   - Grid trading settings
   - TradingView integration
   - Stop loss preferences
   - ATH (All-Time High) restrictions
4. **Symbol Configuration**: Set up trading pairs you want to monitor with specific parameters

Sources: [README.md:276-279](), [README.md:305-308]()

### Changing Modes (Test/Live)

To switch between test and live modes:

1. Stop the bot: `docker-compose down`
2. Edit the appropriate docker-compose file (e.g., `docker-compose.yml` or `docker-compose.server.yml`)
3. Uncomment/comment the relevant `BINANCE_MODE` environment variable
4. Restart the bot: `docker-compose up -d`

Sources: [docker-compose.yml:22-23](), [docker-compose.server.yml:13-14]()

## Troubleshooting

### Common Issues

1. **Cannot connect to Binance API**:
   - Verify API keys are correct and have appropriate permissions
   - Check if IP restrictions are enabled on your Binance account

2. **Web interface not accessible**:
   - Ensure Docker containers are running: `docker ps`
   - Check if port 8080 is already in use by another application

3. **TradingView integration not working**:
   - Verify the tradingview container is running
   - Check logs for Python exceptions: `docker logs tradingview`

4. **MongoDB errors**:
   - On Raspberry Pi, ensure you're using the correct image for ARM architecture
   - Check if MongoDB data volume is properly mounted

### Checking Logs

To view container logs:

```bash
# View logs for the main application
docker logs binance-bot

# View logs for TradingView service
docker logs tradingview

# View logs for MongoDB
docker logs binance-mongo

# View logs for Redis
docker logs binance-redis
```

For more detailed troubleshooting, refer to the [Troubleshooting wiki page](#8).

Sources: [README.md:307-308](), [docker-compose.yml:32-36](), [docker-compose.yml:49-54]()

## Updating the Bot

To update to the latest version:

```bash
# Record the last buy price in case of data loss
# Pull the latest code
git pull

# For production mode
docker-compose -f docker-compose.server.yml pull
docker-compose -f docker-compose.server.yml up -d

# For development mode
docker-compose up -d --build
```

**Important**: Always record your last buy prices before updating, as configuration or price records may be lost during updates.

Sources: [README.md:30-30](), [README.md:285-303]()

---

