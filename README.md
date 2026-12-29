[English](./README_en.md) | 简体中文

# sesamex-nx7-yolo26

YOLO26 目标检测、实例分割、姿态估计、旋转框检测、图像分类在 BST **NX-7100-D032-M** 上的部署包，共 25 个 BSTNNX FP16 编译包。

- **任务**：目标检测（det） / 实例分割（seg） / 姿态估计（pose） / 旋转框检测（obb） / 图像分类（cls）
- **上游**：Ultralytics YOLO26（AGPL-3.0）
- **工具链**：`bst_ai_tools:2.2.0-a2000l`（bst_run 2.2.0，compile-only `-sr -ss`）
- **板端 runtime**：libbsnnrt v1.5.7（BSNN 0.13 API），OpenCV 4.6，Ubuntu 24.04 aarch64

## 1. 模型与参数

输入均为 640×640 RGB（letterbox），精度 FP16，batch 1。

| 任务 | 输出 | 后处理 | 类别数 |
|---|---|---|---|
| 目标检测 | `[1,84,8400]`：行 0..3 = box(cx,cy,w,h)，行 4..83 = 80 类分数 | CPU：conf≥0.25 过滤 → NMS(IoU 0.45) → letterbox 逆变换 | 80（COCO） |
| 实例分割 | `[1,116,8400]`：0..3 box，4..83 类分数，84..115 = 32 个 mask 系数；另有 proto `[1,32,160,160]` | CPU：coef·proto → sigmoid(0.5) → 裁剪/缩放叠加 | 80（COCO） |
| 姿态估计 | `[1,56,8400]`：行 0..3 box，行 4 = conf，行 5..55 = 17×(x,y,conf) | CPU：conf 过滤 → NMS → 骨骼连线绘制（COCO 19 条骨骼） | 1（person），17 个关键点 |
| 旋转框检测 | `[1,20,8400]`：行 0..3 box，**行 4..18 = 15 个 DOTA 类分数，行 19 = 角度(rad)** | CPU：conf 过滤 → 旋转 NMS → 多边形绘制 | 15（DOTA-v1.0） |
| 图像分类 | `[1,1000]` ImageNet logits，softmax → top-5 | CPU：softmax + top-5 | 1000（ImageNet） |

> 注意：obb 的类分数块在角度**之前**（与直觉的 `(cx,cy,w,h,angle,cls...)` 相反），已用 onnxruntime 逐列核对。DOTA 模型对街景图（bus.jpg）无检出属正常现象，测试请用航拍图。

## 2. 支持的模型与板端 FPS

NX-7100-D032-M 板端 `bsnn-sampbench` 纯推理，batch 1。

| 模型 | 任务 | FPS |
|---|---|---:|
| `yolo26n` | 目标检测 | 1089.69 |
| `yolo26s` | 目标检测 | 655.11 |
| `yolo26m` | 目标检测 | 356.97 |
| `yolo26l` | 目标检测 | 281.31 |
| `yolo26x` | 目标检测 | 132.26 |
| `yolo26n-seg` | 实例分割 | 867.39 |
| `yolo26s-seg` | 实例分割 | 490.15 |
| `yolo26m-seg` | 实例分割 | 218.50 |
| `yolo26l-seg` | 实例分割 | 187.23 |
| `yolo26x-seg` | 实例分割 | 74.40 |
| `yolo26n-pose` | 姿态估计 | 596.56 |
| `yolo26s-pose` | 姿态估计 | 432.08 |
| `yolo26m-pose` | 姿态估计 | 275.55 |
| `yolo26l-pose` | 姿态估计 | 229.50 |
| `yolo26x-pose` | 姿态估计 | 118.03 |
| `yolo26n-obb` | 旋转框检测 | 746.66 |
| `yolo26s-obb` | 旋转框检测 | 517.86 |
| `yolo26m-obb` | 旋转框检测 | 305.30 |
| `yolo26l-obb` | 旋转框检测 | 248.40 |
| `yolo26x-obb` | 旋转框检测 | 122.40 |
| `yolo26n-cls` | 图像分类 | 2117.30 |
| `yolo26s-cls` | 图像分类 | 1251.85 |
| `yolo26m-cls` | 图像分类 | 654.87 |
| `yolo26l-cls` | 图像分类 | 499.13 |
| `yolo26x-cls` | 图像分类 | 217.93 |

## 3. 目录结构

