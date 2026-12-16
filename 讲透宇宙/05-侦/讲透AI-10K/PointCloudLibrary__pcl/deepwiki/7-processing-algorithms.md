<!-- source: DeepWiki mcp.deepwiki.com · repo PointCloudLibrary/pcl · page 7 Processing Algorithms · fetched 2026-11-19 -->

# Processing Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/content/exceptions_guide.rst](doc/advanced/content/exceptions_guide.rst)
- [features/CMakeLists.txt](features/CMakeLists.txt)
- [filters/CMakeLists.txt](filters/CMakeLists.txt)
- [io/CMakeLists.txt](io/CMakeLists.txt)
- [kdtree/CMakeLists.txt](kdtree/CMakeLists.txt)
- [keypoints/CMakeLists.txt](keypoints/CMakeLists.txt)
- [octree/CMakeLists.txt](octree/CMakeLists.txt)
- [people/CMakeLists.txt](people/CMakeLists.txt)
- [registration/CMakeLists.txt](registration/CMakeLists.txt)
- [registration/include/pcl/registration/exceptions.h](registration/include/pcl/registration/exceptions.h)
- [registration/include/pcl/registration/gicp.h](registration/include/pcl/registration/gicp.h)
- [registration/include/pcl/registration/ia_ransac.h](registration/include/pcl/registration/ia_ransac.h)
- [registration/include/pcl/registration/icp.h](registration/include/pcl/registration/icp.h)
- [registration/include/pcl/registration/icp_nl.h](registration/include/pcl/registration/icp_nl.h)
- [registration/include/pcl/registration/impl/gicp.hpp](registration/include/pcl/registration/impl/gicp.hpp)
- [registration/include/pcl/registration/impl/ia_ransac.hpp](registration/include/pcl/registration/impl/ia_ransac.hpp)
- [registration/include/pcl/registration/impl/icp.hpp](registration/include/pcl/registration/impl/icp.hpp)
- [registration/include/pcl/registration/impl/icp_nl.hpp](registration/include/pcl/registration/impl/icp_nl.hpp)
- [registration/include/pcl/registration/impl/ndt.hpp](registration/include/pcl/registration/impl/ndt.hpp)
- [registration/include/pcl/registration/impl/ndt_2d.hpp](registration/include/pcl/registration/impl/ndt_2d.hpp)
- [registration/include/pcl/registration/impl/registration.hpp](registration/include/pcl/registration/impl/registration.hpp)
- [registration/include/pcl/registration/ndt.h](registration/include/pcl/registration/ndt.h)
- [registration/include/pcl/registration/ndt_2d.h](registration/include/pcl/registration/ndt_2d.h)
- [registration/include/pcl/registration/registration.h](registration/include/pcl/registration/registration.h)
- [registration/src/icp.cpp](registration/src/icp.cpp)
- [registration/src/transformation_estimation_lm.cpp](registration/src/transformation_estimation_lm.cpp)
- [registration/src/transformation_estimation_svd.cpp](registration/src/transformation_estimation_svd.cpp)
- [sample_consensus/CMakeLists.txt](sample_consensus/CMakeLists.txt)
- [segmentation/CMakeLists.txt](segmentation/CMakeLists.txt)
- [surface/CMakeLists.txt](surface/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/convert_pcd_ascii_binary.cpp](tools/convert_pcd_ascii_binary.cpp)
- [tools/converter.cpp](tools/converter.cpp)
- [tools/hdl_grabber_example.cpp](tools/hdl_grabber_example.cpp)
- [tools/openni_grabber_depth_example.cpp](tools/openni_grabber_depth_example.cpp)
- [tools/openni_grabber_example.cpp](tools/openni_grabber_example.cpp)
- [tools/openni_pcd_recorder.cpp](tools/openni_pcd_recorder.cpp)
- [visualization/CMakeLists.txt](visualization/CMakeLists.txt)

</details>



