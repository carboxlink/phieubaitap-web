"""
CLEAN FOREIGN LANGUAGE SPOILERS (`scripts/clean_foreign_spoilers.py`)
=====================================================================
Loại bỏ 100% dịch nghĩa tiếng Việt trong ngoặc `(...)` và phiên âm làm lộ đáp án
trong tất cả các phần bài tập (`matching`, `mcq`, `fill`, `scramble`, `reading`)
của các môn ngoại ngữ (Tiếng Anh, Tiếng Trung, Tiếng Nhật, Tiếng Hàn).
Đối với các câu ngắn ở Tiểu học (Lớp 1–3), tự động bổ sung ngữ cảnh tiếng Anh
chuẩn xác để học sinh làm bài bằng 100% tư duy ngoại ngữ, không lộ đáp án tiếng Việt.
"""
import json
import re
from core import db_router, db_writer
from core.config import BASE_DIR

VI_CHAR_RE = re.compile(r"[àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]", re.I)
PAREN_RE = re.compile(r"\s*[（(]([^()（）]*)[)）]")
CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u1100-\u11ff]")
LATIN_RE = re.compile(r"[A-Za-z\u00c0-\u024f]")

MATCH_REPLACEMENTS = {
    "Okay! (Chạm vào tóc)": "Okay! I'm touching my hair.",
    "Sure! (Há miệng ra)": "Sure! My mouth is open.",
    "Sure! (Mở miệng ra)": "Sure! My mouth is open.",
    "All right! (Nhắm mắt lại)": "All right! My eyes are closed.",
    "OK, teacher! (Gấp sách lại)": "OK, teacher! My book is closed.",
}