```text
├── README.md / README_cn.md / README_en.md
├── manifest.yaml                模型索引与逐文件 SHA256
├── conversion/                  pt→onnx 导出、编译脚本、上游资产
├── model/a2000l/<variant>/      编译产物包（每包 5 文件）
├── runtime/cpp/                 C++ 板端 demo（全任务）
├── runtime/python/              Python 板端 demo（全任务）
├── evaluator/                   精度验证脚本
├── test_data/                   测试图与板端参考输出
├── benchmarks/a2000l/           sampbench 测速记录
└── tools/                       校验 / 上板 / benchmark 脚本
```

## 4. 模型转换（pt → onnx，x86 主机）

```bash
cd conversion
pip3 install ultralytics==8.4.244 onnx onnxsim
python3 export_onnx_yolo.py --pt-dir assets/pt --out-dir assets/onnx
```

## 5. 模型编译（onnx → BSTNNX FP16，x86 主机 docker）

```bash
cd conversion
bash compile.sh                      # assets/onnx 下全部模型
bash compile.sh yolo26n              # 单个模型
# 把 output/a2000l/<variant> 拷入 model/a2000l/ 后校验
python3 ../tools/verify_models.py
```

## 6. 板端测试

```bash
# 主机侧推包
bash tools/deploy_to_board.sh <board-ip> <root-password> a2000l
# 板上编译 C++ demo
cd runtime/cpp && bash build.sh
# 按任务选模型与测试图（任务由输出 shape 自动识别）
./build/yolo26_demo -i ../../test_data/bus.jpg -m ../../model/a2000l/yolo26n -o ./output/det.jpg
./build/yolo26_demo -i ../../test_data/bus.jpg -m ../../model/a2000l/yolo26n-seg -o ./output/seg.jpg
./build/yolo26_demo -i ../../test_data/bus.jpg -m ../../model/a2000l/yolo26n-pose -o ./output/pose.jpg
./build/yolo26_demo -i ../../test_data/P1580__1024__824___824.jpg -m ../../model/a2000l/yolo26n-obb -o ./output/obb.jpg
./build/yolo26_demo -i ../../test_data/tench.jpeg -m ../../model/a2000l/yolo26n-cls -o ./output/cls.jpg
# run_demo.sh 参数：芯片、模型名、图片
bash run_demo.sh a2000l yolo26n-cls ../../test_data/tench.jpeg
```

Python:

```bash
cd runtime/python
python3 pybsnn_demo.py -i ../../test_data/bus.jpg -m ../../model/a2000l/yolo26n
python3 pybsnn_demo.py -i ../../test_data/bus.jpg -m ../../model/a2000l/yolo26n-seg
python3 pybsnn_demo.py -i ../../test_data/bus.jpg -m ../../model/a2000l/yolo26n-pose
python3 pybsnn_demo.py -i ../../test_data/P1580__1024__824___824.jpg -m ../../model/a2000l/yolo26n-obb
python3 pybsnn_demo.py -i ../../test_data/tench.jpeg -m ../../model/a2000l/yolo26n-cls
```

纯推理 FPS：

```bash
bash tools/benchmark_all.sh a2000l 100
```

## 7. 可视化示例

| 模型 | 板端输出 |
|---|---|
| `yolo26n` | [yolo26n_cpp_a2000l.jpg](./test_data/yolo26n_cpp_a2000l.jpg) / [yolo26n_py_a2000l.jpg](./test_data/yolo26n_py_a2000l.jpg) |
| `yolo26n-seg` | [yolo26n-seg_cpp_a2000l.jpg](./test_data/yolo26n-seg_cpp_a2000l.jpg) / [yolo26n-seg_py_a2000l.jpg](./test_data/yolo26n-seg_py_a2000l.jpg) |
| `yolo26n-pose` | [yolo26n-pose_cpp_a2000l.jpg](./test_data/yolo26n-pose_cpp_a2000l.jpg) / [yolo26n-pose_py_a2000l.jpg](./test_data/yolo26n-pose_py_a2000l.jpg) |
| `yolo26n-obb` | [yolo26n-obb_cpp_a2000l.jpg](./test_data/yolo26n-obb_cpp_a2000l.jpg) / [yolo26n-obb_py_a2000l.jpg](./test_data/yolo26n-obb_py_a2000l.jpg) |
| `yolo26n-cls` | [yolo26n-cls_cpp_a2000l.jpg](./test_data/yolo26n-cls_cpp_a2000l.jpg) / [yolo26n-cls_py_a2000l.jpg](./test_data/yolo26n-cls_py_a2000l.jpg) |

## 8. 验证标准

板端编译包（pybsnn 后端）与上游 ONNX（onnxruntime FP32）逐张量对比，余弦相似度 ≥ 0.99 判 PASS。复现命令见 [evaluator/README.md](./evaluator/README.md)。

