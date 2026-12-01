import random
from pathlib import Path

random.seed(20261130)
base = Path(__file__).resolve().parent

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True

def gen_primes(lo, hi):
    return [x for x in range(lo, hi) if is_prime(x)]

# ---------------- Ситуация 1: однородные задачи ----------------
p1 = gen_primes(60000, 99991)
s1 = [random.choice(p1) * random.choice(p1) for _ in range(10)]
(base / "tasks_s1.txt").write_text("\n".join(map(str, s1)) + "\n", encoding="utf-8")

# ---------------- Ситуация 2: одна тяжёлая задача ----------------
p2 = gen_primes(1000, 9000)
light = [random.choice(p2) * random.choice(p2) for _ in range(7)]
pbig = gen_primes(300000000, 300001200)[0]
qbig = gen_primes(100000000, 100000200)[0]
heavy = pbig * qbig
s2 = light[:4] + [heavy] + light[4:]
(base / "tasks_s2.txt").write_text("\n".join(map(str, s2)) + "\n", encoding="utf-8")

# ---------------- Ситуация 3: много множителей, медленный вывод ----------------
primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
exps = [(4, 3, 2), (3, 4, 2), (5, 2, 1), (2, 5, 3), (6, 2, 2), (3, 3, 4)]
s3 = []
for a, b, c in exps:
    n = (2 ** a) * (3 ** b) * (5 ** c)
    for p in primes[3:]:
        if n * p > 4 * 10**13:
            break
        n *= p
    s3.append(n)
(base / "tasks_s3.txt").write_text("\n".join(map(str, s3)) + "\n", encoding="utf-8")

print("s1:", s1)
print("s2:", s2)
print("s3:", s3)