PCL provides a comprehensive set of algorithmic modules for processing 3D point cloud data. These modules transform raw point clouds into meaningful representations through filtering, feature extraction, segmentation, registration, and surface reconstruction. This page provides an overview of all processing algorithm modules and their interdependencies.

## Module Overview

PCL's processing algorithms are organized into the following modules:

| Module | Description | Key Dependencies |
|--------|-------------|------------------|
| `pcl_filters` | Point cloud filtering, downsampling, outlier removal | common, sample_consensus, search, kdtree, octree |
| `pcl_features` | Local and global feature descriptors, normal estimation | common, search, kdtree, octree, filters, 2d |
| `pcl_sample_consensus` | RANSAC-based model fitting | common, search |
| `pcl_segmentation` | Point cloud partitioning and clustering | common, geometry, search, sample_consensus, kdtree, octree, features, filters, ml |
| `pcl_registration` | Point cloud alignment algorithms | common, octree, kdtree, search, sample_consensus, features, filters |
| `pcl_surface` | Surface reconstruction and mesh generation | common, search, kdtree, octree (optional: qhull, vtk) |
| `pcl_keypoints` | Salient point detection | common, search, kdtree, octree, features, filters |
| `pcl_people` | Human detection from point clouds | common, kdtree, search, sample_consensus, filters, io, visualization, geometry, segmentation, octree |
| `pcl_ml` | Machine learning utilities (SVM, k-means) | common |

Sources: [filters/CMakeLists.txt:1-6](), [features/CMakeLists.txt:1-6](), [sample_consensus/CMakeLists.txt:1-6](), [segmentation/CMakeLists.txt:1-6](), [registration/CMakeLists.txt:1-6](), [surface/CMakeLists.txt:1-7](), [keypoints/CMakeLists.txt:1-6](), [people/CMakeLists.txt:1-6]()

## Module Dependency Graph

The following diagram shows how PCL's processing algorithm modules depend on each other. Modules at the bottom provide fundamental capabilities used by higher-level modules.

```mermaid
graph TB
    subgraph "Foundation Modules"
        common["pcl_common<br/>Point types, transformations"]
        search["pcl_search<br/>Search interface"]
        kdtree["pcl_kdtree<br/>k-NN search"]
        octree["pcl_octree<br/>Spatial partitioning"]
        geometry["pcl_geometry"]
        ml["pcl_ml<br/>SVM, k-means"]
        twod["pcl_2d"]
    end
    
    subgraph "Core Processing Modules"
        sample_consensus["pcl_sample_consensus<br/>RANSAC, model fitting"]
        filters["pcl_filters<br/>VoxelGrid, PassThrough,<br/>StatisticalOutlierRemoval"]
        features["pcl_features<br/>Normals, FPFH, PFH,<br/>SHOT, VFH"]
    end
    
    subgraph "High-Level Analysis Modules"
        segmentation["pcl_segmentation<br/>Clustering, region growing,<br/>plane extraction"]
        registration["pcl_registration<br/>ICP, GICP, NDT"]
        surface["pcl_surface<br/>Poisson, MarchingCubes,<br/>ConvexHull"]
        keypoints["pcl_keypoints<br/>Harris3D, SIFT, ISS"]
        people["pcl_people<br/>Person detection"]
    end
    
    common --> search
    common --> kdtree
    common --> octree
    common --> geometry
    common --> ml
    common --> twod
    
    common --> sample_consensus
    search --> sample_consensus
    
    common --> filters
    sample_consensus --> filters
    search --> filters
    kdtree --> filters
    octree --> filters
    
    common --> features
    search --> features
    kdtree --> features
    octree --> features
    filters --> features
    twod --> features
    
    common --> segmentation
    geometry --> segmentation
    search --> segmentation
    sample_consensus --> segmentation
    kdtree --> segmentation
    octree --> segmentation
    features --> segmentation
    filters --> segmentation
    ml --> segmentation
    
    common --> registration
    octree --> registration
    kdtree --> registration
    search --> registration
    sample_consensus --> registration
    features --> registration
    filters --> registration
    
    common --> surface
    search --> surface
    kdtree --> surface
    octree --> surface
    
    common --> keypoints
    search --> keypoints
    kdtree --> keypoints
    octree --> keypoints
    features --> keypoints
    filters --> keypoints
    
    common --> people
    kdtree --> people
    search --> people
    sample_consensus --> people
    filters --> people
    segmentation --> people
    octree --> people
    
    style common fill:#f9f9f9
    style search fill:#f9f9f9
    style kdtree fill:#f9f9f9
    style octree fill:#f9f9f9
```

