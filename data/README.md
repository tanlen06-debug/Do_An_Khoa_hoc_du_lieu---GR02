# Hướng dẫn dữ liệu GR02 — DataCo Smart Supply Chain

Dữ liệu thô và dữ liệu đã xử lý **không được commit lên GitHub** (đã loại trong `.gitignore`).

## Tải dữ liệu thô vào `data/raw/`
1. Tải từ [Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) hoặc [Mendeley Data (DOI: `10.17632/8gx2fvg2k6.5`)](https://data.mendeley.com/datasets/8gx2fvg2k6/5).
2. Đặt tối thiểu 2 tệp vào `data/raw/`:
   - `DataCoSupplyChainDataset.csv` (180.519 dòng × 53 cột, encoding `latin1`)
   - `DescriptionDataCoSupplyChain.csv` (từ điển dữ liệu)
3. Chạy `.venv\Scripts\python.exe src\pipeline_dataco.py` để tái tạo toàn bộ `data/processed/`, `models/`, `reports/tables/` và `reports/figures/`.
