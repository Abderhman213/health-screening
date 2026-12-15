# ML — Phase 1

```bash
pip install -r requirements.txt
# put LLCP2023.XPT and LLCP2022.XPT (from cdc.gov/brfss) in ../data_raw
python prepare.py ../data_raw      # XPT -> data/brfss2023.parquet, data/brfss2022.parquet
python train.py                    # diabetes, cardiovascular, hypertension -> models/*.joblib
python train_obesity.py            # obesity lifestyle model (data/uci_obesity.csv)
```
Results: `reports/metrics.json` and `reports/evaluation.md`.
