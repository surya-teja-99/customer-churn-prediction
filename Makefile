# Customer Churn Prediction — pipeline shortcuts
# Run `make help` for the list of targets.

PYTHON ?= python

.PHONY: help install data clean train evaluate db sql test all

help:
	@echo "install   Install dependencies from requirements.txt"
	@echo "data      Download the IBM Telco dataset"
	@echo "clean     Clean data and create the train/test split"
	@echo "train     Train Logistic Regression and Random Forest"
	@echo "evaluate  Evaluate models, write results/ and images/"
	@echo "db        Build data/churn.db from the cleaned data"
	@echo "sql       Run analysis.sql against data/churn.db"
	@echo "test      Run the results sanity tests"
	@echo "all       data -> clean -> train -> evaluate -> db"

install:
	$(PYTHON) -m pip install -r requirements.txt

data:
	$(PYTHON) src/download_data.py

clean:
	$(PYTHON) src/data_cleaning.py

train:
	$(PYTHON) src/train.py

evaluate:
	$(PYTHON) src/evaluate.py

db:
	$(PYTHON) src/build_db.py

sql:
	sqlite3 data/churn.db < analysis.sql

test:
	$(PYTHON) -m unittest discover -s tests -v

all: data clean train evaluate db