ENGLISH_CLUE_SENTENCES = {
    "red": "Ripe strawberries and fire trucks are _________.",
    "green": "Fresh grass and tree leaves are _________.",
    "blue": "The clear daytime sky and the ocean are _________.",
    "black": "Coal and the night sky without stars are _________.",
    "white": "Snow and fluffy clouds in the sky are _________.",
    "yellow": "Ripe bananas and the bright sun are _________.",
    "orange": "Carrots and pumpkins are bright _________.",
    "brown": "Chocolate and tree trunks are _________.",
    "desk": "The student puts her books on the wooden _________.",
    "chair": "Please sit down on this wooden _________.",
    "crayon": "I color my drawing with a wax _________.",
    "notebook": "I write my new English words in my _________.",
    "book": "I open my English _________ and read a story.",
    "bag": "I carry my books and pencil case in my _________.",
    "school bag": "I put my notebooks inside my _________ before going to school.",
    "pen": "My teacher writes with a blue ink _________.",
    "pencil": "I draw a picture with a sharp wooden _________.",
    "pencil case": "I keep my pens, ruler, and eraser inside my _________.",
    "eraser": "I use a rubber _________ to clean my pencil mistakes.",
    "ruler": "I use a straight _________ to draw a line.",
    "mom": "She is my female parent. I love my _________.",
    "mother": "She is my female parent. I love my _________.",
    "dad": "He is my male parent. I love my _________.",
    "father": "He is my male parent. I love my _________.",
    "grandpa": "My father's father has white hair; he is my _________.",
    "grandma": "My mother's mother bakes cookies for me; she is my _________.",
    "brother": "My parents' son is my younger _________.",
    "sister": "My parents' daughter is my older _________.",
    "family": "My father, mother, sister, and I are a happy _________.",
    "happy": "He has a big smile on his face because he is _________.",
    "sad": "She is crying because she feels very _________.",
    "hungry": "My stomach is empty and I want some food; I am _________.",
    "thirsty": "After running in the sun, she wants water because she is _________.",
    "bears": "Big brown _________ love eating honey in the forest.",
    "birds": "Two little _________ are singing in the tree.",
    "hippos": "Large grey _________ love swimming in the river.",
    "crocodiles": "Long green _________ have big sharp teeth in the river.",
    "tigers": "Orange and black striped _________ live in the jungle.",
    "cats": "Cute little _________ say 'Meow' and chase mice.",
    "dogs": "Friendly _________ bark 'Woof' and wag their tails.",
    "monkeys": "Clever _________ love climbing trees and eating bananas.",
    "cat": "Meow! Meow! Look at my cute pet _________.",
    "dog": "Woof! Woof! The friendly _________ wags its tail.",
    "duck": "Quack! Quack! A yellow _________ is swimming in the pond.",
    "goat": "A white _________ with horns is eating grass near the gate.",
    "pig": "A pink _________ says 'Oink' on the farm.",
    "cow": "A black and white _________ gives us fresh milk.",
    "horse": "The cowboy rides a fast brown _________.",
    "monkey": "The funny _________ climbs up the tree to eat a banana.",
    "mouse": "A tiny grey _________ likes eating cheese.",
    "tiger": "An orange _________ with black stripes runs fast in the forest.",
    "turtle": "A slow green _________ carries a hard shell on its back.",
    "bus": "Many students ride the big yellow school _________.",
    "bike": "I ride my two-wheeled _________ in the park.",
    "motorbike": "My father wears a helmet when he rides his _________.",
    "boat": "We sail across the lake in a small wooden _________.",
    "plane": "A big white _________ flies high in the sky above the clouds.",
    "car": "My dad drives a four-wheeled _________ on the road.",
    "truck": "A heavy _________ carries goods on the highway.",
    "walk": "My school is near my house, so I _________ to school on foot.",
    "nose": "I smell sweet flowers with my _________.",
    "arms": "I can hug my mother with my two _________.",
    "arm": "I wear a watch on my left _________.",
    "fingers": "I have ten _________ on my two hands.",
    "face": "Every morning, I wash my _________ with clean water.",
    "hair": "She brushes her long black _________ every morning.",
    "hand": "I wave my _________ to say goodbye to my friends.",
    "head": "I wear a helmet to protect my _________.",
    "leg": "I kick the football with my right _________.",
    "foot": "I put a sock and a shoe on my _________.",
    "Bill": "Hello, I am a boy and my name is _________.",
    "Lucy": "Hello, I am a girl and my name is _________.",
    "Nick": "My friend _________ is a boy in class 1A.",
    "ball": "We kick a round _________ when we play football.",
    "balls": "Look at the toy box! I have six round _________.",
    "cake": "Happy birthday! Let's eat a sweet birthday _________.",
    "cup": "I drink warm tea from a small _________.",
    "apple": "A crisp red _________ grows on an orchard tree.",
    "banana": "Monkeys love peeling and eating a yellow _________.",
    "bananas": "Monkeys love eating sweet yellow _________.",
    "mango": "A ripe yellow _________ is a sweet tropical fruit.",
    "lemons": "Sour yellow _________ make delicious lemonade.",
    "hat": "I wear a sun _________ on my head at the beach.",
    "can": "He opened a cold aluminum _________ of soda.",
    "door": "Please knock on the _________ before entering the room.",
    "milk": "Cows give us fresh white _________ to drink.",
    "chips": "Crispy fried potato _________ are on the plate.",
    "bread": "My mother puts butter and jam on a slice of _________.",
    "juice": "I drink a glass of fresh orange _________.",
    "noodles": "I eat a warm bowl of beef _________ with chopsticks.",
    "nuts": "Squirrels love eating crunchy _________.",
    "cookie": "I eat a sweet chocolate chip _________ with milk.",
    "sandwich": "I put cheese and tomato between two slices of bread to make a _________.",
    "pizza": "Italian _________ with melted cheese is delicious.",
    "pasta": "Spaghetti is my favourite kind of Italian _________.",
    "popcorn": "We eat crunchy _________ when we watch a movie at the cinema.",
    "snacks": "We brought some fruit and _________ for our picnic.",
    "garden": "Beautiful red roses grow in our _________.",
    "gate": "Please close the front _________ when you leave the yard.",
    "girl": "That little _________ is wearing a pink dress.",
    "lake": "Ducks are swimming in the calm water of the _________.",
    "leaf": "A green _________ fell from the tree branch.",
    "river": "A long _________ flows from the mountain to the sea.",
    "sea": "Salty blue water covers the deep _________.",
    "seaside": "We build sandcastles at the _________ in summer.",
    "beach": "We play on the sandy _________ by the ocean.",
    "sand": "Children love building castles with wet _________ at the beach.",
    "sail": "The wind blows the white _________ of the boat.",
    "rainbow": "After the rain, a seven-colored _________ appeared in the sky.",
    "road": "Cars and buses drive along the busy _________.",
    "teddy bear": "The baby hugs a soft brown _________ when sleeping.",
    "doll": "My little sister dresses up her pretty toy _________.",
    "top": "Watch the toy _________ spin round and round on the floor!",
    "puppet": "He moves the strings to make the funny wooden _________ dance.",
    "balloon": "A light pink _________ floats up into the air.",
    "house": "My family lives in a cozy two-story _________.",
    "living room": "We sit on the sofa and watch TV in the _________.",
    "bedroom": "I sleep in my comfortable bed in the _________.",
    "kitchen": "My mother cooks delicious dinner in the _________.",
    "circle": "A round coin and a wheel have the shape of a _________.",
    "square": "A shape with four equal sides and four right angles is a _________.",
    "rectangle": "A door has four corners with two long sides; it is a _________.",
    "triangle": "A shape with three sides and three corners is a _________.",
    "swim": "Fish and ducks can _________ in the water.",
    "sing": "We love to _________ a happy song in music class.",
    "run": "Athletes _________ very fast in the 100-meter race.",
    "hop": "Rabbits and kangaroos _________ on their strong legs.",
    "draw": "I use colored pencils to _________ a picture of my house.",
    "spell": "How do you _________ your name? - M-I-N-H.",
    "read": "I borrow storybooks from the library to _________.",
    "speak": "We practice how to _________ English every day.",
    "zoo": "We can see lions, giraffes, and elephants at the _________.",
    "park": "Children fly kites on the green grass in the _________.",
    "playground": "Students play on the swings and slide in the school _________.",
    "Monday": "_________ is the first school day of the week after Sunday.",
    "Thursday": "_________ comes right after Wednesday and before Friday.",
    "Fridays": "We have Music and Art at the end of the school week on _________.",
    "Sundays": "We do not go to school on weekends; we rest on _________.",
    "eleven": "Ten plus one equals _________.",
    "twelve": "Ten plus two equals _________.",
    "thirteen": "Ten plus three equals _________.",
    "fifteen": "Ten plus five equals _________.",
    "soccer": "Eleven players on each team kick a ball to score a goal in _________.",
    "hide and seek": "One child closes their eyes and counts to ten while others hide in _________.",
    "buildings": "Our large school campus has three modern classroom _________.",
    "building": "The school library is on the second floor of the main _________.",
    "mountains": "High rocky _________ are covered with mist in the morning.",
    "village": "My grandparents live in a quiet rural _________ in the countryside.",
    "city": "Hanoi is a big, busy capital _________ with many tall buildings.",
    "town": "Our market is in the center of a small _________.",
    "computer": "We learn how to type and use the Internet in the _________ room.",
}