Sources: [filters/CMakeLists.txt:3](), [features/CMakeLists.txt:3](), [sample_consensus/CMakeLists.txt:3](), [segmentation/CMakeLists.txt:3](), [registration/CMakeLists.txt:3](), [surface/CMakeLists.txt:3](), [keypoints/CMakeLists.txt:3](), [people/CMakeLists.txt:3]()

## Algorithm Module Descriptions

### Filters Module (`pcl_filters`)

The filters module provides algorithms for preprocessing point clouds: downsampling, cropping, outlier removal, and smoothing. All filter classes inherit from `pcl::Filter<PointT>` or `pcl::FilterIndices<PointT>`.

**Key Classes:**
- `VoxelGrid` - Downsamples using a 3D voxel grid
- `PassThrough` - Filters based on field value ranges
- `StatisticalOutlierRemoval` - Removes sparse outliers
- `RadiusOutlierRemoval` - Removes points with too few neighbors
- `ExtractIndices` - Extracts/removes points by indices
- `CropBox` - Crops to a 3D box region
- `FastBilateralFilter` - Smooths while preserving edges

Sources: [filters/CMakeLists.txt:52-89](), [tools/CMakeLists.txt:151-218]()

### Features Module (`pcl_features`)

The features module computes local and global descriptors that characterize point cloud geometry. All feature estimators inherit from `pcl::Feature<PointInT, PointOutT>`.

**Key Classes:**
- `NormalEstimation` / `NormalEstimationOMP` - Surface normal computation
- `FPFHEstimation` - Fast Point Feature Histograms
- `PFHEstimation` - Point Feature Histograms  
- `SHOTEstimation` / `SHOTEstimationOMP` - Signature of Histograms of Orientations
- `VFHEstimation` - Viewpoint Feature Histogram (global descriptor)
- `BoundaryEstimation` - Boundary point detection
- `PrincipalCurvaturesEstimation` - Surface curvature

Sources: [features/CMakeLists.txt:14-65](), [tools/CMakeLists.txt:245-263]()

### Sample Consensus Module (`pcl_sample_consensus`)

The sample_consensus module implements RANSAC and related algorithms for robust model fitting. It uses `pcl::SampleConsensusModel` classes to define geometric models and `pcl::SampleConsensus` classes for optimization methods.

**Key Classes:**
- `SACSegmentation` - Segments shapes using RANSAC
- `RandomSampleConsensus` (RANSAC) - Standard RANSAC
- `MEstimatorSampleConsensus` (MSAC) - M-estimator variant
- `SampleConsensusModelPlane` - Plane model
- `SampleConsensusModelSphere` - Sphere model
- `SampleConsensusModelCylinder` - Cylinder model

Sources: [sample_consensus/CMakeLists.txt:14-31](), [sample_consensus/CMakeLists.txt:33-63]()

### Segmentation Module (`pcl_segmentation`)

The segmentation module partitions point clouds into meaningful regions using clustering, region growing, and model-based methods.

**Key Classes:**
- `SACSegmentation` / `SACSegmentationFromNormals` - RANSAC-based segmentation
- `EuclideanClusterExtraction` - Euclidean distance-based clustering
- `RegionGrowing` / `RegionGrowingRGB` - Region growing segmentation
- `OrganizedConnectedComponentSegmentation` - Fast segmentation for organized clouds
- `MinCutSegmentation` - Graph-cut based segmentation
- `ConditionalEuclideanClustering` - Clustering with custom conditions
- `SupervoxelClustering` - Over-segmentation into supervoxels

