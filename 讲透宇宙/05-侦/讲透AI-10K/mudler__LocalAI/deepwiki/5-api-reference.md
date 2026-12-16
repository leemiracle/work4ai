<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 5 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/python/coqui/backend.py](backend/python/coqui/backend.py)
- [backend/python/faster-whisper/backend.py](backend/python/faster-whisper/backend.py)
- [core/backend/embeddings.go](core/backend/embeddings.go)
- [core/backend/image.go](core/backend/image.go)
- [core/backend/model_identity_modalities_test.go](core/backend/model_identity_modalities_test.go)
- [core/backend/rerank.go](core/backend/rerank.go)
- [core/backend/soundgeneration.go](core/backend/soundgeneration.go)
- [core/backend/soundgeneration_history_test.go](core/backend/soundgeneration_history_test.go)
- [core/backend/token_metrics.go](core/backend/token_metrics.go)
- [core/backend/tokenize.go](core/backend/tokenize.go)
- [core/backend/transcript.go](core/backend/transcript.go)
- [core/backend/tts.go](core/backend/tts.go)
- [core/cli/transcript.go](core/cli/transcript.go)
- [core/cli/tts.go](core/cli/tts.go)
- [core/http/auth/features.go](core/http/auth/features.go)
- [core/http/endpoints/elevenlabs/tts.go](core/http/endpoints/elevenlabs/tts.go)
- [core/http/endpoints/localai/api_instructions.go](core/http/endpoints/localai/api_instructions.go)
- [core/http/endpoints/localai/api_instructions_test.go](core/http/endpoints/localai/api_instructions_test.go)
- [core/http/endpoints/localai/system.go](core/http/endpoints/localai/system.go)
- [core/http/endpoints/localai/tokenize.go](core/http/endpoints/localai/tokenize.go)
- [core/http/endpoints/localai/tts.go](core/http/endpoints/localai/tts.go)
- [core/http/endpoints/openai/transcription.go](core/http/endpoints/openai/transcription.go)
- [core/http/endpoints/studio/errmap.go](core/http/endpoints/studio/errmap.go)
- [core/http/endpoints/studio/pages.go](core/http/endpoints/studio/pages.go)
- [core/http/endpoints/studio/pageshares.go](core/http/endpoints/studio/pageshares.go)
- [core/http/endpoints/studio/sharedpages.go](core/http/endpoints/studio/sharedpages.go)
- [core/http/routes/studio.go](core/http/routes/studio.go)
- [core/http/routes/studio_pageshares_test.go](core/http/routes/studio_pageshares_test.go)
- [core/schema/chats.go](core/schema/chats.go)
- [core/schema/localai.go](core/schema/localai.go)
- [core/schema/page_shares.go](core/schema/page_shares.go)
- [core/schema/pages.go](core/schema/pages.go)
- [core/schema/tokenize.go](core/schema/tokenize.go)
- [core/schema/transcription.go](core/schema/transcription.go)
- [core/services/studio/pages/pages.go](core/services/studio/pages/pages.go)
- [core/services/studio/pages/shared.go](core/services/studio/pages/shared.go)
- [core/services/studio/pages/trust.go](core/services/studio/pages/trust.go)
- [core/services/studio/sharedfolders/api.go](core/services/studio/sharedfolders/api.go)
- [core/services/studio/sharedfolders/folders.go](core/services/studio/sharedfolders/folders.go)
- [core/services/studio/sharedfolders/owned.go](core/services/studio/sharedfolders/owned.go)
- [core/services/studio/sharedfolders/owned_test.go](core/services/studio/sharedfolders/owned_test.go)
- [swagger/docs.go](swagger/docs.go)
- [swagger/swagger.json](swagger/swagger.json)
- [swagger/swagger.yaml](swagger/swagger.yaml)

</details>



## Purpose and Scope

This page introduces LocalAI’s REST API surfaces and points to child pages for their detailed endpoint specifications, request and response formats, and behavior. The API specification is represented as Swagger 2.0, with a base path of `/`; the generated specification includes endpoints such as `POST /3d/generations` and `GET /api/addons/apps`. [swagger/swagger.json:6-21]() [swagger/swagger.json:49-74]() [swagger/swagger.json:120-155]()

