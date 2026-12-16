<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-client-web · page 4 Usage Guides · fetched 2026-11-25 -->

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)

</details>



This page provides practical guides for using the Pipecat Client Web libraries to build applications that interact with Pipecat's real-time AI services. These guides cover basic setup, configuration, authentication, and common usage patterns to help you effectively integrate Pipecat into your web applications. For detailed API reference information, see [Core JavaScript Client](#2) and [React Components](#3).

## Client Setup Flow

```mermaid
flowchart TD
    A["Install Packages"] --> B["Create Transport"]
    B --> C["Initialize RTVIClient"]
    C --> D["Configure Client"]
    D --> E["Setup Event Handlers"]
    E --> F["Connect to Service"]
    F --> G["Interact with Bot"]
    
    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: [README.md:56-76](), [client-js/README.md:17-105]()

## Getting Started

### Installation

To use Pipecat Client Web, you need to install the necessary packages:

```bash
# Install core JavaScript client
npm install @pipecat-ai/client-js

# For React applications
npm install @pipecat-ai/client-react

# Install a transport implementation
npm install @pipecat-ai/daily-transport  # Example transport
```

The Pipecat Client Web system requires three main components:

1. **Core JS Client**: Provides the foundation for connecting to Pipecat services
2. **React Components** (optional): Simplifies integration in React applications
3. **Transport Implementation**: Handles the underlying media connections

Sources: [README.md:56-76](), [client-react/README.md:8-12](), [client-js/README.md:8-14]()

### Basic Client Setup

The standard setup involves creating an `RTVIClient` instance with appropriate configuration:

```javascript
import { RTVIClient } from "@pipecat-ai/client-js";
import { DailyTransport } from "@pipecat-ai/daily-transport";

// Create transport instance
const dailyTransport = new DailyTransport();

// Initialize client with configuration
const rtviClient = new RTVIClient({
  transport: dailyTransport,
  params: {
    baseUrl: "https://your-server-endpoint",
    services: {
      llm: "together",
      tts: "cartesia"
    }
  },
  enableMic: true,
  enableCam: false,
  timeout: 15000
});

// Connect to the service
try {
  await rtviClient.connect();
  console.log("Connected successfully");
} catch (error) {
  console.error("Connection failed:", error);
}
```

Sources: [README.md:83-158](), [client-js/README.md:20-91]()

### React Integration

For React applications, use the provided components and hooks:

```jsx
import { RTVIClient } from "@pipecat-ai/client-js";
import { RTVIClientProvider, RTVIClientAudio, useRTVIClient } from "@pipecat-ai/client-react";

// Create client instance
const client = new RTVIClient({
  /* configuration */
});

// App component
function App() {
  return (
    <RTVIClientProvider client={client}>
      <ConversationControls />
      <RTVIClientAudio /> {/* Handles bot audio automatically */}
    </RTVIClientProvider>
  );
}

// Component using the client
function ConversationControls() {
  const client = useRTVIClient();
  
  const handleStart = async () => {
    try {
      await client.connect();
    } catch (error) {
      console.error("Failed to connect:", error);
    }
  };
  
  return (
    <button onClick={handleStart}>Start Conversation</button>
  );
}
```

Sources: [client-react/README.md:14-44]()

## Authentication and Connection

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant Client as "RTVIClient"
    participant Server as "Your Server"
    participant Pipecat as "Pipecat Server"
    
    App->>Client: "connect()"
    Client->>Server: "HTTP Connect Request"
    Server->>Pipecat: "Authentication Request"
    Pipecat-->>Server: "Auth Bundle"
    Server-->>Client: "Auth Bundle"
    Client->>Client: "transport.connect(authBundle)"
    Client->>Pipecat: "Establish connection"
    Client->>Pipecat: "sendReadyMessage()"
    Pipecat-->>Client: "BOT_READY message"
    Client-->>App: "onBotReady callback"
```

The connection process involves:

1. Client calls `connect()`
2. A request is sent to your server endpoint
3. Your server authenticates with Pipecat and returns an auth bundle
4. The client uses this bundle to establish a connection through the transport
5. Once the bot is ready, callbacks are triggered

