#!/usr/bin/env python3
"""Small offline smoke for the packaged upstream distribution plotter."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from html.parser import HTMLParser


class Report(HTMLParser):
    def __init__(self):
        super().__init__()
        self.payload = ""
        self.in_payload = False
        self.headings = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script":
            assert "src" not in attrs, "external script"
            self.in_payload = attrs.get("id") == "mosdepth-plot-data"
        if tag == "h2":
            self.headings += 1

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_payload = False

    def handle_data(self, data):
        if self.in_payload:
            self.payload += data


def run(*args, fail=False):
    result = subprocess.run(["plot-dist.py", *args], capture_output=True, text=True)
    if fail:
        assert result.returncode != 0, result
        assert "ERROR:" in result.stderr, result.stderr
    else:
        assert result.returncode == 0, result.stderr
    return result


if sys.argv[1] == "plot":
    subprocess.run(["mosdepth", "-n", "tiny", "/opt/mosdepth/share/testdata/ovl.bam"], check=True)
    run("-o", "distribution.html", "tiny.mosdepth.global.dist.txt")
    report = Report()
    report.feed(Path("distribution.html").read_text())
    plots = json.loads(report.payload)
    assert report.headings == 2 and len(plots) == 2
    assert all(p["traces"] and p["traces"][0]["x"] for p in plots)
    assert plots[0]["traces"][0]["name"].startswith("tiny (")
else:
    Path("bad.txt").write_text("chr1\tnot-a-number\t1\n")
    Path("old.html").write_text("retain old output\n")
    before = hashlib.sha256(Path("old.html").read_bytes()).hexdigest()
    run("-o", "old.html", "bad.txt", fail=True)
    run("-o", "old.html", "missing.txt", fail=True)
    assert hashlib.sha256(Path("old.html").read_bytes()).hexdigest() == before
    Path("good.txt").write_text("chr1\t1\t1\ntotal\t1\t1\n")
    run("-o", "missing-dir/report.html", "good.txt", fail=True)
    run("-o", "old.html", "good.txt")
    repaired = Path("old.html").read_bytes()
    run("-o", "old.html", "good.txt")
    assert Path("old.html").read_bytes() == repaired
print("{}: PASS".format(sys.argv[1]))
