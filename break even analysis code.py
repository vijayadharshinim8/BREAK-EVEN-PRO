# =====================================================================
# BREAK EVEN PRO
# A Python-Based Business Break-Even and Financial Decision Support System
# Uses: Tkinter, NumPy, Pandas, Matplotlib (no classes, no database)
#
# Install once (if needed):  pip install numpy pandas matplotlib
# Run:                        python break_even_pro.py
# =====================================================================

import tkinter as tk
from tkinter import messagebox

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ---------------------------------------------------------------------
# STEP 1: Calculation function
# Takes the 4 numbers and returns all results in a dictionary.
# ---------------------------------------------------------------------
def calculate_results(fixed_cost, price, variable_cost, quantity):
    contribution = price - variable_cost
    break_even_units = fixed_cost / contribution
    break_even_sales = break_even_units * price
    revenue = price * quantity
    total_cost = fixed_cost + variable_cost * quantity
    profit = revenue - total_cost

    # np.isclose avoids tiny decimal errors when checking for zero
    if np.isclose(profit, 0):
        status = "BREAK-EVEN"
    elif profit > 0:
        status = "PROFITABLE"
    else:
        status = "LOSS"

    results = {
        "contribution": contribution,
        "break_even_units": break_even_units,
        "break_even_sales": break_even_sales,
        "revenue": revenue,
        "total_cost": total_cost,
        "profit": profit,
        "status": status,
    }
    return results


# ---------------------------------------------------------------------
# STEP 2: Build the detailed financial report using a Pandas DataFrame
# ---------------------------------------------------------------------
def build_report(fixed_cost, price, variable_cost, quantity, r):
    items = [
        "Fixed Cost",
        "Selling Price per Unit",
        "Variable Cost per Unit",
        "Expected Sales Quantity",
        "Contribution per Unit",
        "Break-Even Units",
        "Break-Even Units (rounded up)",
        "Break-Even Sales",
        "Total Revenue",
        "Total Variable Cost",
        "Total Cost",
        "Profit / (Loss)",
        "Status",
    ]

    values = [
        f"{fixed_cost:,.2f}",
        f"{price:,.2f}",
        f"{variable_cost:,.2f}",
        f"{quantity:,.0f}",
        f"{r['contribution']:,.2f}",
        f"{r['break_even_units']:,.2f}",
        f"{np.ceil(r['break_even_units']):,.0f}",
        f"{r['break_even_sales']:,.2f}",
        f"{r['revenue']:,.2f}",
        f"{variable_cost * quantity:,.2f}",
        f"{r['total_cost']:,.2f}",
        f"{r['profit']:,.2f}",
        r["status"],
    ]

    df = pd.DataFrame({"Particulars": items, "Amount / Value": values})
    return df


