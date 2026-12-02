"""Tests for the shared ATX heading parser used by the MDS rules."""

from mdlint.headings import Heading, iter_headings


def test_extracts_atx_headings_with_levels_and_lines():
    lines = ["# Title", "body text", "## Section", "### Sub"]

    headings = list(iter_headings(lines))

    assert headings == [
        Heading(level=1, text="Title", line=1),
        Heading(level=2, text="Section", line=3),
        Heading(level=3, text="Sub", line=4),
    ]


def test_strips_trailing_closing_hashes():
    headings = list(iter_headings(["## Section ##"]))

    assert headings == [Heading(level=2, text="Section", line=1)]


def test_ignores_headings_inside_fenced_code_blocks():
    lines = ["# Title", "```", "# not a heading", "```", "## Real"]

    headings = list(iter_headings(lines))

    assert headings == [
        Heading(level=1, text="Title", line=1),
        Heading(level=2, text="Real", line=5),
    ]


def test_requires_space_after_hashes():
    headings = list(iter_headings(["#not-a-heading", "#: also not one"]))

    assert headings == []


def test_tab_after_hashes_is_a_valid_separator():
    # CommonMark's ATX separator is "whitespace", not specifically a space —
    # a tab must work just as well as " # Title".
    headings = list(iter_headings(["#\tTitle"]))

    assert headings == [Heading(level=1, text="Title", line=1)]


def test_bare_hash_with_no_separator_yields_empty_text_heading():
    # "#" alone takes the regex's *optional-group-absent* path (no
    # whitespace, no title at all) — distinct from "# " below, where the
    # optional group matches but captures zero characters of title text.
    headings = list(iter_headings(["#"]))

    assert headings == [Heading(level=1, text="", line=1)]


def test_hash_followed_by_space_and_no_title_yields_empty_text_heading():
    # "# " takes the regex's *optional-group-present-but-empty* path: the
    # separator whitespace matches, but there's no title text to capture.
    headings = list(iter_headings(["# "]))

    assert headings == [Heading(level=1, text="", line=1)]


def test_shorter_fence_does_not_close_a_longer_opening_fence():
    lines = [
        "# Title",
        "````",
        "# not a heading",
        "```",
        "# still not a heading",
        "````",
        "## Real",
    ]

    headings = list(iter_headings(lines))

    assert headings == [
        Heading(level=1, text="Title", line=1),
        Heading(level=2, text="Real", line=7),
    ]


def test_closing_fence_with_an_info_string_does_not_close_the_fence():
    # CommonMark requires a closing fence to carry no info string; a line
    # like "```bash" after an already-open fence is just more fence content,
    # not a valid closer, so "### C" stays hidden inside the (still-open)
    # fence rather than surfacing as a heading.
    lines = ["# A", "```", "bash", "```bash", "### C"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="A", line=1)]


def test_mismatched_fence_character_does_not_close_the_fence():
    lines = ["# Title", "```", "# not a heading", "~~~", "# still not a heading", "```", "## Real"]

    headings = list(iter_headings(lines))

    assert headings == [
        Heading(level=1, text="Title", line=1),
        Heading(level=2, text="Real", line=7),
    ]


def test_setext_level_one_heading():
    lines = ["Setext title", "============"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Setext title", line=1)]


def test_setext_level_two_heading():
    lines = ["Setext title", "------------"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=2, text="Setext title", line=1)]


def test_setext_underline_with_up_to_three_leading_spaces_is_recognized():
    # CommonMark allows 0-3 spaces of indentation before the underline
    # itself, same as the paragraph text above it — only 4+ spaces pushes
    # it into indented-code territory (see the 4-space test further down).
    lines = ["Title", "  ===="]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Title", line=1)]


def test_setext_underline_with_trailing_spaces_is_recognized():
    lines = ["Title", "===  "]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Title", line=1)]


def test_setext_underline_with_trailing_tab_is_recognized():
    lines = ["Title", "---\t"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=2, text="Title", line=1)]


