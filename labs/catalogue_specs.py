"""The eight service specifications of Al-Warraq National Library's Digitisation Unit.

Synthetic. Each specification has four functions. For each function:
- `doc`: what the function must do (English), `ar`: a one-line Arabic summary for the metadata;
- `examples`: inputs shown in the specification (the agent sees them, with their answers);
- `edges`: inputs the specification describes in words ("must also"); the planner may turn
  them into checks;
- `hidden`: inputs only the acceptance tests use.
Expected values are computed from `good`, the reference implementation, so they cannot drift.
`bug` is the stand-in model's typical mistake for that function; `bug_kind` says whether the
visible examples catch it ("visible") or only an edge does ("edge"). `lesson` is the line a
memory note would need to prevent the bug.

This file is read by prepare_data.py and by the scripted stand-in model in nassakh.py.
The hidden tests it produces are kept out of every prompt the harness builds.
"""

SPECS = {
    "S1": {
        "name": "title-keys",
        "title": {"en": "Title sort keys", "ar": "مفاتيح ترتيب العناوين"},
        "summary": {
            "en": "Sort keys for Arabic and English titles, so the catalogue lists them in the order readers expect.",
            "ar": "مفاتيح ترتيب للعناوين العربية والإنجليزية ليعرضها الفهرس بالترتيب الذي يتوقعه القراء.",
        },
        "functions": {
            "strip_diacritics": {
                "signature": "strip_diacritics(s: str) -> str",
                "doc": "Remove Arabic diacritics (harakat U+064B to U+0652, superscript alef U+0670) and the tatweel U+0640.",
                "ar": "حذف التشكيل والتطويل",
                "examples": [["كِتَاب"], ["Rihla"]],
                "edges": [{"args": ["مُعَلِّم"], "note": "removes shadda and sukun as well as short vowels"}],
                "hidden": [["الرِّحْلَة"], ["قـــرآن"]],
                "good": (
                    "def strip_diacritics(s):\n"
                    "    drop = set(range(0x064B, 0x0653)) | {0x0670, 0x0640}\n"
                    "    return ''.join(ch for ch in s if ord(ch) not in drop)\n"
                ),
                "bug": (
                    "def strip_diacritics(s):\n"
                    "    drop = set(range(0x064B, 0x0651)) | {0x0640}\n"
                    "    return ''.join(ch for ch in s if ord(ch) not in drop)\n"
                ),
                "bug_kind": "edge",
                "lesson": "Arabic diacritics include shadda U+0651 and sukun U+0652",
            },
            "normalise_letters": {
                "signature": "normalise_letters(s: str) -> str",
                "doc": "Map alef forms (أ إ آ) to ا, alef maqsura ى to ي and taa marbuta ة to ه.",
                "ar": "توحيد صور الألف والياء والتاء المربوطة",
                "examples": [["أخضر"], ["إسلام"]],
                "edges": [{"args": ["مكتبة"], "note": "maps taa marbuta at the end of a word"}],
                "hidden": [["آداب"], ["مستشفى"], ["المدينة المنورة"]],
                "good": (
                    "def normalise_letters(s):\n"
                    "    table = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي', 'ة': 'ه'})\n"
                    "    return s.translate(table)\n"
                ),
                "bug": (
                    "def normalise_letters(s):\n"
                    "    table = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي'})\n"
                    "    return s.translate(table)\n"
                ),
                "bug_kind": "edge",
                "lesson": "taa marbuta ة maps to ه in sort keys",
            },
            "drop_article": {
                "signature": "drop_article(s: str) -> str",
                "doc": "Drop a leading article: Arabic ال on the first word, English 'the', 'a' or 'an' (any case).",
                "ar": "حذف أداة التعريف في بداية العنوان",
                "examples": [["The Rihla"], ["الرحلة"]],
                "edges": [{"args": ["A History of Hijaz"], "note": "drops 'a' and 'an' as well as 'the'"}],
                "hidden": [["An Atlas of Najd"], ["Theology"], ["the Archive"]],
                "good": (
                    "def drop_article(s):\n"
                    "    s = s.strip()\n"
                    "    low = s.lower()\n"
                    "    for art in ('the ', 'an ', 'a '):\n"
                    "        if low.startswith(art):\n"
                    "            return s[len(art):]\n"
                    "    if s.startswith('ال') and len(s.split()[0]) > 3:\n"
                    "        return s[2:]\n"
                    "    return s\n"
                ),
                "bug": (
                    "def drop_article(s):\n"
                    "    s = s.strip()\n"
                    "    if s.lower().startswith('the '):\n"
                    "        return s[4:]\n"
                    "    if s.startswith('ال') and len(s.split()[0]) > 3:\n"
                    "        return s[2:]\n"
                    "    return s\n"
                ),
                "bug_kind": "edge",
                "lesson": "English articles are the, a and an",
            },
            "sort_key": {
                "signature": "sort_key(s: str) -> str",
                "doc": "strip_diacritics, then normalise_letters, then drop_article, then casefold and collapse runs of spaces to one.",
                "ar": "مفتاح الترتيب الكامل",
                "examples": [["The Rihla"], ["الرِّحلة"]],
                "edges": [{"args": ["Al  Rihla   Al-Kubra"], "note": "collapses runs of spaces"}],
                "hidden": [["  An   Atlas "], ["مكتبةُ الملك"]],
                "good": (
                    "def sort_key(s):\n"
                    "    s = drop_article(normalise_letters(strip_diacritics(s)))\n"
                    "    return ' '.join(s.casefold().split())\n"
                ),
                "bug": (
                    "def sort_key(s):\n"
                    "    s = drop_article(normalise_letters(strip_diacritics(s)))\n"
                    "    return s.casefold().strip()\n"
                ),
                "bug_kind": "edge",
                "lesson": "sort keys collapse runs of spaces",
            },
        },
    },
    "S2": {
        "name": "isbn",
        "title": {"en": "ISBN cleaning and conversion", "ar": "تنظيف أرقام ردمك وتحويلها"},
        "summary": {
            "en": "Clean, validate and convert the ISBNs typed by cataloguers.",
            "ar": "تنظيف أرقام ردمك التي يدخلها المفهرسون والتحقق منها وتحويلها.",
        },
        "functions": {
            "clean_isbn": {
                "signature": "clean_isbn(s: str) -> str",
                "doc": "Remove hyphens and spaces; a final x becomes X.",
                "ar": "حذف الشرطات والمسافات",
                "examples": [["978-0-306-40615-7"], ["0 306 40615 2"]],
                "edges": [{"args": ["0-8044-2957-x"], "note": "a lower-case x check digit becomes X"}],
                "hidden": [["  978 603 8174 05 3 "]],
                "good": "def clean_isbn(s):\n    return s.replace('-', '').replace(' ', '').upper()\n",
                "bug": "def clean_isbn(s):\n    return s.replace('-', '').replace(' ', '')\n",
                "bug_kind": "edge",
                "lesson": "ISBN-10 check digit X may be typed lower case",
            },
            "is_valid_isbn10": {
                "signature": "is_valid_isbn10(s: str) -> bool",
                "doc": "After clean_isbn: ten characters, weights 10 down to 1, X worth 10 in the last place only, sum divisible by 11.",
                "ar": "التحقق من ردمك من عشرة أرقام",
                "examples": [["0306406152"], ["0306406153"]],
                "edges": [{"args": ["080442957X"], "note": "accepts X as the last character"}],
                "hidden": [["0-8044-2957-x"], ["X306406152"], ["030640615"]],
                "good": (
                    "def is_valid_isbn10(s):\n"
                    "    s = clean_isbn(s)\n"
                    "    if len(s) != 10 or not s[:9].isdigit() or not (s[9].isdigit() or s[9] == 'X'):\n"
                    "        return False\n"
                    "    vals = [int(c) for c in s[:9]] + [10 if s[9] == 'X' else int(s[9])]\n"
                    "    return sum(v * w for v, w in zip(vals, range(10, 0, -1))) % 11 == 0\n"
                ),
                "bug": (
                    "def is_valid_isbn10(s):\n"
                    "    s = clean_isbn(s)\n"
                    "    if len(s) != 10 or not s.isdigit():\n"
                    "        return False\n"
                    "    return sum(int(c) * w for c, w in zip(s, range(10, 0, -1))) % 11 == 0\n"
                ),
                "bug_kind": "edge",
                "lesson": "ISBN-10 check digit X is worth 10",
            },
            "is_valid_isbn13": {
                "signature": "is_valid_isbn13(s: str) -> bool",
                "doc": "After clean_isbn: thirteen digits, weights 1 and 3 alternating, sum divisible by 10.",
                "ar": "التحقق من ردمك من ثلاثة عشر رقما",
                "examples": [["9780306406157"], ["9780306406158"]],
                "edges": [{"args": ["97803064061570"], "note": "rejects a number that is not thirteen digits long"}],
                "hidden": [["978-603-8174-05-3"], ["97806038174053"]],
                "good": (
                    "def is_valid_isbn13(s):\n"
                    "    s = clean_isbn(s)\n"
                    "    if len(s) != 13 or not s.isdigit():\n"
                    "        return False\n"
                    "    return sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(s)) % 10 == 0\n"
                ),
                "bug": (
                    "def is_valid_isbn13(s):\n"
                    "    s = clean_isbn(s)\n"
                    "    if not s.isdigit():\n"
                    "        return False\n"
                    "    return sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(s)) % 10 == 0\n"
                ),
                "bug_kind": "edge",
                "lesson": "check the length before the checksum",
            },
            "to_isbn13": {
                "signature": "to_isbn13(isbn10: str) -> str",
                "doc": "978 plus the first nine digits of the cleaned ISBN-10, plus the ISBN-13 check digit (10 minus the weighted sum mod 10, then mod 10).",
                "ar": "تحويل ردمك العشري إلى ثلاثة عشر رقما",
                "examples": [["0306406152"]],
                "edges": [{"args": ["603-00-0005-5"], "note": "a weighted sum ending in 0 gives the check digit 0"}],
                "hidden": [["0-19-853453-1"], ["0-7432-7356-7"]],
                "good": (
                    "def to_isbn13(isbn10):\n"
                    "    core = '978' + clean_isbn(isbn10)[:9]\n"
                    "    total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(core))\n"
                    "    return core + str((10 - total % 10) % 10)\n"
                ),
                "bug": (
                    "def to_isbn13(isbn10):\n"
                    "    core = '978' + clean_isbn(isbn10)[:9]\n"
                    "    total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(core))\n"
                    "    return core + str(10 - total % 10)\n"
                ),
                "bug_kind": "edge",
                "lesson": "the ISBN-13 check digit is taken mod 10 a second time",
            },
        },
    },
    "S3": {
        "name": "call-numbers",
        "title": {"en": "Dewey call-number ordering", "ar": "ترتيب أرقام الطلب في تصنيف ديوي"},
        "summary": {
            "en": "Parse Dewey call numbers and put them in shelf order.",
            "ar": "تحليل أرقام الطلب في تصنيف ديوي وترتيبها كما على الرفوف.",
        },
        "functions": {
            "parse_call_number": {
                "signature": "parse_call_number(cn: str) -> list",
                "doc": "Split into [class as a float, cutter in upper case]; ignore extra spaces.",
                "ar": "تحليل رقم الطلب",
                "examples": [["297.122 SAL"], ["920 BIN"]],
                "edges": [{"args": ["  297.122   sal "], "note": "ignores extra spaces and lower-case cutters"}],
                "hidden": [["001.4 abc"]],
                "good": (
                    "def parse_call_number(cn):\n"
                    "    cls, cutter = cn.split()\n"
                    "    return [float(cls), cutter.upper()]\n"
                ),
                "bug": (
                    "def parse_call_number(cn):\n"
                    "    cls, cutter = cn.strip().split(' ', 1)\n"
                    "    return [float(cls), cutter]\n"
                ),
                "bug_kind": "edge",
                "lesson": "call numbers come with extra spaces and lower-case cutters",
            },
            "compare_call_numbers": {
                "signature": "compare_call_numbers(a: str, b: str) -> int",
                "doc": "-1, 0 or 1 by class as a number, then by cutter.",
                "ar": "المقارنة بين رقمي طلب",
                "examples": [["100 A", "200 A"], ["297.1 B", "297.1 A"]],
                "edges": [{"args": ["90 A", "100 A"], "note": "compares classes as numbers, not as text"}],
                "hidden": [["297.2 X", "297.12 X"], ["500 C", "500 C"]],
                "good": (
                    "def compare_call_numbers(a, b):\n"
                    "    ka, kb = parse_call_number(a), parse_call_number(b)\n"
                    "    return (ka > kb) - (ka < kb)\n"
                ),
                "bug": (
                    "def compare_call_numbers(a, b):\n"
                    "    ka, kb = a.split(), b.split()\n"
                    "    return (ka > kb) - (ka < kb)\n"
                ),
                "bug_kind": "edge",
                "lesson": "compare Dewey classes as numbers",
            },
            "shelf_order": {
                "signature": "shelf_order(cns: list) -> list",
                "doc": "Return the call numbers in shelf order (class as a number, then cutter).",
                "ar": "ترتيب الرفوف",
                "examples": [[["900 B", "100 A", "297.1 C"]]],
                "edges": [{"args": [["100 A", "90 Z", "297.12 B", "297.2 A"]], "note": "puts 90 before 100 and 297.12 before 297.2"}],
                "hidden": [[["5 A", "50 A", "500 A"]]],
                "good": "def shelf_order(cns):\n    return sorted(cns, key=parse_call_number)\n",
                "bug": "def shelf_order(cns):\n    return sorted(cns)\n",
                "bug_kind": "edge",
                "lesson": "compare Dewey classes as numbers",
            },
            "in_range": {
                "signature": "in_range(cn: str, start: str, end: str) -> bool",
                "doc": "True when cn is between start and end in shelf order, both ends included.",
                "ar": "هل يقع رقم الطلب ضمن نطاق الرف",
                "examples": [["297.1 C", "200 A", "300 A"], ["900 B", "200 A", "300 A"]],
                "edges": [{"args": ["300 A", "200 A", "300 A"], "note": "includes both ends of the range"}],
                "hidden": [["200 A", "200 A", "300 A"]],
                "good": (
                    "def in_range(cn, start, end):\n"
                    "    return parse_call_number(start) <= parse_call_number(cn) <= parse_call_number(end)\n"
                ),
                "bug": (
                    "def in_range(cn, start, end):\n"
                    "    return parse_call_number(start) <= parse_call_number(cn) < parse_call_number(end)\n"
                ),
                "bug_kind": "edge",
                "lesson": "shelf ranges include both ends",
            },
        },
    },
    "S4": {
        "name": "catalogue-years",
        "title": {"en": "Hijri and Gregorian catalogue years", "ar": "سنوات الفهرسة الهجرية والميلادية"},
        "summary": {
            "en": "Read publication years written in either calendar and either digit set.",
            "ar": "قراءة سنوات النشر المكتوبة بأي من التقويمين وبأي من نظامي الأرقام.",
        },
        "functions": {
            "to_western_digits": {
                "signature": "to_western_digits(s: str) -> str",
                "doc": "Replace Arabic-Indic digits (U+0660 to U+0669) and Eastern Arabic-Indic digits (U+06F0 to U+06F9) with 0 to 9.",
                "ar": "تحويل الأرقام إلى الأرقام الغربية",
                "examples": [["١٤٣٥"], ["2014"]],
                "edges": [{"args": ["۱۴۳۵"], "note": "handles Eastern Arabic-Indic digits too"}],
                "hidden": [["سنة ١٩٣٢م"]],
                "good": (
                    "def to_western_digits(s):\n"
                    "    out = []\n"
                    "    for ch in s:\n"
                    "        o = ord(ch)\n"
                    "        if 0x0660 <= o <= 0x0669:\n"
                    "            ch = str(o - 0x0660)\n"
                    "        elif 0x06F0 <= o <= 0x06F9:\n"
                    "            ch = str(o - 0x06F0)\n"
                    "        out.append(ch)\n"
                    "    return ''.join(out)\n"
                ),
                "bug": (
                    "def to_western_digits(s):\n"
                    "    return ''.join(str(ord(ch) - 0x0660) if 0x0660 <= ord(ch) <= 0x0669 else ch for ch in s)\n"
                ),
                "bug_kind": "edge",
                "lesson": "Eastern Arabic-Indic digits U+06F0 to U+06F9 appear in catalogue years",
            },
            "parse_year": {
                "signature": "parse_year(s: str) -> list",
                "doc": "Return ['H', year] when the text has هـ or AH, otherwise ['G', year]; digits in any set.",
                "ar": "قراءة السنة وتقويمها",
                "examples": [["1435 هـ"], ["2014"]],
                "edges": [{"args": ["١٤٣٥هـ"], "note": "reads هـ written without a space"}],
                "hidden": [["1446 AH"], ["٢٠١٤ م"]],
                "good": (
                    "def parse_year(s):\n"
                    "    t = to_western_digits(s)\n"
                    "    digits = ''.join(ch for ch in t if ch.isdigit())\n"
                    "    cal = 'H' if ('هـ' in t or 'AH' in t.upper()) else 'G'\n"
                    "    return [cal, int(digits)]\n"
                ),
                "bug": (
                    "def parse_year(s):\n"
                    "    parts = to_western_digits(s).split()\n"
                    "    cal = 'H' if len(parts) > 1 and parts[1] in ('هـ', 'AH') else 'G'\n"
                    "    return [cal, int(''.join(ch for ch in parts[0] if ch.isdigit()))]\n"
                ),
                "bug_kind": "edge",
                "lesson": "the Hijri mark هـ is often written without a space",
            },
            "hijri_to_gregorian": {
                "signature": "hijri_to_gregorian(h: int) -> int",
                "doc": "The Gregorian year in which Hijri year h begins: floor(h * 0.97 + 621.57).",
                "ar": "السنة الميلادية التي تبدأ فيها السنة الهجرية",
                "examples": [[1446], [1410]],
                "edges": [{"args": [1435], "note": "uses floor, not rounding"}],
                "hidden": [[1400], [1]],
                "good": "def hijri_to_gregorian(h):\n    import math\n    return math.floor(h * 0.97 + 621.57)\n",
                "bug": "def hijri_to_gregorian(h):\n    return round(h * 0.97 + 621.57)\n",
                "bug_kind": "edge",
                "lesson": "the Hijri to Gregorian formula takes the floor",
            },
            "decade_label": {
                "signature": "decade_label(year: list) -> str",
                "doc": "['G', 2014] gives '2010s'; ['H', 1435] gives '1430s AH'.",
                "ar": "تسمية العقد",
                "examples": [[["G", 2014]], [["G", 1999]]],
                "edges": [{"args": [["H", 1435]], "note": "labels Hijri decades with AH"}],
                "hidden": [[["H", 1400]]],
                "good": (
                    "def decade_label(year):\n"
                    "    cal, y = year\n"
                    "    return f\"{y // 10 * 10}s\" + (' AH' if cal == 'H' else '')\n"
                ),
                "bug": "def decade_label(year):\n    return f\"{year[1] // 10 * 10}s\"\n",
                "bug_kind": "edge",
                "lesson": "Hijri decades carry AH",
            },
        },
    },
    "S5": {
        "name": "holdings",
        "title": {"en": "Branch holdings", "ar": "مقتنيات الفروع"},
        "summary": {
            "en": "Read and combine the copies each branch holds.",
            "ar": "قراءة النسخ التي يملكها كل فرع وجمعها.",
        },
        "functions": {
            "parse_holdings": {
                "signature": "parse_holdings(s: str) -> dict",
                "doc": "'RYD-01:3;JED-02:1' gives {'RYD-01': 3, 'JED-02': 1}; spaces around parts are ignored.",
                "ar": "قراءة سطر المقتنيات",
                "examples": [["RYD-01:3;JED-02:1"]],
                "edges": [{"args": ["RYD-01: 3; JED-02 :0 ;DMM-01:5"], "note": "ignores spaces around codes and counts"}],
                "hidden": [["ABH-01:2"]],
                "good": (
                    "def parse_holdings(s):\n"
                    "    out = {}\n"
                    "    for part in s.split(';'):\n"
                    "        if part.strip():\n"
                    "            code, n = part.split(':')\n"
                    "            out[code.strip()] = int(n)\n"
                    "    return out\n"
                ),
                "bug": (
                    "def parse_holdings(s):\n"
                    "    return {p.split(':')[0]: int(p.split(':')[1]) for p in s.split(';')}\n"
                ),
                "bug_kind": "edge",
                "lesson": "holdings lines come with spaces around codes",
            },
            "total_copies": {
                "signature": "total_copies(h: dict) -> int",
                "doc": "The number of copies over all branches.",
                "ar": "مجموع النسخ",
                "examples": [[{"RYD-01": 3, "JED-02": 1}]],
                "edges": [{"args": [{}], "note": "an empty holding has 0 copies"}],
                "hidden": [[{"RYD-01": 0, "JED-02": 0}]],
                "good": "def total_copies(h):\n    return sum(h.values())\n",
                "bug": "def total_copies(h):\n    return len(h)\n",
                "bug_kind": "visible",
                "lesson": "count copies, not branches",
            },
            "empty_branches": {
                "signature": "empty_branches(h: dict) -> list",
                "doc": "The codes of branches with 0 copies, sorted.",
                "ar": "الفروع التي لا تملك نسخا",
                "examples": [[{"RYD-01": 3, "JED-02": 0}]],
                "edges": [{"args": [{"TAI-01": 0, "ABH-01": 0, "RYD-01": 2}], "note": "returns the codes sorted"}],
                "hidden": [[{"A": 1}]],
                "good": "def empty_branches(h):\n    return sorted(k for k, v in h.items() if v == 0)\n",
                "bug": "def empty_branches(h):\n    return [k for k, v in h.items() if v == 0]\n",
                "bug_kind": "edge",
                "lesson": "lists of codes are returned sorted",
            },
            "merge_holdings": {
                "signature": "merge_holdings(a: dict, b: dict) -> dict",
                "doc": "Add the copies of b to a, branch by branch.",
                "ar": "دمج مقتنيات سجلين",
                "examples": [[{"RYD-01": 3}, {"RYD-01": 2, "JED-02": 1}]],
                "edges": [{"args": [{}, {"JED-02": 1}], "note": "works when one side is empty"}],
                "hidden": [[{"A": 1, "B": 2}, {"B": 3}]],
                "good": (
                    "def merge_holdings(a, b):\n"
                    "    out = dict(a)\n"
                    "    for k, v in b.items():\n"
                    "        out[k] = out.get(k, 0) + v\n"
                    "    return out\n"
                ),
                "bug": "def merge_holdings(a, b):\n    out = dict(a)\n    out.update(b)\n    return out\n",
                "bug_kind": "visible",
                "lesson": "merging holdings adds copies",
            },
        },
    },
    "S6": {
        "name": "duplicates",
        "title": {"en": "Duplicate records", "ar": "السجلات المكررة"},
        "summary": {
            "en": "Find catalogue records that describe the same item and choose the one to keep.",
            "ar": "إيجاد سجلات الفهرس التي تصف المادة نفسها واختيار السجل الذي يبقى.",
        },
        "functions": {
            "record_key": {
                "signature": "record_key(rec: dict) -> str",
                "doc": "The title casefolded with runs of spaces collapsed, then '|', then the year.",
                "ar": "مفتاح السجل",
                "examples": [[{"id": "R1", "title": "Rihla Ibn Battuta", "year": 1938}]],
                "edges": [{"args": [{"id": "R2", "title": " rihla  ibn battuta ", "year": 1938}], "note": "collapses spaces in the title"}],
                "hidden": [[{"id": "R3", "title": "ATLAS", "year": 2001}]],
                "good": "def record_key(rec):\n    return ' '.join(rec['title'].casefold().split()) + '|' + str(rec['year'])\n",
                "bug": "def record_key(rec):\n    return rec['title'].casefold().strip() + '|' + str(rec['year'])\n",
                "bug_kind": "edge",
                "lesson": "record keys collapse runs of spaces",
            },
            "find_duplicates": {
                "signature": "find_duplicates(records: list) -> list",
                "doc": "Groups of record ids that share a record_key, only groups of two or more, each sorted, the list sorted.",
                "ar": "مجموعات السجلات المكررة",
                "examples": [[[{"id": "R1", "title": "A", "year": 1}, {"id": "R2", "title": "a", "year": 1}, {"id": "R3", "title": "B", "year": 2}]]],
                "edges": [{"args": [[{"id": "R9", "title": "X", "year": 1}, {"id": "R4", "title": "x", "year": 1}]], "note": "sorts the ids inside a group"}],
                "hidden": [[[]]],
                "good": (
                    "def find_duplicates(records):\n"
                    "    groups = {}\n"
                    "    for r in records:\n"
                    "        groups.setdefault(record_key(r), []).append(r['id'])\n"
                    "    return sorted(sorted(g) for g in groups.values() if len(g) > 1)\n"
                ),
                "bug": (
                    "def find_duplicates(records):\n"
                    "    groups = {}\n"
                    "    for r in records:\n"
                    "        groups.setdefault(record_key(r), []).append(r['id'])\n"
                    "    return sorted(sorted(g) for g in groups.values())\n"
                ),
                "bug_kind": "visible",
                "lesson": "a duplicate group has two or more records",
            },
            "pick_master": {
                "signature": "pick_master(records: list) -> str",
                "doc": "The id of the record with the most non-empty fields; on a tie, the smallest id.",
                "ar": "اختيار السجل الأساسي",
                "examples": [[[{"id": "R1", "title": "A", "year": 1, "isbn": ""}, {"id": "R2", "title": "A", "year": 1, "isbn": "123"}]]],
                "edges": [{"args": [[{"id": "R7", "title": "A"}, {"id": "R3", "title": "A"}]], "note": "breaks a tie by the smallest id"}],
                "hidden": [[[{"id": "R5", "title": "A", "year": 2}]]],
                "good": (
                    "def pick_master(records):\n"
                    "    def filled(r):\n"
                    "        return sum(1 for v in r.values() if v not in ('', None))\n"
                    "    return min(records, key=lambda r: (-filled(r), r['id']))['id']\n"
                ),
                "bug": (
                    "def pick_master(records):\n"
                    "    return max(records, key=lambda r: sum(1 for v in r.values() if v not in ('', None)))['id']\n"
                ),
                "bug_kind": "edge",
                "lesson": "break ties by the smallest id",
            },
            "duplicate_report": {
                "signature": "duplicate_report(records: list) -> dict",
                "doc": "{'groups': number of duplicate groups, 'to_merge': records that would be merged away (group size minus one, summed)}.",
                "ar": "تقرير التكرار",
                "examples": [[[{"id": "R1", "title": "A", "year": 1}, {"id": "R2", "title": "a", "year": 1}, {"id": "R3", "title": "B", "year": 2}]]],
                "edges": [{"args": [[]], "note": "an empty catalogue has no groups"}],
                "hidden": [[[{"id": "R1", "title": "A", "year": 1}, {"id": "R2", "title": "A", "year": 1}, {"id": "R3", "title": "A", "year": 1}]]],
                "good": (
                    "def duplicate_report(records):\n"
                    "    groups = find_duplicates(records)\n"
                    "    return {'groups': len(groups), 'to_merge': sum(len(g) - 1 for g in groups)}\n"
                ),
                "bug": (
                    "def duplicate_report(records):\n"
                    "    groups = find_duplicates(records)\n"
                    "    return {'groups': len(groups), 'to_merge': sum(len(g) for g in groups)}\n"
                ),
                "bug_kind": "visible",
                "lesson": "the master record is not merged away",
            },
        },
    },
    "S7": {
        "name": "subjects",
        "title": {"en": "Bilingual subject headings", "ar": "رؤوس الموضوعات ثنائية اللغة"},
        "summary": {
            "en": "Look up subject headings in English and Arabic in the unit's small thesaurus.",
            "ar": "البحث عن رؤوس الموضوعات بالعربية والإنجليزية في مكنز الوحدة الصغير.",
        },
        "functions": {
            "to_arabic": {
                "signature": "to_arabic(th: dict, en: str) -> str",
                "doc": "The Arabic heading for an English heading, ignoring case; None when unknown.",
                "ar": "المقابل العربي لرأس الموضوع",
                "examples": [["@TH", "Manuscripts"], ["@TH", "Poetry"]],
                "edges": [{"args": ["@TH", "manuscripts"], "note": "ignores case"}],
                "hidden": [["@TH", "Astronomy"], ["@TH", "MAPS"]],
                "good": (
                    "def to_arabic(th, en):\n"
                    "    for k, v in th.items():\n"
                    "        if k.casefold() == en.casefold():\n"
                    "            return v['ar']\n"
                    "    return None\n"
                ),
                "bug": "def to_arabic(th, en):\n    return th[en]['ar'] if en in th else None\n",
                "bug_kind": "edge",
                "lesson": "heading lookups ignore case",
            },
            "to_english": {
                "signature": "to_english(th: dict, ar: str) -> str",
                "doc": "The English heading for an Arabic heading, ignoring spaces around it; None when unknown.",
                "ar": "المقابل الإنجليزي لرأس الموضوع",
                "examples": [["@TH", "المخطوطات"]],
                "edges": [{"args": ["@TH", " الخرائط "], "note": "ignores spaces around the heading"}],
                "hidden": [["@TH", "الفلك"], ["@TH", "الطب"]],
                "good": (
                    "def to_english(th, ar):\n"
                    "    for k, v in th.items():\n"
                    "        if v['ar'] == ar.strip():\n"
                    "            return k\n"
                    "    return None\n"
                ),
                "bug": (
                    "def to_english(th, ar):\n"
                    "    for k, v in th.items():\n"
                    "        if v['ar'] == ar:\n"
                    "            return k\n"
                    "    return None\n"
                ),
                "bug_kind": "edge",
                "lesson": "strip spaces around Arabic headings",
            },
            "suggest": {
                "signature": "suggest(th: dict, prefix: str) -> list",
                "doc": "English headings that start with prefix, ignoring case, sorted.",
                "ar": "اقتراح رؤوس موضوعات",
                "examples": [["@TH", "Ma"]],
                "edges": [{"args": ["@TH", "p"], "note": "ignores the case of the prefix"}],
                "hidden": [["@TH", "zz"]],
                "good": "def suggest(th, prefix):\n    return sorted(k for k in th if k.casefold().startswith(prefix.casefold()))\n",
                "bug": "def suggest(th, prefix):\n    return sorted(k for k in th if k.startswith(prefix))\n",
                "bug_kind": "edge",
                "lesson": "heading lookups ignore case",
            },
            "broader_chain": {
                "signature": "broader_chain(th: dict, en: str) -> list",
                "doc": "The heading itself, then each broader heading up to the top (a heading whose broader is None).",
                "ar": "سلسلة الموضوعات الأعم",
                "examples": [["@TH", "Manuscripts"]],
                "edges": [{"args": ["@TH", "Rare materials"], "note": "a top heading gives a list of one"}],
                "hidden": [["@TH", "Persian poetry"]],
                "good": (
                    "def broader_chain(th, en):\n"
                    "    chain = [en]\n"
                    "    while th[chain[-1]]['broader'] is not None:\n"
                    "        chain.append(th[chain[-1]]['broader'])\n"
                    "    return chain\n"
                ),
                "bug": (
                    "def broader_chain(th, en):\n"
                    "    chain = []\n"
                    "    while th[en]['broader'] is not None:\n"
                    "        en = th[en]['broader']\n"
                    "        chain.append(en)\n"
                    "    return chain\n"
                ),
                "bug_kind": "visible",
                "lesson": "the chain starts with the heading itself",
            },
        },
    },
    "S8": {
        "name": "provenance",
        "title": {"en": "Provenance chains", "ar": "سلاسل المصدر والملكية"},
        "summary": {
            "en": "Read the ownership events of a manuscript and check the chain.",
            "ar": "قراءة أحداث ملكية المخطوط والتحقق من السلسلة.",
        },
        "functions": {
            "parse_event": {
                "signature": "parse_event(line: str) -> dict",
                "doc": "'1932|gift|Household F-0003' gives {'year': 1932, 'kind': 'gift', 'party': 'Household F-0003'}; spaces trimmed.",
                "ar": "قراءة حدث ملكية",
                "examples": [["1932|gift|Household F-0003"]],
                "edges": [{"args": [" 1960 | purchase | Dar Al-Kutub "], "note": "trims spaces around each part"}],
                "hidden": [["1875|waqf|Ribat Al-Madina"]],
                "good": (
                    "def parse_event(line):\n"
                    "    year, kind, party = [p.strip() for p in line.split('|')]\n"
                    "    return {'year': int(year), 'kind': kind, 'party': party}\n"
                ),
                "bug": (
                    "def parse_event(line):\n"
                    "    year, kind, party = line.split('|')\n"
                    "    return {'year': int(year), 'kind': kind, 'party': party}\n"
                ),
                "bug_kind": "edge",
                "lesson": "trim spaces around each part of an event line",
            },
            "is_chronological": {
                "signature": "is_chronological(events: list) -> bool",
                "doc": "True when the years never go down; two events in one year are allowed.",
                "ar": "هل الأحداث مرتبة زمنيا",
                "examples": [[[{"year": 1875}, {"year": 1932}]], [[{"year": 1932}, {"year": 1875}]]],
                "edges": [{"args": [[{"year": 1932}, {"year": 1932}]], "note": "allows two events in the same year"}],
                "hidden": [[[]]],
                "good": "def is_chronological(events):\n    return all(a['year'] <= b['year'] for a, b in zip(events, events[1:]))\n",
                "bug": "def is_chronological(events):\n    return all(a['year'] < b['year'] for a, b in zip(events, events[1:]))\n",
                "bug_kind": "edge",
                "lesson": "two ownership events can share a year",
            },
            "gaps": {
                "signature": "gaps(events: list, max_years: int) -> list",
                "doc": "Pairs [year1, year2] of consecutive events more than max_years apart.",
                "ar": "الفجوات في سلسلة الملكية",
                "examples": [[[{"year": 1875}, {"year": 1932}, {"year": 1940}], 30]],
                "edges": [{"args": [[{"year": 1900}, {"year": 1930}], 30], "note": "a gap of exactly max_years is not a gap"}],
                "hidden": [[[], 10]],
                "good": "def gaps(events, max_years):\n    return [[a['year'], b['year']] for a, b in zip(events, events[1:]) if b['year'] - a['year'] > max_years]\n",
                "bug": "def gaps(events, max_years):\n    return [[a['year'], b['year']] for a, b in zip(events, events[1:]) if b['year'] - a['year'] >= max_years]\n",
                "bug_kind": "edge",
                "lesson": "a gap is strictly more than the limit",
            },
            "chain_summary": {
                "signature": "chain_summary(events: list) -> str",
                "doc": "Events sorted by year, each as 'year kind party', joined with ' > '.",
                "ar": "ملخص سلسلة الملكية",
                "examples": [[[{"year": 1875, "kind": "waqf", "party": "Ribat"}, {"year": 1932, "kind": "gift", "party": "Library"}]]],
                "edges": [{"args": [[{"year": 1960, "kind": "purchase", "party": "B"}, {"year": 1932, "kind": "gift", "party": "A"}]], "note": "sorts the events by year first"}],
                "hidden": [[[]]],
                "good": "def chain_summary(events):\n    return ' > '.join(f\"{e['year']} {e['kind']} {e['party']}\" for e in sorted(events, key=lambda e: e['year']))\n",
                "bug": "def chain_summary(events):\n    return ' > '.join(f\"{e['year']} {e['kind']} {e['party']}\" for e in events)\n",
                "bug_kind": "edge",
                "lesson": "sort events by year before summarising",
            },
        },
    },
}

# The small thesaurus the S7 functions receive as `th` (written as "@TH" in the examples)
THESAURUS = {
    "Rare materials": {"ar": "المواد النادرة", "broader": None},
    "Manuscripts": {"ar": "المخطوطات", "broader": "Rare materials"},
    "Maps": {"ar": "الخرائط", "broader": "Rare materials"},
    "Poetry": {"ar": "الشعر", "broader": None},
    "Persian poetry": {"ar": "الشعر الفارسي", "broader": "Poetry"},
    "Astronomy": {"ar": "الفلك", "broader": None},
    "Medicine": {"ar": "الطب", "broader": None},
    "Manuals": {"ar": "الأدلة", "broader": None},
}
