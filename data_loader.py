import os
import time
import requests
import pandas as pd
import numpy as np

# ---------------------------------------------------------
# Target 30-Car Definition with Specific Search Configuration
# Structure: (Year, Make, Model, CSV_Model_Prefixes, NHTSA_Model, FuelEcon_Model)
# ---------------------------------------------------------
TARGET_30_CARS_NEW = [
    (2020, "Ford", "F-150", ["F-150"], "F-150", "F150 Pickup 2WD"),
    (2020, "Ford", "Explorer", ["Explorer"], "Explorer", "Explorer AWD"),
    (2020, "Ford", "Fusion", ["Fusion"], "Fusion", "Fusion FWD"),
    (2021, "Chevrolet", "Silverado", ["Silverado"], "Silverado", "Silverado 1500 2WD"),
    (2021, "Chevrolet", "Tahoe", ["Tahoe"], "Tahoe", "Tahoe 2WD"),
    (2021, "Chevrolet", "Malibu", ["Malibu"], "Malibu", "Malibu"),
    (2020, "Jeep", "Gladiator", ["Gladiator"], "Gladiator", "Gladiator 4WD"),
    (2019, "Jeep", "Cherokee", ["Cherokee"], "Cherokee", "Cherokee FWD"),
    (2019, "Jeep", "Wrangler", ["Wrangler"], "Wrangler", "Wrangler 4WD"),
    (2016, "Toyota", "Tacoma", ["Tacoma"], "Tacoma", "Tacoma 2WD"),
    (2016, "Toyota", "RAV4", ["RAV4"], "RAV4", "RAV4"),
    (2016, "Toyota", "Corolla", ["Corolla"], "Corolla", "Corolla"),
    (2022, "Honda", "Ridgeline", ["Ridgeline"], "Ridgeline", "Ridgeline AWD"),
    (2022, "Honda", "CR-V", ["CR-V"], "CR-V", "CR-V FWD"),
    (2022, "Honda", "Civic", ["Civic"], "Civic", "Civic 4Dr"),
    (2018, "Lexus", "RX L", ["RX L", "RX"], "RX", "RX 350L"),
    (2018, "Lexus", "ES 350", ["ES 350", "ES"], "ES", "ES 350"),
    (2018, "Lexus", "LS 500", ["LS 500", "LS"], "LS", "LS 500"),
    (2017, "BMW", "X3", ["X3"], "X3", "X3 xDrive28i"),
    (2017, "BMW", "3 series", ["320i", "328i", "330i", "340i", "3 series", "3"], "3 Series", "320i"),
    (2017, "BMW", "330i", ["330 ", "330"], "330i", "330i"),
    (2020, "Mercedes-Benz", "GLE class", ["GLE 350", "GLE 450", "GLE"], "GLE-Class", "GLE350 4matic"),
    (2020, "Mercedes-Benz", "A Class A 220", ["A 220", "A-Class"], "A-Class", "A220"),
    (2020, "Mercedes-Benz", "C Class", ["C 300", "C-Class"], "C-Class", "C300"),
    (2019, "Audi", "Q3", ["Q3"], "Q3", "Q3"),
    (2019, "Audi", "A4", ["A4"], "A4", "A4"),
    (2019, "Audi", "A3", ["A3"], "A3", "A3"),
    (2015, "Kia", "Sorento", ["Sorento"], "Sorento", "Sorento 2WD"),
    (2015, "Kia", "Rio", ["Rio"], "Rio", "Rio"),
    (2015, "Kia", "Optima", ["Optima"], "Optima", "Optima")
]

# ---------------------------------------------------------
# LIVE API FETCHERS & HELPER FUNCTIONS
# ---------------------------------------------------------
def get_nhtsa_data(year, make, nhtsa_model, fallback_model=None):
    """Fetches Recall Count and Complaint Count from NHTSA API."""
    models_to_try = [nhtsa_model]
    if fallback_model and fallback_model not in models_to_try:
        models_to_try.append(fallback_model)

    recalls, complaints = 0, 0
    for mdl in models_to_try:
        params = {"make": make, "model": mdl, "modelYear": int(year)}
        try:
            r_res = requests.get("https://api.nhtsa.gov/recalls/recallsByVehicle", params=params, timeout=10)
            if r_res.status_code == 200:
                recalls = max(recalls, r_res.json().get("Count", 0))

            c_res = requests.get("https://api.nhtsa.gov/complaints/complaintsByVehicle", params=params, timeout=10)
            if c_res.status_code == 200:
                complaints = max(complaints, c_res.json().get("Count", 0))

            if recalls > 0 or complaints > 0:
                break
        except Exception:
            pass
    return recalls, complaints

def get_fueleconomy_data(year, make, fe_model, fallback_model=None):
    """Gets Combined MPG and Annual Fuel Cost from FuelEconomy.gov."""
    models_to_try = [fe_model]
    if fallback_model and fallback_model not in models_to_try:
        models_to_try.append(fallback_model)

    headers = {"Accept": "application/json"}
    for mdl in models_to_try:
        options_url = "https://www.fueleconomy.gov/ws/rest/vehicle/menu/options"
        params = {"year": int(year), "make": make, "model": mdl}
        try:
            res = requests.get(options_url, params=params, headers=headers, timeout=10)
            if res.status_code == 200:
                menu_items = res.json().get("menuItem")
                if menu_items:
                    veh_id = menu_items[0]["value"] if isinstance(menu_items, list) else menu_items["value"]
                    veh_res = requests.get(f"https://www.fueleconomy.gov/ws/rest/vehicle/{veh_id}", headers=headers, timeout=10)
                    if veh_res.status_code == 200:
                        v_data = veh_res.json()
                        return float(v_data.get("comb08", 0)), float(v_data.get("fuelCost08", 0))
        except Exception:
            pass
    return None, None