Sources: [CHANGELOG.md:98-117](), [README.md:83-105]()

## Media Management

### Microphone and Camera Controls

The `RTVIClient` provides methods for controlling media devices:

```javascript
// Enable/disable microphone
await client.setMicEnabled(true);  // Enable microphone
await client.setMicEnabled(false); // Disable microphone

// Enable/disable camera
await client.setCameraEnabled(true);  // Enable camera
await client.setCameraEnabled(false); // Disable camera

// Check current state
const isMicEnabled = client.isMicEnabled;
const isCameraEnabled = client.isCameraEnabled;
```

For React applications, you can use dedicated hooks and components:

```jsx
import { useRTVIClientMicControl, useRTVIClientCamControl } from "@pipecat-ai/client-react";

function MediaControls() {
  const { isMicEnabled, setMicEnabled } = useRTVIClientMicControl();
  const { isCameraEnabled, setCameraEnabled } = useRTVIClientCamControl();
  
  return (
    <div>
      <button onClick={() => setMicEnabled(!isMicEnabled)}>
        {isMicEnabled ? 'Mute' : 'Unmute'}
      </button>
      <button onClick={() => setCameraEnabled(!isCameraEnabled)}>
        {isCameraEnabled ? 'Turn Off Camera' : 'Turn On Camera'}
      </button>
    </div>
  );
}
```

Sources: [client-react/README.md:205-234]()

### Device Selection

You can list and select specific media devices using React hooks:

```jsx
import { useRTVIClientMediaDevices } from "@pipecat-ai/client-react";

function DeviceSelectors() {
  const {
    availableMics,
    availableCams,
    selectedMic,
    selectedCam,
    updateMic,
    updateCam
  } = useRTVIClientMediaDevices();
  
  return (
    <div>
      <select 
        value={selectedMic?.deviceId || ''} 
        onChange={e => updateMic(e.target.value)}
      >
        {availableMics.map(mic => (
          <option key={mic.deviceId} value={mic.deviceId}>
            {mic.label}
          </option>
        ))}
      </select>
      
      <select 
        value={selectedCam?.deviceId || ''} 
        onChange={e => updateCam(e.target.value)}
      >
        {availableCams.map(cam => (
          <option key={cam.deviceId} value={cam.deviceId}>
            {cam.label}
          </option>
        ))}
      </select>
    </div>
  );
}
```

Sources: [client-react/README.md:160-204]()

### Screen Sharing

The client supports screen sharing functionality:

```javascript
// Start screen sharing
try {
  await client.startScreenShare();
  console.log("Screen sharing started");
} catch (error) {
  console.error("Failed to start screen sharing:", error);
}

// Stop screen sharing
await client.stopScreenShare();

// Check if currently sharing screen
const isSharing = client.isSharingScreen;
```

Sources: [CHANGELOG.md:32-39]()

## Event Handling

```mermaid
graph LR
    A["RTVIClient"] --> B["Event System"]
    A --> C["Callbacks"]
    
    B --> D["client.on(RTVIEvent.X, handler)"]
    B --> E["client.off(RTVIEvent.X, handler)"]
    
    C --> F["callbacks: { onX: handler }"]
    
    G["React Hooks"] --> H["useRTVIClientEvent(RTVIEvent.X, handler)"]
```

The `RTVIClient` provides two ways to handle events:

### Using Callbacks

Callbacks are specified when creating the client:

```javascript
const client = new RTVIClient({
  // Other options...
  callbacks: {
    onConnected: () => console.log("Connected"),
    onDisconnected: () => console.log("Disconnected"),
    onBotConnected: () => console.log("Bot joined"),
    onBotReady: () => console.log("Bot is ready"),
    onTransportStateChanged: (state) => console.log("Transport state:", state),
    onBotLlmText: (text) => console.log("Bot text:", text),
    // Other callbacks...
  }
});
```

### Using the Event System

```javascript
import { RTVIEvent } from "@pipecat-ai/client-js";

// Subscribe to events
client.on(RTVIEvent.Connected, () => console.log("Connected"));
client.on(RTVIEvent.BotReady, () => console.log("Bot is ready"));
client.on(RTVIEvent.BotLlmText, (text) => console.log("Bot text:", text));

// Unsubscribe when needed
const handler = () => console.log("Bot is ready");
client.on(RTVIEvent.BotReady, handler);
client.off(RTVIEvent.BotReady, handler);
```

