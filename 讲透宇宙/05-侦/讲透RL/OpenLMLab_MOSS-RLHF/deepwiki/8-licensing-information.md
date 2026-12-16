<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · page 8 Licensing Information · fetched 2026-12-07 -->

# Licensing Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATA_LICENSE](DATA_LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)

</details>



This page documents the licensing structure of the MOSS-RLHF system, detailing the licenses that govern the use of models, code, and data in the repository. Understanding these licenses is essential for researchers and developers who wish to use, modify, or distribute components of the MOSS-RLHF system.

## License Overview

The MOSS-RLHF project uses two distinct licenses:

1. **GNU Affero General Public License v3.0 (AGPL-3.0)** - Applied to model code and weights
2. **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** - Applied to dataset components

## Model License (AGPL-3.0)

The model components, including model code and associated weight differences, are licensed under the GNU Affero General Public License v3.0.

### Key Provisions of AGPL-3.0

| Provision | Description |
|-----------|-------------|
| Source Code Access | Must provide source code when distributing the program |
| Network Use | Server applications must make source code available to users |
| Modifications | All modifications must be released under the same license |
| Patent Rights | Includes an express grant of patent rights from contributors |
| Commercial Use | Permitted, but subject to all other license conditions |

### AGPL-3.0 Implications for MOSS-RLHF

The AGPL-3.0 license has significant implications for anyone using or modifying the MOSS-RLHF models:

1. If you modify the models and distribute them (including deploying them as a service), you must make your modifications available under AGPL-3.0
2. If you deploy the models as a network service, you must provide the complete source code to users
3. Weight difference files are considered part of the model and are subject to the same license terms

Sources: [MODEL_LICENSE:1-208]()

## Data License (CC BY-NC 4.0)

The dataset components used in the MOSS-RLHF system are licensed under the Creative Commons Attribution-NonCommercial 4.0 International License.

### Key Provisions of CC BY-NC 4.0

| Provision | Description |
|-----------|-------------|
| Attribution | Must give appropriate credit to the original creators |
| NonCommercial | Cannot use the material for commercial purposes |
| Adaptations | Permitted to remix, transform, and build upon the material |
| Share Alike | Not required (unlike some other CC licenses) |
| Distribution | May distribute the material under these terms |

### CC BY-NC 4.0 Implications for MOSS-RLHF

The CC BY-NC 4.0 license affects how the datasets can be used:

1. The datasets cannot be used for commercial purposes
2. Any publication or distribution that uses the datasets must provide appropriate attribution
3. You may create derivative datasets, but they must also be used for non-commercial purposes

Sources: [DATA_LICENSE:1-407]()

## Licensing Architecture

The following diagram illustrates the licensing structure of the MOSS-RLHF system:

```mermaid
flowchart TD
    subgraph "MOSS-RLHF Project"
        subgraph "Model Components (AGPL-3.0)"
            A["RewardModel"]
            B["PolicyModel"]
            C["Weight Difference Files"]
            D["Model Training Code"]
        end
        
        subgraph "Dataset Components (CC BY-NC 4.0)"
            E["Human Preference Dataset"]
            F["Prompts for PPO Training"]
            G["Preference Pairs Data"]
        end
    end
    
    H["Original Base Models\n(External with own licenses)"]
    
    H --> |"Used with\nweight differences"| C
    C --> |"Applied to"| H
    C --> |"Creates"| A
    C --> |"Creates"| B
    D --> |"Trains"| A
    D --> |"Trains"| B
    E --> |"Used by"| D
    F --> |"Used by"| D
    G --> |"Used by"| D
```

Sources: [MODEL_LICENSE:1-208](), [DATA_LICENSE:1-407]()

## Weight Differencing and Licensing Implications

The MOSS-RLHF project uses a weight differencing mechanism to distribute model improvements without sharing complete weights of the original models. This approach has important licensing implications.