Sources: [segmentation/CMakeLists.txt:14-34](), [segmentation/CMakeLists.txt:36-69](), [tools/CMakeLists.txt:175-181]()

### Keypoints Module (`pcl_keypoints`)

The keypoints module detects salient points suitable for establishing correspondences. All keypoint detectors inherit from `pcl::Keypoint<PointInT, PointOutT>`.

**Key Classes:**
- `HarrisKeypoint3D` - Harris corner detector (3D)
- `SIFTKeypoint` - Scale-Invariant Feature Transform
- `ISSKeypoint3D` - Intrinsic Shape Signatures
- `SUSANKeypoint` - Smallest Univalue Segment Assimilating Nucleus
- `AgastKeypoint2D` - AGAST corner detector (2D)
- `TrajkovicKeypoint3D` - Trajkovic corner detector (3D)

Sources: [keypoints/CMakeLists.txt:14-26](), [keypoints/CMakeLists.txt:28-42]()

### People Module (`pcl_people`)

The people module provides algorithms for detecting humans in 3D point clouds using ground plane detection and HOG-based classification.

**Key Classes:**
- `GroundBasedPeopleDetectionApp` - Main person detection application
- `PersonClassifier` - SVM-based person classifier
- `HeightMap2D` - 2D height map representation

Sources: [people/CMakeLists.txt:14-29](), [people/CMakeLists.txt:31-33]()

## Registration Algorithms

Registration algorithms align multiple point clouds by finding the transformation that minimizes distances between corresponding points. The base class `pcl::Registration<PointSource, PointTarget, Scalar>` provides common infrastructure.

### Registration Class Hierarchy

```mermaid
classDiagram
    class PCLBase {
        +setInputCloud()
        +setIndices()
        #input_
        #indices_
    }
    
    class Registration {
        +setInputSource()
        +setInputTarget()
        +setMaxCorrespondenceDistance()
        +setTransformationEpsilon()
        +setMaximumIterations()
        +align()
        +getFinalTransformation()
        #transformation_
        #final_transformation_
        #correspondence_estimation_
        #transformation_estimation_
        #correspondence_rejectors_
    }
    
    class IterativeClosestPoint {
        +setUseReciprocalCorrespondences()
        #convergence_criteria_
        #computeTransformation()
    }
    
    class GeneralizedIterativeClosestPoint {
        +setSourceCovariances()
        +setTargetCovariances()
        +setCorrespondenceRandomness()
        +setRotationEpsilon()
        +useBFGS()
        -k_correspondences_
        -gicp_epsilon_
        -input_covariances_
        -target_covariances_
        -mahalanobis_
        #estimateRigidTransformationBFGS()
        #estimateRigidTransformationNewton()
    }
    
    class NormalDistributionsTransform {
        +setResolution()
        +setStepSize()
        +setOulierRatio()
        -resolution_
        -step_size_
        -outlier_ratio_
        -target_cells_
        #computeTransformation()
        #computeDerivatives()
        #computeStepLengthMT()
    }
    
    class SampleConsensusInitialAlignment {
        +setSourceFeatures()
        +setTargetFeatures()
        +setMinSampleDistance()
        +setNumberOfSamples()
        -min_sample_distance_
        -nr_samples_
    }
    
    PCLBase <|-- Registration
    Registration <|-- IterativeClosestPoint
    IterativeClosestPoint <|-- GeneralizedIterativeClosestPoint
    Registration <|-- NormalDistributionsTransform
    Registration <|-- SampleConsensusInitialAlignment
```

