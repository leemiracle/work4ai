<!-- source: DeepWiki mcp.deepwiki.com · repo albumentations-team/albumentations · page 4 PyTorch Integration · fetched 2026-11-19 -->

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [albumentations/pytorch/transforms.py](albumentations/pytorch/transforms.py)
- [tests/test_crop.py](tests/test_crop.py)
- [tests/test_pytorch.py](tests/test_pytorch.py)

</details>



This document explains how to integrate Albumentations with PyTorch. While Albumentations internally operates on NumPy arrays, PyTorch models require tensor inputs with specific dimension ordering. The transforms covered in this page convert augmented data from NumPy arrays to PyTorch tensors, serving as the bridge between Albumentations augmentations and PyTorch models.

## Tensor Conversion Transforms

Albumentations provides two specialized transforms for converting data to PyTorch tensors:

### ToTensorV2

`ToTensorV2` is the primary transform for converting 2D image data to PyTorch tensors. It handles both single and multi-channel images as well as masks.

**Key features:**
- Converts images from HWC format (Height×Width×Channels) to CHW format (Channels×Height×Width)
- For grayscale images (HW format), adds a channel dimension to create 1HW format
- Preserves the original data type (e.g., uint8 remains uint8)
- Can optionally transpose masks with the `transpose_mask` parameter

**Parameters:**
- `transpose_mask` (bool): Whether to transpose 3D mask dimensions (default: False)
- `p` (float): Probability of applying the transform (default: 1.0)

Sources: [albumentations/pytorch/transforms.py:28-137]()

### ToTensor3D

`ToTensor3D` is specialized for 3D volumetric data, commonly used in medical imaging.

**Key features:**
- Converts volumes from DHWC format (Depth×Height×Width×Channels) to CDHW format (Channels×Depth×Height×Width)
- For single-channel volumes (DHW), adds a channel dimension (1DHW)
- Works with both volumes and 3D masks

**Parameters:**
- `p` (float): Probability of applying the transform (default: 1.0)

Sources: [albumentations/pytorch/transforms.py:140-189]()

## Tensor Dimension Transformations

The following diagram illustrates how dimensions are transformed when converting from NumPy arrays to PyTorch tensors:

```mermaid
flowchart LR
    subgraph "Image Transformation"
        img_numpy["NumPy Image\n(H, W, C)"] --> totensor2["ToTensorV2"] --> img_torch["PyTorch Tensor\n(C, H, W)"]
        img_gray["NumPy Grayscale\n(H, W)"] --> totensor2 --> img_gray_torch["PyTorch Tensor\n(1, H, W)"]
    end
    
    subgraph "3D Volume Transformation"
        vol_numpy["NumPy Volume\n(D, H, W, C)"] --> totensor3["ToTensor3D"] --> vol_torch["PyTorch Tensor\n(C, D, H, W)"]
        vol_gray["NumPy Volume\n(D, H, W)"] --> totensor3 --> vol_gray_torch["PyTorch Tensor\n(1, D, H, W)"]
    end
```

Sources: [albumentations/pytorch/transforms.py:62-86](), [albumentations/pytorch/transforms.py:179-185]()

## Augmentation Pipeline with PyTorch Integration

In a typical workflow, `ToTensorV2` or `ToTensor3D` is used as the final transform in a pipeline:

```mermaid
graph TD
    Original["Original Image\n(NumPy: H×W×C)"] --> 
    Geometric["Geometric Transforms\nResize, Rotate, Crop, etc."] -->
    PixelLevel["Pixel-Level Transforms\nColorJitter, CLAHE, etc."] -->
    Normalize["Normalize\nMean/Std Normalization"] -->
    ToTensor["ToTensorV2\nNumPy → PyTorch"] -->
    Tensor["PyTorch Tensor\n(C×H×W)"] -->
    PyTorchModel["PyTorch Model"]
```

Sources: [tests/test_pytorch.py:12-20](), [tests/test_crop.py:188-217]()

## Usage Examples

### Basic Pipeline

```python
import albumentations as A
from albumentations.pytorch import ToTensorV2

transform = A.Compose([
    A.RandomCrop(height=256, width=256),
    A.HorizontalFlip(p=0.5),
    A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ToTensorV2(),
])

# Apply transforms
augmented = transform(image=image)
image_tensor = augmented["image"]  # PyTorch tensor ready for model input
```

Sources: [tests/test_pytorch.py:12-20]()

### Multiple Data Types

