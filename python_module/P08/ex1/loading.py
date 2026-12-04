#!/usr/bin/env python3

import sys
import importlib.util
import importlib.metadata

try:
    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
except ImportError:
    pass


def check_dependencies() -> None:
    missing_dep = False
    deps: dict[str, str] = {
        "pandas": "Data manipulation",
        "numpy": "Numerical computation",
        "matplotlib": "Visualization"
    }
    print("\nLOADING STATUS: Loading programs...\n")
    print("Checking dependencies:")
    for mod_name, usage in deps.items():
        # Return None if module not present
        spec = importlib.util.find_spec(mod_name)
        if spec is None:
            print(f"[ERROR] {mod_name} not installed - {usage} missing")
            missing_dep = True
        else:
            version = importlib.metadata.version(mod_name)
            distribution = importlib.metadata.distribution(mod_name)
            installer = distribution.read_text('INSTALLER')
            # read_text can return None
            pkg_mng = f"via {installer.strip()} " if installer else ""
            print(f"[OK] {mod_name} ({version}) {pkg_mng}- {usage} ready")
    print()

    if missing_dep:
        print("Error: Some dependencies are missing !\n"
              "Install them with:\n"
              "  - pip install -r requirements.txt\n"
              "  - poetry install",
              file=sys.stderr
              )
        sys.exit(1)


def generate_data() -> dict[str, "np.typing.NDArray"]:
    print("Analyzing Matrix data...")
    rng = np.random.default_rng()
    # Number of items to generate
    size = 1000
    # Generate random categories column
    categories_type = ("Books", "Games", "Sport", "Smartphones", "Laptop")
    categories = rng.choice(categories_type, size)
    # Generate random cost column
    costs = rng.integers(1, 1500, size)
    # Generate random delivery type column
    delivery_type = ["Standard", "Express", "Pickup"]
    deliveries = rng.choice(delivery_type, size)

    return {
        "categories": categories,
        "costs": costs,
        "deliveries": deliveries
        }


# forward reference - to protect from NameError if pd or np are not installed
def manipulate_data(
        columns: dict[str, "np.typing.NDArray"]
        ) -> dict[str, "pd.DataFrame | pd.Series[int]"]:
    print("Processing 1000 data points...")
    # Consolidate data
    dataset = pd.DataFrame(columns)
    # Aggregate by categories
    agg_by_cat = dataset.groupby("categories")["costs"].agg("sum")
    agg_by_cat.sort_values(inplace=True)
    count_by_del_type = dataset.value_counts("deliveries")
    return {
        "agg_by_cat": agg_by_cat,
        "count_by_del_type": count_by_del_type
    }


def visualize_data(
        enriched_data: dict[str, "pd.DataFrame | pd.Series[int]"]
        ) -> None:
    print("Generating visualization...\n")
    fig = plt.figure()
    # bar
    ax1 = plt.subplot(2, 1, 1)
    ax1.set_title("Sales by Category")
    sales_by_cat = enriched_data["agg_by_cat"]
    sales_index = sales_by_cat.index.to_list()
    ax1.bar(sales_index, sales_by_cat)
    ax1.set_xlabel("Categories")
    ax1.set_ylabel("Sales ($)")
    fig.add_axes(ax1)

    # camembert
    camembert = enriched_data["count_by_del_type"]
    cam_index = camembert.index.to_list()
    ax2 = plt.subplot(2, 1, 2)
    ax2.set_title("Orders by Delivery Type")
    ax2.pie(camembert, labels=cam_index, autopct="%1.2f%%")
    fig.add_axes(ax2)

    filename = "matrix_analysis.png"
    fig.tight_layout()
    try:
        fig.savefig(filename)
    except OSError:
        print(f"Error: cannot write {filename}", file=sys.stderr)
        sys.exit(1)
    finally:
        plt.close(fig)
    print("Analysis complete!")
    print(f"Results saved to: {filename}")


def main() -> None:
    check_dependencies()
    columns = generate_data()
    enriched_data = manipulate_data(columns)
    visualize_data(enriched_data)


if __name__ == "__main__":
    main()