### Using React Hooks

```jsx
import { useCallback } from "react";
import { RTVIEvent } from "@pipecat-ai/client-js";
import { useRTVIClientEvent } from "@pipecat-ai/client-react";

function EventListener() {
  const handleBotReady = useCallback(() => {
    console.log("Bot is ready to interact");
  }, []);
  
  useRTVIClientEvent(RTVIEvent.BotReady, handleBotReady);
  
  // ...
}
```

Sources: [README.md:132-172](), [client-react/README.md:135-158]()

## Common Event Types

| Event Type | Description | Data |
|------------|-------------|------|
| `RTVIEvent.Connected` | User connected to the service | None |
| `RTVIEvent.Disconnected` | User disconnected from the service | None |
| `RTVIEvent.BotConnected` | Bot joined the session | None |
| `RTVIEvent.BotDisconnected` | Bot left the session | None |
| `RTVIEvent.BotReady` | Bot is ready to interact | None |
| `RTVIEvent.TransportStateChanged` | Transport state changed | TransportState |
| `RTVIEvent.BotLlmStarted` | Bot's LLM response started | None |
| `RTVIEvent.BotLlmStopped` | Bot's LLM response stopped | None |
| `RTVIEvent.BotLlmText` | Bot's LLM generated text | BotLLMTextData |
| `RTVIEvent.BotTtsStarted` | Bot's TTS response started | None |
| `RTVIEvent.BotTtsStopped` | Bot's TTS response stopped | None |
| `RTVIEvent.BotTtsText` | Bot's TTS text output | BotTTSTextData |
| `RTVIEvent.BotStartedSpeaking` | Bot started speaking | None |
| `RTVIEvent.BotStoppedSpeaking` | Bot stopped speaking | None |
| `RTVIEvent.Config` | Configuration received | RTVIClientConfigOption[] |

Sources: [CHANGELOG.md:120-129](), [CHANGELOG.md:85-91]()

## Advanced Configuration

### Client Configuration Options

The `RTVIClient` constructor accepts various configuration options:

```javascript
const client = new RTVIClient({
  // Required: Transport implementation
  transport: new DailyTransport(),
  
  // Optional: Media settings
  enableMic: true,
  enableCam: false,
  
  // Optional: Connection timeout in milliseconds
  timeout: 15000,
  
  // Optional: Event callbacks
  callbacks: {
    // Event callbacks...
  },
  
  // Optional: Advanced parameters
  params: {
    // Detailed configuration...
  }
});
```

Sources: [README.md:93-151](), [client-js/README.md:26-84]()

### Connection Parameters

The `params` object allows for detailed configuration:

```javascript
const client = new RTVIClient({
  // Other options...
  params: {
    // Server endpoint URL (required)
    baseUrl: "https://your-server-endpoint",
    
    // Custom HTTP headers
    headers: {
      "X-Custom-Header": "value"
    },
    
    // Custom endpoint paths (relative to baseUrl)
    endpoints: {
      connect: "custom-connect",
      action: "custom-action"
    },
    
    // Additional request data
    requestData: {
      clientId: "user-123"
    },
    
    // Service configuration
    services: {
      llm: "together",
      tts: "cartesia"
    },
    
    // Detailed configuration options
    config: [
      {
        service: "tts",
        options: [
          { name: "voice", value: "79a125e8-cd45-4c13-8a67-188112f4dd22" }
        ]
      },
      {
        service: "llm",
        options: [
          { name: "model", value: "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo" },
          {
            name: "messages",
            value: [
              {
                role: "system",
                content: "You are a helpful assistant..."
              }
            ]
          }
        ]
      }
    ]
  }
});
```

Sources: [README.md:95-127](), [CHANGELOG.md:106-117]()

## Performing Actions

You can perform actions using the `action` method:

```javascript
// Send a custom action to the bot
try {
  const response = await client.action({
    type: "custom-action",
    data: {
      // Action-specific data
      query: "What's the weather like today?",
      location: "San Francisco"
    }
  });
  
  console.log("Action response:", response);
} catch (error) {
  console.error("Action failed:", error);
}
```

