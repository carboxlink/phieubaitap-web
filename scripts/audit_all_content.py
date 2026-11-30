"""Permanent Quality Gate for all 17 content DBs and 3 procedural JS generators.

Exits 0 ONLY when 0 errors are found; exits 1 otherwise.
Saves detailed findings to dist/audit_defects.json.
"""
from __future__ import annotations

import ast
import collections
import glob
import json
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST_OUT = ROOT / "dist" / "audit_defects.json"

BAD_TOKENS_RE = re.compile(r"\b(?:undefined|NaN|null|TODO)\b")
TAG_LEAKS = ("[Toán", "[Tiếng Việt", "[Global Success", "[Lớp ", "Scan the QR", "Xem thử dấu VIP")
VI_DIACRITICS_RE = re.compile(
    r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ"
    r"ÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴĐ]"
)
WORD_RE = re.compile(r"[^\W_]+(?:'[^\W_]+)?", re.UNICODE)
TRAILING_NOTE_RE = re.compile(r"\s*\([A-Za-zÀ-ỹ][A-Za-zÀ-ỹ0-9,\s–-]*\s[A-Za-zÀ-ỹ0-9,\s–-]*\)\s*$")
ARITH_RE = re.compile(
    r"(?:^|(?<=phép tính )|(?<=biểu thức )|(?<=tính )|(?<=: ))"
    r"(\d+(?:[.,]\d+)?(?:\s*[+\-−×*:/]\s*\d+(?:[.,]\d+)?)+)"
    r"(?=\s*(?:=\s*\?|=\s*\.{2,}|=\s*_{2,}|\blà\b|\bbằng\b|\?|$))"
)

JS_STRESS = r"""
const fs = require("fs"), vm = require("vm");
function makeEl(tag = "div") {
  const el = {
    tagName: tag.toUpperCase(), className: "", innerHTML: "", innerText: "",
    dataset: {}, style: {}, children: [],
    classList: { _s: new Set(), add(c){this._s.add(c);}, remove(c){this._s.delete(c);} },
    appendChild(c) { this.children.push(c); return c; },
    remove() {}, addEventListener() {},
    querySelector(sel) { return sel.includes(".a4-body") ? (el._body || null) : makeEl("div"); },
    querySelectorAll() { return []; },
  };
  return el;
}
const defects = [];
const sb = {
  console, Math, Number, String, Array, Set, Map, Date, URLSearchParams,
  parseInt, parseFloat, isNaN, isFinite, window: null,
  document: { getElementById: () => makeEl(), querySelector: () => makeEl(), createElement: (t) => makeEl(t) },
};
sb.window = sb; sb.window.location = { search: "" }; sb.window.addEventListener = () => {};
vm.createContext(sb);
for (const f of ["print_engine/pre_primary_fun.js", "print_engine/math_practice_pack.js", "print_engine/math_review_pack.js"]) {
  vm.runInContext(fs.readFileSync(f, "utf8"), sb, { filename: f });
}
const BAD_RE = /\b(?:NaN|undefined|null)\b/;
function checkHtml(gen, g, s, html) {
  const unit = `grade=${g} seed=${s}`;
  if (BAD_RE.test(html)) defects.push({ category: "js_bad_token", db: gen, unit, detail: `Found '${html.match(BAD_RE)[0]}'` });
  const ans = [...html.matchAll(/data-ans="([^"]*)"/g)];
  if (!ans.length || ans.some(m => !m[1].trim())) defects.push({ category: "js_empty_ans", db: gen, unit, detail: "Missing or empty data-ans" });
  for (const m of html.matchAll(/<div class="ex-mr-mcq-opts[^"]*">([\s\S]*?)<\/div>/g)) {
    const opts = [...m[1].matchAll(/<span><b>[A-D]\.<\/b>\s*([\s\S]*?)<\/span>/g)].map(x => x[1].trim().toLowerCase());
    if (opts.length < 4 || new Set(opts).size !== opts.length) defects.push({ category: "js_dup_mcq", db: gen, unit, detail: `MCQ opts: ${JSON.stringify(opts)}` });
  }
  for (const m of html.matchAll(/<div class="ex-pp-count-choices">([\s\S]*?)<\/div>/g)) {
    const opts = [...m[1].matchAll(/>(\d+)<\/button>/g)].map(x => x[1]);
    if (opts.length < 3 || new Set(opts).size !== opts.length) defects.push({ category: "js_dup_mcq", db: gen, unit, detail: `Count opts: ${JSON.stringify(opts)}` });
  }
  if (gen === "math_clock" && g === 2 && /:45|45 phút|giờ kém/i.test(html)) {
    defects.push({ category: "js_clock_g2_rule", db: gen, unit, detail: "Grade 2 math_clock has :45 / 45 phút / giờ kém" });
  }
  if (gen === "math_vertical" && g === 3 && !html.includes("ex-mp-div")) {
    defects.push({ category: "js_vertical_g3_div", db: gen, unit, detail: "Grade 3 math_vertical missing .ex-mp-div" });
  }
}
const runners = [
  ["pre_primary_fun", "renderPrePrimaryFunSheet"],
  ["math_vertical", "renderMathVerticalSheet"],
  ["math_clock", "renderMathClockSheet"],
  ["math_review", "renderMathReviewSheet"],
];
let runs = 0;
for (let g = 1; g <= 5; g++) {
  for (let s = 1; s <= 20; s++) {
    for (const [name, fn] of runners) {
      const sheet = makeEl(), body = makeEl(); sheet._body = body;
      sb.window.CURRENT_GRADE = g; sb.window.SHORT_ID = `seed_${g}_${s}`;
      sb.window.__activeExamCode = String(100 + s); sb.window.location = { search: `?wid=w${g}_${s}` };
      sb.window[fn](sheet);
      checkHtml(name, g, s, body.children.map(c => c.innerHTML).join("\n"));
      runs++;
    }
  }
}
console.log(JSON.stringify({ runs, defects }));
"""


