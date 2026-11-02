taf-mosdepth 0.3.15-r1

Calculate depth/coverage from sorted, indexed BAM or CRAM files.
Default upstream command: mosdepth. Work in a writable project directory.

Start:
  taf-mosdepth --help             Installed app help.
  taf-mosdepth -- --help          Upstream options.
  taf-mosdepth -- --version       Upstream version.
  taf-mosdepth --compile          Inspect the generated runner.
  taf-mosdepth mosdepth -n sample sample.bam

Use an explicit executable before a positional output prefix. A leading
non-option, even after --, can be treated as a command rather than a prefix.
For spaces, retain literal quotes through the TAFFISH shell-command layer:
  taf-mosdepth mosdepth -n "'sample result'" "'input with spaces.bam'"

Common tasks:
  Per-base depth:
    taf-mosdepth mosdepth sample sample.bam
  Summary only (fast mode skips CIGAR/mate-overlap correction):
    taf-mosdepth mosdepth -n --fast-mode sample sample.bam
  BED interval means and threshold counts:
    taf-mosdepth mosdepth -n --by targets.bed --thresholds 1,10,20,30 sample sample.bam
  Quantized labels, explicitly passed into the container:
    taf-mosdepth env MOSDEPTH_Q0=NO_COVERAGE MOSDEPTH_Q1=COVERED mosdepth -n --quantize 0:1:1000 sample sample.bam
  Exclude exact string tags (comma-separated, not regular expressions):
    taf-mosdepth mosdepth -n -F 772 --exclude-tag DT:SQ,DT:LB sample sample.bam
  D4 per-base output:
    taf-mosdepth mosdepth_d4 --d4 sample sample.bam
  CRAM with matching indexed reference:
    taf-mosdepth mosdepth -n -f reference.fa sample sample.cram

-F 1796 (default) excludes all duplicate-flagged reads. -F 772 keeps them,
so --exclude-tag can exclude selected duplicates. Reads lacking the tag remain.
--fragment-mode and --fast-mode cannot be combined.

Backend selection:
  Docker: TAFFISH_CONTAINER_BACKEND=docker taf-mosdepth mosdepth -n sample sample.bam
  Podman: TAFFISH_CONTAINER_BACKEND=podman taf-mosdepth mosdepth -n sample sample.bam
  Apptainer (x86-64 Linux): TAFFISH_CONTAINER_BACKEND=apptainer taf-mosdepth mosdepth -n sample sample.bam
Docker/Podman automatically request amd64; ARM hosts need amd64 emulation.

Read-only shared reference (administrator prepares reference.fa and .fai once):
  REFS=/srv/taffish/reference
  Docker: TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v '$REFS:/refs:ro'" taf-mosdepth mosdepth -n -f /refs/reference.fa sample sample.cram
  Podman: TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v '$REFS:/refs:ro'" taf-mosdepth mosdepth -n -f /refs/reference.fa sample sample.cram
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind '$REFS:/refs:ro'" taf-mosdepth mosdepth -n -f /refs/reference.fa sample sample.cram
The bind quoting also handles spaces in REFS. Resolve intended directory
symlinks before binding. Users need directory search/file read permission;
outputs belong in their own writable project. If a site disallows external
binds, use reference.fa and its index in the project and pass -f reference.fa.
No reference download or automatic database discovery is performed.
Verify the reference assembly/checksum yourself: successful coverage output does
not prove FASTA sequence identity, because read bases need not be decoded.

Outputs use your prefix:
  .mosdepth.summary.txt / .mosdepth.global.dist.txt
  .per-base.bed.gz (unless -n), or .per-base.d4 (--d4)
  .regions.bed.gz (--by), .thresholds.bed.gz (--thresholds)
  .quantized.bed.gz (--quantize); compressed outputs may have CSI indexes.
Per-base and D4 output can be large. Use -n when you only need summaries.

Offline HTML plots (same backend selection; no server or port):
  taf-mosdepth plot-dist.py -o distribution.html sample.mosdepth.global.dist.txt
  taf-mosdepth plot-dist.py -o comparison.html sample.mosdepth.global.dist.txt other.mosdepth.global.dist.txt
  taf-mosdepth plot-dist.py -o "'coverage report.html'" "'sample result.mosdepth.global.dist.txt'"
Open the HTML directly in a browser: hover, drag to zoom, double-click to reset.
The directory must exist; an existing output is overwritten. Use a new filename
to retain an old report. Keep raw tables: upstream filtering/downsampling remain.

Troubleshooting:
  Missing index: sort/index BAM or CRAM with a separate tool first.
  CRAM error: provide the exact matching readable FASTA and index with -f.
  Permission error: check input access, shared bind and writable output prefix.
  Failed run: retain logs, fix input and rerun with a new prefix; partial output
    may remain and is not evidence of success.
  Plot error: pass readable distribution tables and a writable output directory.
    A failed write may leave a partial HTML; retain the log and regenerate it.
