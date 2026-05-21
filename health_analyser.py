"""
Health Analyser Application
-----------------------------
Collects patient data, analyses BMI / heart rate / blood pressure,
produces a health report, and saves it to a .txt file.

Usage:
    python3 health_analyser.py
"""

import os
import re
from dataclasses import dataclass
from datetime import datetime


# ═══════════════════════════════════════════════════════════════════════════════
#  DATA MODEL
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class PatientData:
    """Holds all raw inputs collected from the user."""
    name:     str
    age:      int
    gender:   str          # "Male" | "Female" | "Other"
    weight:   float        # kg
    height:   float        # cm
    heart_rate: int        # bpm
    bp_systolic:  int      # mmHg  (the "120" in 120/80)
    bp_diastolic: int      # mmHg  (the "80"  in 120/80)


# ═══════════════════════════════════════════════════════════════════════════════
#  INPUT HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def _ask(prompt: str, strip: bool = True) -> str:
    """Print a prompt and return the user's answer."""
    return input(f"  {prompt}: ").strip() if strip else input(f"  {prompt}: ")


def _ask_float(prompt: str, lo: float, hi: float) -> float:
    """Keep asking until the user enters a float in [lo, hi]."""
    while True:
        raw = _ask(prompt)
        try:
            value = float(raw)
            if lo <= value <= hi:
                return value
            print(f"    ✗  Please enter a value between {lo} and {hi}.")
        except ValueError:
            print("    ✗  That doesn't look like a number. Try again.")


def _ask_int(prompt: str, lo: int, hi: int) -> int:
    """Keep asking until the user enters an int in [lo, hi]."""
    while True:
        raw = _ask(prompt)
        try:
            value = int(raw)
            if lo <= value <= hi:
                return value
            print(f"    ✗  Please enter a whole number between {lo} and {hi}.")
        except ValueError:
            print("    ✗  That must be a whole number. Try again.")


def _ask_name() -> str:
    """Validate name: letters, spaces, hyphens, apostrophes only."""
    while True:
        name = _ask("Full name")
        if re.fullmatch(r"[A-Za-z][A-Za-z '\-]{0,48}", name):
            return name.title()
        print("    ✗  Name should contain letters only (2–49 chars).")


def _ask_gender() -> str:
    """Return one of Male / Female / Other."""
    options = {"1": "Male", "2": "Female", "3": "Other"}
    while True:
        raw = _ask("Gender  [1] Male  [2] Female  [3] Other")
        if raw in options:
            return options[raw]
        print("    ✗  Enter 1, 2, or 3.")


def _ask_blood_pressure() -> tuple[int, int]:
    """Parse 'systolic/diastolic' (e.g. '120/80') and validate ranges."""
    while True:
        raw = _ask("Blood pressure (e.g. 120/80)")
        match = re.fullmatch(r"(\d{2,3})\s*/\s*(\d{2,3})", raw)
        if match:
            sys_, dia = int(match.group(1)), int(match.group(2))
            if 50 <= sys_ <= 250 and 30 <= dia <= 150:
                return sys_, dia
            print("    ✗  Systolic 50–250, diastolic 30–150.")
        else:
            print("    ✗  Use the format  systolic/diastolic  e.g. 120/80.")


