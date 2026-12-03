# Spec History

Chronological record of project specs, scope updates, and prompts kept during development. We did most of our work in colab, so at the end we had to restructure some of our cells into neater python files, and also simplified it down to make it more understandable. 

## November 2026

All generated with Gemini models

### Tue, November 10 

how do I utilize this api to pull car data I need for my car comparision coding project?

### Thu, November 12

for these cars what is the best api call options? what potential modifications could we make to pull the data if needed? 

1. Ford
2020 Ford F-150 - Truck
2020 Ford Explorer - SUV
2020 Ford Fusion - Sedan

2. Chevrolet
2021 Chevrolet Silverado - Truck
2021 Chevrolet Tahoe - SUV
2021 Chevrolet Malibu - Sedan

3. Jeep
2019 Jeep Gladiator - Truck
2019 Jeep Cherokee - SUV
2019 Jeep Wrangler - SUV

4. Toyota
2016 Toyota Tacoma - Truck
2016 Toyota RAV4 - SUV
2016 Toyota Corolla - Sedan

5. Honda
2022 Honda Ridgeline - Truck
2022 Honda CR-V - SUV
2022 Honda Civic - Sedan

6. Lexus
2018 Lexus RX L - SUV
2018 Lexus ES 350 - Sedan
2018 Lexus LS 500 - Sedan

7. BMW
2017 BMW X5 - SUV
2017 BMW 3 series - Sedan
2017 BMW 330i - Sedan

8. Mercedes Benz
2020 Mercedes Benz GLE class - SUV
2020 Mercedes Benz A Class A 220 - Sedan
2020 Mercedes Benz C Class - Sedan

9. Audi
2019 Audi Q3 - SUV
2019 Audi A4 - Sedan
2019 Audi A3 - Sedan

10. Kia
2015 Kia Sorento - SUV
2015 Kia Rio - Sedan
2015 Kia Optima - Sedan

Well to design the scoring logic I need to know what data is accessible via api's and scraping it up manually online without a paywall. With the categories we listed above, what isn't accessible right now with the two websites we have? My instructor also said I should check recalls vs price and other categories since good will be subjective and being able to change the weight of factors could lead to different results

If it's simpler only use one kaggle file use the database thats more recent and goes up to 2023

### Thu, November 19th

how could we expand the car collection?

### December 2 2026

Write simple, beginner-friendly, well-commented Python code split into three files—data_loader.py, scoring.py, and plots.py—for a 1st-year mechanical engineering student project focused ONLY on the original 30-car dataset (10 brands: Ford, Chevrolet, Jeep, Toyota, Honda, Lexus, BMW, Mercedes-Benz, Audi, and Kia; 3 models each, classified into Truck, SUV, and Sedan).

Keep the code straightforward, readable, and easy to explain line by line.
1. data_loader.py:
- Include functions to load the cached 30-car CSV ("cars_30_master_fixed.csv") by default (force_refresh=False), and optionally rebuild it from "cars.csv" (or "archive.zip") using TARGET_30_CARS_NEW, get_nhtsa_data, get_fueleconomy_data, and parse_csv_mpg_fallback when force_refresh=True.
- Include plain comments explaining why each step exists (e.g., caching so we don't hit APIs every run, EPA 55/45 fallback formula, and five-year cost).
- Put any test/print run inside `if __name__ == "__main__":` so importing the file into a notebook has no side effects.

2. scoring.py:
- Include `classify_vehicle(model)` using the 30-car `trucks` and `suvs` lists (with `"Sedan"` otherwise) and `compute_scores(group)` using within-category min-max normalization for Price (lower is better), MPG (higher is better), and Recalls (fewer is better, 100 if max recalls is 0), combined with weights 0.40 * price + 0.35 * mpg + 0.25 * recalls into "Category Score".
- Include a wrapper function (e.g., `score_30_cars(df)`) that saves `df["Category"]` before `.groupby("Category", group_keys=False).apply(compute_scores)` and restores `df["Category"]` afterward so newer pandas versions do not drop the grouping column.
- Include a simple helper function to print or return category rankings and the top vehicle in each category ("Truck", "SUV", "Sedan").

3. plots.py:
- Include simple functions using matplotlib and seaborn to create and save two report figures matching the 30-car dataset:
  1) Overall Vehicle Scores by Category (0-100 Scale) horizontal bar chart
  2) Price vs. Fuel Economy (MPG) by Vehicle Category scatter plot (with top-scoring vehicle labels if helpful)
- Use `plt.savefig(..., dpi=200, bbox_inches="tight")` so figures save cleanly for the report without relying on screenshots.

Time constraints limited additional car additions and categories, on top of making for more work to understand, so ultimately the code was simplified and formatted with these results and sections.  

can you fix the code so the labels in figure 2 are top SUV top Truck and top Sedan, and can you add the third figure table with neat organization of the categories?
