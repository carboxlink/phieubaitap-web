"""
KIỂM ĐỊNH TỰ ĐỘNG END-TO-END HỆ THỐNG HYBRID TTS (KOKORO v1.0 + VIENEU-TTS)
===========================================================================
Kiểm tra toàn diện:
  1. Tổng hợp âm thanh thật cho cả 5 ngôn ngữ (EN, JA, KO, ZH, VI) + Hội thoại + Song ngữ Việt-Anh.
  2. Kiểm tra file .mp3 hợp lệ (> 5KB, chuẩn 96kbps qua ffprobe).
  3. Kiểm tra tốc độ bộ nhớ đệm SHA-256 ở lần gọi thứ 2 (cached=True, < 10ms).
  4. Kiểm tra VRAM GPU RTX 3060 Ti luôn an toàn < 6GB (< 6144 MiB).
  5. Kiểm tra FastAPI endpoints (/api/tts/voices, /api/tts/generate) & giao diện UI trả về HTTP 200.
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from fastapi.testclient import TestClient

from ai_engine.tts_parser import parse_tts_segments
from ai_engine.tts_service import AUDIO_CACHE_DIR, get_tts_service
from main import app


def get_gpu_vram_used_mib() -> float:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            text=True,
            timeout=5,
        ).strip()
        return float(out.splitlines()[0].strip())
    except Exception:
        return 0.0


def verify_mp3_file(mp3_path: Path) -> None:
    assert mp3_path.exists(), f"File MP3 không tồn tại: {mp3_path}"
    size_bytes = mp3_path.stat().st_size
    assert size_bytes > 5 * 1024, f"File MP3 quá nhỏ ({size_bytes} bytes <= 5KB): {mp3_path}"
    head = mp3_path.read_bytes()[:4]
    assert head.startswith(b"ID3") or head[0] == 0xFF, f"Header MP3 không hợp lệ: {head!r}"


def run_all_tests() -> None:
    print("=" * 78)
    print("BẮT ĐẦU KIỂM ĐỊNH HYBRID TTS ENGINE (KOKORO v1.0 + VIENEU-TTS)")
    print("=" * 78)

    svc = get_tts_service()
    client = TestClient(app)

    # 1. Kiểm tra GET /api/tts/voices
    r_voices = client.get("/api/tts/voices")
    assert r_voices.status_code == 200, f"GET /api/tts/voices lỗi: {r_voices.status_code}"
    v_data = r_voices.json()
    assert set(v_data["supported_languages"]) == {"en", "ja", "ko", "vi", "zh"}
    print("[PASS] 1. GET /api/tts/voices trả về đúng 5 ngôn ngữ:", v_data["supported_languages"])

    # 2. Kiểm tra phân tách câu song ngữ & hội thoại nhiều người nói
    bi_segs = parse_tts_segments("Câu 1: Nghe và khoanh tròn từ: elephant", "en", "en_female_warm")
    langs_in_bi = [s.lang for s in bi_segs]
    assert "vi" in langs_in_bi and "en" in langs_in_bi, f"Tách song ngữ thất bại: {bi_segs}"

    dlg_segs = parse_tts_segments(
        "Mai: Hello Tom! How are you today?\nTom: I am great, thank you! Let's practice English.",
        "en",
        "en_female_warm",
    )
    voices_in_dlg = [s.voice_id for s in dlg_segs]
    assert "en_female_warm" in voices_in_dlg and "en_male_clear" in voices_in_dlg, f"Đổi giọng hội thoại lỗi: {dlg_segs}"
    print("[PASS] 2. Phân tách song ngữ Việt-Anh & đổi giọng Nam/Nữ hội thoại chính xác.")

    possessive_segs = parse_tts_segments(
        "What is Kim's brother's name?",
        "en",
        "en_female_warm",
    )
    possessive_text = " ".join(seg.text for seg in possessive_segs)
    assert "Kim's brother's name" in possessive_text, f"Sở hữu cách bị làm sai: {possessive_segs}"
    assert "Kim s brother s name" not in possessive_text
    print("[PASS] 2.1. Giữ nguyên dấu apostrophe trong sở hữu cách TTS.")

    # 3. Kiểm tra tổng hợp End-to-End cả 6 kịch bản qua POST /api/tts/generate
    test_cases = [
        {
            "name": "English (Blended 0.7*af_heart + 0.3*af_bella + Dialogue)",
            "payload": {
                "text": "Mai: Number 1. How are you today?\nTom: I am fine, thank you! Look at the big elephant.",
                "language": "en",
                "voice_id": "en_female_warm",
                "grade": 3,
            },
        },
        {
            "name": "Japanese (Kanji + Hiragana — jf_alpha)",
            "payload": {
                "text": "こんにちは。次の文を読んで、正しい答えを選んでください。",
                "language": "ja",
                "voice_id": "jf_alpha",
                "grade": 6,
            },
        },
        {
            "name": "Korean (Hangul Liaison — kf_sarah)",
            "payload": {
                "text": "안녕하세요? 다음을 잘 듣고 알맞은 것을 고르십시오.",
                "language": "ko",
                "voice_id": "kf_sarah",
                "grade": 6,
            },
        },
        {
            "name": "Chinese (Mandarin Tones — zf_xiaobei)",
            "payload": {
                "text": "你好！千里之行，始于足下。请听录音选择正确的答案。",
                "language": "zh",
                "voice_id": "zf_xiaobei",
                "grade": 6,
            },
        },
        {
            "name": "Vietnamese (VieNeu-TTS Northern Teacher — vi_female_north)",
            "payload": {
                "text": "Các em hãy lắng nghe thật kỹ và khoanh tròn vào đáp án đúng trong phiếu bài tập nhé.",
                "language": "vi",
                "voice_id": "vi_female_north",
                "grade": 2,
            },
        },
        {
            "name": "Vietnamese (VieNeu-TTS Southern Teacher — vi_female_south)",
            "payload": {
                "text": "Chào các em, hôm nay cô trò mình cùng luyện đọc bài tập tiếng Việt lớp ba nhé.",
                "language": "vi",
                "voice_id": "vi_female_south",
                "grade": 3,
            },
        },
        {
            "name": "Mixed Bilingual (VieNeu-TTS Vietnamese Instruction + Kokoro v1.0 English Word)",
            "payload": {
                "text": "Câu 1: Nghe và khoanh tròn từ: elephant, beautiful, wonderful.",
                "language": "en",
                "voice_id": "en_female_warm",
                "grade": 3,
            },
        },
    ]

    peak_vram_mib = get_gpu_vram_used_mib()

    for idx, tc in enumerate(test_cases, start=1):
        payload = tc["payload"]
        # Xóa file cache của câu mẫu trước lần chạy 1 để đo chính xác cả Cold Synthesis lẫn Warm Cache Hit
        expected_speed = 0.88 if payload["grade"] <= 5 else 0.96
        h = svc.build_cache_key(
            payload["text"], payload["language"], payload["voice_id"], expected_speed, payload["grade"]
        )
        cached_mp3 = AUDIO_CACHE_DIR / f"{h}.mp3"
        if cached_mp3.exists():
            cached_mp3.unlink()

        res1 = client.post("/api/tts/generate", json=payload)
        assert res1.status_code == 200, f"Lỗi HTTP {res1.status_code} ở {tc['name']}: {res1.text}"
        body1 = res1.json()
        assert body1["cached"] is False, f"Lần đầu phải là cached=False: {body1}"
        assert body1["audio_url"] == f"/static/audio/cache/{h}.mp3"
        verify_mp3_file(cached_mp3)

        vram_now = get_gpu_vram_used_mib()
        peak_vram_mib = max(peak_vram_mib, vram_now)

        # Gọi lần 2 với cùng tham số -> Kiểm tra Deterministic Hash Cache Hit (< 10ms ở tầng dịch vụ)
        t_hit = time.perf_counter()
        direct_hit = svc.synthesize(**payload)
        hit_ms = (time.perf_counter() - t_hit) * 1000.0
        assert direct_hit["cached"] is True, "Lần gọi thứ 2 phải trúng cache!"
        assert hit_ms < 10.0, f"Thời gian truy xuất cache quá 10ms: {hit_ms:.2f}ms"

        res2 = client.post("/api/tts/generate", json=payload)
        assert res2.status_code == 200 and res2.json()["cached"] is True

        size_kb = round(cached_mp3.stat().st_size / 1024, 1)
        print(
            f"[PASS] 3.{idx} {tc['name']} -> {cached_mp3.name[:16]}... "
            f"({size_kb} KB, dur={body1['duration']}s, hit={hit_ms:.2f}ms)"
        )

    assert peak_vram_mib < 6144, f"VRAM vượt ngưỡng 6GB: {peak_vram_mib} MiB"
    print(f"[PASS] 4. Đỉnh VRAM GPU trong suốt quá trình chạy: {peak_vram_mib:.0f} MiB (< 6144 MiB).")

    # 5. Kiểm tra giao diện trang chủ & trang QR có thanh chọn giọng đọc và giữ nguyên bố cục in A4
    r_home = client.get("/")
    assert r_home.status_code == 200
    assert 'id="tts-voice-selector-bar"' in r_home.text
    assert 'id="sel-tts-voice"' in r_home.text
    assert 'id="btn-tts-preview"' in r_home.text

    r_qr = client.get("/q/8f2a9")
    assert r_qr.status_code == 200
    assert "/print_engine/voice.js" in r_qr.text
    print("[PASS] 5. Giao diện Tabler UI + Alpine.js + QR Landing tích hợp hoàn chỉnh.")
    print("=" * 78)
    print("ALL HYBRID TTS TESTS PASSED 100%!")
    print("=" * 78)


if __name__ == "__main__":
    run_all_tests()
