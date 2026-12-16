<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 6 Multimodal Input Handling · fetched 2026-11-16 -->

# Multimodal Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/AudioCaptureService.swift](Agent/AudioCaptureService.swift)
- [Agent/Engine/ChatAttachments.swift](Agent/Engine/ChatAttachments.swift)

</details>



PhoneClaw supports multimodal interaction by allowing users to attach images and audio recordings to chat messages. These inputs are normalized into standard formats before being processed by the `AgentEngine` and passed to the underlying LLM backends (LiteRT or MLX).

## Audio Capture and Normalization

The audio pipeline handles recording from the device microphone, converting the stream into a normalized 16kHz PCM format, and wrapping it in a `ChatAudioAttachment` for the conversation history.

### AudioCaptureService
The `AudioCaptureService` manages the recording lifecycle using `AVAudioRecorder` [Agent/AudioCaptureService.swift:24-38](). It records high-quality audio in M4A (AAC) format at 44.1kHz to a temporary file [Agent/AudioCaptureService.swift:116-124]().

Upon completion, the service decodes the file into a `AudioCaptureSnapshot` containing raw PCM floats [Agent/AudioCaptureService.swift:168-171](). This snapshot is then used to construct the final attachment.

### ChatAudioAttachment
The `ChatAudioAttachment` struct serves as the persistent representation of audio in a `ChatMessage` [Agent/Engine/ChatAttachments.swift:90-95](). It performs two critical normalization steps:
1.  **WAV Construction**: Converts raw PCM floats into a standard 16-bit Mono WAV `Data` object [Agent/Engine/ChatAttachments.swift:167-204]().
2.  **Waveform Generation**: Generates a simplified amplitude array (36 buckets) for UI rendering [Agent/Engine/ChatAttachments.swift:139-165]().

### Audio Data Flow
The following diagram illustrates the transition from hardware recording to the `ChatAudioAttachment` used by the agent.

**Diagram: Audio Input Code Entity Mapping**
```mermaid
graph TD
    subgraph "Hardware/AVFoundation"
        A["AVAudioRecorder"] -- "records to .m4a" --> B["Temporary File"]
    end

    subgraph "Processing (AudioCaptureService.swift)"
        B -- "decodeAudioFile()" --> C["AudioCaptureSnapshot"]
        C -- "PCM [Float]" --> D["AudioInput.from()"]
    end

    subgraph "Entity Space (ChatAttachments.swift)"
        D -- "makeWAVData()" --> E["ChatAudioAttachment.wavData"]
        D -- "makeWaveform()" --> F["ChatAudioAttachment.waveform"]
    end

    E --> G["ChatMessage.audio"]
    F --> G
```
**Sources:** [Agent/AudioCaptureService.swift:103-128](), [Agent/AudioCaptureService.swift:168-180](), [Agent/Engine/ChatAttachments.swift:111-129]()

---

## Image Processing Pipeline

Images are processed to ensure they fit within memory constraints while maintaining enough detail for VLM (Vision-Language Model) reasoning.

### ChatImageAttachment
When an image is provided to the `AgentEngine`, it is encapsulated in a `ChatImageAttachment` [Agent/Engine/ChatAttachments.swift:7-11](). The pipeline enforces the following constraints:
*   **Maximum Dimension**: Images are resized so their longest side does not exceed 1024px [Agent/Engine/ChatAttachments.swift:10]().
*   **Compression**: Images are compressed as JPEGs with a quality factor of 0.78 [Agent/Engine/ChatAttachments.swift:11]().
*   **Cross-Platform Compatibility**: Uses `PlatformImage` typealias to handle `UIImage` on iOS and `CIImage` in macOS CLI environments [Agent/AgentEngine.swift:8-12]().

### Image Normalization Logic
The function `preparedImage(_:maxDimension:)` uses `UIGraphicsImageRenderer` to perform aspect-fit scaling [Agent/Engine/ChatAttachments.swift:40-60](). This ensures that the LLM receives a consistent input size regardless of the original photo resolution.

**Diagram: Image Normalization Pipeline**
```mermaid
graph LR
    subgraph "Input Space"
        Input["PlatformImage (UIImage/CIImage)"]
    end

    subgraph "Transformation (ChatImageAttachment.preparedImage)"
        Scale["Calculate Scale (max 1024px)"]
        Render["UIGraphicsImageRenderer"]
    end

    subgraph "Storage Space"
        JPEG["JPEG Data (0.78 quality)"]
        Attachment["ChatImageAttachment"]
    end

    Input --> Scale
    Scale --> Render
    Render --> JPEG
    JPEG --> Attachment
```
**Sources:** [Agent/Engine/ChatAttachments.swift:21-37](), [Agent/Engine/ChatAttachments.swift:40-60]()

---

## Multimodal Attachment Integration

Attachments are linked to `ChatMessage` objects, allowing the `AgentEngine` to build multimodal prompts.

### Data Flow to LLM
When `AgentEngine.processInput` is called, it takes `images` and `audio` as optional parameters [Agent/AgentEngine.swift:6-7](). These are converted into `ChatImageAttachment` and `ChatAudioAttachment` and stored in the `ChatMessage` [Agent/Engine/ChatAttachments.swift:7-95]().

### Image Follow-up Re-grounding
A specific feature, `ENABLE_IMAGE_FOLLOWUP_REGROUNDING`, allows the agent to maintain context of previously sent images during a conversation [Agent/AgentEngine.swift:62-87](). This mechanism ensures that if a user asks "What's in this photo?" followed by "What color is it?", the agent can re-reference the image data from the previous turn's `ChatImageAttachment` to provide an accurate answer.

### Summary of Multimodal Entities

| Entity | Primary File | Responsibility | Format |
| :--- | :--- | :--- | :--- |
| `AudioCaptureService` | `AudioCaptureService.swift` | Hardware interaction & recording | M4A (AAC) |
| `ChatAudioAttachment` | `ChatAttachments.swift` | Normalization & waveform generation | WAV (16kHz PCM) |
| `ChatImageAttachment` | `ChatAttachments.swift` | Resizing & compression | JPEG (1024px) |
| `AudioCaptureSnapshot`| `AudioCaptureService.swift` | Intermediate decoded audio state | `[Float]` PCM |

**Sources:** [Agent/AgentEngine.swift:82-88](), [Agent/AudioCaptureService.swift:5-11](), [Agent/Engine/ChatAttachments.swift:7-11](), [Agent/Engine/ChatAttachments.swift:90-95]()

---

