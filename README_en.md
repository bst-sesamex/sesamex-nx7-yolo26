[简体中文](./README_cn.md) | English

# sesamex-nx7-yolo26

YOLO26 object detection, instance segmentation, pose estimation, oriented object detection, image classification on BST **NX-7100-D032-M**: 25 BSTNNX FP16 packages.

- **Tasks**: object detection (det), instance segmentation (seg), pose estimation (pose), oriented object detection (obb), image classification (cls)
- **Upstream**: Ultralytics YOLO26 (AGPL-3.0)
- **Toolchain**: `bst_ai_tools:2.2.0-a2000l` (bst_run 2.2.0, compile-only `-sr -ss`)
- **Board runtime**: libbsnnrt v1.5.7 (BSNN 0.13 API), OpenCV 4.6, Ubuntu 24.04 aarch64

## 1. Models and parameters

All models take 640x640 RGB (letterbox) input, FP16, batch 1.

| task | output | post-process | classes |
|---|---|---|---|
| object detection | `[1,84,8400]`: rows 0..3 box (cx,cy,w,h), rows 4..83 = 80 class scores. | CPU (raw head: filter + NMS + letterbox inverse) | 80 (COCO) |
| instance segmentation | `[1,116,8400]` (box, classes, 32 mask coeffs) + proto `[1,32,160,160]`. | CPU (raw head: filter + NMS + letterbox inverse) | 80 (COCO) |
| pose estimation | `[1,56,8400]`: rows 0..3 box, row 4 conf, rows 5..55 = 17x(x,y,conf). | CPU (raw head: filter + NMS + letterbox inverse) | 1 (person), 17 keypoints |
| oriented object detection | `[1,20,8400]`: rows 0..3 box, **rows 4..18 = 15 DOTA class scores, row 19 = angle (rad)** — class block BEFORE the angle. | CPU (raw head: filter + NMS + letterbox inverse) | 15 (DOTA-v1.0) |
| image classification | `[1,1000]` ImageNet logits. | CPU: softmax + top-5 | 1000 (ImageNet) |

## 2. Supported models and board FPS

`bsnn-sampbench` pure inference on the NX-7100-D032-M board, batch 1.

| model | task | FPS |
|---|---|---:|
| `yolo26n` | object detection | 1089.69 |
| `yolo26s` | object detection | 655.11 |
| `yolo26m` | object detection | 356.97 |
| `yolo26l` | object detection | 281.31 |
| `yolo26x` | object detection | 132.26 |
| `yolo26n-seg` | instance segmentation | 867.39 |
| `yolo26s-seg` | instance segmentation | 490.15 |
| `yolo26m-seg` | instance segmentation | 218.50 |
| `yolo26l-seg` | instance segmentation | 187.23 |
| `yolo26x-seg` | instance segmentation | 74.40 |
| `yolo26n-pose` | pose estimation | 596.56 |
| `yolo26s-pose` | pose estimation | 432.08 |
| `yolo26m-pose` | pose estimation | 275.55 |
| `yolo26l-pose` | pose estimation | 229.50 |
| `yolo26x-pose` | pose estimation | 118.03 |
| `yolo26n-obb` | oriented object detection | 746.66 |
| `yolo26s-obb` | oriented object detection | 517.86 |
| `yolo26m-obb` | oriented object detection | 305.30 |
| `yolo26l-obb` | oriented object detection | 248.40 |
| `yolo26x-obb` | oriented object detection | 122.40 |
| `yolo26n-cls` | image classification | 2117.30 |
| `yolo26s-cls` | image classification | 1251.85 |
| `yolo26m-cls` | image classification | 654.87 |
| `yolo26l-cls` | image classification | 499.13 |
| `yolo26x-cls` | image classification | 217.93 |

## 3. Layout

