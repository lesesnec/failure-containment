import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import build_prototype  # noqa: E402


def test_app_embeds_all_tables(tmp_path):
    out = tmp_path / "app.html"
    data = build_prototype.build(build_prototype.TRACE / "data" / "sample", out)
    page = out.read_text()
    assert "/*__DATA__*/" not in page
    blob = re.search(r"const DATA = (\{.*?\});\n", page, re.S).group(1)
    embedded = json.loads(blob)
    for t in build_prototype.TABLES:
        assert len(embedded[t]) == len(data[t]) > 0
    assert embedded["synthetic"] is True