# ---------------------------------------------------------------------
# STEP 3: Create the break-even graph with Matplotlib
# ---------------------------------------------------------------------
def make_graph(business_name, fixed_cost, price, variable_cost, quantity, r):
    # Graph should go beyond both the break-even point and expected sales
    max_units = max(quantity, r["break_even_units"]) * 1.5
    units = np.linspace(0, max_units, 100)

    revenue_line = price * units
    cost_line = fixed_cost + variable_cost * units

    fig = Figure(figsize=(10, 6), dpi=100)
    ax = fig.add_subplot(111)

    ax.plot(units, revenue_line, label="Revenue", color="green", linewidth=2.5)
    ax.plot(units, cost_line, label="Total Cost", color="red", linewidth=2.5)
    ax.axhline(fixed_cost, color="gray", linestyle=":", label="Fixed Cost")

    # Mark the break-even point
    ax.scatter(r["break_even_units"], r["break_even_sales"],
               color="blue", s=100, zorder=5, label="Break-Even Point")
    ax.annotate(
        f"BEP\n{r['break_even_units']:,.0f} units\n{r['break_even_sales']:,.0f}",
        xy=(r["break_even_units"], r["break_even_sales"]),
        xytext=(15, -60), textcoords="offset points",
        arrowprops=dict(arrowstyle="->"),
    )

    # Mark the expected sales quantity
    ax.axvline(quantity, color="orange", linestyle="--",
               label=f"Expected Sales ({quantity:,.0f} units)")

    ax.set_title(f"Break-Even Graph - {business_name}", fontsize=14, fontweight="bold")
    ax.set_xlabel("Units Sold")
    ax.set_ylabel("Amount (Rs.)")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left")
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------
# STEP 4: Show everything in ONE scrollable report window
# ---------------------------------------------------------------------
def show_report_window(business_name, fixed_cost, price, variable_cost, quantity, r):
    window = tk.Toplevel(root)
    window.title("Break Even Pro - Report")
    window.geometry("1000x750")

    # --- Scrollable area: Canvas + Scrollbar + Frame inside the Canvas ---
    canvas = tk.Canvas(window, highlightthickness=0)
    scrollbar = tk.Scrollbar(window, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    content = tk.Frame(canvas, padx=30, pady=20)
    content_id = canvas.create_window((0, 0), window=content, anchor="nw")

    def update_scroll_region(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def match_width(event):
        canvas.itemconfig(content_id, width=event.width)

    content.bind("<Configure>", update_scroll_region)
    canvas.bind("<Configure>", match_width)

    # Mouse wheel scrolling
    def on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvas.bind_all("<MouseWheel>", on_mousewheel)

    def close_report():
        canvas.unbind_all("<MouseWheel>")
        window.destroy()

    window.protocol("WM_DELETE_WINDOW", close_report)

    # --- Section 1: Title ---
    tk.Label(content, text="BREAK EVEN PRO", font=("Arial", 22, "bold"),
             fg="#1F3A5F").pack(pady=(0, 5))
    tk.Label(content, text=f"Financial Report for: {business_name}",
             font=("Arial", 14)).pack(pady=(0, 20))

    # --- Section 2: Financial summary ---
    tk.Label(content, text="1. FINANCIAL SUMMARY", font=("Arial", 14, "bold"),
             anchor="w").pack(fill="x")

    if r["status"] == "PROFITABLE":
        colour = "green"
    elif r["status"] == "LOSS":
        colour = "red"
    else:
        colour = "orange"

    summary_text = (
        f"Contribution per Unit : Rs. {r['contribution']:,.2f}\n"
        f"Break-Even Units      : {r['break_even_units']:,.2f} units\n"
        f"Break-Even Sales      : Rs. {r['break_even_sales']:,.2f}\n"
        f"Revenue               : Rs. {r['revenue']:,.2f}\n"
        f"Total Cost            : Rs. {r['total_cost']:,.2f}\n"
        f"Profit / (Loss)       : Rs. {r['profit']:,.2f}"
    )
    tk.Label(content, text=summary_text, font=("Courier New", 12),
             justify="left", anchor="w").pack(fill="x", pady=(8, 8))
    tk.Label(content, text=f"STATUS: {r['status']}", font=("Arial", 16, "bold"),
             fg=colour).pack(anchor="w", pady=(0, 25))

    # --- Section 3: Pandas report ---
    tk.Label(content, text="2. DETAILED FINANCIAL REPORT (Pandas)",
             font=("Arial", 14, "bold"), anchor="w").pack(fill="x")
    df = build_report(fixed_cost, price, variable_cost, quantity, r)
    tk.Label(content, text=df.to_string(index=False), font=("Courier New", 11),
             justify="left", anchor="w", bg="#F4F6F8", padx=15,
             pady=15).pack(fill="x", pady=(8, 25))

    # --- Section 4: Graph ---
    tk.Label(content, text="3. BREAK-EVEN GRAPH", font=("Arial", 14, "bold"),
             anchor="w").pack(fill="x")
    fig = make_graph(business_name, fixed_cost, price, variable_cost, quantity, r)
    graph_canvas = FigureCanvasTkAgg(fig, master=content)
    graph_canvas.draw()
    graph_canvas.get_tk_widget().pack(fill="x", pady=(8, 20))


# ---------------------------------------------------------------------
# STEP 5: Read inputs, validate them, then show the report
# ---------------------------------------------------------------------
def on_calculate():
    business_name = name_entry.get().strip()

    if business_name == "":
        messagebox.showerror("Input Error", "Please enter the Business Name.")
        return

    # Convert text to numbers; show a friendly message if conversion fails
    try:
        fixed_cost = float(fixed_entry.get())
        price = float(price_entry.get())
        variable_cost = float(variable_entry.get())
        quantity = float(quantity_entry.get())
    except ValueError:
        messagebox.showerror("Input Error",
                             "Please enter valid numbers in all numeric fields.")
        return

    # Logical checks
    if fixed_cost < 0 or variable_cost < 0 or quantity < 0:
        messagebox.showerror("Input Error",
                             "Fixed Cost, Variable Cost and Quantity cannot be negative.")
        return
    if price <= 0:
        messagebox.showerror("Input Error", "Selling Price must be greater than zero.")
        return
    if price <= variable_cost:
        messagebox.showerror(
            "Input Error",
            "Selling Price must be greater than Variable Cost per Unit.\n"
            "Otherwise the business can never break even.")
        return
    if fixed_cost == 0:
        messagebox.showerror("Input Error",
                             "Fixed Cost must be greater than zero to find a break-even point.")
        return

    results = calculate_results(fixed_cost, price, variable_cost, quantity)
    show_report_window(business_name, fixed_cost, price, variable_cost, quantity, results)


def clear_fields():
    for entry in (name_entry, fixed_entry, price_entry, variable_entry, quantity_entry):
        entry.delete(0, tk.END)
    name_entry.focus()


# ---------------------------------------------------------------------
# STEP 6: Main input window
# ---------------------------------------------------------------------
root = tk.Tk()
root.title("BREAK EVEN PRO")
root.geometry("520x470")
root.resizable(False, False)

tk.Label(root, text="BREAK EVEN PRO", font=("Arial", 22, "bold"),
         fg="#1F3A5F").pack(pady=(20, 2))
tk.Label(root, text="Business Break-Even & Financial Decision Support System",
         font=("Arial", 10)).pack(pady=(0, 15))

form = tk.Frame(root)
form.pack(padx=30, pady=5)

labels = [
    "Business Name:",
    "Fixed Cost (Rs.):",
    "Selling Price per Unit (Rs.):",
    "Variable Cost per Unit (Rs.):",
    "Expected Sales Quantity (units):",
]
entries = []
for row_number in range(len(labels)):
    tk.Label(form, text=labels[row_number], font=("Arial", 11),
             anchor="w").grid(row=row_number, column=0, sticky="w", pady=8)
    entry = tk.Entry(form, font=("Arial", 11), width=22)
    entry.grid(row=row_number, column=1, padx=(15, 0), pady=8)
    entries.append(entry)

name_entry, fixed_entry, price_entry, variable_entry, quantity_entry = entries

button_frame = tk.Frame(root)
button_frame.pack(pady=20)
tk.Button(button_frame, text="Generate Report", font=("Arial", 12, "bold"),
          bg="#1F3A5F", fg="white", padx=15, pady=6,
          command=on_calculate).grid(row=0, column=0, padx=8)
tk.Button(button_frame, text="Clear", font=("Arial", 12),
          padx=15, pady=6, command=clear_fields).grid(row=0, column=1, padx=8)

name_entry.focus()
root.mainloop()
