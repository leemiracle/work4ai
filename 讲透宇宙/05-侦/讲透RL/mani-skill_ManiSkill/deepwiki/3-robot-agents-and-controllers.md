<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 3 Robot Agents and Controllers · fetched 2026-11-13 -->

# Robot Agents and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mani_skill/agents/base_agent.py](mani_skill/agents/base_agent.py)
- [mani_skill/agents/multi_agent.py](mani_skill/agents/multi_agent.py)
- [mani_skill/agents/registration.py](mani_skill/agents/registration.py)
- [mani_skill/agents/robots/floating_panda_gripper/__init__.py](mani_skill/agents/robots/floating_panda_gripper/__init__.py)
- [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py](mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py)
- [mani_skill/agents/robots/googlerobot/googlerobot.py](mani_skill/agents/robots/googlerobot/googlerobot.py)
- [mani_skill/agents/robots/unitree_h1/h1.py](mani_skill/agents/robots/unitree_h1/h1.py)

</details>



This page provides a high-level overview of how robots are represented and controlled within ManiSkill. It introduces the core `BaseAgent` class, the hierarchy of controllers available for robot manipulation, inverse kinematics utilities, and the catalog of supported robots. Detailed information on specific topics is provided in the linked child pages.

Sources:
- [mani_skill/agents/base_agent.py:43-44]()
- [mani_skill/agents/multi_agent.py:12-12]()
- [mani_skill/agents/registration.py:20-20]()

---

## 3.1 BaseAgent and Multi-Agent System

The `BaseAgent` class [mani_skill/agents/base_agent.py:43-44]() serves as the fundamental abstract class for all robots in ManiSkill. It wraps a SAPIEN articulation and manages properties such as unique identifiers (`uid`), definition paths (`urdf_path` or `mjcf_path`), joint configurations, and pre-defined `Keyframe` instances [mani_skill/agents/base_agent.py:33-41]().

For multi-robot environments, the `MultiAgent` class [mani_skill/agents/multi_agent.py:12-12]() aggregates multiple `BaseAgent` instances, presenting a unified interface for action spaces, observations, and resets. Robots are registered via the `@register_agent` decorator [mani_skill/agents/registration.py:20-20](), allowing instantiation by string identifiers.

For details, see [BaseAgent and Multi-Agent System](#3.1).

Sources:
- [mani_skill/agents/base_agent.py:33-41]()
- [mani_skill/agents/base_agent.py:43-44]()
- [mani_skill/agents/multi_agent.py:12-12]()
- [mani_skill/agents/registration.py:20-20]()

---

## 3.2 Controllers: PD Joint and End-Effector Control

ManiSkill provides a modular controller system built on top of `BaseController`. Controllers translate high-level actions into low-level motor commands (such as torques or target positions) executed by the SAPIEN physics engine. Supported control modes include PD joint position, velocity, and combined control, as well as operational space (end-effector) pose and velocity control. 

These modes are configured using dataclasses like `PDJointPosControllerConfig` [mani_skill/agents/base_agent.py:127-134]() and `PDEEPoseControllerConfig` [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:61-72](), which specify target bounds, stiffness, damping, force limits, and action normalization.

For details, see [Controllers: PD Joint and End-Effector Control](#3.2).

Sources:
- [mani_skill/agents/base_agent.py:127-134]()
- [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:61-72]()

---

## 3.3 Inverse Kinematics (Kinematics Utility)

End-effector controllers and motion planners often rely on Inverse Kinematics (IK) to convert task-space target poses into joint-space configurations (`qpos`). ManiSkill provides a `Kinematics` utility supporting both CPU-based (via Pinocchio) and GPU-based (via `pytorch_kinematics`) backends. The `compute_ik` API handles batched IK solves using solvers such as Levenberg-Marquardt and pseudo-inverse optimization.

For details, see [Inverse Kinematics (Kinematics Utility)](#3.3).

Sources:
- [mani_skill/agents/base_agent.py:43-44]()

---

## 3.4 Supported Robots Catalog

ManiSkill includes a diverse catalog of pre-configured robots, ranging from fixed-arm manipulators (e.g., Panda, XArm6) to mobile manipulators (e.g., GoogleRobot [mani_skill/agents/robots/googlerobot/googlerobot.py:13-13]()), humanoid robots (e.g., Unitree H1 [mani_skill/agents/robots/unitree_h1/h1.py:12-12]()), and floating grippers (e.g., `FloatingPandaGripper` [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:14-14]()). Each robot class defines its URDF assets, collision properties, keyframes, and default controller setups.

For details, see [Supported Robots Catalog](#3.4).

Sources:
- [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:14-14]()
- [mani_skill/agents/robots/googlerobot/googlerobot.py:13-13]()
- [mani_skill/agents/robots/unitree_h1/h1.py:12-12]()

---

### Robot Agent Code Entity Architecture

```mermaid
graph TD
    classDef default stroke:#333,stroke-width:2px;
    
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AgentConcept["Robot Agent System"]
        ControllerConcept["Controller Hierarchy"]
        RobotCatalog["Supported Robots Catalog"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BaseAgentCls["BaseAgent (mani_skill/agents/base_agent.py)"] --> MultiAgentCls["MultiAgent (mani_skill/agents/multi_agent.py)"]
        BaseAgentCls --> RegisterAgent["register_agent (mani_skill/agents/registration.py)"]
        BaseAgentCls --> KeyframeStruct["Keyframe (mani_skill/agents/base_agent.py)"]
        
        RegisterAgent --> FloatingPanda["FloatingPandaGripper (floating_panda_gripper.py)"]
        RegisterAgent --> GoogleBot["GoogleRobot (googlerobot.py)"]
        RegisterAgent --> UnitreeH1Cls["UnitreeH1 (h1.py)"]
        
        BaseAgentCls --> ControllerConfigs["_controller_configs (PDJointPosControllerConfig)"]
        ControllerConfigs --> PDEEPoseCfg["PDEEPoseControllerConfig"]
    end

    AgentConcept --> BaseAgentCls
    ControllerConcept --> ControllerConfigs
    RobotCatalog --> FloatingPanda

    style BaseAgentCls fill:#fff,stroke:#333,stroke-width:2px
    style MultiAgentCls fill:#fff,stroke:#333,stroke-width:2px
    style RegisterAgent fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- [mani_skill/agents/base_agent.py:33-44]()
- [mani_skill/agents/multi_agent.py:12-12]()
- [mani_skill/agents/registration.py:20-20]()
- [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:14-14]()
- [mani_skill/agents/robots/googlerobot/googlerobot.py:13-13]()
- [mani_skill/agents/robots/unitree_h1/h1.py:12-12]()

---

