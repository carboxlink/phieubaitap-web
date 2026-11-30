"""
NGĂN 2 — BỘ TIỀN XỬ LÝ VĂN BẢN, TÁCH HỘI THOẠI & TÁCH ĐOẠN SONG NGỮ VIỆT – NGOẠI
================================================================================
- Tự động thêm nhịp thở (...) sau số thứ tự câu hỏi (Number 1., Câu 1.).
- Phát hiện nhãn nhân vật (Mai:, Nam:, Tom:, Lucy:, A:, B:) để đổi giọng Nam/Nữ
  luân phiên kèm khoảng nghỉ 500ms giữa các lượt thoại.
- Tách câu pha trộn Tiếng Việt + Ngoại ngữ (EN/JA/KO/ZH) kèm khoảng nghỉ 350ms.
"""
import re
from dataclasses import dataclass
from typing import List, Optional, Tuple

from ai_engine.tts_voices import (
    ALTERNATE_GENDER_VOICE,
    DEFAULT_VOICE_BY_LANG,
    normalize_lang_code,
    resolve_voice_profile,
)

_VI_SPECIAL_RE = re.compile(
    r"[ăâđêôơưĂÂĐÊÔƠƯảẻỉỏủỷạẹịọụỵằắẳẵặầấẩẫậềếểễệồốổỗộờớởỡợừứửữựỳỷỹỵ]"
)
_VI_TONE_WORD_RE = re.compile(
    r"\b(?:nghe|khoanh|tròn|điền|chọn|đáp|án|đúng|câu|hỏi|bài|đọc|hiểu|viết|nối|cột|từ|vựng|nghĩa|là|của|trong|những|các|em|hãy|trả|lời|phần|tiếng|việt|người|nước|nào|gì|ở|đâu)\b",
    re.IGNORECASE,
)
_PINYIN_RE = re.compile(r"[āēīōūǎěǐǒǔǖǘǚǜü]", re.IGNORECASE)
_HANGUL_RE = re.compile(r"[\uAC00-\uD7AF\u1100-\u11FF\u3130-\u318F]")
_KANA_RE = re.compile(r"[\u3040-\u30FF\u31F0-\u31FF]")
_HAN_RE = re.compile(r"[\u3400-\u9FFF\uF900-\uFAFF]")

_FEMALE_SPEAKERS = {
    "mai", "lan", "hoa", "linh", "nga", "huong", "thao", "lucy", "mary", "anna",
    "sarah", "emma", "linda", "jane", "alice", "girl", "woman", "mother", "mom",
    "mum", "ms", "mrs", "miss", "co", "cô", "w", "f",
}
_MALE_SPEAKERS = {
    "nam", "minh", "hung", "phong", "quan", "tuan", "tom", "ben", "john", "david",
    "peter", "mike", "michael", "kevin", "alex", "boy", "man", "father", "dad",
    "mr", "thay", "thầy", "m",
}
_DIALOGUE_LINE_RE = re.compile(r"^\s*([A-Za-zÀ-ỹ]{1,15})\s*:\s*(.+)$")


@dataclass
class SynthesisSegment:
    text: str
    lang: str
    voice_id: str
    pause_after_ms: int = 350


def preprocess_spoken_text(raw_text: str, base_lang: str) -> str:
    txt = str(raw_text or "").strip()
    if not txt:
        return ""
    txt = re.sub(r"\/[^\/\n]*[ˈˌəɪʊæʌɔːθðŋʃʒ][^\/\n]*\/", " ", txt)
    txt = re.sub(r"_{2,}|\.{4,}|…+", " ... ", txt)
    txt = re.sub(r"[🔊🎧➔→⟶•▪]", " ", txt)
    if base_lang == "ja":
        txt = re.sub(r"([\u3400-\u9FFF]+)\s*[\(（][\u3040-\u30FF\s]+[\)）]", r"\1", txt)
    txt = re.sub(
        r"\b(Number|Question|Part|Item|Câu|Bài)\s*(\d+)\s*([.:)\-]?)",
        r"\1 \2. ... ",
        txt,
        flags=re.IGNORECASE,
    )
    txt = re.sub(r"(^|\s)(\d{1,2})\s*[.)]\s+", r"\1\2. ... ", txt)
    return re.sub(r"\s+", " ", txt).strip()


def detect_clause_lang(clause: str, base_lang: str, in_parens: bool = False) -> Optional[str]:
    clean = clause.strip()
    if not clean or not re.search(r"[\w\u3040-\u30FF\u3400-\u9FFF\uAC00-\uD7AF]", clean):
        return None
    if _HANGUL_RE.search(clean):
        return "ko"
    if _KANA_RE.search(clean):
        return "ja"
    if _HAN_RE.search(clean):
        return "ja" if base_lang == "ja" else "zh"
    if _PINYIN_RE.search(clean) and not _VI_SPECIAL_RE.search(clean):
        return None if in_parens else base_lang
    if _VI_SPECIAL_RE.search(clean) or _VI_TONE_WORD_RE.search(clean):
        return "vi"
    if base_lang == "vi":
        return "vi"
    if in_parens and base_lang in ("ja", "ko", "zh"):
        return None
    return base_lang


