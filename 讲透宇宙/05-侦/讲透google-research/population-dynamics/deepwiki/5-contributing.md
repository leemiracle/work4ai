<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/population-dynamics · page 5 Contributing · fetched 2026-11-24 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides guidelines and instructions for contributing to the Population Dynamics Foundation Model (PDFM) Embeddings project. It outlines the requirements, process, and best practices for making successful contributions to the codebase.

## Contribution Requirements

Before contributing to the PDFM project, there are several key requirements you need to be aware of:

### Contributor License Agreement

All contributions to the PDFM project must be accompanied by a Contributor License Agreement (CLA). This legal document establishes that you are entitled to contribute the code/documentation to the project and are willing to have it used in distributions and derivative works.

Key points about the CLA:
- You must sign the CLA at https://cla.developers.google.com/
- If you've already submitted a CLA for another Google project, you likely don't need to sign it again
- The CLA gives permission to use and redistribute your contributions as part of the project

Sources: [CONTRIBUTING.md:6-16]()

### Code Reviews

All submissions to the PDFM project, including those from project members, require review. The project uses GitHub pull requests for this purpose.

Sources: [CONTRIBUTING.md:18-23]()

### Community Guidelines

This project follows Google's Open Source Community Guidelines. All contributors are expected to adhere to these guidelines when participating in the project.

Sources: [CONTRIBUTING.md:25-28]()

## Contribution Process

The following diagram illustrates the standard contribution workflow for the PDFM project:

### Contribution Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Submit Pull Request"]
    D --> E["Code Review"]
    E --> F{"Approved?"}
    F -->|"Yes"| G["Merge to main"]
    F -->|"No"| H["Address Feedback"]
    H --> E
    Z["Sign CLA"] --> D
```

Sources: [CONTRIBUTING.md:1-28]()

## Types of Contributions

The PDFM project welcomes several types of contributions that map to specific components of the codebase:

```mermaid
flowchart TD
    C1["Notebook Contributions"] --> N["Demo Notebooks"]
    C2["Benchmark Data Contributions"] --> D["Benchmark Datasets"]
    C3["Documentation Improvements"] --> DC["Documentation Files"]
    C4["Bug Fixes"] --> E["Core PDFM Code"]
    
    N --> N1["pdfm_nowcasting.ipynb"]
    N --> N2["pdfm_superresolution_and_imputation.ipynb"]
    N --> N3["pdfm_timesfm_forecasting_final.ipynb"]
    N --> N4["pdfm_earth_engine.ipynb"]
    
    D --> D1["conus27.csv"]
    D --> D2["county_unemployment.csv"]
    D --> D3["zcta_poverty.csv"]
```

### Demo Notebook Contributions

The repository contains several demonstration notebooks that showcase different applications of PDFM Embeddings:

| Notebook Filename | Purpose |
|-------------------|---------|
| `pdfm_nowcasting.ipynb` | Demonstrates county-level prediction using PDFM Embeddings |
| `pdfm_superresolution_and_imputation.ipynb` | Shows how to enhance spatial resolution from county to ZIP level |
| `pdfm_timesfm_forecasting_final.ipynb` | Illustrates temporal prediction with PDFM Embeddings |
| `pdfm_earth_engine.ipynb` | Showcases integration with Google Earth Engine for geospatial analysis |

Contributions that improve these notebooks or create new demonstrations are welcome.

### Benchmark Dataset Contributions

The repository includes benchmark datasets used for evaluation:

| Dataset Filename | Purpose |
|------------------|---------|
| `conus27.csv` | Used for interpolation, superresolution, and extrapolation tasks |
| `county_unemployment.csv` | County-level unemployment data from 1990-2024 |
| `zcta_poverty.csv` | ZIP Code Tabulation Area poverty estimates from 2011-2022 |

Contributions that enhance existing benchmark datasets or add new ones are valuable.

### Documentation Improvements

Documentation is essential for the project's usability. Contributions that:
- Improve clarity or coverage of existing documentation
- Fix errors or outdated information
- Add tutorials or usage examples

are highly appreciated.

### Bug Fixes

Bug fixes for any part of the codebase are valuable contributions. When submitting a bug fix, please include:
- A clear description of the bug
- Steps to reproduce the issue
- Your solution approach

## Contribution Best Practices

To ensure your contributions are accepted smoothly:

1. **Test thoroughly**: Verify your changes work as expected
2. **Follow existing coding styles**: Maintain consistency with the codebase
3. **Document your changes**: Update or add documentation as needed
4. **Keep changes focused**: Address one issue per pull request
5. **Provide context**: Explain the rationale behind your changes
6. **Be responsive**: Address review feedback promptly

## License Information

The PDFM project is licensed under the Apache License 2.0. By contributing to the project, you agree that your contributions will be licensed under the same license.

```mermaid
flowchart TD
    A["Contribution"] --> B["CLA Signature"]
    B --> C["Apache License 2.0"]
    C --> D["Terms for Distribution"]
    C --> E["Terms for Modification"]
    C --> F["Attribution Requirements"]
    
    subgraph "Key License Provisions"
        D
        E
        F
        G["Patent Grant"]
        H["Redistribution Requirements"]
    end
```

Sources: [LICENSE:1-201]()

## Getting Help

If you have questions about contributing that aren't covered in this guide:

1. Check existing GitHub issues to see if your question has been addressed
2. Open a new issue with the "question" label
3. Be specific about what you're trying to contribute and where you need guidance

By following these guidelines, you can help improve the PDFM project for everyone in the research and practitioner community.