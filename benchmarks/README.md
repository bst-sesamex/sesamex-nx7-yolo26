简体中文 | [English](./README_en.md)

# benchmarks — 板端 FPS 实测

> YOLO26 在 NX-7100-D032-L 上的板端 FPS 实测。

## 实测 FPS

| 模型 | FPS |
|---|---:|
| `yolo26n` | **1089.69** |
| `yolo26s` | **655.11** |
| `yolo26m` | **356.97** |
| `yolo26l` | **281.31** |
| `yolo26x` | **132.26** |
| `yolo26n-seg` | **867.39** |
| `yolo26s-seg` | **490.15** |
| `yolo26m-seg` | **218.50** |
| `yolo26l-seg` | **187.23** |
| `yolo26x-seg` | **74.40** |
| `yolo26n-pose` | **596.56** |
| `yolo26s-pose` | **432.08** |
| `yolo26m-pose` | **275.55** |
| `yolo26l-pose` | **229.50** |
| `yolo26x-pose` | **118.03** |
| `yolo26n-obb` | **746.66** |
| `yolo26s-obb` | **517.86** |
| `yolo26m-obb` | **305.30** |
| `yolo26l-obb` | **248.40** |
| `yolo26x-obb` | **122.40** |
| `yolo26n-cls` | **2117.30** |
| `yolo26s-cls` | **1251.85** |
| `yolo26m-cls` | **654.87** |
| `yolo26l-cls` | **499.13** |
| `yolo26x-cls` | **217.93** |

详细测试条件与逐模型复现命令见 [a2000l/det.md](./a2000l/det.md) [a2000l/seg.md](./a2000l/seg.md) [a2000l/pose.md](./a2000l/pose.md) [a2000l/obb.md](./a2000l/obb.md) [a2000l/cls.md](./a2000l/cls.md)。

## 复现

```bash
# 主机侧推包
bash tools/deploy_to_board.sh <board-ip> <password> a2000l

# 板端全部 25 个规格
bash tools/benchmark_all.sh a2000l 100
```

> batch 1，板端硬件管线纯推理。环境见 [runtime_envs.md](../runtime_envs.md)。
