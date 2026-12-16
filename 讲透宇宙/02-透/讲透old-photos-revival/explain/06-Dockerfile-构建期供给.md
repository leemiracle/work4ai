# explain 06：Dockerfile —— 构建期供给与"仓库不完整"的真相

## 角色定位
本仓唯一镜像构建文件，也是理解项目可运行形态的**钥匙**：仓库本身不自足——权重、sync_batchnorm、dlib 模型、SPADE 上游全部缺位，由 Dockerfile 在构建期补齐。镜像基底 `nvidia/cuda:11.1-base-ubuntu20.04`（`:1`），入口 `CMD ["python3", "run.py"]`（末行）。

## 内部结构（逐段锚定）
- `:3` apt 装系统依赖（git/bzip2/wget/unzip/pip3/cmake/mesa/gtk——dlib 编译与图像 GUI 的底料），`ADD . /app` 拷仓。
- `:6-10` 第一处 sync_batchnorm 供给：`git clone vacancy/Synchronized-BatchNorm-PyTorch` 后 `cp -rf .../sync_batchnorm` 进 `Face_Enhancement/models/networks/`。
- `:12-16` 第二处：同样操作进 `Global/detection_models/`。
- `:18-21` wget dlib `shape_predictor_68_face_landmarks.dat` 到 `Face_Detection/`。
- `:23-31` 两线 checkpoints.zip 下载解压（`facevc.blob.core.windows.net`）——推理权重的唯一来源。
- `:33/35/37` 三连 pip：numpy→dlib→`-r requirements.txt`。
- `:39-40` `git clone NVlabs/SPADE` 并装其 requirements（人脸线上游依赖链）。

## 外部连接
兄弟部署件：`ansible.yaml`（裸机等价 playbook——`pre_tasks` 装系统包 python3/venv/git/unzip/lbzip2/build-essential/cmake/ffmpeg/libsm6/libxext6/mesa，`tasks` git clone 本仓→venv→同套下载；头部注明 Ubuntu 18.04/20.04 与 Debian 10 实测）、`kubernetes-pod.yml`（挂 `/srv/in`、`/srv/out` 为输入输出卷，command 跑 `python /app/run.py --with_scratch`）、`cog.yaml`+`predict.py`（Replicate 云端路径，Python 3.8+torch 1.8.0 锁版本）、根级 `download-weights` 脚本（无扩展名 shell：克隆 sync_batchnorm 两处+下载 dlib landmark 与两线 checkpoints）。

## 数据流
构建期：外部 GitHub/Azure Blob → 镜像内目录就位。运行期：`/srv/in` 挂载输入 → run.py 四阶段 → `/srv/out`；Replicate 路径则单图进 `Predictor.predict` 临时目录 → 同管线 → 拉回结果图。

## 设计决策
- **仓库不完整是选择而非事故**：权重 200MB+ 不进 git；sync_batchnorm/SPADE 属上游 fork 依赖，克隆而非 vendoring 保住了许可证边界与更新能力，代价是离线环境无法构建。
- 两次克隆同一 sync_batchnorm 而非共享一份：镜像层内目录独立性优先（Python import 路径各归各目录），重复几十 KB 无所谓。
- requirements 大多不锁版本，真正的版本事实源是 cog.yaml（torch 1.8/Python 3.8）——本地复现以它为准。
- apt 清单与 ansible package 列表基本同源（cmake/dlib 编译链、mesa/gtk 图像库），两处维护要同步。

## 新人提示
- 裸 clone 仓库直接跑必然 ImportError（sync_batchnorm）+ 找不到权重：先 `download-weights` 或直接用镜像。
- 断链三件套别踩：`Global/models/models.py:16` `ui_model`（仓内不存在，`opt.model` 默认 `pix2pixHD`（`Global/options/base_options.py:33`）故不触发）、`Face_Enhancement` 的 discriminator.py（仅训练路径）、`pix2pix_model.py:30` `KLDLoss` 类（仓内无定义，use_vae 时 AttributeError）。
- Azure Blob 的 checkpoints 链接若失效，镜像构建第一步就断——备份权重或改本地 COPY 是常见 fork 改法。
- K8s 清单是单 Pod 直跑，无探活/资源限额，生产化需要自己补。
