简体中文 | [English](./obb.md)

# Benchmark — YOLO26 oriented bounding box detection

| item | value |
|---|---|
| task | oriented bounding box detection, `yolo26n-obb`, `yolo26s-obb`, `yolo26m-obb`, `yolo26l-obb`, `yolo26x-obb` |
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
| `yolo26n-obb` | 746.66 |
| `yolo26s-obb` | 517.86 |
| `yolo26m-obb` | 305.30 |
| `yolo26l-obb` | 248.40 |
| `yolo26x-obb` | 122.40 |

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
./build/yolo26_demo -i ../../test_data/P1580__1024__824___824.jpg -m ../../model/a2000l/<variant> -o ./output/result.jpg
```

Environment details: [runtime_envs.md](../../runtime_envs.md); per-package SHA256: [manifest.yaml](../../manifest.yaml).
