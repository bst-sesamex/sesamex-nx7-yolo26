简体中文 | [English](./README.md)

# conversion — Model compilation

> Pipeline: export pt to ONNX, then compile to BSTNNX FP16 inside the docker toolchain, target chip **NX-7100-D032-L**.

```
.pt --export_onnx_yolo.py--> .onnx --compile.sh (docker bst_run)--> model/a2000l/<variant>/
```

| File | Purpose |
|---|---|
| `export_onnx_yolo.py` | ultralytics export, opset 18, 640x640, raw heads |
| `assets/pt/`, `assets/onnx/` | upstream checkpoints and exported ONNX, committed in-repo |
| `assets/MANIFEST.txt` | size + SHA256 of every asset; verify with `tools/verify_assets.py` |
| `compile.sh [variant] [onnx_dir]` | batch compile via docker image `bst_ai_tools:2.2.0-a2000l` |

## Usage

```bash
# 1. verify the in-repo assets
bash ../tools/download_assets.sh

# 2. compile
bash compile.sh                      # all 25 variants
bash compile.sh yolo26n              # one variant

# 3. verify packages (copy output into model/a2000l/ first)
python3 ../tools/verify_models.py --repo ..
```

Compile flags:

```bash
bst_run -m=<variant>.onnx -it=f16 -t=A2000L -sr -ss --no-color
```

- `-it=f16`: FP16 compile, no quantization or calibration needed
- `-sr -ss`: compile-only, no Golden and no simulation
- output is 5 files per model: metadata, weight_0, weight_1, low_level_dag_0, rvv_lib

## Notes

- all variants compile at 640x640, consistent across the series
- raw-head output layouts are in the root README; post-processing runs on CPU
