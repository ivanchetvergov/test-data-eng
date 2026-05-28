# Примеры запросов

## Вывод при запуске `make run`

```text
python run.py
2026-05-28 13:29:07,936 INFO применяем ddl: 01_stg.sql
2026-05-28 13:29:07,947 INFO применяем ddl: 02_dds.sql
2026-05-28 13:29:07,961 INFO elt 1 - источник: https://jsonplaceholder.typicode.com/posts/
2026-05-28 13:29:08,425 INFO получено 100 записей
2026-05-28 13:29:08,448 INFO stg.posts: загружено 100 строк
2026-05-28 13:29:08,448 INFO elt 1 завершён
2026-05-28 13:29:08,448 INFO elt 2 - stg -> dds
2026-05-28 13:29:08,460 INFO прочитано 100 записей из stg
2026-05-28 13:29:08,463 INFO hub_post: 100 строк
2026-05-28 13:29:08,464 INFO hub_user: 10 строк
2026-05-28 13:29:08,470 INFO link_post_user: 100 строк
2026-05-28 13:29:08,475 INFO sat_post: вставлено 100 записей
2026-05-28 13:29:08,476 INFO elt 2 завершён
```

10 уникальных пользователей - ожидаемо, у jsonplaceholder `userId` от 1 до 10.

---

Подключиться к базе:

```bash
make docker-psql
```

---

### STG - сырые данные

```sql
-- посмотреть что лежит в staging
SELECT * FROM stg.posts LIMIT 5;

-- когда была последняя загрузка
SELECT MAX(_load_dt) FROM stg.posts;
```

---

### DDS - хабы

```sql
-- все посты в hub_post
SELECT post_bk, load_dt, record_src FROM dds.hub_post ORDER BY post_bk LIMIT 10;

-- уникальные пользователи
SELECT user_bk, load_dt FROM dds.hub_user ORDER BY user_bk;
```

---

### DDS - линки

```sql
-- какие посты принадлежат какому пользователю
SELECT h.post_bk, u.user_bk
FROM dds.link_post_user l
JOIN dds.hub_post h ON l.post_hk = h.post_hk
JOIN dds.hub_user u ON l.user_hk = u.user_hk
ORDER BY u.user_bk, h.post_bk;

-- сколько постов у каждого пользователя
SELECT u.user_bk, COUNT(*) AS posts_count
FROM dds.link_post_user l
JOIN dds.hub_user u ON l.user_hk = u.user_hk
GROUP BY u.user_bk
ORDER BY u.user_bk;
```

---

### DDS - сателлит

```sql
-- актуальные атрибуты постов (текущие записи)
SELECT h.post_bk, s.title, s.load_dt
FROM dds.sat_post s
JOIN dds.hub_post h ON s.post_hk = h.post_hk
WHERE s.load_end_dt IS NULL
ORDER BY h.post_bk
LIMIT 10;

-- история изменений конкретного поста (если запускали пайплайн несколько раз с разными данными)
SELECT s.load_dt, s.load_end_dt, s.title
FROM dds.sat_post s
JOIN dds.hub_post h ON s.post_hk = h.post_hk
WHERE h.post_bk = 1
ORDER BY s.load_dt;
```

---

### Сборный запрос - пост со всеми атрибутами

```sql
SELECT
    h.post_bk       AS post_id,
    u.user_bk        AS user_id,
    s.title,
    s.load_dt        AS loaded_at
FROM dds.hub_post h
JOIN dds.link_post_user l ON h.post_hk = l.post_hk
JOIN dds.hub_user u       ON l.user_hk = u.user_hk
JOIN dds.sat_post s       ON h.post_hk = s.post_hk AND s.load_end_dt IS NULL
ORDER BY h.post_bk
LIMIT 10;
```
