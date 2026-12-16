<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/tushare · page 6 Developer Information · fetched 2026-11-12 -->

# Developer Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [issues/from_email.txt](issues/from_email.txt)
- [issues/from_sns.txt](issues/from_sns.txt)
- [test/classifying_test.py](test/classifying_test.py)
- [test/macro_test.py](test/macro_test.py)
- [test/news_test.py](test/news_test.py)
- [test/storing_test.py](test/storing_test.py)
- [test/trading_test.py](test/trading_test.py)
- [test_unittest.py](test_unittest.py)

</details>



This document provides essential information for developers who want to understand, extend, or contribute to the TuShare codebase. It covers development environment setup, testing procedures, and architectural considerations. For information on common issues and their solutions, see [Common Issues and Troubleshooting](#6.1). For details on the testing framework, see [Testing Framework](#6.2).

## Development Environment Setup

Setting up a development environment for TuShare requires installing the necessary dependencies and configuring the project correctly.

### Prerequisites

TuShare requires the following major dependencies:

- Python (2.7, 3.4+)
- NumPy
- pandas
- lxml
- requests
- matplotlib (for visualization functions)
- pytesseract (for image processing)

### Installation for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/waditu/tushare.git
   cd tushare
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install in development mode:
   ```bash
   python setup.py develop
   ```

This allows you to modify the source code and have changes immediately reflected without reinstallation.

Sources: [.travis.yml:9-28]()

## Continuous Integration

TuShare uses Travis CI for continuous integration to ensure code quality and compatibility across Python versions.

### Travis CI Configuration

The CI process:
1. Sets up environment with Python 2.7 or 3.4
2. Installs Miniconda for dependency management
3. Installs required dependencies
4. Runs the test suite

```mermaid
flowchart TD
    A["Git Push"] --> B["Travis CI Triggered"]
    B --> C["Environment Setup"]
    C --> D["Install Dependencies"]
    D --> E["Run Tests"]
    E --> F{Tests Pass?}
    F -->|Yes| G["Build Success"]
    F -->|No| H["Build Failure"]
```

Sources: [.travis.yml:1-32]()

## Code Organization

The TuShare codebase is organized into modules that correspond to different types of financial data and functionality.

```mermaid
flowchart TD
    API["__init__.py
    API Surface"] --> Stock["Stock Data Modules"]
    API --> Alternative["Alternative Markets
    Modules"]
    API --> Utilities["Utility Modules"]
    API --> Premium["Premium Services"]
    
    Stock --> Trading["trading.py
    Market Data"]
    Stock --> Fundamental["fundamental.py
    Financial Data"]
    Stock --> Reference["reference.py
    Reference Data"]
    Stock --> Classifying["classifying.py
    Stock Classification"]
    Stock --> MacroEcon["macro.py
    Macroeconomic Data"]
    Stock --> Billboard["billboard.py
    Top Lists"]
    Stock --> News["newsevent.py
    News & Events"]
    
    Alternative --> Futures["futures/*.py
    Futures Markets"]
    Alternative --> Fund["fund/*.py
    Fund NAV"]
    Alternative --> Crypto["crypto/*.py
    Cryptocurrency"]
    
    Utilities --> DateUtils["dateu.py
    Date Utilities"]
    Utilities --> NetUtils["netbase.py
    Network Utilities"]
    Utilities --> TokenMgmt["upass.py
    Token Management"]
    
    Premium --> ProAPI["data_pro.py
    Pro API"]
    Premium --> TraderAPI["trader/*.py
    Trading API"]
```

Each module typically follows a consistent pattern:
- Constants and configuration in a `cons.py` file
- Data retrieval functions that return pandas DataFrames
- Utility functions specific to that domain

Sources: [test/trading_test.py:1-43](), [test/classifying_test.py:1-51](), [test/macro_test.py:1-50](), [test/news_test.py:1-38]()

## Testing Framework

TuShare uses Python's standard `unittest` framework for testing. Tests are organized by module, with each module having corresponding test files.

### Test Structure

```mermaid
flowchart TD
    MainTest["test_unittest.py
    Main Test Runner"] --> ModuleTests["Module-Specific Tests"]
    
    ModuleTests --> TradingTest["trading_test.py
    Stock Trading Tests"]
    ModuleTests --> ClassifyingTest["classifying_test.py
    Classification Tests"]
    ModuleTests --> MacroTest["macro_test.py
    Macroeconomic Tests"]
    ModuleTests --> NewsTest["news_test.py
    News & Events Tests"]
    ModuleTests --> StoringTest["storing_test.py
    Data Storage Tests"]
```

### Running Tests

To run the entire test suite:
```bash
python test_unittest.py
```

To run tests for a specific module:
```bash
python -m unittest test.trading_test
```

### Test Case Example

Each test module typically follows this pattern:
1. Import the module to be tested
2. Define a test class that inherits from `unittest.TestCase`
3. Define test methods that call TuShare functions with test parameters
4. Use assertions to verify expected behavior

Sources: [test_unittest.py:1-25](), [test/trading_test.py:1-43](), [test/classifying_test.py:1-51]()

## Data Storage Implementations

TuShare supports multiple data storage options, which developers should understand when extending functionality.

```mermaid
flowchart TD
    Data["TuShare Data
    (pandas DataFrame)"] --> FileFormats["File Storage Formats"]
    Data --> Databases["Database Storage"]
    
    FileFormats --> CSV["CSV Files
    df.to_csv()"]
    FileFormats --> Excel["Excel Files
    df.to_excel()"]
    FileFormats --> HDF["HDF5 Files
    df.to_hdf()"]
    FileFormats --> JSON["JSON Files
    df.to_json()"]
    
    Databases --> SQL["SQL Databases
    df.to_sql()"]
    Databases --> NoSQL["NoSQL (MongoDB)
    JSON Conversion"]
```

Example integrations for each storage type are provided in the `storing_test.py` file, which serves as a reference for developers implementing custom storage solutions.

Sources: [test/storing_test.py:1-61]()

## Data Flow Architecture

Understanding the data flow within TuShare is crucial for developers extending the system or adding new data sources.

```mermaid
flowchart LR
    User["User/Developer
    Code"] --> API["TuShare API
    Function Calls"]
    API --> Validation["Parameter
    Validation"]
    Validation --> Request["HTTP Request
    Formation"]
    Request --> ExternalAPI["External Data
    Source API"]
    ExternalAPI --> Response["Response
    Processing"]
    Response --> Parsing["Data Parsing &
    Transformation"]
    Parsing --> DataFrame["pandas DataFrame
    Construction"]
    DataFrame --> Storage["Optional Storage
    to File/DB"]
    DataFrame --> Return["Return Data
    to User"]
```

Most TuShare modules follow this standard data flow pattern, with variations in the specific external APIs used and the data transformation logic.

Sources: [test/trading_test.py:1-43](), [test/classifying_test.py:1-51](), [test/macro_test.py:1-50]()

## Common Development Challenges

Based on the issue tracking files, developers commonly encounter these challenges:

| Challenge | Description | Solution Approach |
|-----------|-------------|------------------|
| External API Changes | External data sources may change their API structure | Monitor for failures and update parsing logic |
| Data Format Inconsistencies | Some stock data may have inconsistent formats | Implement robust error handling and data validation |
| Performance Issues | Large data retrievals can be slow | Implement caching or batch processing |
| Authentication Issues | Some APIs require tokens or authentication | Use the upass module for token management |
| Historical Data Gaps | Historical data may have missing periods | Implement fallback data sources or data interpolation |

Sources: [issues/from_sns.txt:1-49](), [issues/from_email.txt:1-44]()

## Contributing Guidelines

When contributing to TuShare, please follow these practices:

1. **Testing**: Add tests for new functionality or fixes
2. **Documentation**: Update docstrings and comments for new or modified functions
3. **Code Style**: Follow the existing code style conventions
4. **Backward Compatibility**: Maintain backward compatibility where possible
5. **Error Handling**: Implement proper error handling and user feedback

## Extending TuShare

To add a new data source or functionality to TuShare:

1. Identify which module the new functionality belongs to
2. Study the existing functions in that module as templates
3. Create necessary constants in the module's `cons.py` file
4. Implement data retrieval function(s) following the standard pattern:
   - Parameter validation
   - URL/request formation
   - Data retrieval
   - Data transformation to pandas DataFrame
5. Add appropriate error handling
6. Write tests for the new functionality

```mermaid
flowchart TD
    Start["Identify New
    Data Source"] --> ExistingModule{"Fits Existing
    Module?"}
    
    ExistingModule -->|Yes| ExtendModule["Extend Existing
    Module"]
    ExistingModule -->|No| CreateModule["Create New
    Module"]
    
    ExtendModule --> Constants["Define Constants
    in cons.py"]
    CreateModule --> Constants
    
    Constants --> Functions["Implement Data
    Retrieval Functions"]
    Functions --> Tests["Write Unit Tests"]
    Tests --> Documentation["Add Documentation"]
    Documentation --> PR["Submit Pull
    Request"]
```

Developers should reference the existing modules in TuShare as templates when implementing new functionality, as they provide good examples of the standard patterns and practices used in the codebase.

Sources: [test/trading_test.py:1-43](), [test/classifying_test.py:1-51](), [test/macro_test.py:1-50]()

---

