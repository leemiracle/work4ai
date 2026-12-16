<!-- source: DeepWiki mcp.deepwiki.com · repo MISP/MISP · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/AnalystDataController.php](app/Controller/AnalystDataController.php)
- [app/Controller/AppController.php](app/Controller/AppController.php)
- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/Component/ACLComponent.php](app/Controller/Component/ACLComponent.php)
- [app/Controller/CorrelationExclusionsController.php](app/Controller/CorrelationExclusionsController.php)
- [app/Controller/CorrelationsController.php](app/Controller/CorrelationsController.php)
- [app/Controller/DecayingModelController.php](app/Controller/DecayingModelController.php)
- [app/Controller/DecayingModelMappingController.php](app/Controller/DecayingModelMappingController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/GalaxiesController.php](app/Controller/GalaxiesController.php)
- [app/Controller/GalaxyClusterRelationsController.php](app/Controller/GalaxyClusterRelationsController.php)
- [app/Controller/GalaxyClustersController.php](app/Controller/GalaxyClustersController.php)
- [app/Controller/ObjectTemplatesController.php](app/Controller/ObjectTemplatesController.php)
- [app/Controller/ObjectsController.php](app/Controller/ObjectsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Controller/UsersController.php](app/Controller/UsersController.php)
- [app/Lib/Export/Stix1Export.php](app/Lib/Export/Stix1Export.php)
- [app/Lib/Export/Stix2Export.php](app/Lib/Export/Stix2Export.php)
- [app/Lib/Export/StixExport.php](app/Lib/Export/StixExport.php)
- [app/Lib/Tools/HttpSocketExtended.php](app/Lib/Tools/HttpSocketExtended.php)
- [app/Lib/Tools/LanguageRFC5646Tool.php](app/Lib/Tools/LanguageRFC5646Tool.php)
- [app/Lib/Tools/ServerSyncTool.php](app/Lib/Tools/ServerSyncTool.php)
- [app/Model/AnalystData.php](app/Model/AnalystData.php)
- [app/Model/Behavior/AnalystDataBehavior.php](app/Model/Behavior/AnalystDataBehavior.php)
- [app/Model/Behavior/AnalystDataParentBehavior.php](app/Model/Behavior/AnalystDataParentBehavior.php)
- [app/Model/Behavior/DefaultCorrelationBehavior.php](app/Model/Behavior/DefaultCorrelationBehavior.php)
- [app/Model/Behavior/NoAclCorrelationBehavior.php](app/Model/Behavior/NoAclCorrelationBehavior.php)
- [app/Model/Behavior/OnDemandCorrelationBehavior.php](app/Model/Behavior/OnDemandCorrelationBehavior.php)
- [app/Model/Correlation.php](app/Model/Correlation.php)
- [app/Model/CorrelationExclusion.php](app/Model/CorrelationExclusion.php)
- [app/Model/CorrelationRule.php](app/Model/CorrelationRule.php)
- [app/Model/CorrelationValue.php](app/Model/CorrelationValue.php)
- [app/Model/DecayingModel.php](app/Model/DecayingModel.php)
- [app/Model/DecayingModelMapping.php](app/Model/DecayingModelMapping.php)
- [app/Model/DecayingModelsFormulas/Base.php](app/Model/DecayingModelsFormulas/Base.php)
- [app/Model/DecayingModelsFormulas/Polynomial.php](app/Model/DecayingModelsFormulas/Polynomial.php)
- [app/Model/DecayingModelsFormulas/PolynomialExtended.php](app/Model/DecayingModelsFormulas/PolynomialExtended.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/Galaxy.php](app/Model/Galaxy.php)
- [app/Model/GalaxyCluster.php](app/Model/GalaxyCluster.php)
- [app/Model/GalaxyClusterRelation.php](app/Model/GalaxyClusterRelation.php)
- [app/Model/GalaxyClusterRelationTag.php](app/Model/GalaxyClusterRelationTag.php)
- [app/Model/MispObject.php](app/Model/MispObject.php)
- [app/Model/Note.php](app/Model/Note.php)
- [app/Model/ObjectTemplate.php](app/Model/ObjectTemplate.php)
- [app/Model/ObjectTemplateElement.php](app/Model/ObjectTemplateElement.php)
- [app/Model/Opinion.php](app/Model/Opinion.php)
- [app/Model/OverCorrelatingValue.php](app/Model/OverCorrelatingValue.php)
- [app/Model/Relationship.php](app/Model/Relationship.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/Model/TaxonomyEntry.php](app/Model/TaxonomyEntry.php)
- [app/Model/TaxonomyPredicate.php](app/Model/TaxonomyPredicate.php)
- [app/Model/User.php](app/Model/User.php)
- [app/View/AnalystData/add.ctp](app/View/AnalystData/add.ctp)
- [app/View/AnalystData/index.ctp](app/View/AnalystData/index.ctp)
- [app/View/AnalystData/view.ctp](app/View/AnalystData/view.ctp)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/CorrelationExclusions/index.ctp](app/View/CorrelationExclusions/index.ctp)
- [app/View/CorrelationRules/index.ctp](app/View/CorrelationRules/index.ctp)
- [app/View/Correlations/over_correlations.ctp](app/View/Correlations/over_correlations.ctp)
- [app/View/Correlations/top.ctp](app/View/Correlations/top.ctp)
- [app/View/DecayingModel/add.ctp](app/View/DecayingModel/add.ctp)
- [app/View/DecayingModel/decaying_tool.ctp](app/View/DecayingModel/decaying_tool.ctp)
- [app/View/DecayingModel/decaying_tool_basescore.ctp](app/View/DecayingModel/decaying_tool_basescore.ctp)
- [app/View/DecayingModel/decaying_tool_rest_search.ctp](app/View/DecayingModel/decaying_tool_rest_search.ctp)
- [app/View/DecayingModel/decaying_tool_simulation.ctp](app/View/DecayingModel/decaying_tool_simulation.ctp)
- [app/View/DecayingModel/index.ctp](app/View/DecayingModel/index.ctp)
- [app/View/DecayingModel/view.ctp](app/View/DecayingModel/view.ctp)
- [app/View/DecayingModelMapping/link_attribute_type_to_model.ctp](app/View/DecayingModelMapping/link_attribute_type_to_model.ctp)
- [app/View/Elements/DecayingModels/View/attribute_decay_score.ctp](app/View/Elements/DecayingModels/View/attribute_decay_score.ctp)
- [app/View/Elements/DecayingModels/View/basescore_computation_steps.ctp](app/View/Elements/DecayingModels/View/basescore_computation_steps.ctp)
- [app/View/Elements/DecayingModels/View/row_attribute_simulation.ctp](app/View/Elements/DecayingModels/View/row_attribute_simulation.ctp)
- [app/View/Elements/GalaxyClusters/view_relation_tree.ctp](app/View/Elements/GalaxyClusters/view_relation_tree.ctp)
- [app/View/Elements/Objects/object_add_attributes.ctp](app/View/Elements/Objects/object_add_attributes.ctp)
- [app/View/Elements/Objects/object_similarities.ctp](app/View/Elements/Objects/object_similarities.ctp)
- [app/View/Elements/Objects/object_value_field.ctp](app/View/Elements/Objects/object_value_field.ctp)
- [app/View/Elements/Workflows/execute_module.ctp](app/View/Elements/Workflows/execute_module.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/genericElements/Analyst_data/generic.ctp](app/View/Elements/genericElements/Analyst_data/generic.ctp)
- [app/View/Elements/genericElements/Analyst_data/thread.ctp](app/View/Elements/genericElements/Analyst_data/thread.ctp)
- [app/View/Elements/genericElements/Form/Fields/opinionField.ctp](app/View/Elements/genericElements/Form/Fields/opinionField.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/galaxy_cluster_link.ctp](app/View/Elements/genericElements/IndexTable/Fields/galaxy_cluster_link.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/object_template_element_values_list.ctp](app/View/Elements/genericElements/IndexTable/Fields/object_template_element_values_list.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/postlink.ctp](app/View/Elements/genericElements/IndexTable/Fields/postlink.ctp)
- [app/View/Elements/genericElements/SideMenu/side_menu.ctp](app/View/Elements/genericElements/SideMenu/side_menu.ctp)
- [app/View/Elements/genericElements/SingleViews/Fields/uuidField.ctp](app/View/Elements/genericElements/SingleViews/Fields/uuidField.ctp)
- [app/View/Elements/genericElements/shortUuidWithNotes.ctp](app/View/Elements/genericElements/shortUuidWithNotes.ctp)
- [app/View/Elements/global_menu.ctp](app/View/Elements/global_menu.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Events/ajax/importChoice.ctp](app/View/Events/ajax/importChoice.ctp)
- [app/View/Events/get_event_info_by_id.ctp](app/View/Events/get_event_info_by_id.ctp)
- [app/View/Events/import_module.ctp](app/View/Events/import_module.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/resolved_misp_format.ctp](app/View/Events/resolved_misp_format.ctp)
- [app/View/Events/upload_stix.ctp](app/View/Events/upload_stix.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/View/Galaxies/index.ctp](app/View/Galaxies/index.ctp)
- [app/View/Galaxies/view.ctp](app/View/Galaxies/view.ctp)
- [app/View/GalaxyClusterRelations/add.ctp](app/View/GalaxyClusterRelations/add.ctp)
- [app/View/GalaxyClusterRelations/index.ctp](app/View/GalaxyClusterRelations/index.ctp)
- [app/View/GalaxyClusters/ajax/index.ctp](app/View/GalaxyClusters/ajax/index.ctp)
- [app/View/GalaxyClusters/cluster_export_misp_galaxy.ctp](app/View/GalaxyClusters/cluster_export_misp_galaxy.ctp)
- [app/View/GalaxyClusters/view.ctp](app/View/GalaxyClusters/view.ctp)
- [app/View/GalaxyClusters/view_relations.ctp](app/View/GalaxyClusters/view_relations.ctp)
- [app/View/Layouts/Emails/html/default.ctp](app/View/Layouts/Emails/html/default.ctp)
- [app/View/Layouts/error.ctp](app/View/Layouts/error.ctp)
- [app/View/ObjectTemplateElements/ajax/view_elements.ctp](app/View/ObjectTemplateElements/ajax/view_elements.ctp)
- [app/View/ObjectTemplates/index.ctp](app/View/ObjectTemplates/index.ctp)
- [app/View/ObjectTemplates/view.ctp](app/View/ObjectTemplates/view.ctp)
- [app/View/Objects/add.ctp](app/View/Objects/add.ctp)
- [app/View/Objects/create_from_freetext.ctp](app/View/Objects/create_from_freetext.ctp)
- [app/View/Objects/get_row.ctp](app/View/Objects/get_row.ctp)
- [app/View/Objects/group_attributes_into_object.ctp](app/View/Objects/group_attributes_into_object.ctp)
- [app/View/Objects/propose_objects_from_attributes.ctp](app/View/Objects/propose_objects_from_attributes.ctp)
- [app/View/Objects/revise_object.ctp](app/View/Objects/revise_object.ctp)
- [app/View/Themed/Overmind/CorrelationExclusions/add.ctp](app/View/Themed/Overmind/CorrelationExclusions/add.ctp)
- [app/View/Themed/Overmind/CorrelationExclusions/ajax/correlation_exclusionsDeleteConfirmationForm.ctp](app/View/Themed/Overmind/CorrelationExclusions/ajax/correlation_exclusionsDeleteConfirmationForm.ctp)
- [app/View/Themed/Overmind/CorrelationExclusions/index.ctp](app/View/Themed/Overmind/CorrelationExclusions/index.ctp)
- [app/View/Users/admin_add.ctp](app/View/Users/admin_add.ctp)
- [app/View/Users/admin_edit.ctp](app/View/Users/admin_edit.ctp)
- [app/View/Users/admin_email.ctp](app/View/Users/admin_email.ctp)
- [app/View/Users/admin_index.ctp](app/View/Users/admin_index.ctp)
- [app/View/Users/change_pw.ctp](app/View/Users/change_pw.ctp)
- [app/View/Users/edit.ctp](app/View/Users/edit.ctp)
- [app/View/Users/terms.ctp](app/View/Users/terms.ctp)
- [app/View/Users/view.ctp](app/View/Users/view.ctp)
- [app/files/scripts/misp2stix.py](app/files/scripts/misp2stix.py)
- [app/files/scripts/misp_framing.py](app/files/scripts/misp_framing.py)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/files/scripts/stix2/misp2stix2.py](app/files/scripts/stix2/misp2stix2.py)
- [app/files/scripts/stix2/stix2misp.py](app/files/scripts/stix2/stix2misp.py)
- [app/files/scripts/stix2misp.py](app/files/scripts/stix2misp.py)
- [app/files/scripts/stix2misp_mapping.py](app/files/scripts/stix2misp_mapping.py)
- [app/webroot/css/decayingTool.css](app/webroot/css/decayingTool.css)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/img/MISP.png](app/webroot/img/MISP.png)
- [app/webroot/js/decayingModelSimulation.js](app/webroot/js/decayingModelSimulation.js)
- [app/webroot/js/decayingTool.js](app/webroot/js/decayingTool.js)
- [app/webroot/js/decayingToolBasescore.js](app/webroot/js/decayingToolBasescore.js)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the MISP platform. It serves as a technical reference for onboarding engineers to map natural language concepts to specific code entities and data structures.

