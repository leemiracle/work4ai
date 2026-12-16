<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 7 Mobile & Web App (happy-app) · fetched 2026-11-19 -->

# Mobile & Web App (happy-app)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/session-protocol-impl.md](docs/plans/session-protocol-impl.md)
- [packages/happy-app/app.config.js](packages/happy-app/app.config.js)
- [packages/happy-app/package.json](packages/happy-app/package.json)
- [packages/happy-app/release.cjs](packages/happy-app/release.cjs)
- [packages/happy-app/sources/realtime/RealtimeProvider.tsx](packages/happy-app/sources/realtime/RealtimeProvider.tsx)
- [packages/happy-app/sources/realtime/RealtimeProvider.web.tsx](packages/happy-app/sources/realtime/RealtimeProvider.web.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx)
- [packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx](packages/happy-app/sources/realtime/RealtimeVoiceSession.web.tsx)
- [packages/happy-app/sources/realtime/types.ts](packages/happy-app/sources/realtime/types.ts)
- [packages/happy-app/sources/sync/apiSocket.ts](packages/happy-app/sources/sync/apiSocket.ts)
- [packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts](packages/happy-app/sources/sync/revenueCat/revenueCat.web.ts)
- [packages/happy-app/sources/sync/storage.ts](packages/happy-app/sources/sync/storage.ts)
- [packages/happy-app/sources/sync/sync.ts](packages/happy-app/sources/sync/sync.ts)
- [patches/fix-livekit-room-reuse.cjs](patches/fix-livekit-room-reuse.cjs)
- [patches/fix-pglite-prisma-bytes.cjs](patches/fix-pglite-prisma-bytes.cjs)
- [scripts/postinstall.cjs](scripts/postinstall.cjs)
- [scripts/release.cjs](scripts/release.cjs)

</details>



## Purpose and Scope

