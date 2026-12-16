<!-- source: DeepWiki mcp.deepwiki.com · repo academic/awesome-datascience · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/action.yml](.github/workflows/action.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OWNERS](OWNERS)
- [README.md](README.md)

</details>



This page defines key terms used within the `academic/awesome-datascience` repository and related data science concepts. It aims to clarify terminology for contributors and users, providing context and linking to relevant code or documentation where applicable.

## Repository-Specific Terms

### Awesome List
An "awesome list" is a curated collection of links to resources on a specific topic. This repository, "Awesome Data Science," is an example of such a list, focusing on data science resources [README.md:3-3](). These lists typically follow a common format and are often maintained by a community.

### Entry Format
The `entry format` refers to the standardized way resources are listed within the `README.md` file. Each entry typically follows the pattern: `[Name](URL) - Short description.` [CONTRIBUTING.md:23-23](). Guidelines for entries include keeping descriptions short, using title case for link text, and avoiding marketing language [CONTRIBUTING.md:26-29]().

### Tip Requirement
The `tip requirement` is a mandatory field in the Pull Request template for contributions. It asks contributors to specify a "tip model" for closed-source or service entries [CONTRIBUTING.md:45-45](). This is related to the project's funding and sponsorship model [FUNDING.yml:1-4]().

### Link Checker
A `link checker` is an automated tool used to verify the validity of URLs within the repository. This project uses `academic/link-checker@v1` as a GitHub Action to ensure all links in `README.md` are functional [action.yml:12-12](). The checker generates a `link-check-results.md` report [action.yml:15-15]().

### `workflow_dispatch`
`workflow_dispatch` is a GitHub Actions event trigger that allows manual execution of a workflow [action.yml:3-3](). In this repository, it enables maintainers to manually run the link checking workflow [action.yml:3-3]().

### `awesome_bot`
`awesome_bot` is a Ruby gem historically used for checking links in awesome lists. While this repository has transitioned to a GitHub Action for link checking, `awesome_bot` represents a common tool in the "awesome list" ecosystem for maintaining link hygiene.

### `OWNERS` Approvers/Reviewers
The `OWNERS` file specifies individuals or teams responsible for reviewing and approving changes to the codebase [OWNERS:1-6](). `reviewers` are individuals who provide feedback on pull requests, while `approvers` have the authority to merge changes into the main branch [OWNERS:2-6](). In this repository, `hmert` is listed as both a reviewer and an approver [OWNERS:3-6]().

### `CNAME`
The `CNAME` file is used to configure a custom domain for GitHub Pages. In this project, it would typically point to `awesome-datascience.academic.io`, enabling the repository's content to be served under a custom URL.

## Data Science Domain-Specific Terms

### Model Context Protocol (MCP)
The Model Context Protocol (MCP) refers to a standard or approach for managing and exchanging context information for models, particularly relevant in the context of agents and LLM-era tooling. It's mentioned in the context of "Agents and LLM-Era Tooling" [README.md:36-36]().

### MLOps
MLOps (Machine Learning Operations) is a set of practices that aims to deploy and maintain machine learning models in production reliably and efficiently. It encompasses aspects like model evaluation, monitoring, and deployment. The repository includes a section on "Model Evaluation & Monitoring" [README.md:52-53](), which is a core component of MLOps.

### Feature Store
A `feature store` is a centralized repository for machine learning features. It allows data scientists to define, store, and serve features consistently across different models and applications, both for training and inference.

### Supervised Learning
`Supervised learning` is a type of machine learning where an algorithm learns from labeled training data. The algorithm is provided with input data and corresponding correct output, and it learns a mapping function from the input to the output. This is a sub-section under "Algorithms" [README.md:46-46]().

### Unsupervised Learning
`Unsupervised learning` is a type of machine learning where an algorithm learns from unlabeled data. The goal is to find hidden patterns or structures in the input data without any explicit guidance. This is a sub-section under "Algorithms" [README.md:47-47]().