## Core Domain Concepts

### Event
The central container for threat intelligence in MISP. An Event groups together attributes, objects, and metadata related to a specific incident or threat actor.
*   **Model:** `Event` [app/Model/Event.php:26-27]()
*   **Controller:** `EventsController` [app/Controller/EventsController.php:10-11]()
*   **Key Logic:** Handles distribution levels [app/Model/Event.php:29-33]() and export format mapping [app/Model/Event.php:107-132]().

### Attribute
A single piece of information within an event, such as an IP address, domain name, or file hash. Often referred to as an Indicator of Compromise (IOC).
*   **Model:** `MispAttribute` [app/Controller/AttributesController.php:13]()
*   **Controller:** `AttributesController` [app/Controller/AttributesController.php:11-12]()
*   **Key Logic:** Validation of types and categories [app/Controller/AttributesController.php:69-71]().

### Object
A structured grouping of attributes that follow a specific template (e.g., a `file` object containing a filename and a MD5 hash).
*   **Model:** `MispObject` [app/Model/Event.php:12]()
*   **Controller:** `ObjectsController`
*   **Template Logic:** Defined in `ObjectTemplatesController`.

### Sighting
A record of an observation of an attribute or object in the wild. Sightings can be positive observations, false positives, or expirations.
*   **Model:** `Sighting` [app/Model/Event.php:18]()
*   **Frontend Logic:** `fetchAddSightingForm` [app/webroot/js/misp.js:99]() and `flexibleAddSighting` [app/webroot/js/misp.js:109]().

