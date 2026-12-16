<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/rtvi-web-demo · page 9 Deployment and Integration · fetched 2026-11-25 -->

# Deployment and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [env.example](env.example)
- [package.json](package.json)
- [src/actions.ts](src/actions.ts)
- [src/assets/logo.svg](src/assets/logo.svg)
- [src/components/Setup/Configure.tsx](src/components/Setup/Configure.tsx)
- [src/components/ui/header.tsx](src/components/ui/header.tsx)

</details>



## Purpose and Scope

This document covers the deployment process for the RTVI Web Demo and its integration points with external services. It provides instructions for deploying the client-side application and configuring connections to the RTVI backend API. For information about the overall architecture, see [Application Architecture](#3).

## Deployment Options

### Local Development

To set up and run the application locally:

1. Clone the repository
2. Configure environment variables:
   ```
   cp env.example .env.local
   ```
3. Install dependencies:
   ```
   yarn
   ```
4. Start the development server:
   ```
   yarn dev
   ```
5. Navigate to the URL shown in your terminal (typically http://localhost:5173)

Sources: [README.md:5-20](), [package.json:7-12]()

### Production Deployment

For production deployment:

1. Build the application:
   ```
   yarn build
   ```
2. Deploy the contents of the `dist` directory to a static file hosting service or web server
3. Ensure your hosting environment supports HTTPS, which is required for browser media access

Sources: [README.md:26-31](), [package.json:9]()

## Environment Configuration

The application requires proper environment configuration to connect to backend services:

| Variable | Purpose | Default |
|----------|---------|---------|
| VITE_BASE_URL | URL of the RTVI backend API | https://rtvi.pipecat.bot/ |

For local development, set these in `.env.local`. For production, configure according to your hosting provider's environment variable system.

Sources: [README.md:24-30](), [env.example:1]()

## Deployment Architecture Diagram

The following diagram illustrates the deployment workflow for the RTVI Web Demo:

```mermaid
flowchart TB
    dev["Development Environment"]
    build["Build Process"]
    deploy["Production Deployment"]
    
    dev -->|"yarn build"| build
    build -->|"Static Files"| deploy
    
    subgraph "Environment Configuration"
        env[".env.local"]
        env -->|"VITE_BASE_URL"| dev
    end
    
    subgraph "Build Process"
        tsc["TypeScript Compilation"]
        vite["Vite Bundling"]
        
        build --> tsc
        tsc --> vite
    end
    
    subgraph "Deployment Artifacts"
        html["HTML"]
        js["JavaScript Bundles"]
        css["CSS"]
        assets["Static Assets"]
        
        vite --> html
        vite --> js
        vite --> css
        vite --> assets
    end
    
    subgraph "Hosting Requirements"
        https["HTTPS Support"]
        static["Static File Hosting"]
        
        deploy --> static
        https -->|"Required for Media Access"| static
    end
```

Sources: [package.json:7-12](), [README.md:30-31]()

## Integration Points

### RTVI Backend API Integration

The application integrates with an RTVI backend API specified by `VITE_BASE_URL`. Key integration points include:

1. Agent initialization through the `fetch_start_agent` function
2. WebRTC communication for audio streaming
3. Real-time AI processing

```mermaid
flowchart LR
    client["RTVIClient"]
    actions["actions.ts"]
    backend["RTVI Backend API"]
    
    client -->|"Call"| actions
    actions -->|"fetch_start_agent()"| backend
    backend -->|"JSON Response"| actions
    actions -->|"Return Data"| client
```

Sources: [actions.ts:1-19](), [env.example:1]()

### WebRTC and Real-time AI Integration

The application leverages several libraries for real-time communication:

- `@daily-co/daily-js`: For WebRTC functionality
- `@daily-co/realtime-ai-daily`: For Daily.co integration with real-time AI
- `realtime-ai` and `realtime-ai-react`: For React components and real-time AI support
- `web-vad`: For Voice Activity Detection

Sources: [package.json:15-30]()

## Integration Architecture

The following diagram illustrates how the RTVI Web Demo integrates with external services:

```mermaid
flowchart TB
    user["User Browser"]
    
    subgraph "RTVI Web Demo"
        splash["Splash Screen"]
        app["App Component"]
        rtviClient["RTVIClient"]
        session["Session Component"]
        configure["Configure Component"]
        agent["Agent Component"]
    end
    
    subgraph "External Services"
        backend["RTVI Backend API"]
        webrtc["WebRTC Services"]
        tts["Text-to-Speech"]
        llm["Large Language Model"]
    end
    
    user -->|"Access"| splash
    splash -->|"User Ready"| app
    app -->|"Configuring"| configure
    app -->|"Transport Ready"| session
    session --> agent
    
    rtviClient -->|"API Requests"| backend
    rtviClient -->|"Audio Streaming"| webrtc
    backend --> llm
    llm --> tts
    tts -->|"Audio Response"| user
    
    subgraph "Integration Configuration"
        actions["actions.ts"]
        env["Environment Variables"]
        models["Model Selection"]
        voices["Voice Selection"]
    end
    
    env -->|"VITE_BASE_URL"| actions
    actions -->|"Initialize Agent"| backend
    configure --> models
    configure --> voices
```

Sources: [actions.ts:1-19](), [components/Setup/Configure.tsx:1-40]()

## API Communication Flow

This sequence diagram illustrates the communication between the RTVI Web Demo and the backend API:

```mermaid
sequenceDiagram
    participant User
    participant App as RTVI Web Demo
    participant API as RTVI Backend API
    
    User->>App: Click "Try demo"
    App->>App: Configure settings
    App->>API: POST to VITE_BASE_URL
    Note right of App: Payload: { room_url: roomUrl }
    API->>App: Return session data
    App->>User: Initialize session UI
    
    User->>App: Toggle microphone
    App->>App: Enable mic
    User->>App: Speak
    App->>API: Stream audio data
    API->>App: Return AI responses
    App->>User: Play audio response
```

Sources: [actions.ts:1-19]()

## Browser Requirements

For proper integration with media devices, the application has specific browser requirements:

- **HTTPS Required**: Browsers require HTTPS when accessing media devices (except on localhost)
- **User Intent**: Browser security requires user interaction before accessing media devices
- **WebRTC Support**: Modern browser with WebRTC capabilities is required

Sources: [README.md:30-31](), [README.md:36-38]()

## Troubleshooting Integration Issues

Common integration issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Media access denied | Not using HTTPS | Ensure your site is served over HTTPS |
| API connection failed | Incorrect VITE_BASE_URL | Verify the backend URL in your environment configuration |
| WebRTC errors | Browser compatibility | Ensure you're using a modern browser with WebRTC support |
| Hot module replacement issues | WebRTC reinitialization | Check console for warnings; you may need to refresh the page |

Sources: [README.md:32-34]()

## CI/CD Pipeline for Deployment

The recommended CI/CD pipeline for deploying the RTVI Web Demo:

```mermaid
flowchart TB
    dev["Development Environment"]
    staging["Staging Environment"]
    prod["Production Environment"]
    
    dev -->|"yarn build"| build["Build Process"]
    build -->|"Deploy"| staging
    staging -->|"Testing"| prod
    
    subgraph "Local Development"
        local_env[".env.local"]
        local_server["Vite Dev Server"]
        
        local_env -->|"Configure"| local_server
        dev -->|"yarn dev"| local_server
    end
    
    subgraph "Build Pipeline"
        tsc["TypeScript Compilation"]
        vite["Vite Build"]
        optimization["Asset Optimization"]
        
        build --> tsc
        tsc --> vite
        vite --> optimization
    end
    
    subgraph "Deployment"
        dist["dist/ Directory"]
        static_host["Static File Host"]
        cdn["CDN (Optional)"]
        
        optimization --> dist
        dist -->|"Upload"| static_host
        static_host -->|"Cache"| cdn
    end
    
    subgraph "Environment Configuration"
        dev_env["Development"]
        staging_env["Staging"]
        prod_env["Production"]
        
        dev_env -->|"VITE_BASE_URL"| dev
        staging_env -->|"VITE_BASE_URL"| staging
        prod_env -->|"VITE_BASE_URL"| prod
    end
```

Sources: [package.json:7-12](), [env.example:1]()