from pathlib import Path


def test_static_assets_match_legacy_sources():
    legacy = Path("legacy-java/resources/public")
    target = Path("src/callcenter/static")
    for name in ("index.html", "script.js", "style.css"):
        assert (target / name).read_bytes() == (legacy / name).read_bytes()
