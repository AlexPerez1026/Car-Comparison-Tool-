import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def _prepare_plot_df(df):
    """Normalize column names and add clean vehicle labels for plotting."""
    plot_df = df.copy()

    # Support both raw/notebook names ('Price', 'MPG') and cached CSV names
    if "Price" not in plot_df.columns and "Market_Price" in plot_df.columns:
        plot_df["Price"] = plot_df["Market_Price"]
    if "MPG" not in plot_df.columns and "Combined_MPG" in plot_df.columns:
        plot_df["MPG"] = plot_df["Combined_MPG"]

    if "Vehicle_Label" not in plot_df.columns and {"Year", "Make", "Model"}.issubset(plot_df.columns):
        plot_df["Vehicle_Label"] = (
            plot_df["Year"].astype(str)
            + " "
            + plot_df["Make"].astype(str)
            + " "
            + plot_df["Model"].astype(str)
        )

    return plot_df


def plot_scores_ranking(df_scored, output_file="vehicle_scores_ranking.png"):
    """Figure 1: Horizontal bar chart of 0-100 vehicle scores grouped by Category."""
    df = _prepare_plot_df(df_scored)
    df_sorted = df.sort_values(
        by=["Category", "Category Score"], ascending=[True, True]
    )

    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(12, 8))
    sns.barplot(
        data=df_sorted,
        x="Category Score",
        y="Vehicle_Label",
        hue="Category",
        dodge=False,
    )
    plt.title(
        "Overall Vehicle Scores by Category (0-100 Scale)",
        fontsize=14,
        fontweight="bold",
    )
    plt.xlabel("Category Score", fontsize=12)
    plt.ylabel("Vehicle", fontsize=12)
    plt.legend(title="Category", loc="lower right")
    plt.tight_layout()
    plt.savefig(output_file, dpi=200, bbox_inches="tight")
    plt.close()


def plot_price_vs_mpg(df_scored, output_file="price_vs_mpg_scatter.png"):
    """Figure 2: Price vs. MPG scatter plot with Top SUV, Top Truck, and Top Sedan labeled."""
    df = _prepare_plot_df(df_scored)

    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=df,
        x="Price",
        y="MPG",
        hue="Category",
        style="Category",
        s=120,
        palette="deep",
    )

    # Label the highest-scoring vehicle in each category clearly
    label_map = {
        "SUV": ("Top SUV", (8, 6)),
        "Truck": ("Top Truck", (8, -10)),
        "Sedan": ("Top Sedan", (8, 6)),
    }
    for category, (prefix, offset) in label_map.items():
        cat_rows = df[df["Category"] == category].sort_values(
            by="Category Score", ascending=False
        )
        if not cat_rows.empty:
            top_car = cat_rows.iloc[0]
            plt.annotate(
                f"{prefix}: {top_car['Model']}",
                xy=(top_car["Price"], top_car["MPG"]),
                xytext=offset,
                textcoords="offset points",
                fontsize=9.5,
                fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.75),
            )

    plt.title(
        "Price vs. Fuel Economy (MPG) by Vehicle Category",
        fontsize=14,
        fontweight="bold",
    )
    plt.xlabel("Price ($)", fontsize=12)
    plt.ylabel("Combined MPG", fontsize=12)
    plt.tight_layout()
    plt.savefig(output_file, dpi=200, bbox_inches="tight")
    plt.close()


def plot_category_summary_table(df_scored, output_file="category_rankings_table.png"):
    """Figure 3: Clean table organized by Category (Truck, SUV, Sedan) and ranked by score."""
    df = _prepare_plot_df(df_scored)
    rows = []

    for category in ["Truck", "SUV", "Sedan"]:
        cat_df = df[df["Category"] == category].sort_values(
            by="Category Score", ascending=False
        )
        for rank, (_, r) in enumerate(cat_df.iterrows(), start=1):
            recalls_val = int(r["Recalls"]) if "Recalls" in r and pd.notna(r["Recalls"]) else 0
            rows.append([
                category,
                f"#{rank}",
                str(r["Vehicle_Label"]),
                f"${float(r['Price']):,.0f}",
                f"{float(r['MPG']):.1f}",
                str(recalls_val),
                f"{float(r['Category Score']):.1f}",
            ])

    columns = ["Category", "Rank", "Vehicle", "Price", "MPG", "Recalls", "Score"]
    fig, ax = plt.subplots(figsize=(11, 10.5))
    ax.axis("off")

    table = ax.table(
        cellText=rows,
        colLabels=columns,
        loc="center",
        cellLoc="center",
        colWidths=[0.12, 0.08, 0.34, 0.12, 0.10, 0.10, 0.14],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    table.scale(1, 1.35)

    # Style header and highlight #1 vehicle in each category
    for (row_idx, col_idx), cell in table.get_celld().items():
        cell.set_edgecolor("#CCCCCC")
        if row_idx == 0:
            cell.set_facecolor("#2B4C7E")
            cell.set_text_props(color="white", fontweight="bold")
        elif row_idx > 0 and rows[row_idx - 1][1] == "#1":
            cell.set_facecolor("#E8F4EA")
            cell.set_text_props(fontweight="bold")

    ax.set_title(
        "30-Car Rankings Organized by Category",
        fontsize=14,
        fontweight="bold",
        pad=16,
    )
    plt.tight_layout()
    plt.savefig(output_file, dpi=200, bbox_inches="tight")
    plt.close()


def generate_and_save_plots(df_scored):
    """Generate and save all three report figures cleanly."""
    plot_scores_ranking(df_scored, "vehicle_scores_ranking.png")
    plot_price_vs_mpg(df_scored, "price_vs_mpg_scatter.png")
    plot_category_summary_table(df_scored, "category_rankings_table.png")


if __name__ == "__main__":
    from scoring import score_30_cars

    df_raw = pd.read_csv("cars_30_master_fixed.csv")
    df_scored = score_30_cars(df_raw)
    generate_and_save_plots(df_scored)
    print("Saved all 3 figures: vehicle_scores_ranking.png, price_vs_mpg_scatter.png, category_rankings_table.png")