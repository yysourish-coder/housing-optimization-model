import pandas as pd
import tkinter as tk
from tkinter import ttk

# === SCORING FUNCTIONS ===

def car_score(tc, cc, lam):
    return 100 - 100 * (lam * (tc / 30) + (cc / 22000) * (1 - lam))

def bike_score(tb, ca, lam):
    return 100 - 100 * (lam * (tb / 30) + ((ca + 500) / 22000) * (1 - lam))

def transit_score(tw, ca, lam):
    return 100 - 100 * (lam * (tw / 30) + (ca / 22000) * (1 - lam))


# === LOAD SPREADSHEET ===
FILE_PATH = "Apartment.xlsx"
df = pd.read_excel(FILE_PATH, header=None)

ca = pd.to_numeric(df.iloc[6, 37:], errors="coerce")
tw = pd.to_numeric(df.iloc[38, 37:], errors="coerce")
tb = pd.to_numeric(df.iloc[39, 37:], errors="coerce")
tc = pd.to_numeric(df.iloc[40, 37:], errors="coerce")
cc = pd.to_numeric(df.iloc[24, 37:], errors="coerce")

apt_names = df.iloc[0, 37:]


# === TKINTER GUI ===

root = tk.Tk()
root.title("Apartment Selector Tool")
root.geometry("1500x900")

# Modern slider style (ONLY affects slider)
style = ttk.Style()
style.theme_use(style.theme_use())  # keep default theme

style.configure(
    "Modern.Horizontal.TScale",
    troughcolor="#d0d0d0",
    background="#f0f0f0",
    sliderthickness=20,
    sliderlength=30
)

# === TWO COLUMN LAYOUT ===
left_col = tk.Frame(root)
left_col.pack(side="left", fill="y", padx=20, pady=20)

right_col = tk.Frame(root)
right_col.pack(side="right", fill="both", expand=True, padx=20, pady=20)


# === LEFT COLUMN CONTENT ===

title = ttk.Label(left_col, text="Apartment Selector", font=("Arial", 20))
title.pack(pady=10)

slider_label = ttk.Label(left_col, text="Money vs Time Preference")
slider_label.pack()

# Slider
slider = ttk.Scale(left_col, from_=0, to=1, orient="horizontal", length=350, style="Modern.Horizontal.TScale")
slider.set(0.5)
slider.pack(pady=5)

# Properly spaced tick labels
tick_frame = tk.Frame(left_col)
tick_frame.pack(fill="x")

for t in ["0", "0.25", "0.5", "0.75", "1"]:
    ttk.Label(tick_frame, text=t).pack(side="left", expand=True)

# Scrollable checkbox list
list_label = ttk.Label(left_col, text="Select the apartments you want to compare:")
list_label.pack(pady=10)

check_frame_container = tk.Frame(left_col)
check_frame_container.pack()

canvas = tk.Canvas(check_frame_container, width=350, height=400)
scrollbar = ttk.Scrollbar(check_frame_container, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas)

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Create checkboxes
checkbox_vars = []
for name in apt_names:
    var = tk.BooleanVar()
    checkbox_vars.append(var)
    cb = ttk.Checkbutton(scrollable_frame, text=name, variable=var)
    cb.pack(anchor="w")

# Select All button
def select_all():
    for var in checkbox_vars:
        var.set(True)
    update_results()

select_all_btn = ttk.Button(left_col, text="Select All Apartments", command=select_all)
select_all_btn.pack(pady=10)


# === RIGHT COLUMN CONTENT ===

# Score key legend
key_label = ttk.Label(
    right_col,
    text="Score Key:\n🟢 80–100 = Excellent\n🟡 60–79 = Good\n🔴 0–59 = Poor",
    font=("Arial", 12),
    justify="left"
)
key_label.pack(pady=5)

output = tk.Text(right_col, height=40, width=90, font=("Courier", 10))
output.pack(fill="both", expand=True)

# Color tags
output.tag_config("green", foreground="#2ecc71")
output.tag_config("yellow", foreground="#f1c40f")
output.tag_config("red", foreground="#e74c3c")


# === UPDATE FUNCTION ===

def color_for_score(score):
    if score >= 80:
        return "green"
    elif score >= 60:
        return "yellow"
    else:
        return "red"

def update_results(val=None):
    lam = float(slider.get())

    selected_indices = [i for i, v in enumerate(checkbox_vars) if v.get()]

    if not selected_indices:
        output.delete("1.0", tk.END)
        output.insert(tk.END, "Please select at least one apartment.")
        return

    selected_names = apt_names.iloc[selected_indices]
    selected_ca = ca.iloc[selected_indices]
    selected_tw = tw.iloc[selected_indices]
    selected_tb = tb.iloc[selected_indices]
    selected_tc = tc.iloc[selected_indices]
    selected_cc = cc.iloc[selected_indices]

    # Compute scores
    car_scores = car_score(selected_tc, selected_cc, lam)
    bike_scores = bike_score(selected_tb, selected_ca, lam)
    transit_scores = transit_score(selected_tw, selected_ca, lam)

    # Build long-form table
    long_scores = []
    for apt, c, b, t in zip(selected_names, car_scores, bike_scores, transit_scores):
        long_scores.append((apt, "Car", c))
        long_scores.append((apt, "Bike", b))
        long_scores.append((apt, "Transit", t))

    long_df = pd.DataFrame(long_scores, columns=["Apartment", "Mode", "Score"])

    # Top 10 overall
    top10 = long_df.sort_values("Score", ascending=False).head(10)

    # Top 6 per mode
    top6_car = long_df[long_df["Mode"] == "Car"].sort_values("Score", ascending=False).head(6)
    top6_bike = long_df[long_df["Mode"] == "Bike"].sort_values("Score", ascending=False).head(6)
    top6_transit = long_df[long_df["Mode"] == "Transit"].sort_values("Score", ascending=False).head(6)

    output.delete("1.0", tk.END)

    # === TOP 10 OVERALL ===
    output.insert(tk.END, "=== TOP 10 SCORES OVERALL ===\n")
    for _, row in top10.iterrows():
        line = f"{row['Apartment']} | {row['Mode']} | {row['Score']:.2f}\n"
        tag = color_for_score(row["Score"])
        output.insert(tk.END, line, tag)

    # === TOP 6 CAR ===
    output.insert(tk.END, "\n=== TOP 6 CAR SCORES ===\n")
    for _, row in top6_car.iterrows():
        line = f"{row['Apartment']} | {row['Score']:.2f}\n"
        tag = color_for_score(row["Score"])
        output.insert(tk.END, line, tag)

    # === TOP 6 BIKE ===
    output.insert(tk.END, "\n=== TOP 6 BIKE SCORES ===\n")
    for _, row in top6_bike.iterrows():
        line = f"{row['Apartment']} | {row['Score']:.2f}\n"
        tag = color_for_score(row["Score"])
        output.insert(tk.END, line, tag)

    # === TOP 6 TRANSIT ===
    output.insert(tk.END, "\n=== TOP 6 TRANSIT SCORES ===\n")
    for _, row in top6_transit.iterrows():
        line = f"{row['Apartment']} | {row['Score']:.2f}\n"
        tag = color_for_score(row["Score"])
        output.insert(tk.END, line, tag)


# Connect slider
slider.config(command=update_results)

root.mainloop()
