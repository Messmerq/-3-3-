#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "${1:-}" in
  ассемблер) shift; exec python3 src/assembler.py "$@" ;;
  интерпретатор) shift; exec python3 src/vm.py "$@" ;;
  тесты) exec python3 -m unittest discover -s tests -v ;;
  *) printf 'Использование: sh run.sh {ассемблер|интерпретатор|тесты} ...\n' >&2; exit 2 ;;
esac
