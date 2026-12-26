"""Load the Olist CSV files into SQLite, run every query in sql/, and build the Excel dashboard.

Usage: python run_analysis.py
"""
import sqlite3
import urllib.request
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent
DATA = BASE / "data"
OUTPUTS = BASE / "outputs"
SOURCE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"

# table name in the database -> file name published by Olist
TABLES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "product_category_name_translation": "product_category_name_translation.csv",
}


def load_database():
    """Download any missing CSV file and load all of them into data/olist.db."""
    DATA.mkdir(exist_ok=True)
    connection = sqlite3.connect(DATA / "olist.db")
    for table, file_name in TABLES.items():
        path = DATA / file_name
        if not path.exists():
            print("Downloading", file_name)
            urllib.request.urlretrieve(SOURCE + file_name, path)
        pd.read_csv(path).to_sql(table, connection, index=False, if_exists="replace")
    for table in ("orders", "order_items", "order_payments", "order_reviews"):
        connection.execute(f"CREATE INDEX idx_{table} ON {table}(order_id)")
    return connection


def run_queries(connection):
    """Run each .sql file and save its result as a CSV with the same name."""
    OUTPUTS.mkdir(exist_ok=True)
    results = {}
    for path in sorted((BASE / "sql").glob("*.sql")):
        result = pd.read_sql(path.read_text(encoding="utf-8"), connection)
        result.to_csv(OUTPUTS / f"{path.stem}.csv", index=False)
        results[path.stem] = result
        print(f"{path.stem}: {len(result)} rows")
    return results


def build_dashboard(results):
    """Write one sheet per query, plus a Dashboard sheet whose cells and charts read from them."""
    path = OUTPUTS / "Olist_Sales_Dashboard.xlsx"
    with pd.ExcelWriter(path, engine="xlsxwriter") as writer:
        book = writer.book
        dash = book.add_worksheet("Dashboard")
        head = book.add_format({"bold": True, "font_color": "white", "bg_color": "#1F3A5F"})
        for name, frame in results.items():
            frame.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            for col, title in enumerate(frame.columns):
                sheet.write(0, col, title, head)
                width = max(len(str(title)), frame[title].astype(str).str.len().max())
                sheet.set_column(col, col, width + 3)
            sheet.freeze_panes(1, 0)

        dash.hide_gridlines(2)
        dash.set_column("A:A", 2)
        dash.set_column("B:M", 13)
        dash.set_landscape()
        dash.fit_to_pages(1, 1)
        title = book.add_format({"bold": True, "font_size": 18, "font_color": "#1F3A5F"})
        note = book.add_format({"font_color": "#666666"})
        dash.write("B1", "Olist e-commerce sales dashboard", title)
        dash.write("B2", "Delivered orders. Revenue is item price in Brazilian reais (BRL), without freight. The first "
                         "three cards and the monthly chart start in Jan 2017; the rest include 267 orders from 2016.", note)

        monthly = results["02_monthly_sales"]
        last = len(monthly) + 1
        rev = f"'02_monthly_sales'!C2:C{last}"
        orders = f"'02_monthly_sales'!B2:B{last}"
        # Each card is a live formula. The last value is what viewers that don't recalculate will show.
        total_revenue, total_orders = monthly["revenue"].sum(), monthly["orders"].sum()
        repeat_pct = results["04_repeat_customers"].loc[1, "customer_share_pct"]
        cards = [
            ("Revenue (BRL)", f"=SUM({rev})", "#,##0", total_revenue),
            ("Orders", f"=SUM({orders})", "#,##0", total_orders),
            ("Average order value", f"=SUM({rev})/SUM({orders})", "0.00", total_revenue / total_orders),
            ("Repeat customers, all dates", "='04_repeat_customers'!C3/100", "0.0%", repeat_pct / 100),
        ]
        label = book.add_format({"font_color": "#666666", "bg_color": "#EEF2F7", "align": "center"})
        for i, (text, formula, number_format, result) in enumerate(cards):
            value = book.add_format({"bold": True, "font_size": 16, "bg_color": "#EEF2F7",
                                     "align": "center", "num_format": number_format})
            col = 1 + i * 3
            dash.merge_range(3, col, 3, col + 1, text, label)
            dash.merge_range(4, col, 4, col + 1, "", value)
            dash.write_formula(4, col, formula, value, result)

        def chart(kind, sheet, rows, cat_col, val_col, text, cell, number_format, reverse=False):
            c = book.add_chart({"type": kind})
            c.add_series({
                "categories": [sheet, 1, cat_col, rows, cat_col],
                "values": [sheet, 1, val_col, rows, val_col],
                "fill": {"color": "#2F6DB5"}, "line": {"color": "#2F6DB5", "width": 2.25}, "gap": 60,
                "data_labels": {"value": kind != "line", "num_format": number_format},
            })
            c.set_title({"name": text, "name_font": {"size": 12}})
            c.set_legend({"none": True})
            category_axis = {"reverse": reverse}
            value_axis = {"num_format": number_format, "major_gridlines": {"visible": kind == "line", "line": {"color": "#D9D9D9"}},
                          "visible": kind == "line", "min": 0}
            # In a bar chart the categories sit on the vertical axis.
            c.set_x_axis(value_axis if kind == "bar" else category_axis)
            c.set_y_axis(category_axis if kind == "bar" else value_axis)
            c.set_size({"width": 575, "height": 300})
            dash.insert_chart(cell, c)

        chart("line", "02_monthly_sales", last - 1, 0, 2, "Monthly revenue (BRL)", "B7", "#,##0")
        chart("bar", "03_top_categories", 10, 1, 3, "Top 10 categories by revenue (BRL)", "H7", "#,##0", True)
        chart("column", "05_delivery_vs_reviews", 4, 0, 2, "Average review score by delivery (1 to 5)", "B23", "0.00")
        chart("bar", "06_states", 10, 0, 2, "Top 10 states by revenue (BRL)", "H23", "#,##0", True)
        dash.activate()
    print("Dashboard saved to", path)


if __name__ == "__main__":
    build_dashboard(run_queries(load_database()))
