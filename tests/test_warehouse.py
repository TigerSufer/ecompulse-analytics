import sqlite3
from pathlib import Path
from ecompulse.config import *
from ecompulse.generator import generate_data
from ecompulse.database import load_generated_data
from ecompulse.warehouse import build_warehouse,run_data_quality_checks
def test_wh():
    cfg=Config(ProjectConfig('t','t',7),DataConfig('2026-01-01',20,400,70,120,4000,':memory:'),ExperimentConfig('e',10,.5,.08,.04),AnomalyConfig(12,'Android','recommendation_feed',.4),ReportingConfig('reports'));c=sqlite3.connect(':memory:');load_generated_data(c,generate_data(cfg));build_warehouse(c,Path(__file__).resolve().parents[1]);assert c.execute('SELECT COUNT(*) FROM dwd_impression_detail').fetchone()[0]==4000;assert (run_data_quality_checks(c).status=='PASS').all()
