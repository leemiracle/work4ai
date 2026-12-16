<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · page 6 Tutorials and Examples · fetched 2026-11-19 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nbs/10_tutorial.pets.ipynb](nbs/10_tutorial.pets.ipynb)
- [nbs/22_tutorial.imagenette.ipynb](nbs/22_tutorial.imagenette.ipynb)
- [nbs/23_tutorial.vision.ipynb](nbs/23_tutorial.vision.ipynb)
- [nbs/24_tutorial.image_sequence.ipynb](nbs/24_tutorial.image_sequence.ipynb)
- [nbs/24_tutorial.siamese.ipynb](nbs/24_tutorial.siamese.ipynb)
- [nbs/38_tutorial.text.ipynb](nbs/38_tutorial.text.ipynb)
- [nbs/39_tutorial.transformers.ipynb](nbs/39_tutorial.transformers.ipynb)
- [nbs/46_tutorial.collab.ipynb](nbs/46_tutorial.collab.ipynb)
- [nbs/50_tutorial.datablock.ipynb](nbs/50_tutorial.datablock.ipynb)
- [nbs/examples/migrating_pytorch_verbose.ipynb](nbs/examples/migrating_pytorch_verbose.ipynb)

</details>



This page provides an overview of the tutorials, example scripts, and course notebooks available in the `fastai` repository. These resources illustrate how to use the library across diverse machine learning domains, migrate from other frameworks like PyTorch or PyTorch Lightning, and leverage legacy or course materials.

For deep technical details, refer to the child pages:
- [Domain Tutorials](#6.1)
- [Example Scripts and Migration Guides](#6.2)
- [Course and Legacy Notebooks](#6.3)

---

## 6.1 Domain Tutorials

The domain tutorial notebooks demonstrate how to build, train, and evaluate deep learning models across computer vision, natural language processing, tabular data, collaborative filtering, and custom architectures such as Siamese networks or image sequences `[nbs/23_tutorial.vision.ipynb:1-2713]`, `[nbs/38_tutorial.text.ipynb:1-1407]`, `[nbs/46_tutorial.collab.ipynb:1-1073]`. They cover both high-level application functions and the mid-level `DataBlock` API `[nbs/50_tutorial.datablock.ipynb:1-2250]`.

For complete walkthroughs of specific domains, data augmentation pipelines, and architecture customization, see [Domain Tutorials](#6.1).

Title: "Domain Tutorial Code Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["VisionClassification"] --> B["TextSentimentAnalysis"]
        B --> C["CollaborativeFiltering"]
    end
    subgraph "Code_Entity_Space"
        D["ImageDataLoaders.from_name_func()"] --> E["TextDataLoaders.from_folder()"]
        E --> F["collab_learner()"]
        D --> G["vision_learner()"]
    end
    A --> D
    A --> G
    B --> E
    C --> F
```
Sources: [nbs/23_tutorial.vision.ipynb:1-2712](), [nbs/38_tutorial.text.ipynb:1-1406](), [nbs/46_tutorial.collab.ipynb:1-1072](), [nbs/50_tutorial.datablock.ipynb:1-2250]()

---

## 6.2 Example Scripts and Migration Guides

The repository supplies standalone training scripts and migration guides under `nbs/examples/` that assist developers transitioning from raw PyTorch or frameworks like PyTorch Lightning, Ignite, and Catalyst to `fastai`'s unified `Learner` and training loop `[nbs/examples/migrating_pytorch_verbose.ipynb:1-906]`.

For step-by-step code conversion details and standalone scripts, see [Example Scripts and Migration Guides](#6.2).

Title: "Migration and Example Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["RawPyTorchTraining"] --> B["FrameworkMigration"]
    end
    subgraph "Code_Entity_Space"
        C["torch.utils.data.DataLoader"] --> D["fastai.data.core.DataLoaders"]
        D --> E["fastai.learner.Learner"]
        E --> F["learn.fit_one_cycle()"]
    end
    A --> C
    C --> D
    D --> E
    E --> F
```
Sources: [nbs/examples/migrating_pytorch_verbose.ipynb:1-905]()

---

## 6.3 Course and Legacy Notebooks

Historical development notebooks, legacy course materials, and disabled experiment scripts reside in `dev_nbs/` and repository subdirectories. These notebooks record the evolution of the library, course lectures, and experimental implementations that preceded stable releases.

For an inventory of historical course materials and disabled scripts, see [Course and Legacy Notebooks](#6.3).

Title: "Course and Legacy Structure"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["CourseMaterials"] --> B["LegacyNotebooks"]
    end
    subgraph "Code_Entity_Space"
        C["dev_nbs/course"] --> D["DisabledScripts"]
    end
    A --> C
    B --> D
```
Sources: [nbs/24_tutorial.image_sequence.ipynb:1-2188]()

---

