# explain 04：Face_Detection/align_warp_back_multiple_dlib.py —— 贴回融合

## 角色定位
四阶段管线的收官（Stage4）：把 Stage3 修复好的 256×256 对齐脸，**色调校正后逆变换贴回原图**。这是深度修复与传统 CV 的接口——模型管"修"，本文件管"放"，放不好则一切白修。全文件零神经网络，纯 numpy/skimage/cv2 几何与统计运算，CPU 可跑。

## 内部结构
生产主循环（`:367-431`）逐图逐脸：
- `:368-369` 遍历 origin_url；`:384-386` dlib `landmark_locator` 定位 68 点后 `search()` 重排眼点；
- `:389` `compute_transformation_matrix(image, current_fl, False, target_face_scale=1.3)` 重算对齐仿射（注意贴回侧放大系数 1.3，脸区域略放大），`:390` `warp` 到 256×256 对齐坐标系，`:391-394` 同变换生成 forward_mask（order=0 最近邻）；
- `:398-404` `replace_url` 非空时按 `{原图名}_{face_id+1}.png` 命名规则从 Stage3 输出目录捞修复脸；
- `:407-411` 色调校正：转 BGR 后 `match_histograms(B, A)`（`:62` 定义，内部 `calculate_lookup`（`:44`）逐通道 CDF 查找表）把修复脸分布拉向原图区域分布；
- `:413-427` `affine_inverse` 逆 warp 回原尺寸（脸 order=3 双三次、mask order=0 最近邻）；
- `:428` **唯一融合调用** `blur_blending_cv2(warped_back, blended, backward_mask)`——高斯羽化 mask 线性混合；`:431` io.imsave 落盘。

工具函数群（多数为遗产）：`:148` `compute_inverse_transformation_matrix`（逆仿射，供推理复算）；`:239` `Poisson_blending`（手写 Jacobi 迭代解拉普拉斯方程）与 `:235` 注释掉的旧版；`:259` `Poisson_B`（cv2.seamlessClone 封装）；`:270` `seamless_clone`（算 mask 外接框与中心、`w<4 or h<4` 时直接返回底图的防御分支）；`:198` `blur_blending`（PIL 距离场版）与 `:217` `blur_blending_cv2`（生产版）。

## 外部连接
上游：`detect_all_dlib(_HR).py` 产的 landmark 与目录约定、`Face_Enhancement/test_face.py` 的 `each_img` 输出目录（`run.py:178` 把它接进 `--replace_url`）。`run.py:190-196` 与 GUI/predict 的 stage_4_command 调本文件。HR 兄弟 `align_warp_back_multiple_dlib_HR.py` 逐行近同，仅对齐坐标系 256→512（:389/:390 的 512 变体）。

## 数据流
landmark json（隐含于重定位）+ 修复脸 png → 直方图匹配 → 逆 warp → 羽化混合 → final_output。参数三件套 `--origin_url/--replace_url/--save_url`（`:350` 附近 argparse）。

## 设计决策
- **直方图匹配先行**：SPADE 修复脸色调分布与老照片底色天然有偏差，先对齐一阶统计再融合，防"补丁脸"——这一步真在跑。
- **勘误（重磅）：融合策略"三级路由"实为死代码**——`seamless_clone`/`Poisson_blending`/`Poisson_B`/`blur_blending`（PIL 版）在两个贴回脚本中全部零调用（grep 实证），生产路径自始至终只有 `blur_blending_cv2` 羽化一条。README 论文口径的泊松融合在本仓未接线。
- `target_face_scale=1.3` 放大对齐区域：给羽化边缘留过渡带；forward_mask 走最近邻插值（`:393` order=0）保证 mask 边界不糊，这两处都是肉眼自然的工程细节。

## 新人提示
- 想试泊松/seamlessClone 效果：在 `:428` 换调用即可，函数都是现成的（这正是它们留着的原因）。
- 贴回错位先查 `:389` 的 `target_face_scale` 与 HR 线的 512 坐标系；修复脸文件名必须严格 `{原名}_{序号}.png`，改名会静默跳过（`replace_url` 存在性判断容错掉）。
- 改一处记得查 HR 兄弟文件——两文件 99% 同文。
