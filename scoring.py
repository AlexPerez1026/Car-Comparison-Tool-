import pandas as pd
import numpy as np

# Group configurations representing SUVs and Trucks
trucks = ["F-150", "Silverado", "Gladiator", "Tacoma", "Ridgeline"]
suvs = [
    "Explorer", "Tahoe", "Cherokee", "Wrangler", "RAV4",
    "CR-V", "RX L", "X3", "GLE class", "Q3", "Sorento"
]

def classify_vehicle(model):
    """Simple model-to-category classifier."""
    if model in trucks:
        return "Truck"
    elif model in suvs:
        return "SUV"
    else:
        return "Sedan"

def compute_scores(group):
    """Calculates normalizations and weighted category scores inside a category group."""
    # Price metric (lower price yields higher score)
    min_p, max_p = group["Price"].min(), group["Price"].max()
    p_score = (
        100
        if max_p == min_p
        else (1 - (group["Price" ] - min_p) / (max_p - min_p)) * 100
    )

    # MPG metric (higher fuel economy yields higher score)
    min_m, max_m = group["MPG"].min(), group["MPG"].max()
    m_score = (
        100
        if max_m == min_m
        else ((group["MPG"] - min_m) / (max_m - min_m)) * 100
    )

    # Reliability metric (fewer recalls yields higher score)
    max_r = group["Recalls"].max()
    r_score = (
        100
        if max_r == 0
        else (1 - (group["Recalls"] / (max_r if max_r > 0 else 1))) * 100
    )

    # Combined Score weighting formula: 40% Price, 35% MPG, 25% Recalls
    group["Category Score"] = (p_score * 0.40) + (m_score * 0.35) + (r_score * 0.25)
    return group

def score_30_cars(df):
    """Score the 30-car dataset by Category while preserving the Category column."""
    scored_input = df.copy()

    # Map cached CSV column names ('Market_Price', 'Combined_MPG') to 'Price' and 'MPG'
    if "Price" not in scored_input.columns and "Market_Price" in scored_input.columns:
        scored_input["Price"] = scored_input["Market_Price"]
    if "MPG" not in scored_input.columns and "Combined_MPG" in scored_input.columns:
        scored_input["MPG"] = scored_input["Combined_MPG"]

    if "Category" not in scored_input.columns:
        scored_input["Category"] = scored_input["Model"].apply(classify_vehicle)

    saved_categories = scored_input["Category"].copy()
    df_scored = scored_input.groupby("Category", group_keys=False).apply(compute_scores)
    df_scored["Category"] = saved_categories.reindex(df_scored.index)
    return df_scored

def print_rankings(df):
    """Prints simple formatted rankings and selected category leaders."""
    for category in ["Truck", "SUV", "Sedan"]:
        cat_df = df[df["Category"] == category].sort_values(by="Category Score", ascending=False)
        print("\n" + "=" * 50)
        print(f"         RANKINGS: {category.upper()}S")
        print("=" * 50)
        print(cat_df[["Year", "Make", "Model", "Price", "MPG", "Recalls", "Category Score"]].to_string(index=False))

        winner = cat_df.iloc[0]
        print(f"\n🏆 Winner: {winner['Year']} {winner['Make']} {winner['Model']} (Score: {winner['Category Score']:.1f}/100)")

if __name__ == "__main__":
    # Simple local execution validation
    import os
    if os.path.exists("cars_30_master_fixed.csv"):
        df_cars = pd.read_csv("cars_30_master_fixed.csv")
        df_scored = score_30_cars(df_cars)
        print_rankings(df_scored)
