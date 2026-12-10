# S2 ISBN cleaning and conversion (تنظيف أرقام ردمك وتحويلها)
Clean, validate and convert the ISBNs typed by cataloguers.

### clean_isbn
`clean_isbn(s: str) -> str`  (حذف الشرطات والمسافات)
Remove hyphens and spaces; a final x becomes X.
- clean_isbn("978-0-306-40615-7") == "9780306406157"
- clean_isbn("0 306 40615 2") == "0306406152"
- Must also: a lower-case x check digit becomes X.

### is_valid_isbn10
`is_valid_isbn10(s: str) -> bool`  (التحقق من ردمك من عشرة أرقام)
After clean_isbn: ten characters, weights 10 down to 1, X worth 10 in the last place only, sum divisible by 11.
- is_valid_isbn10("0306406152") == true
- is_valid_isbn10("0306406153") == false
- Must also: accepts X as the last character.

### is_valid_isbn13
`is_valid_isbn13(s: str) -> bool`  (التحقق من ردمك من ثلاثة عشر رقما)
After clean_isbn: thirteen digits, weights 1 and 3 alternating, sum divisible by 10.
- is_valid_isbn13("9780306406157") == true
- is_valid_isbn13("9780306406158") == false
- Must also: rejects a number that is not thirteen digits long.

### to_isbn13
`to_isbn13(isbn10: str) -> str`  (تحويل ردمك العشري إلى ثلاثة عشر رقما)
978 plus the first nine digits of the cleaned ISBN-10, plus the ISBN-13 check digit (10 minus the weighted sum mod 10, then mod 10).
- to_isbn13("0306406152") == "9780306406157"
- Must also: a weighted sum ending in 0 gives the check digit 0.

