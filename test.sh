fail=0
cd services
for service in *; do
    (
        cd "$service" &&
        DATABASE_URL="sqlite:///:memory:" IMAGES_FOLDER="/data/post_images" python -m pytest -rP
    ) || fail=1
done
cd ..
exit $fail
