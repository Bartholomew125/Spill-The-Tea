fail=0
cd services
for service in *; do
    echo "=====$service====="
    (
        cd "$service" &&
        DATABASE_URL="sqlite:///:memory:" DATA_URL="./data" python -m pytest -q
    ) || fail=1
done
cd ..
exit $fail
