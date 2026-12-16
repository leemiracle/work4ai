<!-- source: DeepWiki mcp.deepwiki.com · repo ledger/ledger · page 6 Testing Framework · fetched 2026-11-12 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/CheckBaselineTests.py](test/CheckBaselineTests.py)
- [test/CheckManpage.py](test/CheckManpage.py)
- [test/CheckOptions.py](test/CheckOptions.py)
- [test/CheckTexinfo.py](test/CheckTexinfo.py)
- [test/ConfirmTests.py](test/ConfirmTests.py)
- [test/DocTests.py](test/DocTests.py)
- [test/GenerateTests.py](test/GenerateTests.py)
- [test/LedgerHarness.py](test/LedgerHarness.py)
- [test/RegressTests.py](test/RegressTests.py)
- [test/baseline/opt-average-lot-prices.test](test/baseline/opt-average-lot-prices.test)
- [test/regress/2329.test](test/regress/2329.test)
- [test/unit/t_amount.cc](test/unit/t_amount.cc)
- [test/unit/t_balance.cc](test/unit/t_balance.cc)
- [test/unit/t_commodity.cc](test/unit/t_commodity.cc)
- [test/unit/t_expr.cc](test/unit/t_expr.cc)
- [test/unit/t_times.cc](test/unit/t_times.cc)

</details>



This page documents the testing infrastructure used in the Ledger codebase to validate functionality, ensure correctness, and prevent regressions. The testing framework consists of multiple specialized subsystems, each targeting different aspects of the codebase.

## Overview

Ledger employs a multi-layered testing approach that includes unit tests written in C++, integration tests written in Python, and various specialized testing tools. Together, these systems provide comprehensive coverage of the codebase.

```mermaid
graph TD
    TestFramework["Testing Framework"]
    
    TestFramework --> UnitTests["Unit Tests\n(C++/Boost)"]
    TestFramework --> RegressionTests["Regression Tests\n(Python)"]
    TestFramework --> DocTests["Documentation Tests"]
    TestFramework --> BaselineTests["Baseline Option Tests"]
    TestFramework --> GenerationTests["Random Data Tests"]
    TestFramework --> ConfirmationTests["Report Confirmation Tests"]
    
    UnitTests --> CoreDataStructures["Tests for Core Data Structures"]
    
    RegressionTests --> LedgerHarness["LedgerHarness"]
    DocTests --> LedgerHarness
    BaselineTests --> LedgerHarness
    GenerationTests --> LedgerHarness
    ConfirmationTests --> LedgerHarness
    
    RegressionTests --> TestFiles["Test Files (*.test)"]
    
    LedgerHarness --> ProcessManagement["Process Management"]
    LedgerHarness --> OutputVerification["Output Verification"]
    LedgerHarness --> ResultTracking["Result Tracking"]
```

Sources: 
- [test/LedgerHarness.py:36-162]()
- [test/RegressTests.py:1-228]()
- [test/unit/t_amount.cc:1-935]()

## LedgerHarness - The Testing Foundation

The `LedgerHarness` class serves as the foundation for most Python-based testing, providing functionality to run Ledger commands and verify their output.

```mermaid
classDiagram
    class LedgerHarness {
        +ledger: Path
        +sourcepath: Path
        +skipped: int
        +succeeded: int
        +failed: int
        +verify: bool
        +gmalloc: bool
        +python: bool
        +run(command, verify, gmalloc, columns): Process
        +read(fd): str
        +readlines(fd): List[str]
        +wait(process, msg): bool
        +success(): void
        +skip(): void
        +failure(name): void
        +exit(): void
    }
```

Key methods include:

- `run()` - Executes a Ledger command and returns a process object
- `readlines()` - Reads the output of a process line by line
- `wait()` - Waits for a process to complete and checks its exit code
- `success()`, `failure()`, `skip()` - Track test results
- `exit()` - Prints a summary and exits with an appropriate status code

Example usage from `ConfirmTests.py`:

```python
harness = LedgerHarness(args.ledger, args.sourcepath, args.verify, args.gmalloc, args.python)
p = harness.run('$ledger -f test/input/sample.dat reg')
lines = harness.readlines(p.stdout)
if harness.wait(p):
    harness.success()
else:
    harness.failure()
```

Sources:
- [test/LedgerHarness.py:36-162]()
- [test/ConfirmTests.py:42-90]()

## Unit Testing System

