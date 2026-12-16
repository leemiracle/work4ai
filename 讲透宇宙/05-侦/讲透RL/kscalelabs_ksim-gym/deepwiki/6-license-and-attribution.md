<!-- source: DeepWiki mcp.deepwiki.com · repo kscalelabs/ksim-gym · page 6 License and Attribution · fetched 2026-12-07 -->

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page details the licensing terms for K-Sim Gym, proper attribution requirements, and related intellectual property considerations. For information about setting up the development environment, see [Development Environment](#5).

## License Overview

K-Sim Gym is licensed under the MIT License, a permissive free software license that allows for extensive freedom to use, modify, and distribute the software while requiring minimal obligations from users.

```mermaid
flowchart TD
    subgraph "License Structure"
        MIT["MIT License"] --> Rights["User Rights"]
        MIT --> Conditions["Conditions"]
        MIT --> Disclaimer["Disclaimers"]
        
        Rights --> Use["Use"]
        Rights --> Modify["Modify"]
        Rights --> Distribute["Distribute"]
        Rights --> Sublicense["Sublicense"]
        Rights --> Sell["Sell"]
        
        Conditions --> Notice["Include License & Copyright Notice"]
        
        Disclaimer --> Warranty["No Warranty"]
        Disclaimer --> Liability["No Liability"]
    end
```

Sources: [LICENSE:1-21]()

### MIT License Terms

The MIT License grants you the following rights:

- Use the software for any purpose
- Modify the source code
- Distribute the original or modified code
- Include the code in commercial products
- Sublicense the code

The only condition is that you must include the original copyright notice and license text in all copies or substantial portions of the software.

The full text of the MIT License can be found in the [LICENSE]() file in the repository root.

Sources: [LICENSE:1-21]()

## Copyright Information

K-Sim Gym is copyrighted by K-Scale Labs. The copyright notice in the LICENSE file states:

```
Copyright (c) 2025 K-Scale Labs
```

Sources: [LICENSE:3]()

## Attribution Requirements

When using K-Sim Gym in your own projects, proper attribution is required as specified by the MIT License.

### Proper Attribution Guidelines

1. **Include the original license**: Keep the LICENSE file or include the license text in your documentation
2. **Preserve copyright notices**: Maintain the K-Scale Labs copyright notice
3. **Document usage**: Clearly indicate which portions of your project use K-Sim Gym

For academic or research usage, please cite K-Sim Gym as follows:

```
K-Scale Labs. (2023). K-Sim Gym: Train and deploy humanoid robot controllers in Python. GitHub repository. https://github.com/kscalelabs/ksim-gym
```

```mermaid
flowchart LR
    subgraph "Attribution Flow"
        Original["K-Sim Gym
        (MIT License)"] --> Derived["Your Project"]
        Derived --> Attribution["Required Attribution:
        - Include License
        - Preserve Copyright
        - Document Usage"]
    end
```

Sources: [LICENSE:1-21](), [README.md:1-4]()

## Submitting to the Leaderboard

When submitting models to the K-Scale Labs leaderboard, you maintain ownership of your models and implementations, but grant K-Scale Labs permission to run, evaluate, and showcase your models.

The submission process described in the README requires:

1. Training your model
2. Converting it to a K-Infer model
3. Committing the model and video to your repository
4. Making your repository public
5. Submitting a link to your repository through Discord

```mermaid
flowchart TD
    subgraph "Leaderboard Submission IP Flow"
        Train["Train Model"] --> Convert["Convert to K-Infer"]
        Convert --> Submit["Submit to Leaderboard"]
        Submit --> Evaluate["K-Scale Evaluation"]
        Evaluate --> Showcase["Leaderboard Display"]
        
        OwnerYou["Ownership: You"] --- Train
        OwnerYou --- Convert
        OwnerYou --- Submit
        
        PermissionKScale["Permission to Run: K-Scale"] --- Evaluate
        PermissionKScale --- Showcase
    end
```

Sources: [README.md:73-87]()

## Related Repositories and Components

K-Sim Gym is part of a larger ecosystem of tools developed by K-Scale Labs. The related components include:

- [K-Sim Examples](https://github.com/kscalelabs/ksim/tree/master/examples)
- [K-Bot Joystick](https://github.com/kscalelabs/kbot-joystick)

These related components may have their own licensing terms, so it's important to check their respective LICENSE files when using them in conjunction with K-Sim Gym.

Sources: [README.md:9-10]()

## Third-Party Dependencies

K-Sim Gym relies on several third-party libraries, such as JAX, MuJoCo, and TensorBoard, each with their own licenses. When using K-Sim Gym, you are also bound by the license terms of these dependencies.

Key dependencies include:

| Dependency | Purpose | License Type |
|------------|---------|--------------|
| JAX | Machine learning framework | Apache 2.0 |
| MuJoCo | Physics simulator | Apache 2.0 |
| TensorBoard | Visualization tool | Apache 2.0 |

While the K-Sim Gym code itself is MIT licensed, be aware that when you use the full system, you must comply with all the licenses of the included dependencies.

Sources: [README.md:44-45](), [README.md:61-63]()

## Using Pre-Commit for Contributions

If you're contributing to K-Sim Gym or creating a fork, it's recommended to use pre-commit hooks to ensure clean code submissions:

```bash
pip install pre-commit
pre-commit install
```

This helps maintain code quality and removes sensitive or unnecessary information from notebooks before committing.

Sources: [README.md:119-124]()

## Contact Information

For questions regarding licensing or attribution, the README suggests reaching out through:

- [K-Scale Discord](https://url.kscale.dev/discord)
- The documentation at [docs.kscale.dev](https://docs.kscale.dev/docs/quick-start#/)

Sources: [README.md:5-7](), [README.md:91]()