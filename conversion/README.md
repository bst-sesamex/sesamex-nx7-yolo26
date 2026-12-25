[English](./README_en.md) | 简体中文

# conversion — 模型编译

> 流程：pt 导出 ONNX，再经 docker 工具链编译为 BSTNNX FP16，目标芯片 **NX-7100-D032-L**。

```
.pt --export_onnx_yolo.py--> .onnx --compile.sh (docker bst_run)--> model/a2000l/<variant>/
```

| 文件 | 说明 |
|---|---|
| `export_onnx_yolo.py` | ultralytics 导出，opset 18、640x640、raw head |
| `assets/pt/`、`assets/onnx/` | 上游权重与导出 ONNX，已随仓库提供 |
| `assets/MANIFEST.txt` | 全部资产的大小与 SHA256 清单，校验用 `tools/verify_assets.py` |
| `compile.sh [variant] [onnx_dir]` | 批量编译，docker 镜像 `bst_ai_tools:2.2.0-a2000l` |

## 使用方法

```bash
# 1. 校验仓内资产完整性
bash ../tools/download_assets.sh

# 2. 编译
bash compile.sh                      # 全部 25 个规格
bash compile.sh yolo26n              # 单个规格

# 3. 校验产物（先拷入 model/a2000l/）
python3 ../tools/verify_models.py --repo ..
```

编译参数：

```bash
bst_run -m=<variant>.onnx -it=f16 -t=A2000L -sr -ss --no-color
```

- `-it=f16`：FP16 编译，无需量化或校准
- `-sr -ss`：只编译，不生成 Golden、不仿真
- 产物为每模型 5 个文件：metadata、weight_0、weight_1、low_level_dag_0、rvv_lib

## 说明

- 全部规格按 640x640 编译，与其他任务一致
- raw head 输出布局见根 README；后处理在 CPU 完成
