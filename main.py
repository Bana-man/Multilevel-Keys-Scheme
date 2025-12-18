import numpy as np
import random

class GaussJordanElimination:
  def solve():
    return 0

class MultilevelKeysScheme:
  def __init__(self, n, t, l, minim_arr, assign_arr, p=31337):
    self.n = n  # Total number of participants
    self.t = t  # Threshold for reconstruction
    self.l = l  # Number of levels
    self.minim_arr = minim_arr   # Minimum shares required at each level [lower_level, ..., upper_level]
    self.assign_arr = assign_arr # Number of generated keys in each level [lower_level, ..., upper_level]
    self.p = p  # A prime number for modulo operations

    # Checking parameter consistency
    if (t != np.sum(self.minim_arr) or n != np.sum(self.assign_arr) or self.l != len(self.minim_arr) or np.greater(self.minim_arr, self.assign_arr).any()):
      raise Exception("Inconsistent Parameter Data!")
  
  def generate_shares(self, secret):
    shares = []
    # Initialize random polynomial with secret as the constant term (P(X) = a_(t-1)*X^(t-1) + ... + a_1*X + S)
    poly_coeffs = [random.randint(0, self.p - 1) for _ in range(self.t - 1)] + [secret]
    print(poly_coeffs)

    for level in range(self.l, 0, -1):
      p = np.poly1d(poly_coeffs)
      num_key = self.assign_arr[level-1]

      for i  in range(num_key):
        x = level + self.l*i
        y = p(x)# % self.p
        shares.append((x,y))

      minim_key = self.minim_arr[level-1]
      poly_coeffs[-minim_key:] = [0]*minim_key

    return shares
  
  def reconstruct_secret(self, key_arr):
    key_counter = [0 for _ in range(self.l)]
    coeffs_arr = []
    const_arr = []
    
    for x, y in key_arr:
      level = ((x-1) % self.l) + 1
      if (key_counter[level-1] >= self.minim_arr[level-1]):
        continue
      else:
        key_counter[level-1] += 1

      offset_poly = np.sum(self.minim_arr[level:])
      poly_coeffs = [ x**i if i >= offset_poly else 0 for i in range(self.t - 1, -1, -1) ]

      coeffs_arr.append(poly_coeffs)
      const_arr.append(y)

    print(coeffs_arr)
    print(const_arr)
    res = np.linalg.solve(np.array(coeffs_arr), np.array(const_arr))

    return res[-1]%self.p
  
skema = MultilevelKeysScheme(10, 5, 2, [3,2], [5,5])
res = skema.generate_shares(5)
sec = skema.reconstruct_secret(res)
print(sec)