"""
Patient Health Analyzer
-----------------------
Categorizes patients as 'Healthy' or 'Critical' based on BMI,
blood pressure, and glucose level, then plots a summary bar chart.

Usage:
    python3 patient_health_analyzer.py
"""

import matplotlib.pyplot as plt


# ── Thresholds ──────────────────────────────────────────────────────────────

BMI_HEALTHY        = (18.5, 24.9)   # kg/m²
BP_SYSTOLIC_MAX    = 129            # mmHg  (below 130 = normal/elevated-border)
BP_DIASTOLIC_MAX   = 79             # mmHg
GLUCOSE_HEALTHY    = (70, 99)       # mg/dL  (fasting normal range)


def categorize_patient(bmi: float, bp_systolic: int, bp_diastolic: int,
                        glucose: float) -> str:
    """
    Return 'Healthy' if ALL metrics are within normal ranges, else 'Critical'.

    Parameters
    ----------
    bmi           : Body Mass Index (kg/m²)
    bp_systolic   : Systolic blood pressure (mmHg)
    bp_diastolic  : Diastolic blood pressure (mmHg)
    glucose       : Fasting blood glucose (mg/dL)
    """
    bmi_ok     = BMI_HEALTHY[0]     <= bmi      <= BMI_HEALTHY[1]
    bp_ok      = bp_systolic        <= BP_SYSTOLIC_MAX and bp_diastolic <= BP_DIASTOLIC_MAX
    glucose_ok = GLUCOSE_HEALTHY[0] <= glucose  <= GLUCOSE_HEALTHY[1]

    return "Healthy" if (bmi_ok and bp_ok and glucose_ok) else "Critical"


def analyze_patients(patients: list[dict]) -> list[dict]:
    """
    Add a 'category' key to each patient record and return the enriched list.

    Each dict must contain: name, bmi, bp_systolic, bp_diastolic, glucose.
    """
    for p in patients:
        p["category"] = categorize_patient(
            p["bmi"], p["bp_systolic"], p["bp_diastolic"], p["glucose"]
        )
    return patients


def plot_category_chart(patients: list[dict]) -> None:
    """Display a bar chart showing patient count by health category."""
    counts = {"Healthy": 0, "Critical": 0}
    for p in patients:
        counts[p["category"]] += 1

    categories = list(counts.keys())
    values     = list(counts.values())
    colors     = ["#40b97a", "#e05c5c"]   # green for Healthy, red for Critical

    fig, ax = plt.subplots(figsize=(6, 5))
    bars = ax.bar(categories, values, color=colors, width=0.5, edgecolor="white", linewidth=1.2)

    # Value labels on bars
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                str(val), ha="center", va="bottom", fontsize=13, fontweight="bold")

    ax.set_title("Patient Count by Health Category", fontsize=14, fontweight="bold", pad=14)
    ax.set_xlabel("Health Category", fontsize=11)
    ax.set_ylabel("Number of Patients", fontsize=11)
    ax.set_ylim(0, max(values) + 2)
    ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    plt.show()


def print_summary(patients: list[dict]) -> None:
    """Print a formatted table of all patient results."""
    header = f"{'Name':<20} {'BMI':>6} {'BP':>9} {'Glucose':>9}  Category"
    print("\n" + "─" * 60)
    print("  PATIENT HEALTH SUMMARY")
    print("─" * 60)
    print(f"  {header}")
    print("  " + "─" * 57)
    for p in patients:
        bp_str = f"{p['bp_systolic']}/{p['bp_diastolic']}"
        icon   = "✓" if p["category"] == "Healthy" else "✗"
        print(f"  {p['name']:<20} {p['bmi']:>6.1f} {bp_str:>9} {p['glucose']:>8.1f}  "
              f"{icon} {p['category']}")
    print("─" * 60)
    healthy  = sum(1 for p in patients if p["category"] == "Healthy")
    critical = len(patients) - healthy
    print(f"  Total: {len(patients)}  |  Healthy: {healthy}  |  Critical: {critical}")
    print("─" * 60 + "\n")


# ── Sample data ──────────────────────────────────────────────────────────────

SAMPLE_PATIENTS = [
    {"name": "Alice Carter",    "bmi": 22.1, "bp_systolic": 118, "bp_diastolic": 76, "glucose": 88},
    {"name": "Bob Nguyen",      "bmi": 29.8, "bp_systolic": 145, "bp_diastolic": 92, "glucose": 112},
    {"name": "Carol Smith",     "bmi": 18.9, "bp_systolic": 110, "bp_diastolic": 70, "glucose": 95},
    {"name": "David Patel",     "bmi": 33.5, "bp_systolic": 155, "bp_diastolic": 98, "glucose": 140},
    {"name": "Emma Wilson",     "bmi": 24.5, "bp_systolic": 122, "bp_diastolic": 81, "glucose": 97},
    {"name": "Frank Torres",    "bmi": 17.2, "bp_systolic": 108, "bp_diastolic": 68, "glucose": 65},
    {"name": "Grace Lee",       "bmi": 21.3, "bp_systolic": 115, "bp_diastolic": 74, "glucose": 90},
    {"name": "Henry Brown",     "bmi": 27.6, "bp_systolic": 135, "bp_diastolic": 88, "glucose": 105},
    {"name": "Isla Johnson",    "bmi": 23.0, "bp_systolic": 119, "bp_diastolic": 78, "glucose": 85},
    {"name": "James Kim",       "bmi": 38.2, "bp_systolic": 170, "bp_diastolic": 110, "glucose": 180},
]


def main() -> None:
    patients = analyze_patients(SAMPLE_PATIENTS)
    print_summary(patients)
    plot_category_chart(patients)


if __name__ == "__main__":
    main()
