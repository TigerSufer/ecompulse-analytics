.PHONY: install demo test dashboard clean
install:
	python -m pip install -e .[dashboard,dev]
demo:
	PYTHONPATH=src python scripts/build_all.py --config configs/config.yaml
test:
	PYTHONPATH=src pytest
dashboard:
	streamlit run dashboard/streamlit_app.py -- --db data/sample/ecompulse_demo.db
clean:
	rm -f data/sample/ecompulse_demo.db data/sample/ecompulse_demo.db-* data/exports/*.csv reports/tables/*.csv reports/figures/*.png
