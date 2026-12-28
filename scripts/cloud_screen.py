"""GitHub Actions: 全市场选股 -> 把 Top N 候选代码写入 GITHUB_ENV 的 SCREEN_CODES。"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import get_config
from src.services.screening_service import ScreeningService


def main() -> None:
    cfg = get_config()
    svc = ScreeningService(cfg)
    result = svc.screen(
        strategy=os.getenv("SCREEN_STRATEGY", "dual_low"),
        market=os.getenv("SCREEN_MARKET", "cn"),
        max_results=int(os.getenv("SCREEN_TOP_N", "5")),
    )
    candidates = result.get("candidates") or []
    print(
        f"candidates={len(candidates)} strategy={result.get('strategy')} "
        f"snapshot_source={result.get('snapshot_source')}"
    )
    for c in candidates:
        print(
            f"[{c.get('rank')}] {c.get('code')} {c.get('name')} "
            f"score={c.get('score')} reason={(c.get('reason') or '')[:120]}"
        )
    codes = [str(c.get("code", "")).strip() for c in candidates if c.get("code")]
    github_env = os.environ.get("GITHUB_ENV")
    if github_env:
        with open(github_env, "a", encoding="utf-8") as fh:
            fh.write("SCREEN_CODES=" + ",".join(codes) + "\n")
    print("SCREEN_CODES=" + ",".join(codes))


if __name__ == "__main__":
    main()