def parse_csv_mpg_fallback(mpg_series):
    """Parses a 'city-hwy' MPG range (e.g. '21-30') from the CSV via 55/45 EPA formula."""
    valid_mpgs = []
    for val in mpg_series.dropna().astype(str):
        if "-" in val:
            parts = val.split("-")
            try:
                city, hwy = float(parts[0]), float(parts[1])
                if city > 0 and hwy > 0:
                    # Standard EPA Combined Formula: 55% City, 45% Highway
                    valid_mpgs.append(0.55 * city + 0.45 * hwy)
            except ValueError:
                pass
    return round(float(np.median(valid_mpgs)), 1) if valid_mpgs else None

# ---------------------------------------------------------
# MAIN DATA LOADER FUNCTION
# ---------------------------------------------------------
def build_30_car_catalog_fixed(csv_path="cars.csv", cache_path="cars_30_master_fixed.csv", force_refresh=False):
    """
    Loads the master 30-car catalog.
    Loads from cache immediately unless force_refresh is True or cache does not exist.
    """
    if os.path.exists(cache_path) and not force_refresh:
        print(f"[DataLoader] Loading cached dataset from '{cache_path}'...")
        return pd.read_csv(cache_path)

    # Fallback to archive.zip if cars.csv is not explicitly unpacked
    if not os.path.exists(csv_path) and os.path.exists("archive.zip"):
        csv_path = "archive.zip"

    print(f"[DataLoader] Rebuilding dataset from source '{csv_path}' (requires live API calls)...")
    cols = ["year", "manufacturer", "model", "price", "mileage", "mpg", "driver_rating", "accidents_or_damage"]
    df_raw = pd.read_csv(csv_path, usecols=cols)

    df_raw["price"] = pd.to_numeric(df_raw["price"], errors="coerce")
    df_raw["mileage"] = pd.to_numeric(df_raw["mileage"], errors="coerce")
    df_raw["driver_rating"] = pd.to_numeric(df_raw["driver_rating"], errors="coerce")
    df_raw["accidents_or_damage"] = pd.to_numeric(df_raw["accidents_or_damage"], errors="coerce")
    df_raw = df_raw[(df_raw["price"] > 2000) & (df_raw["price"] < 200000)].dropna(subset=["price", "model"])

    records = []
    for idx, (yr, mk, disp_name, prefixes, nhtsa_mdl, fe_mdl) in enumerate(TARGET_30_CARS_NEW, 1):
        prefix_tuple = tuple(p.lower() for p in prefixes)
        mk_search = "Mercedes-Benz" if mk.lower() == "mercedes benz" else mk

        subset = df_raw[
            (df_raw["year"] == yr) &
            (df_raw["manufacturer"].str.lower() == mk_search.lower()) &
            (df_raw["model"].str.lower().str.startswith(prefix_tuple))
        ]

        matches = len(subset)
        med_price = float(subset["price"].median()) if matches > 0 else None
        med_miles = float(subset["mileage"].median()) if matches > 0 else None
        avg_rating = float(subset["driver_rating"].mean()) if matches > 0 else None
        accident_rate = float(subset["accidents_or_damage"].mean() * 100) if matches > 0 else None

        # API Queries
        recalls, complaints = get_nhtsa_data(yr, mk_search, nhtsa_mdl, fallback_model=disp_name)
        mpg, fuel_cost = get_fueleconomy_data(yr, mk_search, fe_mdl, fallback_model=disp_name)

        # API Fallback
        if (not mpg or mpg == 0) and matches > 0:
            mpg = parse_csv_mpg_fallback(subset["mpg"])
        if (not fuel_cost or fuel_cost == 0) and mpg:
            # Estimate annual fuel cost based on 15,000 annual miles at $3.50 per gallon
            fuel_cost = round((15000.0 / mpg) * 3.50, 0)

        # Five-Year cost of ownership estimation
        five_yr_cost = (med_price + 5 * fuel_cost) if (med_price and fuel_cost) else med_price

        records.append({
            "Year": yr,
            "Make": mk,
            "Model": disp_name,
            "Vehicle": f"{yr} {mk} {disp_name}",
            "CSV_Listings": matches,
            "Price": round(med_price, 0) if pd.notna(med_price) else None,
            "Median_Miles": round(med_miles, 0) if pd.notna(med_miles) else None,
            "MPG": mpg,
            "Annual_Fuel_Cost": fuel_cost,
            "Five_Year_Cost": round(five_yr_cost, 0) if pd.notna(five_yr_cost) else None,
            "Recalls": recalls,
            "Complaints": complaints,
            "Driver_Rating": round(avg_rating, 2) if pd.notna(avg_rating) else None,
            "Accident_Pct": round(accident_rate, 1) if pd.notna(accident_rate) else None
        })
        time.sleep(0.12)

    df_30 = pd.DataFrame(records)
    df_30.to_csv(cache_path, index=False)
    print(f"[DataLoader] Successfully saved rebuilt 30-car dataset to '{cache_path}'")
    return df_30

if __name__ == "__main__":
    # Test block to verify loader works
    df = build_30_car_catalog_fixed(force_refresh=False)
    print(df.head())
