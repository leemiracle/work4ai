<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-examples · page 6 Configuration and Setup · fetched 2026-11-25 -->

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [phone-chatbot/daily-pstn-dial-in/Dockerfile](phone-chatbot/daily-pstn-dial-in/Dockerfile)
- [phone-chatbot/daily-pstn-dial-in/README.md](phone-chatbot/daily-pstn-dial-in/README.md)
- [phone-chatbot/daily-pstn-dial-in/bot.py](phone-chatbot/daily-pstn-dial-in/bot.py)
- [phone-chatbot/daily-pstn-dial-in/env.example](phone-chatbot/daily-pstn-dial-in/env.example)
- [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml](phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml)
- [phone-chatbot/daily-pstn-dial-in/pyproject.toml](phone-chatbot/daily-pstn-dial-in/pyproject.toml)
- [twilio-chatbot/outbound/Dockerfile](twilio-chatbot/outbound/Dockerfile)
- [twilio-chatbot/outbound/README.md](twilio-chatbot/outbound/README.md)
- [twilio-chatbot/outbound/bot.py](twilio-chatbot/outbound/bot.py)
- [twilio-chatbot/outbound/env.example](twilio-chatbot/outbound/env.example)
- [twilio-chatbot/outbound/pcc-deploy.toml](twilio-chatbot/outbound/pcc-deploy.toml)
- [twilio-chatbot/outbound/pyproject.toml](twilio-chatbot/outbound/pyproject.toml)
- [twilio-chatbot/outbound/server.py](twilio-chatbot/outbound/server.py)
- [twilio-chatbot/outbound/server_utils.py](twilio-chatbot/outbound/server_utils.py)

</details>



This document covers configuration and setup patterns across all examples in the pipecat-examples repository. Each example requires proper configuration of environment variables, API keys, and deployment settings. The repository supports multiple deployment targets including local development, Pipecat Cloud, AWS AgentCore, and various telephony integrations.

## Configuration Patterns Overview

The repository follows standardized configuration patterns across examples, with variations based on deployment target and transport layer. All examples use environment variables for API keys and service credentials, with different loading mechanisms for local development versus production deployment.

### Configuration File Types

**Title: Configuration Files by Deployment Target**

```mermaid
graph TB
    subgraph "Local Development"
        envExample["env.example<br/>Template file"]
        dotEnv[".env<br/>Local secrets"]
        pyproject["pyproject.toml<br/>Dependencies"]
    end
    
    subgraph "Pipecat Cloud Deployment"
        pccDeploy["pcc-deploy.toml<br/>Deployment config"]
        secretSet["Secret sets<br/>Cloud platform"]
        dockerfile["Dockerfile<br/>Container image"]
    end
    
    subgraph "AWS AgentCore Deployment"
        agentEnv["agent/.env<br/>Agent secrets"]
        serverEnv["server/.env<br/>Server config"]
        launchScript["scripts/launch.sh<br/>Deployment script"]
    end
    
    subgraph "Twilio Integration"
        twilioEnv[".env<br/>ENV variable"]
        localMode["ENV=local<br/>ngrok URL"]
        prodMode["ENV=production<br/>Pipecat Cloud"]
    end
    
    envExample --> dotEnv
    dotEnv --> pyproject
    
    pccDeploy --> secretSet
    pccDeploy --> dockerfile
    
    agentEnv --> launchScript
    serverEnv --> launchScript
    
    twilioEnv --> localMode
    twilioEnv --> prodMode
```

**Sources:** [deployment/aws-agentcore-websocket/README.md:14-78](), [twilio-chatbot/outbound/README.md:66-80](), [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:1-9]()

### Common Configuration Elements

All examples share common configuration requirements regardless of deployment target:

| Element | Purpose | Examples |
|---------|---------|----------|
| **AI Service Keys** | Authentication for STT, LLM, TTS services | `DEEPGRAM_API_KEY`, `OPENAI_API_KEY`, `CARTESIA_API_KEY` |
| **Transport Keys** | WebRTC and telephony platform credentials | `DAILY_API_KEY`, `TWILIO_ACCOUNT_SID` |
| **Cloud Provider Keys** | AWS, Google Cloud authentication | `AWS_ACCESS_KEY_ID`, `GOOGLE_API_KEY` |
| **Python Version** | Minimum runtime version | `>=3.10` |
| **Dependency Manager** | Package installation tool | `uv` |

