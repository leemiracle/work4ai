<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 9 Registry and Catalogues · fetched 2026-11-19 -->

# Registry and Catalogues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/_nopytest_tests.py](sktime/_nopytest_tests.py)
- [sktime/registry/__init__.py](sktime/registry/__init__.py)
- [sktime/registry/_base_classes.py](sktime/registry/_base_classes.py)
- [sktime/registry/_config.py](sktime/registry/_config.py)
- [sktime/registry/_craft.py](sktime/registry/_craft.py)
- [sktime/registry/_lookup.py](sktime/registry/_lookup.py)
- [sktime/registry/_lookup_sklearn.py](sktime/registry/_lookup_sklearn.py)
- [sktime/registry/_scitype.py](sktime/registry/_scitype.py)
- [sktime/registry/tests/test_craft.py](sktime/registry/tests/test_craft.py)
- [sktime/registry/tests/test_lookup.py](sktime/registry/tests/test_lookup.py)
- [sktime/registry/tests/test_scitype.py](sktime/registry/tests/test_scitype.py)
- [sktime/registry/tests/test_tags.py](sktime/registry/tests/test_tags.py)
- [sktime/utils/sklearn/__init__.py](sktime/utils/sklearn/__init__.py)
- [sktime/utils/sklearn/_adapt_df.py](sktime/utils/sklearn/_adapt_df.py)
- [sktime/utils/sklearn/_scitype.py](sktime/utils/sklearn/_scitype.py)
- [sktime/utils/sklearn/tests/__init__.py](sktime/utils/sklearn/tests/__init__.py)

</details>



The `sktime` registry and catalogue systems provide the infrastructure for object discovery, metadata management, and curated collections. The registry allows users and developers to programmatically list, filter, and inspect estimators based on their capabilities (tags) and interfaces (scitypes). The catalogue system builds upon this to organize collections of estimators and datasets, primarily for benchmarking and comparative evaluation.

## Estimator Registry

The registry is the central hub for discovering estimators and their metadata. It is built on three pillars: `scitype` (the interface type), `tags` (the capability metadata), and the `all_estimators` lookup utility.

### Scitype System
Every object in `sktime` is associated with a "scientific type" or `scitype`. This string identifier (e.g., `"forecaster"`, `"classifier"`, `"transformer"`) defines the unified interface the object adheres to [sktime/registry/_scitype.py:34-43](). The `scitype` utility function determines these types by inspecting the `object_type` tag or the class inheritance hierarchy [sktime/registry/_scitype.py:115-121]().

### Lookup and Discovery
The `all_estimators` function is the primary entry point for object discovery. It allows filtering by scitype and by specific tag values, such as finding all forecasters that can handle missing values [sktime/registry/_lookup.py:34-42](). The `all_tags` function can be used to retrieve all available tags for a given estimator type [sktime/registry/_lookup.py:8-10]().

### Registry Entities and Code Mapping

The following diagram maps the conceptual registry components to their implementation in the codebase.

#### Registry Discovery Flow
```mermaid
graph TD
    UserQuery["User Query"] -- "estimator_types='forecaster'" --> AllEstimators["all_estimators()"]
    UserQuery -- "filter_tags={'capability:missing_values': True}" --> AllEstimators
    AllEstimators --> GetBaseClassLookup["get_base_class_lookup()"]
    GetBaseClassLookup --> BASE_CLASS_REGISTER["BASE_CLASS_REGISTER (sktime.registry._base_classes)"]
    AllEstimators --> ESTIMATOR_TAG_REGISTER["ESTIMATOR_TAG_REGISTER (sktime.registry._tags)"]
    BASE_CLASS_REGISTER -- "Provides base classes for scitypes" --> AllEstimators
    AllEstimators -- "Crawls modules for classes" --> Results["List of (Name, Class)"]
```
Sources: [sktime/registry/_lookup.py:34-42](), [sktime/registry/_scitype.py:34-53](), [sktime/registry/_base_classes.py:1-26](), [sktime/registry/_tags.py:32]()

For details on tag definitions and scitype inference, see [Estimator Registry](#9.1).

---

## Catalogues and Benchmarking

The Catalogue system provides a framework for organizing curated collections of `sktime` objects. While the registry is an automated index of all available code, a `BaseCatalogue` is a manually or programmatically curated subset used for specific tasks like benchmarking or domain-specific applications.

### The BaseCatalogue Interface
A catalogue organizes entries into categories such as `dataset`, `forecaster`, `metric`, and `cv_splitter`.
*   **`_get()`**: Private method that returns a dictionary mapping categories to lists of specifications.
*   **`get(as_object=True)`**: Public method that resolves string specifications into live objects using the `craft` utility.

### Deserialization with Craft
The `craft` utility is essential for catalogues, allowing objects to be instantiated from string specifications (e.g., `"NaiveForecaster(strategy='last')"`) without explicit imports [sktime/registry/_craft.py:55-62](). It can also infer and retrieve necessary Python dependencies for a given specification using `deps()` [sktime/registry/_craft.py:8-9](), and generate import statements using `imports()` [sktime/registry/_craft.py:9](). The `craft` function supports both simple expressions and longer code blocks, with an optional `safe` mode to restrict execution to propositional expressions [sktime/registry/_craft.py:80-131]().

### Catalogue Architecture

This diagram shows how the Catalogue system bridges high-level collections to the underlying registry and instantiation logic.

#### Catalogue Resolution Logic
```mermaid
graph LR
    subgraph "Catalogue Space"
        BaseCatalogue["BaseCatalogue"] --> GetPrivate["_get()"]
        GetPrivate --> SpecsDict["Dict of Specifications (Strings/Dicts)"]
    end

    subgraph "Registry & Instantiation Space"
        Craft["craft(spec) (sktime.registry._craft)"]
        AllEstimators["all_estimators() (sktime.registry._lookup)"]
        AllSklearnEstimators["_all_sklearn_estimators() (sktime.registry._lookup_sklearn)"]
    end

    SpecsDict -- "Specification String" --> Craft
    Craft -- "Resolves class names" --> AllEstimators
    Craft -- "Resolves class names" --> AllSklearnEstimators
    Craft -- "Evaluates expression" --> InstantiatedObject["Instantiated Estimator/Object"]
```
Sources: [sktime/registry/_craft.py:55-62](), [sktime/registry/_craft.py:173-175](), [sktime/registry/_lookup.py:34]()

For details on creating custom catalogues and running benchmarks, see [Catalogues and Benchmarking](#9.2).

---

## Related Pages
- [Tag System](#2.3) — Deep dive into the metadata used by the registry.
- [Testing Framework](#2.4) — How `all_estimators` powers the contract testing suite.
- [Extension Templates](#11.4) — How to register new scitypes and tags.

Sources: [sktime/registry/__init__.py:1-43](), [docs/source/api_reference.rst:40-44]()

---

