r"""
FedHAR-Q v2 Tam Deney Matrisi (5 Tohum = 35 Koşu) ve Gizlilik/Kalibrasyon Denetimi Koşucusu
(`v2/code/experiments/run_matrix.py`).

Çıktılar (yalnızca `v2/result/` altına yazılır; kök `result/` klasörüne dokunulmaz):
1. `v2/result/models/E{1..7}_seed{42,123,999,2024,777}.pt` (35 model)
2. `v2/result/logs/E{1..7}_seed{42,123,999,2024,777}.json` (35 JSON kaydı)
3. `v2/result/tables/raw_all_35_runs.csv` (35 koşunun tüm ham metrikleri)
4. `v2/result/tables/per_client_dp_audit.csv` (17 istemcinin tamamı için bireysel ε_k doğrulama tablosu)
5. `v2/result/tables/calibration_privacy_audit.csv` ve `calibration_privacy_summary.csv`
   (INT8 kalibrasyon protokollerinin post-processing DP ve doğruluk karşılaştırması)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

import pandas as pd

from configs.config_loader import get_path, load_config
from data.preprocessing import prepare_subject_wise_data
from experiments.train_centralized import train_centralized_model
from federated.server import run_federated_training
from quantization.quantize import audit_calibration_protocols, run_quantization_experiment


def _load_cached_if_exists(exp_id: str, seed: int) -> Dict[str, Any] | None:
    log_path = get_path(f"result/logs/{exp_id}_seed{seed}.json")
    model_path = get_path(f"result/models/{exp_id}_seed{seed}.pt")
    if log_path.exists() and model_path.exists():
        with open(log_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def run_full_experiment_matrix(
    seeds: List[int] | None = None,
    skip_existing: bool = True,
    run_audits: bool = True,
    verbose: bool = True,
) -> List[Dict[str, Any]]:
    cfg = load_config()
    if seeds is None:
        seeds = [int(s) for s in cfg["project"]["seeds"]]

    split_data = prepare_subject_wise_data(
        raw_dir=cfg["data"]["raw_dir"],
        val_subjects_count=int(cfg["data"]["val_subjects_count"]),
        split_seed=42,
        normalize=True,
    )

    eps_1 = float(cfg["privacy"]["epsilon_1"])
    eps_2 = float(cfg["privacy"]["epsilon_2"])
    dp_lr_1 = float(cfg["privacy"].get("dp_lr_eps1", 0.008))
    dp_lr_2 = float(cfg["privacy"].get("dp_lr_eps2", 0.005))
    cal_source = str(cfg["quantization"].get("calibration_source", "val_proxy"))

    all_results: List[Dict[str, Any]] = []
    per_client_audit_rows: List[Dict[str, Any]] = []

    for seed in seeds:
        print("\n======================================================================")
        print(f"   FEDHAR-Q v2 DENEY MATRİSİ (E1 - E7) | TOHUM (SEED) = {seed}")
        print("======================================================================")

        # E1: Merkezi FP32
        res_e1 = _load_cached_if_exists("E1", seed) if skip_existing else None
        if res_e1 is None:
            res_e1 = train_centralized_model(seed=seed, split_data=split_data, verbose=verbose)
        else:
            print(f"[ÖNBELLEK] E1 | Seed {seed} -> Acc: {res_e1['accuracy']:.2f}%")
        all_results.append(res_e1)

        # E2: Federatif FP32 (DP Yok)
        res_e2 = _load_cached_if_exists("E2", seed) if skip_existing else None
        if res_e2 is None:
            res_e2 = run_federated_training(
                experiment_id="E2", seed=seed, split_data=split_data, verbose=verbose
            )
        else:
            print(f"[ÖNBELLEK] E2 | Seed {seed} -> Acc: {res_e2['accuracy']:.2f}%")
        all_results.append(res_e2)

        # E3: Federatif INT8 (DP Yok, val_proxy kalibrasyonu)
        res_e3 = _load_cached_if_exists("E3", seed) if skip_existing else None
        if res_e3 is None:
            res_e3 = run_quantization_experiment(
                "E2", "E3", seed=seed, calibration_source=cal_source,
                source_result=res_e2, split_data=split_data, verbose=verbose,
            )
        else:
            print(f"[ÖNBELLEK] E3 | Seed {seed} -> Acc: {res_e3['accuracy']:.2f}%")
        all_results.append(res_e3)

        # E4: Federatif FP32 (ε₁ = 3.0)
        res_e4 = _load_cached_if_exists("E4", seed) if skip_existing else None
        if res_e4 is None:
            res_e4 = run_federated_training(
                experiment_id="E4",
                seed=seed,
                dp_config={"enabled": True, "target_epsilon": eps_1, "dp_lr": dp_lr_1},
                split_data=split_data,
                verbose=verbose,
            )
        else:
            print(f"[ÖNBELLEK] E4 | Seed {seed} -> Acc: {res_e4['accuracy']:.2f}%")
        all_results.append(res_e4)
        per_client_audit_rows.extend(res_e4.get("per_client_dp_report", []))

        # E5: Federatif INT8 (ε₁ = 3.0, val_proxy saf post-processing kalibrasyonu)
        res_e5 = _load_cached_if_exists("E5", seed) if skip_existing else None
        if res_e5 is None:
            res_e5 = run_quantization_experiment(
                "E4", "E5", seed=seed, calibration_source=cal_source,
                source_result=res_e4, split_data=split_data, verbose=verbose,
            )
        else:
            print(f"[ÖNBELLEK] E5 | Seed {seed} -> Acc: {res_e5['accuracy']:.2f}%")
        all_results.append(res_e5)

        # E6: Federatif FP32 (ε₂ = 8.0)
        res_e6 = _load_cached_if_exists("E6", seed) if skip_existing else None
        if res_e6 is None:
            res_e6 = run_federated_training(
                experiment_id="E6",
                seed=seed,
                dp_config={"enabled": True, "target_epsilon": eps_2, "dp_lr": dp_lr_2},
                split_data=split_data,
                verbose=verbose,
            )
        else:
            print(f"[ÖNBELLEK] E6 | Seed {seed} -> Acc: {res_e6['accuracy']:.2f}%")
        all_results.append(res_e6)
        per_client_audit_rows.extend(res_e6.get("per_client_dp_report", []))

        # E7: Federatif INT8 (ε₂ = 8.0, val_proxy saf post-processing kalibrasyonu)
        res_e7 = _load_cached_if_exists("E7", seed) if skip_existing else None
        if res_e7 is None:
            res_e7 = run_quantization_experiment(
                "E6", "E7", seed=seed, calibration_source=cal_source,
                source_result=res_e6, split_data=split_data, verbose=verbose,
            )
        else:
            print(f"[ÖNBELLEK] E7 | Seed {seed} -> Acc: {res_e7['accuracy']:.2f}%")
        all_results.append(res_e7)

    tables_dir = get_path("result/tables")
    tables_dir.mkdir(parents=True, exist_ok=True)

    # 1. Tüm 35 koşunun ham tablosu
    rows = []
    for r in all_results:
        ds_brk = r.get("dynamic_static_breakdown", {})
        row = {
            "experiment_id": r["experiment_id"],
            "seed": r["seed"],
            "training_mode": r["training_mode"],
            "privacy": r["privacy"],
            "epsilon_target": r.get("epsilon_target"),
            "epsilon_spent": r.get("epsilon_spent"),
            "epsilon_spent_at_best_round": r.get("epsilon_spent_at_best_round"),
            "delta": r.get("delta"),
            "noise_multiplier": r.get("noise_multiplier"),
            "representation": r["representation"],
            "calibration_source": r.get("calibration_source", "N/A (FP32)"),
            "strict_dp_post_processing": r.get("strict_dp_post_processing", True),
            "accuracy": r["accuracy"],
            "macro_f1": r["macro_f1"],
            "loss": r["loss"],
            "dynamic_exact_recall_pct": ds_brk.get("dynamic_exact_recall_pct"),
            "dynamic_intra_block_confusion_pct": ds_brk.get("dynamic_intra_block_confusion_pct"),
            "dynamic_to_static_leakage_pct": ds_brk.get("dynamic_to_static_leakage_pct"),
            "static_exact_recall_pct": ds_brk.get("static_exact_recall_pct"),
            "static_intra_block_confusion_pct": ds_brk.get("static_intra_block_confusion_pct"),
            "static_to_dynamic_leakage_pct": ds_brk.get("static_to_dynamic_leakage_pct"),
            "model_size_kb": r["model_size_kb"],
            "latency_mean_ms": r["latency_mean_ms"],
            "latency_median_ms": r["latency_median_ms"],
            "peak_inference_footprint_kb": r["peak_inference_footprint_kb"],
            "total_comm_mb": r["total_comm_mb"],
        }
        for act_name, f1_val in r.get("per_class_f1", {}).items():
            row[f"f1_{act_name}"] = f1_val
        rows.append(row)

    df_raw = pd.DataFrame(rows)
    raw_csv_path = tables_dir / f"raw_all_{len(df_raw)}_runs.csv"
    df_raw.to_csv(raw_csv_path, index=False)
    print(f"\n[v2 MATRİS TAMAMLANDI] {len(df_raw)} koşunun ham tablosu kaydedildi: {raw_csv_path}")

    # 2. İstemci Bazlı Epsilon (Client 0..16) Doğrulama Tablosu
    if per_client_audit_rows:
        df_client_dp = pd.DataFrame(per_client_audit_rows)
        client_dp_path = tables_dir / "per_client_dp_audit.csv"
        df_client_dp.to_csv(client_dp_path, index=False)
        all_ok = bool(df_client_dp["within_budget"].all())
        print(
            f"[v2 DP DOĞRULAMA] {len(df_client_dp)} istemci-koşu kaydı doğrulandı (Tümü Bütçe İçinde={all_ok}): {client_dp_path}"
        )

    # 3. INT8 Kalibrasyon Protokolleri Gizlilik ve Doğruluk Denetimi
    if run_audits:
        cal_rows = audit_calibration_protocols(seeds=seeds, split_data=split_data)
        if cal_rows:
            df_cal = pd.DataFrame(cal_rows)
            cal_csv = tables_dir / "calibration_privacy_audit.csv"
            df_cal.to_csv(cal_csv, index=False)

            df_cal_sum = (
                df_cal.groupby(["target_int8", "privacy_regime", "calibration_protocol", "strict_dp_post_processing"], as_index=False)
                .agg(
                    fp32_acc_mean=("fp32_accuracy", "mean"),
                    int8_acc_mean=("int8_accuracy", "mean"),
                    int8_acc_std=("int8_accuracy", "std"),
                    delta_acc_mean=("delta_accuracy", "mean"),
                    int8_f1_mean=("int8_macro_f1", "mean"),
                    int8_f1_std=("int8_macro_f1", "std"),
                )
            )
            cal_sum_csv = tables_dir / "calibration_privacy_summary.csv"
            df_cal_sum.to_csv(cal_sum_csv, index=False)
            print(f"[v2 KALİBRASYON DENETİMİ] Üç kalibrasyon protokolü karşılaştırıldı: {cal_sum_csv}")

    return all_results


if __name__ == "__main__":
    run_full_experiment_matrix()
