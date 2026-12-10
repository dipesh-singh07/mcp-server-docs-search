from docs_search.index import split_sections


def test_frontmatter_title_becomes_opening_heading_with_unchanged_lines() -> None:
    text = (
        "---\n"
        "title: \"Rotating keys\"\n"
        "description: Security guide\n"
        "---\n"
        "Rotate keys every 90 days.\n"
        "## Details\n"
        "Old keys expire after 24 hours.\n"
    )
    sections = split_sections("guide.md", text)
    assert [(s.heading, s.start_line, s.end_line) for s in sections] == [
        ("Rotating keys", 5, 5),
        ("Details", 6, 7),
    ]


def test_frontmatter_without_title_keeps_empty_opening_heading() -> None:
    text = (
        "---\n"
        "author: Docs team\n"
        "---\n"
        "Opening paragraph.\n"
        "## Next\n"
        "Body.\n"
    )
    sections = split_sections("guide.md", text)
    assert [(s.heading, s.start_line, s.end_line) for s in sections] == [
        ("", 4, 4),
        ("Next", 5, 6),
    ]


def test_frontmatter_title_directly_before_heading_does_not_emit_empty_section() -> None:
    text = "---\ntitle: 'Setup'\n---\n\n# Install\nRun pip install.\n"
    sections = split_sections("setup.md", text)
    assert [(s.heading, s.start_line, s.end_line) for s in sections] == [
        ("Install", 5, 6),
    ]
