# S7 Bilingual subject headings (رؤوس الموضوعات ثنائية اللغة)
Look up subject headings in English and Arabic in the unit's small thesaurus.

### to_arabic
`to_arabic(th: dict, en: str) -> str`  (المقابل العربي لرأس الموضوع)
The Arabic heading for an English heading, ignoring case; None when unknown.
- to_arabic(th, "Manuscripts") == "المخطوطات"
- to_arabic(th, "Poetry") == "الشعر"
- Must also: ignores case.

### to_english
`to_english(th: dict, ar: str) -> str`  (المقابل الإنجليزي لرأس الموضوع)
The English heading for an Arabic heading, ignoring spaces around it; None when unknown.
- to_english(th, "المخطوطات") == "Manuscripts"
- Must also: ignores spaces around the heading.

### suggest
`suggest(th: dict, prefix: str) -> list`  (اقتراح رؤوس موضوعات)
English headings that start with prefix, ignoring case, sorted.
- suggest(th, "Ma") == ["Manuals", "Manuscripts", "Maps"]
- Must also: ignores the case of the prefix.

### broader_chain
`broader_chain(th: dict, en: str) -> list`  (سلسلة الموضوعات الأعم)
The heading itself, then each broader heading up to the top (a heading whose broader is None).
- broader_chain(th, "Manuscripts") == ["Manuscripts", "Rare materials"]
- Must also: a top heading gives a list of one.

`th` is the unit's thesaurus: {heading: {'ar': Arabic heading, 'broader': heading or None}}.
