# data_eng-test

Тестовое задание: загрузка данных из REST API в хранилище PostgreSQL по методологии Data Vault 2.0.

## Что делает

Забирает посты из [jsonplaceholder.typicode.com](https://jsonplaceholder.typicode.com/posts/) и раскладывает их по двум слоям:

- **STG** - сырой снимок источника, полная перезагрузка при каждом запуске
- **DDS** - Data Vault 2.0: хабы, линки, сателлит с историей изменений (SCD2)

Модель DDS:

```
hub_post ---+
            +-- link_post_user -- hub_user
sat_post ---+
```

## Структура

```
ddl/            DDL-скрипты, применяются автоматически при запуске
etl/
  config.py     настройки из переменных окружения
  db.py         контекст-менеджер транзакции
  hashing.py    хэш-ключи по конвенции DV 2.0
  elt1_stg.py   API -> STG
  elt2_dds.py   STG -> DDS
run.py          точка входа: DDL + ELT1 + ELT2
```

## Запуск

Скопировать `.env.example` в `.env` и указать строку подключения:

```
PG_DSN=postgresql://user:password@localhost:5432/dbname
```

Если своей базы нет, поднять через докер:

```bash
make docker-up   # запускает postgres на порту 5442
```

Тогда в `.env`:

```
PG_DSN=postgresql://postgres:postgres@localhost:5442/dw
```

Установить зависимости и запустить пайплайн:

```bash
make install
make run
```

Или полностью в докере, без локальной установки:

```bash
make docker-run
```

## Makefile

| команда | что делает |
|---|---|
| `make install` | установить зависимости |
| `make run` | запустить полный пайплайн локально |
| `make elt1` | только ELT 1 (API -> STG) |
| `make elt2` | только ELT 2 (STG -> DDS) |
| `make ddl` | применить DDL-скрипты |
| `make docker-up` | поднять postgres |
| `make docker-down` | остановить и удалить контейнеры и тома |
| `make docker-run` | собрать образ и запустить пайплайн в контейнере |
| `make docker-psql` | открыть psql внутри контейнера |

## Идемпотентность

Пайплайн можно запускать сколько угодно раз. Хабы и линки вставляются через `ON CONFLICT DO NOTHING`. Сателлит сравнивает `hash_diff` - если атрибуты не изменились, новых записей не будет.
