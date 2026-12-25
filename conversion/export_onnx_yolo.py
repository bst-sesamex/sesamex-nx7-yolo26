#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
export_onnx_yolo.py — 将 YOLO26 官方 .pt 权重导出为 ONNX (bst_robot_vision_model_zoo 格式)

覆盖 5 种任务 (det/seg/pose/cls/obb) x 5 种规模 (n/s/m/l/x)，共 25 个模型。

YOLO26 官方权重 (ultralytics 默认参数导出, raw 头输出, NMS 在部署端 CPU 完成)：
  det  : output0 [1, 84, 8400]           — 4 box(cx,cy,w,h) + 80 类分数
  seg  : output0 [1, 116, 8400]          — 4 box + 80 类分数 + 32 mask coef
         output1 [1, 32, 160, 160]       — proto
  pose : output0 [1, 56, 8400]           — 4 box + 1 conf + 17x3 kpt(x,y,conf)
  obb  : output0 [1, 20, 8400]           — 4 box(cx,cy,w,h) + 15 DOTA 类分数 + 1 angle(rad)
  cls  : output0 [1, 1000]               — ImageNet logits
  (全部为 [1, C, N] 布局, 部署端转置后逐行解码; det 需额外 CPU NMS)

用法:
    python3 export_onnx_yolo.py                     # 全部 25 个
    python3 export_onnx_yolo.py --tasks det seg     # 指定任务（--task 等价）
    python3 export_onnx_yolo.py --sizes n s         # 指定规模
    python3 export_onnx_yolo.py --pt-dir assets/pt --out-dir assets/onnx   # 默认值即仓库自带资产

环境: pip install "ultralytics>=8.3" onnx onnxsim onnxruntime
"""
import argparse
import os
import shutil
import sys

TASKS = {
    "det":  {"suffix": "",       "task": "detect"},
    "seg":  {"suffix": "-seg",   "task": "segment"},
    "pose": {"suffix": "-pose",  "task": "pose"},
    "cls":  {"suffix": "-cls",   "task": "classify"},
    "obb":  {"suffix": "-obb",   "task": "obb"},
}
SIZES = ["n", "s", "m", "l", "x"]


def export_one(pt_path, out_path, task):
    """导出单个 pt -> onnx (raw 输出格式)。返回 (ok, msg)。

    关键经验 (修 det 数值错误的结论):
    1. opset 必须用 ultralytics 默认 (18) + onnxslim。opset=12/17 + simplify=True
       的旧式导出会破坏 det 模型数值 (box 行与 pt 前向 max diff ~440, 检出完全错误);
       默认参数导出与 pt diff < 0.005。
    2. 用默认 nms=None (raw 头) 而不是 nms=False。nms=False 在 8.4.244 输出
       NMSModel wrapper 的 [1,1000,6] 且数值为垃圾; raw 头数值与 pt 前向一致
       (PC 上已验证 det bus 0.90+4 person / seg bus 0.87+3 person+有效 mask)。
       raw 头输出布局见文件头注释。
    """
    from ultralytics import YOLO
    try:
        model = YOLO(pt_path, task=task)
        exported = model.export(format="onnx", dynamic=False, imgsz=640,
                                device="cpu")
        # ultralytics 返回导出路径
        if os.path.abspath(exported) != os.path.abspath(out_path):
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            # pt 与输出可能跨文件系统，os.replace 会报 EXDEV，用 copy+unlink
            if os.path.isdir(out_path) or os.path.abspath(exported) == "":
                shutil.copy2(exported, out_path)
                os.remove(exported)
            else:
                try:
                    os.replace(exported, out_path)
                except OSError:
                    shutil.copy2(exported, out_path)
                    os.remove(exported)
        return True, out_path
    except Exception as e:  # noqa: BLE001
        return False, f"{type(e).__name__}: {e}"


def main():
    ap = argparse.ArgumentParser(description="YOLO26 pt -> onnx exporter")
    ap.add_argument("--pt-dir", default="assets/pt",
                    help="目录，内含 yolo26{size}{-task}.pt（仓库自带 conversion/assets/pt）")
    ap.add_argument("--out-dir", default="assets/onnx",
                    help="onnx 输出目录")
    ap.add_argument("--tasks", "--task", dest="tasks", nargs="+", default=list(TASKS.keys()),
                    choices=list(TASKS.keys()))
    ap.add_argument("--sizes", nargs="+", default=SIZES, choices=SIZES)
    args = ap.parse_args()

    pt_dir = os.path.abspath(args.pt_dir)
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)

    ok_list, fail_list = [], []
    for task in args.tasks:
        cfg = TASKS[task]
        for size in args.sizes:
            name = f"yolo26{size}{cfg['suffix']}"
            pt_path = os.path.join(pt_dir, name + ".pt")
            out_path = os.path.join(out_dir, name + ".onnx")
            if not os.path.exists(pt_path):
                print(f"[SKIP] {name}: pt not found ({pt_path})")
                continue
            if os.path.exists(out_path):
                print(f"[SKIP] {name}: onnx already exists ({out_path})")
                ok_list.append(name)
                continue
            print(f"[EXPORT] {name} (task={cfg['task']}) ...", flush=True)
            ok, msg = export_one(pt_path, out_path, cfg["task"])
            print(f"  -> {'OK' if ok else 'FAIL'}: {msg}", flush=True)
            (ok_list if ok else fail_list).append(name)

    print("\n========== summary ==========")
    print(f"ok  : {len(ok_list)}")
    print(f"fail: {len(fail_list)} {fail_list}")
    sys.exit(1 if fail_list else 0)


if __name__ == "__main__":
    main()
