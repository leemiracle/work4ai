<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/LeapSDK-Examples · page 8 Testing · fetched 2026-11-26 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android-leap-chat-test.yml](.github/workflows/android-leap-chat-test.yml)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt)
- [Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt](Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt)
- [Android/LeapChat/app/src/main/res/values/strings.xml](Android/LeapChat/app/src/main/res/values/strings.xml)

</details>



This page provides a high-level overview of the testing strategy employed across the LeapSDK Examples repository. The project emphasizes a "no-mock" philosophy, favoring **Fakes** and **Test Doubles** to ensure tests remain maintainable and reflect real-world behavior. The testing suite covers business logic, state transitions in MVI/MVVM architectures, and utility functions for audio processing.

## Testing Philosophy

The repository follows a strict testing discipline to ensure the stability of AI-driven mobile applications:

*   **No-Mock Philosophy**: Instead of using mocking frameworks (like Mockito), the project uses hand-written **Fakes**. This avoids brittle tests that are over-coupled to internal implementation details [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:9-9]().
*   **Arrange-Act-Assert (AAA)**: Tests are structured to clearly define the initial state, the action being performed, and the expected outcome [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:11-25]().
*   **Framework Independence**: Core business logic is abstracted from platform APIs. For example, the `StringProvider` interface allows testing ViewModels without an Android `Context` [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt:10-19]().
*   **Robolectric for Android**: For tests that require Android framework classes (like `AndroidViewModel`), Robolectric is used to run tests on the JVM without needing a physical device.

### Test Entity Mapping

The following diagram illustrates how testing entities relate to the production code they exercise.

**Test-to-Production Relationship**
```mermaid
graph TD
    subgraph "Test Space"
        T1["AudioDemoViewModelRobolectricTest"]
        T2["AudioEncoderTest"]
        T3["FakeAudioRecording"]
        T4["TestStringProvider"]
        T5["FakeAudioPlayback"]
    end

    subgraph "Code Entity Space"
        C1["AudioDemoViewModel"]
        C2["AudioEncoder"]
        C3["AudioRecording"]
        C4["StringProvider"]
        C5["AudioPlayback"]
    end

    T1 -- "exercises" --> C1
    T2 -- "exercises" --> C2
    T3 -- "implements" --> C3
    T4 -- "implements" --> C4
    T5 -- "implements" --> C5
    C1 -- "depends on" --> C3
    C1 -- "depends on" --> C4
    C1 -- "depends on" --> C5
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt:9-10](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:9-10](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:27-32](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt:16-16]().

## Android Testing Strategy

Android testing is split between local unit tests and instrumented tests. The `LeapAudioDemo` and `YouTubeSummarizer` serve as primary references for testing complex state machines and asynchronous data pipelines.

*   **ViewModel Testing**: Verifies MVI/MVVM state transitions and side effects using Fakes like `FakeAudioPlayback` [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:13-25]().
*   **Audio Utilities**: `AudioEncoderTest` validates the low-level conversion of `FloatArray` samples to 16-bit PCM WAV headers, including RIFF chunk verification and clamping logic [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt:15-20](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt:124-146]().
*   **Test Doubles**: `FakeAudioRecording` and `FakeAudioPlayback` allow simulating microphone input and speaker output without hardware access [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:4-9](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:4-9]().
*   **Resource Mocking**: `TestStringProvider` allows unit tests to set specific string values for resource IDs without an Android `Context` [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt:16-27]().

For details, see [Android Testing](#8.1).

## iOS Testing Strategy

The iOS examples leverage XCTest for both unit and UI testing. The projects are configured using XcodeGen, which defines test targets in the `project.yml` file.

*   **Unit Tests**: Focused on the `@Observable` stores (e.g., `ChatStore`) to ensure the message pipeline correctly handles responses from the SDK.
*   **UI Tests**: Basic launch tests and view hierarchy verification using `LeapChatExampleUITests`.
*   **Environment**: Guidance is provided for running tests on simulators versus real devices, particularly for features requiring the Neural Engine.

For details, see [iOS Testing](#8.2).

## Continuous Integration

The repository includes GitHub Actions workflows that automatically run tests on every pull request to the `main` branch [ .github/workflows/android-leap-chat-test.yml:1-14]().

| Workflow | Platform | Command / Task | Description |
| :--- | :--- | :--- | :--- |
| `android-leap-chat-test.yml` | Android | `./gradlew :app:assembleAndroidTest` [ .github/workflows/android-leap-chat-test.yml:41-41]() | Builds E2E tests for LeapChat. |
| `android-leap-chat-test.yml` | Android | `gcloud firebase test android run` [ .github/workflows/android-leap-chat-test.yml:53-57]() | Runs instrumentation tests on Firebase Test Lab using a `MediumPhone.arm` device. |
| `android-leap-chat-test.yml` | Android | `./gradlew :app:test` [ .github/workflows/android-leap-chat-test.yml:73-73]() | Runs unit tests for the YouTubeSummarizer app. |

### Testing Architecture

**Audio Recording Test Flow**
```mermaid
sequenceDiagram
    participant T as AudioDemoViewModelTest
    participant VM as AudioDemoViewModel
    participant F as FakeAudioRecording
    
    T->>VM: onEvent(StartRecording)
    VM->>F: start()
    F-->>VM: true
    Note over VM: State updated to Recording
    T->>VM: onEvent(StopRecording)
    VM->>F: stop()
    F-->>VM: AudioCapture(samples, 16000)
    Note over VM: State updated to Idle, message added
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt:18-28](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:28-40]().

## Child Pages

*   [Android Testing](#8.1) — Detailed breakdown of Android unit tests, Robolectric setup, and audio fakes.
*   [iOS Testing](#8.2) — Detailed breakdown of iOS XCTest bundles and UI testing configurations.

---

