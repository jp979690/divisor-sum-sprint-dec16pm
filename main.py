#!/usr/bin/env python3
"""
Revision: README badges and bounty link added.
Divisor sum sprint: exact sigma(X) for up to 128 X < 2^62.

Small primes are trial-divided first (cheap for smooth inputs),
deterministic Miller-Rabin for < 2^64 settles primality, and
Brent's Pollard rho with rotating constants splits the rest.
Perfect powers are peeled with integer roots so prime squares
never reach rho. Sigma is accumulated multiplicatively.
"""
import math
import os
import random

SMALL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
# Deterministic Miller-Rabin bases for n < 2^64.
BASES = [2, 325, 9375, 28178, 450775, 9780504, 1795265022]


def is_prime(n):
    if n < 2:
        return False
    for p in SMALL:
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    if n % 2 == 0:
        return 2
    rng = random.Random(n)
    while True:
        y = rng.randrange(1, n)
        c = rng.randrange(1, n)
        m = 128
        g = r = q = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
        if g != n:
            return g


def factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    root = math.isqrt(n)
    if root * root == n:
        factor(root, out)
        factor(root, out)
        return
    d = pollard(n)
    factor(d, out)
    factor(n // d, out)


def sigma(x):
    factors = []
    n = x
    for p in SMALL:
        while n % p == 0:
            factors.append(p)
            n //= p
    if n > 1:
        factor(n, factors)
    factors.sort()
    result = 1
    i = 0
    while i < len(factors):
        p = factors[i]
        term = 1
        power = 1
        while i < len(factors) and factors[i] == p:
            power *= p
            term += power
            i += 1
        result *= term
    return result


def main():
    names = [n for n in os.listdir("/input") if n.endswith(".in")]
    src = names[0]
    with open("/input/" + src, "rb") as f:
        nums = list(map(int, f.read().split()))
    count = nums[0]
    answers = [str(sigma(x)) for x in nums[1:1 + count]]
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + src[:-3] + ".out", "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
