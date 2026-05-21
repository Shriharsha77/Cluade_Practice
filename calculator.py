"""
Simple Calculator Application
Python 3 + tkinter  |  No third-party dependencies
"""

import tkinter as tk
from tkinter import messagebox
import math
import re

# ─── Theme ────────────────────────────────────────────────────────────────────
BG        = "#1e1e2e"
DISP_BG   = "#181825"
DISP_FG   = "#cdd6f4"
EXPR_FG   = "#585b70"
NUM_BG    = "#313244"
NUM_FG    = "#cdd6f4"
OP_BG     = "#89b4fa"
OP_FG     = "#1e1e2e"
SPEC_BG   = "#f38ba8"
SPEC_FG   = "#1e1e2e"
EQ_BG     = "#a6e3a1"
EQ_FG     = "#1e1e2e"
HOVER_BG  = "#45475a"

OPERATORS = ("+", "-", "*", "/", "%")


class Calculator:
    """GUI calculator: manages both display and arithmetic logic."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Calculator")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        self._expression = ""    # full expression being built  e.g. "12+3"
        self._just_calculated = False  # True right after pressing =

        self._build_display()
        self._build_buttons()

    # ── Display ──────────────────────────────────────────────────────────────

    def _build_display(self) -> None:
        frame = tk.Frame(self.root, bg=DISP_BG, padx=12, pady=10)
        frame.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=10, pady=(10, 4))

        # Small top row: shows the full expression
        self._expr_var = tk.StringVar(value="")
        tk.Label(
            frame, textvariable=self._expr_var,
            font=("Consolas", 13), bg=DISP_BG, fg=EXPR_FG, anchor="e",
        ).pack(fill="x")

        # Large bottom row: shows current number / result
        self._main_var = tk.StringVar(value="0")
        tk.Label(
            frame, textvariable=self._main_var,
            font=("Consolas", 34, "bold"), bg=DISP_BG, fg=DISP_FG, anchor="e",
        ).pack(fill="x")

    # ── Buttons ───────────────────────────────────────────────────────────────

    def _build_buttons(self) -> None:
        layout = [
            # (label,  row, col, style,    action)
            ("C",      1,   0,   "spec",   self.clear),
            ("⌫",      1,   1,   "spec",   self.backspace),
            ("%",      1,   2,   "op",     lambda: self.operator("%")),
            ("÷",      1,   3,   "op",     lambda: self.operator("/")),

            ("7",      2,   0,   "num",    lambda: self.digit("7")),
            ("8",      2,   1,   "num",    lambda: self.digit("8")),
            ("9",      2,   2,   "num",    lambda: self.digit("9")),
            ("×",      2,   3,   "op",     lambda: self.operator("*")),

            ("4",      3,   0,   "num",    lambda: self.digit("4")),
            ("5",      3,   1,   "num",    lambda: self.digit("5")),
            ("6",      3,   2,   "num",    lambda: self.digit("6")),
            ("−",      3,   3,   "op",     lambda: self.operator("-")),

            ("1",      4,   0,   "num",    lambda: self.digit("1")),
            ("2",      4,   1,   "num",    lambda: self.digit("2")),
            ("3",      4,   2,   "num",    lambda: self.digit("3")),
            ("+",      4,   3,   "op",     lambda: self.operator("+")),

            ("√",      5,   0,   "op",     self.square_root),
            ("0",      5,   1,   "num",    lambda: self.digit("0")),
            (".",      5,   2,   "num",    self.dot),
            ("=",      5,   3,   "eq",     self.calculate),
        ]
        style_map = {
            "num":  (NUM_BG,  NUM_FG),
            "op":   (OP_BG,   OP_FG),
            "spec": (SPEC_BG, SPEC_FG),
            "eq":   (EQ_BG,   EQ_FG),
        }
        for label, row, col, style, cmd in layout:
            bg, fg = style_map[style]
            btn = tk.Button(
                self.root, text=label,
                font=("Consolas", 18, "bold"),
                bg=bg, fg=fg,
                activebackground=HOVER_BG, activeforeground=DISP_FG,
                relief="flat", bd=0, cursor="hand2",
                command=cmd,
            )
            btn.grid(row=row, column=col, padx=5, pady=5,
                     sticky="nsew", ipadx=10, ipady=14)
            self.root.grid_rowconfigure(row, weight=1)
            self.root.grid_columnconfigure(col, weight=1)

    # ── Actions ───────────────────────────────────────────────────────────────

    def digit(self, d: str) -> None:
        """Append a numeric digit."""
        if self._just_calculated:
            # Start a brand-new expression after a result
            self._expression = ""
            self._just_calculated = False

        # Avoid leading zero: "0" + "5" → "5", but "10" + "5" → "105"
        if self._expression == "0":
            self._expression = d
        elif self._last_token() == "0":
            # Replace trailing zero that followed an operator
            self._expression = self._expression[:-1] + d
        else:
            self._expression += d

        self._update_display()

    def operator(self, op: str) -> None:
        """Append an arithmetic operator, replacing a trailing one if present."""
        if not self._expression:
            return

        # If the last character is already an operator, replace it
        if self._expression[-1] in OPERATORS:
            self._expression = self._expression[:-1]

        self._expression += op
        self._just_calculated = False
        self._expr_var.set(self._expression)
        self._main_var.set(op)

    def dot(self) -> None:
        """Append a decimal point (max one per number segment)."""
        if self._just_calculated:
            self._expression = "0"
            self._just_calculated = False

        if not self._expression or self._expression[-1] in OPERATORS:
            self._expression += "0"

        # Only add if the current number segment has no dot yet
        if "." not in self._last_token():
            self._expression += "."
            self._update_display()

    def square_root(self) -> None:
        """Apply √ to the current number segment."""
        token = self._last_token()
        if not token:
            return
        try:
            value = float(token)
        except ValueError:
            return

        if value < 0:
            messagebox.showerror("Math Error", "Cannot take √ of a negative number.")
            return

        result = math.sqrt(value)
        formatted = _fmt(result)

        # Replace the last token in the expression with the result
        if self._expression.endswith(token):
            self._expression = self._expression[: -len(token)] + formatted

        self._expr_var.set(f"√({token})")
        self._main_var.set(formatted)
        self._just_calculated = False

    def backspace(self) -> None:
        """Delete the last character."""
        if self._just_calculated:
            return
        self._expression = self._expression[:-1]
        self._update_display()

    def clear(self) -> None:
        """Reset the calculator to its initial state."""
        self._expression = ""
        self._just_calculated = False
        self._expr_var.set("")
        self._main_var.set("0")

    def calculate(self) -> None:
        """Evaluate the full expression and display the result."""
        if not self._expression or self._expression[-1] in OPERATORS:
            return

        # Validate: only digits, operators, dots — nothing executable
        if not re.fullmatch(r"[\d+\-*/.%]+", self._expression):
            messagebox.showerror("Error", "Invalid expression.")
            return

        try:
            self._expr_var.set(self._expression + " =")
            result = eval(self._expression)  # guarded by the regex above
            formatted = _fmt(result)
            self._expression = formatted
            self._main_var.set(formatted)
            self._just_calculated = True
        except ZeroDivisionError:
            messagebox.showerror("Math Error", "Cannot divide by zero.")
            self.clear()
        except Exception:
            messagebox.showerror("Error", "Invalid expression.")
            self.clear()

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _last_token(self) -> str:
        """Return the rightmost number segment in the expression."""
        # Split on any operator to get individual tokens
        tokens = re.split(r"[+\-*/%]", self._expression)
        return tokens[-1] if tokens else ""

    def _update_display(self) -> None:
        """Sync both display labels from the current expression state."""
        self._expr_var.set(self._expression)
        self._main_var.set(self._last_token() or "0")


# ─── Utility ──────────────────────────────────────────────────────────────────

def _fmt(value: float) -> str:
    """Format a number: drop trailing .0 for whole numbers."""
    return str(int(value)) if isinstance(value, float) and value.is_integer() else f"{value:.10g}"


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main() -> None:
    root = tk.Tk()
    Calculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
