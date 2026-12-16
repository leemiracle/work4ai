<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Data-Science-For-Beginners · page 2 Core Data Science Concepts · fetched 2026-11-19 -->

# Core Data Science Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-Introduction/01-defining-data-science/README.md](1-Introduction/01-defining-data-science/README.md)
- [1-Introduction/01-defining-data-science/translations/README.es.md](1-Introduction/01-defining-data-science/translations/README.es.md)
- [1-Introduction/01-defining-data-science/translations/README.hi.md](1-Introduction/01-defining-data-science/translations/README.hi.md)
- [1-Introduction/01-defining-data-science/translations/README.nl.md](1-Introduction/01-defining-data-science/translations/README.nl.md)
- [1-Introduction/01-defining-data-science/translations/README.ru.md](1-Introduction/01-defining-data-science/translations/README.ru.md)
- [1-Introduction/01-defining-data-science/translations/assignment.nl.md](1-Introduction/01-defining-data-science/translations/assignment.nl.md)
- [1-Introduction/02-ethics/README.md](1-Introduction/02-ethics/README.md)
- [1-Introduction/02-ethics/translations/README.hi.md](1-Introduction/02-ethics/translations/README.hi.md)
- [1-Introduction/02-ethics/translations/README.ko.md](1-Introduction/02-ethics/translations/README.ko.md)
- [1-Introduction/02-ethics/translations/README.nl.md](1-Introduction/02-ethics/translations/README.nl.md)
- [1-Introduction/03-defining-data/README.md](1-Introduction/03-defining-data/README.md)
- [1-Introduction/04-stats-and-probability/README.md](1-Introduction/04-stats-and-probability/README.md)
- [1-Introduction/translations/README.es.md](1-Introduction/translations/README.es.md)
- [2-Working-With-Data/05-relational-databases/README.md](2-Working-With-Data/05-relational-databases/README.md)
- [2-Working-With-Data/05-relational-databases/translations/README.hi.md](2-Working-With-Data/05-relational-databases/translations/README.hi.md)
- [2-Working-With-Data/05-relational-databases/translations/README.ko.md](2-Working-With-Data/05-relational-databases/translations/README.ko.md)
- [2-Working-With-Data/06-non-relational/README.md](2-Working-With-Data/06-non-relational/README.md)
- [2-Working-With-Data/06-non-relational/translations/README.ko.md](2-Working-With-Data/06-non-relational/translations/README.ko.md)
- [2-Working-With-Data/07-python/README.md](2-Working-With-Data/07-python/README.md)
- [translations/README.nl.md](translations/README.nl.md)

</details>



