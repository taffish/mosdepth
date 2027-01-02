# mosdepth

mosdepth calculates sequencing depth and coverage from sorted, indexed BAM or CRAM files.

mosdepth is developed by the [mosdepth project](https://github.com/brentp/mosdepth). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `mosdepth` · `0.3.15-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/mosdepth/0.3.15-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/mosdepth) and [GHCR](https://github.com/taffish/mosdepth/pkgs/container/mosdepth).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

mosdepth 0.3.15 provides two Linux amd64 binaries for BAM and CRAM coverage. Name `mosdepth` for standard output formats or `mosdepth_d4` for D4 support. `plot-dist.py` creates offline HTML plots and overwrites existing reports. Supply any required reference FASTA and indexes.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`.

```sh
taf update
taf install mosdepth 0.3.15-r1
```

## Quick Start

Place the coordinate-sorted BAM `sample.bam` and its index in a writable working directory.

```sh
taf-mosdepth-v0.3.15-r1 mosdepth -n sample sample.bam
```

Open `sample.mosdepth.summary.txt` for coverage statistics; `-n` skips per-base output.

## Usage

### Install and start

Install this release from TAFFISH Hub:

```sh
taf install mosdepth 0.3.15-r1
taf-mosdepth --help
taf-mosdepth -- --help
taf-mosdepth mosdepth -n sample sample.bam
```

To test a local checkout, run `taf check` and `taf build` in the app root,
then replace `taf-mosdepth` in examples with `./target/taf-mosdepth-v0.3.15-r1`
(or install locally with `taf install --from .`).

### Command mode and paths

Wrapper `--help`, `--version`, and `--compile` describe the app or runner.
`taf-mosdepth -- --help` and `taf-mosdepth -- --version` reach upstream.
Use the explicit executable before positional prefixes. A leading non-option,
even after `--`, can select command mode; `taf-mosdepth -- sample sample.bam`
is not a reliable way to run a prefix named sample.

TAFFISH uses a shell-command layer. For spaced command-mode arguments, keep
literal quotes inside the argument (outer double quotes are consumed by the host shell):

```sh
taf-mosdepth mosdepth -n "'sample result'" "'input with spaces.bam'"
```

Work in a writable project directory. Relative inputs resolve there and the output
prefix may include an existing writable directory. Do not interpolate untrusted
text as a shell expression; see `--compile` when checking a complex command.

### Common tasks

```sh
# Per-base BED.gz plus summary and distribution:
taf-mosdepth mosdepth sample sample.bam
# Summary only; fast mode skips CIGAR and paired-overlap correction:
taf-mosdepth mosdepth -n --fast-mode sample sample.bam
# BED means and threshold counts:
taf-mosdepth mosdepth -n --by targets.bed --thresholds 1,10,20,30 sample sample.bam
# Quantized labels: pass environment variables inside the container:
taf-mosdepth env MOSDEPTH_Q0=NO_COVERAGE MOSDEPTH_Q1=COVERED mosdepth -n --quantize 0:1:1000 sample sample.bam
# Exclude exact string tags, including optical duplicates:
taf-mosdepth mosdepth -n -F 772 --exclude-tag DT:SQ sample sample.bam
# Multiple exclusions; reads without these tags remain:
taf-mosdepth mosdepth -n -F 772 --exclude-tag DT:SQ,DT:LB sample sample.bam
# Real D4 output (can be large for long reference sequences):
taf-mosdepth mosdepth_d4 --d4 sample sample.bam
# CRAM needs its matching local reference:
taf-mosdepth mosdepth -n -f reference.fa sample sample.cram
```

`-F 772` keeps duplicate-flagged reads while retaining the other default exclusions;
without it, default `-F 1796` already excludes all duplicate-flagged reads.
`--exclude-tag` accepts exact string values, not a regular expression.
`--fragment-mode` and `--fast-mode` are mutually exclusive.
`-t N` controls BAM decompression threads (default 0); it does not parallelize
the main coverage calculation.

### TAFFISH help

```sh
taf-mosdepth-v0.3.15-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/mosdepth/0.3.15-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

Use sorted, indexed BAM or CRAM files. The output prefix identifies the coverage summary, global distribution and any per-base or regional files. A failed run can leave partial results, so use a new prefix for a retry.

## Technical Details

Release: [v0.3.15-r1](https://github.com/taffish/mosdepth/tree/v0.3.15-r1) · [Package manifest](https://github.com/taffish/mosdepth/blob/bbb8c2ff43aeb67abafc15825e56707acaf7ca63/taffish.toml) · Image: `ghcr.io/taffish/mosdepth:0.3.15-r1`

<details>
<summary>Package overview</summary>

Mosdepth `0.3.15-r1` calculates depth and coverage from sorted, indexed BAM/CRAM
files. The default command is `mosdepth`; `mosdepth_d4` provides D4 output.
The official upstream programs and algorithms are unchanged.

Package: `mosdepth`; command: `taf-mosdepth`; kind: `tool`.
Image: `ghcr.io/taffish/mosdepth:0.3.15-r1`; native platform: `linux/amd64`.
Upstream: v0.3.15 (MIT); packaging: Apache-2.0.

</details>

<details>
<summary>Backends, resources and sharing</summary>

Native image: `linux/amd64`, using the two official static x86-64 binaries.
The manifest does not claim native ARM64. Docker/Podman automatically request
`--platform linux/amd64`; ARM hosts require working amd64 emulation.
Apptainer use is on native x86-64 Linux.

```sh
TAFFISH_CONTAINER_BACKEND=docker taf-mosdepth mosdepth -n sample sample.bam
TAFFISH_CONTAINER_BACKEND=podman taf-mosdepth mosdepth -n sample sample.bam
TAFFISH_CONTAINER_BACKEND=apptainer taf-mosdepth mosdepth -n sample sample.bam
```

Reference FASTA/FAI, BAM/BAI (or CSI), CRAM/CRAI and BED are project-specific inputs.
Mosdepth defines no shared download catalogue. Choose the reference matching
the alignment's assembly; supply an already indexed FASTA. No automatic download,
discovery, network fallback, resource installer or mutable global cache is added.

Coverage decoding requests alignment fields rather than the read sequence. In
the synthetic CRAM test, the unchanged official binary accepted a same-length
FASTA with different bases and returned the same coverage. A successful run is
therefore not a reference-content/MD5 validation; verify assembly and reference
checksums separately before analysis. Missing reference paths still fail clearly.

An administrator can prepare and verify one reference directory, make directories
searchable and files readable to intended users (for example 0755/0644), then
all ordinary users bind it read-only. Outputs stay in each user's project.
Reference/data licenses remain those of their providers; confirm them before sharing.

```sh
REFS=/srv/taffish/reference
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v '$REFS:/refs:ro'" taf-mosdepth mosdepth -n -f /refs/reference.fa sample sample.cram
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v '$REFS:/refs:ro'" taf-mosdepth mosdepth -n -f /refs/reference.fa sample sample.cram
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind '$REFS:/refs:ro'" taf-mosdepth mosdepth -n -f /refs/reference.fa sample sample.cram
```

These bind forms also preserve spaces in REFS. Resolve an intended symlink to
its real directory before binding it. If site policy denies a bind, put the
matching reference and index in the project directory and use `-f reference.fa`.
On macOS, VM file-sharing can alter the permission behavior of host directories;
do not use host `chmod` alone as a container access-control guarantee. Keep the
explicit read-only bind for shared references.
Upstream `REF_PATH` may supply the FASTA default; pass it explicitly with
`taf-mosdepth env REF_PATH=/refs/reference.fa mosdepth ...` and the same bind.
Prefer explicit `-f` for reproducibility. Remote alignment URLs are outside this
candidate's tested offline contract.

</details>

<details>
<summary>Offline distribution plots</summary>

The independent upstream `plot-dist.py` reads one or more distribution tables
and creates one standalone HTML file. Mosdepth does not call it automatically.

```sh
taf-mosdepth mosdepth -n sample sample.bam
taf-mosdepth plot-dist.py -o distribution.html sample.mosdepth.global.dist.txt
taf-mosdepth plot-dist.py -o comparison.html sample.mosdepth.global.dist.txt other.mosdepth.global.dist.txt
taf-mosdepth plot-dist.py -o "'coverage report.html'" "'sample result.mosdepth.global.dist.txt'"
```

Open the resulting HTML directly in a browser; it can be copied elsewhere and
read offline. Hover inspects curves, drag zooms, and double-click resets.
No server, port, login, TLS endpoint or browser inside the container is required.
The commands use the same Docker/Podman/Apptainer selection shown above.
The output directory must exist and be writable. As upstream, an existing output
file is overwritten; use a new filename to retain an older report. Input/serialization
errors are detected before opening the output; an I/O failure while writing may
still leave a partial file. Keep the error log and rerun after correcting it.

This is the official v0.3.15 script with a disclosed presentation-only patch:
fix the malformed HTML, use opaque plot IDs, escape chromosome/sample labels in
their HTML/JSON/Plotly contexts, and embed checksum-pinned Plotly basic 2.35.2.
Its chromosome exclusions, low-proportion filtering, downsampling, rounding,
curve values and stdout summary are unchanged. The plots therefore do not show
every raw point or excluded contig; retain the original distribution tables.
This is not a new analysis algorithm or a TAFFISH report-render service.

</details>

<details>
<summary>Included scope</summary>

The image includes both official binaries, upstream MIT license, README/CHANGES
and the upstream tiny test directory at `/opt/mosdepth/share/testdata`, plus
Python 3 and the small fixed Plotly basic bundle for `plot-dist.py`.
It does not install Samtools, aligners, reference genomes or a GUI service.
The original unmodified plotting source is retained at
`/opt/mosdepth/share/doc/mosdepth/plot-dist.upstream.py`; the packaged adaptation
is `/opt/mosdepth/bin/plot-dist.py`. Plotly and Mosdepth retain their MIT licenses
under `/opt/mosdepth/share/licenses/`. Plotly is a bundled runtime asset, not a
downloadable model/database; no per-user or system-wide resource installer is needed.

</details>

## Troubleshooting

### Outputs and failures

Outputs use the supplied prefix: `.mosdepth.summary.txt`,
`.mosdepth.global.dist.txt`, `.per-base.bed.gz` (unless `-n`),
`.regions.bed.gz` (`--by`), `.thresholds.bed.gz` (`--thresholds`),
`.quantized.bed.gz` (`--quantize`), or `.per-base.d4` (`mosdepth_d4 --d4`).
Indexed compressed outputs may also have CSI files.

The program does not sort/index alignments, acquire a reference, or manage a
database. Missing indexes, invalid options, unreadable inputs or unwritable output
directories are errors. A failed run may leave partial outputs: retain the log,
correct the input and use a new output prefix. It is not an atomic installer;
do not treat an existing output as proof of a successful run.

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: MIT.

### Provenance, licenses and reproducibility

- Upstream tag: `v0.3.15`, commit `aa285a8d103de4982cbb2ffcef249c2b97ed09ca`.
- Image: `ghcr.io/taffish/mosdepth:0.3.15-r1`; runtime: `mosdepth 0.3.15`.
- Main program SHA256: `8abd890f5ceeddebc10315cfdef5b909713be4fb67610b7d089f4dc25cf0cde2`.
- D4 program SHA256: `bea717e15099774717e0ca03f996cf72a33d0134f292b5cb2f75368d57866ca0`.
- Source archive SHA256: `7fc4bacd5cd1fecad76c93f08921e32efaad2ebabccd7a65e6f4fdf9095ea08e`.
- Plotly basic 2.35.2 SHA256: `138c2e81014b979dc00867a93da55b7605a17495ee78dd7afb433b7f021dfcfa`.
- Base image is digest-pinned; apt fetch tools and runtime Python follow bookworm repositories.
  Source availability and apt revisions can drift; Dockerfile comments state the
  repair boundary. Never accept a changed binary by removing checksum checks.
- TAFFISH packaging: Apache-2.0. Upstream Mosdepth: MIT. Included third-party
  components retain their own terms; the static binaries are distributed unchanged.
  The upstream-derived `docker/plot-dist.py` retains the MIT notice reproduced
  in [UPSTREAM-LICENSE](UPSTREAM-LICENSE); the packaging license does not replace it.
- Citation: Pedersen BS, Quinlan AR (2018), Bioinformatics,
  DOI `10.1093/bioinformatics/btx699`, PMID `29096012`.

See the [official release](https://github.com/brentp/mosdepth/releases/tag/v0.3.15)
and [upstream usage](https://github.com/brentp/mosdepth#usage).
The 2026-10-30 candidate passed a native x86-64 build and real-wrapper checks on
Docker, Podman and Apptainer, including offline coverage/D4/HTML generation,
read-only references, ordinary-user permissions, literal labels, invalid inputs,
recovery and repeat runs. The same amd64 image is additionally checked under
Docker/Podman emulation on an ARM Mac; this is not a native ARM64 build.
The uncompressed Docker image is 225,914,721 bytes (215 MiB), about 42 MiB more
than the CLI-only candidate. The increase is Python and the 1.02 MiB Plotly basic
bundle; no full browser, GUI server or scientific Python stack is installed.
Build-time checks are limited to exact version identity and one tiny coverage run.
Full diagnostics remain maintainer evidence; tiny packaging tests are not
scientific validation of a production dataset. Publication and public CI/Index
verification remain separate steps.

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
