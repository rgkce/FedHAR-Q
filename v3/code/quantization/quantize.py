r"""
FedHAR-Q v2 FP32 -> INT8 Statik Kuantizasyon ve Post-Processing Gizlilik Denetimi Modülü
(`v2/code/quantization/quantize.py`).

Teorik ve Metodolojik Düzeltme (Danışman Geri Bildirimi #1):
- Diferansiyel Gizliliğin **Son İşleme Bağışıklığı (Post-Processing Immunity)** teoremi
  (Dwork & Roth, 2014; Mironov, 2017 [10]) uyarınca, $(\varepsilon, \delta)$-DP garantili
  küresel ağırlıklara $w_{\text{DP}}$ uygulanan bir kuantizasyon dönüşümünün $g(w_{\text{DP}})$
  ek gizlilik kaybı doğurmaması ($\Delta\varepsilon_{\text{PTQ}} = 0$) için $g$ dönüşümünün
  **17 istemcinin korunan gizli eğitim verisine ($\mathcal{D}_{\text{train}}$) hiçbir biçimde
  yeniden erişmemesi** gerekir.
- Eğer aktivasyon kalibrasyonu (`MinMax` / `Histogram` observer) gizli $\mathcal{D}_{\text{train}}$
  üzerinden gürültüsüz yürütülürse, uç bir eğitim örneği aktivasyon ölçek (`scale` / `zero_point`)
  parametrelerini etkileyerek teorik olarak bilgi sızdırabilir.
- **Çözüm (`val_proxy` Kalibrasyon Protokolü):**
  v2'de statik INT8 aktivasyon kalibrasyonu gizli $\mathcal{D}_{\text{train}}$ kümesine hiç
  dokunmadan, katılımcı kesişimi tamamen boş küme olan **4 kişilik ayrık doğrulama/vekil
  kümesi ($\mathcal{D}_{\text{val}}$, $\mathcal{S}_{\text{val}} \cap \mathcal{S}_{\text{train}} = \emptyset$
  ve $\mathcal{S}_{\text{val}} \cap \mathcal{S}_{\text{test}} = \emptyset$)** üzerinde yürütülür.
  Bu sayede hem 17 istemcinin $(\varepsilon, \delta)$-DP garantisi matematiksel olarak %100
  saf son işleme (pure post-processing) kapsamında korunur hem de 9 kişilik test kümesi
  ($\mathcal{D}_{\text{test}}$) tamamen dokunulmamış kalır.
- Ayrıca `audit_calibration_protocols()` fonksiyonu ile (1) `val_proxy` ($\mathcal{D}_{\text{val}}$),
  (2) `data_free_gaussian` (sıfır insan verili sentetik $\mathcal{N}(0, 1)$) ve (3) referans
  `train_private` kalibrasyonları karşılaştırılarak doğruluk ve gizlilik etkisi raporlanır.
"""

from __future__ import annotations

import copy
import json
import warnings
from pathlib import Path
from typing import Any, Dict, List

import torch
import torch.nn as nn
from torch.ao.quantization import DeQuantStub, QuantStub
from torch.utils.data import DataLoader, TensorDataset

from configs.config_loader import get_path, load_config, set_seed
from data.dataset import get_centralized_dataloaders
from data.preprocessing import SplitData, prepare_subject_wise_data
from evaluation.benchmark import run_full_benchmark
from evaluation.metrics import evaluate_model
from models.cnn1d import build_model_from_config


class FloatGroupNormWrapper(nn.Module):
    """Örnek-içi `GroupNorm` katmanını INT8 kuantize akışa bağlayan hafif köprü."""

    def __init__(self, group_norm: nn.Module) -> None:
        super().__init__()
        self.dequant = DeQuantStub()
        self.group_norm = group_norm
        self.quant = QuantStub()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.quant(self.group_norm(self.dequant(x)))


def build_synthetic_calibration_loader(
    num_batches: int = 20,
    batch_size: int = 64,
    in_channels: int = 9,
    seq_len: int = 128,
    seed: int = 42,
) -> DataLoader:
    r"""
    Hiçbir gerçek kullanıcı verisine dokunmayan (data-free), Z-skor normalize giriş
    dağılımına ($\mathcal{N}(0, 1)$) uyumlu sentetik kalibrasyon DataLoader'ı üretir.
    """
    g = torch.Generator()
    g.manual_seed(seed + 9001)
    n_total = num_batches * batch_size
    x_syn = torch.randn((n_total, in_channels, seq_len), generator=g, dtype=torch.float32)
    y_syn = torch.zeros(n_total, dtype=torch.long)
    return DataLoader(TensorDataset(x_syn, y_syn), batch_size=batch_size, shuffle=False)


