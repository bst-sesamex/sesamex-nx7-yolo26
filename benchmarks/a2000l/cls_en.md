简体中文 | [English](./cls.md)

# Benchmark — YOLO26 image classification

| item | value |
|---|---|
| task | image classification, `yolo26n-cls`, `yolo26s-cls`, `yolo26m-cls`, `yolo26l-cls`, `yolo26x-cls` |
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
| `yolo26n-cls` | 2117.30 |
| `yolo26s-cls` | 1251.85 |
| `yolo26m-cls` | 654.87 |
| `yolo26l-cls` | 499.13 |
| `yolo26x-cls` | 217.93 |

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
./build/yolo26_demo -i ../../test_data/tench.jpeg -m ../../model/a2000l/<variant> -o ./output/result.jpg
```

Environment details: [runtime_envs.md](../../runtime_envs.md); per-package SHA256: [manifest.yaml](../../manifest.yaml).