def safe_eval_arith(expr: str) -> float | None:
    try:
        node = ast.parse(expr.replace("×", "*").replace(":", "/").replace("−", "-").replace(",", "."), mode="eval")
    except SyntaxError:
        return None
    ops = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b if b else None}
    def _ev(n):
        if isinstance(n, ast.Expression): return _ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return float(n.value)
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            lv, rv = _ev(n.left), _ev(n.right)
            return None if (lv is None or rv is None) else ops[type(n.op)](lv, rv)
        return None
    return _ev(node)


def _check_math_expr(text: str, marked: str, qid: int, uname: str, add) -> None:
    if any(ch in text for ch in ("x", "y", "²", "³", "⁴", "⁵", "√", "°", "%", "phân số")):
        return
    s_num = marked.strip().replace(",", ".")
    if not re.fullmatch(r"-?\d+(?:\.\d+)?", s_num):
        return
    m = ARITH_RE.search(text)
    if not m or re.search(r"\d+\s*:\s*\d+\s*(?:phút|giờ)", text.lower()):
        return
    val = safe_eval_arith(m.group(1).strip())
    if val is not None and abs(val - float(s_num)) > 1e-6:
        add("math_arith_error", qid, uname, f"Expr '{m.group(1)}' = {val:g}, marked '{marked}' in '{text[:80]}'")


def _norm_words(text: str, strip_note: bool = False) -> collections.Counter:
    cleaned = TRAILING_NOTE_RE.sub("", text) if strip_note else text
    return collections.Counter(WORD_RE.findall(cleaned.lower()))


