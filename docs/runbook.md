# Runbook «Афіші подій»

## Як запустити

На машині із запущеним Docker виконайте команду для v0.1.1.

```bash
docker run --detach --name afisha -e APP_ENV=production -p 127.0.0.1:8000:8000 ghcr.io/stkossman/engineering-culture:v0.1.1
```

Docker виведе ідентифікатор контейнера.

## Як перевірити, що сервіс живий

```bash
curl --fail --include http://127.0.0.1:8000/health
```

Очікуйте HTTP 200 і тіло `{"status":"ok","version":"0.1.1"}`.

## Де логи

```bash
docker logs --tail 100 --timestamps afisha
```

Після успішного старту в журналі є `Application startup complete`. Якщо сервіс
запущено локально через `make run`, повідомлення Uvicorn з’являються в тому самому терміналі.

## Як відкотити реліз

Зупиніть поточний контейнер. Запустіть попередню версію і перевірте її стан.

```bash
docker stop afisha
docker run --detach --name afisha-rollback -p 127.0.0.1:8000:8000 ghcr.io/stkossman/engineering-culture:v0.1.0
curl --fail --include http://127.0.0.1:8000/health
```

Очікуйте HTTP 200 і тіло `{"status":"ok","version":"0.1.0"}`. Записи в пам’яті
зникають під час перезапуску. Команди й часові позначки вправи наведено в
[звіті про відкат](rollback.md).