Actions can be performed in both connected and disconnected states. When disconnected, the action is sent to the server-side endpoint.

Sources: [CHANGELOG.md:119-126]()

## Common Usage Patterns

### Basic Chat Interface in React

```jsx
import { useState, useCallback } from "react";
import { RTVIClient, RTVIEvent } from "@pipecat-ai/client-js";
import { 
  RTVIClientProvider, 
  RTVIClientAudio,
  useRTVIClient,
  useRTVIClientEvent,
  useRTVIClientMicControl
} from "@pipecat-ai/client-react";

// Create client instance
const client = new RTVIClient({
  // Configuration...
});

function ChatApp() {
  return (
    <RTVIClientProvider client={client}>
      <ChatInterface />
      <RTVIClientAudio />
    </RTVIClientProvider>
  );
}

function ChatInterface() {
  const client = useRTVIClient();
  const { isMicEnabled, setMicEnabled } = useRTVIClientMicControl();
  const [messages, setMessages] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  
  // Handle connection events
  useRTVIClientEvent(RTVIEvent.Connected, useCallback(() => {
    setIsConnected(true);
  }, []));
  
  useRTVIClientEvent(RTVIEvent.Disconnected, useCallback(() => {
    setIsConnected(false);
  }, []));
  
  // Handle bot messages
  useRTVIClientEvent(RTVIEvent.BotLlmText, useCallback((text) => {
    setMessages(prev => [...prev, { sender: 'bot', text }]);
  }, []));
  
  // Connect to the service
  const handleConnect = async () => {
    try {
      await client.connect();
    } catch (error) {
      console.error("Connection failed:", error);
    }
  };
  
  // Disconnect from the service
  const handleDisconnect = async () => {
    await client.disconnect();
  };
  
  return (
    <div>
      <div className="controls">
        {!isConnected ? (
          <button onClick={handleConnect}>Start Conversation</button>
        ) : (
          <>
            <button onClick={handleDisconnect}>End Conversation</button>
            <button onClick={() => setMicEnabled(!isMicEnabled)}>
              {isMicEnabled ? 'Mute' : 'Unmute'}
            </button>
          </>
        )}
      </div>
      
      <div className="messages">
        {messages.map((msg, index) => (
          <div key={index} className={`message ${msg.sender}`}>
            {msg.text}
          </div>
        ))}
      </div>
    </div>
  );
}
```

Sources: [client-react/README.md:14-44](), [README.md:83-172]()

### Updating Bot Configuration

```javascript
// Update bot configuration at runtime
try {
  await client.updateConfig([
    {
      service: "llm",
      options: [
        { name: "model", value: "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo" },
        { name: "temperature", value: 0.7 }
      ]
    },
    {
      service: "tts",
      options: [
        { name: "voice", value: "new-voice-id" },
        { name: "speed", value: 1.2 }
      ]
    }
  ]);
  
  console.log("Configuration updated successfully");
} catch (error) {
  console.error("Failed to update configuration:", error);
}
```

Sources: [CHANGELOG.md:98-117]()

### Disconnecting the Bot

You can disconnect just the bot while keeping the client connected:

```javascript
// Disconnect only the bot from the session
await client.disconnectBot();

// Later reconnect by sending a new action
await client.action({ type: "start-conversation" });
```

Sources: [CHANGELOG.md:71-76]()

## Transport System Architecture

```mermaid
graph TD
    A["RTVIClient"] --> B["Transport Interface"]
    B --> C["Transport Implementation<br>(e.g., DailyTransport)"]
    
    A --> D["MessageDispatcher"]
    D --> E["RTVIMessage"]
    
    A --> F["Event System"]
    F --> G["RTVIEvent"]
    
    C --> H["Media Streams"]
    H --> I["Audio Track"]
    H --> J["Video Track"]
    H --> K["Screen Share Track"]
```

The Transport system is an abstraction that handles the actual communication with Pipecat servers. The `RTVIClient` communicates with this layer through a defined interface, allowing different transport implementations to be used.

Sources: [README.md:39-55](), [CHANGELOG.md:32-42]()

---

