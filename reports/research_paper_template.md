# Factory Reallocation and Shipping Optimization: A Simulation-Based Decision Support Study

## Abstract

This study examines order distribution and shipping characteristics in a 10,194-record Nassau Candy Distributor dataset. Exploratory analysis, shipping-duration modeling, and simulated factory allocation are used to investigate the feasibility of decision-support recommendations. Five simulated facilities and product eligibility mappings are evaluated using approximate state/province coordinates and Haversine distances. Findings must be reported as scenario results, not verified operational savings.

## 1. Introduction

Explain the challenges of distribution-network allocation, lead-time variability, and the need for interpretable logistics decisions.

## 2. Research Objectives

- Examine order distribution by region, product, and shipping mode.
- Assess the reliability of historical shipping dates.
- Compare regression models for shipping duration, subject to date validation.
- Rank simulated eligible factories by distance and optional assumed freight costs.
- Identify capacity and profitability risks that require better data.

## 3. Dataset and Data Quality

Document the 18 original fields and 10,194 records. Include missing-value and duplicate checks. Investigate source order dates from 2024 and shipping dates extending into 2030; do not label long computed intervals as normal logistics lead times without validation.

## 4. Methodology

Describe EDA, preprocessing, chronological model evaluation, Haversine distance calculation, simulated product-to-factory eligibility, scenario ranking, and monthly assumed capacity checks. Explain all scenario parameters and why factory-specific prediction is not identified by the data.

## 5. Exploratory Data Analysis

Insert actual charts and computed summaries from Notebook 1. Describe only observed patterns.

## 6. Predictive Model Results

Insert actual held-out MAE, RMSE, R², test dates, and model comparisons from Notebook 3 after source-date verification. Avoid invented scores.

## 7. Factory Allocation Results

Insert actual coverage, factory distribution, and distance comparisons from the Streamlit dashboard. These represent hypothetical eligible-factory alternatives, not improvements against recorded assignments.

## 8. Risk and Sensitivity Analysis

Discuss simulated capacity alerts, unverified shipping costs, uncertain destination coordinates, and sensitivity to the assumed distance-per-day and cost-per-km parameters.

## 9. Recommendations

Pilot the approach with verified factory locations, product capabilities, monthly production schedules, and actual freight/lead-time observations. Add capacity-constrained optimization only after validating these inputs.

## 10. Limitations and Future Work

Explicitly distinguish historical facts, simulated assumptions, and predicted outcomes. Discuss road routing, customs, freight tariffs, and the inability to estimate causal factory reassignment effects from the available dataset.

## 11. Conclusion

Summarize only the results actually produced by your analysis and the dashboard.

## References

Add relevant, verified research references and cite the dataset source. Do not fabricate references.