def test_setext_heading_preceded_by_blank_line_is_recognized():
    lines = ["intro", "", "Setext title", "============"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Setext title", line=3)]


def test_bare_thematic_break_with_nothing_above_is_not_a_heading():
    lines = ["Foo", "", "---"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_multiline_paragraph_collapses_into_one_heading_at_first_line():
    lines = ["Line one", "Line two", "========"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Line one Line two", line=1)]


def test_setext_underline_inside_fenced_code_block_is_ignored():
    lines = ["Title", "=====", "```", "not code", "-----", "```"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Title", line=1)]


def test_table_delimiter_row_is_not_mistaken_for_underline():
    lines = ["| a | b |", "| --- | --- |", "| 1 | 2 |"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_list_item_after_paragraph_text_is_not_treated_as_underline():
    lines = ["Paragraph text", "- item"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_ordered_list_item_with_dot_delimiter_is_not_treated_as_underline():
    # _LIST_ITEM_RE also matches ordered markers ("1.", "1)"), not just "-";
    # only the unordered case was exercised above, leaving the ordered
    # alternation effectively untested despite the shared coverage line.
    lines = ["Paragraph text", "1. item"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_ordered_list_item_with_paren_delimiter_is_not_treated_as_underline():
    lines = ["Paragraph text", "1) item"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_nine_digit_ordered_marker_is_still_a_list_item_not_an_underline():
    # _LIST_ITEM_RE's ordered-marker group is "\d{1,9}", matching CommonMark's
    # own 9-digit cap on ordered list markers. A 9-digit marker is the
    # longest one still recognized, so it still blocks setext interpretation.
    lines = ["Paragraph text", "123456789. item"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_ten_digit_marker_exceeds_the_ordered_list_cap_and_becomes_paragraph_text():
    # A 10-digit marker falls outside "\d{1,9}", so _LIST_ITEM_RE doesn't
    # match it at all (per CommonMark, it's not a valid ordered list marker).
    # The line is therefore ordinary paragraph-continuation text rather than
    # a list item, so it doesn't block the paragraph from closing into a
    # setext heading on the following underline.
    lines = ["Paragraph text", "1234567890. item", "===="]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Paragraph text 1234567890. item", line=1)]


def test_asterisk_list_item_is_not_treated_as_underline():
    # _LIST_ITEM_RE's unordered marker class is "[-*+]", not just "-"; only
    # the dash alternative was exercised above, leaving "*" untested despite
    # the shared coverage line.
    lines = ["Paragraph text", "* item"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_plus_list_item_is_not_treated_as_underline():
    lines = ["Paragraph text", "+ item"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_mixed_character_run_is_not_a_valid_setext_underline():
    # A run mixing "=" and "-" matches neither alternative of the homogeneous
    # _SETEXT_UNDERLINE_RE groups, so it is ordinary paragraph continuation
    # text, not a heading underline — the paragraph never closes into a
    # heading since nothing valid terminates it before the document ends.
    lines = ["Title", "===-"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_yaml_front_matter_closing_delimiter_is_not_a_phantom_setext_heading():
    # Without front-matter awareness, the closing "---" reads as a setext
    # underline for "tags: [a, b]", yielding a bogus H2 that confuses
    # MDS02 (a false level to jump from) and MDS03 (a false sibling).
    lines = ["---", "title: Example", "tags: [a, b]", "---", "", "# Title"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Title", line=6)]


def test_toml_front_matter_closing_delimiter_is_not_a_phantom_setext_heading():
    lines = ["+++", 'title = "Example"', "+++", "# Title"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Title", line=4)]


def test_unterminated_front_matter_is_scanned_normally():
    # No closing "---" — this isn't front matter, so its lines are still
    # scanned like any other content.
    lines = ["---", "title: Example", "# Title"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Title", line=3)]


def test_front_matter_delimiter_is_recognized_after_a_utf8_bom():
    # A BOM-prefixed "---" must still open front matter: without BOM
    # stripping in front_matter_end, the comparison against the literal
    # delimiter fails, so the closing "---" is scanned as ordinary content
    # and misread as a setext underline for "tags: [a, b]".
    lines = ["﻿---", "title: Example", "tags: [a, b]", "---", "", "# Title"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Title", line=6)]


def test_three_space_indented_atx_heading_is_still_recognized():
    # CommonMark allows up to three leading spaces before a heading marker.
    headings = list(iter_headings(["   # three spaces still heading"]))

    assert headings == [Heading(level=1, text="three spaces still heading", line=1)]


def test_four_space_indented_hash_is_an_indented_code_block_not_a_heading():
    # Four or more leading spaces makes this an indented code block per
    # CommonMark, so the "#" is literal text, not a heading marker.
    headings = list(iter_headings(["    # indented code, not heading"]))

    assert headings == []


def test_tab_indented_hash_is_an_indented_code_block_not_a_heading():
    # A leading tab expands past the indented-code-block threshold, same as
    # four spaces, so this is also not a heading.
    headings = list(iter_headings(["\t# tab indented, not heading"]))

    assert headings == []


def test_indented_code_block_is_not_treated_as_setext_paragraph_text():
    # An indented code block can't interrupt-and-become a paragraph: per
    # CommonMark, "    indented code" followed by "=====" is a code block
    # plus a separate ordinary paragraph, not a setext H1. Without this, the
    # indented line is (mis)treated as opening paragraph text and the
    # underline turns it into a phantom heading.
    lines = ["    indented code", "====="]

    headings = list(iter_headings(lines))

    assert headings == []


def test_tab_indented_line_is_not_treated_as_setext_paragraph_text():
    # A leading tab reaches the same indented-code-block threshold as four
    # spaces, so this must not become a phantom heading either.
    lines = ["\tindented code", "====="]

    headings = list(iter_headings(lines))

    assert headings == []


def test_indented_line_continuing_a_paragraph_still_forms_a_setext_heading():
    # Indented code cannot *interrupt* an already-open paragraph — per
    # CommonMark this is a lazy continuation line, so the paragraph (and the
    # setext heading it forms) still includes it.
    lines = ["Title", "    indented", "====="]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Title indented", line=1)]


def test_blockquote_line_is_not_treated_as_setext_paragraph_text():
    # Without blockquote awareness, "> Something" reads as ordinary paragraph
    # text, so the "======" below it is mistaken for that paragraph's setext
    # underline, yielding a phantom H1 whose text still carries the ">".
    lines = ["> Something", "======"]

    headings = list(iter_headings(lines))

    assert headings == []


def test_paragraph_after_a_blockquote_line_still_starts_fresh():
    lines = ["> Something", "New paragraph", "======"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="New paragraph", line=2)]


def test_short_dash_run_with_nothing_above_becomes_paragraph_text():
    # _SETEXT_UNDERLINE_RE matches a "-" run of any length, but the
    # thematic-break short-circuit only fires for runs of 3+ ("---" is
    # tested above). A shorter run like "--" falls through to ordinary
    # paragraph text per CommonMark — and, as paragraph text, can itself
    # become the title of a setext heading below it. Only the "="
    # character variant of this same fallthrough branch was exercised
    # (via the blockquote tests above), leaving the "-"-specific
    # sub-case of the elif's boolean condition untested.
    lines = ["--", "===="]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="--", line=1)]


def test_long_equals_run_with_nothing_above_becomes_reusable_paragraph_text():
    # Unlike "-", which short-circuits to a no-op thematic break once its run
    # reaches length 3+ (tested above via "---"), the elif's "-"-only check
    # means a run of "=" characters has *no* length-based short-circuit at
    # all: even a long run like "====" falls through to become paragraph
    # text regardless of length. Existing "=" fallthrough tests
    # (test_blockquote_line_is_not_treated_as_setext_paragraph_text and
    # friends) only assert that no heading results overall — none show that
    # the fallthrough text is genuine, reusable paragraph text that a
    # following underline can turn into a heading, the way the "--"/"===="
    # case above does for "-".
    lines = ["====", "----"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=2, text="====", line=1)]


def test_single_dash_underline_after_paragraph_forms_level_two_heading():
    # When paragraph_start is not None, iter_headings applies no length
    # check to a "-" run at all (unlike the paragraph_start-is-None elif
    # branch, which requires 3+ to avoid misreading a thematic break). A
    # single "-" right under a paragraph is therefore a valid setext H2 per
    # CommonMark, but every existing level=2 test in this file uses "---"
    # (3 dashes) — the length-1 case was never exercised, even though it
    # also looks like it could be an empty, content-less list marker.
    lines = ["Title", "-"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=2, text="Title", line=1)]


def test_dash_marker_with_trailing_space_and_no_content_still_underlines():
    # "- " (marker + trailing space, no item text) fails _LIST_ITEM_RE's
    # trailing \S requirement, so it never reaches the list-item branch at
    # all: _SETEXT_UNDERLINE_RE already matched and consumed it as a setext
    # underline one check earlier. This contrasts with "- item"
    # (test_list_item_after_paragraph_text_is_not_treated_as_underline),
    # which has content and is therefore caught by the list-item branch
    # instead — a different code path reaching a similar-looking line.
    lines = ["Title", "- "]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=2, text="Title", line=1)]


def test_six_hashes_is_a_valid_h6():
    headings = list(iter_headings(["###### Deepest heading"]))

    assert headings == [Heading(level=6, text="Deepest heading", line=1)]


def test_seven_or_more_hashes_is_not_a_valid_atx_heading():
    # CommonMark caps ATX headings at six '#' characters; a seventh turns the
    # line into ordinary paragraph text, not an (invalid) H7.
    headings = list(iter_headings(["####### Not a heading"]))

    assert headings == []


def test_trailing_hash_without_preceding_space_is_not_stripped():
    # CommonMark's closing sequence requires at least one space before it;
    # "C#" ends in a hash with no preceding space, so it's the literal
    # heading text (e.g. the language name), not a closing sequence to strip.
    headings = list(iter_headings(["## C#"]))

    assert headings == [Heading(level=2, text="C#", line=1)]


def test_trailing_hash_with_preceding_space_is_still_stripped():
    # Contrast with the case above: a *space*-separated trailing hash is a
    # valid (if minimal) closing sequence and must still be stripped.
    headings = list(iter_headings(["## C # "]))

    assert headings == [Heading(level=2, text="C", line=1)]


def test_trailing_hash_with_preceding_tab_is_still_stripped():
    # _TRAILING_HASHES_RE's separator is "\s" (any whitespace), not
    # specifically a space — same CommonMark "whitespace" definition already
    # exercised for _ATX_RE's own separator (test_tab_after_hashes_is_a_valid_separator),
    # but this is a *different* regex/site: the closing-sequence separator,
    # not the opening one. Only the space case was ever tested here.
    headings = list(iter_headings(["## Title\t##"]))

    assert headings == [Heading(level=2, text="Title", line=1)]


def test_closing_sequence_with_no_leading_title_text_yields_empty_heading():
    # CommonMark spec example: "### ###" is a valid H3 with *empty* content —
    # the entire line after the opening hashes is itself a closing sequence,
    # not literal title text, so it must be stripped down to "".
    headings = list(iter_headings(["### ###"]))

    assert headings == [Heading(level=3, text="", line=1)]


def test_tab_indented_underline_is_not_recognized_and_becomes_paragraph_text():
    # _SETEXT_UNDERLINE_RE's leading-indentation group is " {0,3}" — literal
    # spaces only, unlike _INDENTED_CODE_RE's "(?: {4,}|\\t)" which treats a
    # tab as equivalent to 4+ spaces. 1-3 *space*-indented underlines are
    # already recognized (test_setext_underline_with_up_to_three_leading_spaces_is_recognized),
    # but a *tab*-indented underline line was never exercised. Because
    # paragraph_start is not None here, the indented-code branch's guard
    # (`paragraph_start is None`) also doesn't fire, so the line falls all
    # the way through to ordinary paragraph-continuation text instead of
    # forming a heading — a distinct outcome from both the recognized-
    # underline case and the indented-code-block case.
    lines = ["Title", "\t====", "----"]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=2, text="Title ====", line=1)]


def test_front_matter_delimiter_must_be_the_literal_first_line():
    # A "---" preceded by a blank line doesn't qualify as front matter
    # (Jekyll/Hugo require it to open the file), so its "---" lines are
    # scanned normally — including the closing delimiter reading as a
    # setext underline for the preceding text, same as any other document.
    lines = ["", "---", "title: Example", "---", "# Title"]

    headings = list(iter_headings(lines))

    assert headings == [
        Heading(level=2, text="title: Example", line=3),
        Heading(level=1, text="Title", line=5),
    ]


def test_tab_indented_list_marker_is_not_recognized_as_a_list_item():
    # _LIST_ITEM_RE's leading-indentation group is " {0,3}" — literal spaces
    # only, like _SETEXT_UNDERLINE_RE but unlike _INDENTED_CODE_RE's
    # "(?: {4,}|\\t)". A tab-indented line shaped like a list item ("\t- item")
    # therefore never matches _LIST_ITEM_RE at all: with no paragraph open it
    # instead matches the indented-code-block branch (tab reaches the same
    # threshold as four spaces) and is swallowed as a new code block, so a
    # trailing "====" has nothing to attach to.
    lines = ["\t- item", "===="]

    headings = list(iter_headings(lines))

    assert headings == []


def test_tab_indented_list_marker_continuing_a_paragraph_still_forms_a_heading():
    # Same regex asymmetry as above, but with a paragraph already open: the
    # indented-code branch's guard (`paragraph_start is None`) doesn't fire,
    # and the line still fails to match _LIST_ITEM_RE (tab isn't consumed by
    # its " {0,3}" group), so it falls all the way through to an ordinary
    # lazy-continuation line of the open paragraph — distinct from both a
    # real list item (which would reset the paragraph) and a real indented
    # code block (which can't interrupt-and-become a paragraph).
    lines = ["Title", "\t- item", "===="]

    headings = list(iter_headings(lines))

    assert headings == [Heading(level=1, text="Title - item", line=1)]
