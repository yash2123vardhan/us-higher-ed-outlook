"""The link checker reads links correctly and only calls 404 and 410 dead."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_links as cl


def test_links_are_cut_cleanly():
    text = "[a](https://a.org/x) https://b.org/y_(z), \"https://c.org/p?q=1\" see https://d.org/end. [https://e.org/a](https://e.org/b) https://f.org/[G]%20h.pdf"
    assert cl.links(text) == {"https://a.org/x", "https://b.org/y_(z)", "https://c.org/p?q=1", "https://d.org/end",
                              "https://e.org/a", "https://e.org/b", "https://f.org/[G]%20h.pdf"}


def test_only_missing_pages_are_dead():
    assert [cl.verdict(c) for c in (200, 404, 410, 403, 500, None)] == [
        "ok", "dead", "dead", "could not check", "could not check", "could not check"]
