<!-- source: DeepWiki mcp.deepwiki.com · repo cheaper-inference/OmniRoute · page 4 Multimodal, Compression & Guardrails · fetched 2026-11-19 -->

# Multimodal, Compression & Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19002-hf-audio-router-host.md](changelog.d/fixes/19002-hf-audio-router-host.md)
- [docs/security/GUARDRAILS.md](docs/security/GUARDRAILS.md)
- [open-sse/config/audioRegistry.ts](open-sse/config/audioRegistry.ts)
- [open-sse/config/imageRegistry.ts](open-sse/config/imageRegistry.ts)
- [open-sse/config/musicRegistry.ts](open-sse/config/musicRegistry.ts)
- [open-sse/config/providers/registry/agnes/index.ts](open-sse/config/providers/registry/agnes/index.ts)
- [open-sse/config/providers/registry/kie/imageModels.ts](open-sse/config/providers/registry/kie/imageModels.ts)
- [open-sse/config/registryUtils.ts](open-sse/config/registryUtils.ts)
- [open-sse/config/videoRegistry.ts](open-sse/config/videoRegistry.ts)
- [open-sse/handlers/audioSpeech.ts](open-sse/handlers/audioSpeech.ts)
- [open-sse/handlers/audioTranscription.ts](open-sse/handlers/audioTranscription.ts)
- [open-sse/handlers/imageGeneration.ts](open-sse/handlers/imageGeneration.ts)
- [open-sse/handlers/musicGeneration.ts](open-sse/handlers/musicGeneration.ts)
- [open-sse/handlers/openrouterTranscription.ts](open-sse/handlers/openrouterTranscription.ts)
- [open-sse/handlers/videoGeneration.ts](open-sse/handlers/videoGeneration.ts)
- [open-sse/handlers/videoGeneration/job.ts](open-sse/handlers/videoGeneration/job.ts)
- [open-sse/handlers/videoGeneration/pollRetry.ts](open-sse/handlers/videoGeneration/pollRetry.ts)
- [open-sse/utils/transcriptionRemoteAudio.ts](open-sse/utils/transcriptionRemoteAudio.ts)
- [scripts/perf/video-bridge-bench.ts](scripts/perf/video-bridge-bench.ts)
- [src/app/api/modality-bridge/video/extract/route.ts](src/app/api/modality-bridge/video/extract/route.ts)
- [src/lib/guardrails/modalityBridge/bridgeCache.ts](src/lib/guardrails/modalityBridge/bridgeCache.ts)
- [src/lib/guardrails/modalityBridge/bridgeStats.ts](src/lib/guardrails/modalityBridge/bridgeStats.ts)
- [src/lib/guardrails/videoAudioFusion.ts](src/lib/guardrails/videoAudioFusion.ts)
- [src/lib/guardrails/videoBridge.ts](src/lib/guardrails/videoBridge.ts)
- [src/lib/guardrails/videoBridgeBrokerClient.ts](src/lib/guardrails/videoBridgeBrokerClient.ts)
- [src/lib/guardrails/videoBridgeHelpers.ts](src/lib/guardrails/videoBridgeHelpers.ts)
- [src/lib/guardrails/videoBridgeResultCache.ts](src/lib/guardrails/videoBridgeResultCache.ts)
- [src/lib/guardrails/videoBridgeRuntime.ts](src/lib/guardrails/videoBridgeRuntime.ts)
- [src/shared/constants/modalityBridgeDefaults.ts](src/shared/constants/modalityBridgeDefaults.ts)
- [tests/fixtures/videoBridgeDedupFixtures.ts](tests/fixtures/videoBridgeDedupFixtures.ts)
- [tests/unit/agnes-intl-max-effort.test.ts](tests/unit/agnes-intl-max-effort.test.ts)
- [tests/unit/agnes-provider.test.ts](tests/unit/agnes-provider.test.ts)
- [tests/unit/audio-speech-handler.test.ts](tests/unit/audio-speech-handler.test.ts)
- [tests/unit/audio-transcription-handler.test.ts](tests/unit/audio-transcription-handler.test.ts)
- [tests/unit/audio-transcription-openrouter.test.ts](tests/unit/audio-transcription-openrouter.test.ts)
- [tests/unit/audio-transcription-opus-filename.test.ts](tests/unit/audio-transcription-opus-filename.test.ts)
- [tests/unit/audio-transcription-url.test.ts](tests/unit/audio-transcription-url.test.ts)
- [tests/unit/guardrails/videoAudioFusion.test.ts](tests/unit/guardrails/videoAudioFusion.test.ts)
- [tests/unit/guardrails/videoBridge.test.ts](tests/unit/guardrails/videoBridge.test.ts)
- [tests/unit/guardrails/videoBridgeDedup.test.ts](tests/unit/guardrails/videoBridgeDedup.test.ts)
- [tests/unit/guardrails/videoBridgeHelpers.test.ts](tests/unit/guardrails/videoBridgeHelpers.test.ts)
- [tests/unit/guardrails/videoBridgeResultCache.test.ts](tests/unit/guardrails/videoBridgeResultCache.test.ts)
- [tests/unit/guardrails/videoBridgeSampler.test.ts](tests/unit/guardrails/videoBridgeSampler.test.ts)
- [tests/unit/guardrails/videoBridgeTranscriptCacheIdentity.test.ts](tests/unit/guardrails/videoBridgeTranscriptCacheIdentity.test.ts)
- [tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts](tests/unit/guardrails/videoBridgeTranscriptProvenance.test.ts)
- [tests/unit/huggingface-audio-router-host.test.ts](tests/unit/huggingface-audio-router-host.test.ts)
- [tests/unit/kie-image-catalog-contract-14335.test.ts](tests/unit/kie-image-catalog-contract-14335.test.ts)
- [tests/unit/kie-market-upstream-id-11296-probe.test.ts](tests/unit/kie-market-upstream-id-11296-probe.test.ts)
- [tests/unit/kie-market-upstream-model-id-11225.test.ts](tests/unit/kie-market-upstream-model-id-11225.test.ts)
- [tests/unit/minimax-image-provider-2482.test.ts](tests/unit/minimax-image-provider-2482.test.ts)
- [tests/unit/minimax-media-servicekinds.test.ts](tests/unit/minimax-media-servicekinds.test.ts)
- [tests/unit/modality-bridge-cache.test.ts](tests/unit/modality-bridge-cache.test.ts)
- [tests/unit/registry-utils.test.ts](tests/unit/registry-utils.test.ts)
- [tests/unit/video-bridge-broker.test.ts](tests/unit/video-bridge-broker.test.ts)
- [tests/unit/video-bridge-settings.test.ts](tests/unit/video-bridge-settings.test.ts)
- [tests/unit/video-custom-provider-route.test.ts](tests/unit/video-custom-provider-route.test.ts)
- [tests/unit/video-job-poll-429-15536.test.ts](tests/unit/video-job-poll-429-15536.test.ts)

