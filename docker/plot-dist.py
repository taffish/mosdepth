#!/usr/bin/env python3
# Derived from mosdepth v0.3.15 scripts/plot-dist.py (MIT).
# TAFFISH changes only HTML serialization, layout and the offline Plotly loader.
# The original calculation block is retained and independently regression-tested.
import sys
import json
import itertools as it
from operator import itemgetter
import collections
from argparse import ArgumentParser
from html import escape
from pathlib import Path


def render_report(traces, chroms, showlegend):
    runtime = (Path(__file__).resolve().parent.parent / "share" / "plotly" /
               "plotly-basic-2.35.2.min.js").read_text(encoding="utf-8")
    # The checksum-pinned bundle must be safe to embed as one script element.
    if "</script" in runtime.lower():
        raise ValueError("unexpected closing script tag in the pinned Plotly bundle")
    payload = [{"id": "plot-div-{}".format(i), "traces": traces[chrom]}
               for i, chrom in enumerate(chroms)]
    data = json.dumps(payload, allow_nan=False)
    # JSON string quoting alone does not protect an HTML script element.
    for char, escaped in (("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026")):
        data = data.replace(char, escaped)
    divs = "\n".join(
        '<section><h2>{}</h2><div class="plot" id="plot-div-{}"></div></section>'.format(
            escape(chrom), i) for i, chrom in enumerate(chroms))
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; font-src data:;">
<title>Mosdepth coverage distribution</title>
<style>
body { font: 16px system-ui, sans-serif; color: #22313a; margin: 16px; }
main { max-width: 1000px; margin: auto; }
h1, h2, p { overflow-wrap: anywhere; }
h1 { font-size: 1.5rem; } h2 { font-size: 1.15rem; }
section { border-top: 1px solid #dce2e6; margin-top: 24px; }
.plot { width: 100%; height: 420px; }
</style></head><body><main>
<h1>Mosdepth coverage distribution</h1>
<p>Hover to inspect a curve; drag to zoom and double-click to reset.
The upstream chromosome filtering and curve downsampling are unchanged.</p>
""" + divs + """
</main><script>
""" + runtime + """
</script><script type="application/json" id="mosdepth-plot-data">
""" + data + """
</script><script>
'use strict';
function escapeLabel(text) {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
             .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}
const layout = {
  hovermode: 'closest',
  xaxis: {title: 'Coverage'},
  yaxis: {title: 'Proportion of bases at coverage', domain: [0, 1], dtick: 0.25},
  showlegend: """ + ("true" if showlegend else "false") + """,
  autosize: true,
  margin: {l: 72, r: 16, t: 24, b: 65},
  legend: {x: 0.1, y: 0.1},
  hoverlabel: {namelength: -1}
};
JSON.parse(document.getElementById('mosdepth-plot-data').textContent).forEach(function(plot) {
  // Plotly supports HTML-like labels. Escape for that separate text context too.
  const displayTraces = plot.traces.map(function(trace) {
    return Object.assign({}, trace, {name: escapeLabel(trace.name)});
  });
  Plotly.newPlot(plot.id, displayTraces, layout,
    {displayModeBar: false, displaylogo: false, responsive: true});
});
</script></body></html>
"""


def main():
    args = get_args()
    traces = collections.defaultdict(list)
    chroms = collections.OrderedDict()
    chroms["total"] = True

    for f in args.input:
        sample = f.replace(".mosdepth.global.dist.txt", "")
        gen = (x.rstrip().split("\t") for x in open(f))
        for chrom, data in it.groupby(gen, itemgetter(0)):
            if chrom.startswith("GL"):
                continue
            if "Un" in chrom: continue
            if "random" in chrom or "HLA" in chrom: continue
            if chrom.endswith("alt"): continue
            chroms[chrom] = True
            xs, ys = [], []
            v50 = 0
            found = False
            for _, x, y in data:
                y = float(y)
                if y < 0.01:
                    continue
                if not found and y > 0.5:
                    v50 = x
                    found = True
                    print("{}\t{}\t{}\t{:.3f}".format(sample, chrom, x, y))

                xs.append(float(x))
                ys.append(y)

            if len(xs) > 100:
                xs = [x for i, x in enumerate(xs) if ys[i] > 0.02]
                ys = [y for y in ys if y > 0.02]
                if len(xs) > 100:
                    xs = xs[::2]
                    ys = ys[::2]

            traces[chrom].append({
                'x': [round(x, 3) for x in xs],
                'y': [round(y, 3) for y in ys],
                'mode': 'lines',
                'name': sample + (" (%.1f)" % float(v50))
            })

    # Parse and serialize before opening the output, so bad input does not
    # truncate an earlier report. As upstream, an existing output is overwritten.
    report = render_report(traces, chroms, len(sys.argv[1:]) < 20)
    with open(args.output, "w", encoding="utf-8") as html:
        html.write(report)


def get_args():
    parser = ArgumentParser(description="Creates offline HTML plots from mosdepth results.")
    parser.add_argument("-o", "--output",
                        default="dist.html",
                        help="path and name of output file. Directories must exist.")
    parser.add_argument("input",
                        nargs='+',
                        help="the dist file(s) to use for plotting")
    return parser.parse_args()


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit("ERROR: {}".format(error))
