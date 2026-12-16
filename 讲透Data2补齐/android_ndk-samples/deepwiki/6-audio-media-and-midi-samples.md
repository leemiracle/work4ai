<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · page 6 Audio, Media and MIDI Samples · fetched 2026-11-22 -->

# Audio, Media and MIDI Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio-echo/README.md](audio-echo/README.md)
- [bitmap-plasma/README.md](bitmap-plasma/README.md)
- [bitmap-plasma/screenshot.png](bitmap-plasma/screenshot.png)
- [endless-tunnel/README.md](endless-tunnel/README.md)
- [endless-tunnel/screenshot.png](endless-tunnel/screenshot.png)
- [gles3jni/README.md](gles3jni/README.md)
- [gles3jni/screenshot.png](gles3jni/screenshot.png)
- [hello-gl2/README.md](hello-gl2/README.md)
- [hello-gl2/screenshot.png](hello-gl2/screenshot.png)
- [hello-jni/README.md](hello-jni/README.md)
- [native-activity/README.md](native-activity/README.md)
- [native-audio/README.md](native-audio/README.md)
- [native-audio/screenshot.png](native-audio/screenshot.png)
- [native-codec/README.md](native-codec/README.md)
- [native-codec/screenshot.png](native-codec/screenshot.png)
- [native-media/README.md](native-media/README.md)
- [san-angeles/README.md](san-angeles/README.md)

</details>



This page provides an overview of the audio, video, and MIDI processing samples in the Android NDK samples repository. These samples demonstrate low-level media pipelines, including audio recording and playback via OpenSL ES, hardware-accelerated video decoding using `AMediaCodec`, and real-time musical instrument digital interface communication via `AMidi`. 

Note that legacy samples such as `hello-oboe` and `audio-echo` have been removed in favor of the standalone [Oboe](https://github.com/google/oboe) repository [audio-echo/README.md:3-6](), and `native-media` has been replaced by `native-codec` [native-media/README.md:1-5]().

```mermaid
flowchart TD
    subgraph "Audio, Media and MIDI Domain"
        Audio["Native Audio\n(OpenSL ES Engine)"]
        Codec["Native Codec\n(AMediaCodec / AMediaExtractor)"]
        Midi["Native MIDI\n(AMidi API / AppMidiManager)"]
    end
    
    subgraph "Child Pages"
        P61["Native Audio (#6.1)"]
        P62["Native Codec (#6.2)"]
        P63["Native MIDI (#6.3)"]
    end
    
    Audio --> P61
    Codec --> P62
    Midi --> P63
```
Sources: [native-audio/README.md:3-14](), [native-codec/README.md:1-4](), [audio-echo/README.md:3-6]()

---

## 6.1 Native Audio (OpenSL ES)

The `native-audio` sample demonstrates how to play and record audio streams from C/C++ using the OpenSL ES API coupled with a JNI bridge [native-audio/README.md:3-5](). It initializes standard audio engines, output mixes, buffer queues, and audio recorders without utilizing the fast audio path.

Developers should note that OpenSL ES is deprecated starting from Android 11 [native-audio/README.md:11-14](); new development should target the [Oboe](https://github.com/google/oboe) library [audio-echo/README.md:3-6](). For deep technical walkthroughs on the JNI surface, OpenSL ES lifecycle management, and migration guidance, see [Native Audio (OpenSL ES)](#6.1).

Sources: [native-audio/README.md:3-14](), [audio-echo/README.md:3-6]()

---

## 6.2 Native Codec

The `native-codec` sample illustrates how to decode compressed video streams (such as `testfile.mp4` stored in assets) directly to an `ANativeWindow` surface using native NDK media APIs [native-codec/README.md:1-12](). 

It uses `AMediaExtractor` to parse container formats and `AMediaCodec` to manage hardware-accelerated decoding loops entirely within native code, bridging container demuxing to graphic display surfaces. For full configuration details and implementation steps, see [Native Codec](#6.2).

Sources: [native-codec/README.md:1-12]()

---

## 6.3 Native MIDI

The `native-midi` sample demonstrates integration with the `AMidi` NDK library, allowing C/C++ applications to send and receive MIDI data with minimal overhead. 

The sample utilizes a companion Java manager (`AppMidiManager`) for device discovery and permissions, handing off raw MIDI streams to native callback handlers for playback or loopback echoing. For complete details on device enumeration, buffer transport, and callback setups, see [Native MIDI](#6.3).

Sources: [native-midi/README.md:1-5]()

---