Sources: [registration/include/pcl/registration/registration.h:56-122](), [registration/include/pcl/registration/icp.h:97-176](), [registration/include/pcl/registration/gicp.h:74-153](), [registration/include/pcl/registration/ndt.h:65-104](), [registration/include/pcl/registration/ia_ransac.h:47-54]()

### Iterative Closest Point (ICP)

`IterativeClosestPoint<PointSource, PointTarget, Scalar>` implements the standard ICP algorithm with SVD-based transformation estimation.

**Key Methods:**
- `setInputSource()` / `setInputTarget()` - Set clouds to align
- `setMaxCorrespondenceDistance()` - Maximum distance for correspondences
- `setTransformationEpsilon()` - Convergence threshold for transformation change
- `setEuclideanFitnessEpsilon()` - Convergence threshold for fitness score
- `setUseReciprocalCorrespondences()` - Enable reciprocal correspondence filtering
- `align(output, guess)` - Perform alignment with optional initial guess

The algorithm iteratively: (1) finds correspondences, (2) rejects outliers, (3) estimates transformation, (4) transforms source cloud, (5) checks convergence.

Sources: [registration/include/pcl/registration/icp.h:97-176](), [registration/include/pcl/registration/impl/icp.hpp:115-175](), [tools/CMakeLists.txt:285-308]()

### Generalized ICP (GICP)

`GeneralizedIterativeClosestPoint<PointSource, PointTarget, Scalar>` extends ICP by modeling points as Gaussian distributions with anisotropic covariances, making it more robust to noise.

**Key Methods:**
- `setSourceCovariances()` / `setTargetCovariances()` - Provide pre-computed covariances
- `setCorrespondenceRandomness()` - Number of neighbors for covariance estimation (default: 20)
- `setRotationEpsilon()` - Convergence threshold for rotation
- `useBFGS()` - Switch from Newton to BFGS optimizer
- `setMaxInnerIterations()` - Maximum optimizer iterations per ICP iteration

GICP computes covariances from local neighborhoods using `computeCovariances()` and optimizes using either Newton's method or BFGS. The Mahalanobis distance incorporates local surface structure.

Sources: [registration/include/pcl/registration/gicp.h:74-153](), [registration/include/pcl/registration/impl/gicp.hpp:48-151](), [registration/include/pcl/registration/impl/gicp.hpp:294-368]()

### Normal Distributions Transform (NDT)

`NormalDistributionsTransform<PointSource, PointTarget, Scalar>` represents the target cloud as a grid of normal distributions and optimizes alignment using Newton's method with line search.

**Key Methods:**
- `setResolution()` - Voxel size for NDT grid (default: 1.0)
- `setStepSize()` - Initial Newton step size (default: 0.1)
- `setOutlierRatio()` - Expected ratio of outliers (default: 0.55)

NDT uses `VoxelGridCovariance` to build the target representation and `computeDerivatives()` / `computeHessian()` for optimization. The More-Thuente line search ensures sufficient decrease.

Sources: [registration/include/pcl/registration/ndt.h:65-104](), [registration/include/pcl/registration/impl/ndt.hpp:46-181]()

### Sample Consensus Initial Alignment (SAC-IA)

`SampleConsensusInitialAlignment<PointSource, PointTarget, FeatureT>` performs feature-based global registration without requiring an initial guess. It uses RANSAC to find correspondences based on feature descriptors.

**Key Methods:**
- `setSourceFeatures()` / `setTargetFeatures()` - Set feature descriptors
- `setMinSampleDistance()` - Minimum distance between samples
- `setNumberOfSamples()` - Number of sample points (default: 3)
- `setCorrespondenceRandomness()` - Number of nearest features to consider

Sources: [registration/include/pcl/registration/ia_ransac.h:47-104](), [registration/include/pcl/registration/impl/ia_ransac.hpp:42-149]()

## Surface Reconstruction Algorithms

Surface reconstruction algorithms generate mesh representations from point clouds. The base class `pcl::SurfaceReconstruction<PointInT>` provides the interface.

