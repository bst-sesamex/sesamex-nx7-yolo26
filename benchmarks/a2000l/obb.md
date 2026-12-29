[English](./obb_en.md) | 简体中文

# Benchmark — YOLO26 旋转框检测

| 项目 | 值 |
|---|---|
| 任务 | 旋转框检测，`yolo26n-obb`, `yolo26s-obb`, `yolo26m-obb`, `yolo26l-obb`, `yolo26x-obb` |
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
| `yolo26n-obb` | 746.66 |
| `yolo26s-obb` | 517.86 |
| `yolo26m-obb` | 305.30 |
| `yolo26l-obb` | 248.40 |
| `yolo26x-obb` | 122.40 |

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
./build/yolo26_demo -i ../../test_data/P1580__1024__824___824.jpg -m ../../model/a2000l/<variant> -o ./output/result.jpg
```

环境说明见 [runtime_envs.md](../../runtime_envs.md)；各包 SHA256 见 [manifest.yaml](../../manifest.yaml)。
