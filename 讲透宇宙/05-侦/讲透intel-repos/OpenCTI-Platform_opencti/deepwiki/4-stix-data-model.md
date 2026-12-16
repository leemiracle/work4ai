<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 4 STIX Data Model · fetched 2026-11-19 -->

# STIX Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/private/components/entities/events/EventDetails.jsx](opencti-platform/opencti-front/src/private/components/entities/events/EventDetails.jsx)
- [opencti-platform/opencti-graphql/src/database/stix.ts](opencti-platform/opencti-graphql/src/database/stix.ts)
- [opencti-platform/opencti-graphql/src/modules/administrativeArea/administrativeArea.ts](opencti-platform/opencti-graphql/src/modules/administrativeArea/administrativeArea.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-incident/case-incident.ts](opencti-platform/opencti-graphql/src/modules/case/case-incident/case-incident.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts](opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-rft/case-rft.ts](opencti-platform/opencti-graphql/src/modules/case/case-rft/case-rft.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case.ts](opencti-platform/opencti-graphql/src/modules/case/case.ts)
- [opencti-platform/opencti-graphql/src/modules/case/feedback/feedback.ts](opencti-platform/opencti-graphql/src/modules/case/feedback/feedback.ts)
- [opencti-platform/opencti-graphql/src/modules/channel/channel.ts](opencti-platform/opencti-graphql/src/modules/channel/channel.ts)
- [opencti-platform/opencti-graphql/src/modules/dataComponent/dataComponent.ts](opencti-platform/opencti-graphql/src/modules/dataComponent/dataComponent.ts)
- [opencti-platform/opencti-graphql/src/modules/dataSource/dataSource.ts](opencti-platform/opencti-graphql/src/modules/dataSource/dataSource.ts)
- [opencti-platform/opencti-graphql/src/modules/event/event-converter.ts](opencti-platform/opencti-graphql/src/modules/event/event-converter.ts)
- [opencti-platform/opencti-graphql/src/modules/event/event-types.ts](opencti-platform/opencti-graphql/src/modules/event/event-types.ts)
- [opencti-platform/opencti-graphql/src/modules/event/event.ts](opencti-platform/opencti-graphql/src/modules/event/event.ts)
- [opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts](opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts)
- [opencti-platform/opencti-graphql/src/modules/malwareAnalysis/malwareAnalysis.ts](opencti-platform/opencti-graphql/src/modules/malwareAnalysis/malwareAnalysis.ts)
- [opencti-platform/opencti-graphql/src/modules/narrative/narrative.ts](opencti-platform/opencti-graphql/src/modules/narrative/narrative.ts)
- [opencti-platform/opencti-graphql/src/modules/organization/organization.ts](opencti-platform/opencti-graphql/src/modules/organization/organization.ts)
- [opencti-platform/opencti-graphql/src/modules/task/task.ts](opencti-platform/opencti-graphql/src/modules/task/task.ts)
- [opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual.ts](opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual.ts)
- [opencti-platform/opencti-graphql/src/schema/module.ts](opencti-platform/opencti-graphql/src/schema/module.ts)
- [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts](opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts)

</details>



This document describes the data model architecture used in OpenCTI, which is built on the STIX 2.1 (Structured Threat Information eXchange) standard with OpenCTI-specific extensions. The data model provides the foundation for storing, organizing, and relating cyber threat intelligence information.

