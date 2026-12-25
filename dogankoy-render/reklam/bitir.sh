# Kareleri birleştirir, iki anlatıcıyla filmi yazar: bash bitir.sh KOK   (KOK: kareler, gun/, ses/sE ve ses/sK burada)
D=$(cd "$(dirname "$0")" && pwd); cd "$1"
python "$D/kurgu.py" . kf 0-1235 3
(export SEC=sE SIKI=.12 SICAK=.12 KAZ=0:.92,4:.9,5:.97,6:1.04,7:1.12,8:.95,11:.92,12:.92,14:1.05 ANLATIM=0.8,3.1,10.0,13.0,16.9,18.1,19.3,21.0,28.3,31.1,33.6,36.2,41.0,44.6,48.1; python "$D/ses.py" . ses/karmaE.wav)
ffmpeg -y -v error -framerate 24 -i kf/%05d.jpg -i ses/karmaE.wav -t 51.5 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart film_erkek.mp4
(export SEC=sK SIKI=.12 KAZ=0:.9,6:.88,7:.96,8:1.04,9:1.12,10:.95,13:.92,14:.9,16:1.05 ANLATIM=0.8,3.15,6.2,8.65,10.4,13.0,16.9,18.1,19.3,21.0,28.2,31.1,33.4,36.15,40.9,44.5,48.1; python "$D/ses.py" . ses/karmaK.wav)
ffmpeg -y -v error -framerate 24 -i kf/%05d.jpg -i ses/karmaK.wav -t 51.5 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart film_kadin.mp4