### Reinforcement Learning
`Reinforcement learning` is an area of machine learning concerned with how intelligent agents ought to take actions in an environment to maximize the notion of cumulative reward. It involves learning through trial and error. This is a sub-section under "Algorithms" [README.md:49-49]().

### Generative Adversarial Network (GAN)
A `Generative Adversarial Network (GAN)` is a class of machine learning frameworks where two neural networks (a generator and a discriminator) compete against each other in a zero-sum game. The generator tries to produce realistic data, while the discriminator tries to distinguish between real and generated data. GANs are a type of "Deep Learning Architecture" [README.md:51-51]().

### Transformer
A `transformer` is a deep learning model introduced in 2017, primarily used in natural language processing (NLP) tasks. It relies on a self-attention mechanism to weigh the importance of different parts of the input data. Transformers are a type of "Deep Learning Architecture" [README.md:51-51]().

## Workflow Diagram: Link Checking Process

```mermaid
graph TD
    A[Contributor Creates PR] --> B{PR Template Checklist};
    B -- "Completes" --> C[PR Merged];
    B -- "Fails 'Link works' check" --> D[Link Checker Workflow Triggered];
    D -- "Manual Trigger" --> E[workflow_dispatch];
    E --> F[GitHub Actions Runner];
    F -- "Uses" --> G["academic/link-checker@v1"];
    G -- "Scans" --> H[README.md];
    H -- "Checks URLs" --> I[External Websites];
    G -- "Generates" --> J[link-check-results.md];
    J --> K[Upload report artifact];
    K --> L[Report Available];
    L -- "Review and Fix" --> A;
```
Sources:
- [CONTRIBUTING.md:42-42]()
- [action.yml:3-3]()
- [action.yml:12-12]()
- [action.yml:15-15]()
- [action.yml:18-23]()
- [README.md:1-1296]()

## Content Organization Diagram: README.md Structure

```mermaid
graph TD
    A["README.md"] --> B["What is Data Science?"];
    A --> C["Where do I Start?"];
    A --> D["Agents"];
    A --> E["Training Resources"];
    E --> E1["Tutorials"];
    E --> E2["Free Courses"];
    E --> E3["MOOCs"];
    E --> E4["Intensive Programs"];
    E --> E5["Colleges"];
    A --> F["The Data Science Toolbox"];
    F --> F1["Algorithms"];
    F1 --> F1a["Supervised Learning"];
    F1 --> F1b["Unsupervised Learning"];
    F1 --> F1c["Semi-Supervised Learning"];
    F1 --> F1d["Reinforcement Learning"];
    F1 --> F1e["Data Mining Algorithms"];
    F1 --> F1f["Deep Learning Architectures"];
    F --> F2["General Machine Learning Packages"];
    F --> F3["Model Evaluation & Monitoring"];
    F --> F4["Deep Learning Packages"];
    F4 --> F4a["PyTorch Ecosystem"];
    F4 --> F4b["TensorFlow Ecosystem"];
    F4 --> F4c["Keras Ecosystem"];
    F --> F5["Visualization Tools"];
    F --> F6["Miscellaneous Tools"];
    A --> G["Literature and Media"];
    G --> G1["Books"];
    G --> G2["Journals, Publications, and Magazines"];
    G --> G3["Newsletters"];
    G --> G4["Bloggers"];
    G --> G5["Presentations"];
    G --> G6["Podcasts"];
    G --> G7["YouTube Videos & Channels"];
    A --> H["Socialize"];
    H --> H1["Facebook Accounts"];
    H --> H2["Twitter Accounts"];
    H --> H3["Telegram Channels"];
    H --> H4["Slack Communities"];
    H --> H5["GitHub Groups"];
    H --> H6["Data Science Competitions"];
    A --> I["Fun"];
    I --> I1["Infographics"];
    I --> I2["Datasets"];
    I --> I3["Comics"];
    A --> J["Other Awesome Lists"];
    J --> J1["Hobby"];
```
Sources:
- [README.md:32-83]()