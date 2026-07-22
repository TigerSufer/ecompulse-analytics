from __future__ import annotations
import argparse,json,sys
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from ecompulse.config import load_config
from ecompulse.generator import generate_data
from ecompulse.database import connect,load_generated_data
from ecompulse.warehouse import build_warehouse,run_data_quality_checks,export_core_tables
from ecompulse.ab_testing import analyze_experiment
from ecompulse.anomaly import detect_daily_anomalies,root_cause_breakdown
from ecompulse.modeling import train_ctr_models
from ecompulse.recommender import evaluate_item_cf
from ecompulse.reporting import create_figures,create_static_dashboard,write_business_report,write_run_manifest
from ecompulse.metrics import executive_snapshot
def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default=str(ROOT/'configs/config.yaml'));a=p.parse_args();cfg=load_config(a.config);db=ROOT/cfg.data.demo_database;db.parent.mkdir(parents=True,exist_ok=True);db.unlink(missing_ok=True)
    print('[1/9] generate');data=generate_data(cfg);print(len(data.impressions),len(data.event_log));c=connect(db)
    print('[2/9] load');load_generated_data(c,data);print('[3/9] warehouse');build_warehouse(c,ROOT)
    print('[4/9] quality');q=run_data_quality_checks(c);assert (q.status=='PASS').all();export_core_tables(c,ROOT/'data/exports');q.to_csv(ROOT/'reports/tables/data_quality_checks.csv',index=False,encoding='utf-8-sig');data.impressions.head(10000).to_csv(ROOT/'data/sample/impressions_sample_10k.csv.gz',index=False,compression='gzip')
    print('[5/9] experiment/anomaly');ab,diag=analyze_experiment(c,cfg.experiment.treatment_share);anom=detect_daily_anomalies(c);ad=str((pd.Timestamp(cfg.data.start_date)+pd.Timedelta(days=cfg.anomaly.bug_day)).date());rca=root_cause_breakdown(c,ad)
    for df,name in [(ab,'ab_test_results'),(diag,'ab_test_diagnostics'),(anom,'anomalies'),(rca,'anomaly_root_cause')]:df.to_csv(ROOT/f'reports/tables/{name}.csv',index=False,encoding='utf-8-sig')
    print('[6/9] models');mm,fi=train_ctr_models(c,ROOT/'models');rm,re=evaluate_item_cf(c);[(df.to_csv(ROOT/f'reports/tables/{name}.csv',index=False,encoding='utf-8-sig')) for df,name in [(mm,'ctr_model_metrics'),(fi,'ctr_feature_importance'),(rm,'recommender_metrics'),(re,'recommendation_examples')]]
    print('[7/9] visuals');figs=create_figures(c,ROOT/'reports/figures');dash=create_static_dashboard(c,ROOT/'dashboard/static_dashboard.html')
    print('[8/9] report');report=write_business_report(c,ab,diag,anom,rca,mm,rm,q,ROOT/'reports/business_analysis_report.md');manifest={'project':cfg.project.name,'database':str(db.relative_to(ROOT)),'snapshot':executive_snapshot(c),'row_counts':{'raw_users':len(data.users),'raw_items':len(data.items),'raw_contents':len(data.contents),'raw_impressions':len(data.impressions),'raw_event_log':len(data.event_log),'raw_orders':len(data.orders)},'quality_checks_passed':int((q.status=='PASS').sum()),'quality_checks_total':len(q),'report':str(report.relative_to(ROOT)),'dashboard':str(dash.relative_to(ROOT)),'figures':{k:str(v.relative_to(ROOT)) for k,v in figs.items()}};write_run_manifest(ROOT/'reports/run_manifest.json',manifest);c.execute('PRAGMA wal_checkpoint(TRUNCATE)');c.close();print('[9/9] done');print(json.dumps(manifest,ensure_ascii=False,indent=2,default=str))
if __name__=='__main__':main()