### Galaxy and Cluster
A system for attaching large-scale taxonomies and threat actor information to events and attributes. A **Galaxy** is the high-level category (e.g., "Threat Actor"), while a **Cluster** is a specific entry within that galaxy (e.g., "APT28").
*   **Models:** `Galaxy` and `GalaxyCluster`.
*   **Controllers:** `GalaxiesController` and `GalaxyClustersController`.

---

## Technical & Architectural Terms

### Distribution
The mechanism controlling how data is shared between organizations and instances.
*   **Levels:**
    *   `0`: Your organization only [app/Model/Event.php:71-74]()
    *   `1`: This community only [app/Model/Event.php:75-78]()
    *   `2`: Connected communities [app/Model/Event.php:79-82]()
    *   `3`: All communities [app/Model/Event.php:83-86]()
    *   `4`: Sharing group [app/Model/Event.php:87-90]()

### Sync (Synchronization)
The process of pushing or pulling data between two MISP instances.
*   **Tooling:** `ServerSyncTool` [app/Model/Server.php:4]()
*   **Entity:** `Server` model represents a remote MISP instance [app/Model/Server.php:16]().

### ACL (Access Control List)
The internal permission system that maps User Roles to specific Controller actions.
*   **Definition:** `ACLComponent::ACL_LIST` [app/Controller/Component/ACLComponent.php:15]()
*   **Key Permissions:** `perm_site_admin`, `perm_sync`, `perm_auth`, `perm_tagger` [app/Controller/Component/ACLComponent.php:23-55]().