```python
transform = A.Compose(
    [
        A.RandomCrop(height=256, width=256),
        A.HorizontalFlip(p=0.5),
        A.Normalize(),
        ToTensorV2(),
    ],
    bbox_params=A.BboxParams(format='pascal_voc'),
    keypoint_params=A.KeypointParams(format='xy'),
)

augmented = transform(image=image, mask=mask, bboxes=bboxes, keypoints=keypoints)
```

Sources: [tests/test_crop.py:188-217]()

### Working with Masks

For single-channel masks:

```python
transform = A.Compose([
    A.RandomCrop(height=256, width=256),
    A.ToTensorV2(),  # By default, doesn't transpose masks
])
```

For multi-channel masks that need transposition:

```python
transform = A.Compose([
    A.RandomCrop(height=256, width=256),
    A.ToTensorV2(transpose_mask=True),  # Will transpose HWC to CHW
])
```

Sources: [tests/test_pytorch.py:23-62]()

### Batch Processing

`ToTensorV2` can handle batches of images and masks:

```python
transform = A.Compose([A.ToTensorV2()])
result = transform(
    image=image,          # Single image (H, W, C)
    masks=batch_of_masks, # Multiple masks (N, H, W) or (N, H, W, C)
    images=batch_of_images # Multiple images (N, H, W, C)
)
# result["images"] will have shape (N, C, H, W)
```

Sources: [tests/test_pytorch.py:276-298]()

## Integration with PyTorch DataLoaders

To use Albumentations with PyTorch's DataLoader system:

```python
import torch
import albumentations as A
from albumentations.pytorch import ToTensorV2

class Dataset(torch.utils.data.Dataset):
    def __init__(self, images, masks=None, transforms=None):
        self.images = images
        self.masks = masks
        self.transforms = transforms
        
    def __len__(self):
        return len(self.images)
        
    def __getitem__(self, idx):
        image = self.images[idx]
        mask = self.masks[idx] if self.masks is not None else None
        
        if self.transforms:
            augmented = self.transforms(image=image, mask=mask)
            image = augmented["image"]
            if mask is not None:
                mask = augmented["mask"]
                
        return image, mask if mask is not None else image

# Create dataloader
dataset = Dataset(images, masks, transforms=transform)
dataloader = torch.utils.data.DataLoader(dataset, batch_size=32)
```

## Advanced Usage

### ReplayCompose Compatibility

`ToTensorV2` works with `ReplayCompose`, allowing you to replay the same transformations:

```python
aug = A.ReplayCompose([A.ToTensorV2()])
result = aug(image=image, mask=mask)

# Later, apply the same transforms to new data
replayed = A.ReplayCompose.replay(result["replay"], image=new_image, mask=new_mask)
```

Sources: [tests/test_pytorch.py:128-143]()

### Working with Non-Contiguous Arrays

`ToTensorV2` correctly handles non-contiguous arrays that might result from operations like slicing:

```python
img = np.random.randint(0, 256, [100, 100, 3], dtype=np.uint8)
non_contiguous_img = img[::2, ::2, :]  # Non-contiguous due to slicing

transform = A.Compose([A.ToTensorV2()])
result = transform(image=non_contiguous_img)
# result["image"] is a valid tensor with shape (3, 50, 50)
```

Sources: [tests/test_pytorch.py:217-236]()

## Best Practices

1. **Normalization before Tensor Conversion**: Place `Normalize` before `ToTensorV2` in your pipeline
   ```python
   A.Compose([
       # Geometric and pixel transforms
       A.Normalize(),  # Normalize before tensor conversion
       A.ToTensorV2()
   ])
   ```

2. **Data Type Handling**: `ToTensorV2` preserves the input data type. For float tensors, use `ToFloat` before `ToTensorV2`:
   ```python
   A.Compose([
       A.Normalize(),
       A.ToFloat(max_value=255),  # Convert to float [0.0, 1.0]
       A.ToTensorV2()
   ])
   ```

3. **Transform Order**: Follow this general order for optimal results:
   ```python
   A.Compose([
       # 1. Spatial/geometric transforms
       A.RandomCrop(height=256, width=256),
       A.HorizontalFlip(p=0.5),
       
       # 2. Pixel-level transforms
       A.ColorJitter(),
       
       # 3. Normalization
       A.Normalize(),
       
       # 4. Tensor conversion (always last)
       A.ToTensorV2()
   ])
   ```

Sources: [tests/test_pytorch.py:239-254](), [tests/test_crop.py:188-217]()

---

