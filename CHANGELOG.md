# Журнал змін

Формат відповідає [Keep a Changelog](https://keepachangelog.com/uk/1.1.0/).
Версії дотримуються [семантичного версіювання](https://semver.org/lang/uk/).

## [Unreleased]

## [0.1.1] - 2026-12-21

### Changed

- Сервіс вимагає явного значення `APP_ENV` під час запуску. Для контейнера передайте `-e APP_ENV=production`, для локальної розробки задайте `APP_ENV=local`.

## [0.1.0] - 2026-12-21

### Added

- HTTP API для створення, перегляду, фільтрації, сортування, оновлення та видалення подій.
- Перевірка стану сервісу через `GET /health` і публікація версійного образу в GHCR.

[Unreleased]: https://github.com/stkossman/engineering-culture/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/stkossman/engineering-culture/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/stkossman/engineering-culture/releases/tag/v0.1.0
