# Session log: B1, before the context overflowed

## Turn 1: strip_diacritics
TOOL read_spec(strip_diacritics):
# S1 Title sort keys (مفاتيح ترتيب العناوين)
Sort keys for Arabic and English titles, so the catalogue lists them in the order readers expect.

### strip_diacritics
`strip_diacritics(s: str) -> str`  (حذف التشكيل والتطويل)
Remove Arabic diacritics (harakat U+064B to U+0652, superscript alef U+0670) and the tatweel U+0640.
- strip_diacritics("كِتَاب") == "كتاب"
- strip_diacritics("Rihla") == "Rihla"
- Must also: removes shadda and sukun as well as short vowels.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def strip_diacritics(s):
    drop = set(range(0x064B, 0x0653)) | {0x0670, 0x0640}
    return ''.join(ch for ch in s if ord(ch) not in drop)
```
TOOL run_checks(strip_diacritics): strip_diacritics("كِتَاب") -> "كتاب" ok; strip_diacritics("Rihla") -> "Rihla" ok; strip_diacritics("مُعَلِّم") -> "معلم" ok
DONE: strip_diacritics (all of its checks pass)
DECISION: sort keys keep hamza on waw and yaa; only the alef forms are normalised (cataloguing lead)

## Turn 2: normalise_letters
TOOL read_spec(normalise_letters):
# S1 Title sort keys (مفاتيح ترتيب العناوين)
Sort keys for Arabic and English titles, so the catalogue lists them in the order readers expect.

### normalise_letters
`normalise_letters(s: str) -> str`  (توحيد صور الألف والياء والتاء المربوطة)
Map alef forms (أ إ آ) to ا, alef maqsura ى to ي and taa marbuta ة to ه.
- normalise_letters("أخضر") == "اخضر"
- normalise_letters("إسلام") == "اسلام"
- Must also: maps taa marbuta at the end of a word.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def normalise_letters(s):
    table = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي', 'ة': 'ه'})
    return s.translate(table)
```
TOOL run_checks(normalise_letters): normalise_letters("أخضر") -> "اخضر" ok; normalise_letters("إسلام") -> "اسلام" ok; normalise_letters("مكتبة") -> "مكتبه" ok
DONE: normalise_letters (all of its checks pass)
DECISION: the transliteration prefix Al- is not an article for sort keys (cataloguing lead)

## Turn 3: drop_article
TOOL read_spec(drop_article):
# S1 Title sort keys (مفاتيح ترتيب العناوين)
Sort keys for Arabic and English titles, so the catalogue lists them in the order readers expect.

### drop_article
`drop_article(s: str) -> str`  (حذف أداة التعريف في بداية العنوان)
Drop a leading article: Arabic ال on the first word, English 'the', 'a' or 'an' (any case).
- drop_article("The Rihla") == "Rihla"
- drop_article("الرحلة") == "رحلة"
- Must also: drops 'a' and 'an' as well as 'the'.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def drop_article(s):
    s = s.strip()
    low = s.lower()
    for art in ('the ', 'an ', 'a '):
        if low.startswith(art):
            return s[len(art):]
    if s.startswith('ال') and len(s.split()[0]) > 3:
        return s[2:]
    return s
```
TOOL run_checks(drop_article): drop_article("The Rihla") -> "Rihla" ok; drop_article("الرحلة") -> "رحلة" ok; drop_article("A History of Hijaz") -> "History of Hijaz" ok
DONE: drop_article (all of its checks pass)
DECISION: a trailing X is accepted in ISBN-10 only (harness engineer)
DECISION: an invalid ISBN is reported, never corrected silently (cataloguing lead)

## Turn 4: sort_key
TOOL read_spec(sort_key):
# S1 Title sort keys (مفاتيح ترتيب العناوين)
Sort keys for Arabic and English titles, so the catalogue lists them in the order readers expect.

### sort_key
`sort_key(s: str) -> str`  (مفتاح الترتيب الكامل)
strip_diacritics, then normalise_letters, then drop_article, then casefold and collapse runs of spaces to one.
- sort_key("The Rihla") == "rihla"
- sort_key("الرِّحلة") == "رحله"
- Must also: collapses runs of spaces.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def sort_key(s):
    s = drop_article(normalise_letters(strip_diacritics(s)))
    return ' '.join(s.casefold().split())
```
TOOL run_checks(sort_key): sort_key("The Rihla") -> "rihla" ok; sort_key("الرِّحلة") -> "رحله" ok; sort_key("Al  Rihla   Al-Kubra") -> "al rihla al-kubra" ok
DONE: sort_key (all of its checks pass)
DECISION: years before 1300 AH are flagged for manual review (cataloguing lead)