### Surface Class Hierarchy

```mermaid
classDiagram
    class PCLBase {
        +setInputCloud()
        +setIndices()
        #input_
        #indices_
    }
    
    class SurfaceReconstruction {
        +reconstruct()
        +performReconstruction()
    }
    
    class MeshConstruction {
        +reconstruct()
        +performReconstruction()
    }
    
    class MovingLeastSquares {
        +setSearchRadius()
        +setPolynomialOrder()
        +setUpsamplingMethod()
        +setComputeNormals()
        +process()
        -search_radius_
        -polynomial_order_
        -upsample_method_
        -sqr_gauss_param_
        #performProcessing()
        #performUpsampling()
    }
    
    class ConvexHull {
        +setDimension()
        +setComputeAreaVolume()
        +performReconstruction()
        -dimension_
        -compute_area_
        #performReconstruction2D()
        #performReconstruction3D()
    }
    
    class ConcaveHull {
        +setAlpha()
        +setKeepInformation()
        +performReconstruction()
        -alpha_
        -keep_information_
    }
    
    class Poisson {
        +setDepth()
        +setMinDepth()
        +setPointWeight()
        +setSolverDivide()
        +setIsoDivide()
        -depth_
        -solver_divide_
        -iso_divide_
    }
    
    class MarchingCubes {
        +setIsoLevel()
        +setGridResolution()
        +setPercentageExtendGrid()
        -iso_level_
        -res_x_
        -res_y_
        -res_z_
    }
    
    class GreedyProjectionTriangulation {
        +setSearchRadius()
        +setMu()
        +setMaximumNearestNeighbors()
        -search_radius_
        -mu_
        -nnn_
        -minimum_angle_
        -maximum_angle_
    }
    
    class OrganizedFastMesh {
        +setTrianglePixelSize()
        +setTriangulationType()
        +setMaxEdgeLength()
        -triangle_pixel_size_
        -triangulation_type_
    }
    
    PCLBase <|-- SurfaceReconstruction
    PCLBase <|-- MeshConstruction
    SurfaceReconstruction <|-- MovingLeastSquares
    MeshConstruction <|-- ConvexHull
    ConvexHull <|-- ConcaveHull
    MeshConstruction <|-- Poisson
    MeshConstruction <|-- MarchingCubes
    MeshConstruction <|-- GreedyProjectionTriangulation
    MeshConstruction <|-- OrganizedFastMesh
```

Sources: [surface/CMakeLists.txt:116-136](), [surface/CMakeLists.txt:138-155]()

### Moving Least Squares (MLS)

`MovingLeastSquares<PointInT, PointOutT>` smooths and resamples point clouds by fitting local polynomial surfaces.

**Key Methods:**
- `setSearchRadius()` - Neighborhood radius (required)
- `setPolynomialOrder()` - Polynomial degree (default: 2)
- `setComputeNormals()` - Whether to estimate normals
- `setUpsamplingMethod()` - Method for increasing point density
- `process(output)` - Perform smoothing/upsampling

**Upsampling Methods:**
- `NONE` - Only project input points
- `SAMPLE_LOCAL_PLANE` - Sample from local tangent planes
- `RANDOM_UNIFORM_DENSITY` - Add uniformly distributed points
- `VOXEL_GRID_DILATION` - Fill holes using voxel dilation
- `DISTINCT_CLOUD` - Project separate cloud onto surface

The algorithm performs radius search using `search_method_->radiusSearch()` and fits polynomials via `computeMLSPointNormal()`.

Sources: [surface/CMakeLists.txt:125](), [tools/CMakeLists.txt:184-186]()

### Convex Hull

`ConvexHull<PointInT>` computes the convex hull using the Qhull library. It supports 2D and 3D hulls.

**Key Methods:**
- `setDimension()` - Force 2D or 3D (default: auto-detect)
- `setComputeAreaVolume()` - Calculate area/volume
- `performReconstruction()` - Compute hull mesh