def audit_db(db_path: Path, is_en: bool, defects: list[dict]) -> tuple[int, int]:
    rel = str(db_path.relative_to(ROOT)).replace("\\", "/")
    con = sqlite3.connect(str(db_path))
    cur = con.cursor()
    units = cur.execute("SELECT id, book_series, unit_name FROM units").fetchall()
    unit_map = {u[0]: (u[1] or "", u[2] or "") for u in units}
    rows = cur.execute("SELECT id, unit_id, unit_name, section, payload_json FROM questions").fetchall()
    con.close()

    def add(cat: str, qid: int, uname: str, detail: str) -> None:
        defects.append({"category": cat, "db": rel, "qid": qid, "unit": uname, "detail": detail})

    tracing_by_unit: dict[int, set[tuple[str, str]]] = collections.defaultdict(set)
    matching_by_unit: dict[int, list[tuple[int, str, str, str]]] = collections.defaultdict(list)
    is_math_db = "math_" in db_path.name

    for qid, uid, uname, sec, raw in rows:
        bseries, u_title = unit_map.get(uid, ("", uname or ""))
        u_label = uname or u_title
        is_math = is_math_db or ("toán" in f"{bseries} {u_label}".lower())
        raw_str = raw or ""
        for tag in TAG_LEAKS:
            if tag in raw_str:
                add("tag_leak", qid, u_label, f"Found leaked tag '{tag}'")
        try:
            p = json.loads(raw_str)
        except Exception as exc:
            add("invalid_json", qid, u_label, f"Invalid JSON: {exc}")
            continue

        if sec == "mcq":
            stem = str(p.get("question_stem") or "").strip()
            opts, idx = p.get("options"), p.get("correct_option_index")
            if not stem:
                add("mcq_invalid", qid, u_label, "Empty question_stem")
            if not isinstance(opts, list) or len(opts) < 3:
                add("mcq_invalid", qid, u_label, f"Options count < 3: {opts}")
                continue
            if not isinstance(idx, int) or not (0 <= idx < len(opts)):
                add("mcq_invalid", qid, u_label, f"Invalid correct_option_index={idx} for len={len(opts)}")
            cleaned = [str(o or "").strip() for o in opts]
            if any(not o for o in cleaned):
                add("mcq_invalid", qid, u_label, f"Empty option in {opts}")
            keys = cleaned if "viết hoa" in stem.lower() else [o.lower() for o in cleaned]
            if len(set(keys)) != len(cleaned):
                add("mcq_dup_option", qid, u_label, f"Duplicate options: {opts}")
            for fv in [stem, *cleaned]:
                if m := BAD_TOKENS_RE.search(fv):
                    add("mcq_bad_token", qid, u_label, f"Found '{m.group(0)}' in '{fv[:80]}'")
            if is_en:
                for fn, fv in [("stem", stem)] + [(f"opt[{i}]", o) for i, o in enumerate(cleaned)]:
                    if VI_DIACRITICS_RE.search(re.sub(r"\([^)]*\)", "", fv)):
                        add("en_lang_purity", qid, u_label, f"VI diacritic in EN MCQ {fn}: '{fv[:90]}'")
            if is_math and isinstance(idx, int) and 0 <= idx < len(cleaned):
                _check_math_expr(stem, cleaned[idx], qid, u_label, add)

        elif sec == "tracing":
            w = str(p.get("word") or "").strip().lower()
            m_vi = str(p.get("meaning_vi") or "").strip().lower()
            if w and m_vi:
                tracing_by_unit[uid].add((w, m_vi))

        elif sec == "matching":
            q_txt = str(p.get("q") or p.get("left_column_word") or "").strip()
            a_txt = str(p.get("a") or p.get("right_column_match") or "").strip()
            matching_by_unit[uid].append((qid, u_label, q_txt, a_txt))
            if is_math and q_txt and a_txt:
                _check_math_expr(q_txt, a_txt, qid, u_label, add)

        elif sec == "fill":
            sent = str(p.get("sentence_with_blank") or "").strip()
            cw = str(p.get("correct_word") or "").strip()
            if not sent or ("___" not in sent and "..." not in sent and "…" not in sent):
                add("fill_invalid", qid, u_label, f"Missing sentence/blank: '{sent[:80]}'")
            if not cw:
                add("fill_invalid", qid, u_label, "Empty correct_word")

        elif sec == "scramble":
            sc = str(p.get("scrambled_text") or "").strip()
            cs = str(p.get("correct_sentence") or "").strip()
            if not sc or not cs:
                add("scramble_invalid", qid, u_label, "Empty scrambled_text or correct_sentence")
            elif _norm_words(sc, strip_note=True) != _norm_words(cs):
                add("scramble_mismatch", qid, u_label, f"Word mismatch: '{sc[:70]}' vs '{cs[:70]}'")

        elif sec == "reading":
            pt, qs = str(p.get("passage_text") or "").strip(), p.get("questions")
            if not pt:
                add("reading_invalid", qid, u_label, "Empty passage_text")
            if not isinstance(qs, list) or not qs:
                add("reading_invalid", qid, u_label, "Empty reading questions")
            else:
                for i, rq in enumerate(qs):
                    if not isinstance(rq, dict) or not str(rq.get("question") or "").strip() or not str(rq.get("answer") or "").strip():
                        add("reading_invalid", qid, u_label, f"Reading Q#{i+1} missing question or answer")

    for uid, m_list in matching_by_unit.items():
        t_set = tracing_by_unit.get(uid)
        if not t_set:
            continue
        for qid, u_label, q_txt, a_txt in m_list:
            ql, al = q_txt.lower(), a_txt.lower()
            if (ql, al) in t_set or (al, ql) in t_set:
                add("answer_spoiler", qid, u_label, f"Tracing duplicates matching: '{q_txt}' <-> '{a_txt}'")

    return len(units), len(rows)


def run_js_stress(defects: list[dict]) -> int:
    proc = subprocess.run(["node", "-e", JS_STRESS], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
    if proc.returncode != 0:
        defects.append({"category": "js_runtime_error", "db": "print_engine", "unit": "node", "detail": proc.stderr.strip()[:400]})
        return 0
    data = json.loads(proc.stdout.strip())
    defects.extend(data.get("defects", []))
    return int(data.get("runs", 0))


def main() -> int:
    defects: list[dict] = []
    en_dbs = sorted(Path(p) for p in glob.glob(str(ROOT / "databases" / "en" / "*.db")))
    vi_dbs = sorted(Path(p) for p in glob.glob(str(ROOT / "databases" / "vi" / "*.db")))
    total_units = total_questions = 0
    for db, is_en in [(d, True) for d in en_dbs] + [(d, False) for d in vi_dbs]:
        u, q = audit_db(db, is_en, defects)
        total_units += u
        total_questions += q
    js_runs = run_js_stress(defects)
    by_cat = collections.Counter(d["category"] for d in defects)
    by_db = collections.Counter(d["db"] for d in defects)
    report = {
        "total_dbs": len(en_dbs) + len(vi_dbs), "total_units": total_units,
        "total_questions": total_questions, "js_stress_runs": js_runs,
        "total_errors": len(defects), "by_category": dict(sorted(by_cat.items())),
        "by_db": dict(sorted(by_db.items())), "defects": defects,
    }
    DIST_OUT.parent.mkdir(parents=True, exist_ok=True)
    DIST_OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Audited {report['total_dbs']} DBs, {total_units} units, {total_questions} questions, {js_runs} JS runs -> {len(defects)} errors.")
    for cat, cnt in sorted(by_cat.items()):
        print(f"  - {cat}: {cnt}")
    return 1 if defects else 0


if __name__ == "__main__":
    sys.exit(main())