For information about how this data is accessed and manipulated through the API layer, see [GraphQL API Server](#2.1). For details on how data flows through the system's background processing, see [Worker Architecture](#3.1).

Sources: [opencti-platform/opencti-graphql/src/database/stix.ts:111-111]()

## STIX-Based Object Hierarchy

OpenCTI's data model follows the STIX 2.1 specification as its core foundation, extended with OpenCTI-specific object types and relationships. The system organizes all data into a hierarchical structure of objects and relationships defined in the GraphQL schema via module definitions (`ModuleDefinition`) [opencti-platform/opencti-graphql/src/schema/module.ts:40-71]().

```mermaid
graph TB
    STIX["STIX Objects"]
    
    SDO["STIX Domain Objects<br/>'StixDomainObject'"]
    SCO["STIX Cyber Observables<br/>'StixCyberObservable'"]  
    SRO["STIX Relationship Objects<br/>'StixRelationship'"]
    SMO["STIX Meta Objects<br/>'StixMetaObject'"]
    
    INTERNAL["Internal Objects<br/>'BasicObject'"]
    
    SDO_TYPES["• Attack Pattern<br/>• Campaign<br/>• Course of Action<br/>• Identity<br/>• Incident<br/>• Infrastructure<br/>• Intrusion Set<br/>• Location<br/>• Malware<br/>• Note<br/>• Opinion<br/>• Report<br/>• Threat Actor<br/>• Tool<br/>• Vulnerability<br/>• Channel<br/>• Event<br/>• Case"]
    
    SCO_TYPES["• Artifact<br/>• Autonomous System<br/>• Directory<br/>• Domain Name<br/>• Email Address<br/>• File<br/>• IPv4/IPv6 Address<br/>• MAC Address<br/>• Network Traffic<br/>• Process<br/>• Software<br/>• URL<br/>• User Account<br/>• Windows Registry"]
    
    SRO_TYPES["• Core Relationships<br/>• Sighting Relationships<br/>• Ref Relationships"]
    
    SMO_TYPES["• Marking Definition<br/>• Label<br/>• Kill Chain Phase<br/>• External Reference"]
    
    INTERNAL_TYPES["• User<br/>• Group<br/>• Role<br/>• Connector<br/>• Work<br/>• Rule"]
    
    STIX --> SDO
    STIX --> SCO
    STIX --> SRO
    STIX --> SMO
    
    SDO --> SDO_TYPES
    SCO --> SCO_TYPES
    SRO --> SRO_TYPES
    SMO --> SMO_TYPES
    
    INTERNAL --> INTERNAL_TYPES
```

This hierarchy lays out the main categories of objects in OpenCTI's STIX model:

- **STIX Domain Objects (SDOs):** Represent high-level threat intelligence entities such as Campaigns, Threat Actors, Reports, Malware, Channels [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:49-55](), and Events [opencti-platform/opencti-graphql/src/modules/event/event.ts:11-17]().
- **STIX Cyber Observables (SCOs):** Technical artifacts like files, IP addresses, processes, network traffic, etc.
- **STIX Relationship Objects:** Model connections between entities and observables, divided into Core Relationships (e.g., `RELATION_USES`, `RELATION_TARGETS`) [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:5-8](), Sightings, and Reference Relationships (`relationsRefs`).
- **STIX Meta Objects:** Supporting objects like Marking Definitions, Labels, and Kill Chain Phases.
- **Internal Objects:** OpenCTI-specific internal entities such as Users, Groups, Connectors, and Work items.

For details on managing these entities, including SDO and SCO specific operations, validation, enrichment, and the observable-to-indicator promotion workflow, see [STIX Entity Management](#4.1).

Sources: [opencti-platform/opencti-graphql/src/schema/module.ts:40-71](), [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:49-55]()

## Standard Identifier System

OpenCTI implements a deterministic identifier generation system that creates unique IDs for objects based on their essential properties (e.g., `NAME_FIELD` and internal resolvers) [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:56-65](). This system ensures data consistency and enables proper deduplication across the platform.

```mermaid
graph TB
    input["StixIdInputData"]
    generateStandardId["generateStandardId"]
    
    schema_logic["opencti-graphql/src/database/stix.ts"]
    
    typeCheck["ObjectTypeCheck"]
    isStixCyberObservable["isStixCyberObservable"]
    isInternalObject["BasicObject"]
    
    uuidv5["UUIDv5Computation"]
    uuidv1["UUIDv1Transient"]
    
    finalId["StandardID_TypeUUID"]
    
    input --> generateStandardId
    generateStandardId --> schema_logic
    schema_logic --> typeCheck
    
    typeCheck --> uuidv5
    typeCheck --> uuidv1
    
    uuidv5 --> finalId
    uuidv1 --> finalId
```

The platform uses specialized UUID approaches leveraging UUIDv5 (namespace-based) and UUIDv1 (timestamp-based via `uuid-time`) to generate STIX IDs, handled via `cleanStixIds` and `onlyStableStixIds` [opencti-platform/opencti-graphql/src/database/stix.ts:110-135](). 

For a deep dive into UUID strategies, canonicalization, alias IDs, contribution definitions, attribute registration, and identifier migrations, see [Identifier Generation and Schema](#4.3).

Sources: [opencti-platform/opencti-graphql/src/database/stix.ts:110-135](), [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:56-65]()

## Relationship System

OpenCTI implements three primary types of relationships to model connections between objects: Core, Sighting, and Reference relationships (`relationsRefs`).

```mermaid
graph TB
    abstractStixRelationship["StixRelationship"]
    
    abstractStixCoreRelationship["StixCoreRelationship"]
    stixSightingRelationship["StixSightingRelationship"]
    abstractStixRefRelationship["StixRefRelationship"]
    
    stixCoreRelationshipsMapping["stixCoreRelationshipsMapping"]
    
    coreRelTypes["CoreRelationshipTypes_uses_indicates_targets"]
    
    refTypes["RefRelationshipTypes_objectMarking_createdBy"]
    
    abstractStixRelationship --> abstractStixCoreRelationship
    abstractStixRelationship --> stixSightingRelationship
    abstractStixRelationship --> abstractStixRefRelationship
    
    abstractStixCoreRelationship --> stixCoreRelationshipsMapping
    abstractStixRefRelationship --> refTypes
    stixCoreRelationshipsMapping --> coreRelTypes
```

The `stixCoreRelationshipsMapping` object defines allowed relationship types between entity pairs, categorized into built-in (`REL_BUILT_IN`), new (`REL_NEW`), or extended (`REL_EXTENDED`) types [opencti-platform/opencti-graphql/src/database/stix.ts:137-182](). For instance, channel definitions specify allowed `relations` and `relationsRefs` [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:80-156]().

For details on relationship types, `stixCoreRelationshipsMapping`, relationship validation, schema extensions, the `stix.ts` converter, and STIX 2.0 backward compatibility, see [STIX Relationships and Validation](#4.2).

Sources: [opencti-platform/opencti-graphql/src/database/stix.ts:137-182](), [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:80-156](), [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:5-68]()

## Container Objects and Data Organization

OpenCTI provides container objects like Reports, Groupings (`ENTITY_TYPE_CONTAINER_GROUPING`) [opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts:9-17](), Cases (`ENTITY_TYPE_CONTAINER_CASE_RFI`) [opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts:14-17](), Tasks (`ENTITY_TYPE_CONTAINER_TASK`) [opencti-platform/opencti-graphql/src/modules/task/task.ts:13-15](), and Observed Data to organize and group related intelligence data. These containers facilitate analytical workflows and investigations by associating collections of related entities through schema attributes and reference relationships.

```mermaid
graph TB
    CONTAINER["ContainerObjects"]
    
    REPORT["Report"]
    GROUPING["Grouping"]
    CASE["Case"]
    TASK["Task"]
    
    OBJECTS["ContainsObjects_objectsField"]
    
    CONTAINER --> REPORT
    CONTAINER --> GROUPING
    CONTAINER --> CASE
    CONTAINER --> TASK
    
    REPORT --> OBJECTS
    GROUPING --> OBJECTS
    CASE --> OBJECTS
    TASK --> OBJECTS
```

Containers use specialized attributes (such as `authorizedMembers` and context properties) to control visibility and structuring across analytical workflows [opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts:35-43]().

For details on container entity management, CRUD operations, and workflows, see [STIX Entity Management](#4.1).

Sources: [opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts:9-43](), [opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts:11-47](), [opencti-platform/opencti-graphql/src/modules/task/task.ts:10-39]()

---

This page provides a high-level overview of the OpenCTI STIX 2.1 data model implementation, object hierarchy, relationship systems, and identifier generation. For detailed operational and technical insights, please refer to the following child pages:

- [STIX Entity Management](#4.1) — Document STIX Domain Objects (SDOs), Cyber Observables (SCOs), entity CRUD, validation, enrichment, indicator decay, and the observable-to-indicator promotion workflow.
- [STIX Relationships and Validation](#4.2) — Explain relationship types (core, ref, sighting), stixCoreRelationshipsMapping, relationship validation, schema extensions, the stix.ts converter, and STIX 2.0 backward compatibility.
- [Identifier Generation and Schema](#4.3) — Document STIX ID generation, UUID strategies, standard ID computation via UUIDv5, contribution definitions, canonicalization, alias IDs, attribute registration, and identifier migrations.
- [Entity Settings, Vocabularies and Workflows](#4.4) — Document entity settings (attribute customization, mandatory fields), open vocabularies, status templates, workflow/status transitions, labels, markings and kill chain phases.

Sources: [opencti-platform/opencti-graphql/src/database/stix.ts:111-135](), [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:49-164]()

---

