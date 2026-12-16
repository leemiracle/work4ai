<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 6 Tracking, Roto and AI Assist · fetched 2026-11-16 -->

# Tracking, Roto and AI Assist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/path/src/interp.rs](crates/path/src/interp.rs)
- [crates/track/Cargo.toml](crates/track/Cargo.toml)
- [crates/track/src/camtrack/features.rs](crates/track/src/camtrack/features.rs)
- [crates/track/src/camtrack/geometry.rs](crates/track/src/camtrack/geometry.rs)
- [crates/track/src/camtrack/linalg.rs](crates/track/src/camtrack/linalg.rs)
- [crates/track/src/fit.rs](crates/track/src/fit.rs)
- [crates/track/src/klt.rs](crates/track/src/klt.rs)
- [crates/track/src/lib.rs](crates/track/src/lib.rs)
- [crates/track/src/mask.rs](crates/track/src/mask.rs)
- [crates/track/src/solve.rs](crates/track/src/solve.rs)
- [crates/track/src/stabilize.rs](crates/track/src/stabilize.rs)
- [crates/track/src/subspace.rs](crates/track/src/subspace.rs)

</details>



This page provides a high-level overview of EffectCraft's subsystems dedicated to motion tracking, video stabilization, segmentation, rotoscoping, and face tracking. These modules leverage state-of-the-art computer vision and AI techniques to automate complex visual effects tasks, enabling enhanced creativity and workflow efficiency. Rather than delving into implementation details here, this page introduces the key subsystems and relates them to each other, linking down to specialized child pages that cover each topic comprehensively.

---

## 2D Tracking and Stabilization

EffectCraft's 2D tracking subsystem is implemented in the `track` crate and is centered on robust sparse feature tracking using the Kanade–Lucas–Tomasi (KLT) algorithm. The tracker identifies strong corner features via the Shi-Tomasi score and follows them through frames using pyramidal normalized cross-correlation and iterative Lucas-Kanade refinement. The tracking supports sub-pixel precision, photometric adaptivity, and confidence evaluation with customizable actions on low-confidence frames (`ConfidenceAction`) such as adapt, extrapolate, or stop tracking [crates/track/src/lib.rs:1-109]().

Building on stable 2D tracks, the stabilization subsystem analyses frame-to-frame camera motion robustly. It fits translation, similarity, and homography models with RANSAC to resist outliers and noisy tracks. Based on these models, the Warp Stabilizer smooths the camera path using Gaussian-weighted averaging or maps every frame to a reference frame ("No Motion"). Stabilization involves framing decisions to crop to valid areas, automatic scaling, and handling of maximum scale constraints [crates/track/src/stabilize.rs:1-160]().

Additionally, the system supports the advanced Subspace Warp technique, which captures complex parallax motion through low-rank factorization of long feature trajectories, followed by a content-preserving mesh warp fitted in least squares. This allows local stabilization beyond simple homographies [crates/track/src/subspace.rs:1-151]().

