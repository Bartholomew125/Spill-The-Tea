fail=0
cd services
for service in *; do
    (
        cd "$service" &&
        DATABASE_URL="sqlite:///:memory:" DATA_URL="./data" python -m pytest -rP
    ) || fail=1
done
cd ..
exit $fail
