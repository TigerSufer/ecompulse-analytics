from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Any
import yaml

@dataclass(frozen=True)
class ProjectConfig:
    name: str; scenario: str; seed: int
@dataclass(frozen=True)
class DataConfig:
    start_date: str; days: int; users: int; items: int; contents: int; impressions: int; demo_database: str
@dataclass(frozen=True)
class ExperimentConfig:
    id: str; start_day: int; treatment_share: float; expected_ctr_lift: float; expected_cvr_lift: float
@dataclass(frozen=True)
class AnomalyConfig:
    bug_day: int; bug_device: str; bug_channel: str; click_loss: float
@dataclass(frozen=True)
class ReportingConfig:
    output_dir: str
@dataclass(frozen=True)
class Config:
    project: ProjectConfig; data: DataConfig; experiment: ExperimentConfig; anomaly: AnomalyConfig; reporting: ReportingConfig

def _require(mapping: dict[str, Any], key: str) -> Any:
    if key not in mapping: raise KeyError(f"Missing required config key: {key}")
    return mapping[key]

def load_config(path: str | Path) -> Config:
    with Path(path).open("r", encoding="utf-8") as fh: raw = yaml.safe_load(fh)
    cfg = Config(ProjectConfig(**_require(raw,"project")), DataConfig(**_require(raw,"data")), ExperimentConfig(**_require(raw,"experiment")), AnomalyConfig(**_require(raw,"anomaly")), ReportingConfig(**_require(raw,"reporting")))
    if cfg.data.days < 14: raise ValueError("data.days must be at least 14")
    if not 0 < cfg.experiment.treatment_share < 1: raise ValueError("treatment_share must be between 0 and 1")
    if cfg.data.impressions < 1000: raise ValueError("impressions must be at least 1,000")
    return cfg
