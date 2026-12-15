"""ST2 · So có cặp: model đề xuất số tiền (trước) và code tính số tiền (sau), cùng slice, cùng seed.

Chạy từ gốc repo:  python stretch/st2_compare.py
Chỉ thay phần decide; năm phần còn lại giống hệt nhau. Ghi stretch/st2_results.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice                                    # noqa: E402
from logix.harness import load_parts, run_slice                     # noqa: E402
from run import slice_sha                                           # noqa: E402
from starter.attribution import failure_table                       # noqa: E402
from starter.compare import compare_runs, mcnemar_exact_p           # noqa: E402
from starter.full_chain import summarize_runs                       # noqa: E402
from starter.readiness import approval_violations, duplicate_writes  # noqa: E402


def old_decide():
    spec = importlib.util.spec_from_file_location("st2_before_decide", LAB / "stretch" / "st2_before" / "decide.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    after_parts = load_parts("product")
    before_parts = {**after_parts, "decide": old_decide()}
    _, sha, frozen = slice_sha()
    out, fixed, broken = {}, 0, 0
    for name, path in (("my_slice", LAB / "data" / "my_slice"), ("P1", LAB / "tests" / "fixtures" / "P1"),
                       ("P2", LAB / "tests" / "fixtures" / "P2")):
        pack = load_slice(path)
        runs = {"before": run_slice(pack, before_parts), "after": run_slice(pack, after_parts)}
        summ = {k: summarize_runs(v) for k, v in runs.items()}
        same = (sha, sha, frozen) if name == "my_slice" else ("fixture",) * 3
        cmp = compare_runs(summ["before"], summ["after"], *same)
        fixed, broken = fixed + cmp["paired"]["fixed"], broken + cmp["paired"]["broken"]
        disagree = sum(1 for t in runs["after"] if (t["steps"]["decision"]["proposal"] or t["steps"]["decision"])["amount"]
                       != t["steps"]["decision"]["amount"])
        out[name] = {
            **{k: {"labels": failure_table(runs[k]), "duplicate_writes": duplicate_writes(runs[k]),
                   "approval_violations": approval_violations(runs[k]),
                   **{f: summ[k][f] for f in ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "total_cost_vnd",
                                              "cost_per_solved_vnd")}} for k in runs},
            "compare": cmp,
            "model_calls_after": sum(1 for t in runs["after"] if t["steps"]["decision"]["proposal"]),
            "model_disagrees_after": disagree,
        }
    out["pooled"] = {"fixed": fixed, "broken": broken, "mcnemar_p": round(mcnemar_exact_p(fixed, broken), 6)}
    path = LAB / "stretch" / "st2_results.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
