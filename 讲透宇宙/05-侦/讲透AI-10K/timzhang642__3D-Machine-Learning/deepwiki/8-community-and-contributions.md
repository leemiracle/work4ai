<!-- source: DeepWiki mcp.deepwiki.com · repo timzhang642/3D-Machine-Learning · page 8 Community and Contributions · fetched 2026-11-19 -->

# Community and Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document outlines how to engage with the 3D Machine Learning repository and community. This repository serves as a comprehensive collection of resources for researchers and practitioners in the field of 3D Machine Learning, providing curated lists of papers, datasets, code implementations, and learning materials.

## Repository Purpose and Structure

The 3D Machine Learning repository functions as a centralized knowledge base where researchers and practitioners can discover resources related to different aspects of 3D machine learning. Understanding the repository structure is essential for effective contributions.

```mermaid
graph TD
    subgraph "Repository Structure"
        Readme["README.md (Main Resource Catalog)"]
        Readme --> ResourceTypes["Resource Categories"]
        Readme --> RepresentationIcons["3D Representation Icons"]
        
        ResourceTypes --> Courses["Courses & Learning Resources"]
        ResourceTypes --> Datasets["3D Datasets"]
        ResourceTypes --> ResearchTasks["Research Tasks"]
        
        Datasets --> Models["3D Models"]
        Datasets --> Scenes["3D Scenes"]
        
        ResearchTasks --> Task1["3D Pose Estimation"]
        ResearchTasks --> Task2["Object Classification"]
        ResearchTasks --> Task3["Multiple Objects Detection"]
        ResearchTasks --> Task4["Segmentation"]
        ResearchTasks --> Task5["3D Synthesis"]
        ResearchTasks --> Task6["Material Analysis"]
        ResearchTasks --> Task7["Style Transfer"]
        ResearchTasks --> Task8["Scene Synthesis"]
        ResearchTasks --> Task9["Scene Understanding"]
        
        RepresentationIcons --> Icon1["Multi-view Images"]
        RepresentationIcons --> Icon2["Volumetric"]
        RepresentationIcons --> Icon3["Point Cloud"]
        RepresentationIcons --> Icon4["Polygonal Mesh"]
        RepresentationIcons --> Icon5["Primitive-based"]
    end
```

Sources: [README.md:3-38]()

## How to Contribute

The repository welcomes contributions from the community to keep the resource collection up-to-date and comprehensive. Contributions can be made either through pull requests or by opening issues.

```mermaid
flowchart TD
    subgraph "Contribution Workflow"
        A["Contributor"] --> B["Choose Contribution Type"]
        B --> C["Pull Request (Direct Changes)"]
        B --> D["Issue (Suggestions)"]
        
        C --> E["Fork Repository"]
        E --> F["Make Changes to README.md"]
        F --> G["Create Pull Request"]
        G --> H["Maintainer Review"]
        
        D --> I["Open Issue on GitHub"]
        I --> J["Describe Resource to Add"]
        J --> K["Maintainer Implementation"]
        
        H --> L["Merged to Main Repository"]
        K --> L
    end
```

Sources: [README.md:14-15]()

### Contribution Guidelines

When adding new content to the repository, follow these formatting conventions to maintain consistency:

#### 3D Representation Icons

The repository uses specific icons to denote different 3D representation methods:

| Icon | Representation Type |
|------|---------------------|
| :camera: | Multi-view Images |
| :space_invader: | Volumetric |
| :game_die: | Point Cloud |
| :gem: | Polygonal Mesh |
| :pill: | Primitive-based |

Sources: [README.md:5-10]()

#### Adding Research Papers

When adding a new research paper, include:

1. Title with appropriate 3D representation icons and publication year in bold
2. Link to the paper using markdown format
3. Link to code repository if available
4. Representative image with proper formatting

Example format:
```markdown
:game_die: <b>PointNet: Deep Learning on Point Sets for 3D Classification and Segmentation (2017)</b> [[Paper]](http://stanford.edu/~rqi/pointnet/) [[Code]](https://github.com/charlesq34/pointnet)
<p align="center"><img width="40%" src="https://web.stanford.edu/~rqi/papers/pointnet.png" /></p>
```

Sources: [README.md:332-334]()

#### Adding Datasets

When adding a new dataset, include:

1. Name with year in bold
2. Link to the dataset
3. Brief description of the dataset's key features
4. Representative image

Example format:
```markdown
<b>ShapeNet (2015)</b> [[Link]](https://www.shapenet.org/)
<br>3Million+ models and 4K+ categories. A dataset that is large in scale, well organized and richly annotated.
<br>ShapeNetCore [[Link]](http://shapenet.cs.stanford.edu/shrec16/): 51300 models for 55 categories.
<p align="center"><img width="50%" src="http://msavva.github.io/files/shapenet.png" /></p>
```

Sources: [README.md:91-94]()

## Community Engagement

The 3D Machine Learning community extends beyond GitHub through a Slack workspace where researchers and practitioners can connect, collaborate, and share knowledge.

```mermaid
graph TD
    subgraph "Community Ecosystem"
        A["3D Machine Learning Community"] --> B["GitHub Repository"]
        A --> C["Slack Workspace"]
        
        B --> D["Resource Curation"]
        B --> E["Issue Discussions"]
        B --> F["Pull Request Collaborations"]
        
        C --> G["Research Discussions"]
        C --> H["Knowledge Sharing"]
        C --> I["Collaboration Opportunities"]
        C --> J["Question & Answers"]
    end
```

To join the Slack community:
1. Use the invitation link provided in the README
2. Introduce yourself and your interests in the introduction channel
3. Participate in relevant discussions to advance the field collaboratively

Sources: [README.md:17-18]()

## Keeping Current with Related Resources

The repository provides a link to Connected Papers, a tool that helps researchers explore related papers and their relationships in a graph representation, aiding literature discovery and understanding paper connections.

Sources: [README.md:12]()

## Contribution Best Practices

To ensure high-quality contributions that benefit the entire community:

1. **Verify sources**: Ensure all links to papers, code, and datasets are valid and point to original sources
2. **Provide context**: Include brief descriptions that highlight key innovations or features
3. **Select representative images**: Choose images that clearly convey the main idea of the paper or dataset
4. **Maintain categorization**: Place new entries in the appropriate section based on the taxonomy
5. **Avoid duplicates**: Check if the resource already exists in the repository
6. **Update outdated information**: If you notice broken links or outdated information, submit corrections

These practices help maintain the repository as a valuable resource for the 3D Machine Learning community.

Sources: [README.md:3-15]()