"""
CÔNG CỤ DÒNG LỆNH SAO LƯU BẤT BIẾN & KHÔI PHỤC THẢM HỌA 1-CHẠM (DISASTER RECOVERY CLI)
======================================================================================
Cách dùng:
  1. Kiểm tra sức khỏe toàn bộ DB & danh sách bản sao lưu:
     python scripts/disaster_recovery.py status
  2. Tạo bản sao lưu nóng (SQLite Online Backup API + PRAGMA integrity_check + SHA-256):
     python scripts/disaster_recovery.py backup --tag hourly
  3. Kiểm định chữ ký SHA-256 & PRAGMA integrity_check của mọi gói snapshot:
     python scripts/disaster_recovery.py verify
  4. Khôi phục nguyên tử 100% dữ liệu từ bản sao mới nhất (có tự tạo bản an toàn trước khi đè):
     python scripts/disaster_recovery.py restore --snapshot latest
"""
import argparse
import json
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from monitor.disaster_recovery import (  # noqa: E402
    SNAPSHOT_DIR,
    create_verified_snapshot,
    get_disaster_recovery_status,
    restore_from_snapshot,
    verify_snapshot_archive,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="PhieuBaiTap.net Disaster Recovery & Immutable Backup CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Kiểm tra toàn vẹn các file SQLite và danh sách snapshot")

    p_backup = sub.add_parser("backup", help="Tạo bản sao lưu nóng chuẩn SQLite Online Backup API")
    p_backup.add_argument("--tag", default="cli_manual", help="Nhãn nhận diện bản sao lưu")
    p_backup.add_argument("--keep", type=int, default=30, help="Số lượng bản sao lưu giữ lại gần nhất")

    p_verify = sub.add_parser("verify", help="Xác thực chữ ký SHA-256 & PRAGMA integrity_check của các gói snapshot")
    p_verify.add_argument("--snapshot", default="all", help="Tên gói snapshot hoặc 'all'")

    p_restore = sub.add_parser("restore", help="Khôi phục nguyên tử từ gói snapshot (mặc định: latest)")
    p_restore.add_argument("--snapshot", default="latest", help="Tên gói snapshot hoặc 'latest'")
    p_restore.add_argument("--dry-run", action="store_true", help="Chỉ kiểm tra khả năng khôi phục, không ghi đè DB")

    args = parser.parse_args()

    if args.command == "status":
        res = get_disaster_recovery_status()
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("ok") else 1

    if args.command == "backup":
        res = create_verified_snapshot(tag=args.tag, keep_last=args.keep)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("ok") else 1

    if args.command == "verify":
        SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
        targets = (
            sorted(SNAPSHOT_DIR.glob("pbt_snap_*.tar.gz"), key=lambda p: p.stat().st_mtime, reverse=True)
            if args.snapshot == "all"
            else [SNAPSHOT_DIR / (args.snapshot if args.snapshot.endswith(".tar.gz") else f"{args.snapshot}.tar.gz")]
        )
        if not targets:
            print(json.dumps({"ok": False, "error": "Chưa có gói snapshot nào trong backups/snapshots/"}, ensure_ascii=False))
            return 1
        results = [verify_snapshot_archive(p) for p in targets]
        all_ok = all(r.get("ok") for r in results)
        print(json.dumps({"ok": all_ok, "verified_count": len(results), "results": results}, ensure_ascii=False, indent=2))
        return 0 if all_ok else 1

    if args.command == "restore":
        res = restore_from_snapshot(snapshot_ref=args.snapshot, dry_run=args.dry_run)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("ok") else 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
