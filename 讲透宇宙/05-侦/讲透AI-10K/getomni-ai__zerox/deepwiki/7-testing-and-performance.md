<!-- source: DeepWiki mcp.deepwiki.com · repo getomni-ai/zerox · page 7 Testing and Performance · fetched 2026-11-19 -->

# Testing and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [jest.config.js](jest.config.js)
- [node-zerox/tests/README.md](node-zerox/tests/README.md)
- [node-zerox/tests/data/1-pages.pdf](node-zerox/tests/data/1-pages.pdf)
- [node-zerox/tests/index.ts](node-zerox/tests/index.ts)
- [node-zerox/tests/performance.test.ts](node-zerox/tests/performance.test.ts)
- [node-zerox/tests/utils.ts](node-zerox/tests/utils.ts)
- [shared/inputs/0001.png](shared/inputs/0001.png)
- [shared/inputs/0002.pdf](shared/inputs/0002.pdf)
- [shared/outputs/0001.md](shared/outputs/0001.md)
- [shared/outputs/0002.md](shared/outputs/0002.md)
- [shared/test.json](shared/test.json)

</details>



This document covers the testing framework and performance measurement capabilities of the Zerox document OCR and extraction system. It explains how functional tests verify extraction accuracy and how performance tests measure processing efficiency with different configurations.

