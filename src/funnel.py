"""SQL funnel conversion analysis and two-proportion A/B z-test (Python stdlib)."""

from __future__ import annotations

import json
import math
import random
import sqlite3
from typing import Dict, List


def two_proportion_z_test(x1: int, n1: int, x2: int, n2: int) -> Dict[str, float | bool]:
    if min(n1, n2) <= 0:
        raise ValueError("Sample sizes must be positive")
    p1 = x1 / n1
    p2 = x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se = math.sqrt(max(1e-12, pooled * (1.0 - pooled) * (1.0 / n1 + 1.0 / n2)))
    z = (p2 - p1) / se
    # Two-sided p-value using complementary error function
    p_val = math.erfc(abs(z) / math.sqrt(2.0))
    return {
        "control_rate": round(p1, 4),
        "variant_rate": round(p2, 4),
        "lift_pct": round(((p2 - p1) / p1) * 100.0, 2) if p1 > 0 else 0.0,
        "z_stat": round(z, 3),
        "p_value": round(p_val, 5),
        "significant_0_05": p_val < 0.05,
    }


def analyze_funnel(seed: int = 42, users_per_arm: int = 1000) -> Dict[str, object]:
    rng = random.Random(seed)
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE events (user_id INTEGER, variant TEXT, step TEXT)")
    rows: List[tuple[int, str, str]] = []
    uid = 1
    for variant, conv_rate in [("control", 0.14), ("variant_b", 0.18)]:
        for _ in range(users_per_arm):
            rows.append((uid, variant, "visit"))
            if rng.random() < 0.62:
                rows.append((uid, variant, "signup"))
                if rng.random() < 0.55:
                    rows.append((uid, variant, "activate"))
                    if rng.random() < (conv_rate / (0.62 * 0.55)):
                        rows.append((uid, variant, "purchase"))
            uid += 1
    conn.executemany("INSERT INTO events VALUES (?,?,?)", rows)
    conn.commit()

    funnel_sql = """
    SELECT variant,
           SUM(CASE WHEN step = 'visit' THEN 1 ELSE 0 END) AS visits,
           SUM(CASE WHEN step = 'signup' THEN 1 ELSE 0 END) AS signups,
           SUM(CASE WHEN step = 'activate' THEN 1 ELSE 0 END) AS activations,
           SUM(CASE WHEN step = 'purchase' THEN 1 ELSE 0 END) AS purchases
    FROM events
    GROUP BY variant
    ORDER BY variant
    """
    arms = {
        r[0]: {"visits": r[1], "signups": r[2], "activations": r[3], "purchases": r[4]}
        for r in conn.execute(funnel_sql).fetchall()
    }
    conn.close()
    ab = two_proportion_z_test(
        arms["control"]["purchases"],
        arms["control"]["visits"],
        arms["variant_b"]["purchases"],
        arms["variant_b"]["visits"],
    )
    return {"note": "Synthetic product funnel experiment (seed=42).", "arms": arms, "ab_test": ab}


if __name__ == "__main__":
    print(json.dumps(analyze_funnel(), indent=2))
