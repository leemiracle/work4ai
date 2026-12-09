<!-- source: DeepWiki mcp.deepwiki.com · repo chirlu/sox · page 8 Testing & Development · fetched 2026-12-09 -->

# Testing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/skeleff.c](src/skeleff.c)
- [src/skelform.c](src/skelform.c)
- [src/testall.bat](src/testall.bat)
- [src/testall.sh](src/testall.sh)
- [src/tests.bat](src/tests.bat)
- [src/tests.sh](src/tests.sh)

</details>



This document provides detailed information for developers looking to test and extend the SoX audio processing system. It covers the available testing frameworks, outlines templates for developing new effects and format handlers, and provides best practices for development. For information about building SoX, see [Build System](#6).

## Test Framework

SoX includes several test scripts to verify correct functionality across different platforms and use cases.

```mermaid
flowchart TD
    subgraph "Test Scripts"
        tests_sh["tests.sh/tests.bat"]
        testall_sh["testall.sh/testall.bat"]
        sox_sample_test["sox_sample_test"]
    end

    subgraph "Testing Areas"
        format_conversion["Format Conversion Tests"]
        lossless_verification["Lossless Verification"]
        performance_tests["Performance Measurements"]
        vector_tests["Vector Tests"]
    end

    tests_sh --> lossless_verification
    tests_sh --> format_conversion
    tests_sh --> performance_tests
    tests_sh --> vector_tests
    tests_sh --> sox_sample_test
    testall_sh --> format_conversion
```

Sources: [src/tests.sh](), [src/testall.sh](), [src/testall.bat](), [src/tests.bat]()

### Main Test Script (tests.sh)

The primary test script `tests.sh` (or `tests.bat` for Windows) performs regression testing focused on lossless file conversion. It verifies that audio data remains intact after being converted between various formats.

Key features of the test script:

| Feature | Description |
|---------|-------------|
| Format Testing | Tests conversion between numerous audio formats (WAV, AIFF, FLAC, etc.) |
| Channel Variations | Can test with 1, 2, or 3 channels (using `-a` option) |
| Vector Tests | Compares output against reference files to verify correctness |
| Performance Testing | Measures read/write performance for different formats |
| Verbosity Control | Offers `-e` and `-V` options to control output verbosity |

To run the tests:

```bash
# Basic test run
./src/tests.sh

# Run with all channel configurations
./src/tests.sh -a

# Run with verbose output
./src/tests.sh -V

# Test with custom binary directory
./src/tests.sh --bindir=/path/to/sox/binaries
```

Sources: [src/tests.sh:15-64]()

### Format Testing Script (testall.sh)

The `testall.sh` script (or `testall.bat` for Windows) tests conversion of a sample file (monkey.wav) to various formats and back, ensuring the conversion process works correctly for all supported formats.

```bash
# Basic format test run
./src/testall.sh

# Test with a specific effect applied
./src/testall.sh "reverb 50"
```

Sources: [src/testall.sh](), [src/testall.bat]()

## Developing SoX Extensions

SoX's extensible architecture allows developers to add new functionality through two main extension points: effects and format handlers.

```mermaid
flowchart TD
    subgraph "SoX Extension Points"
        effect_handler["sox_effect_handler_t"]
        format_handler["sox_format_handler_t"]
    end

    subgraph "Templates"
        skeleff["skeleff.c<br>Effect Template"]
        skelform["skelform.c<br>Format Handler Template"]
    end

    subgraph "Extension Process"
        implement["Implement Required<br>Functions"]
        register["Register Handler"]
        test["Test Extension"]
    end

    skeleff --> effect_handler
    skelform --> format_handler
    effect_handler --> implement
    format_handler --> implement
    implement --> register
    register --> test
```

Sources: [src/skeleff.c](), [src/skelform.c]()

### Creating New Effects

To develop a new effect for SoX, use the skeleton effect template found in `src/skeleff.c`. This template provides the structure needed for any SoX effect.

#### Effect Handler Structure

Every effect must implement a handler that conforms to the `sox_effect_handler_t` interface:

```mermaid
classDiagram
    class "sox_effect_handler_t" {
        +char* name
        +char* usage
        +unsigned int flags
        +getopts()
        +start()
        +flow()
        +drain()
        +stop()
        +kill()
        +priv_size
    }

    class "Effect Implementation" {
        +getopts() - Parse command line options
        +start() - Initialize effect state
        +flow() - Process audio data
        +drain() - Handle remaining samples
        +stop() - Clean up when processing ends
        +kill() - Free resources
    }

    "sox_effect_handler_t" <|-- "Effect Implementation"
```

Sources: [src/skeleff.c:126-139]()

#### Key Functions for Effects

| Function | Purpose | Implementation Requirements |
|----------|---------|----------------------------|
| `getopts` | Process command-line arguments | Parse options and set private data |
| `start` | Initialize processing | Allocate resources, validate parameters |
| `flow` | Process audio samples | Transform input samples to output samples |
| `drain` | Handle remaining data | Process any buffered data after input ends |
| `stop` | Finalize processing | Clean up resources when processing ends |
| `kill` | Free resources | Free any allocated memory |

The key function is `flow`, which does the actual audio processing:

```c
static int flow(sox_effect_t * effp, const sox_sample_t *ibuf, sox_sample_t *obuf,
                size_t *isamp, size_t *osamp)
{
    // Process audio samples from ibuf to obuf
    // Return SOX_SUCCESS or SOX_EOF on error
}
```

Sources: [src/skeleff.c:63-91]()

#### Effect Registration

To make your effect available to SoX, create a function that returns a pointer to your effect handler:

```c
const sox_effect_handler_t *lsx_myeffect_effect_fn(void)
{
    static sox_effect_handler_t handler = {
        "myeffect", /* name */
        "[options]", /* usage */
        SOX_EFF_MCHAN, /* flags */
        getopts, start, flow, drain, stop, kill,
        sizeof(priv_t)
    };
    return &handler;
}
```

Sources: [src/skeleff.c:127-141]()

### Creating New Format Handlers

To add support for a new audio format, use the skeleton format handler template in `src/skelform.c`.

#### Format Handler Structure

Format handlers must implement the `sox_format_handler_t` interface:

```mermaid
classDiagram
    class "sox_format_handler_t" {
        +unsigned sox_lib_version_code
        +char* description
        +char** names
        +unsigned int flags
        +startread()
        +read_samples()
        +stopread()
        +startwrite()
        +write_samples()
        +stopwrite()
        +seek()
        +unsigned encoding[]
        +write_formats()
        +size_t priv_size
    }

    class "Format Implementation" {
        +startread() - Read file header
        +read_samples() - Read audio samples
        +stopread() - Clean up after reading
        +startwrite() - Write file header
        +write_samples() - Write audio samples
        +stopwrite() - Finalize file
        +seek() - Seek to position in file
    }

    "sox_format_handler_t" <|-- "Format Implementation"
```

Sources: [src/skelform.c:208-215]()

#### Key Functions for Format Handlers

| Function | Purpose | Implementation Requirements |
|----------|---------|----------------------------|
| `startread` | Read file header | Parse format information, set signal parameters |
| `read_samples` | Read audio samples | Convert from file format to sox_sample_t |
| `stopread` | Clean up after reading | Close resources used during reading |
| `startwrite` | Write file header | Write format header, prepare for sample writing |
| `write_samples` | Write audio samples | Convert from sox_sample_t to file format |
| `stopwrite` | Finalize file | Update headers with final sample count if needed |
| `seek` | Seek in the file | Position to a specific sample offset |

The key functions are `read_samples` and `write_samples`, which handle the actual data conversion:

```c
static size_t read_samples(sox_format_t * ft, sox_sample_t *buf, size_t len)
{
    // Read raw data and convert to sox_sample_t
    // Return number of samples read
}

static size_t write_samples(sox_format_t * ft, const sox_sample_t *buf, size_t len)
{
    // Convert sox_sample_t to format-specific representation
    // Return number of samples written
}
```

Sources: [src/skelform.c:78-105](), [src/skelform.c:152-176]()

#### Format Handler Registration

Register your format handler using the `LSX_FORMAT_HANDLER` macro:

```c
LSX_FORMAT_HANDLER(myformat)
{
    static const char *names[] = {"myf", NULL};
    static const unsigned encodings[] = {
        SOX_ENCODING_SIGN2, 16, 0,
        SOX_ENCODING_UNSIGNED, 8, 0,
        0
    };
    
    static sox_format_handler_t handler = {
        SOX_LIB_VERSION_CODE,
        "My Format Description",
        names, 0,
        startread, read_samples, stopread,
        startwrite, write_samples, stopwrite,
        seek, encodings, NULL, sizeof(priv_t)
    };
    
    return &handler;
}
```

Sources: [src/skelform.c:192-218]()

## Testing Your Extensions

When developing new effects or format handlers, it's crucial to thoroughly test your implementation. The existing test scripts provide a good starting point.

### Testing Effects

1. Build SoX with your new effect
2. Create test audio files that will demonstrate your effect
3. Run your effect with various parameter combinations
4. Verify the output is as expected

### Testing Format Handlers

1. Build SoX with your new format handler
2. Create test files in your format (if available)
3. Use the test scripts to convert between your format and other formats:

```bash
# Add your format to testall.sh
./sox input.wav output.myformat
./sox output.myformat output.wav
```

4. Verify that the conversion is lossless (or as expected for lossy formats)

You can extend `tests.sh` to include your format in the regression tests.

## Development Best Practices

When developing for SoX, follow these best practices:

1. **Study existing code**: Look at similar effects or formats to understand the patterns and approaches used.

2. **Parameter validation**: Always validate input parameters and fail gracefully with informative error messages.

3. **Memory management**: Be careful with memory allocation and deallocation - use the appropriate lifecycle functions.

4. **Error handling**: Check return values from functions and propagate errors appropriately.

5. **Documentation**: Document your code, especially the public interfaces and usage information.

6. **Testing**: Create comprehensive tests for your extensions.

7. **Edge cases**: Consider boundary conditions, unusual parameter values, and error scenarios.

8. **Performance**: Audio processing can be CPU-intensive; optimize your code where appropriate.

Sources: [src/skeleff.c](), [src/skelform.c](), [src/tests.sh]()

## Contributing to SoX

When you've developed and tested your extension, you can contribute it to the SoX project:

1. Ensure your code follows SoX coding conventions
2. Create test cases for your extension
3. Write documentation for your extension
4. Submit your contribution to the project maintainers

Remember that all contributions should include appropriate tests to verify their functionality.