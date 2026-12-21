# Відкат релізу «Афіші подій»

## Що сталось

Реліз [v0.1.1](https://github.com/stkossman/engineering-culture/releases/tag/v0.1.1) зробив
`APP_ENV` обов’язковою змінною. Команда запуску для v0.1.0 більше не проходить
перевірку конфігурації.

## Як зрозуміли

```bash
docker run --detach --name engineering-rollback-v011 --publish 127.0.0.1::8000 ghcr.io/stkossman/engineering-culture:v0.1.1
docker wait engineering-rollback-v011
docker logs --timestamps engineering-rollback-v011
```

`docker wait` повернув код `3`. У журналі контейнера позначки часу наведено в UTC.

```text
2026-12-21T19:08:45.305327621Z RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
2026-12-21T19:08:45.305333853Z ERROR:    Application startup failed. Exiting.
```

## Що зробили

Обидва образи завантажили анонімно до початку вимірювання відкату.

```bash
docker pull ghcr.io/stkossman/engineering-culture:v0.1.1
docker pull ghcr.io/stkossman/engineering-culture:v0.1.0
docker run --detach --name engineering-rollback-v010 --publish 127.0.0.1::8000 ghcr.io/stkossman/engineering-culture:v0.1.0
docker port engineering-rollback-v010 8000/tcp
curl --fail --silent --show-error --retry 24 --retry-all-errors --retry-delay 1 http://127.0.0.1:60967/health
```

Контейнер v0.1.0 повернув HTTP 200 і `{"status":"ok","version":"0.1.0"}`.
Збій зафіксували о `2026-12-21 21:08:55.7364025 +02:00`. Успішну відповідь після відкату
отримали о `2026-12-21 21:09:13.7495647 +02:00`.
Відкат зайняв **0 хв 18,013 с (0,3002 хвилини)** від отримання коду завершення до перевірки відповіді.
Порт `60967` призначив Docker на цій машині. Під час повторення використовуйте порт із `docker port`.

## Що далі

Для запуску v0.1.1 задаємо `APP_ENV=production` явно.

```bash
docker run --detach --name engineering-rollback-configured --env APP_ENV=production --publish 127.0.0.1::8000 ghcr.io/stkossman/engineering-culture:v0.1.1
docker port engineering-rollback-configured 8000/tcp
curl --fail --silent --show-error --retry 24 --retry-all-errors --retry-delay 1 http://127.0.0.1:60975/health
```

Контейнер повернув HTTP 200 і `{"status":"ok","version":"0.1.1"}`. Після вправи
видалили три тимчасові контейнери.

## Що зробили б інакше

- Перед оновленням звірили б обов’язкові змінні оточення в журналі змін з командою запуску.
- Перед перемиканням перевірили б `/health` нового контейнера з конфігурацією запуску.
- Заздалегідь зберегли б тег і digest попередньої версії. Записи в пам’яті зникають при перезапуску.