The implementation calls `performReconstruction2D()` or `performReconstruction3D()` based on dimensionality.

Sources: [surface/CMakeLists.txt:16-28](), [tools/CMakeLists.txt:276-281]()

### Concave Hull

`ConcaveHull<PointInT>` extends `ConvexHull` to compute tighter alpha-shape hulls.

**Key Methods:**
- `setAlpha()` - Maximum edge length (required)
- `setKeepInformation()` - Store intermediate data

Smaller alpha values produce tighter hulls with more detail.

Sources: [surface/CMakeLists.txt:16-28]()

### Poisson Surface Reconstruction

`Poisson<PointNT>` performs screened Poisson surface reconstruction from oriented points.

**Key Methods:**
- `setDepth()` - Octree depth (higher = more detail)
- `setMinDepth()` - Minimum octree depth
- `setPointWeight()` - Weight for data term
- `setSolverDivide()` / `setIsoDivide()` - Solver parameters

Requires normals as input. Uses the Poisson algorithm from Kazhdan et al.

Sources: [surface/CMakeLists.txt:109-114](), [surface/CMakeLists.txt:153](), [tools/CMakeLists.txt:272-273]()

### Marching Cubes

`MarchingCubes<PointNT>` extracts isosurfaces from implicit functions using the marching cubes algorithm.

**Key Methods:**
- `setIsoLevel()` - Isosurface level
- `setGridResolution()` - Grid dimensions
- `setPercentageExtendGrid()` - Grid padding

Variants include `MarchingCubesHoppe` (signed distance) and `MarchingCubesRBF` (radial basis functions).

Sources: [surface/CMakeLists.txt:121-123](), [tools/CMakeLists.txt:266-267]()

### Greedy Projection Triangulation

`GreedyProjectionTriangulation<PointNT>` creates triangular meshes by projecting points onto local tangent planes.

**Key Methods:**
- `setSearchRadius()` - Maximum edge length
- `setMu()` - Distance multiplier for nearest neighbors
- `setMaximumNearestNeighbors()` - Maximum neighbors to consider
- `setMinimumAngle()` / `setMaximumAngle()` - Angle constraints

Fast and works well for smooth surfaces. Requires normals.

Sources: [surface/CMakeLists.txt:119](), [tools/CMakeLists.txt:269-270]()

### Organized Fast Mesh

`OrganizedFastMesh<PointInT>` generates meshes from organized (camera-captured) point clouds.

**Key Methods:**
- `setTrianglePixelSize()` - Triangle size in pixels
- `setTriangulationType()` - Triangulation pattern
- `setMaxEdgeLength()` - Maximum edge length

Very efficient for organized clouds. Supports different triangle patterns (quad mesh, adaptive cut).

Sources: [surface/CMakeLists.txt:126]()

### Texture Mapping

`TextureMapping<PointInT>` projects textures onto meshes.

**Key Methods:**
- `mapTexture2Mesh()` - Apply texture from images
- `mapTexture2MeshUV()` - Use UV coordinates

Supports camera-based projection and manual UV mapping.

Sources: [surface/CMakeLists.txt:129]()

## Common Processing Patterns

### Algorithm Base Classes

Most PCL algorithms follow common patterns through inheritance:

1. **`PCLBase<PointT>`** - Base for all algorithms
   - `setInputCloud()` / `getInputCloud()`
   - `setIndices()` / `getIndices()`
   - `initCompute()` / `deinitCompute()`

2. **`Feature<PointInT, PointOutT>`** - Base for feature estimators
   - `setSearchMethod()` - Set KdTree for neighbor search
   - `setKSearch()` / `setRadiusSearch()` - Neighborhood size
   - `compute()` - Compute features

3. **`Filter<PointT>`** / **`FilterIndices<PointT>`** - Base for filters
   - `setFilterFieldName()` - Field to filter on
   - `setFilterLimits()` - Filter range
   - `filter()` - Apply filter

