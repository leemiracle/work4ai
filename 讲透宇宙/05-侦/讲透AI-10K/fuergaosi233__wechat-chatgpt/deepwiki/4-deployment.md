<!-- source: DeepWiki mcp.deepwiki.com · repo fuergaosi233/wechat-chatgpt · page 4 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docker-compose.yml](docker-compose.yml)

</details>



This document provides a comprehensive overview of the deployment options available for the wechat-chatgpt system. It covers both managed Platform-as-a-Service (PaaS) solutions and self-hosted deployment methods. For information about configuring the system after deployment, see the [Configuration](#3) page.

## Deployment Options Overview

The wechat-chatgpt system offers several deployment methods, categorized into PaaS solutions for managed deployments and self-hosted options for greater control. Each method has its own advantages and setup requirements.

### Deployment Options Diagram

```mermaid
flowchart TD
    Start["Deploy wechat-chatgpt"] --> DeploymentChoice{"Choose Deployment Method"}
    
    DeploymentChoice -->|"PaaS"| PaaSOptions{"PaaS Options"}
    DeploymentChoice -->|"Self-hosted"| SelfHostedOptions{"Self-hosted Options"}
    
    PaaSOptions --> Railway["Railway"]
    PaaSOptions --> FlyIO["Fly.io"]
    
    SelfHostedOptions --> Docker["Docker"]
    SelfHostedOptions --> DockerCompose["Docker Compose"]
    SelfHostedOptions --> NodeJS["NodeJS"]
    
    Railway --> RailwayConfig["Configure with OPENAI_API_KEY"]
    FlyIO --> FlyIOConfig["Configure with flyctl"]
    
    Docker --> DockerConfig["Run with environment variables"]
    DockerCompose --> ComposeConfig["Configure .env file and run"]
    NodeJS --> NodeConfig["Clone, install dependencies, and run"]
    
    subgraph "Environment Configuration Required"
        RailwayConfig
        FlyIOConfig
        DockerConfig
        ComposeConfig
        NodeConfig
    end
```

Sources: [README.md:47-52]()

## PaaS Deployment Options

PaaS (Platform as a Service) options provide managed infrastructure for deploying wechat-chatgpt with minimal setup. The system supports two primary PaaS platforms: Railway and Fly.io.

### PaaS Deployment Flow

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant Platform as "PaaS Platform (Railway/Fly.io)"
    participant Main as "src/main.ts"
    participant Bot as "ChatGPTBot (src/bot.ts)"
    participant OpenAI as "OpenAI Service (src/openai.ts)"
    
    User->>Platform: Deploy repository code
    User->>Platform: Set OPENAI_API_KEY and other env vars
    Platform->>Main: Build and start application
    Main->>Bot: Initialize ChatGPTBot
    Main->>Bot: Register event handlers
    Bot->>OpenAI: Initialize OpenAI service
    Bot-->>User: Generate QR code (logs)
    User->>User: Scan QR code with WeChat
    User->>Bot: Send message via WeChat
    Bot->>OpenAI: Process message with OpenAI API
    OpenAI-->>Bot: Return response
    Bot-->>User: Send response via WeChat
```

Sources: [README.md:54-96]()

### Railway Deployment

Railway offers a simple deployment solution with $5 or 500 hours of free runtime per month.

To deploy wechat-chatgpt on Railway:

1. Click the Railway deployment button in the project README or navigate to the Railway deployment page
2. Click the "Deploy Now" button
3. Fill in the repository name and `OPENAI_API_KEY` (requires a linked GitHub account)
4. Click the "Deploy" button to start the deployment process
5. Click the "View Logs" button and wait for the deployment to complete
6. Scan the QR code shown in the logs with your WeChat account to login

Sources: [README.md:54-60]()

### Fly.io Deployment

Fly.io offers free bills up to $5 (Free Allowances of 3x 256MB apps are not included in the bill).

To deploy wechat-chatgpt on Fly.io:

1. Install the flyctl command-line tool:
   ```shell
   # macOS
   brew install flyctl
   # Windows
   scoop install flyctl
   # Linux
   curl https://fly.io/install.sh | sh
   ```

2. Clone the project and navigate to the directory:
   ```shell
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git && cd wechat-chatgpt
   ```

3. Create a new app:
   ```shell
   flyctl launch
   ```
   When prompted:
   - Do not copy configuration to the new app
   - Enter a name for your app or leave blank for an auto-generated name
   - Select a region close to your location
   - Do not set up a PostgreSQL database
   - Do not deploy yet

4. Configure environment variables:
   ```shell
   flyctl secrets set OPENAI_API_KEY="<YOUR OPENAI API KEY>" MODEL="<CHATGPT-MODEL>"
   ```

5. Deploy the application:
   ```shell
   flyctl deploy
   ```

6. View logs to scan the QR code:
   ```shell
   flyctl logs
   ```

> **Important**: Allocate at least 512MB of memory to the application to avoid memory overflow issues.

Sources: [README.md:62-96]()

## Self-hosted Deployment Options

Self-hosted options provide more control over the deployment environment. The system supports three self-hosted deployment methods: Docker, Docker Compose, and direct NodeJS deployment.

### Self-hosted Deployment Flow

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant System as "Host System"
    participant Main as "src/main.ts"
    participant Bot as "ChatGPTBot (src/bot.ts)"
    participant DB as "Memory Storage (src/data.ts)"
    
    alt Docker Deployment
        User->>System: Pull Docker image
        User->>System: Run container with env vars
    else Docker Compose Deployment
        User->>System: Configure .env file
        User->>System: Run docker-compose up
    else NodeJS Deployment
        User->>System: npm install & configure .env
        User->>System: npm run dev
    end
    
    System->>Main: Start application
    Main->>Bot: Initialize ChatGPTBot
    Bot->>DB: Initialize conversation storage
    Main-->>User: Generate QR code (logs)
    User->>User: Scan QR code with WeChat
```

Sources: [README.md:97-142](), [Dockerfile:1-14](), [docker-compose.yml:1-9]()

### Docker Deployment

Docker provides an isolated container environment for running wechat-chatgpt. The Dockerfile includes Node.js, Chrome browser (required for WeChat web interface), and X Virtual Frame Buffer for headless operation.

To deploy using Docker:

1. Pull the latest Docker image:
   ```shell
   docker pull holegots/wechat-chatgpt:latest
   ```

2. Run the container with environment variables:
   ```shell
   docker run -d --name wechat-chatgpt \
       -e OPENAI_API_KEY=<YOUR OPENAI API KEY> \
       -e MODEL="gpt-3.5-turbo" \
       -e CHAT_PRIVATE_TRIGGER_KEYWORD="" \
       -v $(pwd)/data:/app/data/wechat-assistant.memory-card.json \
       holegots/wechat-chatgpt:latest
   ```

3. View the logs to scan the QR code:
   ```shell
   docker logs -f wechat-chatgpt
   ```

Sources: [README.md:97-111](), [Dockerfile:1-14]()

### Docker Compose Deployment

Docker Compose simplifies container management by using a configuration file to define services.

To deploy using Docker Compose:

1. Clone the repository:
   ```shell
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git && cd wechat-chatgpt
   ```

2. Copy the example environment file and edit it:
   ```shell
   cp .env.example .env
   vim .env  # Edit with your preferred text editor
   ```

3. Start the container:
   ```shell
   docker-compose up -d
   ```

4. View the logs to scan the QR code:
   ```shell
   docker logs -f wechat-chatgpt
   ```

The Docker Compose file defines a service named `wechat-chatgpt` that builds from the Dockerfile and mounts a volume for persistent storage of the WeChat session data.

Sources: [README.md:113-125](), [docker-compose.yml:1-9]()

### NodeJS Deployment

Direct NodeJS deployment is suitable for development or when you need full control over the environment.

To deploy using NodeJS:

1. Ensure you have NodeJS version 18.0.0 or higher installed

2. Clone the repository:
   ```shell
   git clone https://github.com/fuergaosi233/wechat-chatgpt.git && cd wechat-chatgpt
   ```

3. Install dependencies:
   ```shell
   npm install
   ```

4. Copy the example environment file and edit it:
   ```shell
   cp .env.example .env
   vim .env  # Edit with your preferred text editor
   ```

5. Start the application:
   ```shell
   npm run dev
   ```

6. Scan the QR code displayed in the terminal with your WeChat account

Sources: [README.md:126-142]()

## Post-Deployment Configuration

After deployment, you must configure the system using environment variables. For a complete list of available environment variables and their descriptions, see the [Configuration](#3) page.

Key environment variables include:

| Variable | Description | Default |
|----------|-------------|---------|
| API | API endpoint of ChatGPT | https://api.openai.com |
| OPENAI_API_KEY | Your OpenAI API key | Required |
| MODEL | ChatGPT model to use | gpt-3.5-turbo |
| TEMPERATURE | Response randomness (0-2) | 0.6 |
| CHAT_TRIGGER_RULE | Private chat triggering rules | |
| DISABLE_GROUP_MESSAGE | Disable ChatGPT in group chats | true |
| CHAT_PRIVATE_TRIGGER_KEYWORD | Keyword to trigger ChatGPT in private chats | "" (empty string) |
| BLOCK_WORDS | Chat blocker words | "VPN" |
| CHATGPT_BLOCK_WORDS | Words to block in ChatGPT responses | "VPN" |

Regardless of the deployment method, you'll need to scan a QR code with your WeChat account to log in. This QR code is displayed in the application logs.

> **Note**: Ensure your WeChat account can log in to [WeChat on web](https://wx.qq.com/).

Sources: [README.md:143-159]()

## Deployment Architecture

This diagram illustrates how the deployment options integrate with the wechat-chatgpt system architecture:

```mermaid
graph TD
    User["WeChat User"] <--> WeChat["WeChat Platform"]
    WeChat <--> Wechaty["Wechaty SDK"]
    Wechaty <--> ChatGPTBot["ChatGPTBot (src/bot.ts)"]
    ChatGPTBot <--> OpenAIAPI["OpenAI Service (src/openai.ts)"]
    ChatGPTBot <--> Config["Configuration (src/config.ts)"]
    ChatGPTBot <--> DBUtils["Memory Storage (src/data.ts)"]
    
    subgraph "Deployment Options"
        Railway["Railway"]
        FlyIO["Fly.io"]
        Docker["Docker"]
        DockerCompose["Docker Compose"]
        NodeJS["NodeJS"]
    end
    
    Railway -->|"Hosts"| EntryPoint["src/main.ts"]
    FlyIO -->|"Hosts"| EntryPoint
    Docker -->|"Containerizes"| EntryPoint
    DockerCompose -->|"Orchestrates"| EntryPoint
    NodeJS -->|"Runs"| EntryPoint
    
    EntryPoint --> Wechaty
    EntryPoint --> ChatGPTBot
    
    subgraph "Docker Container Architecture"
        DockerNode["Node:19 Base Image"]
        Chrome["Google Chrome"]
        Xvfb["X Virtual Frame Buffer"]
        DepsNode["npm dependencies"]
        AppFiles["Application Source Files"]
    end
    
    Docker --- DockerNode
    DockerNode --- Chrome
    DockerNode --- Xvfb
    DockerNode --- DepsNode
    DockerNode --- AppFiles
```

Sources: [README.md:1-200](), [Dockerfile:1-14](), [docker-compose.yml:1-9]()

## Comparison of Deployment Options

| Deployment Method | Complexity | Control | Scalability | Free Tier | Best For |
|-------------------|------------|---------|-------------|-----------|----------|
| Railway | Low | Low | High | Yes (500h/mo) | Quick deployment, minimal setup |
| Fly.io | Medium | Medium | High | Yes ($5/mo) | Geographically distributed deployment |
| Docker | Medium | High | Manual | N/A | Production with existing Docker infrastructure |
| Docker Compose | Medium | High | Manual | N/A | Multi-container environments |
| NodeJS | High | Highest | Manual | N/A | Development and testing |

Sources: [README.md:47-142]()

## Troubleshooting

Common deployment issues include:

1. **QR Code Not Displaying**: Ensure proper access to the logs of your deployed application.

2. **Memory Issues**: For Fly.io deployments, allocate at least 512MB of memory to prevent out-of-memory errors.

3. **Unauthorized Access**: Verify your OpenAI API key is correctly set in the environment variables.

4. **WeChat Login Issues**: Ensure your WeChat account supports web login. Some accounts, particularly recently created ones, may not have this capability.

5. **Container Crashes**: Check logs for errors. Often this is due to missing environment variables or insufficient resources.

Sources: [README.md:143-159]()

---