### Decaying Model
A mathematical framework used to calculate the relevance of an indicator over time based on sightings.
*   **Model:** `DecayingModel` [app/Model/DecayingModel.php]()
*   **Controller:** `DecayingModelController` [app/Controller/DecayingModelController.php]()

---

## Data Flow Diagrams

### Event Request Lifecycle
The following diagram illustrates how a request for an Event view is processed from the Controller through the ACL and finally to the View layer.

**Title: Event View Data Flow**
```mermaid
graph TD
    User["User/Client"] -- "GET /events/view/ID" --> EC["EventsController::view()"]
    EC -- "check access" --> ACL["ACLComponent::canAccess()"]
    ACL -- "lookup" --> ACL_LIST["ACL_LIST['events']['view']"]
    EC -- "fetch data" --> EM["Event Model"]
    EM -- "query" --> DB[("Database")]
    EC -- "set data" --> View["app/View/Events/view.ctp"]
    View -- "render" --> SingleView["genericElements/SingleViews/single_view.ctp"]
    SingleView -- "Response" --> User
```
**Sources:** [app/Controller/EventsController.php:10-11](), [app/Controller/Component/ACLComponent.php:15](), [app/View/Events/view.ctp:12-14]()

### STIX Integration Architecture
MISP handles STIX 1.x and 2.x via a combination of PHP export classes and external Python scripts.

