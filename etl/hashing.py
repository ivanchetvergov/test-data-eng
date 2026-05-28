import hashlib

# разделитель между ключами - снижает вероятность коллизий
_SEPARATOR = "||"


def make_hash_key(*business_keys: str | int) -> bytes:
    # нормализация по конвенции dv 2.0: trim + upper, потом md5
    normalized = _SEPARATOR.join(str(k).strip().upper() for k in business_keys)
    return hashlib.md5(normalized.encode(), usedforsecurity=False).digest()


def make_hash_diff(*attributes: str) -> bytes:
    # хэш от набора атрибутов - используется в сателлитах для детекции изменений
    normalized = _SEPARATOR.join(str(a).strip().upper() for a in attributes)
    return hashlib.md5(normalized.encode(), usedforsecurity=False).digest()
