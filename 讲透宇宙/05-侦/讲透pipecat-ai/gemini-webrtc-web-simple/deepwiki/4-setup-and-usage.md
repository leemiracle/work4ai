<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gemini-webrtc-web-simple · page 4 Setup and Usage · fetched 2026-11-25 -->

# Setup and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [server/requirements.txt](server/requirements.txt)

</details>



This document provides comprehensive instructions for setting up, configuring, and deploying the Gemini WebRTC Web Simple application. It covers everything from prerequisite API keys to installation steps and deployment options for various environments.

For information about the system architecture, see [Architecture](#2). For technical details about specific components, see [Technical Implementation](#3).

## Prerequisites

Before setting up the Gemini WebRTC Web Simple application, ensure you have the necessary API keys and software requirements.

### Required API Keys

| API Key | Purpose | Where to Get |
|---------|---------|-------------|
| Gemini API Key | Access to Google's Gemini Multimodal Live API | [AI Studio](https://aistudio.google.com/) |
| Daily API Key | WebRTC communication infrastructure | [Daily Dashboard](https://dashboard.daily.co/u/signup) |

### System Requirements

- **Node.js**: For running the client web application
- **Python 3.10+**: For running the server component
- **Git**: For cloning the repository

Sources: [README.md:37-42]()

## Installation Process

The application consists of two components that need to be set up separately:

```mermaid
flowchart LR
    subgraph "Installation Process"
        Clone["Clone Repository"] --> Server["Setup Server"]
        Clone --> Client["Setup Client"]
        
        subgraph "Server Setup"
            CreateEnv["Create .env file"] --> SetAPIKeys["Set API keys"]
            SetAPIKeys --> VenvCreate["Create Python venv"]
            VenvCreate --> InstallDeps["Install dependencies"]
        end
        
        subgraph "Client Setup"
            NPMInstall["Run npm install"] --> NPMDev["Run npm run dev"]
        end
    end
```

### Server Installation

1. Clone the repository and navigate to the server directory:
   ```bash
   cd server
   ```

2. Create and configure the environment file:
   ```bash
   cp env.example .env
   ```

3. Edit the `.env` file to add your API keys:
   ```
   GOOGLE_API_KEY=your_gemini_api_key
   DAILY_API_KEY=your_daily_api_key
   ```

4. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

5. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

Sources: [README.md:31-51](), [server/requirements.txt:1-4]()

### Client Installation

From the project root directory:
```bash
npm install
```

This installs the necessary dependencies defined in package.json:
- @pipecat-ai/client-js: The Pipecat JavaScript SDK
- @pipecat-ai/daily-transport: The Daily WebRTC transport plugin
- ts-node-dev: For TypeScript development
- vite: For building and serving the web application

Sources: [README.md:53-58](), [package.json:14-19]()

## Configuration

### Server Configuration

The server component uses environment variables for configuration, loaded from the `.env` file in the server directory.

| Environment Variable | Description | Required |
|---------------------|-------------|----------|
| GOOGLE_API_KEY | API key for Google's Gemini services | Yes |
| DAILY_API_KEY | API key for Daily.co WebRTC services | Yes |
| DAILY_SAMPLE_ROOM_URL | Predefined Daily room URL (optional) | No |

Sources: [README.md:37-42]()

### Client Configuration

The client configuration is primarily handled through the RTVIClient initialization in the application code. The main configurable parameters include:

```javascript
const rtviClient = new RTVIClient({
  transport,
  params: {
    baseUrl: "http://localhost:7860/",  // Server URL
  },
  enableMic: true,  // Enable microphone
  enableCam: false, // Disable camera
  timeout: 30 * 1000, // Connection timeout in milliseconds
});
```

You can modify these parameters in the `src/app.ts` file.

Sources: [README.md:13-23]()

## Running the Application

### Server Startup

```mermaid
flowchart LR
    subgraph "Server Startup"
        ActivateVenv["Activate virtual environment"] --> RunServer["Run server.py"]
        RunServer --> ServerReady["Server running on http://localhost:7860"]
    end
```

1. Navigate to the server directory and ensure your virtual environment is activated:
   ```bash
   cd server
   source venv/bin/activate
   ```

2. Start the server:
   ```bash
   python server.py
   ```

3. The server should start and be available at http://localhost:7860

Sources: [README.md:46-51]()

### Client Startup

```mermaid
flowchart LR
    subgraph "Client Startup"
        NPMDev["Run npm run dev"] --> ClientReady["Client accessible at http://localhost:5173"]
    end
```

1. From the project root directory:
   ```bash
   npm run dev
   ```

2. Open the local URL displayed in the console (typically http://localhost:5173) in your web browser

Sources: [README.md:53-60]()

## Connection Flow

When you open the application in a web browser, the following connection process takes place:

```mermaid
sequenceDiagram
    participant User as "User/Browser"
    participant Client as "Web Client (RTVIClient)"
    participant Server as "Pipecat Server"
    participant Daily as "Daily.co API"
    participant Gemini as "Gemini API"

    User->>Client: Open application
    Client->>Server: Connection request
    Server->>Daily: Create/join room
    Daily->>Server: Return room token
    Server->>Client: Connection established
    User->>Client: Enable microphone
    Client->>Server: Audio stream via WebRTC
    Server->>Gemini: Process audio with Gemini API
    Gemini->>Server: AI response
    Server->>Client: Audio response and RTVI events
    Client->>User: Display conversation and play audio
```

The connection process demonstrates how the RTVIClient establishes a WebRTC connection with the server, which then relays audio to and from the Gemini API.

Sources: [README.md:62-77]()

## Deployment Options

The application can be deployed in different ways depending on your needs:

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Decision["Deployment Decision"] --> Environment{"Environment Type?"}
        
        Environment -->|"Development"| Local["Local Deployment"]
        Environment -->|"Production - Low Traffic"| VM["Single VM Deployment"]
        Environment -->|"Production - High Traffic"| Hosted["Hosted Pipecat Platform"]
        
        Local --> LocalServer["Run server.py locally"]
        Local --> LocalClient["Run npm run dev locally"]
        
        VM --> DeployServer["Deploy server directory"]
        VM --> CloudVM["Mid-range Cloud VM"]
        VM --> Scale["Scales to ~100 connections"]
        
        Hosted --> DailyBots["Daily Bots"]
        Hosted --> ManagedInfra["Managed infrastructure"]
    end
```

### Local Development

For development and testing, run both the server and client locally as described in the "Running the Application" section.

### Single VM Deployment

For small to medium production deployments:

1. Deploy the `/server` directory to a mid-range cloud VM
2. Set up environment variables and install dependencies
3. Run the server using a production-ready WSGI server
4. Build the client application using `npm run build`
5. Deploy the built client files to a web server

This approach can handle approximately 100 concurrent connections.

### Hosted Solution

For larger deployments or to avoid infrastructure management:

1. Consider using a hosted Pipecat platform such as Daily Bots
2. These platforms provide managed infrastructure and can scale to handle higher volumes
3. They often include additional features like analytics and monitoring

Sources: [README.md:118-122]()

## Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|------------------|
| Server fails to start | Verify Python dependencies are installed correctly and API keys are set in `.env` |
| Client fails to connect | Ensure the server is running and the baseUrl in client configuration points to the correct address |
| No audio input | Check that microphone permissions are granted in the browser |
| No audio output | Verify that the audio output device is working and not muted |
| High latency | Could be related to network conditions; WebRTC is optimized for low-latency as explained in the README |

### Verifying API Key Status

If experiencing issues with API integrations:

1. **Gemini API Key**: Test it using the Gemini API Playground
2. **Daily API Key**: Verify it in the Daily developer dashboard

Sources: [README.md:123-150]()

## Additional Resources

For more information about the components used in this application:

- The Gemini Multimodal Live API: https://ai.google.dev/api/multimodal-live
- Pipecat SDK for Gemini and WebRTC: https://github.com/pipecat-ai/pipecat-client-web
- Full-featured multimodal chat application: https://github.com/pipecat-ai/gemini-multimodal-live-demo

For detailed configuration options for specific deployment scenarios, see [Configuration](#4.2) and [Deployment Options](#4.3).

Sources: [README.md:153-186]()

---

