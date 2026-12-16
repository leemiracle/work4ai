<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 3 ML Framework Integration · fetched 2026-11-13 -->

# ML Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/requirements.txt](dev/requirements.txt)
- [dev/update_ml_package_versions.py](dev/update_ml_package_versions.py)
- [dev/update_requirements.py](dev/update_requirements.py)
- [docs/api_reference/source/conf.py](docs/api_reference/source/conf.py)
- [docs/api_reference/source/testcode_block.py](docs/api_reference/source/testcode_block.py)
- [mlflow/__init__.py](mlflow/__init__.py)
- [mlflow/catboost/__init__.py](mlflow/catboost/__init__.py)
- [mlflow/h2o/__init__.py](mlflow/h2o/__init__.py)
- [mlflow/lightgbm/__init__.py](mlflow/lightgbm/__init__.py)
- [mlflow/ml-package-versions.yml](mlflow/ml-package-versions.yml)
- [mlflow/ml_package_versions.py](mlflow/ml_package_versions.py)
- [mlflow/onnx/__init__.py](mlflow/onnx/__init__.py)
- [mlflow/paddle/__init__.py](mlflow/paddle/__init__.py)
- [mlflow/pmdarima/__init__.py](mlflow/pmdarima/__init__.py)
- [mlflow/prophet/__init__.py](mlflow/prophet/__init__.py)
- [mlflow/sentence_transformers/__init__.py](mlflow/sentence_transformers/__init__.py)
- [mlflow/sklearn/__init__.py](mlflow/sklearn/__init__.py)
- [mlflow/spacy/__init__.py](mlflow/spacy/__init__.py)
- [mlflow/statsmodels/__init__.py](mlflow/statsmodels/__init__.py)
- [mlflow/tracking/fluent.py](mlflow/tracking/fluent.py)
- [mlflow/xgboost/__init__.py](mlflow/xgboost/__init__.py)
- [requirements/core-requirements.yaml](requirements/core-requirements.yaml)
- [requirements/doc-requirements.txt](requirements/doc-requirements.txt)
- [requirements/extra-ml-requirements.txt](requirements/extra-ml-requirements.txt)
- [requirements/gateway-requirements.yaml](requirements/gateway-requirements.yaml)
- [requirements/skinny-requirements.yaml](requirements/skinny-requirements.yaml)
- [requirements/tracing-requirements.yaml](requirements/tracing-requirements.yaml)
- [tests/autologging/test_autologging_utils.py](tests/autologging/test_autologging_utils.py)
- [tests/catboost/test_catboost_model_export.py](tests/catboost/test_catboost_model_export.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/h2o/test_h2o_model_export.py](tests/h2o/test_h2o_model_export.py)
- [tests/lightgbm/test_lightgbm_model_export.py](tests/lightgbm/test_lightgbm_model_export.py)
- [tests/onnx/test_onnx_model_export.py](tests/onnx/test_onnx_model_export.py)
- [tests/paddle/test_paddle_model_export.py](tests/paddle/test_paddle_model_export.py)
- [tests/sentence_transformers/test_sentence_transformers_model_export.py](tests/sentence_transformers/test_sentence_transformers_model_export.py)
- [tests/sklearn/test_sklearn_model_export.py](tests/sklearn/test_sklearn_model_export.py)
- [tests/tracking/fluent/test_fluent.py](tests/tracking/fluent/test_fluent.py)
- [tests/tracking/fluent/test_fluent_autolog.py](tests/tracking/fluent/test_fluent_autolog.py)
- [tests/xgboost/test_xgboost_model_export.py](tests/xgboost/test_xgboost_model_export.py)

</details>



MLflow’s ML Framework Integration system provides a unified and extensible interface to manage machine learning models developed using a broad spectrum of ML libraries. Central to this system is the concept of **flavors** — modular, framework-specific submodules that encapsulate the necessary logic to save, load, log, and deploy models, while respecting the native characteristics of each ML framework and conforming to MLflow’s consistent APIs.

This page offers a high-level overview of the flavor system architecture, version compatibility management, and MLflow’s autologging capabilities across various frameworks. As a parent page, it links to detailed child pages that extensively cover key sub-topics such as version management, autologging internals, traditional ML and deep learning flavors, transformer-based models, LangChain integration, and additional AI frameworks.

---

## Flavor System Architecture and Lazy Loading

MLflow organizes its ML framework integrations under the notion of flavors, implemented across dedicated submodules in the `mlflow` package (e.g., `mlflow.sklearn`, `mlflow.pytorch`, `mlflow.transformers`) [mlflow/__init__.py:65-115](). To minimize memory footprint and avoid heavy startup dependencies, these modules are lazily loaded via `LazyLoader` defined in `mlflow/__init__.py` [mlflow/__init__.py:59-116](). 

An MLflow model can declare multiple flavors simultaneously in its `MLmodel` metadata file:
- **Native Interoperability:** Framework-native APIs can load the model back into its original runtime object for training extension or inspection.
- **Universal Deployment:** The generic `mlflow.pyfunc` flavor provides a standardized Python inference interface accepting pandas DataFrames or numpy arrays, facilitating deployment across REST servers, batch pipelines, and Spark UDFs.

