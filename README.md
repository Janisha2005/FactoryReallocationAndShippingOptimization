# Factory Reallocation & Shipping Optimization Dashboard

<p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white" alt="Plotly">
  <img src="https://img.shields.io/badge/Optimization-Decision_Support-168A72?style=flat-square" alt="Optimization">
  <img src="https://img.shields.io/badge/Tests-Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="Pytest">
</p>


A Streamlit decision-support prototype using the Nassau Candy Distributor orders dataset (10,194 order lines), simulated factory/product mappings, and approximate destination coordinates.

## Windows setup

Open a terminal in this folder:

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If you use Anaconda instead, activate your environment and run the final two commands.

## Tests

```powershell
python -m pytest -q
```

## Files

- `app.py`: four Streamlit dashboard modules and sidebar filters
- `dashboard/data_loader.py`: reads and validates CSVs; handles source date format
- `dashboard/locations.py`: approximate state/province coordinate references
- `dashboard/optimization.py`: eligible factory options, Haversine distances, scenario scoring, ranking, what-if comparison
- `dashboard/simulator.py`: product-level factory comparison
- `dashboard/risk_analysis.py`: monthly simulated capacity and data warnings
- `dashboard/charts.py`: Plotly charts
- `data/`: original uploaded CSV plus two simulated reference CSVs
- `tests/test_optimization.py`: core calculation tests
- `reports/`: research paper and executive summary writing templates

The application automatically uses `data/processed/cleaned_orders.csv` if it exists; otherwise it reads `data/Nassau Candy Distributor.csv` and parses source dates as DD-MM-YYYY.

## How to use

1. Select product, region, and ship mode in the sidebar.
2. Review factory comparisons in **Factory Simulator**.
3. Choose two eligible facilities in **What-If Scenarios**.
4. Download ranked recommendations in **Recommendations**.
5. Inspect monthly assumed capacity and optional financial warnings in **Risk & Impact**.

The profit priority slider requires enabling simulated freight costs. With a constant assumed cost per kilometre, both speed and profit prefer the nearest eligible factory. A meaningful trade-off would require factory-specific production/freight rates, handling times, and real constraints.

## Scientific limitations

- Historical data has order dates beginning in 2024 and ship dates extending into 2030, producing very long calculated shipping durations. Validate these dates against the source before interpreting any prediction accuracy.
- Original factory assignments, freight invoices, actual factory coordinates, and verified factory capacities are unavailable.
- All five factory locations, capacities, and product eligibility assignments in this prototype are **simulated**.
- Destination coordinates represent state/province reference points, not individual customer addresses.
- Distance is Haversine straight-line distance, not a road, freight, or customs route.
- Scenario transit days are an explicitly assumed distance/rate proxy, **not** outputs of Notebook 3's trained model. The earlier shipping model did not include historical factory assignments and cannot establish factory-specific causal effects.
- Monthly capacity is **flagged** but not enforced in recommendation selection.
- What-if baseline factories are user-selected hypothetical scenarios, not recorded historical assignments.
- Freight-cost and net-profit scenarios are not measured economic gains.

## Suggested next step

Add verified factory assignment history, facility production costs, route distances, shipment-level freight charges, and monthly production capacity. Then train a factory-aware time model and implement capacity-constrained optimization.