This page provides an overview of the fundamental concepts in data science covered in the curriculum. It introduces the core definitions, processes, and principles that form the foundation of data science practice. For more detailed information on specific topics, refer to the child pages on [defining data science](#2.1), [ethics in data science](#2.2), [statistics and probability](#2.3), and [working with data](#2.4).

## What is Data Science?

Data science is an interdisciplinary field that uses scientific methods to extract knowledge and insights from structured and unstructured data, and applies knowledge and actionable insights from data across a broad range of application domains.

The key aspects of data science include:

- **Extracting knowledge** from data to understand patterns and build models
- Using **scientific methods** such as probability and statistics
- Producing **actionable insights** that can be applied to real-world scenarios
- Operating on both **structured and unstructured** data
- Requiring domain expertise in the **application area**

### Data Science Paradigms

```mermaid
flowchart LR
    A["Data Science Paradigms"] --> B["Empirical"]
    A --> C["Theoretical"]
    A --> D["Computational"]
    A --> E["Data-Driven"]
    
    B --> B1["Based on observations<br/>and experiment results"]
    C --> C1["Derived from existing<br/>scientific knowledge"]
    D --> D1["Discovered through<br/>computational experiments"]
    E --> E1["Found by analyzing<br/>relationships in data"]
    
    style A font-weight:bold
```

Sources: [1-Introduction/01-defining-data-science/README.md:35-39]()

### Related Fields

Data science intersects with numerous other disciplines, creating a rich ecosystem of related fields:

```mermaid
graph TD
    DS["Data Science"]
    DS --> DB["Databases"]
    DS --> BD["Big Data"]
    DS --> ML["Machine Learning"]
    DS --> AI["Artificial Intelligence"]
    DS --> VIS["Data Visualization"]
    
    DB --> DB1["Structured storage<br/>and retrieval of data"]
    BD --> BD1["Processing large-scale<br/>distributed datasets"]
    ML --> ML1["Building predictive<br/>models from data"]
    AI --> AI1["Systems that mimic<br/>human intelligence"]
    VIS --> VIS1["Communicating insights<br/>through visual representation"]
    
    style DS font-weight:bold
```

Sources: [1-Introduction/01-defining-data-science/README.md:41-66]()

## Types of Data

Data forms the foundation of data science work and comes in various forms. Understanding the different types of data is essential for proper analysis and processing.

### Data Classification

| Classification | Description | Examples |
|----------------|-------------|----------|
| **Raw Data** | Data in its initial state, unanalyzed and unorganized | Server logs, unprocessed sensor readings |
| **Quantitative Data** | Numerical observations that can be measured and used mathematically | Population figures, heights, temperatures |
| **Qualitative Data** | Categorical data that cannot be measured objectively | Customer preferences, colors, survey responses |
| **Structured Data** | Organized into rows and columns with consistent formatting | Relational database tables, spreadsheets |
| **Unstructured Data** | Cannot be easily categorized into rows or columns | Text files, videos, images |
| **Semi-structured Data** | Has some structure but doesn't conform to tabular format | JSON files, HTML documents, email messages |

Sources: [1-Introduction/03-defining-data/README.md:14-38]()

### Data Structure Comparison

```mermaid
graph TD
    A["Data Structures"] --> B["Structured"]
    A --> C["Semi-structured"]
    A --> D["Unstructured"]
    
    B --> B1["• Rows and columns<br/>• Fixed schema<br/>• SQL databases<br/>• Clear relationships"]
    C --> C1["• Hierarchical elements<br/>• Flexible schema<br/>• JSON/XML/CSV<br/>• Self-describing"]
    D --> D1["• No predetermined format<br/>• No schema<br/>• Text, images, audio<br/>• Requires processing to structure"]
    
    style A font-weight:bold
```

Sources: [1-Introduction/03-defining-data/README.md:24-38](), [1-Introduction/01-defining-data-science/README.md:68-76]()

## The Data Science Process

The data science workflow follows a series of steps from data acquisition to model development and communication of insights.

### Data Journey

```mermaid
flowchart LR
    A["Data Acquisition"] --> B["Data Storage"]
    B --> C["Data Processing"]
    C --> D["Visualization/Analysis"]
    D --> E["Model Building"]
    
    A --> A1["• IoT sensors<br/>• Surveys<br/>• APIs<br/>• Web scraping"]
    B --> B1["• Relational databases<br/>• NoSQL databases<br/>• Data lakes<br/>• File systems"]
    C --> C1["• Cleaning<br/>• Transformation<br/>• Feature extraction<br/>• Aggregation"]
    D --> D1["• Statistical analysis<br/>• Visualization<br/>• Pattern identification<br/>• Correlation analysis"]
    E --> E1["• Predictive modeling<br/>• Machine learning<br/>• Validation<br/>• Deployment"]
```

Sources: [1-Introduction/01-defining-data-science/README.md:96-126]()

## Foundational Mathematical Concepts

Statistics and probability form the mathematical backbone of data science, providing the tools to analyze data, test hypotheses, and make predictions.

### Key Statistical Concepts

| Concept | Description | Application |
|---------|-------------|-------------|
| **Mean, Median, Mode** | Measures of central tendency | Describe "typical" values in a dataset |
| **Variance, Standard Deviation** | Measures of dispersion | Quantify data spread and variability |
| **Quartiles, IQR** | Position measures | Identify data distribution and outliers |
| **Confidence Intervals** | Range estimates | Determine reliability of statistical estimates |
| **Hypothesis Testing** | Statistical inference | Test assumptions about data relationships |
| **Correlation** | Relationship measure | Quantify relationships between variables |
| **Probability Distributions** | Pattern of variable outcomes | Model uncertainty and random processes |

Sources: [1-Introduction/04-stats-and-probability/README.md:40-52, 58-62, 108-126, 197-226]()

### Normal Distribution and Probability

```mermaid
graph TD
    A["Probability & Statistics"] --> B["Random Variables"]
    A --> C["Distributions"]
    A --> D["Statistical Inference"]
    
    B --> B1["Discrete"]
    B --> B2["Continuous"]
    
    C --> C1["Normal Distribution"]
    C --> C2["Uniform Distribution"]
    C --> C3["Other Distributions"]
    
    D --> D1["Hypothesis Testing"]
    D --> D2["Confidence Intervals"]
    D --> D3["Correlation Analysis"]
    
    C1 --> C1a["Central Limit Theorem"]
    D1 --> D1a["t-tests, p-values"]
    
    style A font-weight:bold
```

Sources: [1-Introduction/04-stats-and-probability/README.md:14-40, 93-117, 165-190]()

## Working with Data

Data scientists use various tools and techniques to store, process, and analyze data, from databases to programming languages specialized for data manipulation.

### Data Storage Systems

```mermaid
graph TD
    A["Data Storage Systems"] --> B["Relational Databases"]
    A --> C["Non-Relational Databases"]
    A --> D["File-based Storage"]
    
    B --> B1["Tables with rows & columns"]
    B --> B2["SQL query language"]
    B --> B3["Primary & foreign keys"]
    
    C --> C1["Key-Value Stores"]
    C --> C2["Document Databases"]
    C --> C3["Graph Databases"]
    C --> C4["Columnar Databases"]
    
    D --> D1["Spreadsheets"]
    D --> D2["CSV/JSON/Parquet files"]
    D --> D3["Data Lakes"]
    
    style A font-weight:bold
```

Sources: [2-Working-With-Data/05-relational-databases/README.md:9-26, 59-89](), [2-Working-With-Data/06-non-relational/README.md:36-52]()

### Python Data Science Ecosystem

```mermaid
graph TD
    A["Python Data Science Ecosystem"] --> B["Core Libraries"]
    A --> C["Data Tasks"]
    
    B --> B1["pandas"]
    B --> B2["numpy"]
    B --> B3["matplotlib"]
    B --> B4["scipy"]
    
    C --> C1["Data Loading"]
    C --> C2["Data Manipulation"]
    C --> C3["Data Visualization"]
    C --> C4["Statistical Analysis"]
    
    B1 --> B1a["DataFrame & Series objects"]
    B2 --> B2a["Multi-dimensional arrays"]
    B3 --> B3a["Plotting and charts"]
    B4 --> B4a["Scientific computation"]
    
    C1 --> C1a["read_csv(), read_json()"]
    C2 --> C2a["filter, group, join, transform"]
    C3 --> C3a["plot(), scatter(), hist()"]
    C4 --> C4a["correlation, hypothesis testing"]
    
    style A font-weight:bold
```

Sources: [2-Working-With-Data/07-python/README.md:31-41, 51-195]()

### Pandas DataFrame Operations

```mermaid
flowchart LR
    A["DataFrame"] --> B["Reading Data"]
    A --> C["Selection"]
    A --> D["Filtering"]
    A --> E["Computation"]
    A --> F["Grouping"]
    A --> G["Visualization"]
    
    B --> B1["df = pd.read_csv()"]
    C --> C1["df['column']<br/>df[['col1', 'col2']]"]
    D --> D1["df[df['column'] > value]"]
    E --> E1["df['new_col'] = df['col'] * 2"]
    F --> F1["df.groupby('column').mean()"]
    G --> G1["df.plot()<br/>df.hist()"]
```

Sources: [2-Working-With-Data/07-python/README.md:130-183]()

## Ethical Considerations in Data Science

Ethics plays a crucial role in data science, guiding responsible practices in data collection, processing, and application.

### Ethical Principles

```mermaid
graph TD
    A["Data Ethics Principles"] --> B["Accountability"]
    A --> C["Transparency"]
    A --> D["Fairness"]
    A --> E["Privacy & Security"]
    A --> F["Reliability & Safety"]
    A --> G["Inclusiveness"]
    
    B --> B1["Taking responsibility<br/>for data operations"]
    C --> C1["Making data processes<br/>understandable"]
    D --> D1["Ensuring algorithms<br/>treat all people fairly"]
    E --> E1["Protecting personal data<br/>and user privacy"]
    F --> F1["Minimizing potential<br/>harms from AI systems"]
    G --> G1["Designing for diverse<br/>human needs"]
    
    style A font-weight:bold
```

Sources: [1-Introduction/02-ethics/README.md:54-61]()

### Ethical Challenges

| Challenge | Description | Key Questions |
|-----------|-------------|---------------|
| **Data Ownership** | Control and rights over data | Who owns the data? What rights do users have? |
| **Informed Consent** | User agreement with full understanding | Did users give permission? Did they understand the purpose? |
| **Data Privacy** | Protection of personal information | Is user data secure? Is anonymity preserved? |
| **Dataset Bias** | Non-representative data selection | Is the dataset diverse and inclusive? |
| **Algorithm Fairness** | Preventing discrimination in algorithms | Does the system discriminate against certain groups? |
| **Misrepresentation** | Deceptive reporting of data insights | Are we visualizing data honestly? |

Sources: [1-Introduction/02-ethics/README.md:76-173]()

## Digital Transformation with Data Science

Data science enables organizations to move from intuition-based to data-driven decision making, transforming business processes and creating new opportunities.

```mermaid
flowchart LR
    A["Traditional Process"] --> B["Digitalization"]
    B --> C["Data Analysis"]
    C --> D["Digital Transformation"]
    
    A --> A1["Manual, intuition-based<br/>decision making"]
    B --> B1["Converting processes<br/>to digital form"]
    C --> C1["Extracting insights<br/>from collected data"]
    D --> D1["Data-driven decisions<br/>& process improvements"]
```

Sources: [1-Introduction/01-defining-data-science/README.md:130-135]()

This overview provides a foundation for understanding the core concepts of data science. For more detailed information on specific topics, please refer to the child pages:

- [Defining Data Science](#2.1)
- [Ethics in Data Science](#2.2)
- [Statistics and Probability](#2.3)
- [Working with Data](#2.4)

---

