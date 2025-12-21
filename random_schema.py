import argparse
import random
from pathlib import Path

# Known primes; fallback search keeps n < p
PRIME_CANDIDATES = [31337, 65537, 104729, 1299709, 15485867]

def is_prime(num: int) -> bool:
  if num < 2:
    return False
  if num % 2 == 0:
    return num == 2
  d = 3
  limit = int(num ** 0.5) + 1
  while d <= limit:
    if num % d == 0:
      return False
    d += 2
  return True

def next_prime_above(n: int) -> int:
  for cand in PRIME_CANDIDATES:
    if cand > n and is_prime(cand):
      return cand
  cand = n + 1 if (n + 1) % 2 else n + 2
  while True:
    if is_prime(cand):
      return cand
    cand += 2

def random_partition(total: int, parts: int) -> list[int]:
  if total < parts:
    raise ValueError("total must be >= parts to allocate at least 1 to each part")
  values = [1] * parts
  remaining = total - parts
  for idx in range(parts - 1):
    add = random.randint(0, remaining)
    values[idx] += add
    remaining -= add
  values[-1] += remaining
  random.shuffle(values)
  return values

def random_partition_with_caps(total: int, caps: list[int]) -> list[int]:
  parts = len(caps)
  min_possible = parts
  max_possible = sum(caps)
  if not (min_possible <= total <= max_possible):
    raise ValueError("total out of feasible range for given caps")

  values = [1] * parts
  remaining = total - parts

  for idx in random.sample(range(parts), parts):
    room = caps[idx] - values[idx]
    add = random.randint(0, min(room, remaining))
    values[idx] += add
    remaining -= add

  i = 0
  while remaining > 0:
    room = caps[i] - values[i]
    if room > 0:
      add = min(room, remaining)
      values[i] += add
      remaining -= add
    i = (i + 1) % parts
  return values

def generate_instance(args):
  if args.seed is not None:
    random.seed(args.seed)

  l = args.l if args.l is not None else random.randint(2, 5)
  if l < 1:
    raise ValueError("l must be positive")

  n_lower = max(l + 2, 5)
  n_upper = max(n_lower, l * 5)
  n = args.n if args.n is not None else random.randint(n_lower, n_upper)
  if n <= l:
    raise ValueError("n must be greater than l")

  assign_arr = random_partition(n, l)

  p = args.p if args.p is not None else next_prime_above(n + 5)
  if p <= n:
    raise ValueError("p must be greater than n")

  t_min = l
  t_max = n
  t = args.t if args.t is not None else random.randint(t_min, t_max)
  if not (t_min <= t <= t_max):
    raise ValueError("t must satisfy l <= t <= n")

  minim_arr = random_partition_with_caps(t, assign_arr)

  assert sum(assign_arr) == n
  assert sum(minim_arr) == t
  assert len(minim_arr) == len(assign_arr) == l
  assert n < p

  return {
    "n": n,
    "t": t,
    "l": l,
    "minim_arr": minim_arr,
    "assign_arr": assign_arr,
    "p": p,
  }

def write_instance_to_file(instance: dict, path: Path) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  lines = [
    str(instance["n"]),
    str(instance["t"]),
    str(instance["l"]),
    str(instance["minim_arr"]).replace("[", "").replace("]", "").replace(",", ""),
    str(instance["assign_arr"]).replace("[", "").replace("]", "").replace(",", ""),
    str(instance["p"]),
  ]
  path.write_text("\n".join(lines), encoding="utf-8")


def main():
  parser = argparse.ArgumentParser(description="Generate random test parameters")
  parser.add_argument("--out", type=Path, default=Path("random_schema.txt"), help="Output .txt path")
  parser.add_argument("--seed", type=int, default=None, help="Optional RNG seed for reproducibility")
  parser.add_argument("--l", type=int, default=None, help="Optional override for l")
  parser.add_argument("--n", type=int, default=None, help="Optional override for n")
  parser.add_argument("--p", type=int, default=None, help="Optional override for prime p")
  parser.add_argument("--t", type=int, default=None, help="Optional override for t")
  args = parser.parse_args()

  instance = generate_instance(args)
  write_instance_to_file(instance, Path("testcase/schema/"+str(args.out)))

  print("Generated instance:")
  for k, v in instance.items():
    print(f"  {k}: {v}")
  print(f"Saved to: {args.out}")

if __name__ == "__main__":
  main()