def split_bilingual_clauses(text: str, base_lang: str) -> List[Tuple[str, str]]:
    """Tách chuỗi pha trộn tiếng Việt + ngoại ngữ thành danh sách (lang, text)."""
    cleaned = preprocess_spoken_text(text, base_lang)
    if not cleaned:
        return []
    tokens = re.split(r"(\([^()]*\)|（[^（）]*）|[:;—–\-]|(?<=[.!?。！？])\s+)", cleaned)
    raw_segments: List[Tuple[str, str]] = []
    for tok in tokens:
        if not tok or not tok.strip():
            continue
        s = tok.strip()
        if s in (":", ";", "—", "–", "-"):
            continue
        is_paren = (s.startswith("(") and s.endswith(")")) or (s.startswith("（") and s.endswith("）"))
        inner = s[1:-1].strip() if is_paren else s
        sp_clean = inner.strip()
        if not sp_clean:
            continue
        detected = detect_clause_lang(sp_clean, base_lang, in_parens=is_paren)
        if not detected:
            continue
        if detected == "vi" and base_lang != "vi" and not is_paren:
            words = sp_clean.split()
            vi_chunk: List[str] = []
            fg_chunk: List[str] = []
            for w in words:
                w_is_vi = bool(_VI_SPECIAL_RE.search(w) or _VI_TONE_WORD_RE.search(w))
                if w_is_vi and not fg_chunk:
                    vi_chunk.append(w)
                else:
                    fg_chunk.append(w)
            if vi_chunk and fg_chunk:
                raw_segments.append(("vi", " ".join(vi_chunk)))
                fg_text = " ".join(fg_chunk)
                fg_lang = detect_clause_lang(fg_text, base_lang, False) or base_lang
                raw_segments.append((fg_lang, fg_text))
                continue
        raw_segments.append((detected, sp_clean))

    merged: List[Tuple[str, str]] = []
    for lg, seg_txt in raw_segments:
        if merged and merged[-1][0] == lg:
            merged[-1] = (lg, f"{merged[-1][1]} {seg_txt}".strip())
        else:
            merged.append((lg, seg_txt))
    return merged


def parse_tts_segments(raw_text: str, base_lang: str, primary_voice_id: Optional[str] = None) -> List[SynthesisSegment]:
    """Phân tích hội thoại nhiều người nói & tách đoạn song ngữ Việt - Ngoại."""
    norm_lang = normalize_lang_code(base_lang)
    primary_prof = resolve_voice_profile(norm_lang, primary_voice_id)
    primary_vid = str(primary_prof["id"])

    lines = [ln.strip() for ln in re.split(r"\r?\n|(?=\b[A-ZÀ-Ỹ][a-zà-ỹ]{0,12}\s*:)", str(raw_text or "")) if ln.strip()]
    if not lines:
        lines = [str(raw_text or "").strip()]

    segments: List[SynthesisSegment] = []
    turn_idx = 0
    for ln in lines:
        m = _DIALOGUE_LINE_RE.match(ln)
        speaker_gender: Optional[str] = None
        content = ln
        is_dialogue_turn = False
        if m:
            spk = m.group(1).strip().lower()
            rest = m.group(2).strip()
            if spk in _FEMALE_SPEAKERS:
                speaker_gender, content, is_dialogue_turn = "female", rest, True
            elif spk in _MALE_SPEAKERS:
                speaker_gender, content, is_dialogue_turn = "male", rest, True
            elif spk in ("a", "b", "speaker 1", "speaker 2", "s1", "s2"):
                speaker_gender = "female" if (spk in ("a", "s1") or turn_idx % 2 == 0) else "male"
                content, is_dialogue_turn = rest, True
            turn_idx += 1

        clauses = split_bilingual_clauses(content, norm_lang)
        for idx, (c_lang, c_text) in enumerate(clauses):
            if c_lang == "vi":
                v_id = (
                    ALTERNATE_GENDER_VOICE.get(("vi", speaker_gender), "vi_female_north")
                    if speaker_gender
                    else (primary_vid if norm_lang == "vi" else "vi_female_north")
                )
            else:
                v_id = (
                    ALTERNATE_GENDER_VOICE.get((c_lang, speaker_gender), primary_vid)
                    if speaker_gender
                    else (primary_vid if c_lang == norm_lang else DEFAULT_VOICE_BY_LANG.get(c_lang, "en_female_warm"))
                )
            is_last_in_line = idx == len(clauses) - 1
            gap = 500 if (is_dialogue_turn and is_last_in_line) else 350
            segments.append(SynthesisSegment(text=c_text, lang=c_lang, voice_id=v_id, pause_after_ms=gap))
    return segments