Title: "Flavor Loading and Saving Code Entity Map"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace_ClientInvocation"
        UserScript["User Training Script"] -->|invokes| LogModel["mlflow.sklearn.save_model() / log_model()"]
    end

    subgraph "CodeEntitySpace_LazyLoading"
        InitPy["mlflow/__init__.py: LazyLoader"] -->|loads lazily| SklearnModule["mlflow.sklearn.__init__.py"]
        InitPy -->|loads lazily| PyTorchModule["mlflow.pytorch.__init__.py"]
        InitPy -->|loads lazily| TransformersModule["mlflow.transformers.__init__.py"]
    end

    subgraph "CodeEntitySpace_ModelMetadata"
        MLModelFile["mlflow.models.model.Model"] -->|defines| FlavorConfig["_get_flavor_configuration()"]
        MLModelFile -->|wraps with| PyFuncModel["mlflow.pyfunc.PyFuncModel"]
    end

    LogModel -->|calls submodule| SklearnModule
    SklearnModule -->|writes metadata| MLModelFile
    PyFuncModel -->|exposes predict()| MLModelFile
```
Sources: [mlflow/__init__.py:59-116](), [mlflow/sklearn/__init__.py:185-195]()

---

## Version Compatibility and Package Metadata

MLflow maintains strict version guardrails between supported external ML libraries and its model/autologging implementations. These compatibility bounds are declared in `mlflow/ml-package-versions.yml` and compiled into the authoritative dictionary `_ML_PACKAGE_VERSIONS` within `mlflow/ml_package_versions.py` [mlflow/ml-package-versions.yml:1-222](), [mlflow/ml_package_versions.py:4-262]().

| Metadata Field      | Description / Purpose                                           | Code Location Reference                  |
|---------------------|-----------------------------------------------------------------|------------------------------------------|
| `pip_release`       | Official PyPI package name for dependency resolution           | [mlflow/ml_package_versions.py:7-7]()         |
| `minimum`           | Minimum supported package version for models/autologging         | [mlflow/ml_package_versions.py:10-11]()       |
| `maximum`           | Maximum supported package version for models/autologging         | [mlflow/ml_package_versions.py:10-11]()       |
| `module_name`       | Python import module name used by inspection hooks             | [mlflow/ml_package_versions.py:69-69]()       |

Sources: [mlflow/ml-package-versions.yml:1-222](), [mlflow/ml_package_versions.py:4-262]()

---

## Common Flavor API Pattern

Each flavor module exposes a consistent set of core functions for persistence and tracking:
- `save_model(...)`: Serializes framework-specific model objects to disk.
- `log_model(...)`: Saves artifacts and logs the model against the active run [mlflow/sklearn/__init__.py:185-191]().
- `load_model(...)`: Reconstructs the native framework object from a model URI.
- `autolog(...)`: Hooks into training entrypoints to automatically capture parameters, metrics, and models.

Title: "Flavor API and Autologging Hook Lifecycle"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace_Autologging"
        TriggerAuto["mlflow.autolog()"] -->|registers hook| PostImport["mlflow.utils.import_hooks.register_post_import_hook"]
    end

    subgraph "CodeEntitySpace_Execution"
        PostImport -->|notifies on load| NotifyModule["mlflow.utils.import_hooks.notify_module_loaded"]
        NotifyModule -->|invokes integration| PatchModule["mlflow.utils.autologging_utils.safety._wrap_patch"]
        PatchModule -->|logs metrics & params| TrackingClient["mlflow.tracking.client.MlflowClient"]
    end
```
Sources: [mlflow/tracking/fluent.py:70-80](), [mlflow/sklearn/__init__.py:185-191]()

---

## Child Pages & Sub-Topics

For detailed technical specifications, code implementation details, and test coverage, refer to the following child pages:

- **[Version Management System](#3.1)** — Explains `ml-package-versions.yml`, `set_matrix.py`, CI test matrix generation, and `update_ml_package_versions.py`.
- **[Autologging Framework](#3.2)** — Details the autologging infrastructure including `register_post_import_hook`, safety wrappers, versioning guards, and execution lifecycle.
- **[Sklearn and Traditional ML Flavors](#3.3)** — Documents scikit-learn, XGBoost, LightGBM, PyTorch, TensorFlow, Keras, ONNX, Prophet, and Statsmodels flavors (`save_model`/`log_model`, autologging hooks, export tests).
- **[Transformers Integration](#3.4)** — Covers HuggingFace Transformers support: model saving/loading, LLM inference utilities, PEFT, signature inference, and Docker deployment.
- **[LangChain Integration](#3.5)** — Explains LangChain component serialization, `MlflowLangchainTracer`, Databricks resource detection, and parallel API processing.
- **[Additional AI Framework Integrations](#3.6)** — Documents DSPy, LlamaIndex, OpenAI, Anthropic, Gemini, CrewAI, PydanticAI, Semantic Kernel, Agno, Strands, and other AI integrations.

---

