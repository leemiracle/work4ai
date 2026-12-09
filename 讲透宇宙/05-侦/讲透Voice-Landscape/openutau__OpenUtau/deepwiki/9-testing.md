<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 9 Testing · fetched 2026-12-09 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/OpenUtau.Core.csproj](OpenUtau.Core/OpenUtau.Core.csproj)
- [OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj](OpenUtau.Plugin.Builtin/OpenUtau.Plugin.Builtin.csproj)
- [OpenUtau.Test/App/AppTest.cs](OpenUtau.Test/App/AppTest.cs)
- [OpenUtau.Test/Classic/VoicebankLoaderTest.cs](OpenUtau.Test/Classic/VoicebankLoaderTest.cs)
- [OpenUtau.Test/Core/USTx/UstxYamlTest.cs](OpenUtau.Test/Core/USTx/UstxYamlTest.cs)
- [OpenUtau.Test/OpenUtau.Test.csproj](OpenUtau.Test/OpenUtau.Test.csproj)
- [OpenUtau.Test/Plugins/PhonemizerTestBase.cs](OpenUtau.Test/Plugins/PhonemizerTestBase.cs)
- [OpenUtau/OpenUtau.csproj](OpenUtau/OpenUtau.csproj)

</details>



The OpenUtau test suite is designed to ensure the stability of the core engine, the accuracy of various language phonemizers, and the integrity of data serialization. The primary testing logic resides in the `OpenUtau.Test` project, which utilizes **xUnit** as the testing framework.

## Test Suite Structure

The testing infrastructure is divided into unit tests for core logic and specialized integration tests for phonemizer plugins.

| Project Area | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Phonemizer Tests** | Validates lyric-to-phoneme conversion across different languages and recording styles. | `OpenUtau.Test/Plugins/` |
| **Core Logic** | Tests for `TimeAxis`, `USTx` serialization, and G2P (Grapheme-to-Phoneme) logic. | `OpenUtau.Test/Core/` |
| **UI/App Tests** | Headless testing of application-level concerns. | `OpenUtau.Test/App/` |
| **Test Fixtures** | Mock voicebanks and USTx files used for consistent test results. | `OpenUtau.Test/Files/`, `OpenUtau.Test/Usts/` |

Sources: [OpenUtau.Test/OpenUtau.Test.csproj:30-39]()

## Running Tests

Tests can be executed via the .NET CLI or within an IDE (like Visual Studio or JetBrains Rider). Because OpenUtau is a cross-platform project, tests are configured to run on Windows, macOS, and Linux.

```bash
# Run all tests from the solution root
dotnet test OpenUtau.sln
```

The test project includes dependencies for `Avalonia.Headless.XUnit` to allow testing of UI-related components without requiring a physical display.

Sources: [OpenUtau.Test/OpenUtau.Test.csproj:1-28]()

## Phonemizer Testing Framework

A significant portion of the test suite is dedicated to validating phonemizers. This is handled by the `PhonemizerTestBase` class, which provides a standardized way to mock a singer and verify that a sequence of lyrics results in the expected phonetic aliases.

### Phonemizer Test Workflow

The diagram below illustrates how `PhonemizerTestBase` bridges the gap between raw test data and the `Phonemizer` API.

**Phonemizer Test Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Test Definition)"
        A["InlineData (Lyrics, Tones, Colors)"] --> B["RunPhonemizeTest()"]
    end

    subgraph "Code Entity Space (OpenUtau.Core & Plugins)"
        B --> C["VoicebankLoader.LoadVoicebank()"]
        C --> D["ClassicSinger"]
        D --> E["phonemizer.SetSinger()"]
        E --> F["phonemizer.Process()"]
        F --> G["Phonemizer.Result"]
    end

    subgraph "Verification"
        G --> H["Assert.Equal(expectedAliases, resultAliases)"]
    end

    B["RunPhonemizeTest()"] --- OpenUtauTestPluginsPhonemizerTestBase_RunPhonemizeTest["OpenUtau.Test/Plugins/PhonemizerTestBase.cs:35-43"]
    C["VoicebankLoader.LoadVoicebank()"] --- OpenUtauTestPluginsPhonemizerTestBase_LoadVoicebank["OpenUtau.Test/Plugins/PhonemizerTestBase.cs:51-55"]
    C["VoicebankLoader.LoadVoicebank()"] --- OpenUtauCoreClassicVoicebankLoader_LoadVoicebank["OpenUtau.Core/Classic/VoicebankLoader.cs:1-10"]
    F["phonemizer.Process()"] --- OpenUtauPluginBuiltinENtoJAPhonemizer_Process["OpenUtau.Plugin.Builtin/ENtoJAPhonemizer.cs:10"]
```
Sources: [OpenUtau.Test/Plugins/PhonemizerTestBase.cs:35-96]()

## Data Integrity and Serialization

OpenUtau relies heavily on YAML for its native project format (`.ustx`). The `UstxYamlTest` ensures that the `UNote` and `UProject` models serialize and deserialize correctly, maintaining precision for pitch points, expressions, and vibrato settings.

**Serialization Mapping**
```mermaid
classDiagram
    class UNote {
        +int position
        +int duration
        +string lyric
        +List~PitchPoint~ pitch
    }
    class Yaml_DefaultSerializer {
        +Serialize(object)
    }
    class UstxYamlTest {
        +UNoteSerializationTest()
        +UNoteDeserializationTest()
    }

    UstxYamlTest --> UNote : creates
    UstxYamlTest --> Yaml_DefaultSerializer : invokes
    Yaml_DefaultSerializer ..> UNote : processes
```
Sources: [OpenUtau.Test/Core/USTx/UstxYamlTest.cs:5-25](), [OpenUtau.Test/Core/USTx/UstxYamlTest.cs:28-49]()

## Further Reading

For detailed information on specific test implementations, refer to the child page:

*   **[Unit & Integration Tests](#9.1)**: Deep dive into per-language phonemizer tests (Arpasing, CVVC, VCV), `VoicebankLoader` validation, `TimeAxis` tick calculations, and `G2p` dictionary testing.

---

