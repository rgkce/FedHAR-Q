r"""
FedHAR-Q Ana Komut Satırı Başlatıcısı (`run.py`).

Kullanım Örnekleri:
  python run.py --test                     # 17 birim ve doğrulama testini çalıştırır
  python run.py --exp all                  # Tüm E1-E7 x 3 tohum (21 koşu) matrisini çalıştırır
  python run.py --exp E1 --seed 42         # Yalnızca E1 (Merkezi FP32) deneyini çalıştırır
  python run.py --exp E6 --seed 42         # Yalnızca E6 (FL + DP eps=8.0) deneyini çalıştırır
  python run.py --exp E7 --seed 42         # Yalnızca E7 (FL + DP eps=8.0 + INT8) deneyini çalıştırır
  python run.py --export                   # Sonuç tablolarını (.csv/.md/.tex/.docx) ve grafikleri üretir
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
CODE_DIR = ROOT_DIR / "code"
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="FedHAR-Q: Federated HAR with Differential Privacy and INT8 Quantization CLI"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Tüm otomatik doğrulama ve birim testlerini (pytest) çalıştırır.",
    )
    parser.add_argument(
        "--exp",
        type=str,
        choices=["all", "E1", "E2", "E3", "E4", "E5", "E6", "E7"],
        help="Çalıştırılacak deney kodu ('all' veya 'E1'..'E7').",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Tekil deney çalıştırırken kullanılacak rastgele tohum (varsayılan: 42).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Önbellekte kayıtlı sonuç olsa bile deneyi sıfırdan yeniden çalıştırır.",
    )
    parser.add_argument(
        "--export",
        action="store_true",
        help="21 koşunun loglarından özet tabloları (.csv/.md/.tex/.docx) ve grafikleri üretir.",
    )

    args = parser.parse_args()

    if not (args.test or args.exp or args.export):
        parser.print_help()
        return

    if args.test:
        res = subprocess.run([sys.executable, "-m", "pytest", "-v"], cwd=str(ROOT_DIR))
        if res.returncode != 0:
            sys.exit(res.returncode)

    if args.exp:
        from configs.config_loader import load_config
        from data.preprocessing import prepare_subject_wise_data
        from experiments.run_matrix import run_full_experiment_matrix
        from experiments.train_centralized import train_centralized_model
        from federated.server import run_federated_training
        from quantization.quantize import run_quantization_experiment

        cfg = load_config()
        if args.exp == "all":
            run_full_experiment_matrix(skip_existing=not args.force, verbose=True)
        else:
            sd = prepare_subject_wise_data(
                raw_dir=cfg["data"]["raw_dir"],
                val_subjects_count=int(cfg["data"]["val_subjects_count"]),
                split_seed=42,
                normalize=True,
            )
            eps_1 = float(cfg["privacy"]["epsilon_1"])
            eps_2 = float(cfg["privacy"]["epsilon_2"])
            dp_lr_1 = float(cfg["privacy"].get("dp_lr_eps1", 0.008))
            dp_lr_2 = float(cfg["privacy"].get("dp_lr_eps2", 0.005))

            if args.exp == "E1":
                train_centralized_model(seed=args.seed, split_data=sd, verbose=True)
            elif args.exp == "E2":
                run_federated_training(experiment_id="E2", seed=args.seed, split_data=sd, verbose=True)
            elif args.exp == "E3":
                run_quantization_experiment("E2", "E3", seed=args.seed, split_data=sd, verbose=True)
            elif args.exp == "E4":
                run_federated_training(
                    experiment_id="E4",
                    seed=args.seed,
                    dp_config={"enabled": True, "target_epsilon": eps_1, "dp_lr": dp_lr_1},
                    split_data=sd,
                    verbose=True,
                )
            elif args.exp == "E5":
                run_quantization_experiment("E4", "E5", seed=args.seed, split_data=sd, verbose=True)
            elif args.exp == "E6":
                run_federated_training(
                    experiment_id="E6",
                    seed=args.seed,
                    dp_config={"enabled": True, "target_epsilon": eps_2, "dp_lr": dp_lr_2},
                    split_data=sd,
                    verbose=True,
                )
            elif args.exp == "E7":
                run_quantization_experiment("E6", "E7", seed=args.seed, split_data=sd, verbose=True)

    if args.export:
        from experiments.export_results import export_all

        export_all()


if __name__ == "__main__":
    main()
