"""WHO weight-for-age: z-score (LMS), percentile, percentile curves, flags. Pure, deterministic."""
import csv
import math
from functools import lru_cache
from pathlib import Path
from statistics import NormalDist

LMS_DIR = Path(__file__).resolve().parents[2] / "data" / "who_lms"
MAX_AGE_DAYS = 1856
CURVE_PERCENTILES = (3, 15, 50, 85, 97)
Z_LOW, Z_HIGH = -2.0, 2.0
FALTER_DROP = 0.67  # z giảm > 0,67 giữa 2 lần cân liên tiếp (≈ tụt 1 đường percentile chính)
_L_EPS = 1e-6
_NORMAL = NormalDist()


@lru_cache(maxsize=2)
def _table(sex: str) -> dict[int, tuple[float, float, float]]:
    if sex not in ("boys", "girls"):
        raise ValueError(f"sex must be 'boys' or 'girls', got {sex!r}")
    with (LMS_DIR / f"wfa_{sex}.csv").open() as f:
        return {int(r["age_days"]): (float(r["L"]), float(r["M"]), float(r["S"])) for r in csv.DictReader(f)}


def get_lms(sex: str, age_days: int) -> tuple[float, float, float]:
    table = _table(sex)
    if age_days not in table:
        raise ValueError(f"age_days must be within 0..{MAX_AGE_DAYS}, got {age_days}")
    return table[age_days]


def z_score(weight: float, L: float, M: float, S: float) -> float:
    if abs(L) < _L_EPS:
        return math.log(weight / M) / S
    return ((weight / M) ** L - 1) / (L * S)


def weight_at_z(z: float, L: float, M: float, S: float) -> float:
    if abs(L) < _L_EPS:
        return M * math.exp(S * z)
    return M * (1 + L * S * z) ** (1 / L)


def percentile(z: float) -> float:
    return _NORMAL.cdf(z) * 100


def percentile_curves(sex: str, ages: list[int]) -> dict[int, list[float]]:
    zs = {p: _NORMAL.inv_cdf(p / 100) for p in CURVE_PERCENTILES}
    curves: dict[int, list[float]] = {p: [] for p in CURVE_PERCENTILES}
    for age in ages:
        L, M, S = get_lms(sex, age)
        for p, z in zs.items():
            curves[p].append(weight_at_z(z, L, M, S))
    return curves


def assess(sex: str, measurements: list[tuple[int, float]]) -> dict:
    """measurements: [(age_days, weight_kg)]. Flags are based on the latest point (+ drop vs previous)."""
    points = []
    for age, weight in sorted(measurements):
        z = z_score(weight, *get_lms(sex, age))
        points.append({"age_days": age, "weight_kg": weight, "z": z, "percentile": percentile(z)})
    flags: list[str] = []
    if points:
        last = points[-1]["z"]
        if last < Z_LOW:
            flags.append("underweight")
        if last > Z_HIGH:
            flags.append("overweight")
        if len(points) >= 2 and points[-2]["z"] - last > FALTER_DROP:
            flags.append("faltering")
    return {"points": points, "flags": flags}
