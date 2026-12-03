PYTHON := .venv/bin/python

.PHONY: start data

start:
	$(PYTHON) -m streamlit run app.py --server.address localhost

data:
	$(PYTHON) -m jupyter nbconvert --to notebook --execute notebooks/init.ipynb --stdout --ExecutePreprocessor.timeout=900 > /dev/null
