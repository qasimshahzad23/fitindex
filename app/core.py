"""FitIndex core — BMI algorithms, categories, and history storage.

No UI code lives here; all functions return plain data.
"""
from __future__ import annotations

import csv
import json
import os
import time
from dataclasses import dataclass, asdict
from typing import List, Tuple

# --- Category thresholds (WHO standard) ---
UNDER_MAX = 18.5
NORMAL_MAX = 25.0
OVER_MAX = 30.0

# --- Valid ranges for sanity checking ---
WEIGHT_MIN = 10.0
WEIGHT_MAX = 500.0
HEIGHT_MIN = 0.5
HEIGHT_MAX = 3.0


@dataclass
class BmiResult:
    """Computed BMI outcome."""
    bmi: float
    category: str
    key: str


@dataclass
class HistoryEntry:
    """One saved BMI measurement."""
    weight_kg: float
    height_m: float
    bmi: float
    category: str
    key: str
    timestamp: float


# --- Input parsing ---

def parse_input(value: str, name: str) -> float:
    """Parse a user-entered string into a float.

    Raises ValueError for empty strings or non-numeric input.
    """
    if value is None:
        raise ValueError(f"{name} is required")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{name} is required")
    try:
        return float(cleaned)
    except (ValueError, TypeError):
        raise ValueError(f"{name} must be a number, got '{cleaned}'")


def validate_weight(weight_kg: float) -> float:
    """Validate weight is a positive number within a sane range."""
    if not isinstance(weight_kg, (int, float)):
        raise TypeError(f"weight must be a number, got {type(weight_kg).__name__}")
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    if weight_kg < WEIGHT_MIN or weight_kg > WEIGHT_MAX:
        raise ValueError(f"weight must be between {WEIGHT_MIN} and {WEIGHT_MAX} kg")
    return float(weight_kg)


def validate_height(height_m: float) -> float:
    """Validate height is a positive number within a sane range."""
    if not isinstance(height_m, (int, float)):
        raise TypeError(f"height must be a number, got {type(height_m).__name__}")
    if height_m <= 0:
        raise ValueError("height must be positive")
    if height_m < HEIGHT_MIN or height_m > HEIGHT_MAX:
        raise ValueError(f"height must be between {HEIGHT_MIN} and {HEIGHT_MAX} m")
    return float(height_m)


# --- Unit conversions ---

def cm_to_m(cm: float) -> float:
    """Convert centimetres to metres."""
    return cm / 100.0


def lb_to_kg(lb: float) -> float:
    """Convert pounds to kilograms."""
    return lb * 0.45359237


def ft_in_to_m(ft: float, inch: float = 0.0) -> float:
    """Convert feet + inches to metres."""
    return (ft * 12.0 + inch) * 0.0254


# --- BMI computation ---

def compute_bmi(weight_kg: float, height_m: float) -> float:
    """Return BMI = weight / height^2.

    Raises TypeError for non-numeric input.
    Raises ValueError for non-positive or out-of-range values.
    """
    w = validate_weight(weight_kg)
    h = validate_height(height_m)
    return w / (h * h)


def categorize(bmi: float) -> Tuple[str, str]:
    """Return (category_label, category_key) for a BMI value."""
    if bmi < UNDER_MAX:
        return ("Underweight", "under")
    if bmi < NORMAL_MAX:
        return ("Normal", "normal")
    if bmi < OVER_MAX:
        return ("Overweight", "over")
    return ("Obese", "obese")


def evaluate(weight_kg: float, height_m: float) -> BmiResult:
    """Compute BMI and category in one call."""
    bmi = compute_bmi(weight_kg, height_m)
    label, key = categorize(bmi)
    return BmiResult(bmi=round(bmi, 1), category=label, key=key)


# --- Healthy weight range ---

def healthy_range(height_m: float) -> Tuple[float, float]:
    """Return (min_kg, max_kg) for normal BMI at given height."""
    h = validate_height(height_m)
    return (UNDER_MAX * h * h, NORMAL_MAX * h * h)


def ideal_weight(height_m: float) -> float:
    """Return the midpoint of the healthy weight range."""
    lo, hi = healthy_range(height_m)
    return (lo + hi) / 2.0


def bmi_difference(bmi: float) -> float:
    """Return how far BMI is from the normal range.

    Negative = below normal, positive = above normal, 0 = inside normal.
    """
    if bmi < UNDER_MAX:
        return bmi - UNDER_MAX
    if bmi > NORMAL_MAX:
        return bmi - NORMAL_MAX
    return 0.0


# --- Formatting ---

def format_bmi(bmi: float) -> str:
    """Format BMI value for display."""
    return f"{bmi:.1f}"


def format_weight(kg: float) -> str:
    """Format weight in kg for display."""
    return f"{kg:.1f} kg"


# --- History persistence ---

def _default_path() -> str:
    home = os.path.expanduser("~")
    return os.path.join(home, ".fitindex_history.json")


def save_entry(
    weight_kg: float,
    height_m: float,
    path: str | None = None,
) -> HistoryEntry:
    """Compute, store, and return a history entry."""
    if path is None:
        path = _default_path()
    result = evaluate(weight_kg, height_m)
    entry = HistoryEntry(
        weight_kg=weight_kg,
        height_m=height_m,
        bmi=result.bmi,
        category=result.category,
        key=result.key,
        timestamp=time.time(),
    )
    entries = load_history(path)
    entries.append(entry)
    with open(path, "w", encoding="utf-8") as f:
        json.dump([asdict(e) for e in entries], f)
    return entry


def load_history(path: str | None = None) -> List[HistoryEntry]:
    """Load all saved entries from disk."""
    if path is None:
        path = _default_path()
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        content = f.read().strip()
    if not content:
        return []
    raw = json.loads(content)
    return [HistoryEntry(**row) for row in raw]


def clear_history(path: str | None = None) -> None:
    """Delete all saved entries."""
    if path is None:
        path = _default_path()
    if os.path.exists(path):
        os.remove(path)

# --- Formatting helpers ---

def format_timestamp(ts: float) -> str:
    """Format a Unix timestamp as YYYY-MM-DD HH:MM."""
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))


# --- CSV export ---

def export_result(
    weight_kg: float,
    height_m: float,
    result: BmiResult,
    dest_dir: str,
) -> str:
    """Export a single BMI result to CSV. Returns the file path."""
    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, "fitindex_result.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Weight (kg)", "Height (m)", "BMI", "Category"])
        writer.writerow([weight_kg, height_m, result.bmi, result.category])
    return path


def export_history(dest_dir: str, path: str | None = None) -> str:
    """Export all history entries to CSV. Returns the file path."""
    entries = load_history(path)
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "fitindex_history.csv")
    with open(dest, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Weight (kg)", "Height (m)", "BMI", "Category"])
        for e in entries:
            writer.writerow([
                format_timestamp(e.timestamp),
                e.weight_kg, e.height_m, e.bmi, e.category,
            ])
    return dest