For full endpoint parameter lists, schemas, and error details, see the child pages below. The Swagger document is the API specification; the supplied source also shows route-feature mappings and Studio route registration. [swagger/swagger.json:6-21]() [core/http/auth/features.go:3-17]() [core/http/routes/studio.go:61-80]()

Sources: [swagger/swagger.json:6-21](), [swagger/swagger.json:49-74](), [swagger/swagger.json:120-155](), [core/http/auth/features.go:3-17](), [core/http/routes/studio.go:61-80]()

## API Architecture and Routing Overview

The Swagger specification describes the API at the root base path. Route-feature mappings associate HTTP methods and route patterns with required features; Studio routes are registered through Echo, and when the Studio service is unavailable, its chat, workspace, and agent paths return a `chats_off` error. [swagger/swagger.json:6-21]() [core/http/auth/features.go:3-17]() [core/http/routes/studio.go:61-80]()

**API surfaces and code entry points**

```mermaid
graph TD
    API["LocalAI REST API"] --> OpenAI["OpenAI-compatible API"]
    API --> Management["Model and backend management"]
    API --> Specialized["Specialized endpoints"]
    API --> Alternate["Anthropic and Open Responses APIs"]
    API --> Realtime["OpenAI Realtime API"]
    API --> StudioAddons["Studio and add-on APIs"]

    OpenAI --> InferenceRoute["/v1/chat/completions"]
    Management --> GalleryResponse["GalleryResponse"]
    Specialized --> AgentRoutes["/api/agent/tasks and /api/agent/jobs"]
    Alternate --> SwaggerPaths["swagger paths"]
    Realtime --> RealtimeRoute["/v1/realtime"]
    StudioAddons --> StudioRoutes["RegisterStudioRoutes"]
    StudioRoutes --> ChatsRoute["/api/chats"]
    StudioAddons --> AddonsRoute["/api/addons/apps"]
```

The diagram groups the API surfaces documented by this page. Concrete examples visible in the supplied sources include the `GalleryResponse` schema, the registered `/api/agent` task and job routes, the `/api/chats` route base, and the `/api/addons/apps` Swagger path. [core/schema/localai.go:43-51]() [core/http/routes/studio.go:61-80]() [core/http/routes/studio.go:117-131]() [swagger/swagger.json:120-155]()

Sources: [swagger/swagger.json:6-21](), [swagger/swagger.json:120-155](), [core/http/auth/features.go:3-17](), [core/http/routes/studio.go:61-80](), [core/http/routes/studio.go:117-131](), [core/schema/localai.go:43-51]()

## Bridging Natural Language Inputs to Code Entities

The diagrams below connect request concepts to named API and code entities visible in the supplied sources. They are high-level maps; consult the child pages for detailed request handling and endpoint behavior. [core/http/endpoints/openai/transcription.go:25-35]() [core/http/endpoints/localai/tts.go:22-32]()

### Diagram 1: Audio Transcription Request to Code Entities

```mermaid
graph TD
    UserAudio["User audio upload"] --> TranscriptRoute["POST /v1/audio/transcriptions"]
    TranscriptRoute --> TranscriptEndpoint["TranscriptEndpoint"]
    TranscriptEndpoint --> OpenAIRequest["schema.OpenAIRequest"]
    TranscriptEndpoint --> TranscriptionRequest["backend.TranscriptionRequest"]
    TranscriptionRequest --> ModelTranscription["backend.ModelTranscriptionWithOptions"]
    ModelTranscription --> TranscriptResponse["Transcription response"]
```

`TranscriptEndpoint` documents the transcription route and accepts multipart form data, including a `file` upload. Its handler builds a `backend.TranscriptionRequest` and calls `backend.ModelTranscriptionWithOptions` for non-streaming transcription. [core/http/endpoints/openai/transcription.go:25-35]() [core/http/endpoints/openai/transcription.go:71-85]() [core/http/endpoints/openai/transcription.go:166-180]()

