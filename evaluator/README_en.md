简体中文 | [English](./README.md)

# evaluator — Accuracy validation

> Compares the compiled on-board package against the upstream ONNX tensor by tensor, with MAE and cosine similarity.

## Validation standard

100 images are picked at random from the test split of each task's dataset (det/seg/pose: COCO, obb: DOTA, cls: ImageNet); the compiled BSTNNX package
is compared tensor-by-tensor against the upstream ONNX FP32 reference.

`MAE = (1/N) Σ |xᵢ − yᵢ|`

`cosine = x·y / (‖x‖₂ · ‖y‖₂)`

> A tensor passes at cosine ≥ 0.99; the model result is its worst tensor. Zero-vector tensors
> have no defined cosine and are not counted.

## Results

| model | tensors passed | min cosine | max MAE | max abs error | result |
|---|---|---|---|---|---|
| `yolo26n` | 1/1 | 0.999997353 | 0.01171236 | 72.5406799 | PASS |
| `yolo26s` | 1/1 | 0.999990018 | 0.01161247 | 117.9663086 | PASS |
| `yolo26m` | 1/1 | 0.999984510 | 0.01911410 | 138.8947144 | PASS |
| `yolo26l` | 1/1 | 0.999959937 | 0.03125977 | 216.2967834 | PASS |
| `yolo26x` | 1/1 | 0.999944498 | 0.04037480 | 269.6285553 | PASS |
| `yolo26n-seg` | 2/2 | 0.999796663 | 0.01626046 | 57.7150269 | PASS |
| `yolo26s-seg` | 2/2 | 0.999644424 | 0.01006317 | 84.8917236 | PASS |
| `yolo26m-seg` | 2/2 | 0.998421532 | 0.03093129 | 253.1452637 | PASS |
| `yolo26l-seg` | 2/2 | 0.998725559 | 0.04205526 | 172.9689026 | PASS |
| `yolo26x-seg` | 2/2 | 0.998575306 | 0.05029031 | 103.0090790 | PASS |
| `yolo26n-pose` | 1/1 | 0.999998817 | 0.17451989 | 32.8664551 | PASS |
| `yolo26s-pose` | 1/1 | 0.999999699 | 0.10496208 | 13.1538086 | PASS |
| `yolo26m-pose` | 1/1 | 0.999999444 | 0.11483178 | 29.9175262 | PASS |
| `yolo26l-pose` | 1/1 | 0.999998882 | 0.16425957 | 32.4856567 | PASS |
| `yolo26x-pose` | 1/1 | 0.999998805 | 0.15936720 | 38.4229889 | PASS |
| `yolo26n-obb` | 1/1 | 0.999987637 | 0.07990465 | 66.6918030 | PASS |
| `yolo26s-obb` | 1/1 | 0.999960460 | 0.08550701 | 164.1595154 | PASS |
| `yolo26m-obb` | 1/1 | 0.999987713 | 0.06448142 | 179.4290771 | PASS |
| `yolo26l-obb` | 1/1 | 0.999958387 | 0.11919866 | 272.6983948 | PASS |
| `yolo26x-obb` | 1/1 | 0.999971101 | 0.09675845 | 216.8159332 | PASS |
| `yolo26n-cls` | 1/1 | 0.999602324 | 0.00002456 | 0.0097555 | PASS |
| `yolo26s-cls` | 1/1 | 0.999850618 | 0.00001573 | 0.0070003 | PASS |
| `yolo26m-cls` | 1/1 | 0.999873761 | 0.00001372 | 0.0057006 | PASS |
| `yolo26l-cls` | 1/1 | 0.999870992 | 0.00001285 | 0.0056047 | PASS |
| `yolo26x-cls` | 1/1 | 0.999907818 | 0.00001071 | 0.0046666 | PASS |

> Conditions: NX-7100-D032-M, 100 random images from each task's test split.

## Usage

```bash
# 1. board: run the package over 100 random test images, save raw outputs
python3 eval_yolo26_validate.py --backend pybsnn \
    --model ../model/a2000l/<variant> --images /data/coco/test \
    --limit 100 --save-out raw_board.npz

# 2. PC: same images through the upstream ONNX reference
python3 eval_yolo26_validate.py --backend onnx \
    --model ../conversion/assets/onnx/<variant>.onnx --images /data/coco/test \
    --limit 100 --save-out raw_onnx.npz

# 3. score
python3 eval_yolo26_validate.py --compare raw_onnx.npz raw_board.npz
```

> The image pick is determined by directory + `--seed` (default 0); run both backends with the
> same `--images` and `--seed` so the sets match.
