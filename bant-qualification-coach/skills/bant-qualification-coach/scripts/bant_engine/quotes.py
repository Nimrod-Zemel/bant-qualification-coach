"""Checks on wording: is a quote really in its source, and does a text use a word a table rules out.

Nothing here understands language. A quote is in a source when its characters
are, after quotation marks, dashes, case and spacing are made plain. A word is
used when it stands in the text as a word of its own.
"""

import re

# Built from code points, so that no invisible or look-alike character sits in this file.
_QUOTES = [0x201C, 0x201D, 0x201E, 0x05F4, 0x00AB, 0x00BB]
_SINGLES = [0x2018, 0x2019, 0x05F3, 0x0060]
_DASHES = [0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2015, 0x05BE]
_HIDDEN = list(range(0x200B, 0x2010)) + list(range(0x202A, 0x202F)) + list(range(0x2066, 0x206A)) + [0xFEFF, 0x00AD]
_PLAIN = {code: '"' for code in _QUOTES}
_PLAIN.update({code: "'" for code in _SINGLES})
_PLAIN.update({code: "-" for code in _DASHES})
_PLAIN.update({code: None for code in _HIDDEN})
_SPACE = re.compile(r"\s+")
_WORD = re.compile(r"[^\W\d_]+")
# The one-letter prefixes Hebrew attaches to a word: and, that, the, to, in, as, from.
_PREFIXES = "".join(chr(code) for code in (0x05D5, 0x05E9, 0x05D4, 0x05DC, 0x05D1, 0x05DB, 0x05DE))


def normalize(text):
    """A text with plain quotation marks and dashes, no hidden characters, one case and single spaces."""
    return _SPACE.sub(" ", text.translate(_PLAIN)).strip().casefold()


def found_in(quote, source):
    """True when the quote stands in the source as written. An empty quote is never found."""
    wanted = normalize(quote)
    return bool(wanted) and wanted in normalize(source)


def words(text):
    return _WORD.findall(normalize(text))


def _is_word(term, word):
    if word == term:
        return True
    if term.isascii():
        return word.startswith(term)
    return len(word) == len(term) + 1 and word[0] in _PREFIXES and word[1:] == term


def uses(text, terms):
    """The terms a text uses, in the order of the list. A term of several words is looked for as a phrase."""
    plain, found = normalize(text), []
    in_text = words(text)
    for term in terms:
        wanted = normalize(term)
        if " " in wanted or "'" in wanted:
            hit = wanted in plain
        else:
            hit = any(_is_word(wanted, word) for word in in_text)
        if hit:
            found.append(term)
    return found
