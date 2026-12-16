<!-- source: DeepWiki mcp.deepwiki.com · repo songquanpeng/one-api · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)

</details>



One API is a unified API gateway that enables standardized access to multiple large language models (LLMs) through a consistent OpenAI API-compatible interface. This system allows users to seamlessly connect to various AI providers while managing authentication, quotas, billing, and load balancing through a centralized platform.

For detailed information about deployment configurations, see [System Architecture](#2). For usage instructions and API specifics, see [Core Functionality](#3).

## System Purpose

One API addresses several challenges in working with multiple AI providers:

1. **API Standardization**: Convert between the standardized OpenAI API format and various provider-specific formats
2. **Centralized Management**: Manage users, tokens, quotas, and channel configurations from a single dashboard
3. **Resource Optimization**: Enable load balancing and fallback mechanisms across different AI providers
4. **Cost Control**: Track and manage usage across users and providers with comprehensive billing features

## Supported AI Providers

One API supports a wide range of AI providers, including:

| Provider Category | Supported Services |
|-------------------|-------------------|
| OpenAI Compatible | OpenAI, Azure OpenAI |
| Anthropic | Claude, AWS Claude |
| Google | PaLM2, Gemini |
| Chinese Providers | Baidu Wenxin, Alibaba Tongyi Qianwen, Zhipu ChatGLM, etc. |
| Others | Mistral, Groq, Ollama, Cohere, DeepSeek, etc. |

Sources: [README.md:69-97]()

## High-Level Architecture

The system consists of several interconnected components that work together to provide a unified API experience:

```mermaid
flowchart TD
    subgraph "Client Layer"
        Client["Client Applications"]
        WebUI["Web Administration UI"]
    end
    
    subgraph "API Gateway Layer"
        Auth["Authentication System"]
        Relay["Relay System"]
        Distributor["Request Distributor"]
    end
    
    subgraph "Resource Management Layer"
        Channel["Channel Management"]
        Model["Model Management"]
        Token["Token Management"]
        User["User Management"]
        Quota["Quota System"]
    end
    
    subgraph "External Services Layer"
        OpenAI["OpenAI API"]
        Azure["Azure OpenAI"]
        Anthropic["Anthropic Claude"]
        Google["Google Models"]
        Other["Other AI Providers"]
    end
    
    Client -->|"API Requests"| Auth
    WebUI -->|"Admin Controls"| Auth
    
    Auth -->|"Authenticated Requests"| Relay
    Relay -->|"Distribute Requests"| Distributor
    Distributor -->|"Select Channel"| Channel
    
    Channel -->|"Map Models"| Model
    Channel -->|"Forward Request"| OpenAI
    Channel -->|"Forward Request"| Azure
    Channel -->|"Forward Request"| Anthropic
    Channel -->|"Forward Request"| Google
    Channel -->|"Forward Request"| Other
    
    Relay -->|"Consume Quota"| Quota
    Relay -->|"Validate Token"| Token
    Auth -->|"Authorize User"| User
```

Sources: [README.md:69-125]()

## Key Components

### Relay System
The core of One API is the relay system, which receives requests in the OpenAI API format, distributes them to appropriate channels, adapts the requests for specific providers, and handles responses and errors.

### Channel Management
Channels represent connections to specific AI providers with their credentials (API keys). The system supports grouping channels, testing their availability, and load balancing across multiple channels.

### Model Management
This component handles the mapping between standardized model names and provider-specific model identifiers, as well as tracking billing ratios for different models.

### Authentication & Authorization
The system provides comprehensive user management with support for multiple authentication methods, token-based API access, and role-based permissions.

### Quota and Billing
One API tracks resource usage, calculates costs based on token consumption, and manages user quotas with configurable rates for different user groups and model types.

## Request Flow

The following diagram illustrates how a typical request flows through the system:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Auth as "auth.Middleware"
    participant Distributor as "middleware.Distributor"
    participant Relay as "relay.Controller"
    participant Helper as "relay.Helper"
    participant Adapter as "model.Adapter"
    participant Provider as "AI Provider API"

    Client->>Auth: Request with token
    Auth->>Auth: Validate token & permissions
    Auth->>Distributor: Forward authenticated request
    
    Distributor->>Distributor: Extract model & parameters
    
    alt Specific Channel Requested
        Distributor->>Distributor: Get channel by ID
    else Load Balancing
        Distributor->>Distributor: Select satisfying channel
    end
    
    Distributor->>Relay: Forward with selected channel
    
    Relay->>Relay: Determine relay type
    Relay->>Helper: Select helper (Text/Image/Audio)
    
    Helper->>Helper: Pre-consume quota
    Helper->>Adapter: Convert to provider format
    Adapter->>Provider: Forward request
    
    alt Success
        Provider->>Adapter: Response
        Adapter->>Helper: Process response
        Helper->>Helper: Calculate final quota
        Helper->>Relay: Return response
        Relay->>Client: Deliver response
    else Error
        Provider->>Adapter: Error
        Adapter->>Helper: Process error
        Helper->>Helper: Return pre-consumed quota
        Helper->>Relay: Signal retry or fail
        
        alt Should retry
            Relay->>Distributor: Get new channel
            Relay->>Helper: Retry with new channel
        else No more retries
            Relay->>Client: Return error response
        end
    end
```

Sources: [README.md:338-346]()

## Deployment Models

One API supports both single-instance and multi-machine deployments:

1. **Single Instance**: Suitable for personal or small-scale use
2. **Multi-Machine Deployment**: 
   - Master-slave architecture where slave nodes handle API requests
   - Shared database for configuration synchronization
   - Redis caching for performance optimization
   - Load balancing across multiple nodes

Sources: [README.md:223-232]()

## Configuration System

The system supports flexible configuration through:

1. Environment variables
2. Command-line arguments 
3. Database-stored settings
4. Web interface configuration

This allows for easy adaptation to different deployment scenarios and requirements.

Sources: [README.md:315-331](), [README.md:353-416]()

## Extensibility

One API offers several mechanisms for extending functionality:

1. **System Access Tokens**: Enable programmatic management through the system's API
2. **Model Mapping**: Redirect requests to different models or providers
3. **Custom UI**: Personalize the system's appearance and content
4. **Multiple Authentication Methods**: Support for various login providers

For a complete guide to the system's API capabilities, see [Advanced Features](#7).

Sources: [README.md:115-123]()

---

The subsequent pages in this documentation will dive deeper into each component, providing detailed explanations of their functionality, configuration options, and usage patterns.

---

