import uuid
import hashlib
import time

_GLOBAL_COUNTER = int(time.time() * 1000) % 100000


def generate_id(prefix: str = "") -> str:
    global _GLOBAL_COUNTER
    _GLOBAL_COUNTER += 1
    ts = str(int(time.time() * 1000))[-6:]
    cnt = str(_GLOBAL_COUNTER).zfill(4)[-4:]
    raw = f"{prefix}{ts}{cnt}"
    return raw[:16]


def seed_to_hash(seed: str, sub_seed: str = "") -> str:
    raw = f"{seed}:{sub_seed}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def deterministic_random(seed: str, sub_seed: str = "", min_val: int = 0, max_val: int = 100) -> int:
    if max_val <= min_val:
        return min_val
    h = seed_to_hash(seed, sub_seed)
    val = int(h, 16)
    range_size = max_val - min_val
    return min_val + (val % (range_size + 1))


def deterministic_choice(seed: str, sub_seed: str, items: list):
    if not items:
        return None
    idx = deterministic_random(seed, sub_seed, 0, len(items) - 1)
    return items[idx]


def deterministic_shuffle(seed: str, sub_seed: str, items: list) -> list:
    indexed = [(deterministic_random(seed, f"{sub_seed}_{i}", 0, 999999), item) for i, item in enumerate(items)]
    indexed.sort(key=lambda x: x[0])
    return [item for _, item in indexed]
