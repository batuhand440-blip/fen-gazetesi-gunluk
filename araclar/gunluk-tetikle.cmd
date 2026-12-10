@echo off
rem Windows Gorev Zamanlayicisi her gun 18.05'te calistirir: GitHub'daki paylasim isini baslatir.
rem O gunun sayisi zaten paylasildiysa is hicbir sey yapmaz.
set LOG=%LOCALAPPDATA%\fen-gazetesi-tetikle.log
echo %DATE% %TIME% basliyor>> "%LOG%"
gh workflow run paylas.yml -R batuhand440-blip/fen-gazetesi-gunluk -f deneme=false >> "%LOG%" 2>&1
echo %DATE% %TIME% sonuc %ERRORLEVEL%>> "%LOG%"