```text
├── README.md / README_cn.md / README_en.md
├── manifest.yaml                model index and per-file SHA256
├── conversion/                  pt->onnx export, compile script, upstream assets
├── model/a2000l/<variant>/      compiled packages (5 files each)
├── runtime/cpp/                 C++ board demo (all tasks)
├── runtime/python/              Python board demo (all tasks)
├── evaluator/                   accuracy validation
├── test_data/                   test images and board outputs
├── benchmarks/a2000l/           sampbench records
└── tools/                       verify / deploy / benchmark scripts
```

## 4. Model conversion (pt → onnx, x86 host)

```bash
cd conversion
pip3 install ultralytics==8.4.244 onnx onnxsim
python3 export_onnx_yolo.py --pt-dir assets/pt --out-dir assets/onnx
```

## 5. Compilation (onnx → BSTNNX FP16, x86 host docker)

```bash
cd conversion
bash compile.sh                      # every model in assets/onnx
bash compile.sh yolo26n              # one model
# copy output/a2000l/<variant> into model/a2000l/, then verify
python3 ../tools/verify_models.py
```

## 6. Board test

```bash
# push from the host
bash tools/deploy_to_board.sh <board-ip> <root-password> a2000l
# build the C++ demo on the board
cd runtime/cpp && bash build.sh
# pick a model and image per task (the task is detected from the output shapes)
./build/yolo26_demo -i ../../test_data/bus.jpg -m ../../model/a2000l/yolo26n -o ./output/det.jpg
./build/yolo26_demo -i ../../test_data/bus.jpg -m ../../model/a2000l/yolo26n-seg -o ./output/seg.jpg
./build/yolo26_demo -i ../../test_data/bus.jpg -m ../../model/a2000l/yolo26n-pose -o ./output/pose.jpg
./build/yolo26_demo -i ../../test_data/P1580__1024__824___824.jpg -m ../../model/a2000l/yolo26n-obb -o ./output/obb.jpg
./build/yolo26_demo -i ../../test_data/tench.jpeg -m ../../model/a2000l/yolo26n-cls -o ./output/cls.jpg
# run_demo.sh arguments: chip, model, image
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

Pure-inference FPS:

```bash
bash tools/benchmark_all.sh a2000l 100
```

## 7. Visual examples

| model | board output |
|---|---|
| `yolo26n` | [yolo26n_cpp_a2000l.jpg](./test_data/yolo26n_cpp_a2000l.jpg) / [yolo26n_py_a2000l.jpg](./test_data/yolo26n_py_a2000l.jpg) |
| `yolo26n-seg` | [yolo26n-seg_cpp_a2000l.jpg](./test_data/yolo26n-seg_cpp_a2000l.jpg) / [yolo26n-seg_py_a2000l.jpg](./test_data/yolo26n-seg_py_a2000l.jpg) |
| `yolo26n-pose` | [yolo26n-pose_cpp_a2000l.jpg](./test_data/yolo26n-pose_cpp_a2000l.jpg) / [yolo26n-pose_py_a2000l.jpg](./test_data/yolo26n-pose_py_a2000l.jpg) |
| `yolo26n-obb` | [yolo26n-obb_cpp_a2000l.jpg](./test_data/yolo26n-obb_cpp_a2000l.jpg) / [yolo26n-obb_py_a2000l.jpg](./test_data/yolo26n-obb_py_a2000l.jpg) |
| `yolo26n-cls` | [yolo26n-cls_cpp_a2000l.jpg](./test_data/yolo26n-cls_cpp_a2000l.jpg) / [yolo26n-cls_py_a2000l.jpg](./test_data/yolo26n-cls_py_a2000l.jpg) |

## 8. Validation

Each compiled package (pybsnn backend) is compared tensor by tensor with the upstream ONNX (onnxruntime FP32). PASS at cosine >= 0.99. Commands: [evaluator/README.md](./evaluator/README.md).

### object detection

Measured results (100 random test-split images, per-tensor comparison):

| model | tensors passed | min cosine | max MAE | max abs error | result |
|---|---|---|---|---|---|
| `yolo26n` | 1/1 | 0.999997353 | 0.01171236 | 72.5406799 | PASS |
| `yolo26s` | 1/1 | 0.999990018 | 0.01161247 | 117.9663086 | PASS |
| `yolo26m` | 1/1 | 0.999984510 | 0.01911410 | 138.8947144 | PASS |
| `yolo26l` | 1/1 | 0.999959937 | 0.03125977 | 216.2967834 | PASS |
| `yolo26x` | 1/1 | 0.999944498 | 0.04037480 | 269.6285553 | PASS |

### instance segmentation

Measured results (100 random test-split images, per-tensor comparison):

| model | tensors passed | min cosine | max MAE | max abs error | result |
|---|---|---|---|---|---|
| `yolo26n-seg` | 2/2 | 0.999796663 | 0.01626046 | 57.7150269 | PASS |
| `yolo26s-seg` | 2/2 | 0.999644424 | 0.01006317 | 84.8917236 | PASS |
| `yolo26m-seg` | 2/2 | 0.998421532 | 0.03093129 | 253.1452637 | PASS |
| `yolo26l-seg` | 2/2 | 0.998725559 | 0.04205526 | 172.9689026 | PASS |
| `yolo26x-seg` | 2/2 | 0.998575306 | 0.05029031 | 103.0090790 | PASS |

### pose estimation

Measured results (100 random test-split images, per-tensor comparison):

| model | tensors passed | min cosine | max MAE | max abs error | result |
|---|---|---|---|---|---|
| `yolo26n-pose` | 1/1 | 0.999998817 | 0.17451989 | 32.8664551 | PASS |
| `yolo26s-pose` | 1/1 | 0.999999699 | 0.10496208 | 13.1538086 | PASS |
| `yolo26m-pose` | 1/1 | 0.999999444 | 0.11483178 | 29.9175262 | PASS |
| `yolo26l-pose` | 1/1 | 0.999998882 | 0.16425957 | 32.4856567 | PASS |
| `yolo26x-pose` | 1/1 | 0.999998805 | 0.15936720 | 38.4229889 | PASS |

### oriented object detection

Measured results (100 random test-split images, per-tensor comparison):

| model | tensors passed | min cosine | max MAE | max abs error | result |
|---|---|---|---|---|---|
| `yolo26n-obb` | 1/1 | 0.999987637 | 0.07990465 | 66.6918030 | PASS |
| `yolo26s-obb` | 1/1 | 0.999960460 | 0.08550701 | 164.1595154 | PASS |
| `yolo26m-obb` | 1/1 | 0.999987713 | 0.06448142 | 179.4290771 | PASS |
| `yolo26l-obb` | 1/1 | 0.999958387 | 0.11919866 | 272.6983948 | PASS |
| `yolo26x-obb` | 1/1 | 0.999971101 | 0.09675845 | 216.8159332 | PASS |

### image classification

Measured results (100 random test-split images, per-tensor comparison):

| model | tensors passed | min cosine | max MAE | max abs error | result |
|---|---|---|---|---|---|
| `yolo26n-cls` | 1/1 | 0.999602324 | 0.00002456 | 0.0097555 | PASS |
| `yolo26s-cls` | 1/1 | 0.999850618 | 0.00001573 | 0.0070003 | PASS |
| `yolo26m-cls` | 1/1 | 0.999873761 | 0.00001372 | 0.0057006 | PASS |
| `yolo26l-cls` | 1/1 | 0.999870992 | 0.00001285 | 0.0056047 | PASS |
| `yolo26x-cls` | 1/1 | 0.999907818 | 0.00001071 | 0.0046666 | PASS |

## 9. License

- Code / configs / docs: Apache-2.0, see [LICENSE](./LICENSE).
- Model weights (model/ packages and upstream .pt/.onnx): Ultralytics YOLO26 is AGPL-3.0;
  the compiled packages inherit it. Commercial use requires an Ultralytics license.
