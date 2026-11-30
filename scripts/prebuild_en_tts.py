"""
Pre-generate Kokoro v1.0 MP3 audio files for all English exercises in databases/en/*.db
and data/mock_worksheet.json into static/audio/cache/{sha256}.mp3.

Usage:
    python scripts/prebuild_en_tts.py --dry-run
    python scripts/prebuild_en_tts.py --limit 10
    python scripts/prebuild_en_tts.py --voice en_female_warm
"""
import argparse
import json
import re
import sqlite3
import sys
import time
from pathlib import Path
from typing import List, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ai_engine.tts_service import AUDIO_CACHE_DIR, get_tts_service
from ai_engine.tts_voices import DEFAULT_VOICE_BY_LANG, VOICE_PROFILES, resolve_calibrated_speed

EN_DB_DIR = ROOT / "databases" / "en"
MOCK_JSON_PATH = ROOT / "data" / "mock_worksheet.json"
HTML_TAG_RE = re.compile(r"<[^>]+>")


def _norm(text: object) -> str:
    return " ".join(str(text or "").strip().split())


def _safe_grade(val: object, default: int = 3) -> int:
    try:
        g = int(val)  # type: ignore[arg-type]
        return g if 1 <= g <= 12 else default
    except (TypeError, ValueError):
        return default


def collect_english_items() -> List[Tuple[str, int]]:
    """Collect unique (text, grade) pairs spoken on English worksheets & QR pages."""
    items: Set[Tuple[str, int]] = set()

    # 1. Sample preview lines for English voices
    for prof in VOICE_PROFILES.get("en", []):
        sample = _norm(prof.get("sample"))
        if sample:
            items.add((sample, 3))
            items.add((sample, 6))

    # 2. Default mock worksheet (landing page '/')
    if MOCK_JSON_PATH.exists():
        try:
            mock = json.loads(MOCK_JSON_PATH.read_text(encoding="utf-8"))
            mg = _safe_grade(mock.get("grade"), 3)
            for w in mock.get("audio_vocabulary_list") or []:
                t = _norm(w)
                if t:
                    items.add((t, mg))
            for tr in mock.get("tracing_section") or []:
                t = _norm(tr.get("word")) if isinstance(tr, dict) else ""
                if t:
                    items.add((t, mg))
            for pair in mock.get("matching_section") or []:
                if isinstance(pair, dict):
                    left = _norm(pair.get("left_column_word"))
                    right = _norm(str(pair.get("right_column_match") or "").split(".", 1)[-1])
                    if left:
                        items.add((left, mg))
                    if right:
                        items.add((right, mg))
            rs = mock.get("reading_section")
            if isinstance(rs, dict):
                pt = _norm(rs.get("passage_text"))
                if pt:
                    items.add((pt, mg))
                for rq in rs.get("questions") or []:
                    if isinstance(rq, dict):
                        qt = _norm(rq.get("question"))
                        if qt:
                            items.add((qt, mg))
        except Exception as exc:
            print(f"[WARN] Could not parse mock_worksheet.json: {exc}")

    # 3. All English sharded SQLite databases
    for db_path in sorted(EN_DB_DIR.glob("*.db")):
        con = sqlite3.connect(str(db_path))
        cur = con.cursor()
        rows = cur.execute(
            "SELECT grade, section, question_stem, payload_json FROM questions"
        ).fetchall()
        for grade, section, stem, pjson in rows:
            g = _safe_grade(grade, 3)
            try:
                data = json.loads(pjson) if pjson else {}
            except Exception:
                data = {}
            if section == "tracing":
                word = _norm(data.get("word") or stem)
                if word:
                    items.add((word, g))
            elif section == "matching":
                for key in ("q", "a", "left_column_word", "right_column_match"):
                    val = _norm(data.get(key))
                    if val:
                        items.add((val, g))
            elif section == "reading":
                pt = _norm(data.get("passage_text") or data.get("passage"))
                if pt:
                    items.add((pt, g))
                for rq in data.get("questions") or []:
                    if isinstance(rq, dict):
                        qt = _norm(rq.get("question"))
                        if qt:
                            items.add((qt, g))

        passage_rows = cur.execute(
            "SELECT DISTINCT COALESCE(q.grade, p.grade_level, 3), p.content_html "
            "FROM passages p LEFT JOIN questions q ON q.passage_id = p.id"
        ).fetchall()
        for g_raw, html in passage_rows:
            if not html:
                continue
            plain = _norm(HTML_TAG_RE.sub(" ", str(html)))
            if plain:
                items.add((plain, _safe_grade(g_raw, 6)))
        con.close()

    # Sort shortest first so vocabulary & dialogues finish rapidly before long passages
    return sorted(items, key=lambda pair: (len(pair[0]), pair[1], pair[0]))


def main() -> None:
    parser = argparse.ArgumentParser(description="Pre-generate English Kokoro TTS MP3 cache.")
    parser.add_argument("--voice", default=DEFAULT_VOICE_BY_LANG["en"], help="English voice_id (default: en_female_warm)")
    parser.add_argument("--limit", type=int, default=0, help="Only synthesize up to N missing items (0 = all)")
    parser.add_argument("--dry-run", action="store_true", help="Count items and cached/missing status only")
    args = parser.parse_args()

    svc = get_tts_service()
    items = collect_english_items()
    pending: List[Tuple[str, int]] = []
    already_cached = 0

    for text, grade in items:
        speed = resolve_calibrated_speed(grade, None)
        cache_hash = svc.build_cache_key(text, "en", args.voice, speed, grade)
        mp3_path = AUDIO_CACHE_DIR / f"{cache_hash}.mp3"
        if mp3_path.exists() and mp3_path.stat().st_size > 1024:
            already_cached += 1
        else:
            pending.append((text, grade))

    print(
        f"Voice={args.voice} | Total unique EN items={len(items)} | "
        f"Already cached={already_cached} | Missing={len(pending)}"
    )
    if args.dry_run or not pending:
        return

    if args.limit > 0:
        pending = pending[: args.limit]
        print(f"Limiting this run to {len(pending)} items.")

    t_start = time.perf_counter()
    ok_count = 0
    err_count = 0
    errors: List[str] = []

    for idx, (text, grade) in enumerate(pending, start=1):
        try:
            svc.synthesize(text=text, language="en", voice_id=args.voice, grade=grade, speed=None)
            ok_count += 1
        except Exception as exc:
            err_count += 1
            errors.append(f"[grade={grade}] {text[:80]!r} -> {exc}")

        if idx % 25 == 0 or idx == len(pending):
            elapsed = time.perf_counter() - t_start
            rate = idx / max(elapsed, 0.001)
            eta_min = (len(pending) - idx) / max(rate, 0.001) / 60.0
            print(
                f"[{idx}/{len(pending)}] ok={ok_count} err={err_count} | "
                f"{rate:.2f} items/s | elapsed={elapsed/60:.1f}m | ETA={eta_min:.1f}m",
                flush=True,
            )

    total_mb = sum(p.stat().st_size for p in AUDIO_CACHE_DIR.glob("*.mp3")) / (1024 * 1024)
    print(f"DONE! Synthesized={ok_count}, Errors={err_count}, Cache dir size={total_mb:.1f} MB")
    if errors:
        err_log = ROOT / "scripts" / "prebuild_en_tts_errors.log"
        err_log.write_text("\n".join(errors), encoding="utf-8")
        print(f"Saved error log to {err_log}")


if __name__ == "__main__":
    main()