Ledger uses the Boost Test Framework for C++ unit tests, focusing on the core data structures and algorithms.

### Test Structure

Unit tests follow this structure:

1. **Test Fixture Definition** - Sets up and tears down the test environment
2. **Test Suite Declaration** - Groups related tests together
3. **Test Cases** - Individual tests for specific functionality
4. **Assertions** - Verify expected behavior

Example from `t_balance.cc`:

```cpp
// 1. Fixture definition
struct balance_fixture {
  balance_fixture() {
    times_initialize();
    amount_t::initialize();
    // Setup code...
  }
  ~balance_fixture() {
    // Teardown code...
  }
};

// 2. Test suite declaration
BOOST_FIXTURE_TEST_SUITE(balance, balance_fixture)

// 3. Test case
BOOST_AUTO_TEST_CASE(testConstructors) {
  balance_t b0;
  balance_t b1(1.00);
  // Test code...
  
  // 4. Assertions
  BOOST_CHECK_EQUAL(balance_t(), b0);
  BOOST_CHECK_NE(balance_t("0"), b0);
  // More assertions...
}

BOOST_AUTO_TEST_SUITE_END()
```

### Core Data Structures Tested

Unit tests cover fundamental data structures including:

| Data Structure | Purpose | Test File |
|----------------|---------|-----------|
| `amount_t` | Handles monetary amounts | [test/unit/t_amount.cc]() |
| `balance_t` | Manages collections of amounts | [test/unit/t_balance.cc]() |
| `commodity_t` | Represents currencies and commodities | [test/unit/t_commodity.cc]() |
| `expr_t` | Handles expression evaluation | [test/unit/t_expr.cc]() |
| `datetime_t` | Manages dates and times | [test/unit/t_times.cc]() |

Sources:
- [test/unit/t_amount.cc:12-934]()
- [test/unit/t_balance.cc:11-528]()
- [test/unit/t_commodity.cc:12-115]()
- [test/unit/t_expr.cc:14-334]()

## Regression Testing System

The regression testing system (`RegressTests.py`) runs Ledger commands on specific input files and verifies the output matches expected results.

```mermaid
classDiagram
    class RegressFile {
        +filename: Path
        +fd: File
        +transform_line(line): str
        +read_test(): Test
        +run_test(test): void
        +run_tests(): void
    }
    
    class Test {
        +command: str
        +output: List[str]
        +error: List[str]
        +exitcode: int
    }
    
    RegressFile --> Test: creates
    RegressFile --> LedgerHarness: uses
```

### Test File Format

Test files use a special format:

```
test <command>
<expected output lines>
end test
```

Example test file:

```
test bal --flat --no-total Account
         -700.67 NOK  Account:NOK
 $-700.6700000000000  Account:USD
end test
```

### Testing Process

1. The `RegressFile` class reads a test from a `.test` file
2. It extracts the command and expected output
3. It runs the command using `LedgerHarness`
4. It compares the actual output with the expected output
5. It reports success or failure

Sources:
- [test/RegressTests.py:39-197]()
- [test/regress/2329.test:1-84]()

## Documentation Tests

The documentation testing system (`DocTests.py`) ensures examples in the documentation are correct and working.

```mermaid
flowchart TD
    Start["DocTests.main()"]
    ParseDocs["Parse texinfo documentation"]
    FindExamples["Find examples with tokens"]
    ExtractCommands["Extract commands, expected output"]
    RunCommands["Run commands"]
    CompareOutput["Compare actual vs expected output"]
    Report["Report success/failure"]
    
    Start --> ParseDocs
    ParseDocs --> FindExamples
    FindExamples --> ExtractCommands
    ExtractCommands --> RunCommands
    RunCommands --> CompareOutput
    CompareOutput --> Report
```

### Example Identification

Examples in documentation are marked with special tokens:

```
@smallexample @c command:7F2A01C
$ ledger -f sample.dat balance
@end smallexample

@smallexample @c output:7F2A01C
        $-1  Expenses
         $1  Income
--------------------
         $0
@end smallexample
```

The system:
1. Parses the texinfo documentation
2. Extracts examples using pattern matching
3. Runs the commands and compares output
4. Reports success or failure

Sources:
- [test/DocTests.py:16-246]()

## Baseline Option Tests

The baseline testing system (`CheckBaselineTests.py`) verifies that all command-line options have corresponding tests.

### Test Coverage