For information about setting up the development environment, see [Development](#8).

## Test Framework Overview

Zerox includes comprehensive test infrastructure for verifying both functional accuracy and performance characteristics of the OCR system. The testing framework evaluates the system's ability to correctly extract text from various document formats and measures processing efficiency under different configurations.

### Test System Architecture

```mermaid
flowchart TD
    TestJson["shared/test.json"]
    TestInputs["Test Documents (shared/inputs)"]
    IndexTs["node-zerox/tests/index.ts"]
    UtilsTs["node-zerox/tests/utils.ts"]
    ZeroxFunc["zerox() Function"]
    OutputDir["Results Output Directory"]
    
    TestJson -->|"Provides expectedKeywords"| IndexTs
    TestInputs -->|"Provides document files"| IndexTs
    IndexTs -->|"Calls zerox with filePath, model"| ZeroxFunc
    IndexTs -->|"Passes ocrResult.pages & expectedKeywords"| UtilsTs
    UtilsTs -->|"Returns keywordCounts"| IndexTs
    ZeroxFunc -->|"Returns {pages with content}"| IndexTs
    IndexTs -->|"Writes output.json"| OutputDir
```

The key components of the test framework include:

- `shared/test.json`: Contains test definitions with document references and expected extraction results
- `node-zerox/tests/index.ts`: The main test runner that orchestrates test execution
- `node-zerox/tests/utils.ts`: Includes helper functions like `compareKeywords` for verification
- `node-zerox/tests/performance.test.ts`: Specialized tests for measuring processing performance

Sources: `node-zerox/tests/index.ts`, `node-zerox/tests/utils.ts`, `shared/test.json`, `node-zerox/tests/README.md`

## Test Data Structure

The test data is organized in a JSON file that maps test document files to expected keywords that should appear in the extracted text.

### Expected Keywords Format

The `shared/test.json` file defines the test inputs and expected outputs:

```json
[
  {
    "file": "0001.png",
    "expectedKeywords": [
      [
        "Department of the Treasury",
        "Internal Revenue Service",
        "U.S. Individual Income Tax Return",
        "2023",
        "OMB No. 1545-0074",
        "JOSEPH R",
        "BIDEN JR",
        ...
      ]
    ]
  },
  {
    "file": "0002.pdf",
    "expectedKeywords": [
      [
        "Deloitte",
        "Quality System Audit for BioTech Innovations (Pty) Ltd",
        "02 October 2024",
        ...
      ]
    ]
  }
]
```

Each test entry includes:
- `file`: Filename in the `shared/inputs` directory
- `expectedKeywords`: A nested array structure where each inner array represents keywords for a single page of the document

Sources: `shared/test.json`

## Functional Testing

The functional testing approach in Zerox verifies OCR accuracy by comparing extracted text against expected keywords.

### Keyword Verification Process

```mermaid
flowchart TB
    TestMain["Test Main (node-zerox/tests/index.ts)"]
    TestJson["shared/test.json"]
    InputDir["shared/inputs/*.pdf,*.png"]
    ZeroxFunc["zerox({filePath, model, ...})"]
    CompareFunc["compareKeywords(pages, expectedKeywords)"]
    Results["Test Results"]
    OutputJson["output.json"]
    
    TestJson -->|"1. Read testInputs"| TestMain
    InputDir -->|"2. Get filePath"| TestMain
    TestMain -->|"3. Call"| ZeroxFunc
    ZeroxFunc -->|"4. Return {pages, summary}"| TestMain
    TestMain -->|"5. Pass results & expected"| CompareFunc
    CompareFunc -->|"6. Return keywordCounts"| TestMain
    TestMain -->|"7. Calculate metrics"| Results
    Results -->|"8. Write to"| OutputJson
```

The functional test process follows these steps:

1. Read test definitions from `shared/test.json`
2. For each test document, call the `zerox` function with appropriate parameters
3. Pass the OCR result pages and expected keywords to the `compareKeywords` function
4. Calculate accuracy metrics based on found vs. missing keywords
5. Output results to the console and to a JSON file

The `compareKeywords` function in `node-zerox/tests/utils.ts` is central to the verification process:

```typescript
export const compareKeywords = (
  pages: Page[],
  expectedKeywords: string[][]
) => {
  const keywordCounts: {
    keywordsFound: string[];
    keywordsMissing: string[];
    page: number;
    totalKeywords: number;
  }[] = [];

  for (let i = 0; i < expectedKeywords.length; i++) {
    const page = pages[i];
    const keywords = expectedKeywords[i];
    const keywordsFound: string[] = [];
    const keywordsMissing: string[] = [];

    if (page && keywords && page.content !== undefined) {
      const pageContent = page.content.toLowerCase();

      keywords.forEach((keyword) => {
        if (pageContent.includes(keyword.toLowerCase())) {
          keywordsFound.push(keyword);
        } else {
          keywordsMissing.push(keyword);
        }
      });
    }

    keywordCounts.push({
      keywordsFound,
      keywordsMissing,
      page: i + 1,
      totalKeywords: keywords.length,
    });
  }

  return keywordCounts;
};
```

The function compares each expected keyword against the extracted text content using simple string inclusion checks, creating a record of which keywords were found and which were missed.

Sources: `node-zerox/tests/utils.ts`, `node-zerox/tests/index.ts`

### Accuracy Metrics

The test framework calculates several accuracy metrics:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Keywords Found | Number of expected keywords found in OCR text | Count of matching keywords |
| Keywords Missing | Number of expected keywords not found | Count of non-matching keywords |
| Accuracy Percentage | Overall extraction accuracy | `(Keywords Found / Total Keywords) × 100%` |

The overall accuracy is calculated across all test documents:

```typescript
const totalKeywordsFound = filteredResults.reduce(
  (sum, result) =>
    sum +
    (result?.keywordCounts?.reduce(
      (s, page) => s + (page.keywordsFound?.length ?? 0),
      0
    ) ?? 0),
  0
);
const totalKeywordsMissing = filteredResults.reduce(
  /* Similar calculation for missing keywords */
);
const totalKeywords = totalKeywordsFound + totalKeywordsMissing;
const overallAccuracy =
  totalKeywords > 0
    ? ((totalKeywordsFound / totalKeywords) * 100).toFixed(2) + "%"
    : "N/A";
```

Sources: `node-zerox/tests/index.ts`

## Performance Testing

The performance testing framework measures how efficiently Zerox processes documents with different configurations.

### Performance Test Implementation

```mermaid
flowchart TD
    PerformanceTest["node-zerox/tests/performance.test.ts"]
    TestCases["Test Cases (pages, concurrency)"]
    MockOpenAI["MockOpenAIModel"]
    RunTest["runPerformanceTest(pages, concurrency)"]
    ZeroxCall["zerox({cleanup, concurrency, filePath, model})"]
    Timer["console.time/timeEnd"]
    Metrics["Performance Metrics"]
    ComparisonTable["Results Comparison Table"]
    
    PerformanceTest -->|"Defines"| TestCases
    PerformanceTest -->|"Mocks"| MockOpenAI
    TestCases -->|"Each case calls"| RunTest
    RunTest -->|"Starts"| Timer
    RunTest -->|"Calls"| ZeroxCall
    MockOpenAI -->|"Returns mock responses"| ZeroxCall
    ZeroxCall -->|"Processes document"| Metrics
    Timer -->|"Records duration"| Metrics
    RunTest -->|"Calculates avgTimePerPage"| Metrics
    Metrics -->|"Populated into"| ComparisonTable
```

The performance tests use Jest to mock the OpenAI model, allowing for controlled timing measurements without actual API calls:

```typescript
// Mock implementation in node-zerox/tests/performance.test.ts
jest.mock("../src/models/openAI", () => {
  return {
    __esModule: true,
    default: class MockOpenAIModel {
      async getCompletion() {
        await new Promise((resolve) => setTimeout(resolve, MOCK_OPENAI_TIME));
        return {
          content:
            "# Mocked Content\n\nThis is a mocked response for testing purposes.",
          inputTokens: 100,
          outputTokens: 50,
        };
      }
    },
  };
});
```

The performance tests examine a matrix of document sizes and concurrency settings:

```typescript
const testCases = [
  { pages: 1, concurrency: 20 },
  { pages: 10, concurrency: 20 },
  { pages: 20, concurrency: 20 },
  // Additional test cases with varying page counts and concurrency
  { pages: 100, concurrency: 50 },
];
```

For each test case, the system processes a document with the specified number of pages and concurrency level, then measures the time taken.

Sources: `node-zerox/tests/performance.test.ts`

### Performance Metrics

The performance tests collect and analyze several key metrics:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Total Duration | Processing time for the document (ms) | `endTime - startTime` |
| Average Time per Page | Time per page (ms) | `duration / numPages` |
| Success Rate | Percentage of pages successfully processed | `(successful / totalPages) * 100` |

These metrics are stored for each test case and then compiled into a comparison table to evaluate the impact of different configurations.

Sources: `node-zerox/tests/performance.test.ts`

### Concurrency Impact Analysis

A key focus of the performance testing is understanding how concurrency settings affect processing speed:

```typescript
// Create performance comparison table showing impact of concurrency
const comparisonTable = Array.from(new Set(testCases.map((tc) => tc.pages)))
  .sort((a, b) => a - b)
  .map((pages) => {
    const c20 = allResults.find(
      (r) => r.numPages === pages && r.concurrency === 20
    );
    const c50 = allResults.find(
      (r) => r.numPages === pages && r.concurrency === 50
    );
    return {
      Pages: pages,
      "Time (concurrency=20) (s)": c20
        ? (c20.duration / 1000).toFixed(2)
        : "N/A",
      "Time (concurrency=50) (s)": c50
        ? (c50.duration / 1000).toFixed(2)
        : "N/A",
      Improvement:
        c20 && c50
          ? `${((1 - c50.duration / c20.duration) * 100).toFixed(1)}%`
          : "N/A",
    };
  });
```

The output compares processing times between different concurrency levels and calculates the percentage improvement, helping to identify optimal settings for different document sizes.

Sources: `node-zerox/tests/performance.test.ts`

## Running Tests

### Test Execution Commands

Tests can be run using npm scripts defined in the package.json:

| Test Type | Command | Description |
|-----------|---------|-------------|
| Functional Tests | `npm run test` | Runs OCR on test files and compares results against expected keywords |
| Performance Tests | `npm run test:performance` | Measures processing time with different document sizes and concurrency levels |

Sources: `node-zerox/tests/README.md`

### Requirements

To run the functional tests, you need:

1. An OpenAI API key in a `.env` file within the `node-zerox` directory:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

2. Test documents in the `shared/inputs` directory (these are included in the repository)

The performance tests do not require an actual API key since they use mocked responses.

Sources: `node-zerox/tests/README.md`, `node-zerox/tests/index.ts`

### Adding New Tests

To add a new test case:

1. Add the test document to `shared/inputs/` (e.g., `0005.pdf`)
2. Update `shared/test.json` with the document details:
   ```json
   {
     "file": "your_file.ext",
     "expectedKeywords": [
       ["keyword1_page1", "keyword2_page1"],
       ["keyword1_page2", "keyword2_page2"]
     ]
   }
   ```
3. Run the test script with `npm run test` to verify extraction

Sources: `node-zerox/tests/README.md`, `shared/test.json`

## Performance Considerations

Based on the performance testing framework, several factors affect Zerox's processing efficiency:

### Concurrency Optimization

Concurrency is a key factor in performance optimization:

- Higher concurrency typically improves throughput up to a hardware-dependent limit
- The optimal concurrency level varies based on document size and complexity
- The default concurrency level should be adjusted based on available system resources

### Document Characteristics Impact

Document properties significantly affect processing performance:

| Factor | Impact |
|--------|--------|
| Number of Pages | Processing time scales approximately linearly with page count |
| Image Quality | Higher quality images result in more accurate and often faster extraction |
| Document Complexity | Complex layouts or tables may require more processing time |
| File Format | Different formats (PDF, PNG, etc.) may have different preprocessing overhead |

### Model Selection Considerations

The choice of LLM model affects both accuracy and performance:

- More powerful models typically provide better extraction accuracy but may have longer response times
- Performance tests help identify the optimal model for specific document types and requirements

Sources: `node-zerox/tests/performance.test.ts`

## Test Output Interpretation

When running the test suite, the system generates detailed output showing accuracy metrics for each test document:

```
-------------------------------------------------------------
Test complete in 42.32 seconds
Overall accuracy: 91.24%
Pages tested: 36
-------------------------------------------------------------
┌─────────┬──────────────┬───────────────┬─────────────────┬─────────────┐
│ (index) │   fileName   │ keywordsFound │ keywordsMissing │ percentage  │
├─────────┼──────────────┼───────────────┼─────────────────┼─────────────┤
│    0    │  '0001.png'  │      67       │        3        │  '95.71%'   │
│    1    │  '0002.pdf'  │      23       │        1        │  '95.83%'   │
│    2    │  '0003.pdf'  │      45       │        4        │  '91.84%'   │
│    3    │  '0004.pdf'  │      58       │        7        │  '89.23%'   │
└─────────┴──────────────┴───────────────┴─────────────────┴─────────────┘
-------------------------------------------------------------
Full test results are available in /path/to/results
-------------------------------------------------------------
```

For performance tests, the output includes a comparison table showing how different concurrency settings affect processing time:

```
=== FINAL PERFORMANCE COMPARISON ===
┌─────────┬───────┬────────────────────────┬────────────────────────┬─────────────┐
│ (index) │ Pages │ Time (concurrency=20)  │ Time (concurrency=50)  │ Improvement │
├─────────┼───────┼────────────────────────┼────────────────────────┼─────────────┤
│    0    │   1   │        '0.86 s'        │        '0.45 s'        │   '47.7%'   │
│    1    │  10   │        '4.21 s'        │        '2.31 s'        │   '45.1%'   │
│    2    │  20   │        '8.39 s'        │        '4.83 s'        │   '42.4%'   │
│    3    │  50   │       '19.78 s'        │       '10.23 s'        │   '48.3%'   │
│    4    │  100  │       '38.53 s'        │       '20.95 s'        │   '45.6%'   │
└─────────┴───────┴────────────────────────┴────────────────────────┴─────────────┘
```

More detailed test results are saved as JSON files in the results directory, enabling further analysis of specific tests.

Sources: `node-zerox/tests/index.ts`, `node-zerox/tests/performance.test.ts`

---