```mermaid
flowchart LR
    subgraph "Original Model (External License)"
        A["Original LLM\ne.g., Llama-7B"]
    end
    
    subgraph "MOSS-RLHF Components (AGPL-3.0)"
        B["Weight Difference Files"]
        C["merge_weight_en.py and\nmerge_weight_zh.py"]
        D["make_diff function"]
        E["recover function"]
    end
    
    subgraph "End User Environment"
        F["Recovered Reward Model"]
        G["Recovered Policy Model"]
    end
    
    A --> |"Input to"| D
    D --> |"Generates"| B
    B --> |"Distributed to users"| E
    A --> |"User must obtain\nseparately"| E
    E --> |"Creates"| F
    E --> |"Creates"| G
    C --> |"Contains"| D
    C --> |"Contains"| E
```

### Licensing Implications of Weight Differencing

1. **Original Model Licensing**: Users must separately obtain the original base models (e.g., Llama-7B) and comply with their respective licenses.

2. **Weight Difference Files**: These files are licensed under AGPL-3.0 and represent the model improvements developed in MOSS-RLHF.

3. **Combined Models**: When a user combines the original model with the weight differences, the resulting model becomes subject to both:
   - The original model's license
   - The AGPL-3.0 license from the MOSS-RLHF weight differences

4. **Compatibility Considerations**: Users must ensure that the original model's license is compatible with AGPL-3.0 before combining them.

Sources: [MODEL_LICENSE:1-208]()

## Commercial Use Restrictions

When considering commercial use of MOSS-RLHF components, be aware of these key restrictions:

1. **Dataset Components**: Cannot be used for commercial purposes under CC BY-NC 4.0
2. **Model Components**: Can be used commercially, but:
   - Must comply with AGPL-3.0 (including providing source code)
   - Cannot use the CC BY-NC 4.0 datasets for commercial applications
3. **Original Base Models**: Commercial use depends on the license of the original models

## Attribution Requirements

### For Dataset Components (CC BY-NC 4.0)

When using or redistributing the dataset components, you must:

1. Give appropriate credit to MOSS-RLHF creators
2. Provide a link to the CC BY-NC 4.0 license
3. Indicate if changes were made to the datasets
4. Not suggest that the creators endorse your use

### For Model Components (AGPL-3.0)

When distributing the model components or derivatives:

1. Preserve all copyright notices and license texts
2. Document any modifications you've made with dates
3. Make the complete source code available, including your modifications

Sources: [DATA_LICENSE:227-271](), [MODEL_LICENSE:73-79]()

## License Compliance Flowchart

The following diagram outlines the compliance requirements based on how you intend to use the MOSS-RLHF system:

```mermaid
flowchart TD
    A["How will you use MOSS-RLHF?"] --> B["Research/Non-commercial"]
    A --> C["Commercial Application"]
    
    B --> D["Using Models Only"]
    B --> E["Using Datasets"]
    B --> F["Using Models + Datasets"]
    
    C --> G["Using Models Only"]
    C --> H["Using Datasets"]
    C --> I["Using Models + Datasets"]
    
    D --> J["Comply with AGPL-3.0\n- Provide source code\n- License modifications under AGPL"]
    E --> K["Comply with CC BY-NC 4.0\n- Provide attribution\n- Non-commercial use only"]
    F --> L["Comply with both licenses"]
    
    G --> M["Comply with AGPL-3.0\n- Provide source code\n- License modifications under AGPL"]
    H --> N["Not permitted under\nCC BY-NC 4.0"]
    I --> O["Not permitted due to\nCC BY-NC 4.0 restrictions"]
```

Sources: [MODEL_LICENSE:1-208](), [DATA_LICENSE:1-407]()

## Summary

Understanding the dual licensing structure of MOSS-RLHF is crucial for proper use:

1. **Model code and weights** are under **AGPL-3.0**, which:
   - Allows commercial use but requires source code sharing
   - Requires server applications to make code available to users
   - Applies to all derivative works

2. **Dataset components** are under **CC BY-NC 4.0**, which:
   - Prohibits commercial use
   - Requires attribution
   - Allows for adaptation and redistribution for non-commercial purposes

3. **Weight differencing** creates a situation where:
   - Users must comply with both the original model's license
   - And the AGPL-3.0 license of the weight differences

For any specific licensing questions not covered here, consult the full license texts in the repository.