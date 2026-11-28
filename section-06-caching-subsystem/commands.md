```bash
curl -s \
    -w '\nTotal time: %{time_total}s\n' \
    http://127.0.0.1:8000/products
```
