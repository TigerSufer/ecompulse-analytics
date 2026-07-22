# EcomPulse — Enterprise Short-Video Commerce Analytics

A reproducible portfolio project covering layered SQL modeling, KPI governance, funnel/cohort analytics, A/B testing, anomaly root-cause analysis, CTR modeling, recommendation baselines, dashboards, tests, CI, Excel and PowerPoint deliverables.

The bundled synthetic demo includes 75,000 impressions and 130,978 events. The recommendation experiment shows a statistically significant +17.31% relative CTR lift; the anomaly workflow identifies an Android recommendation-feed tracking issue.

```bash
pip install -r requirements.txt
PYTHONPATH=src pytest
PYTHONPATH=src python scripts/build_all.py --config configs/config.yaml
streamlit run dashboard/streamlit_app.py -- --db data/sample/ecompulse_demo.db
```

All data is synthetic. Present the work as an independent portfolio project, not employment at a real company.
