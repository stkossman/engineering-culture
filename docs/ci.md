# Перевірки pull request

## 1. CI пропускав pull request

Для [початкового коміту](https://github.com/stkossman/engineering-culture/commit/43973a6a4cf97290f35e335c83a520196a2665e3) у списку запусків GitHub були мутанти й перевірка курсу. Власний CI реагував тільки на push у main. Після додавання `pull_request` з’явився [прогін із трьома завданнями](https://github.com/stkossman/engineering-culture/actions/runs/49114648509).

## 2. Лінтер запускався без коду

У [журналі lint](https://github.com/stkossman/engineering-culture/actions/runs/49114648509/job/151082056416) крок налаштування Python не знайшов pyproject.toml або requirements.txt для кешу pip. Порівняння з test показало, що в окремому середовищі lint пропущено отримання репозиторію. Додано `actions/checkout@v7` перед налаштуванням Python. Наступний [lint пройшов](https://github.com/stkossman/engineering-culture/actions/runs/49114718000/job/151082268498).

## 3. Падіння pytest не змінювало статус test

Для назви з 201 символу тимчасово вказали очікування HTTP 201 замість 422. У [першому test](https://github.com/stkossman/engineering-culture/actions/runs/49114648509/job/151082056778) pytest зафіксував одну помилку серед 55 тестів і make повернув код 2, але завдання мало статус success.

Прибрано `continue-on-error: true` із кроку `make test`. З тим самим хибним очікуванням [завдання test завершилося помилкою](https://github.com/stkossman/engineering-culture/actions/runs/49114718000/job/151082268656). Після експерименту відновлено очікування HTTP 422.

Завдання build також запускає тести, щоб зібрати звіт coverage-html. Його результат перевіряємо окремо від обов’язкових lint і test.