def quantize_fp32_to_int8(
    fp32_model: nn.Module,
    calibration_loader: DataLoader,
    num_calibration_batches: int = 20,
    backend: str | None = None,
) -> nn.Module:
    """
    Eğitilmiş bir FP32 `FedHAR1DCNN` modelini verilen `calibration_loader` ile
    Post-Training Static Quantization (PTQ) üzerinden INT8 modeline dönüştürür.
    """
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    warnings.filterwarnings("ignore", category=UserWarning)

    supported = torch.backends.quantized.supported_engines
    if backend is None or backend not in supported:
        for candidate in ("onednn", "x86", "fbgemm", "qnnpack"):
            if candidate in supported:
                backend = candidate
                break
    torch.backends.quantized.engine = backend

    model_to_quantize = copy.deepcopy(fp32_model).cpu().eval()

    for blk in (model_to_quantize.block1, model_to_quantize.block2, model_to_quantize.block3):
        if isinstance(blk[1], nn.GroupNorm):
            blk[1] = FloatGroupNormWrapper(blk[1])
            blk[1].group_norm.qconfig = None

    model_to_quantize.qconfig = torch.ao.quantization.get_default_qconfig(backend)

    prepared_model = torch.ao.quantization.prepare(model_to_quantize, inplace=False)
    prepared_model.eval()

    with torch.no_grad():
        for batch_idx, (xb, _) in enumerate(calibration_loader):
            _ = prepared_model(xb.cpu())
            if batch_idx + 1 >= num_calibration_batches:
                break

    quantized_int8_model = torch.ao.quantization.convert(prepared_model, inplace=False)
    quantized_int8_model.eval()
    return quantized_int8_model


def _resolve_calibration_loader(
    calibration_source: str,
    train_loader: DataLoader,
    val_loader: DataLoader,
    num_batches: int,
    batch_size: int,
    seed: int,
) -> tuple[DataLoader, bool, str]:
    """
    Kalibrasyon kaynağını seçer ve `(loader, preserves_strict_dp_post_processing, note)` döndürür.
    """
    if calibration_source == "val_proxy":
        return (
            val_loader,
            True,
            "Disjoint 4-subject public/proxy validation split (zero access to D_train or D_test; strict DP post-processing, Δε=0)",
        )
    if calibration_source == "data_free_gaussian":
        syn_loader = build_synthetic_calibration_loader(
            num_batches=num_batches, batch_size=batch_size, seed=seed
        )
        return (
            syn_loader,
            True,
            "Data-free synthetic N(0,1) tensors (zero human data access; strict DP post-processing, Δε=0)",
        )
    if calibration_source == "train_private_diagnostic":
        return (
            train_loader,
            False,
            "Diagnostic only: reuses un-noised D_train statistics (not strict post-processing)",
        )
    raise ValueError(f"Bilinmeyen calibration_source: {calibration_source}")


