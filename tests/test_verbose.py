import io
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from docs_search.cli import build_parser, main
from docs_search.index import MAX_FILE_BYTES


def test_verbose_reports_skipped_files_and_dirs_on_stderr_without_changing_index(tmp_path: Path) -> None:
    (tmp_path / "good.md").write_text("# Good\n\nIndexed documentation content.\n", encoding="utf-8")
    (tmp_path / "huge.md").write_text("x" * (MAX_FILE_BYTES + 1), encoding="utf-8")
    (tmp_path / "ignored.md").write_text("# Ignored\n\nExcluded glob content.\n", encoding="utf-8")
    hidden = tmp_path / ".hidden"
    hidden.mkdir()
    (hidden / "secret.md").write_text("# Secret\n\nHidden content.\n", encoding="utf-8")

    out_quiet, err_quiet = io.StringIO(), io.StringIO()
    with redirect_stdout(out_quiet), redirect_stderr(err_quiet):
        rc_quiet = main(["list", "--root", str(tmp_path), "--exclude", "ignored.md"])
    assert rc_quiet == 0
    assert err_quiet.getvalue() == ""

    out_verbose, err_verbose = io.StringIO(), io.StringIO()
    with redirect_stdout(out_verbose), redirect_stderr(err_verbose):
        rc_verbose = main(["list", "--root", str(tmp_path), "--exclude", "ignored.md", "--verbose"])
    assert rc_verbose == 0
    assert out_verbose.getvalue() == out_quiet.getvalue()
    assert "good.md" in out_verbose.getvalue()
    stderr_text = err_verbose.getvalue()
    assert "huge.md (too large)" in stderr_text
    assert "ignored.md (excluded)" in stderr_text
    assert ".hidden (hidden directory)" in stderr_text


def test_verbose_flag_accepted_across_subcommands(tmp_path: Path) -> None:
    (tmp_path / "doc.md").write_text("# Title\n\nAlpha term.\n", encoding="utf-8")
    (tmp_path / "skip.md").write_text("Alpha skipped.\n", encoding="utf-8")

    out_search, err_search = io.StringIO(), io.StringIO()
    with redirect_stdout(out_search), redirect_stderr(err_search):
        assert main(["search", "Alpha", "--root", str(tmp_path), "--exclude", "skip.md", "--verbose"]) == 0
    assert "skip.md (excluded)" in err_search.getvalue()

    out_read, err_read = io.StringIO(), io.StringIO()
    with redirect_stdout(out_read), redirect_stderr(err_read):
        assert main(["read", "doc.md", "--root", str(tmp_path), "--exclude", "skip.md", "--verbose"]) == 0
    assert "skip.md (excluded)" in err_read.getvalue()

    args = build_parser().parse_args(["serve", "--root", str(tmp_path), "--verbose"])
    assert args.verbose is True
