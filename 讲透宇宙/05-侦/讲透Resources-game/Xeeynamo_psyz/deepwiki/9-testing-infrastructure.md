<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 9 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.gitignore](.gitignore)
- [psyz/tests/CMakeLists.txt](psyz/tests/CMakeLists.txt)
- [psyz/tests/expected/alpha_blend.png](psyz/tests/expected/alpha_blend.png)
- [psyz/tests/expected/draw_gt4.png](psyz/tests/expected/draw_gt4.png)
- [psyz/tests/expected/draw_lines.png](psyz/tests/expected/draw_lines.png)
- [psyz/tests/expected/move_image.png](psyz/tests/expected/move_image.png)
- [psyz/tests/expected/move_image_overlap.png](psyz/tests/expected/move_image_overlap.png)
- [psyz/tests/test_main.cpp](psyz/tests/test_main.cpp)

</details>



The PSY-Z project utilizes a multi-platform testing suite designed to ensure parity between the emulated environment and original PlayStation hardware. The infrastructure leverages **GoogleTest** for desktop platforms and a custom compatibility runner for the **PSP**, combined with visual and audio regression testing.

### Testing Architecture Overview

The testing suite is structured to run the same source-code tests across different backends. On desktop (Linux, Windows, macOS), it compiles against the `gtest` framework. On the PSP, it uses a compatibility layer to map GoogleTest-style macros to a console-based reporter.

#### Core Test Components
| Component | Implementation | Purpose |
| :--- | :--- | :--- |
| **Test Runner** | `test_main.cpp` | Entry point that initializes GoogleTest and platform hooks. |
| **GPU Tests** | `test_libgpu.cpp` | Validates primitive rendering, VRAM transfers, and dithering. |
| **GTE Tests** | `test_libgte.cpp` | Validates fixed-point math and transformation accuracy. |
| **SPU Tests** | `test_libspu.cpp` | Validates ADPCM decoding, ADSR envelopes, and PCM output. |
| **CD-ROM Tests** | `test_libcd.cpp` | Validates CUE parsing, XA decoding, and ISO9660 logic. |
| **System Tests** | `test_libapi.cpp` | Validates BIOS events, counters, and memory card I/O. |

```mermaid
graph TD
    subgraph "Test Execution Layer"
        TM["test_main.cpp"] --> TS["target_setup()"]
        TM --> RA["RUN_ALL_TESTS()"]
        TM --> TR["target_report()"]
    end

    subgraph "Platform Implementation"
        TS -- "Desktop" --> DS["Stub (No-op)"]
        TS -- "PSP" --> PS["target_psp.cpp"]
    end

    subgraph "Test Suites"
        RA --> GPU["test_libgpu.cpp"]
        RA --> SPU["test_libspu.cpp"]
        RA --> GTE["test_libgte.cpp"]
        RA --> CD["test_libcd.cpp"]
    end

    GPU -- "Visual Regression" --> PNG["tests/expected/*.png"]
    SPU -- "Audio Regression" --> PCM["Golden PCM Captures"]
```
**Sources:** [psyz/tests/test_main.cpp:1-20](), [psyz/tests/CMakeLists.txt:6-18]()

---

### GPU Visual Regression
Visual correctness is verified through **Golden Image Comparison**. The framework captures the internal VRAM state or specific rendered frames and compares them against "golden" PNG files stored in the repository.

*   **Capture Mechanism:** Uses `Psyz_VideoAllocCapturedFrame` to retrieve the frame buffer.
*   **Comparison:** Employs `stb_image` to compare pixels with a tolerance threshold to account for minor rounding differences in RGB5551 color space.
*   **Golden Files:** Located in `psyz/tests/expected/`, covering scenarios like `draw_lines.png`, `alpha_blend.png`, and `draw_gt4.png`.

For details on the GPU testing framework and the `psxgen` tool, see [GPU Visual Regression Tests](#9.1).

**Sources:** [psyz/tests/expected/draw_lines.png:1-5](), [psyz/tests/expected/alpha_blend.png:1-26](), [psyz/tests/expected/draw_gt4.png:1-13]()

---

### SPU & Audio Validation
Audio testing focuses on the accuracy of the SPU (Sound Processing Unit) emulation, specifically the ADPCM decoding pipeline and the ADSR envelope state machine.

*   **Waveform Verification:** Compares generated PCM data against golden captures for sine, square, and triangle waves.
*   **Timing Accuracy:** Validates ADSR transitions by monitoring the `spustat` register (bit-11).
*   **Gaussian Interpolation:** Ensures the 4-point Gaussian table produces sample-accurate results.

For details on SPU and CD-ROM audio testing, see [SPU & CD Audio Tests](#9.2).

**Sources:** [psyz/tests/CMakeLists.txt:12-13]()

---

### CI/CD Pipeline
The project uses **GitHub Actions** to automate builds and tests across all supported architectures.

*   **Multi-Platform Matrix:** Jobs run on `ubuntu-latest`, `windows-latest`, `macos-latest`, and a specialized `ubuntu-26.04` job for PSP.
*   **PSP Emulation:** Uses `PPSSPPHeadless` to run PSP tests in a headless environment during CI.
*   **Artifacts:** On test failure, the pipeline automatically uploads `*.actual.png` files, allowing developers to visually inspect the difference between the expected and actual output.

For details on the CI configuration and emulator setup, see [CI/CD Pipeline & PSP Emulator Testing](#9.3).

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        BCI["build.yaml"] --> LNX["Linux (GCC/Clang)"]
        BCI --> WIN["Windows (MSVC/Clang-Cl)"]
        BCI --> MAC["macOS (Clang)"]
        BCI --> PSP["PSP (PPSSPPHeadless)"]
    end

    subgraph "Failure Handling"
        PSP -- "Fail" --> ART["Upload .actual.png"]
        LNX -- "Fail" --> ART
    end
    
    subgraph "Build System"
        WIN -- "test.bat" --> CMake["CMake / GoogleTest"]
        LNX -- "make test" --> CMake
    end
```
**Sources:** [.github/workflows/build.yaml:13-141](), [psyz/tests/CMakeLists.txt:39-62]()

---