**Sources:** [deployment/aws-agentcore-websocket/agent/env.example:1-6](), [phone-chatbot/daily-pstn-dial-in/env.example:1-7](), [twilio-chatbot/outbound/env.example:1-14]()

## Environment Variables and API Keys

Environment variables provide the primary configuration mechanism for API keys, service credentials, and deployment settings. Each example includes an `env.example` template file that documents required variables.

### AI Service Credentials

**Title: AI Service API Keys and Usage**

```mermaid
graph TB
    subgraph "Speech-to-Text Services"
        deepgramKey["DEEPGRAM_API_KEY"]
        deepgramService["DeepgramSTTService"]
    end
    
    subgraph "Language Model Services"
        openaiKey["OPENAI_API_KEY"]
        googleKey["GOOGLE_API_KEY"]
        awsKeys["AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY<br/>AWS_REGION"]
        openaiService["OpenAILLMService"]
        googleService["GoogleLLMService"]
        awsService["AWSBedrockLLMService"]
    end
    
    subgraph "Text-to-Speech Services"
        cartesiaKey["CARTESIA_API_KEY"]
        cartesiaService["CartesiaTTSService"]
    end
    
    deepgramKey --> deepgramService
    openaiKey --> openaiService
    googleKey --> googleService
    awsKeys --> awsService
    cartesiaKey --> cartesiaService
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:47](), [twilio-chatbot/outbound/bot.py:37-44](), [deployment/aws-agentcore-websocket/agent/agent.py:49-60]()

### Core AI Service Variables

Each example requires API keys for speech processing and language model services:

| Variable | Service | Usage in Code | Required By |
|----------|---------|---------------|-------------|
| `DEEPGRAM_API_KEY` | Deepgram STT | `DeepgramSTTService(api_key=os.getenv("DEEPGRAM_API_KEY"))` | All voice examples |
| `OPENAI_API_KEY` | OpenAI LLM | `OpenAILLMService(api_key=os.getenv("OPENAI_API_KEY"))` | Most examples |
| `GOOGLE_API_KEY` | Google Gemini | `GoogleLLMService(api_key=os.getenv("GOOGLE_API_KEY"))` | Twilio outbound |
| `CARTESIA_API_KEY` | Cartesia TTS | `CartesiaTTSService(api_key=os.getenv("CARTESIA_API_KEY"))` | Most examples |
| `AWS_ACCESS_KEY_ID` | AWS Bedrock | `AWSBedrockLLMService()` (uses env vars automatically) | AgentCore examples |
| `AWS_SECRET_ACCESS_KEY` | AWS Bedrock | `AWSBedrockLLMService()` (uses env vars automatically) | AgentCore examples |
| `AWS_REGION` | AWS services | Used by boto3 clients | AgentCore examples |

**Sources:** [phone-chatbot/daily-pstn-dial-in/env.example:4-7](), [twilio-chatbot/outbound/env.example:2-4](), [deployment/aws-agentcore-websocket/agent/env.example:1-5]()

### Transport and Platform Credentials

**Title: Transport Layer Authentication**

```mermaid
graph LR
    subgraph "WebRTC Transport"
        dailyKey["DAILY_API_KEY"]
        dailyTransport["DailyTransport"]
        dailyParams["DailyParams<br/>api_key parameter"]
    end
    
    subgraph "Telephony Transport"
        twilioSid["TWILIO_ACCOUNT_SID"]
        twilioToken["TWILIO_AUTH_TOKEN"]
        twilioSerializer["TwilioFrameSerializer"]
        twilioClient["TwilioClient"]
    end
    
    subgraph "AWS AgentCore"
        agentArn["AGENT_RUNTIME_ARN"]
        wsUrl["WebSocket URL<br/>generation"]
        sigV4["SigV4QueryAuth"]
    end
    
    dailyKey --> dailyParams
    dailyParams --> dailyTransport
    
    twilioSid --> twilioSerializer
    twilioToken --> twilioSerializer
    twilioSid --> twilioClient
    twilioToken --> twilioClient
    
    agentArn --> wsUrl
    wsUrl --> sigV4
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:142](), [twilio-chatbot/outbound/bot.py:112-116](), [deployment/aws-agentcore-websocket/server/server.py:57-68]()

### Transport Configuration Variables