4. **`Registration<PointSource, PointTarget, Scalar>`** - Base for registration
   - `setInputSource()` / `setInputTarget()` - Set clouds
   - `setMaxCorrespondenceDistance()` - Correspondence threshold
   - `align()` - Perform alignment
   - `getFinalTransformation()` - Get result

Sources: [registration/include/pcl/registration/registration.h:56-122](), [registration/include/pcl/registration/impl/registration.hpp:45-101]()

### Typical Processing Pipeline

```mermaid
graph LR
    Input["Input Cloud<br/>PointCloud&lt;PointT&gt;"]
    Filter["Filter<br/>VoxelGrid,<br/>PassThrough"]
    Normal["Normal Estimation<br/>NormalEstimation"]
    Feature["Feature Extraction<br/>FPFHEstimation"]
    Segment["Segmentation<br/>EuclideanClusterExtraction"]
    Register["Registration<br/>ICP, GICP"]
    Surface["Surface Reconstruction<br/>Poisson,<br/>MarchingCubes"]
    Output["Output<br/>Mesh or<br/>Aligned Cloud"]
    
    Input --> Filter
    Filter --> Normal
    Normal --> Feature
    Feature --> Segment
    Normal --> Register
    Segment --> Register
    Normal --> Surface
    Register --> Output
    Surface --> Output
```

Sources: [filters/CMakeLists.txt:3](), [features/CMakeLists.txt:3](), [segmentation/CMakeLists.txt:3](), [registration/CMakeLists.txt:3](), [surface/CMakeLists.txt:3]()

## Best Practices and Usage Guidelines

### Algorithm Selection Guidelines

| Task | Recommended Algorithm | When to Use |
|------|------------------------|------------|
| Surface smoothing and upsampling | MovingLeastSquares | For noisy data or when increased point density is needed |
| Boundary extraction | ConvexHull/ConcaveHull | When you need to extract the outer shape of a point cloud |
| Simple point cloud alignment | IterativeClosestPoint | When you have a good initial alignment and relatively clean data |
| Aligning complex geometry | GeneralizedIterativeClosestPoint | When standard ICP fails or for better accuracy with complex surfaces |
| Aligning sparse point clouds | NormalDistributionsTransform | When dealing with sparse data or when ICP performs poorly |
| Alignment without initial estimate | PPFRegistration | When no initial alignment is available or for object recognition |

### Performance Considerations

1. **Pre-process your data:**
   - Remove outliers and noise before applying algorithms
   - Downsample very dense point clouds for faster processing

2. **Algorithm-specific optimizations:**
   - For MLS: Choose appropriate search radius based on point cloud density
   - For ICP/GICP: Provide good initial alignment when possible
   - For NDT: Adjust resolution based on point cloud density and feature size

3. **Parallel processing:**
   - Many algorithms (MLS, GICP) support multi-threading
   - Set number of threads appropriately for your hardware

Sources: [surface/include/pcl/surface/impl/mls.hpp:291-306](https://github.com/PointCloudLibrary/pcl/blob/master/surface/include/pcl/surface/impl/mls.hpp#L291-L306), [registration/include/pcl/registration/gicp.h:482-488](https://github.com/PointCloudLibrary/pcl/blob/master/registration/include/pcl/registration/gicp.h#L482-L488)

## Conclusion

PCL provides a comprehensive set of processing algorithms for 3D point cloud data, from surface reconstruction and manipulation to alignment of multiple scans. These algorithms form the core of many point cloud processing pipelines and are designed to be both efficient and adaptable to different types of input data and tasks.

When implementing these algorithms, it's important to understand their parameters and constraints, and to select the most appropriate algorithm for your specific use case. Pre-processing steps such as filtering and normal estimation can significantly improve the results of these algorithms.

For more detailed information about specific algorithms, refer to the [Surface](#7.1) and [Registration](#7.2) subsections, as well as the PCL documentation and API reference.

---

