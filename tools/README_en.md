简体中文 | [English](./README.md)

# tools — Helper scripts

| script | purpose |
|---|---|
| `verify_models.py` | recompute each package's file set + SHA256 against `manifest.yaml` |
| `verify_assets.py` | verify in-repo pt/onnx against `MANIFEST.txt` |
| `download_assets.sh` | quick entry for the asset check |
| `deploy_to_board.sh <ip> <pwd> [chip]` | push packages + runtime to a board over ssh, build natively |
| `benchmark_all.sh [chip] [loops]` | run `bsnn-sampbench` over every package, on the board |

Typical flow:

```bash
python3 verify_models.py                        # package integrity
bash download_assets.sh                         # asset check, on the host
bash deploy_to_board.sh <ip> <pwd>              # deploy to board
# on the board:
bash benchmark_all.sh a2000l 100
```