Platform-specific credentials enable different transport layers:

| Variable | Purpose | Usage Pattern | Example Location |
|----------|---------|---------------|------------------|
| `DAILY_API_KEY` | Daily.co room creation | `DailyParams(api_key=request.daily_api_key)` | [phone-chatbot/daily-pstn-dial-in/bot.py:142]() |
| `TWILIO_ACCOUNT_SID` | Twilio authentication | `TwilioFrameSerializer(account_sid=os.getenv("TWILIO_ACCOUNT_SID"))` | [twilio-chatbot/outbound/bot.py:114]() |
| `TWILIO_AUTH_TOKEN` | Twilio authentication | `TwilioClient(account_sid, auth_token)` | [twilio-chatbot/outbound/server_utils.py:119]() |
| `AGENT_RUNTIME_ARN` | AWS AgentCore runtime | Generated by `launch.sh` script | [deployment/aws-agentcore-websocket/server/server.py:57]() |

**Sources:** [phone-chatbot/daily-pstn-dial-in/env.example:2](), [twilio-chatbot/outbound/env.example:6-8]()

### Environment Variable Loading

**Title: Environment Variable Loading Pattern**

```mermaid
graph TD
    subgraph "Local Development"
        envFile[".env file"]
        dotenvLoad["load_dotenv(override=True)"]
        osGetenv["os.getenv('VAR_NAME')"]
        serviceInit["Service initialization"]
    end
    
    subgraph "Pipecat Cloud"
        secretSet["Secret set<br/>in pcc-deploy.toml"]
        cloudPlatform["Pipecat Cloud platform"]
        containerEnv["Container environment"]
    end
    
    subgraph "AWS AgentCore"
        agentEnv["agent/.env"]
        launchScript["launch.sh --env"]
        runtimeEnv["AgentCore runtime<br/>environment"]
    end
    
    envFile --> dotenvLoad
    dotenvLoad --> osGetenv
    osGetenv --> serviceInit
    
    secretSet --> cloudPlatform
    cloudPlatform --> containerEnv
    containerEnv --> osGetenv
    
    agentEnv --> launchScript
    launchScript --> runtimeEnv
    runtimeEnv --> osGetenv
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:33](), [twilio-chatbot/outbound/bot.py:30](), [deployment/aws-agentcore-websocket/scripts/launch.sh:20-64]()

The standard pattern uses `python-dotenv` for local development:

```python
from dotenv import load_dotenv
import os

load_dotenv(override=True)

# Access variables
api_key = os.getenv("DEEPGRAM_API_KEY")
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:15,33](), [twilio-chatbot/outbound/bot.py:10,30]()

## Local Development Setup

Local development requires Python 3.10+, the `uv` package manager, and proper environment configuration. Most examples can be tested locally using ngrok for webhook tunneling before deploying to production.

### Development Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | >=3.10 | Runtime environment |
| `uv` | Latest | Package manager |
| ngrok | Latest | Local webhook tunneling |
| Docker | Latest | Container builds (optional) |

**Sources:** [deployment/aws-agentcore-websocket/README.md:11-12](), [phone-chatbot/daily-pstn-dial-in/README.md:38-43]()

### Local Setup Workflow

**Title: Local Development Environment Setup**

```mermaid
graph TD
    subgraph "Initial Setup"
        clone["Clone repository"]
        navExample["cd to example directory"]
        copyEnv["cp env.example .env"]
        editEnv["Edit .env with API keys"]
    end
    
    subgraph "Dependency Installation"
        uvSync["uv sync"]
        installDeps["Install dependencies"]
    end
    
    subgraph "Local Execution"
        runBot["uv run bot.py"]
        startNgrok["ngrok http 7860"]
        configWebhook["Configure webhook URL"]
    end
    
    subgraph "Testing"
        testConnection["Test bot connection"]
        verifyServices["Verify API services"]
    end
    
    clone --> navExample
    navExample --> copyEnv
    copyEnv --> editEnv
    editEnv --> uvSync
    uvSync --> installDeps
    installDeps --> runBot
    runBot --> startNgrok
    startNgrok --> configWebhook
    configWebhook --> testConnection
    testConnection --> verifyServices
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:47-60](), [twilio-chatbot/outbound/README.md:46-63]()

### Environment File Configuration

The setup process for each example follows a consistent pattern:

1. **Copy template**: `cp env.example .env`
2. **Add API keys**: Edit `.env` with service credentials
3. **Install dependencies**: `uv sync`
4. **Run locally**: `uv run bot.py` or `uv run server.py`

**Example: Daily PSTN Dial-in Setup**

```bash
cd phone-chatbot/daily-pstn-dial-in
cp env.example .env
# Edit .env with your API keys
uv sync
uv run bot.py -t daily --dialin
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:47-60]()

