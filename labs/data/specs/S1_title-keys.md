# S1 Title sort keys (مفاتيح ترتيب العناوين)
Sort keys for Arabic and English titles, so the catalogue lists them in the order readers expect.

### strip_diacritics
`strip_diacritics(s: str) -> str`  (حذف التشكيل والتطويل)
Remove Arabic diacritics (harakat U+064B to U+0652, superscript alef U+0670) and the tatweel U+0640.
- strip_diacritics("كِتَاب") == "كتاب"
- strip_diacritics("Rihla") == "Rihla"
- Must also: removes shadda and sukun as well as short vowels.

### normalise_letters
`normalise_letters(s: str) -> str`  (توحيد صور الألف والياء والتاء المربوطة)
Map alef forms (أ إ آ) to ا, alef maqsura ى to ي and taa marbuta ة to ه.
- normalise_letters("أخضر") == "اخضر"
- normalise_letters("إسلام") == "اسلام"
- Must also: maps taa marbuta at the end of a word.

### drop_article
`drop_article(s: str) -> str`  (حذف أداة التعريف في بداية العنوان)
Drop a leading article: Arabic ال on the first word, English 'the', 'a' or 'an' (any case).
- drop_article("The Rihla") == "Rihla"
- drop_article("الرحلة") == "رحلة"
- Must also: drops 'a' and 'an' as well as 'the'.

### sort_key
`sort_key(s: str) -> str`  (مفتاح الترتيب الكامل)
strip_diacritics, then normalise_letters, then drop_article, then casefold and collapse runs of spaces to one.
- sort_key("The Rihla") == "rihla"
- sort_key("الرِّحلة") == "رحله"
- Must also: collapses runs of spaces.

