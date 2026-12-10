"""v2 Adım 1 Doğrulama Testi: 5 Tohumlu Konfigürasyon ve Yol İzolasyonu Testleri."""

import torch
from configs.config_loader import PROJECT_ROOT, get_path, load_config, set_seed


def test_load_v2_default_config():
    cfg = load_config()
    assert cfg["project"]["name"] == "FedHAR-Q-v2"
    assert len(cfg["project"]["seeds"]) == 5
    assert cfg["project"]["seeds"] == [42, 123, 999, 2024, 777]
    assert cfg["quantization"]["calibration_source"] == "val_proxy"
    assert cfg["privacy"]["poisson_sampling"] is True
    assert cfg["data"]["in_channels"] == 9
    assert cfg["data"]["seq_len"] == 128
    assert cfg["data"]["num_classes"] == 6


def test_v2_path_isolation():
    """v2 çıktılarının kök v1 klasörüne değil yalnızca v2/ altına yönlendiğini doğrular."""
    assert PROJECT_ROOT.name == "v2"
    assert get_path("result/models").resolve().parents[1].name == "v2"
    assert get_path(load_config()["data"]["raw_dir"]).exists()


def test_seed_reproducibility():
    set_seed(2024)
    t1 = torch.randn(5, 5)
    set_seed(2024)
    t2 = torch.randn(5, 5)
    assert torch.allclose(t1, t2)
