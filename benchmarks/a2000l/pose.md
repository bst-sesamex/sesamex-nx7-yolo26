[English](./pose_en.md) | 简体中文

# Benchmark — YOLO26 关键点检测

| 项目 | 值 |
|---|---|
| 任务 | 关键点检测，`yolo26n-pose`, `yolo26s-pose`, `yolo26m-pose`, `yolo26l-pose`, `yolo26x-pose` |
| 芯片 | NX-7100-D032-M EVB S 32G |
| 精度 | FP16（BSTNNX `f16`） |
| 输入 | 640x640 RGB，batch 1 |
| 指标 | FPS，纯推理，含提交与等待，不含前后处理 |
| 工具 | `bsnn-sampbench`，板端硬件管线 |
| 迭代 | 100，4 并行 |
| runtime | libbsnnrt v1.5.7 |

## 实测 FPS

| 模型 | FPS |
|---|---:|
| `yolo26n-pose` | 596.56 |
| `yolo26s-pose` | 432.08 |
| `yolo26m-pose` | 275.55 |
| `yolo26l-pose` | 229.50 |
| `yolo26x-pose` | 118.03 |

## 复现

```bash
# 主机侧推包
bash tools/deploy_to_board.sh <board-ip> <password> a2000l

# 板端单模型
/userdata/bsnn/app/bsnn-sampbench -m model/a2000l/<variant>/metadata.bin -l 100 -p 4

# 板端全部 5 个
bash tools/benchmark_all.sh a2000l 100
```

功能验证，出结果图：

```bash
cd runtime/cpp && bash build.sh
./build/yolo26_demo -i ../../test_data/bus.jpg -m ../../model/a2000l/<variant> -o ./output/result.jpg
```

环境说明见 [runtime_envs.md](../../runtime_envs.md)；各包 SHA256 见 [manifest.yaml](../../manifest.yaml)。
