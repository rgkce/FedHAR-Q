"""
FedHAR-Q v2 Ana Komut Satırı Çalıştırıcısı (`v2/run_v2.py`).

Yalnızca `v2/` dizini altındaki kodları çalıştırır ve çıktıları `v2/result/` ile
`v2/paper/` altına yazar; kök dizindeki `v1` çalışmasına hiçbir şekilde dokunmaz.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

V2_DIR = Path(__file__).resolve().parent
V2_CODE_DIR = V2_DIR / "code"
if str(V2_CODE_DIR) not in sys.path:
    sys.path.insert(0, str(V2_CODE_DIR))


def main() -> None:
    parser = argparse.ArgumentParser(description="FedHAR-Q v2 Deney ve Analiz Çalıştırıcısı")
    parser.add_argument("--test", action="store_true", help="v2 birim testlerini (pytest) çalıştırır")
    parser.add_argument("--run-all", action="store_true", help="5 tohumluk (35 koşu) E1-E7 matrisini ve denetimleri çalıştırır")
    parser.add_argument("--export", action="store_true", help="5 tohumluk tabloları ve E1-E7 Confusion Matrix dahil şekilleri üretir")
    args = parser.parse_args()

    if args.test:
        subprocess.run([sys.executable, "-m", "pytest", "-v"], cwd=str(V2_DIR), check=True)
        return

    if args.run_all:
        from experiments.run_matrix import run_full_experiment_matrix
        from experiments.export_results_v2 import export_all_v2

        run_full_experiment_matrix(skip_existing=True, run_audits=True, verbose=True)
        export_all_v2()
        return

    if args.export:
        from experiments.export_results_v2 import export_all_v2

        export_all_v2()
        return

    parser.print_help()


if __name__ == "__main__":
    main()