### ngrok Tunneling for Local Development

**Title: ngrok Local Webhook Flow**

```mermaid
graph LR
    subgraph "External Service"
        twilio["Twilio/Daily<br/>Service"]
        webhook["Webhook request"]
    end
    
    subgraph "ngrok Tunnel"
        ngrokUrl["https://abc123.ngrok.io"]
        tunnel["Secure tunnel"]
    end
    
    subgraph "Local Machine"
        localhost["localhost:7860"]
        botServer["Bot server<br/>FastAPI"]
    end
    
    twilio --> webhook
    webhook --> ngrokUrl
    ngrokUrl --> tunnel
    tunnel --> localhost
    localhost --> botServer
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:97-103](), [twilio-chatbot/outbound/README.md:92-100]()

Most examples run on port 7860 by default. To expose locally:

```bash
# Start your bot
uv run bot.py

# In separate terminal
ngrok http 7860

# Optional: use custom subdomain
ngrok http 7860 --subdomain your-subdomain
```

The ngrok URL must be configured in the external service (Twilio webhook, Daily dial-in config, etc.).

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:97-99](), [twilio-chatbot/outbound/README.md:94-100]()

### Local Testing Modes

**AWS AgentCore Local Testing**

The AWS AgentCore example supports local agent testing:

```bash
# Terminal 1: Run agent locally
cd deployment/aws-agentcore-websocket/agent
uv run python agent.py

# Terminal 2: Run server with LOCAL_AGENT flag
cd ../server
LOCAL_AGENT=1 uv run python server.py
```

This routes connections to `ws://localhost:8080/ws` instead of AWS.

**Sources:** [deployment/aws-agentcore-websocket/README.md:126-145](), [deployment/aws-agentcore-websocket/server/server.py:50-52]()

### Dependency Management with UV

Each example includes a `pyproject.toml` defining its dependencies:

**Example: Daily PSTN Dependencies**

```toml
[project]
name = "daily-pstn-dial-in"
requires-python = ">=3.10"
dependencies = [
    "pipecat-ai[daily,deepgram,cartesia,openai,silero,local-smart-turn-v3,runner]>=0.0.98",
    "pipecatcloud>=0.2.15",
]
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/pyproject.toml:1-9]()

The `pipecat-ai` package uses optional dependencies (extras) to include only needed services:
- `daily`: Daily transport
- `deepgram`: Deepgram STT
- `cartesia`: Cartesia TTS
- `openai`: OpenAI LLM
- `silero`: Silero VAD
- `runner`: Development runner
- `websocket`: WebSocket transport
- `aws`: AWS Bedrock services

**Sources:** [phone-chatbot/daily-pstn-dial-in/pyproject.toml:7](), [deployment/aws-agentcore-websocket/agent/pyproject.toml:8]()

## Local Development Environment

Setting up a local development environment requires Python 3.10+, environment variable configuration, and proper API key setup for the services you plan to use.

### Setup Process

```mermaid
graph TD
    subgraph "Environment Setup"
        python["Python 3.10+<br/>Installation"]
        clone["Repository Clone<br/>git clone"]
        envFile["Environment File<br/>Copy env.example to .env"]
        apiKeys["API Key Configuration<br/>Service registration"]
    end
    
    subgraph "Development Tools"
        uv["UV Installation<br/>Package manager"]
        preCommit["Pre-commit Setup<br/>git hooks"]
        deps["Dependency Installation<br/>Example-specific"]
    end
    
    subgraph "Validation"
        runExample["Run Example<br/>Verify configuration"]
        testConnection["Test Service Connections<br/>API key validation"]
    end
    
    python --> clone
    clone --> envFile
    envFile --> apiKeys
    apiKeys --> uv
    uv --> preCommit
    preCommit --> deps
    deps --> runExample
    runExample --> testConnection
```

**Sources:** [pyproject.toml:6](), [runner-examples/env.example:1-15]()

---