This document covers the `happy-app` package, a React Native/Expo application providing mobile (iOS/Android) and web interfaces for monitoring and controlling AI coding agents. The app consumes encrypted data from `happy-server`, manages application state via Zustand, and provides real-time updates via WebSocket and ElevenLabs voice integration. For server deployment details, see [Server (happy-server)](#8). For the session protocol specification, see [Session Protocol](#3.2). For encryption implementation details, see [Encryption & Zero-Knowledge Architecture](#3.3).

**Sources:** [packages/happy-app/package.json:1-194](), [packages/happy-app/sources/sync/sync.ts:1-79]()

---

## Application Overview

The `happy-app` is a cross-platform application built with React Native and Expo. It runs on iOS, Android, and Web (with experimental macOS support via Tauri), providing a unified interface for:

- **Session monitoring**: View active AI coding sessions in real-time.
- **Remote control**: Send messages, approve permissions, and stop sessions.
- **Real-time Voice**: Conversational AI interface using ElevenLabs and LiveKit.
- **Machine management**: Monitor connected development machines.
- **Artifact management**: Create and view session artifacts.
- **Social features**: Friend management and activity feed.
- **In-app purchases**: RevenueCat integration for premium features.

The app communicates exclusively via encrypted channels—it never sees unencrypted session data on the server. For details, see [Application Overview](#7.1).

### Technology Stack

| Component | Technology |
|-----------|-----------|
| Framework | React Native 0.83.1, Expo 55.0.8 [packages/happy-app/package.json:80-141]() |
| State Management | Zustand 5.0.6 [packages/happy-app/package.json:160-160]() |
| Persistence | MMKV 3.3.3 [packages/happy-app/package.json:149-149]() |
| Encryption | libsodium-wrappers 0.8.2 [packages/happy-app/package.json:133-133]() |
| Real-time | Socket.IO Client 4.8.1 [packages/happy-app/package.json:159-159]() |
| Voice | ElevenLabs SDK, LiveKit [packages/happy-app/package.json:48-55]() |

**Sources:** [packages/happy-app/package.json:46-176](), [packages/happy-app/app.config.js:25-163]()

---

## State Management Architecture

The app uses a central **Zustand store** (`storage.ts`) for reactive state and a **Sync class** (`sync.ts`) to orchestrate data flows. For details, see [State Management Architecture](#7.2).

### State Orchestration Diagram

```mermaid
graph TB
    subgraph "State Layer (Zustand)"
        Zustand["storage.ts<br/>StorageState"]
        Reducer["reducer.ts<br/>Message Reducer"]
    end
    
    subgraph "Orchestration Layer"
        SyncClass["Sync Class<br/>sync.ts"]
        InvSync["InvalidateSync<br/>utils/sync.ts"]
    end
    
    subgraph "Communication Layer"
        ApiSocket["apiSocket.ts<br/>Socket.IO"]
        ApiRest["REST API<br/>Axios/Fetch"]
    end

    SyncClass --> InvSync
    InvSync --> ApiRest
    SyncClass --> ApiSocket
    ApiSocket --> Zustand
    ApiRest --> Zustand
    Zustand --> Reducer
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:79-130](), [packages/happy-app/sources/sync/storage.ts:138-166]()

---

## Data Synchronization

Data is synchronized using the **InvalidateSync pattern**, which queues and deduplicates fetch requests for sessions, machines, artifacts, and settings. The app operates **offline-first**, persisting data to MMKV and queuing messages in a `pendingOutbox` during connectivity loss. For details, see [Data Synchronization](#7.3).

**Sources:** [packages/happy-app/sources/sync/sync.ts:121-130](), [packages/happy-app/sources/sync/persistence.ts:1-24]()

---

## Message Processing

Messages are received as encrypted `RawRecord` objects via WebSocket or REST. They undergo decryption, normalization via `RawRecordSchema`, and are then processed by the `applyMessages` reducer to update the session state. For details, see [Message Processing](#7.4).

### Message Flow Diagram

```mermaid
graph LR
    subgraph "Input"
        EncMsg["Encrypted Message<br/>RawRecord"]
    end
    
    subgraph "Processing"
        Decrypt["Encryption.decryptRawRecord()<br/>AES-256-GCM"]
        Normalize["normalizeRawMessage()<br/>typesRaw.ts"]
        Reducer["applyMessages()<br/>reducer.ts"]
    end
    
    subgraph "Output"
        UIReady["Message[]<br/>SessionMessages"]
    end

    EncMsg --> Decrypt
    Decrypt --> Normalize
    Normalize --> Reducer
    Reducer --> UIReady
```

**Sources:** [packages/happy-app/sources/sync/sync.ts:256-305](), [packages/happy-app/sources/sync/typesRaw.ts:17-18](), [packages/happy-app/sources/sync/reducer/reducer.ts:14-14]()

---

## Voice & Realtime Features

The app integrates **ElevenLabs Conversational AI** and **LiveKit** for low-latency voice interaction. It features a Voice Activity Detection (VAD) pipeline to manage the `realtimeMode` (idle, user-speaking, agent-speaking). For details, see [Voice & Realtime Features](#7.5).

### Voice Architecture Diagram

```mermaid
graph TB
    subgraph "UI Component"
        RealtimeProvider["RealtimeProvider.tsx"]
        RealtimeVoiceSession["RealtimeVoiceSession.tsx"]
    end

    subgraph "Voice SDKs"
        ElevenLabs["@elevenlabs/react-native"]
        LiveKit["@livekit/react-native"]
    end

    subgraph "State"
        VoiceStore["storage.getState().setRealtimeMode()"]
    end

    RealtimeProvider --> RealtimeVoiceSession
    RealtimeVoiceSession --> ElevenLabs
    ElevenLabs --> LiveKit
    RealtimeVoiceSession -.->|VAD Score| VoiceStore
```

**Sources:** [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:19-106](), [packages/happy-app/sources/realtime/RealtimeProvider.tsx:5-12](), [packages/happy-app/sources/sync/storage.ts:161-162]()

---

## Key Classes and Functions Reference

| Entity | File | Purpose |
|--------|------|---------|
| `Sync` | [packages/happy-app/sources/sync/sync.ts:79-130]() | Orchestrates all data synchronization and encryption. |
| `storage` | [packages/happy-app/sources/sync/storage.ts:138-166]() | Zustand store holding the entire application state. |
| `ApiSocket` | [packages/happy-app/sources/sync/apiSocket.ts:38-47]() | Manages Socket.IO connection and RPC calls. |
| `RealtimeVoiceSessionImpl` | [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx:19-106]() | Implementation of ElevenLabs voice session lifecycle. |
| `InvalidateSync` | [packages/happy-app/sources/utils/sync.ts:10-10]() | Helper for managing idempotent sync operations. |

**Sources:** [packages/happy-app/sources/sync/sync.ts](), [packages/happy-app/sources/sync/storage.ts](), [packages/happy-app/sources/sync/apiSocket.ts](), [packages/happy-app/sources/realtime/RealtimeVoiceSession.tsx]()

---

