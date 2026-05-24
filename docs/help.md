taf-mosdepth 0.3.14-r2

Mosdepth v0.3.14 for fast BAM/CRAM depth and coverage calculation.
The default upstream command is mosdepth.

Usage:
  taf-mosdepth -- --help
  taf-mosdepth -- -n sample sample.bam
  taf-mosdepth -- --by targets.bed sample sample.bam
  taf-mosdepth mosdepth_d4 --d4 sample sample.bam

Wrapper options:
  taf-mosdepth --help       Show this TAFFISH help.
  taf-mosdepth --version    Show the TAFFISH package version.
  taf-mosdepth --compile    Print the generated runner.
  taf-mosdepth -- --help    Show upstream mosdepth help.

Default upstream command:
  mosdepth

Command mode:
  Mosdepth's first required argument is an output prefix. Because command_mode
  is enabled, use -- before normal mosdepth arguments, or include the executable
  name explicitly:

    taf-mosdepth -- -n sample sample.bam
    taf-mosdepth mosdepth -n sample sample.bam
    taf-mosdepth mosdepth_d4 --d4 sample sample.bam

  Avoid:

    taf-mosdepth sample sample.bam

Common workflows:
  Summary and distribution only:
    taf-mosdepth -- -n --fast-mode sample sample.bam

  Per-base depth:
    taf-mosdepth -- sample sample.bam

  BED interval means:
    taf-mosdepth -- -n --by targets.bed sample sample.bam

  Threshold counts:
    taf-mosdepth -- -n --by targets.bed --thresholds 1,10,20,30 sample sample.bam

  Quantized callable-style regions:
    MOSDEPTH_Q0=NO_COVERAGE MOSDEPTH_Q1=LOW_COVERAGE taf-mosdepth -- -n --quantize 0:1:5:150: sample sample.bam

  CRAM with reference FASTA:
    taf-mosdepth -- -n --fast-mode -f reference.fa sample sample.cram

Common options:
  -n, --no-per-base        Skip per-base BED.gz output.
  -x, --fast-mode          Skip CIGAR/mate-overlap correction for speed.
  -a, --fragment-mode      Count full proper-pair fragment coverage.
  -b, --by BED|WINDOW      Summarize each BED interval or fixed window.
  -T, --thresholds LIST    Bases covered at each threshold for each interval.
  -q, --quantize SEGMENTS  Merge adjacent bases into coverage bins.
  -c, --chrom CHROM        Restrict to one chromosome.
  -f, --fasta FASTA        Reference FASTA for CRAM input.
  -t, --threads INT        BAM decompression threads.

Packaged commands:
  mosdepth, mosdepth_d4

Platform:
  Official upstream binaries are x86-64 static executables.
  Docker and Podman runs request --platform linux/amd64.
  On arm64 hosts this is amd64 emulation, not native arm64 support.

License:
  TAFFISH app packaging: Apache-2.0.
  Upstream software: MIT.
  Bundled components, data, models, and external resources keep their
  own license terms.

Boundaries:
  Inputs should be sorted and indexed BAM or CRAM files prepared outside this
  app. Alignment, BAM sorting/indexing, reference genome management, and
  plotting are separate workflow steps.
  CRAM input may require -f reference.fa or site reference configuration.
  D4 support is available through mosdepth_d4 --d4, but smoke does not run a
  full D4 write path because D4 output size depends strongly on reference
  lengths and data.
