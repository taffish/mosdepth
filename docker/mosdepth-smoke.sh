#!/bin/sh
# Offline, independent tiny checks; all writes stay in a private scratch tree.
set -eu
case "${1:-}" in
  identity)
    for tool in mosdepth mosdepth_d4; do
      if actual=$("$tool" --version); then :; else
        code=$?; printf '%s\n' "identity: $tool exited $code" >&2; exit "$code"
      fi
      test "$actual" = 'mosdepth 0.3.15' || { printf '%s\n' "$tool: unexpected version: $actual" >&2; exit 1; }
    done
    printf '%s\n' 'identity: PASS'
    exit 0 ;;
esac
scratch=$(mktemp -d "${TMPDIR:-/tmp}/taf-mosdepth.XXXXXXXX")
finish() {
  code=$?
  trap - EXIT
  set +e
  if test "$code" -ne 0; then
    printf 'smoke %s failed (exit %s)\n' "${1:-unknown}" "$code" >&2
    for log in "$scratch"/*.txt "$scratch"/*.log; do
      test -f "$log" && { printf '%s\n' "--- $log" >&2; tail -n 30 "$log" >&2; }
    done
  fi
  cd /
  rm -rf -- "$scratch"
  cleanup_code=$?
  if test "$cleanup_code" -ne 0; then
    printf 'smoke cleanup failed (exit %s): %s\n' "$cleanup_code" "$scratch" >&2
    test "$code" -ne 0 || code=$cleanup_code
  fi
  exit "$code"
}
trap 'finish "${1:-unknown}"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
cd "$scratch"
data=/opt/mosdepth/share/testdata
case "${1:-}" in
  help)
    mosdepth --help > help.txt 2>&1
    grep -F 'Usage: mosdepth [options]' help.txt
    grep -F -- '--exclude-tag' help.txt
    mosdepth_d4 --help > d4-help.txt 2>&1
    grep -F -- '--d4' d4-help.txt ;;
  summary)
    mosdepth -n out "$data/ovl.bam"
    grep -Fx "$(printf 'MT\t16569\t80\t0.00\t0\t1')" out.mosdepth.summary.txt
    test -s out.mosdepth.global.dist.txt
    test ! -e out.per-base.bed.gz ;;
  perbase)
    mosdepth --fast-mode out "$data/ovl.bam"
    gzip -cd out.per-base.bed.gz > perbase.bed
    grep -Fx "$(printf 'MT\t6\t42\t2')" perbase.bed
    grep -Fx "$(printf 'total\t16569\t116\t0.01\t0\t2')" out.mosdepth.summary.txt ;;
  regions)
    mosdepth -n --by "$data/track.bed" --thresholds 0,1,2 out "$data/ovl.bam"
    gzip -cd out.regions.bed.gz > regions.bed
    gzip -cd out.thresholds.bed.gz > thresholds.bed
    grep -Fx "$(printf 'MT\t2\t80\taregion\t1.00')" regions.bed
    grep -Fx "$(printf 'MT\t2\t80\taregion\t78\t78\t0')" thresholds.bed ;;
  quantize)
    MOSDEPTH_Q0=NO_COVERAGE MOSDEPTH_Q1=COVERED mosdepth -n --quantize 0:1:1000 out "$data/ovl.bam"
    gzip -cd out.quantized.bed.gz > quant.bed
    grep -Fx "$(printf 'MT\t0\t80\tCOVERED')" quant.bed
    grep -Fx "$(printf 'MT\t80\t16569\tNO_COVERAGE')" quant.bed ;;
  tags)
    for spec in 'none:240' 'DT:SQ:160' 'DT:SQ,DT:LB:80' 'ZZ:nope:240'; do
      bases=${spec##*:}; tag=${spec%:*}
      if test "$tag" = none; then
        mosdepth -n -F 772 out "$data/dup-tags.bam"
      else
        mosdepth -n -F 772 --exclude-tag "$tag" out "$data/dup-tags.bam"
      fi
      awk -F '\t' -v want="$bases" '$1=="MT" { found=1; if ($3 != want) exit 1 } END { if (!found) exit 1 }' out.mosdepth.summary.txt
    done
    if mosdepth -n --exclude-tag DT invalid "$data/dup-tags.bam" >invalid.log 2>&1; then
      echo 'malformed tag unexpectedly accepted' >&2; exit 1
    fi
    grep -F -- '--exclude-tag expects TAG:VALUE' invalid.log ;;
  d4)
    mosdepth_d4 --d4 --fast-mode out "$data/ovl.bam"
    test -s out.per-base.d4
    grep -Fx "$(printf 'total\t16569\t116\t0.01\t0\t2')" out.mosdepth.summary.txt ;;
  chrom-end)
    mosdepth -n --by "$data/chrom-end/region-not-ok.bed" out "$data/chrom-end/minimal.bam"
    test -s out.mosdepth.summary.txt
    gzip -t out.regions.bed.gz ;;
  plot|plot-errors)
    python3 /opt/mosdepth/share/taffish/plot-smoke.py "$1" ;;
  *) echo 'unknown smoke case' >&2; exit 2 ;;
esac
printf '%s: PASS\n' "$1"