Sources: [core/http/endpoints/openai/transcription.go:25-35](), [core/http/endpoints/openai/transcription.go:71-85](), [core/http/endpoints/openai/transcription.go:166-180]()

### Diagram 2: Text-to-Speech Request to Code Entities

```mermaid
graph TD
    UserText["Text input"] --> SpeechRoute["POST /v1/audio/speech"]
    SpeechRoute --> TTSEndpoint["TTSEndpoint"]
    TTSEndpoint --> TTSRequest["schema.TTSRequest"]
    TTSEndpoint --> VoiceProfileStore["voiceprofile.Store"]
    TTSEndpoint --> ModelTTS["backend.ModelTTS"]
    TTSEndpoint --> ModelTTSStream["backend.ModelTTSStream"]
    ModelTTS --> AudioResponse["Audio attachment"]
    ModelTTSStream --> AudioResponse
```

`TTSEndpoint` documents both `/v1/audio/speech` and `/tts`. Its handler accepts a `schema.TTSRequest`; it calls `backend.ModelTTS` for non-streaming generation and `backend.ModelTTSStream` when streaming is requested. The endpoint also receives a voice-profile store. [core/http/endpoints/localai/tts.go:22-32]() [core/http/endpoints/localai/tts.go:32-42]() [core/http/endpoints/localai/tts.go:108-156]()

Sources: [core/http/endpoints/localai/tts.go:22-32](), [core/http/endpoints/localai/tts.go:32-42](), [core/http/endpoints/localai/tts.go:108-156]()

## API Surfaces and Child Pages

Each API family has a dedicated child page for endpoint-level details. [swagger/swagger.json:21-21]() [core/http/routes/studio.go:61-80]()

### [OpenAI-Compatible Endpoints](#5.1)

Covers chat completions, completions, embeddings, image generation, audio transcription, and TTS. The supplied sources document the transcription route and the speech-generation routes. For details, see [OpenAI-Compatible Endpoints](#5.1). [core/http/endpoints/openai/transcription.go:25-35]() [core/http/endpoints/localai/tts.go:22-32]()

### [Model and Backend Management](#5.2)

Covers gallery browsing, installation, deletion, and job-status tracking. The supplied schema includes `GalleryResponse`, with a job identifier, status URL, and optional size and VRAM estimates. For details, see [Model and Backend Management](#5.2). [core/schema/localai.go:43-51]()

### [Specialized Endpoints](#5.3)

Covers agent tasks and jobs, vector stores, reranking, detection, 3D generation, system information, and P2P endpoints. The supplied route registration shows task and job operations under `/api/agent`; the Swagger specification also documents 3D generation. For details, see [Specialized Endpoints](#5.3). [core/http/routes/studio.go:117-131]() [swagger/swagger.json:49-74]()

### [Anthropic and Open Responses APIs](#5.4)

Covers Anthropic Messages compatibility and the Open Responses API, including durable background execution, store/sync, and WebSocket streaming. For details, see [Anthropic and Open Responses APIs](#5.4).

Sources: [swagger/swagger.json:6-21]()

### [OpenAI Realtime API](#5.5)

Covers the realtime voice API, including WebRTC/WebSocket transport, session management, event types, voice-profile integration, and state-machine verification. For details, see [OpenAI Realtime API](#5.5).

Sources: [swagger/swagger.json:6-21]()

### [Studio and Add-on APIs](#5.6)

Covers `/api/chats`, `/api/chats/connectors`, and `/api/addons/*`, along with Swagger generation, route feature gating, and the API instructions registry. The supplied sources show `RegisterStudioRoutes`, the `/api/chats` route base, the feature registry, and an add-on API path in the Swagger document. For details, see [Studio and Add-on APIs](#5.6). [core/http/routes/studio.go:61-80]() [core/http/auth/features.go:3-17]() [core/http/endpoints/localai/api_instructions.go:16-30]() [swagger/swagger.json:120-155]()

Sources: [core/http/routes/studio.go:61-80](), [core/http/auth/features.go:3-17](), [core/http/endpoints/localai/api_instructions.go:16-30](), [swagger/swagger.json:120-155]()

---

