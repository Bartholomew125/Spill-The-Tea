SESSION_COOKIE_SECURE=false DATA_FOLDER=./systemtests/testdata RATE_LIMITING=false docker compose up -d --build 
pytest -rP systemtests
docker compose down
sudo rm -r ./systemtests/testdata