def strip_foreign_paren(text: str, is_cjk: bool) -> str:
    s = str(text or "")
    for k, v in MATCH_REPLACEMENTS.items():
        if k in s:
            s = s.replace(k, v)
    if "(" not in s and "（" not in s:
        return s

    def _repl(m):
        inner = m.group(1).strip()
        if VI_CHAR_RE.search(inner):
            return ""
        if is_cjk and LATIN_RE.search(inner) and not CJK_RE.search(inner) and not re.match(r"^[A-Da-d]$", inner):
            return ""
        return m.group(0)

    out = PAREN_RE.sub(_repl, s)
    out = re.sub(r"\s+([.!?。！？,，])", r"\1", out)
    out = re.sub(r"([。！？.!?])\s*\.", r"\1", out)
    return re.sub(r"\s{2,}", " ", out).strip()


def clean_unit_pool(book: str, pool: dict) -> dict:
    if any(x in book for x in ("Tiếng Việt", "Tiền Tiểu Học", "Toán")):
        return pool
    is_cjk = any(x in book for x in ("Trung", "HSK", "Nhật", "Minna", "Hàn", "TOPIK"))

    for m in pool.get("matching_pool", []):
        m["q"] = strip_foreign_paren(m.get("q", ""), is_cjk)
        m["a"] = strip_foreign_paren(m.get("a", ""), is_cjk)

    for q in pool.get("mcq_pool", []):
        raw_stem = q.get("question_stem", "")
        opts = [strip_foreign_paren(o, is_cjk) for o in q.get("options", [])]
        q["options"] = opts
        c_idx = int(q.get("correct_option_index", 0) or 0)
        ans = opts[c_idx].strip() if 0 <= c_idx < len(opts) else ""
        cleaned_stem = strip_foreign_paren(raw_stem, is_cjk)
        if not is_cjk and ans in ENGLISH_CLUE_SENTENCES and len(cleaned_stem.split()) <= 5:
            q["question_stem"] = ENGLISH_CLUE_SENTENCES[ans].replace("_________", "______")
        else:
            q["question_stem"] = cleaned_stem

    # Check if fill_pool has duplicate stems after stripping
    raw_fills = pool.get("fill_pool", [])
    stripped_stems = [strip_foreign_paren(f.get("sentence_with_blank", ""), is_cjk) for f in raw_fills]
    stem_counts = {}
    for st in stripped_stems:
        stem_counts[st] = stem_counts.get(st, 0) + 1

    for f, st in zip(raw_fills, stripped_stems):
        ans = str(f.get("correct_word", "")).strip()
        if not is_cjk and (stem_counts.get(st, 0) > 1 or len(st.split()) <= 5) and ans in ENGLISH_CLUE_SENTENCES:
            f["sentence_with_blank"] = ENGLISH_CLUE_SENTENCES[ans]
        else:
            f["sentence_with_blank"] = st

    for s in pool.get("scramble_pool", []):
        s["scrambled_text"] = strip_foreign_paren(s.get("scrambled_text", ""), is_cjk)
        s["correct_sentence"] = strip_foreign_paren(s.get("correct_sentence", ""), is_cjk)

    for r in pool.get("reading_pool", []):
        r["passage_text"] = strip_foreign_paren(r.get("passage_text", ""), is_cjk)
        for rq in r.get("questions", []):
            rq["question"] = strip_foreign_paren(rq.get("question", ""), is_cjk)
            rq["answer"] = strip_foreign_paren(rq.get("answer", ""), is_cjk)

    return pool


