<!-- source: DeepWiki mcp.deepwiki.com · repo 2noise/ChatTTS · page 8 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/close-issue.yml](.github/workflows/close-issue.yml)
- [.github/workflows/pull-format.yml](.github/workflows/pull-format.yml)
- [.github/workflows/push-format.yml](.github/workflows/push-format.yml)
- [.github/workflows/unitest.yml](.github/workflows/unitest.yml)
- [tests/#511.py](tests/#511.py)
- [tests/#588.py](tests/#588.py)
- [tests/testall.sh](tests/testall.sh)

</details>



This document provides essential information for developers who want to contribute to or test ChatTTS. It covers the testing infrastructure, continuous integration workflows, and development best practices. For information about installation and dependencies, see [Installation and Dependencies](#6).

## Testing Infrastructure

ChatTTS implements a standardized testing approach to ensure code quality and prevent regressions. Testing is integral to the development process and is automatically run on code changes.

### Test Organization

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        TestRunners["Test Runners"]
        UnitTests["Unit Tests"]
        RegressionTests["Regression Tests"]
        TestScript["testall.sh"]
    end

    TestRunners -->|"executes"| TestScript
    TestScript -->|"runs all"| UnitTests
    TestScript -->|"runs all"| RegressionTests
    
    UnitTests -->|"includes"| FunctionalTests["Functional Tests"]
    RegressionTests -->|"includes"| BugFixes["Bug Fix Verification"]
    
    GithubActions["GitHub Actions"] -->|"triggers"| TestRunners
```

Sources: [tests/testall.sh](), [.github/workflows/unitest.yml]()

### Key Test Files

ChatTTS contains various test files, with two notable categories:

1. **Unit and Functional Tests**: Verify specific functionality works as expected
2. **Regression Tests**: Named by issue numbers (e.g., `#511.py`, `#588.py`) to verify specific bug fixes

The regression tests are particularly important as they ensure previously fixed issues don't reappear.

```mermaid
classDiagram
    class TestRunner {
        +run_all_tests()
        +check_exit_code()
    }
    
    class UnitTest {
        +test_specific_functionality()
    }
    
    class RegressionTest {
        +issue_number: String
        +test_specific_bugfix()
    }
    
    TestRunner --> UnitTest: runs
    TestRunner --> RegressionTest: runs
    
    class Test588 {
        +test_text_refinement()
    }
    
    class Test511 {
        +test_tts_with_breaks()
    }
    
    RegressionTest <|-- Test588
    RegressionTest <|-- Test511
```

Sources: [tests/#588.py](), [tests/#511.py](), [tests/testall.sh]()

## Running Tests Locally

Developers can run the entire test suite using the `testall.sh` script. This script executes all Python test files in the `tests` directory and reports any failures.

To run all tests:

```bash
./tests/testall.sh
```

The script will execute each test file and report success or failure. The exit code will be non-zero if any test fails, making it suitable for integration with CI/CD pipelines.

Sources: [tests/testall.sh]()

## Example Tests

### Text Refinement Test (#588)

This test verifies that text refinement doesn't excessively expand the input text. It checks if the refined text is more than 4 times longer than the input, which would indicate a potential issue with the refinement process.

Key components:
- Initializes a `ChatTTS.Chat` instance
- Tests refinement with Chinese text inputs
- Uses regex to trim tags from the output
- Validates the output length

Sources: [tests/#588.py]()

### Text-to-Speech with Breaks Test (#511)

This test ensures that the TTS system can properly handle text with special break tokens (`[uv_break]`). It verifies that:
- The system can process texts with breaks without failing
- The resulting audio is correctly generated

Sources: [tests/#511.py]()

## Continuous Integration

ChatTTS uses GitHub Actions for continuous integration, automatically running tests and formatting code to maintain quality and consistency.

```mermaid
flowchart TD
    subgraph "GitHub Events"
        Push["Push to branch"]
        PullRequest["Pull Request"]
    end
    
    subgraph "CI Workflows"
        UnitTest["Unit Test Workflow"]
        PullFormat["PR Format Check"]
        PushFormat["Code Standardization"]
        CloseIssue["Inactive Issue Closer"]
    end
    
    Push -->|"triggers"| UnitTest
    Push -->|"on main/dev"| PushFormat
    PullRequest -->|"triggers"| UnitTest
    PullRequest -->|"triggers"| PullFormat
    
    subgraph "CI Actions"
        RunTests["Run Tests"]
        FormatCode["Format with Black"]
        VerifyFormatting["Verify Formatting"]
        CreatePR["Create Format PR"]
        ClosePR["Close Invalid PR"]
    end
    
    UnitTest -->|"executes"| RunTests
    PullFormat -->|"executes"| VerifyFormatting
    PullFormat -->|"executes"| ClosePR
    PushFormat -->|"executes"| FormatCode
    PushFormat -->|"executes"| CreatePR
```

Sources: [.github/workflows/unitest.yml](), [.github/workflows/pull-format.yml](), [.github/workflows/push-format.yml](), [.github/workflows/close-issue.yml]()

### Unit Test Workflow

The Unit Test workflow runs on both push and pull request events. It performs the following steps:

1. Checks out the repository code
2. Sets up Python environment (versions 3.8, 3.9, 3.10)
3. Installs dependencies
4. Runs all tests using the `testall.sh` script

This workflow helps ensure that code changes don't break existing functionality across multiple Python versions.

Sources: [.github/workflows/unitest.yml]()

### Code Formatting Workflows

ChatTTS maintains consistent code style using the Black formatter and enforces it through CI:

1. **Pull Request Format Check**: Verifies that code in PRs follows the style guidelines
2. **Push Format Workflow**: Automatically formats code pushed to main/dev branches

Both workflows use Black to ensure code consistency, but they operate at different stages of the development process.

Sources: [.github/workflows/pull-format.yml](), [.github/workflows/push-format.yml]()

#### Pull Request Validation

When a pull request is created, the CI system:

1. Verifies the PR targets the `dev` branch (changes base branch if possible)
2. Closes PRs that improperly target other branches
3. Formats the code using Black
4. Commits back formatting changes

This ensures all contributed code follows project style guidelines.

Sources: [.github/workflows/pull-format.yml]()

#### Automatic Code Standardization

For direct pushes to main branches, the workflow:

1. Formats code with Black
2. Creates a new pull request with formatting changes
3. Labels the PR as a formatting change

This approach maintains code style without disrupting the development workflow.

Sources: [.github/workflows/push-format.yml]()

### Issue Management

ChatTTS automatically manages issues through a scheduled workflow that:

1. Identifies inactive issues (30+ days without activity)
2. Labels them as "stale"
3. Closes issues that remain inactive for 15 more days
4. Exempts issues with specific labels like "help wanted" or "enhancement"

This keeps the issue tracker focused on active concerns while preserving important long-term items.

Sources: [.github/workflows/close-issue.yml]()

## Development Best Practices

When contributing to ChatTTS, developers should follow these best practices:

### Code Contribution Guidelines

1. **Branch Strategy**:
   - Create PRs against the `dev` branch, not `main`
   - PRs to other branches will be automatically redirected or closed

2. **Code Formatting**:
   - Code is automatically formatted with Black
   - No need to manually format code before submission
   - Jupyter notebooks are also formatted

3. **Testing**:
   - Add tests for new features
   - Create regression tests for bug fixes (named with the issue number)
   - Ensure all tests pass before submitting a PR

### Regression Testing

For bug fixes, create a new test file in the `tests` directory named after the issue number (e.g., `#123.py`). This approach:

1. Documents the issue that was fixed
2. Provides test coverage to prevent regression
3. Makes it clear which test corresponds to which issue

```mermaid
flowchart LR
    subgraph "Development Process"
        Issue["Issue Reported"] -->|"Fix Implemented"| FixPR["PR with Fix"]
        FixPR -->|"Add Regression Test"| TestFile["tests/#issue.py"]
        TestFile -->|"Verified by"| CI["CI Pipeline"]
        CI -->|"Merged to"| DevBranch["dev branch"]
    end
```

Sources: [tests/#588.py](), [tests/#511.py]()

## Multi-Platform Testing Support

ChatTTS runs tests across multiple platforms and Python versions to ensure broad compatibility:

```mermaid
flowchart TD
    PR["Pull Request"] -->|"triggers"| CIMatrix["CI Matrix"]
    
    subgraph "CI Matrix"
        Python38["Python 3.8"]
        Python39["Python 3.9"]
        Python310["Python 3.10"]
        Ubuntu["Ubuntu"]
    end
    
    Python38 --- Ubuntu
    Python39 --- Ubuntu
    Python310 --- Ubuntu
    
    CIMatrix -->|"executes on all combinations"| TestSuite["Test Suite"]
    TestSuite -->|"reports"| Results["Test Results"]
```

Sources: [.github/workflows/unitest.yml]()

### Platform-Specific Considerations

Some tests include platform-specific code to handle differences between operating systems:

```python
if sys.platform == "darwin":
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
```

This ensures tests run correctly across different environments, particularly when dealing with GPU acceleration differences.

Sources: [tests/#588.py:1-4](), [tests/#511.py:1-4]()

## Conclusion

The ChatTTS testing and development infrastructure provides a robust framework for maintaining code quality and preventing regressions. By leveraging GitHub Actions for CI/CD, the project ensures that all contributions meet quality standards before being merged. Developers should follow the established practices for contributing, which include creating PRs against the `dev` branch, adding appropriate tests, and letting the CI system handle code formatting.

---