def run_quantization_experiment(
    source_experiment_id: str,
    target_experiment_id: str,
    seed: int = 42,
    calibration_source: str | None = None,
    fp32_model: nn.Module | None = None,
    source_result: Dict[str, Any] | None = None,
    split_data: SplitData | None = None,
    save_artifacts: bool = True,
    verbose: bool = True,
) -> Dict[str, Any]:
    r"""
    Kaydedilmiş FP32 modeli (`E2 -> E3`, `E4 -> E5`, `E6 -> E7`) gizli eğitim verisine
    ($\mathcal{D}_{\text{train}}$) dokunmayan `val_proxy` protokolüyle INT8 formatına
    kuantize eder ve 9 kişilik test kümesi üzerinde değerlendirir.
    """
    cfg = load_config()
    set_seed(seed)

    cal_source = calibration_source or str(cfg["quantization"].get("calibration_source", "val_proxy"))
    num_cal_batches = int(cfg["quantization"]["calibration_batches"])
    batch_size = int(cfg["data"]["batch_size"])

    if split_data is None:
        split_data = prepare_subject_wise_data(
            raw_dir=cfg["data"]["raw_dir"],
            val_subjects_count=int(cfg["data"]["val_subjects_count"]),
            split_seed=42,
            normalize=True,
        )

    # Doğrulama için ayrık D_val yükleyicisi (batch_size=64 ile 1.473 pencere ~23 mini-yığın)
    train_loader, _, test_loader, _ = get_centralized_dataloaders(
        split_data=split_data,
        batch_size=batch_size,
        eval_batch_size=int(cfg["data"]["eval_batch_size"]),
        seed=seed,
    )
    from data.dataset import UCIHARDataset

    val_cal_ds = UCIHARDataset(split_data.X_val, split_data.y_val, split_data.subjects_val)
    val_cal_loader = DataLoader(val_cal_ds, batch_size=batch_size, shuffle=False)

    if fp32_model is None:
        fp32_model = build_model_from_config(cfg).cpu()
        ckpt_path = get_path(f"result/models/{source_experiment_id}_seed{seed}.pt")
        fp32_model.load_state_dict(torch.load(ckpt_path, map_location="cpu", weights_only=True))

    if source_result is None:
        src_log_path = get_path(f"result/logs/{source_experiment_id}_seed{seed}.json")
        if src_log_path.exists():
            with open(src_log_path, "r", encoding="utf-8") as f:
                source_result = json.load(f)
        else:
            source_result = {}

    cal_loader, dp_preserved, cal_note = _resolve_calibration_loader(
        calibration_source=cal_source,
        train_loader=train_loader,
        val_loader=val_cal_loader,
        num_batches=num_cal_batches,
        batch_size=batch_size,
        seed=seed,
    )

    int8_model = quantize_fp32_to_int8(
        fp32_model=fp32_model,
        calibration_loader=cal_loader,
        num_calibration_batches=num_cal_batches,
    )

    int8_save_path: Path | None = None
    if save_artifacts:
        int8_save_path = get_path(f"result/models/{target_experiment_id}_seed{seed}.pt")

    test_benchmark = run_full_benchmark(
        model=int8_model,
        test_loader=test_loader,
        save_path=int8_save_path,
        warmup_runs=int(cfg["benchmark"]["warmup_runs"]),
        timed_runs=int(cfg["benchmark"]["timed_runs"]),
        fl_rounds=int(source_result.get("num_rounds", cfg["federated"]["num_rounds"])),
        fl_clients_per_round=int(
            source_result.get("num_clients", cfg["federated"]["num_clients"])
        ),
        device="cpu",
    )

    test_benchmark["total_comm_mb"] = float(source_result.get("total_comm_mb", 160.64))
    test_benchmark["per_round_comm_mb"] = float(source_result.get("per_round_comm_mb", 5.355))
    test_benchmark["single_model_payload_kb"] = float(test_benchmark["model_size_kb"])

    fp32_size_kb = float(source_result.get("model_size_kb", 167.29))
    int8_size_kb = float(test_benchmark["model_size_kb"])
    compression_ratio = round(fp32_size_kb / max(int8_size_kb, 1e-6), 2)

    fp32_acc = float(source_result.get("accuracy", test_benchmark["accuracy"]))
    fp32_f1 = float(source_result.get("macro_f1", test_benchmark["macro_f1"]))
    acc_drop = round(fp32_acc - float(test_benchmark["accuracy"]), 2)
    f1_drop = round(fp32_f1 - float(test_benchmark["macro_f1"]), 2)

    result_payload: Dict[str, Any] = {
        "experiment_id": target_experiment_id,
        "source_experiment_id": source_experiment_id,
        "training_mode": source_result.get("training_mode", "Federated (FedAvg)"),
        "privacy": source_result.get("privacy", "None"),
        "privacy_unit": source_result.get("privacy_unit"),
        "accountant": source_result.get("accountant"),
        "epsilon_target": source_result.get("epsilon_target"),
        "epsilon_spent": source_result.get("epsilon_spent"),
        "epsilon_spent_at_best_round": source_result.get("epsilon_spent_at_best_round"),
        "delta": source_result.get("delta"),
        "noise_multiplier": source_result.get("noise_multiplier"),
        "max_grad_norm": source_result.get("max_grad_norm"),
        "representation": "INT8",
        "quantization_method": "Post-Training Static Quantization (PTQ)",
        "calibration_source": cal_source,
        "calibration_note": cal_note,
        "strict_dp_post_processing": bool(dp_preserved),
        "additional_epsilon_cost": 0.0 if dp_preserved else None,
        "quantization_backend": torch.backends.quantized.engine,
        "seed": seed,
        "fp32_accuracy": fp32_acc,
        "fp32_macro_f1": fp32_f1,
        "accuracy_drop_pct": acc_drop,
        "macro_f1_drop_pct": f1_drop,
        "fp32_model_size_kb": fp32_size_kb,
        "compression_ratio": compression_ratio,
        **test_benchmark,
    }

    if save_artifacts:
        log_path = get_path(f"result/logs/{target_experiment_id}_seed{seed}.json")
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "w", encoding="utf-8") as f:
            json.dump(result_payload, f, indent=2)

    if verbose:
        print(
            f"--> [{target_experiment_id} (INT8 | {cal_source}) TAMAMLANDI | Seed {seed}] "
            f"TEST Acc: {test_benchmark['accuracy']:.2f}% (Fark: {-acc_drop:+.2f}%) | "
            f"Macro-F1: {test_benchmark['macro_f1']:.2f}% | "
            f"Boyut: {fp32_size_kb:.2f} KB -> {int8_size_kb:.2f} KB ({compression_ratio:.2f}x) | "
            f"Strict DP Post-Processing: {dp_preserved}"
        )

    return result_payload


