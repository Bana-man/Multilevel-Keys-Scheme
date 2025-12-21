import numpy as np
import random

from GaussJordanElimination import GaussJordanElimination

class MultilevelKeysScheme:
  def __init__(self, n, t, l, minim_arr, assign_arr, p=31337, isReconstruct=False):
    self.n = n  # Total number of participants
    self.t = t  # Threshold for reconstruction
    self.l = l  # Number of levels
    self.minim_arr = minim_arr   # Minimum shares required at each level [lower_level, ..., upper_level]
    self.assign_arr = assign_arr # Number of generated keys in each level [lower_level, ..., upper_level]
    self.p = p  # A prime number for modulo operations

    # Checking parameter consistency
    if (not isReconstruct and (t != np.sum(self.minim_arr) or n != np.sum(self.assign_arr) or self.l != len(self.minim_arr) or np.greater(self.minim_arr, self.assign_arr).any())):
      raise Exception("Inconsistent Parameter Data!")
  
  def generate_shares(self, secret):
    try:
      if not isinstance(secret, (int, float, np.number)):
        raise ValueError("Secret must be a numeric value")
      if secret < 0 or secret >= self.p:
        raise ValueError(f"Secret must be in range [0, {self.p})")
      
      shares = []
      # Initialize random polynomial with secret as the constant term (P(X) = a_(t-1)*X^(t-1) + ... + a_1*X + S)
      poly_coeffs = [random.randint(0, self.p - 1) for _ in range(self.t - 1)] + [secret]
      # print(poly_coeffs)
    except Exception as e:
      raise ValueError(f"Error initializing share generation: {e}")

    for level in range(self.l, 0, -1):
      p = np.poly1d(poly_coeffs)
      num_key = self.assign_arr[level-1]

      for i  in range(num_key):
        x = level + self.l*i
        y = p(x) % self.p
        shares.append((x,y))

      minim_key = np.sum(self.minim_arr[level-1:])
      print("Level", level, "Poly Coeffs before reduction:", poly_coeffs)
      poly_coeffs[-minim_key:] = [0]*minim_key

    return shares
  
  def reconstruct_secret(self, key_arr):
    try:
      if not key_arr:
        raise ValueError("key_arr cannot be empty")
      if len(key_arr) < self.t:
        raise ValueError(f"Insufficient shares: need at least {self.t}, got {len(key_arr)}")
      
      # Use modular arithmetic for exact cryptographic operations
      gauss = GaussJordanElimination(self.t, modulo=self.p)
      
      for x, y in key_arr:
        level = ((x-1) % self.l) + 1

        offset_poly = np.sum(self.minim_arr[level:])
        poly_coeffs = [ x**i if i >= offset_poly else 0 for i in range(self.t - 1, -1, -1) ]
        print("Poly Coeffs ("+ str(level) +"):", poly_coeffs)

        # coeffs_arr.append(poly_coeffs)
        # const_arr.append(y)
        gauss.add_equation(poly_coeffs + [y])

      gauss.print_system()
      res = gauss.solve()
      print("Solution Coefficients:", res)

      # Result is already an integer from modular arithmetic
      secret = int(res[-1]) % self.p
      
      return secret
    except ValueError as e:
      raise
    except Exception as e:
      raise RuntimeError(f"Error during secret reconstruction: {e}")