def main():
    for spec in db_router.built_shards():
        con = db_writer.connect_rw(spec)
        try:
            with con:
                rows = con.execute("SELECT id, book_series, level, unit_name, question_count FROM units").fetchall()
                for r in rows:
                    c_book = db_router.canonical_book_name(r["book_series"], r["level"])
                    if c_book != r["book_series"]:
                        dup = con.execute(
                            "SELECT id, question_count FROM units WHERE book_series=? AND level=? AND unit_name=?",
                            (c_book, r["level"], r["unit_name"]),
                        ).fetchone()
                        if dup:
                            del_id = r["id"] if dup["question_count"] >= r["question_count"] else dup["id"]
                            con.execute("DELETE FROM questions WHERE unit_id=?", (del_id,))
                            con.execute("DELETE FROM units WHERE id=?", (del_id,))
                            if del_id == dup["id"]:
                                con.execute("UPDATE units SET book_series=? WHERE id=?", (c_book, r["id"]))
                        else:
                            con.execute("UPDATE units SET book_series=? WHERE id=?", (c_book, r["id"]))
        finally:
            con.close()
    db_router.invalidate_cache()

    pool_all = db_router.export_pool()
    updated_units = 0
    for key, p in pool_all.items():
        book, lv, unit = key.split("|", 2)
        if any(x in book for x in ("Tiếng Việt", "Tiền Tiểu Học", "Toán")):
            continue
        clean_p = clean_unit_pool(book, p)
        db_writer.upsert_unit(book, int(lv), unit, clean_p, backup=False)
        updated_units += 1

    qpool_path = BASE_DIR / "data" / "question_pool.json"
    if qpool_path.exists():
        exported = db_router.export_pool()
        qpool_path.write_text(json.dumps(exported, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Cleaned foreign language spoilers across {updated_units} units in all Sharded Databases!")


if __name__ == "__main__":
    main()
