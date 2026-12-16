<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 9 Testing · fetched 2026-11-12 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/novel_flow_executor.py
- scripts/test_novel_flow_executor.py
- scripts/tests/test_content_expansion_engine.py
- scripts/tests/test_dynamic_draft_generator.py
- scripts/tests/test_integration.py
- scripts/tests/test_long_term_context_manager.py
- scripts/tests/test_p01_duplicate_detection.py

</details>



The testing infrastructure for the `novel-creator-skill` is located primarily in `scripts/tests/` and provides a combination of unit tests for individual subsystems and end-to-end integration tests for the full orchestration logic. The suite ensures that quality gates, memory management, and content generation remain consistent across updates.

### Test Suite Overview

The test suite covers the following core areas:
- **Draft Generation**: Validating that the `DynamicDraftGenerator` produces appropriate templates for different story stages (Opening, Rising, Climax, etc.) [scripts/tests/test_dynamic_draft_generator.py:46-54]().
- **Content Expansion**: Ensuring the `ContentExpansionEngine` correctly increases word count through dialogue enrichment and scene detail without losing plot facts [scripts/tests/test_content_expansion_engine.py:86-96]().
- **Context Management**: Verifying that the `LongTermContextManager` maintains correct sliding windows of chapter summaries and character states [scripts/tests/test_long_term_context_manager.py:54-67]().
- **Quality Gates**: Testing the `novel_flow_executor.py` quality evaluation logic, specifically for duplicate detection and paragraph variance [scripts/tests/test_p01_duplicate_detection.py:49-112]().

### Integration Testing Flow

The primary integration test, `test_novel_flow_executor.py`, performs end-to-end regression by simulating the `/一键开书` (one-click) and `/继续写` (continue-write) commands in a temporary directory environment [scripts/test_novel_flow_executor.py:29-50]().

#### System-to-Code Mapping: Execution Flow
The following diagram illustrates how the test suite interacts with the core execution entities.

**Integration Test Execution Path**
```mermaid
graph TD
    subgraph "Test Space"
        TEST["test_novel_flow_executor.py"]
        TMP["tempfile.mkdtemp"]
    end

    subgraph "Code Entity Space"
        EXEC["novel_flow_executor.py"]
        ONE_CLICK["one-click command"]
        CONT_WRITE["continue-write command"]
        GATE["evaluate_quality()"]
    end

    TEST -->|"subprocess.run"| EXEC
    EXEC --> ONE_CLICK
    EXEC --> CONT_WRITE
    CONT_WRITE --> GATE
    ONE_CLICK -->|"Init FS"| TMP
    GATE -->|"Check Metrics"| TMP
```
Sources: [scripts/test_novel_flow_executor.py:17-26](), [scripts/test_novel_flow_executor.py:35-46](), [scripts/novel_flow_executor.py:228-230]()

### Quality Gate Validation

A critical component of the testing suite is the validation of the Quality Gate. The tests specifically target "P0" issues, such as AI-generated text repeating paragraphs. The `evaluate_quality` function is tested against high-duplicate content to ensure it triggers a `paragraph_unique_ratio` failure [scripts/tests/test_p01_duplicate_detection.py:92-112]().

**Quality Metric Mapping**
| Metric Name | Code Entity / Constant | Threshold / Logic |
| :--- | :--- | :--- |
| Unique Paragraph Ratio | `paragraph_unique_ratio` | Must be >= 0.85 [scripts/tests/test_p01_duplicate_detection.py:160-161]() |
| Max Repeat Count | `max_duplicate_paragraph_repeat` | Typically <= 2 [scripts/tests/test_p01_duplicate_detection.py:162-163]() |
| Min Paragraphs | `min_paragraphs` | Configurable per command [scripts/test_novel_flow_executor.py:176-177]() |
| Sentence Count | `min_sentences` | Validates narrative density [scripts/tests/test_p01_duplicate_detection.py:89]() |

### Running Tests

Tests are designed to be run using the standard Python `unittest` framework. 

1. **Unit Tests**: Run individual subsystem tests.
   - `python3 scripts/tests/test_dynamic_draft_generator.py`
   - `python3 scripts/tests/test_content_expansion_engine.py`
2. **Integration Tests**: Run the full flow regression.
   - `python3 scripts/test_novel_flow_executor.py` [scripts/test_novel_flow_executor.py:1-2]()
3. **End-to-End Integration**: Use the consolidated integration script.
   - `python3 scripts/tests/test_integration.py` [scripts/tests/test_integration.py:7-8]()

### Relationship to Subsystems

The testing suite acts as the final arbiter for the **Quality Gate System** (Section 4) and validates the data integrity of the **Memory & Consistency System** (Section 5). For instance, `test_long_term_context_integration` ensures that the `LongTermContextManager` correctly identifies milestones like Chapter 50 or 100, which triggers specific summary and refresh logic [scripts/tests/test_integration.py:108-129]().

For detailed breakdowns of each test file and specific test cases, see [Unit & Integration Tests](#9.1).

Sources: [scripts/novel_flow_executor.py:67-73](), [scripts/test_novel_flow_executor.py:1-25](), [scripts/tests/test_integration.py:1-22](), [scripts/tests/test_p01_duplicate_detection.py:1-47]()

---

