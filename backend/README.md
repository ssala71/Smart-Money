# Backend

This folder contains the reusable data, analysis, portfolio, calculation, and validation components for Smart Money. The Streamlit interface will call these components rather than placing business logic directly in the user interface.

## Planned backend modules

```text
backend/
├── README.md
├── data_loader.py
├── stock_analysis.py
├── portfolio_strategy.py
├── calculations.py
└── validation.py
```

The first-half foundation will establish the data-loading and stock-analysis responsibilities. The second half will add portfolio strategies, portfolio calculations, validation, and interface integration.

## Data location

The prepared stock dataset will be stored in the repository-level `data/stocks.csv` file. This backend folder contains processing logic; it is not intended to duplicate the source dataset.

## Current status

This branch establishes the backend boundary and documents the data-source plan. Backend implementation will be added in later branches.
