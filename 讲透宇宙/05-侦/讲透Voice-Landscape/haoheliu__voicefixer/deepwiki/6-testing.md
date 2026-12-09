<!-- source: DeepWiki mcp.deepwiki.com · repo haoheliu/voicefixer · page 6 Testing · fetched 2026-12-09 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/test.py](test/test.py)

</details>



This page describes the testing framework and methodology used for verifying the VoiceFixer system functionality. It covers the test structure, sample data, validation approach, and instructions for running tests. For information about deploying VoiceFixer, see [Deployment](#5).

## Test Overview

The VoiceFixer testing framework validates two core components of the system:

1. The main `VoiceFixer` class with its restoration capabilities
2. The `Vocoder` module responsible for audio synthesis

Tests ensure that both CPU and GPU execution paths work correctly and produce consistent results across different operating modes.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        test["test/test.py"]
        check["check() validation function"]
        sampleData["Sample Audio Files"]
    end

    test --> |"invokes"| vfTest["VoiceFixer Tests"]
    test --> |"invokes"| vocTest["Vocoder Tests"]
    
    vfTest --> |"validates with"| check
    vocTest --> |"validates with"| check
    
    sampleData --> vfTest
    sampleData --> vocTest

    vfTest --> |"tests"| vfCPU["CPU Execution"]
    vfTest --> |"tests"| vfGPU["GPU Execution"]
    vocTest --> |"tests"| vocCPU["CPU Execution"]
    vocTest --> |"tests"| vocGPU["GPU Execution"]
    
    vfTest --> |"tests"| mode0["Mode 0: Original"]
    vfTest --> |"tests"| mode1["Mode 1: Preprocessing"]
    vfTest --> |"tests"| mode2["Mode 2: Train Mode"]
```

Sources: [test/test.py:38-75]()

## Test Environment Setup

The test script automatically sets up the required environment by:

1. Finding the Git repository root
2. Adding the repository to the Python path
3. Creating output directories if they don't exist
4. Importing the required VoiceFixer components

```mermaid
flowchart LR
    setup["Test Setup"] --> gitRoot["Find Git Root"]
    gitRoot --> addPath["Add to System Path"]
    addPath --> imports["Import VoiceFixer & Vocoder"]
    imports --> createDirs["Create Output Directories"]
```

Sources: [test/test.py:13-24]()

## Test Directory Structure

The test suite uses a structured directory layout for managing test files:

| Directory | Purpose |
|-----------|---------|
| test/utterance/original/ | Input audio files for testing |
| test/utterance/target/ | Expected output files for validation |
| test/utterance/output/ | Generated output files from tests |

The system compares files in the output directory against the target directory to validate results.

Sources: [test/test.py:24](), [test/test.py:31-32]()

## Testing VoiceFixer Class

The VoiceFixer tests validate the core restoration functionality across all supported modes:

```mermaid
flowchart TD
    input["Input: original.flac"] --> vf["VoiceFixer.restore()"]
    
    vf --> mode0["Mode 0: Original Model"]
    vf --> mode1["Mode 1: With Preprocessing"]
    vf --> mode2["Mode 2: Train Mode"]
    
    mode0 --> cpu0["CPU Execution"]
    mode0 --> gpu0["GPU Execution"]
    
    mode1 --> cpu1["CPU Execution"]
    mode1 --> gpu1["GPU Execution"]
    
    mode2 --> cpu2["CPU Execution"]
    mode2 --> gpu2["GPU Execution"]
    
    cpu0 --> validate["Validate Output"]
    gpu0 --> validate
    cpu1 --> validate
    gpu1 --> validate
    
    subgraph "Note: Mode 2 output not validated"
        cpu2
        gpu2
    end
```

The test process for the VoiceFixer class:

1. Initializes the VoiceFixer object
2. For each mode (0, 1, 2):
   - Tests restoration on CPU
   - Tests restoration on GPU (if available)
   - Validates output against target files (modes 0 and 1 only)

Note that mode 2 (train mode) outputs are not validated against reference files as they may vary.

Sources: [test/test.py:38-75]()

## Testing Vocoder Module

The Vocoder tests verify that the module correctly synthesizes audio from mel spectrograms:

```mermaid
flowchart LR
    input["Input Audio: p360_001_mic1.flac"] --> vocoder["Vocoder.oracle()"]
    vocoder --> cpuExec["CPU Execution"]
    vocoder --> gpuExec["GPU Execution"]
    cpuExec --> validate["Validate Against Target"]
    gpuExec --> validate
```

The test procedure:

1. Initializes the Vocoder with a 44.1kHz sample rate
2. Tests the oracle function on CPU (converting audio to mel spectrogram and back)
3. Tests the oracle function on GPU if available
4. Validates the output against the target file

Sources: [test/test.py:77-104]()

## Validation Methodology

The test suite uses a precise validation approach to ensure output quality:

```mermaid
flowchart TD
    outputFile["Output Audio File"] --> loadOutput["Load with librosa"]
    targetFile["Target Audio File"] --> loadTarget["Load with librosa"]
    
    loadOutput --> audioOutput["Output Audio Array"]
    loadTarget --> audioTarget["Target Audio Array"]
    
    audioOutput --> diff["Calculate Mean Absolute Difference"]
    audioTarget --> diff
    
    diff --> compare["Compare to Threshold"]
    compare --> |"< 0.01"| pass["Pass Test"]
    compare --> |"≥ 0.01"| fail["Test Failure"]
```

The validation process:

1. Loads both output and target audio files using librosa at 44.1kHz sample rate
2. Calculates the mean absolute difference between the audio arrays
3. Asserts that the difference is less than 0.01
4. Raises an exception if the difference exceeds the threshold

This ensures that the processed outputs remain consistent with expected results.

Sources: [test/test.py:27-35]()

## Running Tests

To run the test suite, execute the test script from the repository root:

```bash
python test/test.py
```

The test script will:

1. Test VoiceFixer in all three modes on CPU and GPU (if available)
2. Test the Vocoder on CPU and GPU (if available)
3. Print progress and "Pass" messages for successful tests
4. Raise exceptions for any failed validations

A successful test run will output "Pass" for each test component.

Sources: [test/test.py:38-104]()

## Sample Test Data

The repository includes sample audio files for testing:

| Filename | Purpose |
|----------|---------|
| original.flac | Input file for VoiceFixer tests |
| p360_001_mic1.flac | Input file for Vocoder tests |
| output_mode_0.flac | Target file for mode 0 output |
| output_mode_1.flac | Target file for mode 1 output |
| oracle.flac | Target file for Vocoder output |

These files provide consistent inputs for repeatable testing across different environments.

Sources: [test/test.py:49-51](), [test/test.py:86-87]()

---

