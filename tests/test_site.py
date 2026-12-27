import re
import sys
from pathlib import Path

import pytest

from lunchlever import site

ROOT = Path(__file__).parent.parent
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("docs")
    return out, site.build(out, ROOT)


def test_the_published_pages_are_up_to_date(built):
    out, pages = built
    for page in [*pages, out / "images" / "results.svg"]:
        name = page.relative_to(out)
        assert (DOCS / name).read_text(encoding="utf-8") == page.read_text(encoding="utf-8"), (
            f"{name} is old, run: uv run lunchlever site"
        )


def test_every_local_link_and_file_exists(built):
    out, pages = built
    for page in pages:
        for link in re.findall(r'(?:href|src)="([^"#]+)"', page.read_text(encoding="utf-8")):
            if not link.startswith("http"):
                assert (DOCS / page.relative_to(out).parent / link).exists(), f"{page.name}: {link}"


def test_nothing_is_loaded_from_another_server(built):
    for page in built[1]:
        text = page.read_text(encoding="utf-8")
        assert not re.findall(r'<(?:script|img|iframe)[^>]+src="http|<link[^>]+href="http', text)
        assert "Rubaiya Kabir Pranti" in text


def test_the_peeking_numbers_are_the_simulated_ones():
    from scripts.peeking import rates

    assert tuple(round(r, 3) for r in rates(0.0)) == tuple(site.PEEKING.values())
