"""Chạy live một ca của slice trên bản v0 hoặc bản hiện tại, in từng bước cho demo.

    python stretch/demo_case.py C-040              # bản hiện tại
    python stretch/demo_case.py C-040 --v0         # bản v0, để đối chiếu
"""
import argparse
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from logix.gen import load_slice                    # noqa: E402
from logix.harness import load_parts, run_case      # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--v0", action="store_true")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    pack = load_slice(LAB / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == a.case_id), None)
    if case is None:
        print(f"Không có ca {a.case_id} trong slice", file=sys.stderr)
        return 2
    t = run_case(case, pack["world"], a.seed, load_parts("baseline.product_v0" if a.v0 else "product"))
    s = t["steps"]
    dec = s.get("decision", {})
    print(f"=== {a.case_id} · seed {a.seed} · {'BẢN V0' if a.v0 else 'BẢN HIỆN TẠI'} ===")
    print("Khách nói  :", case["voice"]["transcript"])
    for b in case["receipt"]["blocks"]:
        print("Phiếu giao :", b["text"])
    for n in s.get("memory", {}).get("notes", []):
        print("Ghi chú    :", n["text"])
    print("1. Nghe    :", s.get("voice", {}).get("order_id"))
    print("2. Đọc ảnh :", s.get("receipt", {}).get("order_id"), "· giao ngày", s.get("receipt", {}).get("delivered_date"))
    print("3. Tra luật:", s.get("knowledge", {}).get("policy_id"))
    print("4. Đã chi  :", s.get("memory", {}).get("prior_comp"))
    print("5. Quyết   :", dec.get("outcome"), dec.get("amount"), "·", dec.get("reason") or "-")
    print("6. Gửi phiếu:", len(s.get("tool_requests", [])), "request, lỗi mạng giả lập:", case.get("fault") or "không")
    print("Máy chủ có :", len(t["final_state"]["tickets"]), "phiếu",
          [(k["amount"], k["status"], k["approver"]) for k in t["final_state"]["tickets"]])
    print("Checker    :", "ĐẠT" if t["checker"]["pass"] else "TRƯỢT: " + "; ".join(t["checker"]["reasons"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