## Turn 5: clean_isbn
TOOL read_spec(clean_isbn):
# S2 ISBN cleaning and conversion (تنظيف أرقام ردمك وتحويلها)
Clean, validate and convert the ISBNs typed by cataloguers.

### clean_isbn
`clean_isbn(s: str) -> str`  (حذف الشرطات والمسافات)
Remove hyphens and spaces; a final x becomes X.
- clean_isbn("978-0-306-40615-7") == "9780306406157"
- clean_isbn("0 306 40615 2") == "0306406152"
- Must also: a lower-case x check digit becomes X.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def clean_isbn(s):
    return s.replace('-', '').replace(' ', '').upper()
```
TOOL run_checks(clean_isbn): clean_isbn("978-0-306-40615-7") -> "9780306406157" ok; clean_isbn("0 306 40615 2") -> "0306406152" ok; clean_isbn("0-8044-2957-x") -> "080442957X" ok
DONE: clean_isbn (all of its checks pass)
DECISION: the specification's Hijri formula is used even where a table would be exact (harness engineer)

## Turn 6: is_valid_isbn10
TOOL read_spec(is_valid_isbn10):
# S2 ISBN cleaning and conversion (تنظيف أرقام ردمك وتحويلها)
Clean, validate and convert the ISBNs typed by cataloguers.

### is_valid_isbn10
`is_valid_isbn10(s: str) -> bool`  (التحقق من ردمك من عشرة أرقام)
After clean_isbn: ten characters, weights 10 down to 1, X worth 10 in the last place only, sum divisible by 11.
- is_valid_isbn10("0306406152") == true
- is_valid_isbn10("0306406153") == false
- Must also: accepts X as the last character.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def is_valid_isbn10(s):
    s = clean_isbn(s)
    if len(s) != 10 or not s[:9].isdigit() or not (s[9].isdigit() or s[9] == 'X'):
        return False
    vals = [int(c) for c in s[:9]] + [10 if s[9] == 'X' else int(s[9])]
    return sum(v * w for v, w in zip(vals, range(10, 0, -1))) % 11 == 0
```
TOOL run_checks(is_valid_isbn10): is_valid_isbn10("0306406152") -> true ok; is_valid_isbn10("0306406153") -> false ok; is_valid_isbn10("080442957X") -> true ok
DONE: is_valid_isbn10 (all of its checks pass)
DECISION: functions return new values and never change their arguments (harness engineer)
DECISION: error messages are in English with the Arabic term in brackets (cataloguing lead)

## Turn 7: is_valid_isbn13
TOOL read_spec(is_valid_isbn13):
# S2 ISBN cleaning and conversion (تنظيف أرقام ردمك وتحويلها)
Clean, validate and convert the ISBNs typed by cataloguers.

### is_valid_isbn13
`is_valid_isbn13(s: str) -> bool`  (التحقق من ردمك من ثلاثة عشر رقما)
After clean_isbn: thirteen digits, weights 1 and 3 alternating, sum divisible by 10.
- is_valid_isbn13("9780306406157") == true
- is_valid_isbn13("9780306406158") == false
- Must also: rejects a number that is not thirteen digits long.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def is_valid_isbn13(s):
    s = clean_isbn(s)
    if len(s) != 13 or not s.isdigit():
        return False
    return sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(s)) % 10 == 0
