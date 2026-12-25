简体中文 | [English](./det.md)

# Benchmark — YOLO26 object detection

| item | value |
|---|---|
| task | object detection, `yolo26n`, `yolo26s`, `yolo26m`, `yolo26l`, `yolo26x` |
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
| `yolo26n` | 1089.69 |
| `yolo26s` | 655.11 |
| `yolo26m` | 356.97 |
| `yolo26l` | 281.31 |
| `yolo26x` | 132.26 |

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