### 目标检测

实测结果（对应数据集测试集随机 100 张，逐张量对比）：

| 模型 | 通过张量 | 最低余弦相似度 | 最大 MAE | 最大绝对误差 | 结果 |
|---|---|---|---|---|---|
| `yolo26n` | 1/1 | 0.999997353 | 0.01171236 | 72.5406799 | PASS |
| `yolo26s` | 1/1 | 0.999990018 | 0.01161247 | 117.9663086 | PASS |
| `yolo26m` | 1/1 | 0.999984510 | 0.01911410 | 138.8947144 | PASS |
| `yolo26l` | 1/1 | 0.999959937 | 0.03125977 | 216.2967834 | PASS |
| `yolo26x` | 1/1 | 0.999944498 | 0.04037480 | 269.6285553 | PASS |

### 实例分割

实测结果（对应数据集测试集随机 100 张，逐张量对比）：

| 模型 | 通过张量 | 最低余弦相似度 | 最大 MAE | 最大绝对误差 | 结果 |
|---|---|---|---|---|---|
| `yolo26n-seg` | 2/2 | 0.999796663 | 0.01626046 | 57.7150269 | PASS |
| `yolo26s-seg` | 2/2 | 0.999644424 | 0.01006317 | 84.8917236 | PASS |
| `yolo26m-seg` | 2/2 | 0.998421532 | 0.03093129 | 253.1452637 | PASS |
| `yolo26l-seg` | 2/2 | 0.998725559 | 0.04205526 | 172.9689026 | PASS |
| `yolo26x-seg` | 2/2 | 0.998575306 | 0.05029031 | 103.0090790 | PASS |

### 姿态估计

实测结果（对应数据集测试集随机 100 张，逐张量对比）：

| 模型 | 通过张量 | 最低余弦相似度 | 最大 MAE | 最大绝对误差 | 结果 |
|---|---|---|---|---|---|
| `yolo26n-pose` | 1/1 | 0.999998817 | 0.17451989 | 32.8664551 | PASS |
| `yolo26s-pose` | 1/1 | 0.999999699 | 0.10496208 | 13.1538086 | PASS |
| `yolo26m-pose` | 1/1 | 0.999999444 | 0.11483178 | 29.9175262 | PASS |
| `yolo26l-pose` | 1/1 | 0.999998882 | 0.16425957 | 32.4856567 | PASS |
| `yolo26x-pose` | 1/1 | 0.999998805 | 0.15936720 | 38.4229889 | PASS |

### 旋转框检测

实测结果（对应数据集测试集随机 100 张，逐张量对比）：

| 模型 | 通过张量 | 最低余弦相似度 | 最大 MAE | 最大绝对误差 | 结果 |
|---|---|---|---|---|---|
| `yolo26n-obb` | 1/1 | 0.999987637 | 0.07990465 | 66.6918030 | PASS |
| `yolo26s-obb` | 1/1 | 0.999960460 | 0.08550701 | 164.1595154 | PASS |
| `yolo26m-obb` | 1/1 | 0.999987713 | 0.06448142 | 179.4290771 | PASS |
| `yolo26l-obb` | 1/1 | 0.999958387 | 0.11919866 | 272.6983948 | PASS |
| `yolo26x-obb` | 1/1 | 0.999971101 | 0.09675845 | 216.8159332 | PASS |

### 图像分类

实测结果（对应数据集测试集随机 100 张，逐张量对比）：

| 模型 | 通过张量 | 最低余弦相似度 | 最大 MAE | 最大绝对误差 | 结果 |
|---|---|---|---|---|---|
| `yolo26n-cls` | 1/1 | 0.999602324 | 0.00002456 | 0.0097555 | PASS |
| `yolo26s-cls` | 1/1 | 0.999850618 | 0.00001573 | 0.0070003 | PASS |
| `yolo26m-cls` | 1/1 | 0.999873761 | 0.00001372 | 0.0057006 | PASS |
| `yolo26l-cls` | 1/1 | 0.999870992 | 0.00001285 | 0.0056047 | PASS |
| `yolo26x-cls` | 1/1 | 0.999907818 | 0.00001071 | 0.0046666 | PASS |

## 9. 许可

- **代码/配置/文档**（runtime、conversion、evaluator、tools）：Apache-2.0，见 [LICENSE](./LICENSE)。
- **模型权重**（model/ 编译包及上游 .pt/.onnx）：Ultralytics YOLO26 以 **AGPL-3.0** 发布，
  编译产物沿用该许可；商用需 Ultralytics 商业授权。