def collect_inputs() -> PatientData:
    """Interactively collect and validate all patient inputs."""
    print("\n" + "─" * 55)
    print("  HEALTH ANALYSER  —  Patient Information")
    print("─" * 55)

    name       = _ask_name()
    age        = _ask_int("Age (years)", 1, 120)
    gender     = _ask_gender()
    weight     = _ask_float("Weight (kg)", 1.0, 500.0)
    height     = _ask_float("Height (cm)", 50.0, 250.0)
    heart_rate = _ask_int("Resting heart rate (bpm)", 20, 300)
    sys_, dia  = _ask_blood_pressure()

    return PatientData(
        name=name, age=age, gender=gender,
        weight=weight, height=height,
        heart_rate=heart_rate,
        bp_systolic=sys_, bp_diastolic=dia,
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  ANALYSIS CLASSES
# ═══════════════════════════════════════════════════════════════════════════════

class BMIAnalyser:
    """Calculates Body Mass Index and categorises the result."""

    # (min_bmi, max_bmi, category, status_tag)
    _CATEGORIES = [
        (0,    18.5, "Underweight",        "⚠"),
        (18.5, 25.0, "Normal weight",      "✓"),
        (25.0, 30.0, "Overweight",         "⚠"),
        (30.0, 35.0, "Obese (Class I)",    "✗"),
        (35.0, 40.0, "Obese (Class II)",   "✗"),
        (40.0, 999,  "Obese (Class III)",  "✗"),
    ]

    def __init__(self, patient: PatientData) -> None:
        self.patient = patient
        height_m = patient.height / 100
        self.bmi = round(patient.weight / (height_m ** 2), 1)
        self.category, self.status = self._categorise()

    def _categorise(self) -> tuple[str, str]:
        for lo, hi, label, tag in self._CATEGORIES:
            if lo <= self.bmi < hi:
                return label, tag
        return "Unknown", "?"

    def tips(self) -> list[str]:
        tips = []
        if self.status == "⚠" and self.bmi < 18.5:
            tips += [
                "Increase caloric intake with nutrient-dense foods.",
                "Include protein-rich meals (eggs, legumes, dairy).",
                "Consult a dietitian for a personalised meal plan.",
            ]
        elif self.status == "✓":
            tips += [
                "Maintain your balanced diet and regular exercise.",
                "Continue aiming for 150 min of moderate activity per week.",
            ]
        else:
            tips += [
                "Reduce intake of processed foods and added sugars.",
                "Aim for at least 30 min of brisk walking daily.",
                "Track portion sizes and hydration.",
                "Seek advice from a healthcare provider.",
            ]
        return tips


class HeartRateAnalyser:
    """Evaluates resting heart rate by age group."""

    def __init__(self, patient: PatientData) -> None:
        self.patient = patient
        self.hr = patient.heart_rate
        self.category, self.status = self._categorise()

    def _categorise(self) -> tuple[str, str]:
        if self.hr < 40:
            return "Critically low",     "✗"
        if self.hr < 60:
            return "Bradycardia (low)",  "⚠"
        if self.hr <= 100:
            return "Normal",             "✓"
        if self.hr <= 120:
            return "Elevated",           "⚠"
        return     "Tachycardia (high)", "✗"

    def tips(self) -> list[str]:
        tips = []
        if self.hr < 60:
            tips += [
                "Low heart rate may be normal for athletes; confirm with a doctor.",
                "Avoid stimulants and ensure adequate sleep.",
            ]
        elif self.hr <= 100:
            tips += [
                "Maintain regular aerobic exercise to keep heart rate healthy.",
                "Stay well-hydrated throughout the day.",
            ]
        else:
            tips += [
                "Reduce caffeine, alcohol, and stress.",
                "Practice relaxation techniques (deep breathing, meditation).",
                "Consult a doctor if elevated rate persists.",
            ]
        return tips


class BloodPressureAnalyser:
    """Evaluates blood pressure using standard AHA guidelines."""

    # (max_systolic, max_diastolic, category, status_tag)
    _CATEGORIES = [
        (90,  60,  "Low (Hypotension)",        "⚠"),
        (120, 80,  "Normal",                   "✓"),
        (130, 80,  "Elevated",                 "⚠"),
        (140, 90,  "High Stage 1",             "⚠"),
        (180, 120, "High Stage 2",             "✗"),
        (999, 999, "Hypertensive Crisis",      "✗"),
    ]

    def __init__(self, patient: PatientData) -> None:
        self.patient = patient
        self.sys  = patient.bp_systolic
        self.dia  = patient.bp_diastolic
        self.category, self.status = self._categorise()

    def _categorise(self) -> tuple[str, str]:
        # Hypertensive crisis takes highest priority
        if self.sys > 180 or self.dia > 120:
            return "Hypertensive Crisis", "✗"
        if self.sys < 90 and self.dia < 60:
            return "Low (Hypotension)", "⚠"
        if self.sys < 120 and self.dia < 80:
            return "Normal", "✓"
        if self.sys < 130 and self.dia < 80:
            return "Elevated", "⚠"
        if self.sys < 140 or self.dia < 90:
            return "High Stage 1", "⚠"
        return "High Stage 2", "✗"

    def tips(self) -> list[str]:
        tips = []
        if "Hypertensive Crisis" in self.category:
            tips += [
                "SEEK EMERGENCY MEDICAL ATTENTION IMMEDIATELY.",
            ]
        elif "Low" in self.category:
            tips += [
                "Increase fluid and salt intake (under medical guidance).",
                "Avoid standing up suddenly to prevent dizziness.",
                "Consult a doctor if symptoms (dizziness, fainting) occur.",
            ]
        elif self.status == "✓":
            tips += [
                "Keep up a low-sodium, heart-healthy diet.",
                "Regular exercise helps maintain healthy blood pressure.",
            ]
        else:
            tips += [
                "Reduce sodium (salt) intake to under 2,300 mg per day.",
                "Limit alcohol and quit smoking if applicable.",
                "Manage stress through mindfulness or yoga.",
                "Monitor blood pressure regularly and consult a doctor.",
            ]
        return tips


# ═══════════════════════════════════════════════════════════════════════════════
#  REPORT GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════

class HealthReport:
    """Assembles all analysis results into a formatted report."""

    def __init__(self, patient: PatientData) -> None:
        self.patient = patient
        self.bmi_analysis = BMIAnalyser(patient)
        self.hr_analysis  = HeartRateAnalyser(patient)
        self.bp_analysis  = BloodPressureAnalyser(patient)
        self.timestamp    = datetime.now().strftime("%Y-%m-%d  %H:%M:%S")

    # ── Formatting helpers ────────────────────────────────────────────────────

    @staticmethod
    def _section(title: str) -> str:
        return f"\n{'─' * 55}\n  {title}\n{'─' * 55}"

    @staticmethod
    def _row(label: str, value: str) -> str:
        return f"  {label:<30} {value}"

    @staticmethod
    def _tip_block(tips: list[str]) -> str:
        return "\n".join(f"    • {t}" for t in tips)

    # ── Build report string ───────────────────────────────────────────────────

    def build(self) -> str:
        p   = self.patient
        bmi = self.bmi_analysis
        hr  = self.hr_analysis
        bp  = self.bp_analysis

        lines = [
            "═" * 55,
            "       PERSONAL HEALTH ANALYSIS REPORT",
            "═" * 55,
            self._row("Report generated:", self.timestamp),
            self._section("PATIENT DETAILS"),
            self._row("Name:",    p.name),
            self._row("Age:",     f"{p.age} years"),
            self._row("Gender:",  p.gender),
            self._row("Weight:",  f"{p.weight} kg"),
            self._row("Height:",  f"{p.height} cm"),
            self._section("BMI ANALYSIS"),
            self._row("BMI value:",    f"{bmi.bmi}"),
            self._row("Category:",     f"{bmi.status}  {bmi.category}"),
            "\n  Tips:",
            self._tip_block(bmi.tips()),
            self._section("HEART RATE ANALYSIS"),
            self._row("Resting heart rate:", f"{p.heart_rate} bpm"),
            self._row("Category:",           f"{hr.status}  {hr.category}"),
            "\n  Tips:",
            self._tip_block(hr.tips()),
            self._section("BLOOD PRESSURE ANALYSIS"),
            self._row("Blood pressure:", f"{p.bp_systolic}/{p.bp_diastolic} mmHg"),
            self._row("Category:",       f"{bp.status}  {bp.category}"),
            "\n  Tips:",
            self._tip_block(bp.tips()),
            "\n" + "═" * 55,
            "  DISCLAIMER: This report is for informational purposes",
            "  only. Consult a qualified healthcare professional for",
            "  medical advice, diagnosis, or treatment.",
            "═" * 55 + "\n",
        ]
        return "\n".join(lines)

    def display(self) -> None:
        """Print the report to the terminal."""
        print("\n" + self.build())

    def save(self, directory: str = ".") -> str:
        """Save the report to a .txt file; return the file path."""
        # Sanitise name for use in a filename
        safe_name = re.sub(r"[^A-Za-z0-9]", "_", self.patient.name)
        timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename   = f"health_report_{safe_name}_{timestamp}.txt"
        filepath   = os.path.join(directory, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(self.build())

        return filepath


# ═══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    try:
        patient = collect_inputs()
        report  = HealthReport(patient)
        report.display()

        saved_path = report.save()
        print(f"  Report saved  →  {saved_path}\n")

    except KeyboardInterrupt:
        print("\n\n  Cancelled by user.\n")


if __name__ == "__main__":
    main()
