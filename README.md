# MCEN 1030 Vehicle Comparison Project

Compares 30 vehicles across 10 brands (Ford, Chevrolet, Jeep, Toyota, Honda, Lexus, BMW, Mercedes-Benz, Audi, and Kia) grouped into **Truck**, **SUV**, and **Sedan** categories using price, fuel economy (MPG), and recall data, scored on a 0–100 scale.

## Where to Start
- **`interactive_compare.ipynb`**: Main notebook that loads the 30-car dataset, runs scoring and plot generation, and provides the interactive comparison controls.
- **`data_loader.py`**: Loads cached 30-car data (`cars_30_master_fixed.csv`) by default (`force_refresh=False`), with optional filtering of `cars.csv` (`archive.zip`) and NHTSA / FuelEconomy.gov API lookups when `force_refresh=True`.
- **`scoring.py`**: Classifies vehicles into `Truck`, `SUV`, and `Sedan` and calculates category scores (`0.40` price + `0.35` MPG + `0.25` recalls) while preserving the `Category` column.
- **`plots.py`**: Generates and saves the report figures (`vehicle_scores_ranking.png`, `price_vs_mpg_scatter.png`, and `category_rankings_table.png`).

## Required Packages
Install the needed Python packages before running:

```bash
pip install pandas numpy matplotlib seaborn requests ipywidgets
