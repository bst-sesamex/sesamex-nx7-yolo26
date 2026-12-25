[English](./det_en.md) | 简体中文

# Benchmark — YOLO26 目标检测

| 项目 | 值 |
|---|---|
| 任务 | 目标检测，`yolo26n`, `yolo26s`, `yolo26m`, `yolo26l`, `yolo26x` |
| 芯片 | NX-7100-D032-L EVB S 32G |
| 精度 | FP16（BSTNNX `f16`） |
| 输入 | 640x640 RGB，batch 1 |
| 指标 | FPS，纯推理，含提交与等待，不含前后处理 |
| 工具 | `bsnn-sampbench`，板端硬件管线 |
| 迭代 | 100，4 并行 |
| runtime | libbsnnrt v1.5.7 |

## 实测 FPS

| 模型 | FPS |
|---|---:|
| `yolo26n` | 1089.69 |
| `yolo26s` | 655.11 |
| `yolo26m` | 356.97 |
| `yolo26l` | 281.31 |
| `yolo26x` | 132.26 |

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
