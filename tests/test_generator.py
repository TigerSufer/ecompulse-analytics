from ecompulse.config import *
from ecompulse.generator import generate_data
def cfg():return Config(ProjectConfig('t','t',42),DataConfig('2026-01-01',20,500,80,150,5000,':memory:'),ExperimentConfig('e',10,.5,.08,.04),AnomalyConfig(12,'Android','recommendation_feed',.4),ReportingConfig('reports'))
def test_monotonic():
    x=generate_data(cfg()).impressions;assert (x.clicked<=x.played).all() and (x.added_cart<=x.clicked).all() and (x.paid<=x.ordered).all() and x.impression_id.is_unique
def test_deterministic():assert generate_data(cfg()).impressions.head(20).equals(generate_data(cfg()).impressions.head(20))
