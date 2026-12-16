<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/rtvi-web-demo · page 4 Session System · fetched 2026-11-25 -->

# Session System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Session/Agent/index.tsx](src/components/Session/Agent/index.tsx)
- [src/components/Session/index.tsx](src/components/Session/index.tsx)

</details>



The Session System is the core component that manages the active conversation between the user and the AI agent in the RTVI Web Demo. This page documents how the Session component orchestrates the interaction between user inputs, the agent's responses, and the various UI elements that facilitate this conversation.

For information about the Agent component specifically, see [Agent Component](#4.1). For details about user input handling, see [User Input Interface](#4.2).

## Overview

The Session System activates after the user completes configuration and connects to the RTVI backend. It provides the conversational interface, microphone controls, real-time performance metrics, and session management options. The Session component serves as the orchestrator of the conversation experience, coordinating between the user interface elements and the underlying RTVI client.

```mermaid
graph TD
    subgraph "Session System"
        session["Session Component"]
        agent["Agent Component"]
        userMic["UserMicBubble"]
        dialogConfig["Configuration Dialog"]
        statsTray["Stats Panel"]
        controlBar["Session Controls"]
    end

    subgraph "External Components"
        rtviClient["RTVIClient"]
        llmHelper["LLM Helper"]
        statsAggregator["StatsAggregator"]
    end

    session -->|"renders"| agent
    session -->|"renders"| userMic
    session -->|"renders"| controlBar
    session -->|"conditionally shows"| dialogConfig
    session -->|"conditionally shows"| statsTray
    
    session -->|"uses"| rtviClient
    session -->|"retrieves"| llmHelper
    session -->|"creates"| statsAggregator
    
    agent -->|"uses"| statsAggregator
    agent -->|"updates from"| rtviClient
    userMic -->|"controls"| rtviClient

    controlBar -->|"interrupt"| rtviClient
    controlBar -->|"configure"| dialogConfig
    controlBar -->|"show stats"| statsTray
    controlBar -->|"end session"| session
```

Sources: [src/components/Session/index.tsx:31-216](). [src/components/Session/Agent/index.tsx:15-71]()

## Key Components

The Session System consists of several interconnected components that work together to provide a seamless conversation experience:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Session | Main container that orchestrates the conversation | `Session` component in index.tsx |
| Agent | Visual representation of the AI assistant | `Agent` component in Agent/index.tsx |
| UserMicBubble | Controls for user microphone input | External component used by Session |
| Configuration Dialog | Modal for adjusting settings mid-session | Rendered conditionally within Session |
| Stats Panel | Shows performance metrics | Rendered conditionally within Session |
| Session Controls | Buttons for managing the session | Footer section in Session component |

Sources: [src/components/Session/index.tsx:127-211](). [src/components/Session/Agent/index.tsx:15-69]()

## Session Lifecycle

The Session component manages a complete lifecycle from initialization to termination of a conversation with the AI agent.

```mermaid
sequenceDiagram
    participant User
    participant Session
    participant RTVIClient
    participant Agent
    
    Session->>Session: Initialize (hasStarted=false, muted=startAudioOff)
    Session->>RTVIClient: Get LLM Helper
    Session->>Session: Create StatsAggregator
    
    RTVIClient->>Session: BotReady event
    Session->>RTVIClient: llmHelper.appendToMessages("Greet the user")
    RTVIClient->>Agent: Start speaking (greeting)
    RTVIClient->>Session: BotStoppedSpeaking event
    Session->>Session: setHasStarted(true)
    
    alt If not startAudioOff
        Session->>RTVIClient: enableMic(true)
    end
    
    Note over User,Agent: Active conversation
    
    User->>Session: Toggle Mic Button
    Session->>RTVIClient: enableMic(muted)
    Session->>Session: setMuted(!muted)
    
    User->>Session: Interrupt Button
    Session->>RTVIClient: action({service:"tts", action:"interrupt"})
    
    User->>Session: Show Stats Button
    Session->>Session: setShowStats(true)
    Session->>User: Display Stats Panel
    
    User->>Session: Configure Button
    Session->>Session: setShowDevices(true)
    Session->>User: Display Configuration Dialog
    
    User->>Session: End Button
    Session->>Session: onLeave()
    Session->>RTVIClient: disconnect()
```

Sources: [src/components/Session/index.tsx:42-95](). [src/components/Session/index.tsx:109-125]()

## State Management

The Session component manages several pieces of state that control the conversation flow and user interface:

| State Variable | Purpose | Initialization | Updates |
|----------------|---------|---------------|---------|
| hasStarted | Tracks if conversation has begun | `false` | Set to `true` after bot finishes first utterance |
| showDevices | Controls configuration dialog visibility | `false` | Toggled by settings button |
| showStats | Controls statistics panel visibility | `false` | Toggled by stats button |
| muted | Tracks microphone mute status | `startAudioOff` prop | Toggled by microphone button |

The component also responds to the transport state passed as a prop, and automatically triggers the leave action if an error occurs.

Sources: [src/components/Session/index.tsx:35-38](). [src/components/Session/index.tsx:63-69](). [src/components/Session/index.tsx:89-94]()

## Event Handling

The Session component listens for several events from the RTVI client and responds accordingly:

```mermaid
graph TD
    subgraph "RTVI Events"
        botReady["RTVIEvent.BotReady"]
        metrics["RTVIEvent.Metrics"]
        botStoppedSpeaking["RTVIEvent.BotStoppedSpeaking"]
    end

    subgraph "Session Handlers"
        greetUser["Prompt bot to greet user"]
        collectMetrics["Collect performance metrics"]
        markStarted["Mark conversation as started"]
    end

    botReady -->|"triggers"| greetUser
    metrics -->|"triggers"| collectMetrics
    botStoppedSpeaking -->|"triggers"| markStarted

    greetUser -->|"calls"| llmHelper["llmHelper.appendToMessages()"]
    collectMetrics -->|"calls"| statsAggregator["statsAggregator.addStat()"]
    markStarted -->|"calls"| setHasStarted["setHasStarted(true)"]
```

Sources: [src/components/Session/index.tsx:44-69]()

## User Interface Components

The Session UI consists of several key elements arranged to provide an intuitive conversation experience:

1. **Agent Display Area**: Shows the AI agent avatar, model badge, and latency information
2. **User Microphone Bubble**: Provides visual feedback and control of the user's microphone
3. **Control Bar**: Contains buttons for interrupting the bot, viewing statistics, configuring settings, and ending the session
4. **Modal Dialogs**: Configuration dialog and statistics panel that appear when activated

```mermaid
graph TB
    subgraph "Session UI Structure"
        sessionContainer["Session Container"]
        dialogModal["Configuration Dialog Modal"]
        statsPortal["Stats Portal"]
        
        agentSection["Agent Section"]
        micBubble["User Mic Bubble"]
        footerControls["Footer Controls"]
        
        agentCard["Agent Card"]
        interruptBtn["Interrupt Button"]
        statsBtn["Stats Button"]
        configBtn["Configure Button"]
        endBtn["End Button"]
    end
    
    sessionContainer -->|"contains"| dialogModal
    sessionContainer -->|"portal to #tray"| statsPortal
    sessionContainer -->|"contains"| agentSection
    sessionContainer -->|"contains"| footerControls
    
    agentSection -->|"contains"| agentCard
    agentSection -->|"contains"| micBubble
    
    agentCard -->|"renders"| agent["Agent Component"]
    
    footerControls -->|"contains"| interruptBtn
    footerControls -->|"contains"| statsBtn
    footerControls -->|"contains"| configBtn
    footerControls -->|"contains"| endBtn
```

Sources: [src/components/Session/index.tsx:127-211]()

## Interaction with the Agent Component

The Session component acts as a container for the Agent component, which represents the AI assistant in the conversation. It passes down key properties:

- `isReady`: Derived from the transport state to indicate if the backend connection is ready
- `statsAggregator`: For tracking and displaying performance metrics

The Agent component handles its own internal state for showing the AI's status (initializing, connected, or disconnected) and renders the visual representation of the AI.

Sources: [src/components/Session/index.tsx:154-160](). [src/components/Session/Agent/index.tsx:15-69]()

## Microphone Management

The Session component provides a dedicated UserMicBubble component for controlling the user's microphone. This component:

1. Shows when the conversation has started (`active` prop)
2. Displays the current mute status (`muted` prop)
3. Allows the user to toggle mute state via the `handleMute` callback

The Session component handles the actual microphone logic by:
- Maintaining the muted state variable
- Calling `rtviClient.enableMic()` to toggle the microphone
- Automatically enabling the microphone when the conversation starts (if not explicitly muted)

Sources: [src/components/Session/index.tsx:73-82](). [src/components/Session/index.tsx:109-112](). [src/components/Session/index.tsx:162-166]()

## Conversation Controls

The Session component provides several controls for managing the conversation:

1. **Interrupt Button**: Sends a command to the TTS service to stop the current utterance
2. **Stats Button**: Toggles the visibility of the performance statistics panel
3. **Configure Button**: Opens the configuration dialog to adjust settings
4. **End Button**: Terminates the session and returns to the previous screen

These controls are implemented as buttons in the footer section of the component.

Sources: [src/components/Session/index.tsx:114-125](). [src/components/Session/index.tsx:169-208]()

## Performance Monitoring

The Session component creates and maintains a StatsAggregator instance to track performance metrics throughout the conversation. This aggregator:

1. Is initialized when the Session component mounts
2. Collects metrics from the RTVI client's Metrics events
3. Is passed to the Agent component and Stats panel for display

This enables real-time monitoring of system performance, particularly focusing on time-to-first-byte (TTFB) metrics that indicate responsiveness.

Sources: [src/components/Session/index.tsx:54-61](). [src/components/Session/index.tsx:84-87]()

## Integration with RTVI Client

The Session system integrates closely with the RTVI client to manage the communication with the backend services:

1. Accesses the client via the `useRTVIClient` hook
2. Retrieves the LLM helper to send prompts to the language model
3. Registers event listeners for key events (BotReady, Metrics, BotStoppedSpeaking)
4. Controls the microphone state via the client
5. Sends interrupt commands to the TTS service

This integration allows the Session system to serve as the bridge between the user interface and the underlying voice AI technology.

Sources: [src/components/Session/index.tsx:33-34](). [src/components/Session/index.tsx:44-69](). [src/components/Session/index.tsx:114-125]()

---