Baseline tests:
- Are stored in `test/baseline` directory
- Follow naming convention `opt-<option-name>.test`
- Test the behavior of specific command-line options

Example baseline test for the `--average-lot-prices` option:

```
2019-01-01 * Opening balance
    Assets:Investments              1000.00 EUR
    Equity:Opening balance         -1000.00 EUR

2019-03-01 * Bought FOO
    Assets:Investments       2 FOO @ 150.00 EUR
    Assets:Investments              -300.00 EUR

test bal assets:investments --average-lot-prices
          520.00 EUR
  3 FOO {160.00 EUR}  Assets:Investments
end test
```

The system checks that all options documented in the code have corresponding baseline tests.

Sources:
- [test/CheckBaselineTests.py:13-51]()
- [test/baseline/opt-average-lot-prices.test:1-17]()

## Generation Tests

The generation testing system (`GenerateTests.py`) verifies Ledger's ability to generate and process random data.

```mermaid
flowchart TD
    Start["generation_test(seed)"]
    Generate["Run: ledger --seed=N generate"]
    Print["Run: ledger -f - print"]
    BalGen["Run: ledger -f - bal on generated data"]
    BalPrint["Run: ledger -f - bal on printed data"]
    Compare["Compare results"]
    Result["Return success/failure"]
    
    Start --> Generate
    Generate --> Print
    Print --> BalGen
    Print --> BalPrint
    BalGen --> Compare
    BalPrint --> Compare
    Compare --> Result
```

The generation test process:
1. Generate random Ledger data using a specific seed
2. Print the generated data
3. Run balance report on both the generated data and the printed data
4. Compare the results to ensure they match
5. Report success or failure

This testing ensures:
- The generation functionality works correctly
- The print functionality preserves all information
- The balance report works consistently

Sources:
- [test/GenerateTests.py:52-129]()

## Confirmation Tests

The confirmation testing system (`ConfirmTests.py`) ensures that reports are internally consistent.

```mermaid
flowchart TD
    Start["confirm_report(command)"]
    RegReport["Run register report"]
    BalReport["Run balance report"]
    CheckTotals["Check running totals in register"]
    CompareTotal["Compare final register total with balance"]
    Result["Return success/failure"]
    
    Start --> RegReport
    Start --> BalReport
    RegReport --> CheckTotals
    CheckTotals --> CompareTotal
    BalReport --> CompareTotal
    CompareTotal --> Result
```

The confirmation test process:
1. Run a register report and capture the output
2. For each line in the register report, check running totals
3. Run a balance report and capture the output
4. Compare the final total from register with balance report
5. Report success or failure

This testing ensures:
- The register report's running totals are accurate
- The register and balance reports are consistent with each other

Sources:
- [test/ConfirmTests.py:42-90]()

## Running Tests

### Running Regression Tests

```bash
python RegressTests.py -l path/to/ledger -s path/to/sourcepath path/to/testfile
# Or to run tests in parallel:
python RegressTests.py -l path/to/ledger -s path/to/sourcepath -j 4 path/to/testdirectory
```

### Running Documentation Tests

```bash
python DocTests.py -l path/to/ledger -f path/to/texinfo/file
```

### Checking Baseline Tests

```bash
python CheckBaselineTests.py -l path/to/ledger -s path/to/sourcepath
```

### Running Generation Tests

```bash
python GenerateTests.py -l path/to/ledger -s path/to/sourcepath
```

### Running Confirmation Tests

```bash
python ConfirmTests.py -l path/to/ledger -s path/to/sourcepath path/to/testfile
```

## Adding New Tests

### Adding Unit Tests

1. Create a new file in `test/unit` or add to an existing file
2. Define test fixtures if needed
3. Add test cases using `BOOST_AUTO_TEST_CASE`
4. Add assertions using `BOOST_CHECK_*` macros

### Adding Regression Tests

1. Create a new `.test` file
2. Add test commands and expected output following the format:
   ```
   test <command>
   <expected output>
   end test
   ```

### Adding Baseline Tests

1. Create a new file in `test/baseline` named `opt-<option-name>.test`
2. Add test data and tests for the specific option

## Conclusion

Ledger's testing framework provides comprehensive validation across multiple layers of the application. Each testing system targets specific aspects of functionality, ensuring that the codebase remains robust and reliable. For developers, this testing infrastructure provides confidence when making changes and helps maintain the high quality of the Ledger application.

---

