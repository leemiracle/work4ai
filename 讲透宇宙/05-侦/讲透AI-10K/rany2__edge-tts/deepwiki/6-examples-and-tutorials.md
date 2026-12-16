<!-- source: DeepWiki mcp.deepwiki.com · repo rany2/edge-tts · page 6 Examples and Tutorials · fetched 2026-11-19 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [examples/async_audio_streaming_with_predefined_voice_and_subtitles.py](examples/async_audio_streaming_with_predefined_voice_and_subtitles.py)
- [examples/sync_audio_gen_with_predefined_voice.py](examples/sync_audio_gen_with_predefined_voice.py)
- [examples/sync_audio_streaming_with_predefined_voice_subtitles.py](examples/sync_audio_streaming_with_predefined_voice_subtitles.py)

</details>



This page provides practical examples and tutorials for using the `edge-tts` package. It covers both asynchronous and synchronous workflows, streaming, subtitle generation, and integration patterns.

## Python API Examples

### Basic Synchronous Audio Generation
While `edge-tts` is built on `asyncio`, it provides synchronous wrapper methods for simpler scripts that do not require an event loop. The `save_sync` method handles the connection and file writing internally.

```python
import edge_tts

TEXT = "Hello World!"
VOICE = "en-GB-SoniaNeural"
OUTPUT_FILE = "test.mp3"

def main() -> None:
    # Initialize the Communicate object
    communicate = edge_tts.Communicate(TEXT, VOICE)
    # Use the synchronous save method
    communicate.save_sync(OUTPUT_FILE)

if __name__ == "__main__":
    main()
```

Sources: [examples/sync_audio_gen_with_predefined_voice.py:1-20]()

### Streaming with Subtitles (Async)
Streaming allows processing audio data as it arrives from the Microsoft Edge TTS service. This is useful for reducing perceived latency or feeding data into other processes (like `SubMaker` for SRT generation).

```python
import asyncio
import edge_tts

async def amain() -> None:
    communicate = edge_tts.Communicate("Hello World!", "en-GB-SoniaNeural")
    submaker = edge_tts.SubMaker()
    
    with open("test.mp3", "wb") as file:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                file.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)

    with open("test.srt", "w", encoding="utf-8") as file:
        file.write(submaker.get_srt())
```

#### Data Flow: Async Streaming
The diagram below shows how `Communicate.stream()` yields different chunk types to be handled by the application logic.

```mermaid
graph TD
    subgraph "Application Loop"
        "StreamIter[communicate.stream()]" --> "Chunk[dict]"
        "Chunk[dict]" --> "TypeCheck{chunk['type']}"
        "TypeCheck{chunk['type']}" -- "audio" --> "WriteFile[file.write]"
        "TypeCheck{chunk['type']}" -- "WordBoundary" --> "FeedSub[submaker.feed]"
        "TypeCheck{chunk['type']}" -- "SentenceBoundary" --> "FeedSub[submaker.feed]"
    end

    subgraph "Internal Entities"
        "Communicate[edge_tts.Communicate]"
        "SubMaker[edge_tts.SubMaker]"
    end

    "Communicate[edge_tts.Communicate]" -. "yields" .-> "StreamIter[communicate.stream()]"
    "FeedSub[submaker.feed]" --> "SubMaker[edge_tts.SubMaker]"
```

Sources: [examples/async_audio_streaming_with_predefined_voice_and_subtitles.py:1-33]()

### Streaming with Subtitles (Sync)
For environments where `asyncio` is not preferred, `stream_sync()` provides a generator-based interface to the same underlying WebSocket stream.

```python
import edge_tts

def main() -> None:
    communicate = edge_tts.Communicate("Hello World!", "en-GB-SoniaNeural")
    submaker = edge_tts.SubMaker()
    
    with open("test.mp3", "wb") as file:
        for chunk in communicate.stream_sync():
            if chunk["type"] == "audio":
                file.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)

    with open("test.srt", "w", encoding="utf-8") as file:
        file.write(submaker.get_srt())
```

Sources: [examples/sync_audio_streaming_with_predefined_voice_subtitles.py:1-32]()

## Advanced Tutorials

### SRT-to-MP3 Workflow
A common requirement is converting existing subtitle files into spoken audio while maintaining timing. By using the `SubMaker` and `Communicate` classes, users can align generated audio with specific timestamps.

1.  **Parse SRT**: Extract text and timing from an SRT file.
2.  **Generate TTS**: Pass the text to `Communicate`.
3.  **Align**: Use `WordBoundary` metadata from the stream to verify alignment or adjust offsets.

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant CM as "edge_tts.Communicate"
    participant SM as "edge_tts.SubMaker"
    participant WSS as "Microsoft WebSocket"

    User->>CM: "init(text, voice)"
    User->>CM: "stream()"
    activate CM
    CM->>WSS: "Send SSML"
    WSS-->>CM: "Binary Audio Data"
    CM->>User: "yield {'type': 'audio', ...}"
    WSS-->>CM: "Metadata (WordBoundary)"
    CM->>User: "yield {'type': 'WordBoundary', ...}"
    User->>SM: "feed(chunk)"
    deactivate CM
    User->>SM: "get_srt()"
    SM-->>User: "Formatted SRT String"
```

Sources: [examples/async_audio_streaming_with_predefined_voice_and_subtitles.py:16-28](), [examples/sync_audio_streaming_with_predefined_voice_subtitles.py:17-27]()

### Dynamic Voice Selection
To build a robust application, you should not hardcode voice names. Instead, use `VoicesManager` to filter voices based on the user's locale or gender requirements.

```python
import asyncio
from edge_tts import VoicesManager, Communicate

async def main():
    voices = await VoicesManager.create()
    
    # Filter for a specific language and gender
    target_voice = voices.find(Gender="Female", Locale="en-AU")
    
    if target_voice:
        communicate = Communicate("G'day mate!", target_voice[0]["Name"])
        await communicate.save("australian_greeting.mp3")
```

Sources: [README.md:32-51]()

## Development and Testing
When writing examples or contributing to the codebase, ensure that your code adheres to the project's quality standards. The repository uses `mypy`, `pylint`, `isort`, and `black` to maintain consistency.

To run checks locally as defined in the CI workflow:
```bash
# Install dev dependencies
pip install .[dev]

# Run static analysis
mypy --pretty src examples
pylint examples src
isort --check-only --diff .
black --check --diff .
```

Sources: [.github/workflows/code-quality.yml:19-27]()

---

