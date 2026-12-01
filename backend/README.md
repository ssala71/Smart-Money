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

The data-loading and stock-analysis foundation is complete. The remaining portfolio strategies, calculations, validation, and interface integration are assigned to Person 1.

## Data location

The prepared stock dataset will be stored in the repository-level `data/stocks.csv` file. This backend folder contains processing logic; it is not intended to duplicate the source dataset.

## Current status

The backend now contains the complete reusable data, analysis, strategy, calculation, and validation layers used by `app.py`.
