#!/bin/bash
# Bütün pozları tam kalitede çeker. Var olan kareleri atlar; yarıda kalırsa yeniden çalıştırmak yeterli.
cd "$(dirname "$0")"
cek() { for c in "$@"; do python cek.py "$c" --olcek 75 --ornek 12 --is 2 || echo "HATA $c"; done; }   # çekim başına ayrı süreç
cek ${A:-sira kamyon kapi masa bosluk kapanis} &
cek ${B:-kale yagmur duvar tik bina} &
wait
