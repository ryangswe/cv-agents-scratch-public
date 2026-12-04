import unittest

from slug import slugify


class MaxLenValidationTest(unittest.TestCase):
    """Step 1: max_len below 1 is rejected."""

    def test_zero_raises(self):
        with self.assertRaises(ValueError):
            slugify("hello", 0)

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            slugify("hello", -3)

    def test_raises_even_for_empty_title(self):
        with self.assertRaises(ValueError):
            slugify("", 0)

    def test_one_is_allowed(self):
        self.assertEqual(slugify("abc", 1), "a")


class WhitespaceTest(unittest.TestCase):
    """Step 2: every whitespace character becomes a space."""

    def test_tabs_and_newlines(self):
        self.assertEqual(slugify("a\tb\nc\r\nd"), "a-b-c-d")

    def test_unicode_whitespace(self):
        # No-break space, em space, ideographic space, line separator.
        self.assertEqual(slugify("a b c　d e"), "a-b-c-d-e")


class NormalizationTest(unittest.TestCase):
    """Step 3: NFKD normalization, combining marks dropped."""

    def test_accents_removed(self):
        self.assertEqual(slugify("Café Crème"), "cafe-creme")

    def test_many_diacritics(self):
        self.assertEqual(slugify("ÀÉÎÕÜ ñ ç å"), "aeiou-n-c-a")

    def test_compatibility_forms(self):
        # Ligature ﬁ, fullwidth letters and superscript two decompose to ASCII.
        self.assertEqual(slugify("ﬁne ＡＢＣ x²"), "fine-abc-x2")

    def test_decomposed_input(self):
        self.assertEqual(slugify("été"), "ete")


class ReplacementTest(unittest.TestCase):
    """Step 4: letters without a decomposition are spelled out."""

    def test_each_replacement(self):
        cases = {
            "ß": "ss",
            "ẞ": "ss",
            "æ": "ae",
            "Æ": "ae",
            "œ": "oe",
            "Œ": "oe",
            "ø": "o",
            "Ø": "o",
            "ł": "l",
            "Ł": "l",
            "đ": "d",
            "Đ": "d",
            "þ": "th",
            "Þ": "th",
        }
        for char, expected in cases.items():
            with self.subTest(char=char):
                self.assertEqual(slugify(char), expected)

    def test_in_words(self):
        self.assertEqual(slugify("Straße Café"), "strasse-cafe")
        self.assertEqual(slugify("Œuvre Łódź Ærø"), "oeuvre-lodz-aero")
        self.assertEqual(slugify("Þórr"), "thorr")


class DisallowedCharactersTest(unittest.TestCase):
    """Step 5: only ASCII letters, digits, spaces and hyphen-minus survive."""

    def test_punctuation_dropped(self):
        self.assertEqual(slugify("Hello, World! (2024)"), "hello-world-2024")

    def test_underscore_dropped(self):
        self.assertEqual(slugify("snake_case_name"), "snakecasename")

    def test_other_dashes_dropped(self):
        self.assertEqual(slugify("a–b—c‐d−e"), "abcde")

    def test_en_dash_between_spaces(self):
        self.assertEqual(slugify("2020 – 2021"), "2020-2021")

    def test_non_latin_scripts_dropped(self):
        self.assertEqual(slugify("abc 日本語 Ωmega"), "abc-mega")

    def test_digits_kept(self):
        self.assertEqual(slugify("Version 3 0 1"), "version-3-0-1")

    def test_hyphen_minus_kept(self):
        self.assertEqual(slugify("well-known"), "well-known")


class LowercaseAndCollapseTest(unittest.TestCase):
    """Step 6: lowercase; each run of spaces and hyphens becomes one hyphen."""

    def test_lowercase(self):
        self.assertEqual(slugify("HeLLo WORLD"), "hello-world")

    def test_runs_collapsed(self):
        self.assertEqual(slugify("a  b - c---d - - e"), "a-b-c-d-e")

    def test_run_left_by_dropped_characters(self):
        self.assertEqual(slugify("a & b"), "a-b")


class EdgeHyphensTest(unittest.TestCase):
    """Step 7: hyphens at the start and end are removed."""

    def test_leading_and_trailing(self):
        self.assertEqual(slugify("--  hello  --"), "hello")

    def test_left_by_dropped_characters(self):
        self.assertEqual(slugify("!! hello ??"), "hello")


class TruncationTest(unittest.TestCase):
    """Step 8: long slugs are cut at a hyphen, or hard-cut when there is none."""

    def test_cut_at_hyphen(self):
        self.assertEqual(slugify("ab cd ef", 5), "ab-cd")

    def test_hard_cut_without_hyphen(self):
        self.assertEqual(slugify("abcdefgh", 5), "abcde")

    def test_hyphen_just_past_max_len(self):
        # The hyphen at index max_len is among the first max_len + 1 characters.
        self.assertEqual(slugify("abcde fgh", 5), "abcde")

    def test_hyphen_two_past_max_len_not_considered(self):
        self.assertEqual(slugify("abcdef gh", 5), "abcde")

    def test_cut_at_last_hyphen(self):
        self.assertEqual(slugify("a b c d e f", 6), "a-b-c")

    def test_hard_cut_trailing_hyphen_removed(self):
        self.assertEqual(slugify("abcd-efgh", 4), "abcd")

    def test_hyphen_only_within_first_chars(self):
        self.assertEqual(slugify("a bcdefghij", 5), "a")

    def test_exactly_max_len_untouched(self):
        self.assertEqual(slugify("ab-cd", 5), "ab-cd")

    def test_default_max_len_is_40(self):
        title = " ".join(["word"] * 20)
        result = slugify(title)
        self.assertLessEqual(len(result), 40)
        self.assertEqual(result, "-".join(["word"] * 8))

    def test_default_hard_cut(self):
        self.assertEqual(slugify("x" * 50), "x" * 40)


class UntitledTest(unittest.TestCase):
    """Step 9: an empty result becomes "untitled"."""

    def test_only_punctuation(self):
        self.assertEqual(slugify("!!!"), "untitled")

    def test_empty(self):
        self.assertEqual(slugify(""), "untitled")

    def test_only_whitespace_and_hyphens(self):
        self.assertEqual(slugify(" \t - _ – "), "untitled")

    def test_longer_than_max_len(self):
        self.assertEqual(slugify("日本語", 3), "untitled")


if __name__ == "__main__":
    unittest.main()
