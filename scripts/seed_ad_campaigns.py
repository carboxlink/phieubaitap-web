"""Script khởi tạo nhanh dữ liệu mẫu AdCampaign vào `databases/core_users.db`."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analytics.models import seed_default_ad_campaigns  # noqa: E402


if __name__ == "__main__":
    count = seed_default_ad_campaigns(force=True)
    print(f"Seeded {count} default House Ad campaign(s) into databases/core_users.db.")

