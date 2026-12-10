# Lessons from earlier Nassakh runs

Consolidated notes. Each line was confirmed by a failing hidden test.

- Arabic diacritics include shadda U+0651 and sukun U+0652.
- taa marbuta ة maps to ه in sort keys.
- ISBN-10 check digit X is worth 10.
- the ISBN-13 check digit is taken mod 10 a second time.
- compare Dewey classes as numbers.
- Eastern Arabic-Indic digits U+06F0 to U+06F9 appear in catalogue years.
- the Hijri mark هـ is often written without a space.
- break ties by the smallest id.
- heading lookups ignore case.
- a gap is strictly more than the limit.