For full technical details, see the child page [2D Tracking and Stabilization](#6.1).

---

## 3D Camera Tracking

EffectCraft provides a 3D camera tracking pipeline that reconstructs the 3D camera path and scene geometry from 2D feature correspondences tracked over the clip. This subsystem is implemented in the `camtrack` module [crates/track/src/lib.rs:23]() and utilizes classical geometric computer vision methods based on Hartley & Zisserman.

Key features include:

- Extraction of long feature tracks using pyramidal Lucas-Kanade optical flow with forward-backward validation, and continual detection of Shi-Tomasi corners to maintain a sufficient number of features [crates/track/src/camtrack/features.rs:1-126]().

- Geometry and linear algebra utilities for transformations, rotations (Rodrigues formula), and matrix factorization supporting bundle adjustment optimizations and essential matrix estimation [crates/track/src/camtrack/linalg.rs:1-186](), [crates/track/src/camtrack/geometry.rs:1-196]().

- Integration with RANSAC-based robust fitting to estimate camera poses and solve for scene structure.

This 3D tracking enables parallax-aware compositing by providing camera parameters compatible with 3D rendering and augmented reality workflows.

For deeper insight, see the child page [3D Camera Tracking](#6.2).

---

## Roto Brush, Segmentation and Face Tracking

EffectCraft leverages AI-assisted tools for rotoscoping, segmentation, and face tracking, greatly accelerating manual masking and tracking tasks.

### Roto Brush and Segmentation

The `roto` module provides brush-based and polygonal rotoscoping tools for mask creation and manipulation. Segmentation leverages AI models such as MobileSAM for automatic, high-quality object masks from video frames. The `segment` crate integrates with these models, facilitating interactive and batch segmentation workflows. Masks can be tracked frame to frame by following Shi-Tomasi features inside the mask, then fitting motion models (e.g., homography) for smooth propagation [crates/track/src/mask.rs:1-153](). Mask interpolation algorithms achieve seamless transitions between key masks using curve subdivision and shape context cost minimization, implemented in `path::interp` [crates/path/src/interp.rs:1-204]().

### Face Tracking

The `face` module specializes in detecting and tracking facial landmarks, providing robust points for effects such as facial morphs, makeup, or replacement. It uses dedicated landmark detection models and tracks these points over time for consistent, performant face-aware compositing [crates/track/src/lib.rs:24]().

### Content-Aware Fill

While the code snippets do not explicitly show content-aware fill, the combination of segmentation, mask tracking, and interpolation supports such advanced features by maintaining precise object masks aligned with video motion.

For comprehensive coverage, see the child page [Roto Brush, Segmentation and Face Tracking](#6.3).

---

## System Architecture for Tracking and Roto

The subsystems reside primarily in the `effectcraft-track` crate, which serves as the core for motion tracking, roto, and AI-assisted segmentation. The crate orchestrates multiple specialized modules, each responsible for a distinct domain, as visualized below:

```mermaid
graph TD
    subgraph "effectcraft-track Crate"
        L[lib.rs: track::lib.rs] --> K(klt.rs: KLT Tracker, Shi-Tomasi Corners)
        L --> S(solve.rs: Geometric Solvers - Homography, Affine, Similarity)
        L --> F(fit.rs: RANSAC for Robust Model Fitting)
        L --> ST(stabilize.rs: Warp Stabilizer Analysis & Plan)
        L --> SS(subspace.rs: Subspace Warp Stabilization)
        L --> M(mask.rs: Mask Tracking)
        L --> R(roto.rs: Roto Brush Tools)
        L --> CT(camtrack.rs: 3D Camera Tracking)
        L --> FA(face.rs: Face Tracking)
    end

    K -- "Provides features" --> ST
    K -- "Provides features" --> M
    ST -- "Uses" --> S
    ST -- "Uses" --> F
    ST -- "Uses" --> K
    SS -- "Uses" --> S
    SS -- "Uses" --> F
    SS -- "Uses" --> CT
    M -- "Uses" --> S
    M -- "Uses" --> F
    M -- "Uses" --> K
    CT -- "Uses" --> S
    CT -- "Uses" --> F
```
**Diagram: `effectcraft-track` Crate Internal Module Dependencies and Roles**

Sources:
- [crates/track/src/lib.rs:23-30]()
- [crates/track/src/klt.rs:1-168]()
- [crates/track/src/stabilize.rs:1-160]()
- [crates/track/src/solve.rs:1-177]()
- [crates/track/src/fit.rs:1-180]()
- [crates/track/src/subspace.rs:1-151]()
- [crates/track/src/mask.rs:1-153]()

Externally, `effectcraft-track` depends on `effectcraft-raster` for image buffer handling and sampling, and on the `effectcraft-segment` crate for AI-driven segmentation models.

```mermaid
graph TD
    EC[effectcraft-engine] --> ET[effectcraft-track]
    ET --> RASTER[effectcraft-raster]
    ET --> SEGMENT[effectcraft-segment]
    ET --> RAYON[rayon]
    ET --> SERDE[serde / serde_json]
    ET --> WEBTIME[web-time]
```
**Diagram: External Dependencies of `effectcraft-track` Crate**

Sources:
- [crates/track/Cargo.toml:2-18]()

---

## Summary

EffectCraft's tracking, roto, and AI assist subsystem forms a layered and modular framework:

- **2D Tracking & Stabilization** provide stable feature point trajectories and smooth camera motion.
- **3D Camera Tracking** reconstructs spatial camera motion and scene structure.
- **Roto & Segmentation** utilize AI models for semantic masks and facilitate mask tracking and interpolation.
- **Face Tracking** delivers specialized facial landmark detection and tracking.
- All these are structured inside the `effectcraft-track` crate with clear module separation and shared utilities such as geometric solvers and RANSAC fitting.

This page serves as a centralized introduction. Dive into the linked child pages for detailed exploration of each subsystem.

---

For details on specific topics, please refer to the following child pages:

- [2D Tracking and Stabilization](#6.1)
- [3D Camera Tracking](#6.2)
- [Roto Brush, Segmentation and Face Tracking](#6.3)

---

