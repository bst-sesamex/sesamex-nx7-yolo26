简体中文 | [English](./pose.md)

# Benchmark — YOLO26 pose estimation

| item | value |
|---|---|
| task | pose estimation, `yolo26n-pose`, `yolo26s-pose`, `yolo26m-pose`, `yolo26l-pose`, `yolo26x-pose` |
| chip | NX-7100-D032-L EVB S 32G |
| precision | FP16 (BSTNNX `f16`) |
| input | 640x640 RGB, batch 1 |
| metric | FPS, pure inference incl. submit + wait, no pre/post-processing |
| tool | `bsnn-sampbench`, on-board hardware pipeline |
| iterations | 100, 4 parallel |
| runtime | libbsnnrt v1.5.7 |

## Results

| model | FPS |
|---|---:|
| `yolo26n-pose` | 596.56 |
| `yolo26s-pose` | 432.08 |
| `yolo26m-pose` | 275.55 |
| `yolo26l-pose` | 229.50 |
| `yolo26x-pose` | 118.03 |

## Reproduce

```bash
# host side: push packages
bash tools/deploy_to_board.sh <board-ip> <password> a2000l

# on board, one model
/userdata/bsnn/app/bsnn-sampbench -m model/a2000l/<variant>/metadata.bin -l 100 -p 4

# on board, all five
bash tools/benchmark_all.sh a2000l 100
```

Functional check that draws results:

```bash
cd runtime/cpp && bash build.sh
./build/yolo26_demo -i ../../test_data/bus.jpg -m ../../model/a2000l/<variant> -o ./output/result.jpg
```

Environment details: [runtime_envs.md](../../runtime_envs.md); per-package SHA256: [manifest.yaml](../../manifest.yaml).