</details>



## Purpose and scope

This page outlines OmniRoute’s non-chat media endpoints, context compression, and modality bridges. It is a parent-page overview; implementation details are covered in [Media Generation & Embeddings](#4.1), [Context Compression](#4.2), and [Vision & Video Modality Bridges](#4.3).

Sources: [open-sse/handlers/imageGeneration.ts:3-17](), [open-sse/handlers/audioTranscription.ts:7-18](), [open-sse/handlers/videoGeneration.ts:1-8](), [docs/security/GUARDRAILS.md:14-27]()

## Media Generation & Embeddings

OmniRoute exposes handlers for image, audio, video, and music generation, plus audio transcription and speech synthesis. Provider registries map provider and model identifiers to modality-specific configurations; handlers dispatch requests according to those configurations. For example, image requests use `parseImageModel` and `getImageProvider`, while transcription uses the audio provider registry. [open-sse/handlers/imageGeneration.ts:15-17](), [open-sse/config/imageRegistry.ts:96-114](), [open-sse/handlers/audioTranscription.ts:7-25](), [open-sse/config/audioRegistry.ts:1-8]()

Embeddings, reranking, and web search are also in this child page’s scope. For the modality handlers, registries, and service details, see [Media Generation & Embeddings](#4.1).

Sources: [open-sse/handlers/imageGeneration.ts:3-17](), [open-sse/config/imageRegistry.ts:96-114](), [open-sse/handlers/audioTranscription.ts:7-25](), [open-sse/config/audioRegistry.ts:1-8](), [open-sse/handlers/audioSpeech.ts:4-21](), [open-sse/handlers/videoGeneration.ts:1-15](), [open-sse/handlers/musicGeneration.ts:1-19]()

### Modality handlers at a glance

| Natural-language task | Code entry point | Registry or dispatch |
|---|---|---|
| Generate images | `handleImageGeneration` in `open-sse/handlers/imageGeneration.ts` | `parseImageModel`, `getImageProvider` in `open-sse/config/imageRegistry.ts` |
| Transcribe audio | `open-sse/handlers/audioTranscription.ts` | `getTranscriptionProvider`, `parseTranscriptionModel` in `open-sse/config/audioRegistry.ts` |
| Synthesize speech | `open-sse/handlers/audioSpeech.ts` | `getSpeechProvider`, `parseSpeechModel` in `open-sse/config/audioRegistry.ts` |
| Generate video | `open-sse/handlers/videoGeneration.ts` | `getVideoProvider`, `parseVideoModel` in `open-sse/config/videoRegistry.ts` |
| Generate music | `handleMusicGeneration` in `open-sse/handlers/musicGeneration.ts` | `getMusicProvider`, `parseMusicModel` in `open-sse/config/musicRegistry.ts` |

Sources: [open-sse/handlers/imageGeneration.ts:15-17](), [open-sse/config/imageRegistry.ts:96-114](), [open-sse/handlers/audioTranscription.ts:21-25](), [open-sse/config/audioRegistry.ts:1-8](), [open-sse/handlers/audioSpeech.ts:21-25](), [open-sse/handlers/videoGeneration.ts:10-15](), [open-sse/config/videoRegistry.ts:1-6](), [open-sse/handlers/musicGeneration.ts:17-19]()

### Natural Language Space to Code Entity Space: Media

The diagram connects user-facing modality tasks to the code entities that route them. Registry and handler responsibilities vary by modality; the child page covers them in detail.

**Diagram: Media task routing to code entities**

```mermaid
flowchart LR
    Image["Generate images"] --> ImageHandler["imageGeneration.ts"]
    ImageHandler --> ImageParse["parseImageModel"]
    ImageParse --> ImageRegistry["imageRegistry.ts"]
    Audio["Transcribe audio"] --> TranscriptionHandler["audioTranscription.ts"]
    TranscriptionHandler --> AudioRegistry["audioRegistry.ts"]
    Video["Generate video"] --> VideoHandler["videoGeneration.ts"]
    VideoHandler --> VideoRegistry["videoRegistry.ts"]
    Music["Generate music"] --> MusicHandler["musicGeneration.ts"]
    MusicHandler --> MusicRegistry["musicRegistry.ts"]
```

Sources: [open-sse/handlers/imageGeneration.ts:15-17](), [open-sse/config/imageRegistry.ts:96-114](), [open-sse/handlers/audioTranscription.ts:21-25](), [open-sse/config/audioRegistry.ts:1-8](), [open-sse/handlers/videoGeneration.ts:10-15](), [open-sse/config/videoRegistry.ts:1-6](), [open-sse/handlers/musicGeneration.ts:17-19]()

For details, see [Media Generation & Embeddings](#4.1).

## Context Compression

Context compression is a separate concern from modality handling: it focuses on managing request context. The child page covers the compression engines, strategy selection, preservation rules, worker protocol, settings UI, and analytics. For details, see [Context Compression](#4.2).

Sources: [docs/security/GUARDRAILS.md:14-17]()

## Vision & Video Modality Bridges

Guardrails provide hooks at the boundary between OmniRoute and upstream providers to inspect, transform, annotate, or reject request and response payloads. The documented guardrail system is fail-open when a guardrail throws, except when the caller’s request has been aborted; blocking is an explicit decision. [docs/security/GUARDRAILS.md:14-27]()

The vision and video bridges address modality mismatches in chat requests. The vision bridge can reroute image-bearing requests or replace image parts with descriptions for a target that cannot handle vision. The video bridge processes video parts and can use vision and audio-related analysis paths. These bridges have distinct processing and guardrail behavior; see [Vision & Video Modality Bridges](#4.3) for details. [docs/security/GUARDRAILS.md:45-59](), [src/lib/guardrails/videoBridge.ts:12-35]()

Sources: [docs/security/GUARDRAILS.md:14-27](), [docs/security/GUARDRAILS.md:45-59](), [src/lib/guardrails/videoBridge.ts:12-35]()

### Natural Language Space to Code Entity Space: Modality bridges

This diagram maps bridge behavior to named guardrail and helper entities. The bridges use shared media-detection and model-capability concepts, while the video bridge has additional processing helpers. [docs/security/GUARDRAILS.md:54-75](), [src/lib/guardrails/videoBridge.ts:12-35](), [src/lib/guardrails/videoBridgeHelpers.ts:1-23]()

**Diagram: Bridge decisions and implementation entities**

```mermaid
flowchart LR
    ImageInput["Image-bearing request"] --> VisionBridge["vision-bridge"]
    VisionBridge --> VisionDecision["Vision capability and bridge mode"]
    VisionDecision --> VisionReroute["Reroute to vision-capable model"]
    VisionDecision --> VisionDescribe["Describe images and replace parts"]
    VideoInput["Video-bearing request"] --> VideoBridge["video-bridge"]
    VideoBridge --> VideoExtract["extractVideoParts"]
    VideoExtract --> VideoPipeline["processVideoPart"]
    VideoPipeline --> VideoHelpers["videoBridgeHelpers.ts"]
```

Sources: [docs/security/GUARDRAILS.md:54-75](), [src/lib/guardrails/videoBridge.ts:12-35](), [src/lib/guardrails/videoBridgeHelpers.ts:1-23]()

For details, see [Vision & Video Modality Bridges](#4.3).

### Bridge boundaries

The documented vision bridge extracts supported image shapes and applies its mode selection to decide whether to reroute or describe. The video bridge extracts supported video shapes from request content and delegates processing through its pipeline and helper modules. These transformations take place in the guardrail layer before an upstream call; the child page covers cache, statistics, redaction, and quota bounds. [docs/security/GUARDRAILS.md:62-95](), [src/lib/guardrails/videoBridgeHelpers.ts:123-145](), [src/lib/guardrails/videoBridge.ts:12-35]()

Sources: [docs/security/GUARDRAILS.md:62-95](), [src/lib/guardrails/videoBridgeHelpers.ts:123-145](), [src/lib/guardrails/videoBridge.ts:12-35]()

---

