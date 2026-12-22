#!/bin/bash
# Bütün pozları tam kalitede çeker. Var olan kareleri atlar; yarıda kalırsa yeniden çalıştırmak yeterli.
cd "$(dirname "$0")"
( python cek.py ${A:-sira kamyon kapi masa bosluk kapanis} --olcek 75 --ornek 12 --is 2 ) & 
( python cek.py ${B:-kale yagmur duvar tik bina} --olcek 75 --ornek 12 --is 2 ) &
wait