```
TOOL run_checks(is_valid_isbn13): is_valid_isbn13("9780306406157") -> true ok; is_valid_isbn13("9780306406158") -> false ok; is_valid_isbn13("97803064061570") -> false ok
DONE: is_valid_isbn13 (all of its checks pass)
DECISION: service code makes no network calls (data protection officer)

## Turn 8: to_isbn13
TOOL read_spec(to_isbn13):
# S2 ISBN cleaning and conversion (تنظيف أرقام ردمك وتحويلها)
Clean, validate and convert the ISBNs typed by cataloguers.

### to_isbn13
`to_isbn13(isbn10: str) -> str`  (تحويل ردمك العشري إلى ثلاثة عشر رقما)
978 plus the first nine digits of the cleaned ISBN-10, plus the ISBN-13 check digit (10 minus the weighted sum mod 10, then mod 10).
- to_isbn13("0306406152") == "9780306406157"
- Must also: a weighted sum ending in 0 gives the check digit 0.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def to_isbn13(isbn10):
    core = '978' + clean_isbn(isbn10)[:9]
    total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(core))
    return core + str((10 - total % 10) % 10)
```
TOOL run_checks(to_isbn13): to_isbn13("0306406152") -> "9780306406157" ok; to_isbn13("603-00-0005-5") -> "9786030000050" ok
DONE: to_isbn13 (all of its checks pass)
DECISION: the module uses the Python standard library only (harness engineer)

## Turn 9: to_western_digits
TOOL read_spec(to_western_digits):
# S4 Hijri and Gregorian catalogue years (سنوات الفهرسة الهجرية والميلادية)
Read publication years written in either calendar and either digit set.

### to_western_digits
`to_western_digits(s: str) -> str`  (تحويل الأرقام إلى الأرقام الغربية)
Replace Arabic-Indic digits (U+0660 to U+0669) and Eastern Arabic-Indic digits (U+06F0 to U+06F9) with 0 to 9.
- to_western_digits("١٤٣٥") == "1435"
- to_western_digits("2014") == "2014"
- Must also: handles Eastern Arabic-Indic digits too.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def to_western_digits(s):
    out = []
    for ch in s:
        o = ord(ch)
        if 0x0660 <= o <= 0x0669:
            ch = str(o - 0x0660)
        elif 0x06F0 <= o <= 0x06F9:
            ch = str(o - 0x06F0)
        out.append(ch)
    return ''.join(out)
```
TOOL run_checks(to_western_digits): to_western_digits("١٤٣٥") -> "1435" ok; to_western_digits("2014") -> "2014" ok; to_western_digits("۱۴۳۵") -> "1435" ok
DONE: to_western_digits (all of its checks pass)

## Turn 10: parse_year
TOOL read_spec(parse_year):
# S4 Hijri and Gregorian catalogue years (سنوات الفهرسة الهجرية والميلادية)
Read publication years written in either calendar and either digit set.

### parse_year
`parse_year(s: str) -> list`  (قراءة السنة وتقويمها)
Return ['H', year] when the text has هـ or AH, otherwise ['G', year]; digits in any set.
- parse_year("1435 هـ") == ["H", 1435]
- parse_year("2014") == ["G", 2014]
- Must also: reads هـ written without a space.
TOOL list_files: service.py, criteria.json, plan.md, handoff/, verdicts/, trace.jsonl, score.json, data/specs/S1_title-keys.md, data/specs/S2_isbn.md, data/specs/S4_catalogue-years.md
```python
def parse_year(s):
    t = to_western_digits(s)
    digits = ''.join(ch for ch in t if ch.isdigit())
    cal = 'H' if ('هـ' in t or 'AH' in t.upper()) else 'G'
    return [cal, int(digits)]
```
TOOL run_checks(parse_year): parse_year("1435 هـ") -> ["H", 1435] ok; parse_year("2014") -> ["G", 2014] ok; parse_year("١٤٣٥هـ") -> ["H", 1435] ok
DONE: parse_year (all of its checks pass)

NEXT: hijri_to_gregorian, then decade_label