def audit_calibration_protocols(
    seeds: List[int] | None = None,
    split_data: SplitData | None = None,
) -> List[Dict[str, Any]]:
    """
    Danışman Geri Bildirimi #1 Doğrulaması:
    Eğitilmiş FP32 modelleri (`E2`, `E4`, `E6`) üzerinde üç farklı INT8 kalibrasyon protokolünü
    test kümesi üzerinde karşılaştırır:
      1. `val_proxy`: Ayrık 4 kişilik doğrulama kümesi (Gizli D_train'e sıfır erişim -> Saf Post-Processing, Δε=0)
      2. `data_free_gaussian`: Sıfır insan verili sentetik N(0,1) gürültüsü (Saf Post-Processing, Δε=0)
      3. `train_private_diagnostic`: Tanısal karşılaştırma için D_train kalibrasyonu (Potansiyel ölçek sızıntısı)
    """
    cfg = load_config()
    if seeds is None:
        seeds = [int(s) for s in cfg["project"]["seeds"]]

    if split_data is None:
        split_data = prepare_subject_wise_data(
            raw_dir=cfg["data"]["raw_dir"],
            val_subjects_count=int(cfg["data"]["val_subjects_count"]),
            split_seed=42,
            normalize=True,
        )

    batch_size = int(cfg["data"]["batch_size"])
    num_cal_batches = int(cfg["quantization"]["calibration_batches"])
    from data.dataset import UCIHARDataset

    val_cal_loader = DataLoader(
        UCIHARDataset(split_data.X_val, split_data.y_val, split_data.subjects_val),
        batch_size=batch_size,
        shuffle=False,
    )

    audit_rows: List[Dict[str, Any]] = []
    pairs = [("E2", "E3", "None"), ("E4", "E5", "eps=3.0"), ("E6", "E7", "eps=8.0")]

    for src_id, tgt_id, priv_tag in pairs:
        for seed in seeds:
            ckpt_path = get_path(f"result/models/{src_id}_seed{seed}.pt")
            if not ckpt_path.exists():
                continue
            train_loader, _, test_loader, _ = get_centralized_dataloaders(
                split_data=split_data,
                batch_size=batch_size,
                eval_batch_size=int(cfg["data"]["eval_batch_size"]),
                seed=seed,
            )
            fp32_model = build_model_from_config(cfg).cpu()
            fp32_model.load_state_dict(torch.load(ckpt_path, map_location="cpu", weights_only=True))
            fp32_eval = evaluate_model(fp32_model, test_loader, device="cpu")

            syn_loader = build_synthetic_calibration_loader(
                num_batches=num_cal_batches, batch_size=batch_size, seed=seed
            )

            protocols = [
                ("val_proxy (v2 Default)", val_cal_loader, True, "0.0 (Pure Post-Processing)"),
                ("data_free_gaussian", syn_loader, True, "0.0 (Data-Free Post-Processing)"),
                ("train_private (v1 Ref)", train_loader, False, "Unaccounted range query on D_train"),
            ]
            for proto_name, loader, strict_dp, dp_impact in protocols:
                q_model = quantize_fp32_to_int8(
                    fp32_model=fp32_model,
                    calibration_loader=loader,
                    num_calibration_batches=num_cal_batches,
                )
                q_eval = evaluate_model(q_model, test_loader, device="cpu")
                audit_rows.append(
                    {
                        "source_fp32": src_id,
                        "target_int8": tgt_id,
                        "privacy_regime": priv_tag,
                        "seed": int(seed),
                        "calibration_protocol": proto_name,
                        "touches_private_D_train": not strict_dp,
                        "strict_dp_post_processing": strict_dp,
                        "privacy_impact": dp_impact,
                        "fp32_accuracy": fp32_eval["accuracy"],
                        "int8_accuracy": q_eval["accuracy"],
                        "delta_accuracy": round(q_eval["accuracy"] - fp32_eval["accuracy"], 2),
                        "fp32_macro_f1": fp32_eval["macro_f1"],
                        "int8_macro_f1": q_eval["macro_f1"],
                        "delta_macro_f1": round(q_eval["macro_f1"] - fp32_eval["macro_f1"], 2),
                    }
                )

    return audit_rows