**Title: MISP to STIX Conversion Flow**
```mermaid
graph LR
    subgraph "PHP Space"
        EventModel["Event Model"] -- "validFormats" --> StixExp["StixExport.php"]
    end

    subgraph "Python Bridge"
        StixExp -- "executes" --> M2S_Script["misp2stix2.py"]
        M2S_Script -- "uses" --> MSC["misp_stix_converter"]
    end

    subgraph "External Libraries"
        MSC -- "depends" --> CTI["cti-python-stix2"]
    end

    CTI -- "JSON Output" --> User["End User / TAXII"]
```
**Sources:** [app/Model/Event.php:124-126](), [app/files/scripts/stix2/misp2stix2.py:45-46](), [app/files/scripts/stix2/misp2stix2.py:28-35]()

---

## Code Entity Reference Table

| Term | Code Identifier | File Path |
| :--- | :--- | :--- |
| **Site Admin Check** | `_isSiteAdmin()` | [app/Controller/AppController.php:162]() |
| **REST Check** | `_isRest()` | [app/Controller/AppController.php:162]() |
| **Distribution Mapping** | `$distributionLevels` | [app/Model/Event.php:93]() |
| **Audit Logging** | `AuditLog` behavior | [app/Model/Event.php:39]() |
| **Auth Key Validation** | `validateAuthkey` | [app/Model/Server.php:68]() |
| **Sync Rules** | `push_rules` / `pull_rules` | [app/Model/Server.php:77-101]() |
| **XHR Failure** | `xhrFailCallback` | [app/webroot/js/misp.js:58]() |
| **UI Popups** | `genericPopup` | [app/webroot/js/misp.js:140]() |

**Sources:** [app/Controller/AppController.php](), [app/Model/Event.php](), [app/Model/Server.php](), [app/webroot/js/misp.js]()